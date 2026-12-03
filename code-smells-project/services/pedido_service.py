"""Casos de uso de pedido. Cada um é uma transação."""
from database import transaction
from errors import NotFoundError, ValidationError
from models import pedido_model, produto_model, usuario_model
from services import notification_service


def _erro(mensagem):
    return ValidationError(mensagem, with_success_flag=True)


def _reservar(item):
    """Valida o item, baixa o estoque e devolve o item com o preço praticado."""
    produto = produto_model.buscar_por_id(item["produto_id"])
    if produto is None:
        raise _erro(f"Produto {item['produto_id']} não encontrado")
    if not produto_model.baixar_estoque(produto["id"], item["quantidade"]):
        raise _erro(f"Estoque insuficiente para {produto['nome']}")
    return {**item, "preco_unitario": produto["preco"]}


def criar(usuario_id, itens):
    with transaction():
        if usuario_model.buscar_por_id(usuario_id) is None:
            raise _erro("Usuário não encontrado")
        reservados = [_reservar(item) for item in itens]
        total = sum(item["preco_unitario"] * item["quantidade"] for item in reservados)
        pedido_id = pedido_model.criar(usuario_id, total)
        pedido_model.adicionar_itens(pedido_id, reservados)
    notification_service.pedido_criado(pedido_id, usuario_id)
    return {"pedido_id": pedido_id, "total": total}


def atualizar_status(pedido_id, novo_status):
    with transaction():
        status_atual = pedido_model.buscar_status(pedido_id)
        if status_atual is None:
            raise NotFoundError("Pedido não encontrado")
        if status_atual == novo_status:
            return
        if status_atual == pedido_model.STATUS_CANCELADO:
            raise ValidationError("Pedido cancelado não pode ser reaberto")
        if novo_status == pedido_model.STATUS_CANCELADO:
            for item in pedido_model.listar_itens(pedido_id):
                produto_model.repor_estoque(item["produto_id"], item["quantidade"])
        pedido_model.atualizar_status(pedido_id, novo_status)
    notification_service.status_alterado(pedido_id, novo_status)
