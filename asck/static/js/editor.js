/*
 * Editor de texto rico leve, sem dependências externas.
 * Usa contenteditable + document.execCommand (suportado pelos navegadores atuais).
 * O servidor higieniza o HTML novamente antes de gravar (asck/higienizar.py).
 */
(function () {
  'use strict';
  var editor = document.querySelector('.editor');
  if (!editor) return;
  var area = editor.querySelector('.editor-area');
  var fonte = editor.querySelector('.editor-fonte');
  var barra = editor.querySelector('.editor-barra');
  var seletor = barra.querySelector('[data-bloco]');
  var arquivo = editor.querySelector('.editor-arquivo');
  var status = editor.querySelector('.editor-status');
  var formulario = editor.closest('form');
  var botaoHtml = barra.querySelector('[data-acao="html"]');
  var selecao = null;
  var modoHtml = false;
  var alterado = false;
  var enviando = 0;

  area.innerHTML = fonte.value;
  area.hidden = false;
  fonte.hidden = true;
  document.execCommand('defaultParagraphSeparator', false, 'p');
  document.execCommand('styleWithCSS', false, false);
  aplicarAlinhamentos();

  /* Classes de alinhamento gravadas viram estilo, para o editor reconhecê-las. */
  function aplicarAlinhamentos() {
    var mapa = { 'text-start': 'left', 'text-center': 'center', 'text-end': 'right' };
    Object.keys(mapa).forEach(function (classe) {
      area.querySelectorAll('.' + classe).forEach(function (el) {
        el.classList.remove(classe);
        el.style.textAlign = mapa[classe];
      });
    });
  }
  function sincronizar() { if (!modoHtml) fonte.value = area.innerHTML; }
  function mudou() { alterado = true; sincronizar(); }

  function guardarSelecao() {
    var s = window.getSelection();
    if (s.rangeCount && area.contains(s.anchorNode)) selecao = s.getRangeAt(0).cloneRange();
  }
  function restaurarSelecao() {
    area.focus();
    var s = window.getSelection();
    if (selecao) { s.removeAllRanges(); s.addRange(selecao); }
  }
  function comando(nome, valor) {
    restaurarSelecao();
    document.execCommand(nome, false, valor);
    guardarSelecao();
    mudou();
    atualizarBarra();
  }
  function atualizarBarra() {
    barra.querySelectorAll('[data-cmd="bold"],[data-cmd="italic"],[data-cmd="underline"],[data-cmd="strikeThrough"],[data-cmd="insertUnorderedList"],[data-cmd="insertOrderedList"]')
      .forEach(function (b) { b.setAttribute('aria-pressed', String(document.queryCommandState(b.dataset.cmd))); });
    var bloco = String(document.queryCommandValue('formatBlock')).toLowerCase();
    seletor.value = ['h2', 'h3', 'blockquote'].indexOf(bloco) >= 0 ? bloco : 'p';
  }

  document.addEventListener('selectionchange', function () {
    var s = window.getSelection();
    if (!modoHtml && s.rangeCount && area.contains(s.anchorNode)) { guardarSelecao(); atualizarBarra(); }
  });
  area.addEventListener('input', mudou);
  fonte.addEventListener('input', function () { alterado = true; });

  // Mantém o texto selecionado ao clicar nos botões.
  barra.addEventListener('mousedown', function (e) { if (e.target.closest('button')) e.preventDefault(); });
  seletor.addEventListener('change', function () { comando('formatBlock', '<' + seletor.value + '>'); });

  barra.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.cmd) comando(b.dataset.cmd);
    else if (b.dataset.acao === 'link') inserirLink();
    else if (b.dataset.acao === 'imagem') { guardarSelecao(); arquivo.click(); }
    else if (b.dataset.acao === 'html') alternarHtml();
  });

  function inserirLink() {
    guardarSelecao();
    var url = window.prompt('Endereço do link (ex.: https://exemplo.com.br):', 'https://');
    if (!url || url === 'https://') return;
    url = url.trim();
    if (!/^(https?:\/\/|mailto:|tel:|\/|#)/i.test(url)) url = 'https://' + url;
    restaurarSelecao();
    if (window.getSelection().isCollapsed) {
      var a = document.createElement('a');
      a.href = url; a.textContent = url;
      comando('insertHTML', a.outerHTML);
    } else comando('createLink', url);
  }

  arquivo.addEventListener('change', function () {
    var f = arquivo.files[0];
    if (!f) return;
    var dados = new FormData();
    dados.append('imagem', f);
    status.textContent = 'Enviando imagem…';
    enviando++;
    fetch(editor.dataset.upload, { method: 'POST', body: dados, headers: { 'X-CSRF-Token': editor.dataset.csrf } })
      .then(function (r) {
        return r.json().then(function (j) { if (!r.ok) throw new Error(j.erro); return j; });
      })
      .then(function (j) {
        var img = document.createElement('img');
        img.setAttribute('src', j.url);
        img.setAttribute('alt', window.prompt('Descreva a imagem (acessibilidade):', '') || '');
        comando('insertHTML', img.outerHTML);
        status.textContent = '';
      })
      .catch(function (erro) {
        status.textContent = 'Não foi possível enviar a imagem. ' + (erro.message || 'Verifique o tamanho (até 10 MB) e se a sessão não expirou.');
      })
      .finally(function () { enviando--; arquivo.value = ''; });
  });

  /* Colar: mantém a estrutura básica e descarta estilos do Word e de sites. */
  var PERMITIDAS = ['P', 'BR', 'H2', 'H3', 'H4', 'STRONG', 'B', 'EM', 'I', 'U', 'UL', 'OL', 'LI', 'BLOCKQUOTE', 'A'];
  function limpar(no) {
    var saida = document.createDocumentFragment();
    no.childNodes.forEach(function (f) {
      if (f.nodeType === 3) saida.appendChild(document.createTextNode(f.textContent));
      if (f.nodeType !== 1 || /^(SCRIPT|STYLE|META|TITLE)$/.test(f.tagName)) return;
      var tag = f.tagName === 'H1' ? 'H2' : f.tagName;
      if (PERMITIDAS.indexOf(tag) < 0) { saida.appendChild(limpar(f)); return; }
      var novo = document.createElement(tag);
      var href = f.getAttribute('href');
      if (tag === 'A' && /^(https?:|mailto:)/i.test(href || '')) novo.setAttribute('href', href);
      novo.appendChild(limpar(f));
      saida.appendChild(novo);
    });
    return saida;
  }
  area.addEventListener('paste', function (e) {
    var dados = e.clipboardData;
    if (!dados) return;
    e.preventDefault();
    var html = dados.getData('text/html');
    if (dados.files.length && !html) { avisarImagem(); return; }
    if (html) {
      var caixa = document.createElement('div');
      caixa.appendChild(limpar(new DOMParser().parseFromString(html, 'text/html').body));
      document.execCommand('insertHTML', false, caixa.innerHTML);
    } else {
      document.execCommand('insertText', false, dados.getData('text/plain'));
    }
    mudou();
  });

  function avisarImagem() { status.textContent = 'Para inserir imagens, use o botão “Imagem”.'; }
  // Arquivos arrastados não são gravados dentro do texto: evita perda silenciosa.
  area.addEventListener('drop', function (e) {
    if (e.dataTransfer && e.dataTransfer.files.length) { e.preventDefault(); avisarImagem(); }
  });

  function alternarHtml() {
    if (!modoHtml) { sincronizar(); modoHtml = true; }
    else { area.innerHTML = fonte.value; aplicarAlinhamentos(); modoHtml = false; selecao = null; }
    area.hidden = modoHtml;
    fonte.hidden = !modoHtml;
    botaoHtml.setAttribute('aria-pressed', String(modoHtml));
    barra.querySelectorAll('button, select').forEach(function (c) { if (c !== botaoHtml) c.disabled = modoHtml; });
  }

  formulario.addEventListener('input', function () { alterado = true; });
  formulario.addEventListener('submit', function (e) {
    if (enviando) { e.preventDefault(); status.textContent = 'Aguarde o envio da imagem terminar.'; return; }
    sincronizar();
    alterado = false;
  });
  window.addEventListener('beforeunload', function (e) {
    if (alterado) { e.preventDefault(); e.returnValue = ''; }
  });
})();
