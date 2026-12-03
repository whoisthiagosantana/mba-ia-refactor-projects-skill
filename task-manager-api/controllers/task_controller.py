from flask import jsonify, request

from services import task_service


def list_tasks():
    return jsonify(task_service.list_tasks()), 200


def get_task(task_id):
    return jsonify(task_service.task_detail(task_id)), 200


def create_task():
    task = task_service.create_task(request.get_json())
    return jsonify(task.to_dict()), 201


def update_task(task_id):
    # get_json só é chamado depois de confirmar que a task existe
    task_service.get_task(task_id)
    task = task_service.update_task(task_id, request.get_json())
    return jsonify(task.to_dict()), 200


def delete_task(task_id):
    task_service.delete_task(task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


def search_tasks():
    return jsonify(task_service.search_tasks(request.args)), 200


def task_stats():
    return jsonify(task_service.statistics()), 200
