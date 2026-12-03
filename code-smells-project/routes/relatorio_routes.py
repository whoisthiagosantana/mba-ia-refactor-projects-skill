from flask import Blueprint

from controllers import relatorio_controller as controller
from middlewares.auth import admin_when_configured

bp = Blueprint("relatorios", __name__)

bp.add_url_rule("/relatorios/vendas", endpoint="vendas",
                view_func=admin_when_configured(controller.vendas), methods=["GET"])
