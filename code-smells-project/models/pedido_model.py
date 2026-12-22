from database import get_db

STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_CANCELADO = "cancelado"
STATUS_VALIDOS = (STATUS_PENDENTE, STATUS_APROVADO, "enviado", "entregue", STATUS_CANCELADO)

_CONSULTA_COM_ITENS = """
SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
       i.produto_id, i.quantidade, i.preco_unitario, pr.nome AS produto_nome
FROM pedidos p
LEFT JOIN itens_pedido i ON i.pedido_id = p.id
LEFT JOIN produtos pr ON pr.id = i.produto_id
"""
_ORDEM = " ORDER BY p.id, i.id"


def _agrupar(linhas):
    pedidos = {}
    for linha in linhas:
        pedido = pedidos.get(linha["id"])
        if pedido is None:
            pedido = pedidos[linha["id"]] = {
                "id": linha["id"],
                "usuario_id": linha["usuario_id"],
                "status": linha["status"],
                "total": linha["total"],
                "criado_em": linha["criado_em"],
                "itens": [],
            }
        if linha["produto_id"] is not None:
            pedido["itens"].append({
                "produto_id": linha["produto_id"],
                "produto_nome": linha["produto_nome"] or "Desconhecido",
                "quantidade": linha["quantidade"],
                "preco_unitario": linha["preco_unitario"],
            })
    return list(pedidos.values())


def listar():
    return _agrupar(get_db().execute(_CONSULTA_COM_ITENS + _ORDEM).fetchall())


def listar_por_usuario(usuario_id):
    consulta = _CONSULTA_COM_ITENS + " WHERE p.usuario_id = ?" + _ORDEM
    return _agrupar(get_db().execute(consulta, (usuario_id,)).fetchall())


def criar(usuario_id, total):
    cursor = get_db().execute(
        "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
        (usuario_id, STATUS_PENDENTE, total),
    )
    return cursor.lastrowid


def adicionar_item(pedido_id, produto_id, quantidade, preco_unitario):
    get_db().execute(
        "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) "
        "VALUES (?, ?, ?, ?)",
        (pedido_id, produto_id, quantidade, preco_unitario),
    )


def buscar_status(pedido_id):
    linha = get_db().execute("SELECT status FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    return linha["status"] if linha else None


def itens(pedido_id):
    return get_db().execute(
        "SELECT produto_id, quantidade FROM itens_pedido WHERE pedido_id = ?", (pedido_id,)
    ).fetchall()


def definir_status(pedido_id, status):
    get_db().execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id))


def totais_por_status():
    return get_db().execute(
        "SELECT status, COUNT(*) AS quantidade, SUM(total) AS total FROM pedidos GROUP BY status"
    ).fetchall()
