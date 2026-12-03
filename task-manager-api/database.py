import logging
from contextlib import contextmanager

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError

from errors import PersistenceError

db = SQLAlchemy()
logger = logging.getLogger(__name__)


@contextmanager
def transaction(error_message):
    """Um commit por caso de uso, com rollback e log em caso de falha do banco."""
    try:
        yield db.session
        db.session.commit()
    except SQLAlchemyError as error:
        db.session.rollback()
        logger.exception(error_message)
        raise PersistenceError(error_message) from error
