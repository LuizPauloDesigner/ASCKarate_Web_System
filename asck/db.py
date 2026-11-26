"""Acesso ao SQLite. O banco é criado e populado sozinho na primeira execução."""
import sqlite3
from pathlib import Path

import click
from flask import Flask, current_app, g

from . import seed


def conectar() -> sqlite3.Connection:
    """Uma conexão por requisição."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["BANCO"], timeout=10)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def fechar(_erro=None):
    conexao = g.pop("db", None)
    if conexao is not None:
        conexao.close()


def consultar(sql: str, args=()) -> list[sqlite3.Row]:
    return conectar().execute(sql, args).fetchall()


def um(sql: str, args=()) -> sqlite3.Row | None:
    return conectar().execute(sql, args).fetchone()


def executar(sql: str, args=()) -> sqlite3.Cursor:
    conexao = conectar()
    with conexao:  # commit automático (ou rollback em caso de erro)
        return conexao.execute(sql, args)


def inicializar():
    """Cria as tabelas e insere os dados iniciais (apenas em um banco novo)."""
    banco_novo = not Path(current_app.config["BANCO"]).exists()
    conexao = conectar()
    schema = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    conexao.executescript(schema)
    if banco_novo:
        seed.popular(conexao, current_app.config["PASTA_UPLOADS"])


def iniciar_app(app: Flask):
    app.teardown_appcontext(fechar)

    @app.cli.command("redefinir-senha")
    @click.argument("login")
    @click.password_option("--senha", prompt="Nova senha")
    def redefinir_senha(login, senha):
        """Redefine a senha de um usuário: flask --app app redefinir-senha admin"""
        from werkzeug.security import generate_password_hash

        cursor = executar(
            "UPDATE usuarios SET senha_hash = ?, senha_padrao = 0 WHERE login = ?",
            (generate_password_hash(senha), login),
        )
        click.echo("Senha alterada." if cursor.rowcount else "Usuário não encontrado.")

    with app.app_context():
        inicializar()
