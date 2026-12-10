from flask import Blueprint
from controllers.task_controller import get_tasks, get_task, create_task, update_task, delete_task, search_tasks, task_stats

task_bp = Blueprint('tasks', __name__)
task_bp.add_url_rule('/tasks', view_func=get_tasks, methods=['GET'])
task_bp.add_url_rule('/tasks/<int:task_id>', view_func=get_task, methods=['GET'])
task_bp.add_url_rule('/tasks', view_func=create_task, methods=['POST'])
task_bp.add_url_rule('/tasks/<int:task_id>', view_func=update_task, methods=['PUT'])
task_bp.add_url_rule('/tasks/<int:task_id>', view_func=delete_task, methods=['DELETE'])
task_bp.add_url_rule('/tasks/search', view_func=search_tasks, methods=['GET'])
task_bp.add_url_rule('/tasks/stats', view_func=task_stats, methods=['GET'])
