import logging

from database import db, transaction
from errors import NotFoundError, ValidationError
from models.category import Category
from models.constants import DEFAULT_PRIORITY, STATUS_DONE, STATUS_PENDING, VALID_STATUSES
from models.task import Task
from models.user import User
from services import validators
from services.metrics import completion_rate
from utils.clock import utc_now

logger = logging.getLogger(__name__)

USER_NOT_FOUND = 'Usuário não encontrado'
CATEGORY_NOT_FOUND = 'Categoria não encontrada'


def get_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        raise NotFoundError('Task não encontrada')
    return task


def list_tasks():
    now = utc_now()
    return [task.to_list_dict(now) for task in Task.list_with_relations()]


def task_detail(task_id):
    return get_task(task_id).to_detail_dict(utc_now())


def search_tasks(params):
    found = Task.search(
        text=params.get('q'),
        status=params.get('status'),
        priority=validators.query_integer(params.get('priority'), 'Prioridade inválida'),
        user_id=validators.query_integer(params.get('user_id'), 'Usuário inválido'),
    )
    return [task.to_dict() for task in found]


def create_task(data):
    data = validators.require_body(data)
    if not data.get('title'):
        raise ValidationError('Título é obrigatório')

    fields = {
        'title': validators.title(data['title']),
        'description': validators.optional_text(data.get('description', ''), 'Descrição inválida'),
        'status': validators.status(data.get('status', STATUS_PENDING)),
        'priority': validators.priority(data.get('priority', DEFAULT_PRIORITY)),
        'user_id': validators.reference(data.get('user_id'), User, USER_NOT_FOUND),
        'category_id': validators.reference(data.get('category_id'), Category, CATEGORY_NOT_FOUND),
        'due_date': validators.due_date(data.get('due_date'),
                                        'Formato de data inválido. Use YYYY-MM-DD'),
        'tags': validators.tags(data.get('tags') or None),
    }

    task = Task(**fields)
    with transaction('Erro ao criar task') as session:
        session.add(task)
    logger.info('Task criada: id=%s', task.id)
    return task


UPDATE_VALIDATORS = {
    'title': validators.title,
    'description': lambda value: validators.optional_text(value, 'Descrição inválida'),
    'status': validators.status,
    'priority': validators.priority,
    'user_id': lambda value: validators.reference(value, User, USER_NOT_FOUND),
    'category_id': lambda value: validators.reference(value, Category, CATEGORY_NOT_FOUND),
    'due_date': lambda value: validators.due_date(value, 'Formato de data inválido'),
    'tags': validators.tags,
}


def update_task(task_id, data):
    task = get_task(task_id)
    data = validators.require_body(data)
    changes = {field: validate(data[field])
               for field, validate in UPDATE_VALIDATORS.items() if field in data}

    with transaction('Erro ao atualizar'):
        for field, value in changes.items():
            setattr(task, field, value)
        task.updated_at = utc_now()
    logger.info('Task atualizada: id=%s', task.id)
    return task


def delete_task(task_id):
    task = get_task(task_id)
    with transaction('Erro ao deletar') as session:
        session.delete(task)
    logger.info('Task deletada: id=%s', task_id)


def statistics():
    total = Task.count()
    by_status = Task.count_by(Task.status)
    return {
        'total': total,
        **{name: by_status.get(name, 0) for name in VALID_STATUSES},
        'overdue': Task.count_overdue(utc_now()),
        'completion_rate': completion_rate(by_status.get(STATUS_DONE, 0), total),
    }
