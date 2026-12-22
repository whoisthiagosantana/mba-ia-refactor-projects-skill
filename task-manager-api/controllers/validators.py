"""Validação da entrada HTTP. `partial=True` é o caso de atualização."""
import re
from datetime import datetime

from database import MAX_ID
from errors import ValidationError
from models.constants import (DEFAULT_COLOR, DEFAULT_PRIORITY, MAX_PRIORITY, MAX_TITLE_LENGTH,
                              MIN_PASSWORD_LENGTH, MIN_PRIORITY, MIN_TITLE_LENGTH, ROLE_USER, STATUS_PENDING,
                              VALID_ROLES, VALID_STATUSES)

EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+')
COLOR_PATTERN = re.compile(r'#[0-9a-fA-F]{6}')
DATE_FORMAT = '%Y-%m-%d'


def require_body(data, allow_empty=False):
    if not isinstance(data, dict) or (not data and not allow_empty):
        raise ValidationError('Dados inválidos')
    return data


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _text(value, message):
    if not isinstance(value, str):
        raise ValidationError(message)
    return value


def _optional_text(value, message):
    return None if value is None else _text(value, message)


def _title(value):
    title = _text(value, 'Título inválido')
    if len(title) < MIN_TITLE_LENGTH:
        raise ValidationError('Título muito curto')
    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError('Título muito longo')
    return title


def _status(value):
    if value not in VALID_STATUSES:
        raise ValidationError('Status inválido')
    return value


def _priority(value):
    if not _is_int(value):
        raise ValidationError('Prioridade inválida')
    if not MIN_PRIORITY <= value <= MAX_PRIORITY:
        raise ValidationError('Prioridade deve ser entre 1 e 5')
    return value


def _reference(value, message):
    if value is None:
        return None
    if not _is_int(value):
        raise ValidationError(message)
    return value


def _due_date(value, message):
    if not value:
        return None
    try:
        return datetime.strptime(_text(value, message), DATE_FORMAT)
    except ValueError:
        raise ValidationError(message) from None


def _tags(value):
    if isinstance(value, list) and all(isinstance(tag, str) for tag in value):
        return ','.join(value)
    if value is None or isinstance(value, str):
        return value
    raise ValidationError('Tags inválidas')


def new_task(data):
    require_body(data)
    if not data.get('title'):
        raise ValidationError('Título é obrigatório')
    return {
        'title': _title(data['title']),
        'description': _optional_text(data.get('description', ''), 'Descrição inválida'),
        'status': _status(data.get('status', STATUS_PENDING)),
        'priority': _priority(data.get('priority', DEFAULT_PRIORITY)),
        'user_id': _reference(data.get('user_id'), 'Usuário inválido'),
        'category_id': _reference(data.get('category_id'), 'Categoria inválida'),
        'due_date': _due_date(data.get('due_date'), 'Formato de data inválido. Use YYYY-MM-DD'),
        'tags': _tags(data.get('tags') or None),
    }


def task_changes(data):
    require_body(data)
    rules = {
        'title': _title,
        'description': lambda value: _optional_text(value, 'Descrição inválida'),
        'status': _status,
        'priority': _priority,
        'user_id': lambda value: _reference(value, 'Usuário inválido'),
        'category_id': lambda value: _reference(value, 'Categoria inválida'),
        'due_date': lambda value: _due_date(value, 'Formato de data inválido'),
        'tags': _tags,
    }
    return {name: rule(data[name]) for name, rule in rules.items() if name in data}


def _name(value):
    name = _text(value, 'Nome inválido')
    if not name.strip():
        raise ValidationError('Nome é obrigatório')
    return name


def _email(value):
    if not isinstance(value, str) or not EMAIL_PATTERN.fullmatch(value):
        raise ValidationError('Email inválido')
    return value


def _password(value, message):
    if not isinstance(value, str) or len(value) < MIN_PASSWORD_LENGTH:
        raise ValidationError(message)
    return value


def _role(value):
    if value not in VALID_ROLES:
        raise ValidationError('Role inválido')
    return value


def _active(value):
    if not isinstance(value, bool):
        raise ValidationError('Campo active inválido')
    return value


def new_user(data, may_set_role):
    require_body(data)
    for field, message in (('name', 'Nome é obrigatório'), ('email', 'Email é obrigatório'),
                           ('password', 'Senha é obrigatória')):
        if not data.get(field):
            raise ValidationError(message)
    return {
        'name': _name(data['name']),
        'email': _email(data['email']),
        'password': _password(data['password'],
                              f'Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres'),
        'role': _role(data.get('role', ROLE_USER)) if may_set_role else ROLE_USER,
    }


def user_changes(data, may_administer):
    require_body(data)
    rules = {
        'name': _name,
        'email': _email,
        'password': lambda value: _password(value, 'Senha muito curta'),
    }
    if may_administer:
        rules.update(role=_role, active=_active)
    return {name: rule(data[name]) for name, rule in rules.items() if name in data}


def credentials(data):
    require_body(data)
    email, password = data.get('email'), data.get('password')
    if not email or not password:
        raise ValidationError('Email e senha são obrigatórios')
    if not isinstance(email, str) or not isinstance(password, str):
        raise ValidationError('Dados inválidos')
    return email, password


def _color(value):
    if not isinstance(value, str) or not COLOR_PATTERN.fullmatch(value):
        raise ValidationError('Cor inválida')
    return value


def new_category(data):
    require_body(data)
    if not data.get('name'):
        raise ValidationError('Nome é obrigatório')
    return {
        'name': _name(data['name']),
        'description': _optional_text(data.get('description', ''), 'Descrição inválida'),
        'color': _color(data.get('color', DEFAULT_COLOR)),
    }


def category_changes(data):
    require_body(data, allow_empty=True)
    rules = {
        'name': _name,
        'description': lambda value: _optional_text(value, 'Descrição inválida'),
        'color': _color,
    }
    return {name: rule(data[name]) for name, rule in rules.items() if name in data}


def query_int(value):
    """Parâmetro de query opcional: vazio vira None."""
    if not value:
        return None
    try:
        number = int(value)
    except ValueError:
        raise ValidationError('Parâmetro inválido') from None
    if abs(number) > MAX_ID:
        raise ValidationError('Parâmetro inválido')
    return number
