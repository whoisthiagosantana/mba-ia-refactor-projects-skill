from flask import jsonify

from controllers import validacao
from middlewares.auth import exigir_dono_ou_admin
from models import pedido_model
from services import pedido_service


def criar():
    usuario_id, itens = validacao.pedido(validacao.corpo_json())
    exigir_dono_ou_admin(usuario_id)
    resultado = pedido_service.criar(usuario_id, itens)
    return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


def listar():
    return jsonify({"dados": pedido_model.listar(), "sucesso": True}), 200


def listar_por_usuario(usuario_id):
    exigir_dono_ou_admin(usuario_id)
    return jsonify({"dados": pedido_model.listar_por_usuario(usuario_id), "sucesso": True}), 200


def atualizar_status(pedido_id):
    pedido_service.atualizar_status(pedido_id, validacao.status(validacao.corpo_json()))
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
