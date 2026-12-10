from flask import Blueprint
from controllers.user_controller import get_users, get_user, create_user, update_user, delete_user, get_user_tasks, login

user_bp = Blueprint('users', __name__)
user_bp.add_url_rule('/users', view_func=get_users, methods=['GET'])
user_bp.add_url_rule('/users/<int:user_id>', view_func=get_user, methods=['GET'])
user_bp.add_url_rule('/users', view_func=create_user, methods=['POST'])
user_bp.add_url_rule('/users/<int:user_id>', view_func=update_user, methods=['PUT'])
user_bp.add_url_rule('/users/<int:user_id>', view_func=delete_user, methods=['DELETE'])
user_bp.add_url_rule('/users/<int:user_id>/tasks', view_func=get_user_tasks, methods=['GET'])
user_bp.add_url_rule('/login', view_func=login, methods=['POST'])
