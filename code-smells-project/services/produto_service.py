from database import transaction
from errors import NotFoundError
from models import produto_model

NAO_ENCONTRADO = "Produto não encontrado"


def obter(produto_id, with_success_flag=False):
    produto = produto_model.buscar_por_id(produto_id)
    if not produto:
        raise NotFoundError(NAO_ENCONTRADO, with_success_flag)
    return produto


def excluir(produto_id):
    """Produto que já foi vendido é apenas desativado, para preservar o histórico."""
    with transaction():
        obter(produto_id)
        if produto_model.possui_pedidos(produto_id):
            produto_model.desativar(produto_id)
        else:
            produto_model.remover(produto_id)
