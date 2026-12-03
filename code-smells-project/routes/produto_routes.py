from flask import Blueprint

from controllers import produto_controller as controller
from middlewares.auth import admin_when_configured

bp = Blueprint("produtos", __name__)

bp.add_url_rule("/produtos", view_func=controller.listar, methods=["GET"])
bp.add_url_rule("/produtos/busca", view_func=controller.buscar, methods=["GET"])
bp.add_url_rule("/produtos/<int:produto_id>", view_func=controller.obter, methods=["GET"])
bp.add_url_rule("/produtos", endpoint="criar", view_func=admin_when_configured(controller.criar), methods=["POST"])
bp.add_url_rule("/produtos/<int:produto_id>", endpoint="atualizar",
                view_func=admin_when_configured(controller.atualizar), methods=["PUT"])
bp.add_url_rule("/produtos/<int:produto_id>", endpoint="excluir",
                view_func=admin_when_configured(controller.excluir), methods=["DELETE"])
