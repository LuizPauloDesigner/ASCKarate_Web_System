"""Higienização do HTML do editor de texto (lista de permissões).

O HTML é reconstruído do zero: só tags e atributos listados aqui sobrevivem e
todo texto é re-escapado. Assim, conteúdo colado do Word ou scripts maliciosos
não chegam ao site público.
"""
import re
from html import escape
from html.parser import HTMLParser

PERMITIDAS = {"p", "br", "h2", "h3", "h4", "strong", "em", "u", "s", "ul", "ol", "li",
              "blockquote", "a", "img", "figure", "figcaption", "hr"}
SINONIMOS = {"b": "strong", "i": "em", "div": "p", "h1": "h2", "strike": "s", "del": "s"}
VAZIAS = {"br", "img", "hr"}
DESCARTAR_CONTEUDO = {"script", "style", "iframe", "object", "template", "noscript",
                      "svg", "math", "title", "textarea", "select"}
BLOCOS = {"p", "h2", "h3", "h4", "ul", "ol", "blockquote", "figure", "hr"}
ALINHAMENTOS = {"left": "text-start", "center": "text-center", "right": "text-end"}
CLASSES_ALINHAMENTO = set(ALINHAMENTOS.values())
LINK_SEGURO = re.compile(r"^(https?://|mailto:|tel:|/(?!/)|#)", re.I)
IMAGEM_SEGURA = re.compile(r"^(/uploads/[\w.-]+|https://[^\s\"'<>]+)$", re.I)


class _Limpador(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.saida: list[str] = []
        self.pilha: list[str] = []
        self.ignorando: list[str] = []

    def _fechar_ate(self, tag):
        while self.pilha:
            aberta = self.pilha.pop()
            self.saida.append(f"</{aberta}>")
            if aberta == tag:
                break

    def handle_starttag(self, tag, attrs):
        if tag in DESCARTAR_CONTEUDO:
            self.ignorando.append(tag)
            return
        if self.ignorando:
            return
        tag = SINONIMOS.get(tag, tag)
        if tag not in PERMITIDAS:
            return
        attrs = {k: (v or "") for k, v in attrs}
        extra = ""
        if tag == "a":
            href = attrs.get("href", "").strip()
            if not LINK_SEGURO.match(href):
                return
            extra = f' href="{escape(href)}"'
            if href.lower().startswith("http"):
                extra += ' target="_blank" rel="noopener noreferrer"'
        elif tag == "img":
            src = attrs.get("src", "").strip()
            if not IMAGEM_SEGURA.match(src):
                return
            extra = f' src="{escape(src)}" alt="{escape(attrs.get("alt", ""))}" loading="lazy"'
        elif tag in {"p", "h2", "h3", "h4"}:
            classe = next((c for c in attrs.get("class", "").split() if c in CLASSES_ALINHAMENTO), None)
            estilo = re.search(r"text-align\s*:\s*(left|center|right)", attrs.get("style", ""), re.I)
            if estilo:
                classe = ALINHAMENTOS[estilo.group(1).lower()]
            elif attrs.get("align", "").lower() in ALINHAMENTOS:
                classe = ALINHAMENTOS[attrs["align"].lower()]
            if classe:
                extra = f' class="{classe}"'
        # Um bloco novo encerra o parágrafo aberto (HTML não permite aninhar).
        if tag in BLOCOS and "p" in self.pilha:
            self._fechar_ate("p")
        if tag == "li" and "li" in self.pilha:
            ultimo_li = len(self.pilha) - 1 - self.pilha[::-1].index("li")
            if not {"ul", "ol"} & set(self.pilha[ultimo_li + 1:]):
                self._fechar_ate("li")
        self.saida.append(f"<{tag}{extra}>")
        if tag not in VAZIAS:
            self.pilha.append(tag)

    def handle_endtag(self, tag):
        if self.ignorando:
            if tag == self.ignorando[-1]:
                self.ignorando.pop()
            return
        tag = SINONIMOS.get(tag, tag)
        if tag in self.pilha:
            self._fechar_ate(tag)

    def handle_data(self, data):
        if not self.ignorando:
            self.saida.append(escape(data, quote=False))


def higienizar(html: str) -> str:
    limpador = _Limpador()
    limpador.feed(html or "")
    limpador.close()
    while limpador.pilha:
        limpador.saida.append(f"</{limpador.pilha.pop()}>")
    resultado = "".join(limpador.saida)
    resultado = re.sub(r"<(p|h2|h3|h4)( class=\"[\w-]+\")?>(\s|\xa0|<br>)*</\1>", "", resultado)
    return resultado.strip()


def texto_puro(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()
