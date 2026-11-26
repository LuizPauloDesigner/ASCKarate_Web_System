"""Regras de negócio das notícias."""
import re
import unicodedata

from . import db

CATEGORIAS = ["Campeonatos", "Eventos", "Institucional", "Exame de Faixa", "Ação Social"]
ORDEM = "ORDER BY data_publicacao DESC, id DESC"


def criar_slug(titulo: str) -> str:
    base = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", base).strip("-")[:80].strip("-") or "noticia"


def slug_unico(titulo: str, ignorar_id: int | None = None) -> str:
    base = slug = criar_slug(titulo)
    numero = 2
    while db.um("SELECT 1 FROM noticias WHERE slug = ? AND id IS NOT ?", (slug, ignorar_id)):
        slug = f"{base}-{numero}"
        numero += 1
    return slug


def recentes(limite: int = 6, excluir_id: int | None = None):
    """Notícias publicadas, da mais recente para a mais antiga."""
    return db.consultar(
        f"SELECT * FROM noticias WHERE status = 'publicado' AND id IS NOT ? {ORDEM} LIMIT ?",
        (excluir_id, limite),
    )


def paginar(pagina: int, por_pagina: int, filtros: list[str], args: list):
    """Lista paginada. Retorna (itens, pagina_atual, total_de_paginas)."""
    onde = f"WHERE {' AND '.join(filtros)}" if filtros else ""
    total = db.um(f"SELECT COUNT(*) AS n FROM noticias {onde}", args)["n"]
    paginas = max(1, -(-total // por_pagina))
    pagina = min(max(1, pagina), paginas)
    itens = db.consultar(
        f"SELECT * FROM noticias {onde} {ORDEM} LIMIT ? OFFSET ?",
        [*args, por_pagina, (pagina - 1) * por_pagina],
    )
    return itens, pagina, paginas
