/* Menu (hover, toque e teclado) e alternativa para ícones. */
(function () {
  'use strict';
  var desktop = window.matchMedia('(min-width: 768px)');
  var itens = Array.prototype.slice.call(document.querySelectorAll('.menu-itens > li.tem-submenu'));
  var botao = document.querySelector('.menu-botao');
  var lista = document.getElementById('menu-itens');

  function definir(li, aberto) {
    li.classList.toggle('aberto', aberto);
    li.querySelector('.menu-seta').setAttribute('aria-expanded', String(aberto));
  }
  function fecharOutros(atual) {
    itens.forEach(function (li) { if (li !== atual) definir(li, false); });
  }
  function abrir(li) { clearTimeout(li._espera); fecharOutros(li); definir(li, true); }

  itens.forEach(function (li) {
    // Mouse: abre ao passar; o pequeno atraso evita fechar sem querer.
    // Se outro submenu já está aberto, espera um instante antes de trocar: assim o
    // mouse pode cruzar o item vizinho em diagonal rumo a um link do submenu.
    li.addEventListener('pointerenter', function (e) {
      if (!desktop.matches || e.pointerType !== 'mouse') return;
      clearTimeout(li._espera);
      var outroAberto = itens.some(function (o) { return o !== li && o.classList.contains('aberto'); });
      if (outroAberto) li._espera = setTimeout(function () { abrir(li); }, 160);
      else abrir(li);
    });
    li.addEventListener('pointerleave', function (e) {
      if (!desktop.matches || e.pointerType !== 'mouse') return;
      clearTimeout(li._espera); // cancela uma abertura pendente
      li._espera = setTimeout(function () { definir(li, false); }, 220);
    });
    // Teclado
    li.addEventListener('focusin', function (e) {
      if (desktop.matches && e.target.matches(':focus-visible')) abrir(li);
    });
    li.addEventListener('focusout', function (e) {
      if (desktop.matches && !li.contains(e.relatedTarget)) definir(li, false);
    });
    // Toque em tela larga (tablet): o 1º toque abre o submenu, o 2º segue o link.
    var link = li.querySelector('.menu-link');
    var tipo = '';
    link.addEventListener('pointerdown', function (e) { tipo = e.pointerType; });
    link.addEventListener('click', function (e) {
      if (desktop.matches && tipo && tipo !== 'mouse' && !li.classList.contains('aberto')) {
        e.preventDefault();
        abrir(li);
      }
      tipo = '';
    });
    // Celular: seta ao lado do item
    li.querySelector('.menu-seta').addEventListener('click', function () {
      var vaiAbrir = !li.classList.contains('aberto');
      fecharOutros(li);
      definir(li, vaiAbrir);
    });
  });

  botao.addEventListener('click', function () {
    var aberto = lista.classList.toggle('aberto');
    botao.setAttribute('aria-expanded', String(aberto));
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') fecharOutros(null); });
  document.addEventListener('click', function (e) { if (!e.target.closest('.menu')) fecharOutros(null); });
  desktop.addEventListener('change', function () { fecharOutros(null); });

  // Se a fonte do Bootstrap Icons não carregar (ex.: sem internet), mostra siglas.
  window.addEventListener('load', function () {
    if (!document.fonts) return;
    function semIcones() { document.documentElement.classList.add('sem-icones'); }
    document.fonts.load('1em "bootstrap-icons"').then(function (f) { if (!f.length) semIcones(); }, semIcones);
  });
})();
