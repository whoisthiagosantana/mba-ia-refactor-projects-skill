import logging

from flask import jsonify, request

from controllers import validators
from models import produto_model
from services import produto_service

logger = logging.getLogger(__name__)


def listar():
    return jsonify({"dados": produto_model.listar(), "sucesso": True}), 200


def buscar():
    resultados = produto_model.buscar(
        request.args.get("q", ""),
        request.args.get("categoria"),
        validators.preco_da_busca("preco_min"),
        validators.preco_da_busca("preco_max"),
    )
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200


def obter(produto_id):
    produto = produto_service.obter(produto_id, with_success_flag=True)
    return jsonify({"dados": produto, "sucesso": True}), 200


def criar():
    dados = validators.produto(validators.corpo_json())
    produto_id = produto_model.criar(dados)
    logger.info("Produto %s criado", produto_id)
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar(produto_id):
    produto_service.obter(produto_id)
    produto_model.atualizar(produto_id, validators.produto(validators.corpo_json()))
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def excluir(produto_id):
    produto_service.excluir(produto_id)
    logger.info("Produto %s excluído", produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
