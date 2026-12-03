"""Conexão por requisição, transações, esquema e seed."""
import logging
import secrets
import sqlite3
from contextlib import contextmanager

from flask import current_app, g
from werkzeug.security import generate_password_hash

logger = logging.getLogger(__name__)

HASH_PREFIXES = ("scrypt:", "pbkdf2:")
# maior inteiro que o SQLite aceita
INTEIRO_MAXIMO = 2**63 - 1

SCHEMA = (
    """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        descricao TEXT,
        preco REAL,
        estoque INTEGER,
        categoria TEXT,
        ativo INTEGER DEFAULT 1,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        email TEXT,
        senha TEXT,
        tipo TEXT DEFAULT 'cliente',
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        status TEXT DEFAULT 'pendente',
        total REAL,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER,
        produto_id INTEGER,
        quantidade INTEGER,
        preco_unitario REAL
    )
    """,
)

SEED_PRODUTOS = (
    ("Notebook Gamer", "Notebook potente para jogos", 5999.99, 10, "informatica"),
    ("Mouse Wireless", "Mouse sem fio ergonômico", 89.90, 50, "informatica"),
    ("Teclado Mecânico", "Teclado mecânico RGB", 299.90, 30, "informatica"),
    ("Monitor 27''", "Monitor 27 polegadas 144hz", 1899.90, 15, "informatica"),
    ("Headset Gamer", "Headset com microfone", 199.90, 25, "informatica"),
    ("Cadeira Gamer", "Cadeira ergonômica", 1299.90, 8, "moveis"),
    ("Webcam HD", "Webcam 1080p", 249.90, 20, "informatica"),
    ("Hub USB", "Hub USB 3.0 7 portas", 79.90, 40, "informatica"),
    ("SSD 1TB", "SSD NVMe 1TB", 449.90, 35, "informatica"),
    ("Camiseta Dev", "Camiseta estampa código", 59.90, 100, "vestuario"),
)

# (nome, email, tipo, chave de configuração que fornece a senha)
SEED_USUARIOS = (
    ("Admin", "admin@loja.com", "admin", "SEED_ADMIN_PASSWORD"),
    ("João Silva", "joao@email.com", "cliente", "SEED_CLIENT_PASSWORD"),
    ("Maria Santos", "maria@email.com", "cliente", "SEED_CLIENT_PASSWORD"),
)


def connect(path):
    # isolation_level=None: as transações são abertas explicitamente em transaction()
    connection = sqlite3.connect(path, isolation_level=None)
    connection.row_factory = sqlite3.Row
    return connection


def id_representavel(valor):
    """IDs fora do intervalo do SQLite não existem no banco."""
    return valor <= INTEIRO_MAXIMO


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DB_PATH"])
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


@contextmanager
def transaction(connection=None):
    """Tudo ou nada. BEGIN IMMEDIATE serializa os escritores concorrentes."""
    connection = connection or get_db()
    connection.execute("BEGIN IMMEDIATE")
    try:
        yield connection
    except BaseException:
        connection.execute("ROLLBACK")
        raise
    connection.execute("COMMIT")


def init_db(config):
    connection = connect(config["DB_PATH"])
    try:
        with transaction(connection):
            for statement in SCHEMA:
                connection.execute(statement)
            if connection.execute("SELECT COUNT(*) FROM produtos").fetchone()[0] == 0:
                _seed(connection, config)
            _hash_plaintext_passwords(connection)
    finally:
        connection.close()


def _seed(connection, config):
    connection.executemany(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        SEED_PRODUTOS,
    )
    for nome, email, tipo, password_key in SEED_USUARIOS:
        if connection.execute("SELECT 1 FROM usuarios WHERE email = ?", (email,)).fetchone():
            continue
        password = config.get(password_key)
        if not password:
            password = secrets.token_urlsafe(32)
            logger.warning("%s não definida: usuário de seed %s criado sem senha utilizável", password_key, tipo)
        connection.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, generate_password_hash(password), tipo),
        )


def _hash_plaintext_passwords(connection):
    """Converte bancos criados pela versão anterior, que gravava a senha em texto puro."""
    rows = connection.execute("SELECT id, senha FROM usuarios").fetchall()
    legacy = [row for row in rows if row["senha"] and not row["senha"].startswith(HASH_PREFIXES)]
    for row in legacy:
        connection.execute(
            "UPDATE usuarios SET senha = ? WHERE id = ?",
            (generate_password_hash(row["senha"]), row["id"]),
        )
    if legacy:
        logger.warning("%d senhas em texto puro convertidas para hash", len(legacy))
