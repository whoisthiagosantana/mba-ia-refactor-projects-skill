"""Proteção das operações administrativas pelo cabeçalho X-Admin-Token."""
import hmac
from functools import wraps

from flask import current_app, request

from errors import ForbiddenError

ADMIN_HEADER = 'X-Admin-Token'


def has_admin_access():
    """Sem ADMIN_TOKEN configurado, mantém o comportamento aberto da API original."""
    token = current_app.config.get('ADMIN_TOKEN')
    if not token:
        return True
    sent = request.headers.get(ADMIN_HEADER, '')
    return hmac.compare_digest(sent.encode(), token.encode())


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not has_admin_access():
            raise ForbiddenError('Acesso restrito a administradores')
        return view(*args, **kwargs)
    return wrapper
