"""Gera as ilustrações de demonstração (capas, slides, cartões e banner).

As artes são originais e servem de reserva até a ASCK enviar fotos próprias.
Requer, só para este script:  pip install playwright && playwright install chromium
Uso:  python ferramentas/gerar_ilustracoes.py
"""
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

IMG = Path(__file__).resolve().parent.parent / "asck" / "static" / "img"
VERDE, VERMELHO = "#2e7532", "#c00000"


def data_uri(nome, tipo):
    return f"data:image/{tipo};base64," + base64.b64encode((IMG / nome).read_bytes()).decode()


def faixa(x, y, cor, largura=520, giro=0):
    """Faixa (obi) dobrada, com costuras."""
    costuras = "".join(
        f'<path d="M0 {i} H{largura}" stroke="rgba(0,0,0,.22)" stroke-width="2" fill="none"/>'
        for i in (11, 22, 33, 44))
    return (f'<g transform="translate({x} {y}) rotate({giro})">'
            f'<rect width="{largura}" height="56" rx="8" fill="{cor}" stroke="rgba(255,255,255,.28)" stroke-width="2"/>'
            f'{costuras}</g>')


def medalha(x, y, r, cor, numero):
    return (f'<g transform="translate({x} {y})">'
            f'<path d="M-{r*.75} -{r*2.6} L-{r*.1} -{r*2.6} L{r*.35} -{r*.7} L-{r*.35} -{r*.5}Z" fill="{VERMELHO}"/>'
            f'<path d="M{r*.75} -{r*2.6} L{r*.1} -{r*2.6} L-{r*.35} -{r*.7} L{r*.35} -{r*.5}Z" fill="{VERDE}"/>'
            f'<circle r="{r}" fill="{cor}"/><circle r="{r*.76}" fill="none" stroke="rgba(255,255,255,.65)" stroke-width="6"/>'
            f'<text y="{r*.33}" text-anchor="middle" font-size="{r*.95}" font-weight="800" fill="rgba(0,0,0,.55)" font-family="Montserrat">{numero}</text></g>')


def tatame(y, w, h):
    """Piso de dojô em perspectiva."""
    cores = [VERMELHO, "#1f1f1f", VERDE]
    saida, topo = [], y
    alturas = [h * f for f in (.12, .18, .28, .42)]
    for linha, alt in enumerate(alturas):
        colunas = 9
        for c in range(-3, colunas + 3):
            def px(col, yy):
                escala = .45 + .85 * (yy - y) / h
                return w / 2 + (col - colunas / 2) * (w / colunas) * escala * 1.25
            pts = [(px(c, topo), topo), (px(c + 1, topo), topo),
                   (px(c + 1, topo + alt), topo + alt), (px(c, topo + alt), topo + alt)]
            borda = linha == 0 or c <= 0 or c >= colunas - 1
            cor = cores[0] if borda else cores[2 if (c + linha) % 2 else 1]
            saida.append(f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{cor}" stroke="#0d0d0d" stroke-width="3"/>')
        topo += alt
    return "".join(saida)


def enso(x, y, r, cor, espessura):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{cor}" stroke-width="{espessura}" '
            f'stroke-linecap="round" stroke-dasharray="{r*5.5} {r*2}" transform="rotate(-60 {x} {y})"/>')


def kanji(texto, x, y, tam, cor="rgba(255,255,255,.12)", vertical=False):
    estilo = 'style="writing-mode:vertical-rl"' if vertical else ""
    return (f'<text x="{x}" y="{y}" font-size="{tam}" font-weight="900" fill="{cor}" '
            f'font-family="Noto Serif CJK JP, Noto Sans CJK JP, serif" text-anchor="middle" {estilo}>{texto}</text>')


def cena(w, h, c1, c2, corpo):
    listras = "".join(
        f'<path d="M{x} 0 l{h*.8} {h}" stroke="rgba(255,255,255,.035)" stroke-width="{40 + (x % 3) * 20}"/>'
        for x in range(-int(h), w, 170))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#g)"/>{listras}{corpo}</svg>')


