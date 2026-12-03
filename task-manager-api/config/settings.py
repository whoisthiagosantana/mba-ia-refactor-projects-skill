"""Único ponto de leitura de variáveis de ambiente da aplicação."""
import logging
import os
import secrets

logger = logging.getLogger(__name__)

DEFAULT_DATABASE_URL = 'sqlite:///tasks.db'
DEFAULT_HOST = '0.0.0.0'
DEFAULT_PORT = 5000
DEFAULT_MAX_CONTENT_LENGTH = 1024 * 1024


def _flag(name):
    return os.getenv(name, 'false').strip().lower() in ('1', 'true', 'yes')


def _secret_key():
    key = os.getenv('SECRET_KEY')
    if key:
        return key
    if os.getenv('APP_ENV', 'development') == 'production':
        raise RuntimeError('SECRET_KEY é obrigatória quando APP_ENV=production')
    logger.warning('SECRET_KEY não definida: usando chave temporária, válida só até o próximo boot')
    return secrets.token_hex(32)


def load_config():
    origins = os.getenv('CORS_ORIGINS', '*')
    return {
        'SECRET_KEY': _secret_key(),
        'SQLALCHEMY_DATABASE_URI': os.getenv('DATABASE_URL', DEFAULT_DATABASE_URL),
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'DEBUG': _flag('DEBUG'),
        'HOST': os.getenv('HOST', DEFAULT_HOST),
        'PORT': int(os.getenv('PORT', DEFAULT_PORT)),
        'CORS_ORIGINS': [origin.strip() for origin in origins.split(',') if origin.strip()],
        'MAX_CONTENT_LENGTH': int(os.getenv('MAX_CONTENT_LENGTH', DEFAULT_MAX_CONTENT_LENGTH)),
        'ADMIN_TOKEN': os.getenv('ADMIN_TOKEN') or None,
    }
