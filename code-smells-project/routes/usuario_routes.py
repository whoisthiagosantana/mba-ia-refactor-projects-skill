from flask import Blueprint

from controllers import usuario_controller as controller
from middlewares.auth import admin_when_configured

bp = Blueprint("usuarios", __name__)

bp.add_url_rule("/usuarios", endpoint="listar", view_func=admin_when_configured(controller.listar), methods=["GET"])
bp.add_url_rule("/usuarios/<int:usuario_id>", view_func=controller.obter, methods=["GET"])
bp.add_url_rule("/usuarios", view_func=controller.criar, methods=["POST"])
bp.add_url_rule("/login", view_func=controller.login, methods=["POST"])
