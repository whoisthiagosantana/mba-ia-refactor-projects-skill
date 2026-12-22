from flask import Blueprint

from controllers import produto_controller as controller
from middlewares.auth import exigir_admin

bp = Blueprint("produtos", __name__)

bp.add_url_rule("/produtos", "listar", controller.listar, methods=["GET"])
bp.add_url_rule("/produtos/busca", "pesquisar", controller.pesquisar, methods=["GET"])
bp.add_url_rule("/produtos/<int:produto_id>", "buscar", controller.buscar, methods=["GET"])
bp.add_url_rule("/produtos", "criar", exigir_admin(controller.criar), methods=["POST"])
bp.add_url_rule("/produtos/<int:produto_id>", "atualizar", exigir_admin(controller.atualizar), methods=["PUT"])
bp.add_url_rule("/produtos/<int:produto_id>", "excluir", exigir_admin(controller.excluir), methods=["DELETE"])
