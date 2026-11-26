"""Upload seguro: valida o arquivo como imagem e o regrava antes de salvar."""
import secrets
from pathlib import Path

from flask import current_app
from PIL import Image, ImageOps, UnidentifiedImageError

FORMATOS = {"JPEG", "PNG", "WEBP", "GIF"}
LADO_MAXIMO = 1600
PIXELS_MAXIMOS = 40_000_000


class ImagemInvalida(ValueError):
    pass


def salvar_imagem(arquivo) -> str:
    """Salva o upload em uploads/ e devolve o nome gerado."""
    try:
        img = Image.open(arquivo.stream)
        if img.format not in FORMATOS:
            raise ImagemInvalida("Formato não aceito. Use JPG, PNG, WEBP ou GIF.")
        if img.width * img.height > PIXELS_MAXIMOS:
            raise ImagemInvalida("A imagem tem resolução grande demais.")
        img = ImageOps.exif_transpose(img)  # respeita a orientação do celular
        img.load()
    except ImagemInvalida:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError,
            Image.DecompressionBombError) as erro:
        raise ImagemInvalida("O arquivo enviado não é uma imagem válida.") from erro

    transparente = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
    img = img.convert("RGBA" if transparente else "RGB")
    img.thumbnail((LADO_MAXIMO, LADO_MAXIMO), Image.LANCZOS)
    # Regravar remove metadados (como GPS) e qualquer conteúdo escondido.
    nome = f"{secrets.token_hex(12)}.{'png' if transparente else 'jpg'}"
    destino = Path(current_app.config["PASTA_UPLOADS"]) / nome
    if transparente:
        img.save(destino, optimize=True)
    else:
        img.save(destino, quality=85, optimize=True, progressive=True)
    return nome


def apagar_se_orfa(nome: str, conexao):
    """Remove um arquivo de uploads/ que nenhuma notícia utiliza mais."""
    if not nome:
        return
    usado = conexao.execute(
        "SELECT 1 FROM noticias WHERE capa = ? OR instr(conteudo, ?) > 0 LIMIT 1",
        (nome, f"/uploads/{nome}"),
    ).fetchone()
    if not usado:
        (Path(current_app.config["PASTA_UPLOADS"]) / Path(nome).name).unlink(missing_ok=True)
