# ASCK – Associação Sul Catarinense de Karate (Shotokan)

Site institucional público + painel administrativo (`/admin`) para gerenciar notícias.

## Como rodar

Requisito: **Python 3.10 ou superior** ([python.org](https://www.python.org/downloads/);
no Windows, marque *“Add python.exe to PATH”* na instalação).
Na primeira execução é preciso internet para baixar as dependências.

| Sistema | Comando |
|---|---|
| Windows | dois cliques em `iniciar.bat` |
| Linux / macOS | `sh iniciar.sh` |

Ou manualmente:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

- Site: <http://127.0.0.1:5000>
- Painel: <http://127.0.0.1:5000/admin>

> No macOS a porta 5000 costuma estar ocupada pelo AirPlay: use `PORT=8000 sh iniciar.sh`.

O banco de dados é criado sozinho, já com **6 notícias fictícias**.

### Acessos iniciais (troque antes de publicar)

| Perfil | Login | Senha |
|---|---|---|
| Administrador | `admin` | `asck@2026` |
| Associado (demonstração) | `associado` | `karate123` |

Para definir outras senhas já na criação do banco, use as variáveis `ASCK_ADMIN_SENHA`
e `ASCK_ASSOCIADO_SENHA`. Depois, troque a do administrador em **Painel → Senha**, ou
pelo terminal (com o ambiente virtual ativado):

```bash
flask --app app redefinir-senha admin
flask --app app redefinir-senha associado
```

## Tecnologias

| Camada | Escolha |
|---|---|
| Servidor | Python + Flask (páginas renderizadas no servidor) |
| Banco de dados | SQLite (arquivo `instance/asck.db`) |
| Imagens | upload validado e redimensionado com Pillow |
| Interface | Bootstrap 5.3.2, CSS próprio, Bootstrap Icons |
| Editor de texto | editor próprio (`static/js/editor.js`), sem serviços externos |

Sobre as bibliotecas de interface:

- `static/vendor/bootstrap.min.css` é a compilação **Bootswatch “Cerulean” 5.3.2** (licença MIT),
  com as cores sobrescritas por `site.css`. Grid e componentes são os do Bootstrap 5. Se
  preferir, substitua pelo `bootstrap.min.css` oficial e revise o visual.
- Os **Bootstrap Icons** vêm da CDN jsDelivr. Sem acesso a ela, o rodapé mostra siglas.
- Fontes Montserrat e Inter (licença SIL OFL) são servidas pelo próprio site.

## Usando o painel

1. **Dashboard:** totais e atalho *Nova Notícia*.
2. **Nova notícia:** título, resumo, categoria, data, capa e texto. *Publicar* coloca no ar
   na hora; *Salvar rascunho* guarda sem exibir (há pré-visualização só para o administrador).
3. **Lista:** buscar, filtrar, editar, excluir e alternar Publicado/Rascunho (clique no selo).
4. **Contatos:** mensagens do formulário e inscritos da newsletter (exportação CSV).

A página inicial mostra as 6 notícias publicadas com **data** mais recente. Uma data futura
não agenda a publicação: a notícia publicada aparece imediatamente.

A newsletter e o contato **apenas registram** os dados no banco; o site não envia e-mails.

## Antes de colocar no ar

- [ ] Apagar as 6 notícias fictícias.
- [ ] Preencher os trechos `PENDENTE` em `asck/conteudo.py` (história da ASCK, diretoria,
      dojos, calendários etc.) e conferir o texto de *História do Karate*.
- [ ] Trocar os links das redes sociais (`REDES`, no mesmo arquivo).
- [ ] Colocar os logos oficiais da CBK e da WKF em `asck/static/img/federacoes/`.
- [ ] Substituir as ilustrações do carrossel e dos cartões por fotos próprias, se quiser.
- [ ] Trocar as senhas e remover ou redefinir o usuário `associado`.
- [ ] Publicar uma política de privacidade (o site coleta nome, e-mail e telefone – LGPD).

## Publicação (produção)

Não use `python app.py` na internet. Use um servidor WSGI, por exemplo:

```bash
pip install waitress
waitress-serve --listen=127.0.0.1:8000 app:app
```

Coloque na frente um proxy com HTTPS (Caddy ou Nginx) e defina `ASCK_HTTPS=1` e
`ASCK_PROXY=1`. A hospedagem precisa de **disco persistente**.

**Backup:** copie a pasta `instance/` (banco, imagens enviadas e chave secreta). Ela pode
ficar em outro local com a variável `ASCK_DADOS`.

Para recomeçar do zero (apaga tudo): pare o servidor e exclua a pasta `instance/`.

## Estrutura

```
app.py                  ponto de entrada
asck/
  __init__.py           configuração da aplicação
  conteudo.py           menus, carrossel e páginas institucionais  ← edite aqui
  noticias.py           categorias e consultas
  seed.py               dados iniciais
  schema.sql, db.py     banco de dados
  seguranca.py          sessão, CSRF, limite de login
  higienizar.py         limpeza do HTML do editor
  imagens.py            upload de imagens
  views/                rotas públicas e administrativas
  templates/            páginas (publico/, admin/, partials/)
  static/               CSS, JS, imagens e fontes
ferramentas/            geradores das imagens (uso opcional)
tests/                  testes automatizados
```

## Testes

```bash
pip install pytest
python -m pytest
```

## Segurança incluída

Senhas com hash, proteção CSRF, bloqueio temporário após 5 tentativas de login, HTML do
editor filtrado por lista de permissões, imagens revalidadas e regravadas, e painel restrito
a administradores. O bloqueio de login fica em memória (vale por processo do servidor).
