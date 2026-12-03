import logging

from itsdangerous import URLSafeTimedSerializer

from database import db, transaction
from errors import (AuthenticationError, ConflictError, ForbiddenError, NotFoundError,
                    ValidationError)
from models.constants import MIN_PASSWORD_LENGTH, ROLE_USER
from models.task import Task
from models.user import User
from services import validators
from utils.clock import utc_now

logger = logging.getLogger(__name__)

TOKEN_SALT = 'auth'
ADMIN_ONLY = 'Acesso restrito a administradores'
DUPLICATE_EMAIL = 'Email já cadastrado'
INVALID_CREDENTIALS = 'Credenciais inválidas'


def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        raise NotFoundError('Usuário não encontrado')
    return user


def list_users():
    totals = Task.totals_by_user()
    return [{**user.to_dict(), 'task_count': totals.get(user.id, (0, 0))[0]}
            for user in User.list_all()]


def user_detail(user_id):
    user = get_user(user_id)
    return {**user.to_dict(), 'tasks': [task.to_dict() for task in Task.list_by_user(user_id)]}


def user_tasks(user_id):
    get_user(user_id)
    now = utc_now()
    return [task.to_user_task_dict(now) for task in Task.list_by_user(user_id)]


def create_user(data, can_manage_roles):
    data = validators.require_body(data)
    name = validators.required_name(data.get('name'))
    if not data.get('email'):
        raise ValidationError('Email é obrigatório')
    if not data.get('password'):
        raise ValidationError('Senha é obrigatória')

    email = validators.email(data['email'])
    password = validators.password(
        data['password'], MIN_PASSWORD_LENGTH,
        f'Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres')
    if User.find_by_email(email):
        raise ConflictError(DUPLICATE_EMAIL)
    role = validators.role(data.get('role', ROLE_USER))
    if role != ROLE_USER and not can_manage_roles:
        raise ForbiddenError(ADMIN_ONLY)

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    with transaction('Erro ao criar usuário') as session:
        session.add(user)
    logger.info('Usuário criado: id=%s', user.id)
    return user


def update_user(user_id, data, can_manage_roles):
    user = get_user(user_id)
    data = validators.require_body(data)
    if not can_manage_roles and ('role' in data or 'active' in data):
        raise ForbiddenError(ADMIN_ONLY)

    changes = {}
    if 'name' in data:
        changes['name'] = validators.required_name(data['name'])
    if 'email' in data:
        email = validators.email(data['email'])
        owner = User.find_by_email(email)
        if owner and owner.id != user_id:
            raise ConflictError(DUPLICATE_EMAIL)
        changes['email'] = email
    new_password = None
    if 'password' in data:
        new_password = validators.password(data['password'], MIN_PASSWORD_LENGTH,
                                           'Senha muito curta')
    if 'role' in data:
        changes['role'] = validators.role(data['role'])
    if 'active' in data:
        changes['active'] = validators.active(data['active'])

    with transaction('Erro ao atualizar'):
        for field, value in changes.items():
            setattr(user, field, value)
        if new_password is not None:
            user.set_password(new_password)
    return user


def delete_user(user_id):
    user = get_user(user_id)
    with transaction('Erro ao deletar') as session:
        Task.delete_by_user(user_id)
        session.delete(user)
    logger.info('Usuário deletado: id=%s', user_id)


def authenticate(data):
    data = validators.require_body(data)
    email, password = data.get('email'), data.get('password')
    if not email or not password:
        raise ValidationError('Email e senha são obrigatórios')
    if not isinstance(email, str) or not isinstance(password, str):
        raise ValidationError(validators.INVALID_BODY)

    user = User.find_by_email(email)
    if user is None or not user.check_password(password):
        raise AuthenticationError(INVALID_CREDENTIALS)
    if not user.active:
        raise ForbiddenError('Usuário inativo')

    if user.has_legacy_password():
        with transaction('Erro interno'):
            user.set_password(password)
        logger.info('Hash de senha migrado: id=%s', user.id)
    return user


def issue_token(user, secret_key):
    """Token assinado e datado; a expiração é conferida por quem o verificar."""
    return URLSafeTimedSerializer(secret_key, salt=TOKEN_SALT).dumps({'uid': user.id})
