from flask import Blueprint

from controllers import task_controller as controller
from middlewares.auth import require_auth

task_bp = Blueprint('tasks', __name__)

ROUTES = (
    ('GET', '/tasks', controller.list_tasks),
    ('POST', '/tasks', controller.create_task),
    ('GET', '/tasks/<int:task_id>', controller.get_task),
    ('PUT', '/tasks/<int:task_id>', controller.update_task),
    ('DELETE', '/tasks/<int:task_id>', controller.delete_task),
    ('GET', '/tasks/search', controller.search_tasks),
    ('GET', '/tasks/stats', controller.task_stats),
)

for method, path, view in ROUTES:
    task_bp.add_url_rule(path, f'{method.lower()}_{view.__name__}', require_auth(view), methods=[method])
