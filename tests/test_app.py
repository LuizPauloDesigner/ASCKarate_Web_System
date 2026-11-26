"""Testes automatizados.  Uso:  pip install pytest && python -m pytest"""
import io
import re
import sys
from datetime import date
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from asck import conteudo, criar_app  # noqa: E402
from asck.higienizar import higienizar  # noqa: E402


@pytest.fixture
def app(tmp_path):
    return criar_app({"PASTA_DADOS": str(tmp_path), "TESTING": True})


@pytest.fixture
def cliente(app):
    return app.test_client()


def token(cliente, url="/contato"):
    html = cliente.get(url).get_data(as_text=True)
    return re.search(r'name="_csrf" value="([^"]+)"', html).group(1)


def entrar(cliente, login="admin", senha="asck@2026"):
    return cliente.post("/admin/login", data={"_csrf": token(cliente, "/admin/login"),
                                              "login": login, "senha": senha})


def imagem(formato="PNG"):
    saida = io.BytesIO()
    Image.new("RGB", (800, 500), "red").save(saida, formato)
    saida.seek(0)
    return saida


def dados_noticia(cliente, **extra):
    dados = {"_csrf": token(cliente), "titulo": "Notícia de Teste", "categoria": "Eventos",
             "data_publicacao": date.today().isoformat(), "resumo": "Resumo da notícia de teste.",
             "conteudo": "<p>Corpo da notícia.</p>", "acao": "publicar",
             "capa": (imagem(), "capa.png")}
    dados.update(extra)
    return dados


def grade(cliente):
    html = cliente.get("/").get_data(as_text=True)
    trecho = html.split('id="grade-noticias"')[1].split("</section>")[0]
    return re.findall(r'<h3 class="card-title">(.*?)</h3>', trecho)


def linha(app, sql, *args):
    from asck import db
    with app.app_context():
        r = db.um(sql, args)
        return dict(r) if r else None


# ---------------------------------------------------------------- site público
def test_inicio_tem_seis_noticias_em_ordem(app, cliente):
    from asck import noticias
    assert len(grade(cliente)) == 6
    with app.app_context():
        datas = [n["data_publicacao"] for n in noticias.recentes()]
    assert datas == sorted(datas, reverse=True)


def test_todos_os_links_do_menu_e_paginas_abrem(app, cliente):
    from flask import url_for
    destinos = []
    for _, destino, filhos in conteudo.MENU:
        destinos += [destino] + [f[1] for f in filhos]
    destinos += [conteudo.p(s) for s in conteudo.PAGINAS]
    with app.test_request_context():
        urls = {url_for(d[0], **d[1]) for d in destinos}
    for url in urls:
        assert cliente.get(url).status_code == 200, url


def test_imagens_referenciadas_existem(cliente):
    for pagina in ["/", "/noticias", "/pagina/historia-do-karate"]:
        html = cliente.get(pagina).get_data(as_text=True)
        for url in re.findall(r'(?:src="|url\(\')(/(?:static|uploads)/[^"\']+)', html):
            assert cliente.get(url).status_code == 200, url


def test_newsletter_e_contato_gravam(app, cliente):
    cliente.post("/newsletter", data={"_csrf": token(cliente), "nome": "Ana", "email": "ana@exemplo.com"})
    cliente.post("/contato", data={"_csrf": token(cliente), "assunto": "associacao", "nome": "Ana",
                                   "email": "ana@exemplo.com", "mensagem": "Olá"})
    assert linha(app, "SELECT * FROM inscritos")["email"] == "ana@exemplo.com"
    assert linha(app, "SELECT * FROM mensagens")["assunto"] == "Quero me associar"


def test_newsletter_nao_redireciona_para_fora(cliente):
    r = cliente.post("/newsletter", data={"_csrf": token(cliente), "nome": "A",
                                          "email": "a@b.com", "voltar": "//mal.example"})
    assert r.headers["Location"] == "/#newsletter"


