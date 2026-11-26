"""Páginas públicas, newsletter, contato e área do associado."""
import re

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from .. import conteudo, db, noticias, seguranca

bp = Blueprint("publico", __name__)
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")


def _campo(nome: str, limite: int) -> str:
    return request.form.get(nome, "").strip()[:limite]


@bp.route("/")
def inicio():
    return render_template("publico/inicio.html", noticias=noticias.recentes(6),
                           slides=conteudo.SLIDES, cartoes=conteudo.CARTOES)


@bp.route("/noticias")
def lista_noticias():
    categoria = request.args.get("categoria", "")
    filtros, args = ["status = 'publicado'"], []
    if categoria in noticias.CATEGORIAS:
        filtros.append("categoria = ?")
        args.append(categoria)
    else:
        categoria = ""
    itens, pagina, paginas = noticias.paginar(
        request.args.get("pagina", 1, type=int), 9, filtros, args)
    return render_template("publico/noticias.html", noticias=itens, categoria=categoria,
                           categorias=noticias.CATEGORIAS, pagina=pagina, paginas=paginas)


@bp.route("/noticias/<slug>")
def noticia(slug):
    item = db.um("SELECT * FROM noticias WHERE slug = ?", (slug,))
    usuario = seguranca.usuario_atual()
    eh_admin = bool(usuario and usuario["papel"] == "admin")
    # Rascunhos só são visíveis (como pré-visualização) para administradores.
    if item is None or (item["status"] != "publicado" and not eh_admin):
        abort(404)
    return render_template("publico/noticia.html", noticia=item,
                           outras=noticias.recentes(3, excluir_id=item["id"]))


@bp.route("/pagina/<slug>")
def pagina(slug):
    dados = conteudo.PAGINAS.get(slug)
    if dados is None:
        abort(404)
    return render_template("publico/pagina.html", pagina=dados)


@bp.route("/contato", methods=["GET", "POST"])
def contato():
    associar = (request.values.get("assunto") == "associacao")
    assunto = "Quero me associar" if associar else "Contato"
    dados = {c: "" for c in ("nome", "email", "telefone", "mensagem")}
    erros = []
    if request.method == "POST":
        if request.form.get("site"):  # armadilha para robôs: campo invisível
            return redirect(url_for("publico.contato"))
        dados = {"nome": _campo("nome", 100), "email": _campo("email", 150),
                 "telefone": _campo("telefone", 30), "mensagem": _campo("mensagem", 3000)}
        if not dados["nome"]:
            erros.append("Informe seu nome.")
        if not EMAIL.match(dados["email"]):
            erros.append("Informe um e-mail válido.")
        if not dados["mensagem"]:
            erros.append("Escreva sua mensagem.")
        if not erros:
            db.executar(
                "INSERT INTO mensagens (assunto, nome, email, telefone, mensagem) VALUES (?,?,?,?,?)",
                (assunto, dados["nome"], dados["email"], dados["telefone"], dados["mensagem"]))
            flash("Mensagem registrada! Entraremos em contato.", "success")
            return redirect(url_for("publico.contato", assunto="associacao" if associar else None))
    return render_template("publico/contato.html", associar=associar, dados=dados, erros=erros)


@bp.post("/newsletter")
def newsletter():
    nome, email = _campo("nome", 100), _campo("email", 150)
    if not nome or not EMAIL.match(email):
        flash("Informe nome e um e-mail válido para assinar.", "newsletter-danger")
    else:
        db.executar("INSERT OR IGNORE INTO inscritos (nome, email) VALUES (?, ?)", (nome, email))
        flash("Inscrição registrada. Obrigado!", "newsletter-success")
    voltar = seguranca.destino_seguro(request.form.get("voltar"), url_for("publico.inicio"))
    return redirect(voltar + "#newsletter")


@bp.route("/associados", methods=["GET", "POST"])
def associados():
    """Recebe o formulário do cabeçalho e mostra a área do associado."""
    erro = None
    if request.method == "POST":
        usuario, erro = seguranca.autenticar(request.form.get("login", ""),
                                             request.form.get("senha", ""))
        if usuario:
            seguranca.entrar(usuario)
            destino = "admin.painel" if usuario["papel"] == "admin" else "publico.associados"
            return redirect(url_for(destino))
    return render_template("publico/associados.html", erro=erro)


@bp.post("/sair")
def sair():
    session.clear()
    flash("Você saiu da sua conta.", "success")
    return redirect(url_for("publico.inicio"))
