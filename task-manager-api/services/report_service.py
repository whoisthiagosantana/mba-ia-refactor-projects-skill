from datetime import timedelta

from models.category import Category
from models.constants import (HIGH_PRIORITY_LIMIT, PRIORITY_LABELS, RECENT_ACTIVITY_DAYS,
                              STATUS_DONE, VALID_STATUSES)
from models.task import Task
from models.user import User
from services.metrics import completion_rate
from services.user_service import get_user
from utils.clock import utc_now


def _user_productivity():
    totals = Task.totals_by_user()
    productivity = []
    for user in User.list_all():
        total, completed = totals.get(user.id, (0, 0))
        productivity.append({
            'user_id': user.id,
            'user_name': user.name,
            'total_tasks': total,
            'completed_tasks': completed,
            'completion_rate': completion_rate(completed, total),
        })
    return productivity


def summary():
    now = utc_now()
    since = now - timedelta(days=RECENT_ACTIVITY_DAYS)
    by_status = Task.count_by(Task.status)
    by_priority = Task.count_by(Task.priority)
    overdue = Task.list_overdue(now)

    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': Task.count(),
            'total_users': User.count(),
            'total_categories': Category.count(),
        },
        'tasks_by_status': {name: by_status.get(name, 0) for name in VALID_STATUSES},
        'tasks_by_priority': {label: by_priority.get(level, 0)
                              for level, label in PRIORITY_LABELS.items()},
        'overdue': {
            'count': len(overdue),
            'tasks': [{
                'id': task.id,
                'title': task.title,
                'due_date': str(task.due_date),
                'days_overdue': (now - task.due_date).days,
            } for task in overdue],
        },
        'recent_activity': {
            'tasks_created_last_7_days': Task.count(Task.created_at >= since),
            'tasks_completed_last_7_days': Task.count(Task.status == STATUS_DONE,
                                                      Task.updated_at >= since),
        },
        'user_productivity': _user_productivity(),
    }


def user_report(user_id):
    user = get_user(user_id)
    tasks = Task.list_by_user(user_id)
    now = utc_now()
    by_status = {name: sum(1 for task in tasks if task.status == name) for name in VALID_STATUSES}

    return {
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': {
            'total_tasks': len(tasks),
            **by_status,
            'overdue': sum(1 for task in tasks if task.is_overdue(now)),
            'high_priority': sum(1 for task in tasks if task.priority <= HIGH_PRIORITY_LIMIT),
            'completion_rate': completion_rate(by_status[STATUS_DONE], len(tasks)),
        },
    }
