"""Fábrica da aplicação ASCK."""
import os
import secrets
from datetime import date, timedelta
from pathlib import Path

from flask import Flask, render_template, send_from_directory
from werkzeug.middleware.proxy_fix import ProxyFix

from . import conteudo, db, seguranca
from .views import admin, publico

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def _chave_secreta(pasta: Path) -> str:
    """Usa SECRET_KEY do ambiente ou gera uma chave persistente em instance/."""
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    arquivo = pasta / "secret_key"
    if not arquivo.exists():
        arquivo.write_text(secrets.token_hex(32), encoding="utf-8")
    return arquivo.read_text(encoding="utf-8").strip()


def data_br(valor: str) -> str:
    """'2026-11-26' -> '26 nov 2026'."""
    d = date.fromisoformat(valor)
    return f"{d.day:02d} {MESES[d.month - 1]} {d.year}"


def logo_federacao(sigla: str) -> str | None:
    """Caminho do logo oficial, se o arquivo tiver sido colocado em static/img/federacoes/."""
    pasta = Path(__file__).parent / "static" / "img" / "federacoes"
    for extensao in ("svg", "png", "webp", "jpg"):
        if (pasta / f"{sigla}.{extensao}").exists():
            return f"img/federacoes/{sigla}.{extensao}"
    return None


def criar_app(config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=False)
    pasta = Path((config or {}).get("PASTA_DADOS")
                 or os.environ.get("ASCK_DADOS")
                 or Path(__file__).resolve().parent.parent / "instance")
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "uploads").mkdir(exist_ok=True)

    app.config.update(
        PASTA_DADOS=str(pasta),
        BANCO=str(pasta / "asck.db"),
        PASTA_UPLOADS=str(pasta / "uploads"),
        SECRET_KEY=_chave_secreta(pasta),
        MAX_CONTENT_LENGTH=10 * 1024 * 1024,  # 10 MB por envio
        MAX_FORM_MEMORY_SIZE=2 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("ASCK_HTTPS") == "1",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
    )
    app.config.update(config or {})
    # Atrás de um proxy (Nginx, Caddy…), usa o IP e o protocolo reais do visitante.
    if os.environ.get("ASCK_PROXY") == "1":
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    db.iniciar_app(app)
    seguranca.iniciar_app(app)
    app.register_blueprint(publico.bp)
    app.register_blueprint(admin.bp)

    app.jinja_env.filters["data_br"] = data_br

    @app.context_processor
    def globais():
        return {"MENU": conteudo.MENU, "REDES": conteudo.REDES, "ano_atual": date.today().year,
                "usuario": seguranca.usuario_atual(), "logo_federacao": logo_federacao}

    @app.route("/uploads/<path:nome>")
    def uploads(nome):
        return send_from_directory(app.config["PASTA_UPLOADS"], nome, max_age=86400)

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(413)
    def erro(e):
        mensagens = {
            400: "Requisição inválida ou formulário expirado. Volte, recarregue a página e tente de novo.",
            403: "Você não tem permissão para acessar esta página.",
            404: "A página que você procura não foi encontrada.",
            413: "O arquivo enviado é grande demais (limite de 10 MB).",
        }
        return render_template("publico/erro.html", codigo=e.code, mensagem=mensagens[e.code]), e.code

    @app.after_request
    def cabecalhos(resposta):
        resposta.headers.setdefault("X-Content-Type-Options", "nosniff")
        resposta.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        resposta.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return resposta

    return app
