from flask import jsonify

from controllers import validators
from models import pedido_model
from services import pedido_service


def criar():
    resultado = pedido_service.criar(*validators.novo_pedido(validators.corpo_json()))
    return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


def listar():
    return jsonify({"dados": pedido_model.listar(), "sucesso": True}), 200


def listar_por_usuario(usuario_id):
    return jsonify({"dados": pedido_model.listar_por_usuario(usuario_id), "sucesso": True}), 200


def atualizar_status(pedido_id):
    status = validators.status_pedido(validators.corpo_json_opcional())
    pedido_service.atualizar_status(pedido_id, status)
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
