from datetime import datetime, timezone


def utc_now():
    """UTC sem timezone, compatível com as colunas DateTime já gravadas."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
