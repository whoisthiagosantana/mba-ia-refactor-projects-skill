"""Proteção das rotas administrativas."""
import hmac
from functools import wraps

from flask import current_app, request

from errors import ForbiddenError, UnauthorizedError
from models import usuario_model
from services import auth_service

ADMIN_HEADER = "X-Admin-Token"
BEARER_PREFIX = "Bearer "


def _tem_token_admin():
    esperado = current_app.config["ADMIN_TOKEN"]
    enviado = request.headers.get(ADMIN_HEADER, "")
    return bool(esperado) and hmac.compare_digest(enviado.encode(), esperado.encode())


def _logado_como_admin():
    cabecalho = request.headers.get("Authorization", "")
    if not cabecalho.startswith(BEARER_PREFIX):
        return False
    usuario = auth_service.usuario_do_token(cabecalho[len(BEARER_PREFIX):])
    return bool(usuario) and usuario["tipo"] == usuario_model.TIPO_ADMIN


def admin_when_configured(view):
    """Exige credencial de administrador somente se ADMIN_TOKEN estiver definido."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_app.config["ADMIN_TOKEN"] and not (_tem_token_admin() or _logado_como_admin()):
            raise UnauthorizedError("Não autorizado", with_success_flag=True)
        return view(*args, **kwargs)
    return wrapper


def dangerous_operation(view):
    """Desligada por padrão: exige habilitação explícita e o token no cabeçalho."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not (current_app.config["ENABLE_DANGEROUS_ADMIN"] and _tem_token_admin()):
            raise ForbiddenError("Operação administrativa desabilitada", with_success_flag=True)
        return view(*args, **kwargs)
    return wrapper
