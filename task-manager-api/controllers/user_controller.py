from flask import current_app, jsonify, request

from middlewares.auth import has_admin_access
from services import user_service


def list_users():
    return jsonify(user_service.list_users()), 200


def get_user(user_id):
    return jsonify(user_service.user_detail(user_id)), 200


def create_user():
    user = user_service.create_user(request.get_json(), has_admin_access())
    return jsonify(user.to_dict()), 201


def update_user(user_id):
    # get_json só é chamado depois de confirmar que o usuário existe
    user_service.get_user(user_id)
    user = user_service.update_user(user_id, request.get_json(), has_admin_access())
    return jsonify(user.to_dict()), 200


def delete_user(user_id):
    user_service.delete_user(user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


def list_user_tasks(user_id):
    return jsonify(user_service.user_tasks(user_id)), 200


def login():
    user = user_service.authenticate(request.get_json())
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': user_service.issue_token(user, current_app.config['SECRET_KEY']),
    }), 200
