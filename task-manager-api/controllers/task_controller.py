from flask import g, jsonify, request

from controllers import validators
from errors import ForbiddenError
from middlewares.auth import ensure_owner_or_admin
from services import task_service


def _body():
    return request.get_json(silent=True)


def _owned_task(task_id):
    task = task_service.get_task(task_id)
    ensure_owner_or_admin(task.user_id)
    return task


def list_tasks():
    return jsonify(task_service.list_tasks(g.principal.scope)), 200


def get_task(task_id):
    return jsonify(task_service.task_detail(_owned_task(task_id))), 200


def create_task():
    fields = validators.new_task(_body())
    if not g.principal.is_admin:
        if fields['user_id'] is None:
            fields['user_id'] = g.principal.user_id
        ensure_owner_or_admin(fields['user_id'])
    return jsonify(task_service.create_task(fields).to_dict()), 201


def update_task(task_id):
    task = _owned_task(task_id)
    fields = validators.task_changes(_body())
    if 'user_id' in fields:
        ensure_owner_or_admin(fields['user_id'])
    return jsonify(task_service.update_task(task, fields).to_dict()), 200


def delete_task(task_id):
    task_service.delete_task(_owned_task(task_id))
    return jsonify({'message': 'Task deletada com sucesso'}), 200


def search_tasks():
    user_id = validators.query_int(request.args.get('user_id'))
    scope = g.principal.scope
    if scope is not None:
        if user_id is not None and user_id != scope:
            raise ForbiddenError('Acesso negado')
        user_id = scope
    results = task_service.search_tasks(
        request.args.get('q', ''),
        request.args.get('status', ''),
        validators.query_int(request.args.get('priority')),
        user_id,
    )
    return jsonify(results), 200


def task_stats():
    return jsonify(task_service.task_stats(g.principal.scope)), 200
