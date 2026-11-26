"""Dados iniciais: usuários de demonstração e 6 notícias FICTÍCIAS.

Executado apenas quando o banco ainda não existe.
"""
import os
import shutil
from datetime import date, timedelta
from pathlib import Path

from werkzeug.security import generate_password_hash

from .noticias import criar_slug

SEED_IMAGENS = Path(__file__).parent / "static" / "img" / "seed"
SENHA_ADMIN_PADRAO = "asck@2026"
SENHA_ASSOCIADO_PADRAO = "karate123"
AVISO = "<p><em>Notícia fictícia, criada apenas para demonstração do site.</em></p>"

# (dias atrás, categoria, imagem, título, resumo, conteúdo)
NOTICIAS = [
    (3, "Campeonatos", "campeonato",
     "Atletas da ASCK conquistam medalhas na Copa Sul de Karate Shotokan",
     "Delegação da associação disputou provas de kata e kumite e voltou para casa com pódios em diversas categorias.",
     "<p>A delegação da ASCK participou da Copa Sul de Karate Shotokan com atletas das categorias infantil, juvenil, adulto e máster. Ao longo de um dia inteiro de competições, os karatecas se destacaram nas provas de kata individual, kata por equipes e kumite.</p>"
     "<h2>Desempenho nas áreas</h2><p>Mais do que as medalhas, a comissão técnica ressaltou a postura dos atletas dentro e fora do koto: concentração, respeito aos adversários e espírito de equipe, valores presentes no dia a dia dos treinos.</p>"
     "<ul><li>Pódios nas categorias de kata individual;</li><li>Destaque para a equipe juvenil no kumite;</li><li>Estreia de novos atletas em competições regionais.</li></ul>"
     "<p>Os próximos treinos serão dedicados à análise das lutas e à preparação para o calendário da próxima temporada.</p>"),
    (9, "Exame de Faixa", "exame",
     "Exame de faixa reúne alunos de vários dojos no fim de semana",
     "Praticantes de diferentes idades foram avaliados em kihon, kata e kumite diante da banca examinadora.",
     "<p>O exame de graduação reuniu alunos dos dojos filiados em uma manhã marcada pela dedicação e pela expectativa das famílias. Cada candidato foi avaliado nos três pilares do treinamento: kihon (fundamentos), kata (formas) e kumite (combate).</p>"
     "<h2>O significado da nova faixa</h2><p>A graduação não representa um ponto de chegada, mas o início de uma nova etapa de aprendizado. Postura, disciplina e frequência nos treinos também são considerados pela banca.</p>"
     "<blockquote>Cada faixa conquistada é fruto de repetição, paciência e respeito pelo caminho.</blockquote>"
     "<p>Os certificados serão entregues pelos professores em cada dojo.</p>"),
    (17, "Eventos", "seminario",
     "Seminário técnico aprofunda fundamentos do Shotokan",
     "Professores e alunos participaram de um dia de estudos sobre bases, rotação de quadril e aplicações de kata.",
     "<p>Com foco no aperfeiçoamento técnico, o seminário promovido pela ASCK abordou detalhes das posições fundamentais, o uso do quadril na geração de potência e a aplicação prática dos movimentos presentes nos kata (bunkai).</p>"
     "<h2>Programação</h2><ol><li>Revisão das bases zenkutsu-dachi, kokutsu-dachi e kiba-dachi;</li><li>Treino de deslocamentos e contra-ataques;</li><li>Estudo dos kata Heian e suas aplicações.</li></ol>"
     "<p>Ao final, houve uma roda de conversa sobre metodologia de ensino para crianças e iniciantes.</p>"),
    (26, "Ação Social", "social",
     "Projeto Karate Solidário arrecada alimentos para famílias da região",
     "Campanha realizada durante um treino aberto mobilizou alunos, pais e professores em torno da solidariedade.",
     "<p>O treino aberto do projeto Karate Solidário transformou o dojo em ponto de arrecadação. Alunos, familiares e professores levaram alimentos não perecíveis, que serão destinados a entidades assistenciais da região.</p>"
     "<h2>Karate além do tatame</h2><p>A iniciativa reforça um dos princípios ensinados desde a primeira aula: o karate contribui para a formação do caráter e para a vida em comunidade.</p>"
     "<p>Quem deseja apoiar as próximas campanhas pode entrar em contato com a associação.</p>"),
    (38, "Institucional", "institucional",
     "ASCK apresenta planejamento de atividades para a nova temporada",
     "Reunião com professores definiu prioridades como formação técnica, calendário de eventos e apoio aos dojos.",
     "<p>Diretoria e professores se reuniram para organizar as atividades da próxima temporada. A pauta incluiu o calendário de competições, os períodos de exame de faixa e a realização de cursos de atualização.</p>"
     "<h2>Prioridades</h2><ul><li>Formação continuada de instrutores e árbitros;</li><li>Ampliação das atividades para o público infantil;</li><li>Comunicação mais próxima com os associados.</li></ul>"
     "<p>As datas confirmadas serão divulgadas neste site.</p>"),
    (52, "Eventos", "kata",
     "Treinão de kata celebra a tradição do estilo Shotokan",
     "Alunos de todas as graduações praticaram juntos a sequência Heian e o kata Tekki Shodan.",
     "<p>Faixas brancas e pretas dividiram o mesmo espaço no treinão de kata, uma oportunidade para que os iniciantes observassem os praticantes mais experientes e para que os graduados revisitassem os fundamentos.</p>"
     "<h2>Repetir para compreender</h2><p>A sequência Heian e o kata Tekki Shodan foram praticados em diferentes ritmos, com atenção à respiração, ao olhar (chakugan) e ao encerramento de cada movimento (kime).</p>"
     "<p>A atividade foi encerrada com a recitação do Dojo Kun.</p>"),
]


def popular(conexao, pasta_uploads: str):
    senha_admin = os.environ.get("ASCK_ADMIN_SENHA", SENHA_ADMIN_PADRAO)
    senha_assoc = os.environ.get("ASCK_ASSOCIADO_SENHA", SENHA_ASSOCIADO_PADRAO)
    hoje = date.today()
    with conexao:
        for login, nome, senha, papel, padrao in [
            ("admin", "Administrador", senha_admin, "admin", senha_admin == SENHA_ADMIN_PADRAO),
            ("associado", "Associado Demonstração", senha_assoc, "associado",
             senha_assoc == SENHA_ASSOCIADO_PADRAO),
        ]:
            conexao.execute(
                "INSERT INTO usuarios (login, nome, senha_hash, papel, senha_padrao) VALUES (?,?,?,?,?)",
                (login, nome, generate_password_hash(senha), papel, int(padrao)))

        for dias, categoria, imagem, titulo, resumo, conteudo in NOTICIAS:
            capa = f"demo-{imagem}.jpg"
            shutil.copyfile(SEED_IMAGENS / f"{imagem}.jpg", Path(pasta_uploads) / capa)
            conexao.execute(
                "INSERT INTO noticias (titulo, slug, categoria, data_publicacao, capa, resumo, conteudo, status) "
                "VALUES (?,?,?,?,?,?,?,'publicado')",
                (titulo, criar_slug(titulo), categoria, (hoje - timedelta(days=dias)).isoformat(),
                 capa, resumo, conteudo + AVISO))
