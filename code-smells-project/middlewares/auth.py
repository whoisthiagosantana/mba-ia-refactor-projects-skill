"""Token assinado, papel lido do banco e verificação de posse."""
import hmac
from functools import wraps

from flask import current_app, g, request
from itsdangerous import BadData, URLSafeTimedSerializer

from errors import DomainError
from models import usuario_model


def _assinador():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="auth")


def emitir_token(usuario_id):
    return _assinador().dumps({"uid": usuario_id})


def _usuario_do_token():
    esquema, _, token = request.headers.get("Authorization", "").partition(" ")
    if esquema != "Bearer" or not token:
        raise DomainError("Autenticação obrigatória", 401, sucesso=False)
    try:
        conteudo = _assinador().loads(token, max_age=current_app.config["TOKEN_MAX_AGE"])
    except BadData:
        raise DomainError("Token inválido", 401, sucesso=False) from None
    usuario = usuario_model.buscar_por_id(conteudo["uid"])
    if usuario is None:
        raise DomainError("Token inválido", 401, sucesso=False)
    return usuario


def _tem_admin_token():
    esperado = current_app.config.get("ADMIN_TOKEN")
    enviado = request.headers.get("X-Admin-Token", "")
    return bool(esperado) and hmac.compare_digest(enviado.encode(), esperado.encode())


def _identificar():
    if _tem_admin_token():
        return {"id": None, "tipo": usuario_model.TIPO_ADMIN}
    return _usuario_do_token()


def _eh_admin():
    return g.usuario["tipo"] == usuario_model.TIPO_ADMIN


def exigir_autenticacao(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.usuario = _identificar()
        return view(*args, **kwargs)
    return wrapper


def exigir_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.usuario = _identificar()
        if not _eh_admin():
            raise DomainError("Acesso negado", 403, sucesso=False)
        return view(*args, **kwargs)
    return wrapper


def exigir_dono_ou_admin(dono_id):
    if not _eh_admin() and g.usuario["id"] != dono_id:
        raise DomainError("Acesso negado", 403, sucesso=False)