# ---------------------------------------------------------------- segurança
@pytest.mark.parametrize("url", ["/admin/", "/admin/noticias", "/admin/noticias/nova",
                                 "/admin/noticias/1/editar", "/admin/contatos",
                                 "/admin/inscritos.csv", "/admin/senha"])
def test_admin_exige_login(cliente, url):
    r = cliente.get(url)
    assert r.status_code == 302 and "/admin/login" in r.headers["Location"]


def test_associado_nao_acessa_admin(cliente):
    cliente.post("/associados", data={"_csrf": token(cliente), "login": "associado", "senha": "karate123"})
    assert "Olá, Associado" in cliente.get("/associados").get_data(as_text=True)
    assert cliente.get("/admin/").status_code == 403
    assert cliente.post("/admin/noticias/1/excluir", data={"_csrf": token(cliente)}).status_code == 403


def test_post_sem_csrf_e_recusado(cliente):
    entrar(cliente)
    assert cliente.post("/admin/noticias/1/excluir").status_code == 400
    assert cliente.post("/newsletter", data={"nome": "a", "email": "a@b.com"}).status_code == 400


def test_login_bloqueia_apos_cinco_falhas(cliente):
    for _ in range(5):
        entrar(cliente, senha="errada")
    assert "Muitas tentativas" in entrar(cliente).get_data(as_text=True)


def test_trocar_senha(app, cliente):
    entrar(cliente)
    outro = app.test_client()
    entrar(outro)
    r = cliente.post("/admin/senha", data={"_csrf": token(cliente), "atual": "asck@2026",
                                           "nova": "novaSenha123", "confirmacao": "novaSenha123"})
    assert r.status_code == 302
    assert cliente.get("/admin/").status_code == 200
    assert outro.get("/admin/").status_code == 302  # sessão antiga encerrada


@pytest.mark.parametrize("ataque", [
    '<script>alert(1)</script>', '<img src=x onerror=alert(1)>',
    '<a href="javascript:alert(1)">x</a>', '<a href="JaVaScRiPt&#58;alert(1)">x</a>',
    '<a href="//mal.example">x</a>', '<iframe src="https://mal.example"></iframe>',
    '<p onclick="alert(1)" style="position:fixed">x</p>', '<svg><script>alert(1)</script></svg>',
    '<math><mtext><img src=x onerror=alert(1)>', '<<script>script>alert(1)',
    '<img src="data:text/html,alert(1)">', '<!--<img src=x onerror=alert(1)>-->',
])
def test_higienizacao(ataque):
    limpo = higienizar(ataque).lower()
    for proibido in ["<script", "onerror", "onclick", "javascript:", "<iframe", "<svg",
                     "style=", "//mal", "data:"]:
        assert proibido not in limpo, limpo


def test_higienizacao_preserva_formatacao():
    html = ('<h2>T</h2><div style="text-align: center;"><b>a</b> <i>b</i></div>'
            '<ul><li>um<ul><li>dois</li></ul></li></ul><p><a href="https://x.com">l</a></p>'
            '<img src="/uploads/abc.jpg" alt="foto">')
    limpo = higienizar(html)
    assert '<p class="text-center"><strong>a</strong> <em>b</em></p>' in limpo
    assert "<ul><li>um<ul><li>dois</li></ul></li></ul>" in limpo
    assert 'rel="noopener noreferrer"' in limpo and 'src="/uploads/abc.jpg"' in limpo
    assert higienizar(limpo) == limpo


