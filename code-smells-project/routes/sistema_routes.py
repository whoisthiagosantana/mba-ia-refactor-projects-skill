from flask import Blueprint

from controllers import sistema_controller

bp = Blueprint("sistema", __name__)

bp.add_url_rule("/", view_func=sistema_controller.index, methods=["GET"])
bp.add_url_rule("/health", view_func=sistema_controller.health, methods=["GET"])
