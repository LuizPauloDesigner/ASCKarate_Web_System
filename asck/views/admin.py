"""Painel administrativo (/admin)."""
import csv
import io
from datetime import date

from flask import (Blueprint, Response, abort, flash, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from .. import db, imagens, noticias, seguranca
from ..higienizar import higienizar, texto_puro
from ..seguranca import exige_admin

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.after_request
def sem_cache(resposta):
    resposta.headers["Cache-Control"] = "no-store"
    return resposta


@bp.route("/login", methods=["GET", "POST"])
def login():
    erro = None
    if request.method == "POST":
        usuario, erro = seguranca.autenticar(request.form.get("login", ""),
                                             request.form.get("senha", ""))
        if usuario and usuario["papel"] != "admin":
            usuario, erro = None, "Esta conta não tem acesso administrativo."
        if usuario:
            seguranca.entrar(usuario)
            return redirect(seguranca.destino_seguro(request.args.get("proximo"),
                                                     url_for("admin.painel")))
    return render_template("admin/login.html", erro=erro)


@bp.post("/sair")
def sair():
    session.clear()
    return redirect(url_for("admin.login"))


@bp.route("/")
@exige_admin
def painel():
    totais = db.um("""
        SELECT COALESCE(SUM(status = 'publicado'), 0) AS publicadas,
               COALESCE(SUM(status = 'rascunho'), 0)  AS rascunhos,
               (SELECT COUNT(*) FROM inscritos)       AS inscritos,
               (SELECT COUNT(*) FROM mensagens)       AS mensagens
        FROM noticias""")
    ultimas = db.consultar("SELECT * FROM noticias ORDER BY atualizado_em DESC, id DESC LIMIT 5")
    return render_template("admin/painel.html", totais=totais, ultimas=ultimas)


@bp.route("/noticias")
@exige_admin
def listar():
    busca = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    filtros, args = [], []
    if busca:
        filtros.append("titulo LIKE ? ESCAPE '\\'")
        escapada = busca.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        args.append(f"%{escapada}%")
    if status in ("publicado", "rascunho"):
        filtros.append("status = ?")
        args.append(status)
    itens, pagina, paginas = noticias.paginar(
        request.args.get("pagina", 1, type=int), 15, filtros, args)
    return render_template("admin/listar.html", noticias=itens, pagina=pagina,
                           paginas=paginas, q=busca, status=status)


def _buscar(noticia_id: int):
    item = db.um("SELECT * FROM noticias WHERE id = ?", (noticia_id,))
    if item is None:
        abort(404)
    return item


def _formulario(atual=None):
    """Exibe e processa o formulário de criação/edição."""
    if atual:
        dados = dict(atual)
    else:
        dados = {"id": None, "titulo": "", "categoria": "", "resumo": "", "conteudo": "",
                 "capa": "", "status": "rascunho", "data_publicacao": date.today().isoformat()}
    erros = {}

    if request.method == "POST":
        f = request.form
        dados.update(
            titulo=" ".join(f.get("titulo", "").split()),
            categoria=f.get("categoria", ""),
            data_publicacao=f.get("data_publicacao", ""),
            resumo=" ".join(f.get("resumo", "").split()),
            conteudo=higienizar(f.get("conteudo", "")),
            status="publicado" if f.get("acao") == "publicar" else "rascunho",
        )
        if not 3 <= len(dados["titulo"]) <= 160:
            erros["titulo"] = "O título deve ter entre 3 e 160 caracteres."
        if dados["categoria"] not in noticias.CATEGORIAS:
            erros["categoria"] = "Escolha uma categoria."
        try:
            dados["data_publicacao"] = date.fromisoformat(dados["data_publicacao"]).isoformat()
        except ValueError:
            erros["data_publicacao"] = "Informe uma data válida."
        if not 10 <= len(dados["resumo"]) <= 280:
            erros["resumo"] = "O resumo deve ter entre 10 e 280 caracteres."
        if not texto_puro(dados["conteudo"]) and "<img" not in dados["conteudo"]:
            erros["conteudo"] = "Escreva o conteúdo da notícia."

        arquivo = request.files.get("capa")
        enviou_capa = bool(arquivo and arquivo.filename)
        capa_antiga = atual["capa"] if atual else ""
        if dados["status"] == "publicado" and not (enviou_capa or capa_antiga):
            erros["capa"] = "Envie uma imagem de capa para publicar."
        # A imagem só é gravada se o restante do formulário estiver correto.
        if enviou_capa and not erros:
            try:
                dados["capa"] = imagens.salvar_imagem(arquivo)
            except imagens.ImagemInvalida as erro:
                erros["capa"] = str(erro)

        if not erros:
            campos = ("titulo", "categoria", "data_publicacao", "capa", "resumo", "conteudo", "status")
            valores = [dados[c] for c in campos]
            if atual:
                # O endereço de uma notícia já publicada não muda (links continuam válidos).
                slug = (atual["slug"] if atual["status"] == "publicado"
                        else noticias.slug_unico(dados["titulo"], atual["id"]))
                db.executar(
                    f"UPDATE noticias SET {', '.join(c + ' = ?' for c in campos)}, slug = ?, "
                    "atualizado_em = datetime('now') WHERE id = ?",
                    [*valores, slug, atual["id"]])
                noticia_id = atual["id"]
                if capa_antiga != dados["capa"]:
                    imagens.apagar_se_orfa(capa_antiga, db.conectar())
            else:
                noticia_id = db.executar(
                    f"INSERT INTO noticias ({', '.join(campos)}, slug) "
                    f"VALUES ({', '.join('?' * len(campos))}, ?)",
                    [*valores, noticias.slug_unico(dados["titulo"])]).lastrowid
            flash("Notícia publicada!" if dados["status"] == "publicado"
                  else "Rascunho salvo.", "success")
            return redirect(url_for("admin.editar", noticia_id=noticia_id))

    return render_template("admin/formulario.html", n=dados, erros=erros,
                           categorias=noticias.CATEGORIAS, original=atual)


@bp.route("/noticias/nova", methods=["GET", "POST"])
@exige_admin
def nova():
    return _formulario()


@bp.route("/noticias/<int:noticia_id>/editar", methods=["GET", "POST"])
@exige_admin
def editar(noticia_id):
    return _formulario(_buscar(noticia_id))


@bp.post("/noticias/<int:noticia_id>/status")
@exige_admin
def alternar_status(noticia_id):
    item = _buscar(noticia_id)
    novo = "rascunho" if item["status"] == "publicado" else "publicado"
    if novo == "publicado" and not item["capa"]:
        flash("Adicione uma imagem de capa antes de publicar.", "danger")
    else:
        db.executar("UPDATE noticias SET status = ?, atualizado_em = datetime('now') WHERE id = ?",
                    (novo, noticia_id))
        flash(f"“{item['titulo']}” agora está como {novo}.", "success")
    return redirect(seguranca.destino_seguro(request.form.get("voltar"), url_for("admin.listar")))


@bp.post("/noticias/<int:noticia_id>/excluir")
@exige_admin
def excluir(noticia_id):
    item = _buscar(noticia_id)
    db.executar("DELETE FROM noticias WHERE id = ?", (noticia_id,))
    arquivos = {item["capa"]} | {p.split('"')[0] for p in item["conteudo"].split('src="/uploads/')[1:]}
    for nome in arquivos:
        imagens.apagar_se_orfa(nome, db.conectar())
    flash(f"Notícia “{item['titulo']}” excluída.", "success")
    return redirect(seguranca.destino_seguro(request.form.get("voltar"), url_for("admin.listar")))


@bp.post("/upload")
@exige_admin
def upload():
    """Imagens inseridas no meio do texto pelo editor."""
    arquivo = request.files.get("imagem")
    if not arquivo or not arquivo.filename:
        return jsonify(erro="Nenhum arquivo enviado."), 400
    try:
        nome = imagens.salvar_imagem(arquivo)
    except imagens.ImagemInvalida as erro:
        return jsonify(erro=str(erro)), 400
    return jsonify(url=url_for("uploads", nome=nome))


@bp.route("/contatos")
@exige_admin
def contatos():
    return render_template(
        "admin/contatos.html",
        mensagens=db.consultar("SELECT * FROM mensagens ORDER BY id DESC LIMIT 200"),
        inscritos=db.consultar("SELECT * FROM inscritos ORDER BY id DESC"))


@bp.route("/inscritos.csv")
@exige_admin
def exportar_inscritos():
    def seguro(valor):  # impede que planilhas interpretem o texto como fórmula
        return "'" + valor if valor.startswith(("=", "+", "-", "@", "\t", "\r")) else valor

    saida = io.StringIO()
    escritor = csv.writer(saida, delimiter=";")
    escritor.writerow(["Nome", "E-mail", "Inscrito em (UTC)"])
    for i in db.consultar("SELECT * FROM inscritos ORDER BY id"):
        escritor.writerow([seguro(i["nome"]), seguro(i["email"]), i["criado_em"]])
    return Response("﻿" + saida.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=inscritos.csv"})


@bp.route("/senha", methods=["GET", "POST"])
@exige_admin
def senha():
    erro = None
    if request.method == "POST":
        usuario = seguranca.usuario_atual()
        nova_senha = request.form.get("nova", "")
        if not check_password_hash(usuario["senha_hash"], request.form.get("atual", "")):
            erro = "A senha atual não confere."
        elif len(nova_senha) < 8:
            erro = "A nova senha precisa ter pelo menos 8 caracteres."
        elif nova_senha != request.form.get("confirmacao", ""):
            erro = "A confirmação não corresponde à nova senha."
        else:
            db.executar("UPDATE usuarios SET senha_hash = ?, senha_padrao = 0 WHERE id = ?",
                        (generate_password_hash(nova_senha), usuario["id"]))
            seguranca.entrar(db.um("SELECT * FROM usuarios WHERE id = ?", (usuario["id"],)))
            flash("Senha alterada com sucesso.", "success")
            return redirect(url_for("admin.painel"))
    return render_template("admin/senha.html", erro=erro)
