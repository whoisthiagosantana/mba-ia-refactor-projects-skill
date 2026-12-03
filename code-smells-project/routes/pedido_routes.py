from flask import Blueprint

from controllers import pedido_controller as controller
from middlewares.auth import admin_when_configured

bp = Blueprint("pedidos", __name__)

bp.add_url_rule("/pedidos", view_func=controller.criar, methods=["POST"])
bp.add_url_rule("/pedidos", endpoint="listar", view_func=admin_when_configured(controller.listar), methods=["GET"])
bp.add_url_rule("/pedidos/usuario/<int:usuario_id>", view_func=controller.listar_por_usuario, methods=["GET"])
bp.add_url_rule("/pedidos/<int:pedido_id>/status", endpoint="atualizar_status",
                view_func=admin_when_configured(controller.atualizar_status), methods=["PUT"])
