"""Validação de entrada, usada igualmente na criação e na atualização."""
import re
from datetime import datetime

from database import db
from errors import NotFoundError, ValidationError
from models.constants import (DATE_FORMAT, MAX_PRIORITY, MAX_TITLE_LENGTH, MIN_PRIORITY,
                              MIN_TITLE_LENGTH, VALID_ROLES, VALID_STATUSES)

EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+')
COLOR_PATTERN = re.compile(r'#[0-9a-fA-F]{6}')
MAX_INTEGER = 2 ** 63 - 1
INVALID_BODY = 'Dados inválidos'


def require_body(data):
    if not data or not isinstance(data, dict):
        raise ValidationError(INVALID_BODY)
    return data


def require_object(data):
    """Como require_body, mas aceita objeto vazio."""
    if not isinstance(data, dict):
        raise ValidationError(INVALID_BODY)
    return data


def title(value):
    if not isinstance(value, str):
        raise ValidationError('Título inválido')
    if len(value) < MIN_TITLE_LENGTH:
        raise ValidationError('Título muito curto')
    if len(value) > MAX_TITLE_LENGTH:
        raise ValidationError('Título muito longo')
    return value


def optional_text(value, message):
    if value is not None and not isinstance(value, str):
        raise ValidationError(message)
    return value


def required_name(value):
    if not value:
        raise ValidationError('Nome é obrigatório')
    if not isinstance(value, str):
        raise ValidationError('Nome inválido')
    return value


def status(value):
    if value not in VALID_STATUSES:
        raise ValidationError('Status inválido')
    return value


def priority(value):
    is_integer = isinstance(value, int) and not isinstance(value, bool)
    if not is_integer or not MIN_PRIORITY <= value <= MAX_PRIORITY:
        raise ValidationError(f'Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}')
    return value


def reference(value, model, not_found_message):
    """Id opcional de outra entidade; quando informado, precisa existir."""
    if value is None or value == '':
        return None
    if isinstance(value, str) and value.isdecimal():
        value = int(value)
    is_integer = isinstance(value, int) and not isinstance(value, bool)
    if not is_integer or not 0 < value <= MAX_INTEGER or db.session.get(model, value) is None:
        raise NotFoundError(not_found_message)
    return value


def query_integer(value, message):
    if not value:
        return None
    try:
        number = int(value)
    except ValueError as error:
        raise ValidationError(message) from error
    if abs(number) > MAX_INTEGER:
        raise ValidationError(message)
    return number


def due_date(value, message):
    if not value:
        return None
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except (TypeError, ValueError) as error:
        raise ValidationError(message) from error


def tags(value):
    if value is None or isinstance(value, str):
        return value
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return ','.join(value)
    raise ValidationError('Tags inválidas')


def email(value):
    if not isinstance(value, str) or not EMAIL_PATTERN.fullmatch(value):
        raise ValidationError('Email inválido')
    return value


def password(value, min_length, short_message):
    if not isinstance(value, str):
        raise ValidationError('Senha inválida')
    if len(value) < min_length:
        raise ValidationError(short_message)
    return value


def role(value):
    if value not in VALID_ROLES:
        raise ValidationError('Role inválido')
    return value


def active(value):
    if not isinstance(value, int) or value not in (0, 1):
        raise ValidationError('Valor de active inválido')
    return bool(value)


def color(value):
    if value is None:
        return None
    if not isinstance(value, str) or not COLOR_PATTERN.fullmatch(value):
        raise ValidationError('Cor inválida')
    return value