def cenas():
    W, H = 1200, 750
    karateka = data_uri("karateka.jpg", "jpeg")
    brasao = data_uri("brasao.png", "png")
    s = {}
    # Capas das notícias
    s["seed/campeonato"] = cena(W, H, "#141414", "#5c0b0b",
        kanji("試合", 600, 520, 430) + medalha(360, 480, 105, "#c9ced6", 2) +
        medalha(840, 500, 95, "#c8854a", 3) + medalha(600, 440, 145, "#e7b62f", 1))
    s["seed/exame"] = cena(W, H, "#1b1b1b", "#12361a",
        kanji("昇級", 600, 500, 420) +
        "".join(faixa(210 + i * 28, 150 + i * 78, c, 720, -4) for i, c in
                enumerate(["#f4f4f4", "#f2cf1d", VERMELHO, "#e8761c", "#2f8f3a", "#6d4427"])))
    s["seed/seminario"] = cena(W, H, "#232323", "#0e0e0e",
        f'<circle cx="600" cy="230" r="165" fill="{VERMELHO}"/>' + kanji("道場", 600, 285, 150, "#fff") +
        tatame(430, W, 320))
    s["seed/institucional"] = cena(W, H, "#5e0000", "#b30d0d",
        enso(600, 375, 285, "rgba(0,0,0,.55)", 52) + kanji("空手道", 600, 450, 200, "#fff"))
    s["seed/social"] = cena(W, H, "#0f3d16", "#3d8f3f",
        enso(600, 375, 270, "rgba(255,255,255,.2)", 36) + kanji("礼", 600, 495, 340, "#fff") +
        "".join(faixa(x, 640, c, 330) for x, c in [(60, "#f4f4f4"), (435, "#f2cf1d"), (810, VERMELHO)]))
    s["seed/kata"] = cena(W, H, "#101010", "#33231b",
        f'<circle cx="840" cy="300" r="210" fill="{VERMELHO}"/>' + kanji("型", 420, 520, 430, "#fff") +
        faixa(-40, 610, "#080808", 1300, -3))
    # Slides do carrossel (a legenda fica à esquerda/embaixo)
    S, T = 1920, 720
    s["slide-1"] = cena(S, T, "#101010", "#4a0808",
        '<polygon points="1060,0 1920,0 1920,720 860,720" fill="#f4f5f5"/>'
        f'<polygon points="1030,0 1060,0 860,720 830,720" fill="{VERMELHO}"/>'
        f'<image href="{karateka}" x="1170" y="20" width="560" height="750" style="mix-blend-mode:multiply"/>' +
        kanji("空手道", 560, 330, 220))
    s["slide-2"] = cena(S, T, "#151515", "#0f3a17",
        kanji("試合", 640, 480, 420) + medalha(1290, 470, 110, "#c9ced6", 2) +
        medalha(1730, 490, 100, "#c8854a", 3) + medalha(1510, 420, 155, "#e7b62f", 1))
    s["slide-3"] = cena(S, T, "#4f0000", "#151515",
        enso(1440, 350, 270, "rgba(255,255,255,.14)", 40) +
        f'<image href="{brasao}" x="1230" y="120" width="420" height="460"/>' + kanji("道", 600, 540, 520))
    # Cartões institucionais
    C, D = 900, 560
    s["cartao-dojos"] = cena(C, D, "#242424", "#101010",
        f'<circle cx="450" cy="165" r="115" fill="{VERMELHO}"/>' + kanji("道場", 450, 205, 105, "#fff") + tatame(300, C, 260))
    s["cartao-calendario"] = cena(C, D, "#12391a", "#2e7532",
        '<g transform="translate(200 90)"><rect width="500" height="390" rx="22" fill="#fff"/>'
        f'<path d="M0 22 Q0 0 22 0 H478 Q500 0 500 22 V90 H0Z" fill="{VERMELHO}"/>' +
        "".join(f'<rect x="{x}" y="-26" width="22" height="62" rx="11" fill="#222"/>' for x in (90, 388)) +
        "".join(f'<rect x="{38 + c*88}" y="{118 + l*64}" width="66" height="46" rx="8" fill="{VERDE if (l, c) == (1, 3) else (VERMELHO if (l, c) == (2, 1) else "#e4e4e4")}"/>'
                for l in range(4) for c in range(5)) + "</g>")
    s["cartao-historia"] = cena(C, D, "#6a0505", "#1a0505",
        f'<circle cx="450" cy="280" r="200" fill="{VERMELHO}"/>' +
        kanji("松濤館", 450, 335, 150, "#fff"))
    # Banner das páginas internas
    s["banner"] = cena(1920, 420, "#2a2a2a", "#0c0c0c",
        enso(1560, 210, 165, "rgba(192,0,0,.75)", 30) + kanji("空手道", 1050, 300, 240, "rgba(255,255,255,.16)"))
    return s


def main():
    (IMG / "seed").mkdir(exist_ok=True)
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        pagina = navegador.new_page()
        for nome, svg in cenas().items():
            largura = int(svg.split('width="')[1].split('"')[0])
            altura = int(svg.split('height="')[1].split('"')[0])
            pagina.set_viewport_size({"width": largura, "height": altura})
            pagina.set_content(f"<style>html,body{{margin:0}}svg{{display:block}}</style>{svg}")
            pagina.wait_for_load_state("load")
            pagina.wait_for_timeout(150)
            pagina.screenshot(path=str(IMG / f"{nome}.jpg"), type="jpeg", quality=84)
            print("ok", nome)
        navegador.close()


if __name__ == "__main__":
    main()
