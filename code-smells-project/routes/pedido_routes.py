from flask import Blueprint

from controllers import pedido_controller as controller
from middlewares.auth import exigir_admin, exigir_autenticacao

bp = Blueprint("pedidos", __name__)

bp.add_url_rule("/pedidos", "criar", exigir_autenticacao(controller.criar), methods=["POST"])
bp.add_url_rule("/pedidos", "listar", exigir_admin(controller.listar), methods=["GET"])
bp.add_url_rule("/pedidos/usuario/<int:usuario_id>", "listar_por_usuario",
                exigir_autenticacao(controller.listar_por_usuario), methods=["GET"])
bp.add_url_rule("/pedidos/<int:pedido_id>/status", "atualizar_status",
                exigir_admin(controller.atualizar_status), methods=["PUT"])
