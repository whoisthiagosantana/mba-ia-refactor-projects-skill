"""Cadastro com hash de senha, login e tokens assinados."""
from flask import current_app
from itsdangerous import BadSignature, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from database import transaction
from errors import UnauthorizedError, ValidationError
from models import usuario_model

TOKEN_SALT = "auth"


def _signer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=TOKEN_SALT)


def registrar(nome, email, senha):
    senha_hash = generate_password_hash(senha)
    with transaction():
        if usuario_model.email_em_uso(email):
            raise ValidationError("Email já cadastrado")
        return usuario_model.criar(nome, email, senha_hash)


def autenticar(email, senha):
    for row in usuario_model.listar_credenciais_por_email(email):
        if check_password_hash(row["senha"], senha):
            usuario = usuario_model.serializar(row, usuario_model.CAMPOS_SESSAO)
            return {**usuario, "token": _signer().dumps({"uid": usuario["id"]})}
    raise UnauthorizedError("Email ou senha inválidos", with_success_flag=True)


def usuario_do_token(token):
    try:
        payload = _signer().loads(token, max_age=current_app.config["TOKEN_MAX_AGE"])
    except BadSignature:  # inclui token expirado
        return None
    return usuario_model.buscar_por_id(payload["uid"])
