"""Casos de uso de tasks. `owner_id=None` significa sem restrição de dono (admin)."""
import logging

from sqlalchemy.orm import joinedload

from database import db, find_by_id
from errors import NotFoundError
from models.category import Category
from models.constants import STATUS_DONE, VALID_STATUSES
from models.task import Task
from models.user import User
from utils.clock import utc_now

logger = logging.getLogger(__name__)


def percentage(part, total):
    return round((part / total) * 100, 2) if total > 0 else 0


def _scoped(statement, owner_id):
    return statement if owner_id is None else statement.where(Task.user_id == owner_id)


def get_task(task_id):
    task = find_by_id(Task, task_id)
    if task is None:
        raise NotFoundError('Task não encontrada')
    return task


def task_detail(task):
    return {**task.to_dict(), 'overdue': task.is_overdue()}


def list_tasks(owner_id):
    statement = db.select(Task).options(joinedload(Task.user), joinedload(Task.category)).order_by(Task.id)
    now = utc_now()
    return [
        {
            **task.to_dict(),
            'overdue': task.is_overdue(now),
            'user_name': task.user.name if task.user else None,
            'category_name': task.category.name if task.category else None,
        }
        for task in db.session.scalars(_scoped(statement, owner_id))
    ]


def list_user_tasks(user_id):
    fields = ('id', 'title', 'description', 'status', 'priority', 'created_at', 'due_date')
    now = utc_now()
    result = []
    for task in db.session.scalars(_scoped(db.select(Task).order_by(Task.id), user_id)):
        data = task.to_dict()
        result.append({**{field: data[field] for field in fields}, 'overdue': task.is_overdue(now)})
    return result


def search_tasks(text, status, priority, user_id):
    statement = db.select(Task).order_by(Task.id)
    if text:
        statement = statement.where(db.or_(Task.title.like(f'%{text}%'), Task.description.like(f'%{text}%')))
    if status:
        statement = statement.where(Task.status == status)
    if priority is not None:
        statement = statement.where(Task.priority == priority)
    return [task.to_dict() for task in db.session.scalars(_scoped(statement, user_id))]


def count_by(column, owner_id=None):
    statement = db.select(column, db.func.count(Task.id)).group_by(column)
    return dict(db.session.execute(_scoped(statement, owner_id)).all())


def task_stats(owner_id):
    by_status = count_by(Task.status, owner_id)
    total = sum(by_status.values())
    overdue = db.select(db.func.count(Task.id)).where(Task.overdue_condition(utc_now()))
    return {
        'total': total,
        **{status: by_status.get(status, 0) for status in VALID_STATUSES},
        'overdue': db.session.scalar(_scoped(overdue, owner_id)),
        'completion_rate': percentage(by_status.get(STATUS_DONE, 0), total),
    }


def _check_references(fields):
    if fields.get('user_id') is not None and find_by_id(User, fields['user_id']) is None:
        raise NotFoundError('Usuário não encontrado')
    if fields.get('category_id') is not None and find_by_id(Category, fields['category_id']) is None:
        raise NotFoundError('Categoria não encontrada')


def create_task(fields):
    _check_references(fields)
    task = Task(**fields)
    db.session.add(task)
    db.session.commit()
    logger.info('Task criada: id=%s', task.id)
    return task


def update_task(task, fields):
    _check_references(fields)
    for name, value in fields.items():
        setattr(task, name, value)
    task.updated_at = utc_now()
    db.session.commit()
    logger.info('Task atualizada: id=%s', task.id)
    return task


def delete_task(task):
    task_id = task.id
    db.session.delete(task)
    db.session.commit()
    logger.info('Task deletada: id=%s', task_id)
