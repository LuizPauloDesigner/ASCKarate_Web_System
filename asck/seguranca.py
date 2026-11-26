"""Autenticação por sessão, proteção CSRF e limite de tentativas de login."""
import secrets
import time
from collections import defaultdict
from functools import wraps
from urllib.parse import urlsplit

from flask import Flask, abort, current_app, g, redirect, request, session, url_for
from markupsafe import Markup
from werkzeug.security import check_password_hash, generate_password_hash

from . import db

TENTATIVAS_MAX = 5
JANELA_SEGUNDOS = 5 * 60
# Hash descartável: mantém o tempo de resposta igual quando o login não existe.
_HASH_FALSO = generate_password_hash("senha-inexistente")


def token_csrf() -> str:
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


def campo_csrf() -> Markup:
    return Markup('<input type="hidden" name="_csrf" value="{}">').format(token_csrf())


def usuario_atual():
    if "usuario" not in g:
        uid = session.get("uid")
        g.usuario = db.um("SELECT * FROM usuarios WHERE id = ?", (uid,)) if uid else None
        # Sessões antigas caem quando a senha é trocada.
        if g.usuario and session.get("marca") != g.usuario["senha_hash"][-16:]:
            g.usuario = None
            session.clear()
    return g.usuario


def _tentativas() -> dict:
    return current_app.extensions.setdefault("tentativas_login", defaultdict(list))


def autenticar(login: str, senha: str):
    """Retorna (usuario, erro). Bloqueia o IP após várias falhas seguidas."""
    ip = request.remote_addr or "?"
    agora = time.time()
    falhas = _tentativas()[ip] = [t for t in _tentativas()[ip] if agora - t < JANELA_SEGUNDOS]
    if len(falhas) >= TENTATIVAS_MAX:
        return None, "Muitas tentativas. Aguarde alguns minutos e tente novamente."
    usuario = db.um("SELECT * FROM usuarios WHERE login = ?", (login.strip(),))
    correta = check_password_hash(usuario["senha_hash"] if usuario else _HASH_FALSO, senha)
    if not usuario or not correta:
        falhas.append(agora)
        return None, "Login ou senha inválidos."
    falhas.clear()
    return usuario, None


def entrar(usuario):
    session.clear()  # evita fixação de sessão
    session.permanent = True
    session["uid"] = usuario["id"]
    session["marca"] = usuario["senha_hash"][-16:]
    g.pop("usuario", None)


def destino_seguro(destino: str | None, padrao: str) -> str:
    """Só aceita redirecionamento para caminhos internos."""
    if destino and destino.startswith("/") and not destino.startswith("//") and "\\" not in destino:
        partes = urlsplit(destino)
        if not partes.scheme and not partes.netloc:
            return destino
    return padrao


def exige_admin(view):
    @wraps(view)
    def protegida(*args, **kwargs):
        usuario = usuario_atual()
        if usuario is None:
            return redirect(url_for("admin.login", proximo=request.path))
        if usuario["papel"] != "admin":
            abort(403)
        return view(*args, **kwargs)

    return protegida


def iniciar_app(app: Flask):
    app.jinja_env.globals["campo_csrf"] = campo_csrf
    app.jinja_env.globals["token_csrf"] = token_csrf

    @app.before_request
    def verificar_csrf():
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            enviado = request.form.get("_csrf") or request.headers.get("X-CSRF-Token", "")
            esperado = session.get("_csrf", "")
            if not esperado or not secrets.compare_digest(enviado.encode(), esperado.encode()):
                abort(400)
