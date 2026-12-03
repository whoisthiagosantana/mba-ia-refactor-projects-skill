"""Operações administrativas. Só são alcançadas por rotas protegidas."""
from database import get_db, transaction

# a ordem remove os filhos antes dos pais
TABELAS = ("itens_pedido", "pedidos", "produtos", "usuarios")


def limpar_tabelas():
    with transaction() as db:
        for tabela in TABELAS:
            db.execute(f"DELETE FROM {tabela}")  # nomes vêm da constante acima


def executar_sql(query):
    """Executa SQL do operador. Devolve as linhas para SELECT, None para o resto."""
    cursor = get_db().execute(query)
    if query.strip().upper().startswith("SELECT"):
        return [dict(row) for row in cursor.fetchall()]
    return None
