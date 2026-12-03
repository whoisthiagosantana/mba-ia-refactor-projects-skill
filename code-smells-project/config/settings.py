"""Único ponto de leitura do ambiente."""
import logging
import os
import secrets

logger = logging.getLogger(__name__)

APP_VERSION = "1.0.0"
DEFAULT_PORT = 5000
DEFAULT_MAX_BODY_BYTES = 1024 * 1024
DEFAULT_TOKEN_MAX_AGE_SECONDS = 60 * 60


def _flag(name):
    return os.getenv(name, "false").strip().lower() in ("1", "true", "yes")


def _secret_key():
    value = os.getenv("SECRET_KEY")
    if value:
        return value
    if os.getenv("APP_ENV", "development") == "production":
        raise RuntimeError("SECRET_KEY é obrigatória em produção")
    logger.warning("SECRET_KEY não definida: usando chave efêmera, tokens expiram ao reiniciar")
    return secrets.token_hex(32)


def load_settings():
    debug = _flag("DEBUG")
    origins = os.getenv("CORS_ORIGINS", "*")
    return {
        "SECRET_KEY": _secret_key(),
        "DEBUG": debug,
        # com o depurador ligado, só escuta na rede se HOST for pedido explicitamente
        "HOST": os.getenv("HOST") or ("127.0.0.1" if debug else "0.0.0.0"),
        "PORT": int(os.getenv("PORT", DEFAULT_PORT)),
        "DB_PATH": os.getenv("DB_PATH", "loja.db"),
        "CORS_ORIGINS": [origin.strip() for origin in origins.split(",") if origin.strip()],
        "MAX_CONTENT_LENGTH": int(os.getenv("MAX_CONTENT_LENGTH", DEFAULT_MAX_BODY_BYTES)),
        "TOKEN_MAX_AGE": int(os.getenv("TOKEN_MAX_AGE", DEFAULT_TOKEN_MAX_AGE_SECONDS)),
        "ADMIN_TOKEN": os.getenv("ADMIN_TOKEN") or None,
        "ENABLE_DANGEROUS_ADMIN": _flag("ENABLE_DANGEROUS_ADMIN"),
        "SEED_ADMIN_PASSWORD": os.getenv("SEED_ADMIN_PASSWORD") or None,
        "SEED_CLIENT_PASSWORD": os.getenv("SEED_CLIENT_PASSWORD") or None,
    }
