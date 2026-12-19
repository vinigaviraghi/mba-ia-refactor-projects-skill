from flask import Blueprint
from controllers.report_controller import summary_report, user_report, get_categories, create_category, update_category, delete_category
from middlewares.auth import require_auth, require_roles

report_bp = Blueprint('reports', __name__)
report_bp.add_url_rule('/reports/summary', view_func=require_roles('admin', 'manager')(summary_report), methods=['GET'])
report_bp.add_url_rule('/reports/user/<int:user_id>', view_func=require_roles('admin', 'manager')(user_report), methods=['GET'])
report_bp.add_url_rule('/categories', view_func=require_auth(get_categories), methods=['GET'])
report_bp.add_url_rule('/categories', view_func=require_roles('admin', 'manager')(create_category), methods=['POST'])
report_bp.add_url_rule('/categories/<int:cat_id>', view_func=require_roles('admin', 'manager')(update_category), methods=['PUT'])
report_bp.add_url_rule('/categories/<int:cat_id>', view_func=require_roles('admin', 'manager')(delete_category), methods=['DELETE'])
