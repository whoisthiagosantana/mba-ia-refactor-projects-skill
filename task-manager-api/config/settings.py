"""Único ponto de leitura do ambiente."""
import logging
import os
import secrets

logger = logging.getLogger(__name__)

LOOPBACK_HOSTS = ('127.0.0.1', 'localhost', '::1')


def _secret_key():
    value = os.getenv('SECRET_KEY')
    if value:
        return value
    if os.getenv('APP_ENV') == 'production':
        raise RuntimeError('SECRET_KEY é obrigatória em produção')
    logger.warning('SECRET_KEY ausente: usando chave efêmera (tokens expiram ao reiniciar)')
    return secrets.token_hex(32)


def load_settings():
    origins = os.getenv('CORS_ORIGINS', '')
    return {
        'SECRET_KEY': _secret_key(),
        'SQLALCHEMY_DATABASE_URI': os.getenv('DATABASE_URL', 'sqlite:///tasks.db'),
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'MAX_CONTENT_LENGTH': int(os.getenv('MAX_CONTENT_LENGTH', str(1024 * 1024))),
        'TOKEN_MAX_AGE': int(os.getenv('TOKEN_MAX_AGE', '3600')),
        'ADMIN_TOKEN': os.getenv('ADMIN_TOKEN') or None,
        'CORS_ORIGINS': [origin.strip() for origin in origins.split(',') if origin.strip()],
        'DEBUG': os.getenv('DEBUG', 'false').lower() == 'true',
        'HOST': os.getenv('HOST', '0.0.0.0'),
        'PORT': int(os.getenv('PORT', '5000')),
    }
