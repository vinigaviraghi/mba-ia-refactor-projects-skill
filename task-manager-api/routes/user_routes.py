from flask import Blueprint
from controllers.user_controller import get_users, get_user, create_user, update_user, delete_user, get_user_tasks, login
from middlewares.auth import require_auth, require_owner_or_roles, require_roles

user_bp = Blueprint('users', __name__)
user_bp.add_url_rule('/users', view_func=require_roles('admin')(get_users), methods=['GET'])
user_bp.add_url_rule('/users/<int:user_id>', view_func=require_owner_or_roles('user_id', 'admin')(get_user), methods=['GET'])
user_bp.add_url_rule('/users', view_func=create_user, methods=['POST'])
user_bp.add_url_rule('/users/<int:user_id>', view_func=require_owner_or_roles('user_id', 'admin')(update_user), methods=['PUT'])
user_bp.add_url_rule('/users/<int:user_id>', view_func=require_owner_or_roles('user_id', 'admin')(delete_user), methods=['DELETE'])
user_bp.add_url_rule('/users/<int:user_id>/tasks', view_func=require_owner_or_roles('user_id', 'admin')(get_user_tasks), methods=['GET'])
user_bp.add_url_rule('/login', view_func=login, methods=['POST'])
