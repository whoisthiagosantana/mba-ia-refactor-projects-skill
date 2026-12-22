from database import get_db, transaction


def contagens():
    linha = get_db().execute(
        "SELECT (SELECT COUNT(*) FROM produtos WHERE ativo = 1) AS produtos, "
        "(SELECT COUNT(*) FROM usuarios) AS usuarios, "
        "(SELECT COUNT(*) FROM pedidos) AS pedidos"
    ).fetchone()
    return dict(linha)


def apagar_tudo():
    with transaction() as conexao:
        conexao.execute("DELETE FROM itens_pedido")
        conexao.execute("DELETE FROM pedidos")
        conexao.execute("DELETE FROM produtos")
        conexao.execute("DELETE FROM usuarios")
