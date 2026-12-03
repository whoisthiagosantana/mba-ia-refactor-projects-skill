from flask import Blueprint

from controllers import admin_controller as controller
from middlewares.auth import dangerous_operation

bp = Blueprint("admin", __name__)

bp.add_url_rule("/admin/reset-db", endpoint="reset_database",
                view_func=dangerous_operation(controller.reset_database), methods=["POST"])
bp.add_url_rule("/admin/query", endpoint="executar_query",
                view_func=dangerous_operation(controller.executar_query), methods=["POST"])
