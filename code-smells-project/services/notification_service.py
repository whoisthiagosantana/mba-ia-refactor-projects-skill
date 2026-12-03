"""Notificações ainda simuladas: apenas registram a intenção no log."""
import logging

from models import pedido_model

logger = logging.getLogger(__name__)

CANAIS = ("email", "sms", "push")


def pedido_criado(pedido_id, usuario_id):
    for canal in CANAIS:
        logger.info("Notificação simulada (%s): pedido %s criado para usuário %s", canal, pedido_id, usuario_id)


def status_alterado(pedido_id, status):
    if status == pedido_model.STATUS_APROVADO:
        logger.info("Notificação simulada: pedido %s aprovado, preparar envio", pedido_id)
    elif status == pedido_model.STATUS_CANCELADO:
        logger.info("Notificação simulada: pedido %s cancelado, estoque devolvido", pedido_id)
