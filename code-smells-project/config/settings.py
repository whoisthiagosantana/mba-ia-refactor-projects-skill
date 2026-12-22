"""Único ponto de leitura do ambiente."""
import logging
import os
import secrets

logger = logging.getLogger(__name__)

VERSAO = "1.0.0"
PORTA_PADRAO = 5000
TAMANHO_MAXIMO_CORPO = 1024 * 1024
VALIDADE_TOKEN_SEGUNDOS = 8 * 60 * 60


def _secret_key():
    chave = os.getenv("SECRET_KEY")
    if chave:
        return chave
    if os.getenv("APP_ENV") == "production":
        raise RuntimeError("SECRET_KEY é obrigatória em produção")
    logger.warning("SECRET_KEY não definida: usando chave efêmera (tokens expiram ao reiniciar)")
    return secrets.token_hex(32)


def load_settings():
    origens = os.getenv("CORS_ORIGINS", "")
    return {
        "SECRET_KEY": _secret_key(),
        "DEBUG": os.getenv("DEBUG", "false").lower() == "true",
        "HOST": os.getenv("HOST", "0.0.0.0"),
        "PORT": int(os.getenv("PORT", PORTA_PADRAO)),
        "DB_PATH": os.getenv("DB_PATH", "loja.db"),
        "CORS_ORIGINS": [origem.strip() for origem in origens.split(",") if origem.strip()],
        "MAX_CONTENT_LENGTH": TAMANHO_MAXIMO_CORPO,
        "TOKEN_MAX_AGE": VALIDADE_TOKEN_SEGUNDOS,
        "ADMIN_TOKEN": os.getenv("ADMIN_TOKEN"),
        "SEED_ADMIN_PASSWORD": os.getenv("SEED_ADMIN_PASSWORD"),
        "SEED_USER_PASSWORD": os.getenv("SEED_USER_PASSWORD"),
    }
