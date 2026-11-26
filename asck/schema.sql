CREATE TABLE IF NOT EXISTS usuarios (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    login       TEXT NOT NULL UNIQUE COLLATE NOCASE,
    nome        TEXT NOT NULL,
    senha_hash  TEXT NOT NULL,
    papel       TEXT NOT NULL CHECK (papel IN ('admin', 'associado')),
    senha_padrao INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS noticias (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo          TEXT NOT NULL,
    slug            TEXT NOT NULL UNIQUE,
    categoria       TEXT NOT NULL,
    data_publicacao TEXT NOT NULL,              -- AAAA-MM-DD
    capa            TEXT NOT NULL DEFAULT '',   -- nome do arquivo em uploads/
    resumo          TEXT NOT NULL,
    conteudo        TEXT NOT NULL,              -- HTML já higienizado
    status          TEXT NOT NULL DEFAULT 'rascunho'
                    CHECK (status IN ('rascunho', 'publicado')),
    criado_em       TEXT NOT NULL DEFAULT (datetime('now')),
    atualizado_em   TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS ix_noticias_recentes
    ON noticias (status, data_publicacao DESC, id DESC);

CREATE TABLE IF NOT EXISTS inscritos (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    nome      TEXT NOT NULL,
    email     TEXT NOT NULL UNIQUE COLLATE NOCASE,
    criado_em TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS mensagens (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    assunto   TEXT NOT NULL,
    nome      TEXT NOT NULL,
    email     TEXT NOT NULL,
    telefone  TEXT NOT NULL DEFAULT '',
    mensagem  TEXT NOT NULL,
    criado_em TEXT NOT NULL DEFAULT (datetime('now'))
);
