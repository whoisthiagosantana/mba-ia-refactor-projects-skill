"""Casos de uso de pedido: fronteira das transações de estoque."""
from database import transaction
from errors import DomainError
from models import pedido_model, produto_model, usuario_model
from services import notificacao_service


def criar(usuario_id, itens):
    with transaction():
        if usuario_model.buscar_por_id(usuario_id) is None:
            raise DomainError("Usuário não encontrado", sucesso=False)

        reservados = []
        total = 0
        for item in itens:
            produto_id, quantidade = item["produto_id"], item["quantidade"]
            produto = produto_model.buscar_por_id(produto_id)
            if produto is None:
                raise DomainError(f"Produto {produto_id} não encontrado", sucesso=False)
            if not produto_model.reservar_estoque(produto_id, quantidade):
                raise DomainError(f"Estoque insuficiente para {produto['nome']}", sucesso=False)
            total += produto["preco"] * quantidade
            reservados.append((produto_id, quantidade, produto["preco"]))

        pedido_id = pedido_model.criar(usuario_id, total)
        for produto_id, quantidade, preco in reservados:
            pedido_model.adicionar_item(pedido_id, produto_id, quantidade, preco)

    notificacao_service.pedido_criado(pedido_id, usuario_id)
    return {"pedido_id": pedido_id, "total": total}


def atualizar_status(pedido_id, novo_status):
    with transaction():
        atual = pedido_model.buscar_status(pedido_id)
        if atual is None:
            raise DomainError("Pedido não encontrado", 404)
        if atual == novo_status:
            return
        if atual == pedido_model.STATUS_CANCELADO:
            raise DomainError("Pedido cancelado não pode mudar de status")
        if novo_status == pedido_model.STATUS_CANCELADO:
            for item in pedido_model.itens(pedido_id):
                produto_model.devolver_estoque(item["produto_id"], item["quantidade"])
        pedido_model.definir_status(pedido_id, novo_status)

    if novo_status == pedido_model.STATUS_APROVADO:
        notificacao_service.pedido_aprovado(pedido_id)
    elif novo_status == pedido_model.STATUS_CANCELADO:
        notificacao_service.pedido_cancelado(pedido_id)
