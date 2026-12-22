"""Ponto de integração de notificações. Não há provedor configurado: os eventos só vão para o log."""
import logging

logger = logging.getLogger(__name__)


def pedido_criado(pedido_id, usuario_id):
    logger.info("Notificação pendente (sem provedor): pedido %s criado para usuário %s",
                pedido_id, usuario_id)


def pedido_aprovado(pedido_id):
    logger.info("Notificação pendente (sem provedor): pedido %s aprovado, preparar envio", pedido_id)


def pedido_cancelado(pedido_id):
    logger.info("Pedido %s cancelado, estoque devolvido", pedido_id)
