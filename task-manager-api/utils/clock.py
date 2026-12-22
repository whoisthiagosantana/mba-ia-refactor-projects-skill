from datetime import datetime, timezone


def utc_now():
    """UTC sem timezone, compatível com as colunas DateTime existentes."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
