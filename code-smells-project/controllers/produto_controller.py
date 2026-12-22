import logging

from flask import jsonify, request

from controllers import validacao
from errors import DomainError
from models import produto_model

logger = logging.getLogger(__name__)


def _exigir_produto(produto_id, sucesso=None):
    produto = produto_model.buscar_por_id(produto_id)
    if produto is None:
        raise DomainError("Produto não encontrado", 404, sucesso)
    return produto


def listar():
    return jsonify({"dados": produto_model.listar(), "sucesso": True}), 200


def buscar(produto_id):
    return jsonify({"dados": _exigir_produto(produto_id, sucesso=False), "sucesso": True}), 200


def pesquisar():
    resultados = produto_model.pesquisar(
        request.args.get("q", ""),
        request.args.get("categoria"),
        validacao.preco_de_filtro(request.args.get("preco_min")),
        validacao.preco_de_filtro(request.args.get("preco_max")),
    )
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200


def criar():
    produto_id = produto_model.criar(validacao.produto(validacao.corpo_json()))
    logger.info("Produto %s criado", produto_id)
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar(produto_id):
    _exigir_produto(produto_id)
    produto_model.atualizar(produto_id, validacao.produto(validacao.corpo_json()))
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def excluir(produto_id):
    _exigir_produto(produto_id)
    produto_model.excluir(produto_id)
    logger.info("Produto %s excluído", produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
