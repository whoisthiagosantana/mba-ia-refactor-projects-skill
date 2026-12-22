from flask_sqlalchemy import SQLAlchemy

# maior inteiro aceito pelo SQLite
MAX_ID = 2 ** 63 - 1

db = SQLAlchemy()


def find_by_id(model, entity_id):
    if entity_id is None or not 0 < entity_id <= MAX_ID:
        return None
    return db.session.get(model, entity_id)
