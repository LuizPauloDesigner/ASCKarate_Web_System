"""Conteúdo fixo do site: menus, carrossel, cartões e páginas institucionais.

Edite este arquivo para trocar textos. Trechos marcados com PENDENTE precisam
de informações reais da associação antes de o site ir ao ar.
"""


def p(slug):
    return ("publico.pagina", {"slug": slug})


def rota(nome, **args):
    return (nome, args)


# (rótulo, destino, [(rótulo, destino), ...])
MENU = [
    ("Início", rota("publico.inicio"), []),
    ("A Associação", p("historia-asck"), [
        ("História do Karate", p("historia-do-karate")),
        ("História da ASCKarate", p("historia-asck")),
        ("Diretoria", p("diretoria")),
        ("Prêmios", p("premios")),
        ("Documentos", p("documentos")),
        ("Parcerias", p("parcerias")),
        ("Onde Praticar", p("onde-praticar")),
    ]),
    ("Federados", p("lista-de-atletas"), [
        ("Lista de Atletas", p("lista-de-atletas")),
        ("Lista de Atletas OLESC", p("lista-de-atletas-olesc")),
        ("Lista de Atletas JASC", p("lista-de-atletas-jasc")),
        ("Novo Atleta", p("novo-atleta")),
    ]),
    ("Calendários", p("competicoes"), [
        ("Competições", p("competicoes")),
        ("Exames de Faixa", p("exames-de-faixa")),
        ("Cursos e Seminários", p("cursos")),
    ]),
    ("Mídias", rota("publico.lista_noticias"), [
        ("Notícias", rota("publico.lista_noticias")),
        ("Fotos", p("fotos")),
        ("Vídeos", p("videos")),
    ]),
    ("Contato", rota("publico.contato"), []),
]

# Redes sociais — PENDENTE: trocar pelos endereços oficiais da ASCK.
REDES = [
    ("Facebook", "bi-facebook", "f", "https://www.facebook.com/"),
    ("Instagram", "bi-instagram", "Ig", "https://www.instagram.com/"),
    ("YouTube", "bi-youtube", "▶", "https://www.youtube.com/"),
    ("WhatsApp", "bi-whatsapp", "W", "https://wa.me/"),
]

SLIDES = [
    {"imagem": "slide-1.jpg", "titulo": "Karate Shotokan no Sul Catarinense",
     "texto": "Disciplina, respeito e superação para todas as idades.",
     "botao": "Conheça a associação", "destino": p("historia-asck")},
    {"imagem": "slide-2.jpg", "titulo": "Calendário de competições",
     "texto": "Acompanhe os eventos e prepare-se para a temporada.",
     "botao": "Ver calendário", "destino": p("competicoes")},
    {"imagem": "slide-3.jpg", "titulo": "Comece a praticar",
     "texto": "Encontre um dojo e dê o primeiro passo no caminho do karate.",
     "botao": "Onde praticar", "destino": p("onde-praticar")},
]

CARTOES = [
    {"imagem": "cartao-dojos.jpg", "titulo": "Onde Praticar (Dojos)",
     "texto": "Encontre o local de treino mais próximo e agende uma aula experimental.",
     "botao": "Ver dojos", "destino": p("onde-praticar")},
    {"imagem": "cartao-calendario.jpg", "titulo": "Calendário de Competições",
     "texto": "Datas de campeonatos, exames de faixa, cursos e seminários.",
     "botao": "Ver calendário", "destino": p("competicoes")},
    {"imagem": "cartao-historia.jpg", "titulo": "Nossa História",
     "texto": "Conheça a trajetória e os valores da nossa associação.",
     "botao": "Conhecer", "destino": p("historia-asck")},
]


def _pendente(texto):
    return f'<div class="aviso-pendente"><strong>Conteúdo em preparação.</strong> {texto}</div>'


def _pagina(titulo, categoria, corpo):
    return {"titulo": titulo, "categoria": categoria, "html": corpo}


