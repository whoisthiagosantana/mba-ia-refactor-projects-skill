import logging

from flask import jsonify, request

from errors import ValidationError
from models import admin_model

logger = logging.getLogger(__name__)


def reset_database():
    admin_model.limpar_tabelas()
    logger.warning("Banco de dados resetado")
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200


def executar_query():
    dados = request.get_json(silent=True)
    query = dados.get("sql") if isinstance(dados, dict) else None
    if not query or not isinstance(query, str):
        raise ValidationError("Query não informada")
    logger.warning("SQL administrativo executado")
    linhas = admin_model.executar_sql(query)
    if linhas is None:
        return jsonify({"mensagem": "Query executada", "sucesso": True}), 200
    return jsonify({"dados": linhas, "sucesso": True}), 200
