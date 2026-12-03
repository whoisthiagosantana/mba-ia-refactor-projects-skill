import logging

from flask import jsonify

from controllers import validators
from errors import NotFoundError
from models import usuario_model
from services import auth_service

logger = logging.getLogger(__name__)


def listar():
    return jsonify({"dados": usuario_model.listar(), "sucesso": True}), 200


def obter(usuario_id):
    usuario = usuario_model.buscar_por_id(usuario_id)
    if not usuario:
        raise NotFoundError("Usuário não encontrado")
    return jsonify({"dados": usuario, "sucesso": True}), 200


def criar():
    usuario_id = auth_service.registrar(*validators.novo_usuario(validators.corpo_json()))
    logger.info("Usuário %s criado", usuario_id)
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


def login():
    email, senha = validators.credenciais(validators.corpo_json_opcional())
    usuario = auth_service.autenticar(email, senha)
    logger.info("Login do usuário %s", usuario["id"])
    return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
