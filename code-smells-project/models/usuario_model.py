from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db

TIPO_ADMIN = "admin"
TIPO_CLIENTE = "cliente"
CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")
CAMPOS_DE_LOGIN = ("id", "nome", "email", "tipo")


def serializar(linha):
    return {campo: linha[campo] for campo in CAMPOS_PUBLICOS}


def listar():
    return [serializar(linha) for linha in get_db().execute("SELECT * FROM usuarios").fetchall()]


def buscar_por_id(usuario_id):
    linha = get_db().execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return serializar(linha) if linha else None


def email_em_uso(email):
    return get_db().execute("SELECT 1 FROM usuarios WHERE email = ?", (email,)).fetchone() is not None


def criar(nome, email, senha):
    cursor = get_db().execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, generate_password_hash(senha), TIPO_CLIENTE),
    )
    return cursor.lastrowid


def autenticar(email, senha):
    linhas = get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchall()
    for linha in linhas:
        if check_password_hash(linha["senha"], senha):
            return {campo: linha[campo] for campo in CAMPOS_DE_LOGIN}
    return None
