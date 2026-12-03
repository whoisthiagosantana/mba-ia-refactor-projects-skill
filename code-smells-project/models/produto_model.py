from database import get_db, id_representavel

CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
CATEGORIA_PADRAO = "geral"
NOME_MIN = 2
NOME_MAX = 200

CAMPOS_PUBLICOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def serializar(row):
    return {campo: row[campo] for campo in CAMPOS_PUBLICOS}


def listar():
    rows = get_db().execute("SELECT * FROM produtos WHERE ativo = 1").fetchall()
    return [serializar(row) for row in rows]


def buscar_por_id(produto_id):
    if not id_representavel(produto_id):
        return None
    row = get_db().execute(
        "SELECT * FROM produtos WHERE id = ? AND ativo = 1", (produto_id,)
    ).fetchone()
    return serializar(row) if row else None


def buscar(termo, categoria=None, preco_min=None, preco_max=None):
    clausulas = ["ativo = 1"]
    parametros = []
    if termo:
        clausulas.append("(nome LIKE ? OR descricao LIKE ?)")
        parametros += [f"%{termo}%", f"%{termo}%"]
    if categoria:
        clausulas.append("categoria = ?")
        parametros.append(categoria)
    if preco_min is not None:
        clausulas.append("preco >= ?")
        parametros.append(preco_min)
    if preco_max is not None:
        clausulas.append("preco <= ?")
        parametros.append(preco_max)
    query = "SELECT * FROM produtos WHERE " + " AND ".join(clausulas)
    return [serializar(row) for row in get_db().execute(query, parametros).fetchall()]


def criar(dados):
    cursor = get_db().execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) "
        "VALUES (:nome, :descricao, :preco, :estoque, :categoria)",
        dados,
    )
    return cursor.lastrowid


def atualizar(produto_id, dados):
    get_db().execute(
        "UPDATE produtos SET nome = :nome, descricao = :descricao, preco = :preco, "
        "estoque = :estoque, categoria = :categoria WHERE id = :id",
        {**dados, "id": produto_id},
    )


def possui_pedidos(produto_id):
    row = get_db().execute(
        "SELECT 1 FROM itens_pedido WHERE produto_id = ? LIMIT 1", (produto_id,)
    ).fetchone()
    return row is not None


def desativar(produto_id):
    get_db().execute("UPDATE produtos SET ativo = 0 WHERE id = ?", (produto_id,))


def remover(produto_id):
    get_db().execute("DELETE FROM produtos WHERE id = ?", (produto_id,))


def baixar_estoque(produto_id, quantidade):
    """Baixa condicional: devolve False quando não há saldo suficiente."""
    cursor = get_db().execute(
        "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
        (quantidade, produto_id, quantidade),
    )
    return cursor.rowcount == 1


def repor_estoque(produto_id, quantidade):
    get_db().execute(
        "UPDATE produtos SET estoque = estoque + ? WHERE id = ?", (quantidade, produto_id)
    )


def contar():
    return get_db().execute("SELECT COUNT(*) FROM produtos WHERE ativo = 1").fetchone()[0]
