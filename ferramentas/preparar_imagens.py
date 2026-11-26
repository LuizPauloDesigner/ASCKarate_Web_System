"""Prepara as imagens oficiais da ASCK usadas no cabeçalho.

Uso:  python ferramentas/preparar_imagens.py PASTA_COM_OS_ORIGINAIS

Gera, em asck/static/img/: brasao.png e titulo.png (fundo transparente),
karateka.jpg, fundo-header.jpg e favicon.png.
Só é preciso rodar de novo se as artes originais mudarem.
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

DESTINO = Path(__file__).resolve().parent.parent / "asck" / "static" / "img"


def recortar_fundo_externo(img, tolerancia=40):
    """Torna transparente o branco ligado às bordas (preserva brancos internos)."""
    rgb = img.convert("RGB")
    marcador = (255, 0, 255)
    trabalho = rgb.copy()
    w, h = trabalho.size
    for canto in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if trabalho.getpixel(canto) != marcador:
            ImageDraw.floodfill(trabalho, canto, marcador, thresh=tolerancia)
    r, g, b = trabalho.split()
    fundo = ImageChops.multiply(
        ImageChops.multiply(r.point(lambda v: 255 if v == 255 else 0),
                            g.point(lambda v: 255 if v == 0 else 0)),
        b.point(lambda v: 255 if v == 255 else 0),
    )
    alfa = ImageOps.invert(fundo).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    saida = rgb.convert("RGBA")
    saida.putalpha(alfa)
    return saida.crop(alfa.point(lambda v: 255 if v > 10 else 0).getbbox())


def texto_transparente(img, cor=(40, 40, 40)):
    """Converte texto escuro sobre branco em texto com canal alfa."""
    cinza = img.convert("L")
    alfa = cinza.point(lambda v: max(0, min(255, int((235 - v) * 255 / 175))))
    saida = Image.new("RGBA", img.size, cor + (0,))
    saida.putalpha(alfa)
    return saida.crop(alfa.point(lambda v: 255 if v > 20 else 0).getbbox())


def main(origem):
    origem = Path(origem)
    abrir = lambda chave: Image.open(next(origem.glob(f"*{chave}*"))).convert("RGB")

    brasao = recortar_fundo_externo(abrir("g9g2q8"))
    brasao.thumbnail((420, 420), Image.LANCZOS)
    brasao.save(DESTINO / "brasao.png", optimize=True)

    icone = Image.new("RGBA", (max(brasao.size),) * 2, (0, 0, 0, 0))
    icone.paste(brasao, ((icone.width - brasao.width) // 2, (icone.height - brasao.height) // 2))
    icone.resize((96, 96), Image.LANCZOS).save(DESTINO / "favicon.png")

    titulo = texto_transparente(abrir("bnxlld"))
    titulo.thumbnail((1100, 600), Image.LANCZOS)
    titulo.save(DESTINO / "titulo.png", optimize=True)

    karateka = abrir("5tr2im")
    karateka.thumbnail((600, 800), Image.LANCZOS)
    karateka.save(DESTINO / "karateka.jpg", quality=88, optimize=True)

    abrir("v8ywd6").save(DESTINO / "fundo-header.jpg", quality=85, optimize=True)
    print("Imagens geradas em", DESTINO)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
