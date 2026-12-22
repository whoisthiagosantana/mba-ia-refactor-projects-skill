import logging

from flask import jsonify

from config.settings import VERSAO
from errors import DomainError
from models import sistema_model

logger = logging.getLogger(__name__)


def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": VERSAO,
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    })


def health():
    return jsonify({
        "status": "ok",
        "database": "connected",
        "counts": sistema_model.contagens(),
        "versao": VERSAO,
    }), 200


def resetar_banco():
    sistema_model.apagar_tudo()
    logger.warning("Banco de dados resetado")
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200


def consulta_removida():
    # nada da requisição é lido nem executado
    raise DomainError("Operação removida", 410, sucesso=False)
