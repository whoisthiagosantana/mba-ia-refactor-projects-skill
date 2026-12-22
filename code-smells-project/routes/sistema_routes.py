from flask import Blueprint

from controllers import sistema_controller as controller
from middlewares.auth import exigir_admin

bp = Blueprint("sistema", __name__)

bp.add_url_rule("/", "index", controller.index, methods=["GET"])
bp.add_url_rule("/health", "health", controller.health, methods=["GET"])
bp.add_url_rule("/admin/reset-db", "resetar_banco", exigir_admin(controller.resetar_banco),
                methods=["POST"])
bp.add_url_rule("/admin/query", "consulta_removida", controller.consulta_removida, methods=["POST"])
