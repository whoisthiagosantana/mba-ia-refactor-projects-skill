from flask import Blueprint

from controllers import user_controller as controller
from middlewares.auth import require_admin, require_auth

user_bp = Blueprint('users', __name__)


def _route(method, path, view):
    user_bp.add_url_rule(path, f'{method.lower()}_{view.__name__}', view, methods=[method])


# públicas
_route('POST', '/users', controller.create_user)
_route('POST', '/login', controller.login)

# admin
_route('GET', '/users', require_admin(controller.list_users))

# dono ou admin (posse conferida no controller)
_route('GET', '/users/<int:user_id>', require_auth(controller.get_user))
_route('PUT', '/users/<int:user_id>', require_auth(controller.update_user))
_route('DELETE', '/users/<int:user_id>', require_auth(controller.delete_user))
_route('GET', '/users/<int:user_id>/tasks', require_auth(controller.get_user_tasks))
