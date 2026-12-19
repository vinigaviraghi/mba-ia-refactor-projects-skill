from flask import Blueprint
from controllers.task_controller import get_tasks, get_task, create_task, update_task, delete_task, search_tasks, task_stats
from middlewares.auth import require_auth

task_bp = Blueprint('tasks', __name__)
task_bp.add_url_rule('/tasks', view_func=require_auth(get_tasks), methods=['GET'])
task_bp.add_url_rule('/tasks/<int:task_id>', view_func=require_auth(get_task), methods=['GET'])
task_bp.add_url_rule('/tasks', view_func=require_auth(create_task), methods=['POST'])
task_bp.add_url_rule('/tasks/<int:task_id>', view_func=require_auth(update_task), methods=['PUT'])
task_bp.add_url_rule('/tasks/<int:task_id>', view_func=require_auth(delete_task), methods=['DELETE'])
task_bp.add_url_rule('/tasks/search', view_func=require_auth(search_tasks), methods=['GET'])
task_bp.add_url_rule('/tasks/stats', view_func=require_auth(task_stats), methods=['GET'])
