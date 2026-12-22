from database import get_db

CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
CATEGORIA_PADRAO = "geral"
NOME_MINIMO = 2
NOME_MAXIMO = 200
CAMPOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def serializar(linha):
    return {campo: linha[campo] for campo in CAMPOS}


def listar():
    linhas = get_db().execute("SELECT * FROM produtos WHERE ativo = 1").fetchall()
    return [serializar(linha) for linha in linhas]


def buscar_por_id(produto_id):
    linha = get_db().execute(
        "SELECT * FROM produtos WHERE id = ? AND ativo = 1", (produto_id,)
    ).fetchone()
    return serializar(linha) if linha else None


def pesquisar(termo, categoria=None, preco_min=None, preco_max=None):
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
    consulta = "SELECT * FROM produtos WHERE " + " AND ".join(clausulas)
    return [serializar(linha) for linha in get_db().execute(consulta, parametros).fetchall()]


def criar(dados):
    cursor = get_db().execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (dados["nome"], dados["descricao"], dados["preco"], dados["estoque"], dados["categoria"]),
    )
    return cursor.lastrowid


def atualizar(produto_id, dados):
    get_db().execute(
        "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? "
        "WHERE id = ?",
        (dados["nome"], dados["descricao"], dados["preco"], dados["estoque"], dados["categoria"],
         produto_id),
    )


def excluir(produto_id):
    """Produto que já foi vendido é desativado, para preservar o histórico dos pedidos."""
    conexao = get_db()
    vendido = conexao.execute(
        "SELECT 1 FROM itens_pedido WHERE produto_id = ? LIMIT 1", (produto_id,)
    ).fetchone()
    if vendido:
        conexao.execute("UPDATE produtos SET ativo = 0 WHERE id = ?", (produto_id,))
    else:
        conexao.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))


def reservar_estoque(produto_id, quantidade):
    """Baixa condicional: devolve False se não houver estoque suficiente."""
    cursor = get_db().execute(
        "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
        (quantidade, produto_id, quantidade),
    )
    return cursor.rowcount == 1


def devolver_estoque(produto_id, quantidade):
    get_db().execute(
        "UPDATE produtos SET estoque = estoque + ? WHERE id = ?", (quantidade, produto_id)
    )
