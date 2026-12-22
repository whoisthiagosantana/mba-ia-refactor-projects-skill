from database import db, find_by_id
from errors import NotFoundError
from models.category import Category
from models.task import Task


def get_category(category_id):
    category = find_by_id(Category, category_id)
    if category is None:
        raise NotFoundError('Categoria não encontrada')
    return category


def list_categories():
    statement = (db.select(Category, db.func.count(Task.id))
                 .outerjoin(Task, Task.category_id == Category.id)
                 .group_by(Category.id)
                 .order_by(Category.id))
    return [{**category.to_dict(), 'task_count': total} for category, total in db.session.execute(statement)]


def create_category(fields):
    category = Category(**fields)
    db.session.add(category)
    db.session.commit()
    return category


def update_category(category, fields):
    for name, value in fields.items():
        setattr(category, name, value)
    db.session.commit()
    return category


def delete_category(category):
    """O relacionamento do ORM desvincula as tasks na mesma transação."""
    db.session.delete(category)
    db.session.commit()
