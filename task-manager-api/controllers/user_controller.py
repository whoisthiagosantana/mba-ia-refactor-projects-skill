from flask import current_app, g, jsonify, request

from controllers import validators
from middlewares.auth import ensure_owner_or_admin, is_admin_request
from services import auth_service, task_service, user_service


def _body():
    return request.get_json(silent=True)


def _accessible_user(user_id):
    # posse antes da busca: não revela quais ids existem
    ensure_owner_or_admin(user_id)
    return user_service.get_user(user_id)


def list_users():
    return jsonify(user_service.list_users()), 200


def get_user(user_id):
    return jsonify(user_service.user_with_tasks(_accessible_user(user_id))), 200


def create_user():
    fields = validators.new_user(_body(), may_set_role=is_admin_request())
    return jsonify(user_service.create_user(fields).to_dict()), 201


def update_user(user_id):
    user = _accessible_user(user_id)
    fields = validators.user_changes(_body(), may_administer=g.principal.is_admin)
    return jsonify(user_service.update_user(user, fields).to_dict()), 200


def delete_user(user_id):
    user_service.delete_user(_accessible_user(user_id))
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


def get_user_tasks(user_id):
    return jsonify(task_service.list_user_tasks(_accessible_user(user_id).id)), 200


def login():
    email, password = validators.credentials(_body())
    user, token = auth_service.login(email, password, current_app.config['SECRET_KEY'])
    return jsonify({'message': 'Login realizado com sucesso', 'user': user.to_dict(), 'token': token}), 200
