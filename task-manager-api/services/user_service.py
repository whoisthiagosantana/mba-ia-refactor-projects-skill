import logging

from database import db, find_by_id
from errors import ConflictError, NotFoundError
from models.task import Task
from models.user import User

logger = logging.getLogger(__name__)


def get_user(user_id):
    user = find_by_id(User, user_id)
    if user is None:
        raise NotFoundError('Usuário não encontrado')
    return user


def find_by_email(email):
    return db.session.scalar(db.select(User).where(User.email == email))


def list_users():
    statement = (db.select(User, db.func.count(Task.id))
                 .outerjoin(Task, Task.user_id == User.id)
                 .group_by(User.id)
                 .order_by(User.id))
    return [{**user.to_dict(), 'task_count': total} for user, total in db.session.execute(statement)]


def user_with_tasks(user):
    tasks = db.session.scalars(db.select(Task).where(Task.user_id == user.id).order_by(Task.id))
    return {**user.to_dict(), 'tasks': [task.to_dict() for task in tasks]}


def _ensure_email_free(email, current_id=None):
    existing = find_by_email(email)
    if existing and existing.id != current_id:
        raise ConflictError('Email já cadastrado')


def create_user(fields):
    _ensure_email_free(fields['email'])
    password = fields.pop('password')
    user = User(**fields)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    logger.info('Usuário criado: id=%s', user.id)
    return user


def update_user(user, fields):
    if 'email' in fields:
        _ensure_email_free(fields['email'], user.id)
    if 'password' in fields:
        user.set_password(fields.pop('password'))
    for name, value in fields.items():
        setattr(user, name, value)
    db.session.commit()
    return user


def delete_user(user):
    """Apaga o usuário e suas tasks na mesma transação."""
    user_id = user.id
    for task in db.session.scalars(db.select(Task).where(Task.user_id == user_id)):
        db.session.delete(task)
    db.session.delete(user)
    db.session.commit()
    logger.info('Usuário deletado: id=%s', user_id)
