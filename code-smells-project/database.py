"""Conexão por requisição, transação, esquema e seed."""
import secrets
import sqlite3
from contextlib import contextmanager

from flask import current_app, g
from werkzeug.security import generate_password_hash

ESQUEMA = """
CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT,
    descricao TEXT,
    preco REAL,
    estoque INTEGER,
    categoria TEXT,
    ativo INTEGER DEFAULT 1,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT,
    email TEXT,
    senha TEXT,
    tipo TEXT DEFAULT 'cliente',
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS pedidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER,
    status TEXT DEFAULT 'pendente',
    total REAL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS itens_pedido (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id INTEGER,
    produto_id INTEGER,
    quantidade INTEGER,
    preco_unitario REAL
);
"""

PRODUTOS_SEED = (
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

USUARIOS_SEED = (
    ("Admin", "admin@loja.com", "admin"),
    ("João Silva", "joao@email.com", "cliente"),
    ("Maria Santos", "maria@email.com", "cliente"),
)

PREFIXOS_HASH = ("scrypt:", "pbkdf2:")


def _conectar(caminho):
    # isolation_level=None: cada escrita isolada é confirmada; casos de uso usam transaction()
    conexao = sqlite3.connect(caminho, isolation_level=None)
    conexao.row_factory = sqlite3.Row
    return conexao


def get_db():
    if "db" not in g:
        g.db = _conectar(current_app.config["DB_PATH"])
    return g.db


def close_db(_erro=None):
    conexao = g.pop("db", None)
    if conexao is not None:
        conexao.close()


@contextmanager
def transaction():
    conexao = get_db()
    conexao.execute("BEGIN IMMEDIATE")
    try:
        yield conexao
    except BaseException:
        conexao.execute("ROLLBACK")
        raise
    conexao.execute("COMMIT")


def init_db(config):
    conexao = _conectar(config["DB_PATH"])
    try:
        conexao.executescript(ESQUEMA)
        conexao.execute("BEGIN IMMEDIATE")
        _semear(conexao, config)
        _proteger_senhas_antigas(conexao)
        conexao.execute("COMMIT")
    finally:
        conexao.close()


def _vazia(conexao, consulta):
    return conexao.execute(consulta).fetchone()[0] == 0


def _semear(conexao, config):
    if not _vazia(conexao, "SELECT COUNT(*) FROM produtos"):
        return
    conexao.executemany(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        PRODUTOS_SEED,
    )
    if not _vazia(conexao, "SELECT COUNT(*) FROM usuarios"):
        return
    for nome, email, tipo in USUARIOS_SEED:
        variavel = "SEED_ADMIN_PASSWORD" if tipo == "admin" else "SEED_USER_PASSWORD"
        senha = config.get(variavel) or secrets.token_urlsafe(16)
        conexao.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, generate_password_hash(senha), tipo),
        )


def _proteger_senhas_antigas(conexao):
    """Converte para hash as senhas em texto puro de bancos criados pela versão anterior."""
    for linha in conexao.execute("SELECT id, senha FROM usuarios").fetchall():
        if linha["senha"] and not linha["senha"].startswith(PREFIXOS_HASH):
            conexao.execute(
                "UPDATE usuarios SET senha = ? WHERE id = ?",
                (generate_password_hash(linha["senha"]), linha["id"]),
            )
