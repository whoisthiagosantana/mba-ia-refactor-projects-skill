from database import db, transaction
from errors import NotFoundError
from models.category import Category
from models.constants import DEFAULT_COLOR
from models.task import Task
from services import validators

INVALID_DESCRIPTION = 'Descrição inválida'


def get_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        raise NotFoundError('Categoria não encontrada')
    return category


def list_categories():
    counts = Task.count_by(Task.category_id)
    return [{**category.to_dict(), 'task_count': counts.get(category.id, 0)}
            for category in Category.list_all()]


def create_category(data):
    data = validators.require_body(data)
    category = Category(
        name=validators.required_name(data.get('name')),
        description=validators.optional_text(data.get('description', ''), INVALID_DESCRIPTION),
        color=validators.color(data.get('color', DEFAULT_COLOR)),
    )
    with transaction('Erro ao criar categoria') as session:
        session.add(category)
    return category


UPDATE_VALIDATORS = {
    'name': validators.required_name,
    'description': lambda value: validators.optional_text(value, INVALID_DESCRIPTION),
    'color': validators.color,
}


def update_category(category_id, data):
    category = get_category(category_id)
    data = validators.require_object(data)
    changes = {field: validate(data[field])
               for field, validate in UPDATE_VALIDATORS.items() if field in data}
    with transaction('Erro ao atualizar'):
        for field, value in changes.items():
            setattr(category, field, value)
    return category


def delete_category(category_id):
    """As tasks da categoria permanecem; o ORM zera o category_id delas."""
    category = get_category(category_id)
    with transaction('Erro ao deletar') as session:
        session.delete(category)