PAGINAS = {
    "historia-do-karate": _pagina("História do Karate", "A Associação", """
<p>O karate tem suas raízes em Okinawa, arquipélago que formava o antigo Reino de Ryukyu e hoje pertence ao Japão. As práticas de combate locais, conhecidas como <em>te</em> (“mão”), desenvolveram-se ao longo de séculos e receberam forte influência das artes marciais chinesas, trazidas pelo intenso intercâmbio comercial e cultural entre as duas regiões.</p>
<h2>Gichin Funakoshi e a chegada ao Japão</h2>
<p>Gichin Funakoshi (1868–1957), professor nascido em Okinawa, é reconhecido como o principal responsável pela difusão do karate no restante do Japão. Em 1922, ele apresentou a arte em Tóquio e passou a ensiná-la em universidades e grupos de estudo. Com o tempo, os ideogramas usados para escrever “karate” passaram a significar “mão vazia”, e o acréscimo de <em>dō</em> (“caminho”) reforçou o sentido de formação pessoal.</p>
<h2>O nome Shotokan</h2>
<p><em>Shōtō</em>, que remete ao som do vento nos pinheiros, era o pseudônimo com que Funakoshi assinava seus poemas. Quando seus alunos construíram um dojo em Tóquio, na segunda metade da década de 1930, o local recebeu o nome de <em>Shōtōkan</em>, “a casa de Shōtō”, que acabou identificando o estilo. Em 1949 foi fundada a Associação Japonesa de Karate (JKA), que teve papel importante na expansão internacional da modalidade.</p>
<h2>Os três pilares do treino</h2>
<ul><li><strong>Kihon:</strong> os fundamentos de bases, defesas, golpes e chutes;</li><li><strong>Kata:</strong> sequências formais que preservam técnicas e princípios;</li><li><strong>Kumite:</strong> a aplicação das técnicas com um parceiro.</li></ul>
<h2>Dojo Kun</h2>
<ol><li>Esforçar-se para a formação do caráter.</li><li>Fidelidade para com o verdadeiro caminho da razão.</li><li>Criar o intuito de esforço.</li><li>Respeito acima de tudo.</li><li>Conter o espírito de agressão.</li></ol>
<h2>O karate no Brasil e no mundo</h2>
<p>No Brasil, a prática chegou com a imigração japonesa, e o ensino organizado do Shotokan ganhou força a partir da década de 1950, especialmente em São Paulo. Hoje o karate é praticado em todos os continentes e estreou no programa olímpico nos Jogos de Tóquio, realizados em 2021.</p>
"""),
    "historia-asck": _pagina("História da ASCKarate", "A Associação",
        "<p>A Associação Sul Catarinense de Karate (ASCK) dedica-se à prática e à divulgação do Karate Shotokan no sul de Santa Catarina.</p>"
        + _pendente("PENDENTE: data e local de fundação, fundadores, marcos e conquistas da associação.")),
    "diretoria": _pagina("Diretoria", "A Associação",
        "<table class='table table-bordered'><thead><tr><th>Cargo</th><th>Nome</th></tr></thead><tbody>"
        + "".join(f"<tr><td>{c}</td><td>A definir</td></tr>" for c in
                  ["Presidente", "Vice-presidente", "Secretário(a)", "Tesoureiro(a)", "Diretor(a) Técnico(a)"])
        + "</tbody></table>" + _pendente("PENDENTE: nomes e mandato da diretoria atual.")),
    "premios": _pagina("Prêmios", "A Associação", _pendente("PENDENTE: títulos e premiações da ASCK.")),
    "documentos": _pagina("Documentos", "A Associação",
        _pendente("PENDENTE: estatuto, regulamentos, atas e fichas para download.")),
    "parcerias": _pagina("Parcerias", "A Associação", _pendente("PENDENTE: empresas e entidades parceiras.")),
    "onde-praticar": _pagina("Onde Praticar", "A Associação",
        "<p>Os dojos filiados à ASCK recebem alunos iniciantes e graduados.</p>"
        + _pendente("PENDENTE: nome, cidade, endereço, horários e professor responsável de cada dojo.")
        + '<p><a href="/contato">Fale conosco</a> para saber qual é o local de treino mais próximo de você.</p>'),
    "lista-de-atletas": _pagina("Lista de Atletas", "Federados",
        _pendente("PENDENTE: relação de atletas federados. Publique dados pessoais somente com autorização (LGPD).")),
    "lista-de-atletas-olesc": _pagina("Lista de Atletas OLESC", "Federados",
        _pendente("PENDENTE: atletas relacionados para a OLESC.")),
    "lista-de-atletas-jasc": _pagina("Lista de Atletas JASC", "Federados",
        _pendente("PENDENTE: atletas relacionados para os JASC.")),
    "novo-atleta": _pagina("Novo Atleta", "Federados",
        '<p>Para federar um novo atleta, <a href="/contato?assunto=associacao">envie seus dados de contato</a> '
        "e a secretaria informará a documentação necessária.</p>"),
    "competicoes": _pagina("Calendário de Competições", "Calendários",
        _pendente("PENDENTE: datas, cidades e regulamentos das competições.")),
    "exames-de-faixa": _pagina("Exames de Faixa", "Calendários", _pendente("PENDENTE: datas dos próximos exames.")),
    "cursos": _pagina("Cursos e Seminários", "Calendários", _pendente("PENDENTE: agenda de cursos.")),
    "fotos": _pagina("Fotos", "Mídias", _pendente("PENDENTE: galerias de fotos.")),
    "videos": _pagina("Vídeos", "Mídias", _pendente("PENDENTE: vídeos da associação.")),
}
