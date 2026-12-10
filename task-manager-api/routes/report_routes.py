from flask import Blueprint
from controllers.report_controller import summary_report, user_report, get_categories, create_category, update_category, delete_category

report_bp = Blueprint('reports', __name__)
report_bp.add_url_rule('/reports/summary', view_func=summary_report, methods=['GET'])
report_bp.add_url_rule('/reports/user/<int:user_id>', view_func=user_report, methods=['GET'])
report_bp.add_url_rule('/categories', view_func=get_categories, methods=['GET'])
report_bp.add_url_rule('/categories', view_func=create_category, methods=['POST'])
report_bp.add_url_rule('/categories/<int:cat_id>', view_func=update_category, methods=['PUT'])
report_bp.add_url_rule('/categories/<int:cat_id>', view_func=delete_category, methods=['DELETE'])
