import logging

from flask import jsonify

from controllers import validacao
from errors import DomainError
from middlewares.auth import emitir_token, exigir_dono_ou_admin
from models import usuario_model
from services import usuario_service

logger = logging.getLogger(__name__)


def listar():
    return jsonify({"dados": usuario_model.listar(), "sucesso": True}), 200


def buscar(usuario_id):
    exigir_dono_ou_admin(usuario_id)
    usuario = usuario_model.buscar_por_id(usuario_id)
    if usuario is None:
        raise DomainError("Usuário não encontrado", 404)
    return jsonify({"dados": usuario, "sucesso": True}), 200


def criar():
    # o campo "tipo" do corpo é ignorado: cadastro público sempre cria cliente
    nome, email, senha = validacao.textos_obrigatorios(
        validacao.corpo_json(), ("nome", "email", "senha"), "Nome, email e senha são obrigatórios"
    )
    usuario_id = usuario_service.cadastrar(nome, email, senha)
    logger.info("Usuário %s criado", usuario_id)
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


def login():
    mensagem = "Email e senha são obrigatórios"
    email, senha = validacao.textos_obrigatorios(
        validacao.corpo_json(mensagem), ("email", "senha"), mensagem
    )
    usuario = usuario_model.autenticar(email, senha)
    if usuario is None:
        logger.warning("Falha de login")
        raise DomainError("Email ou senha inválidos", 401, sucesso=False)
    logger.info("Login do usuário %s", usuario["id"])
    return jsonify({"dados": usuario, "token": emitir_token(usuario["id"]), "sucesso": True,
                    "mensagem": "Login OK"}), 200
