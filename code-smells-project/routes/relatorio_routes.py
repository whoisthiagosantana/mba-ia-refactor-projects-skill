from flask import Blueprint

from controllers import relatorio_controller as controller
from middlewares.auth import exigir_admin

bp = Blueprint("relatorios", __name__)

bp.add_url_rule("/relatorios/vendas", "vendas", exigir_admin(controller.vendas), methods=["GET"])
