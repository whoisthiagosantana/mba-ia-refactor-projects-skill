"""Emissão e verificação de token assinado com expiração."""
from itsdangerous import BadData, URLSafeTimedSerializer

from database import find_by_id
from errors import AuthenticationError, ForbiddenError
from models.user import User
from services import user_service


def _signer(secret_key):
    return URLSafeTimedSerializer(secret_key, salt='auth')


def login(email, password, secret_key):
    user = user_service.find_by_email(email)
    if user is None or not user.check_password(password):
        raise AuthenticationError('Credenciais inválidas')
    if not user.active:
        raise ForbiddenError('Usuário inativo')
    return user, _signer(secret_key).dumps({'uid': user.id})


def user_from_token(token, secret_key, max_age):
    try:
        payload = _signer(secret_key).loads(token, max_age=max_age)
    except BadData:
        raise AuthenticationError('Token inválido') from None
    user = find_by_id(User, payload['uid'])
    if user is None or not user.active:
        raise AuthenticationError('Token inválido')
    return user
