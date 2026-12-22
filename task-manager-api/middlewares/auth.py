"""Autenticação por token Bearer ou X-Admin-Token. O papel vem sempre do banco."""
import hmac
from dataclasses import dataclass
from functools import wraps

from flask import current_app, g, request

from errors import AuthenticationError, ForbiddenError
from services import auth_service


@dataclass(frozen=True)
class Principal:
    user_id: int | None
    is_admin: bool

    @property
    def scope(self):
        """Dono a que as listagens ficam restritas; None para admin."""
        return None if self.is_admin else self.user_id


def _has_admin_token():
    expected = current_app.config.get('ADMIN_TOKEN')
    sent = request.headers.get('X-Admin-Token', '')
    return bool(expected) and hmac.compare_digest(sent.encode(), expected.encode())


def authenticate():
    if _has_admin_token():
        return Principal(user_id=None, is_admin=True)
    scheme, _, token = request.headers.get('Authorization', '').partition(' ')
    if scheme != 'Bearer' or not token:
        raise AuthenticationError('Autenticação obrigatória')
    user = auth_service.user_from_token(
        token, current_app.config['SECRET_KEY'], current_app.config['TOKEN_MAX_AGE'])
    return Principal(user_id=user.id, is_admin=user.is_admin)


def require_auth(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.principal = authenticate()
        return view(*args, **kwargs)
    return wrapper


def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.principal = authenticate()
        if not g.principal.is_admin:
            raise ForbiddenError('Acesso negado')
        return view(*args, **kwargs)
    return wrapper


def is_admin_request():
    """Para rotas públicas: credencial ausente ou inválida conta como anônimo."""
    try:
        return authenticate().is_admin
    except AuthenticationError:
        return False


def ensure_owner_or_admin(owner_id):
    if not g.principal.is_admin and g.principal.user_id != owner_id:
        raise ForbiddenError('Acesso negado')
