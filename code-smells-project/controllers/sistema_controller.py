import logging

from flask import jsonify

from config.settings import APP_VERSION
from models import pedido_model, produto_model, usuario_model

logger = logging.getLogger(__name__)


def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": APP_VERSION,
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
    # o health tem formato próprio de erro, por isso não usa o handler central
    try:
        counts = {
            "produtos": produto_model.contar(),
            "usuarios": usuario_model.contar(),
            "pedidos": pedido_model.contar(),
        }
    except Exception:
        logger.exception("Health check falhou")
        return jsonify({"status": "erro", "detalhes": "Banco de dados indisponível"}), 500
    return jsonify({"status": "ok", "database": "connected", "counts": counts, "versao": APP_VERSION}), 200
