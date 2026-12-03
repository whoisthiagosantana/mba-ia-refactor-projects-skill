from database import get_db, id_representavel

TIPO_ADMIN = "admin"
TIPO_CLIENTE = "cliente"

# a coluna senha nunca faz parte da serialização
CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")
CAMPOS_SESSAO = ("id", "nome", "email", "tipo")


def serializar(row, campos=CAMPOS_PUBLICOS):
    return {campo: row[campo] for campo in campos}


def listar():
    rows = get_db().execute("SELECT * FROM usuarios").fetchall()
    return [serializar(row) for row in rows]


def buscar_por_id(usuario_id):
    if not id_representavel(usuario_id):
        return None
    row = get_db().execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return serializar(row) if row else None


def listar_credenciais_por_email(email):
    """Linhas completas, com o hash; uso exclusivo da autenticação.

    Devolve lista porque bancos antigos podem ter e-mails repetidos.
    """
    return get_db().execute("SELECT * FROM usuarios WHERE email = ? ORDER BY id", (email,)).fetchall()


def email_em_uso(email):
    return bool(listar_credenciais_por_email(email))


def criar(nome, email, senha_hash, tipo=TIPO_CLIENTE):
    cursor = get_db().execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, senha_hash, tipo),
    )
    return cursor.lastrowid


def contar():
    return get_db().execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
