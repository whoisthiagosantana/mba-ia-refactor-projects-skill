from flask import Blueprint

from controllers import usuario_controller as controller
from middlewares.auth import exigir_admin, exigir_autenticacao

bp = Blueprint("usuarios", __name__)

bp.add_url_rule("/usuarios", "listar", exigir_admin(controller.listar), methods=["GET"])
bp.add_url_rule("/usuarios/<int:usuario_id>", "buscar", exigir_autenticacao(controller.buscar), methods=["GET"])
bp.add_url_rule("/usuarios", "criar", controller.criar, methods=["POST"])
bp.add_url_rule("/login", "login", controller.login, methods=["POST"])
