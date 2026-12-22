from datetime import timedelta

from database import db
from models.category import Category
from models.constants import (HIGH_PRIORITY_LIMIT, PRIORITY_LABELS, RECENT_ACTIVITY_DAYS,
                              STATUS_DONE, VALID_STATUSES)
from models.task import Task
from models.user import User
from services.task_service import count_by, percentage
from utils.clock import utc_now


def _count(statement):
    return db.session.scalar(statement)


def _user_productivity():
    done = db.func.count(db.case((Task.status == STATUS_DONE, 1)))
    statement = (db.select(User.id, User.name, db.func.count(Task.id), done)
                 .outerjoin(Task, Task.user_id == User.id)
                 .group_by(User.id)
                 .order_by(User.id))
    return [
        {
            'user_id': user_id,
            'user_name': name,
            'total_tasks': total,
            'completed_tasks': completed,
            'completion_rate': percentage(completed, total),
        }
        for user_id, name, total, completed in db.session.execute(statement)
    ]


def summary():
    now = utc_now()
    since = now - timedelta(days=RECENT_ACTIVITY_DAYS)
    by_status = count_by(Task.status)
    by_priority = count_by(Task.priority)
    overdue = db.session.scalars(
        db.select(Task).where(Task.overdue_condition(now)).order_by(Task.id)).all()
    tasks = db.select(db.func.count(Task.id))

    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': sum(by_status.values()),
            'total_users': _count(db.select(db.func.count(User.id))),
            'total_categories': _count(db.select(db.func.count(Category.id))),
        },
        'tasks_by_status': {status: by_status.get(status, 0) for status in VALID_STATUSES},
        'tasks_by_priority': {label: by_priority.get(level, 0) for level, label in PRIORITY_LABELS.items()},
        'overdue': {
            'count': len(overdue),
            'tasks': [
                {
                    'id': task.id,
                    'title': task.title,
                    'due_date': str(task.due_date),
                    'days_overdue': (now - task.due_date).days,
                }
                for task in overdue
            ],
        },
        'recent_activity': {
            'tasks_created_last_7_days': _count(tasks.where(Task.created_at >= since)),
            'tasks_completed_last_7_days': _count(
                tasks.where(Task.status == STATUS_DONE, Task.updated_at >= since)),
        },
        'user_productivity': _user_productivity(),
    }


def user_report(user):
    tasks = db.session.scalars(db.select(Task).where(Task.user_id == user.id)).all()
    now = utc_now()
    total = len(tasks)
    counts = {status: sum(1 for task in tasks if task.status == status) for status in VALID_STATUSES}
    return {
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': {
            'total_tasks': total,
            **counts,
            'overdue': sum(1 for task in tasks if task.is_overdue(now)),
            'high_priority': sum(1 for task in tasks if task.priority <= HIGH_PRIORITY_LIMIT),
            'completion_rate': percentage(counts[STATUS_DONE], total),
        },
    }
