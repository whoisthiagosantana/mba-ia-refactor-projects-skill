from flask import Blueprint

from controllers import report_controller as controller
from middlewares.auth import require_admin, require_auth

report_bp = Blueprint('reports', __name__)

report_bp.add_url_rule('/reports/summary', 'summary_report',
                       require_admin(controller.summary_report), methods=['GET'])
report_bp.add_url_rule('/reports/user/<int:user_id>', 'user_report',
                       require_auth(controller.user_report), methods=['GET'])