# ---------------------------------------------------------------- CRUD
def test_ciclo_completo_da_noticia(app, cliente):
    entrar(cliente)
    antes = grade(cliente)

    # rascunho não aparece no site
    r = cliente.post("/admin/noticias/nova", data=dados_noticia(cliente, acao="rascunho"))
    assert r.status_code == 302
    n = linha(app, "SELECT * FROM noticias WHERE slug = ?", "noticia-de-teste")
    assert n["status"] == "rascunho" and grade(cliente) == antes
    publico = app.test_client()
    assert publico.get("/noticias/noticia-de-teste").status_code == 404
    assert cliente.get("/noticias/noticia-de-teste").status_code == 200  # prévia

    # publicar: entra em 1º lugar e a grade continua com 6
    cliente.post(f"/admin/noticias/{n['id']}/status", data={"_csrf": token(cliente)})
    depois = grade(cliente)
    assert depois[0] == "Notícia de Teste" and len(depois) == 6 and depois[1:] == antes[:5]
    assert publico.get("/noticias/noticia-de-teste").status_code == 200

    # editar sem reenviar a capa; endereço publicado não muda
    dados = dados_noticia(cliente, titulo="Título Alterado")
    del dados["capa"]
    assert cliente.post(f"/admin/noticias/{n['id']}/editar", data=dados).status_code == 302
    editada = linha(app, "SELECT * FROM noticias WHERE id = ?", n["id"])
    assert editada["titulo"] == "Título Alterado" and editada["slug"] == n["slug"]
    assert editada["capa"] == n["capa"]

    # trocar a capa apaga a antiga
    uploads = Path(app.config["PASTA_UPLOADS"])
    cliente.post(f"/admin/noticias/{n['id']}/editar",
                 data=dados_noticia(cliente, capa=(imagem("JPEG"), "nova.jpg")))
    nova_capa = linha(app, "SELECT capa FROM noticias WHERE id = ?", n["id"])["capa"]
    assert nova_capa != n["capa"] and (uploads / nova_capa).exists() and not (uploads / n["capa"]).exists()

    # excluir
    cliente.post(f"/admin/noticias/{n['id']}/excluir", data={"_csrf": token(cliente)})
    assert grade(cliente) == antes and not (uploads / nova_capa).exists()
    assert publico.get("/noticias/noticia-de-teste").status_code == 404


def test_slug_duplicado(app, cliente):
    entrar(cliente)
    for _ in range(2):
        cliente.post("/admin/noticias/nova", data=dados_noticia(cliente))
    assert linha(app, "SELECT * FROM noticias WHERE slug = 'noticia-de-teste-2'")


@pytest.mark.parametrize("extra", [
    {"titulo": ""}, {"categoria": "Outra"}, {"data_publicacao": "31/02/2026"},
    {"resumo": ""}, {"conteudo": "<p><br></p>"},
    {"capa": (io.BytesIO(b"<?php echo 1; ?>"), "falsa.jpg")},
])
def test_validacao_nao_grava(app, cliente, extra):
    entrar(cliente)
    r = cliente.post("/admin/noticias/nova", data=dados_noticia(cliente, **extra))
    assert r.status_code == 200 and "Nada foi salvo" in r.get_data(as_text=True)
    assert linha(app, "SELECT COUNT(*) AS n FROM noticias")["n"] == 6
    assert len(list(Path(app.config["PASTA_UPLOADS"]).iterdir())) == 6


def test_upload_do_editor(cliente):
    entrar(cliente)
    t = token(cliente)
    r = cliente.post("/admin/upload", data={"imagem": (imagem(), "a.png")}, headers={"X-CSRF-Token": t})
    assert r.status_code == 200 and cliente.get(r.json["url"]).status_code == 200
    r = cliente.post("/admin/upload", data={"imagem": (io.BytesIO(b"oi"), "a.png")}, headers={"X-CSRF-Token": t})
    assert r.status_code == 400


def test_dados_persistem_apos_reiniciar(app, cliente, tmp_path):
    entrar(cliente)
    cliente.post("/admin/noticias/nova", data=dados_noticia(cliente))
    novo = criar_app({"PASTA_DADOS": str(tmp_path), "TESTING": True}).test_client()
    assert grade(novo)[0] == "Notícia de Teste"
