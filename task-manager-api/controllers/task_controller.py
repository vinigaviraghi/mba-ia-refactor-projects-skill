from flask import request, jsonify, g
from database import db
from models.task import Task
from models.user import User
from models.category import Category
from datetime import datetime
from sqlalchemy.orm import joinedload
from services.task_service import TaskService
import json, os, sys, time
import logging

def get_tasks():
    try:
        tasks = Task.query.options(joinedload(Task.user), joinedload(Task.category)).all()
        result = []
        for t in tasks:
            task_data = {}
            task_data['id'] = t.id
            task_data['title'] = t.title
            task_data['description'] = t.description
            task_data['status'] = t.status
            task_data['priority'] = t.priority
            task_data['user_id'] = t.user_id
            task_data['category_id'] = t.category_id
            task_data['created_at'] = str(t.created_at)
            task_data['updated_at'] = str(t.updated_at)
            task_data['due_date'] = str(t.due_date) if t.due_date else None
            task_data['tags'] = t.tags.split(',') if t.tags else []

            if t.due_date:
                if t.due_date < datetime.utcnow():
                    if t.status != 'done' and t.status != 'cancelled':
                        task_data['overdue'] = True
                    else:
                        task_data['overdue'] = False
                else:
                    task_data['overdue'] = False
            else:
                task_data['overdue'] = False

            if t.user_id:
                task_data['user_name'] = t.user.name if t.user else None
            else:
                task_data['user_name'] = None

            if t.category_id:
                task_data['category_name'] = t.category.name if t.category else None
            else:
                task_data['category_name'] = None

            result.append(task_data)

        return jsonify(result), 200
    except Exception:
        return jsonify({'error': 'Erro interno'}), 500

def get_task(task_id):
    task = db.session.get(Task, task_id)
    if task:
        data = task.to_dict()

        if task.due_date:
            if task.due_date < datetime.utcnow():
                if task.status != 'done' and task.status != 'cancelled':
                    data['overdue'] = True
                else:
                    data['overdue'] = False
            else:
                data['overdue'] = False
        else:
            data['overdue'] = False
        return jsonify(data), 200
    else:
        return jsonify({'error': 'Task não encontrada'}), 404

def create_task():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    title = data.get('title')
    if not title:
        return jsonify({'error': 'Título é obrigatório'}), 400

    if len(title) < 3:
        return jsonify({'error': 'Título muito curto'}), 400

    if len(title) > 200:
        return jsonify({'error': 'Título muito longo'}), 400

    description = data.get('description', '')
    status = data.get('status', 'pending')
    priority = data.get('priority', 3)
    user_id = data.get('user_id')
    category_id = data.get('category_id')
    due_date = data.get('due_date')
    tags = data.get('tags')

    if user_id and user_id != g.current_user.id and g.current_user.role not in ('admin', 'manager'):
        return jsonify({'error': 'Permissão insuficiente'}), 403
    if not user_id:
        user_id = g.current_user.id

    if status not in ['pending', 'in_progress', 'done', 'cancelled']:
        return jsonify({'error': 'Status inválido'}), 400

    if priority < 1 or priority > 5:
        return jsonify({'error': 'Prioridade deve ser entre 1 e 5'}), 400

    if user_id:
        user = db.session.get(User, user_id)
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404

    if category_id:
        cat = db.session.get(Category, category_id)
        if not cat:
            return jsonify({'error': 'Categoria não encontrada'}), 404

    task = Task()
    task.title = title
    task.description = description
    task.status = status
    task.priority = priority
    task.user_id = user_id
    task.category_id = category_id

    if due_date:
        try:
            task.due_date = datetime.strptime(due_date, '%Y-%m-%d')
        except Exception:
            return jsonify({'error': 'Formato de data inválido. Use YYYY-MM-DD'}), 400

    if tags:
        if type(tags) == list:
            task.tags = ','.join(tags)
        else:
            task.tags = tags

    try:
        db.session.add(task)
        db.session.commit()
        logging.getLogger(__name__).info('Task created: %s', task.id)
        return jsonify(task.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        logging.getLogger(__name__).exception('Task creation failed')
        return jsonify({'error': 'Erro ao criar task'}), 500

def update_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({'error': 'Task não encontrada'}), 404
    if task.user_id and task.user_id != g.current_user.id and g.current_user.role not in ('admin', 'manager'):
        return jsonify({'error': 'Permissão insuficiente'}), 403

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    if 'title' in data:
        if len(data['title']) < 3:
            return jsonify({'error': 'Título muito curto'}), 400
        if len(data['title']) > 200:
            return jsonify({'error': 'Título muito longo'}), 400
        task.title = data['title']

    if 'description' in data:
        task.description = data['description']

    if 'status' in data:
        if data['status'] not in ['pending', 'in_progress', 'done', 'cancelled']:
            return jsonify({'error': 'Status inválido'}), 400
        task.status = data['status']

    if 'priority' in data:
        if data['priority'] < 1 or data['priority'] > 5:
            return jsonify({'error': 'Prioridade deve ser entre 1 e 5'}), 400
        task.priority = data['priority']

    if 'user_id' in data:
        if data['user_id']:
            user = db.session.get(User, data['user_id'])
            if not user:
                return jsonify({'error': 'Usuário não encontrado'}), 404
        task.user_id = data['user_id']

    if 'category_id' in data:
        if data['category_id']:
            cat = db.session.get(Category, data['category_id'])
            if not cat:
                return jsonify({'error': 'Categoria não encontrada'}), 404
        task.category_id = data['category_id']

    if 'due_date' in data:
        if data['due_date']:
            try:
                task.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d')
            except Exception:
                return jsonify({'error': 'Formato de data inválido'}), 400
        else:
            task.due_date = None

    if 'tags' in data:
        if type(data['tags']) == list:
            task.tags = ','.join(data['tags'])
        else:
            task.tags = data['tags']

    task.updated_at = datetime.utcnow()

    try:
        db.session.commit()
        logging.getLogger(__name__).info('Task updated: %s', task.id)
        return jsonify(task.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao atualizar'}), 500

def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({'error': 'Task não encontrada'}), 404
    if task.user_id and task.user_id != g.current_user.id and g.current_user.role not in ('admin', 'manager'):
        return jsonify({'error': 'Permissão insuficiente'}), 403

    try:
        db.session.delete(task)
        db.session.commit()
        logging.getLogger(__name__).info('Task deleted: %s', task_id)
        return jsonify({'message': 'Task deletada com sucesso'}), 200
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Erro ao deletar'}), 500

def search_tasks():
    query = request.args.get('q', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')
    user_id = request.args.get('user_id', '')
    try:
        priority = int(priority) if priority else None
        user_id = int(user_id) if user_id else None
    except ValueError:
        return jsonify({'error': 'priority e user_id devem ser números inteiros'}), 400
    if priority is not None and not 1 <= priority <= 5:
        return jsonify({'error': 'priority deve estar entre 1 e 5'}), 400
    if user_id is not None and user_id < 1:
        return jsonify({'error': 'user_id inválido'}), 400

    tasks = Task.query

    if query:
        tasks = tasks.filter(
            db.or_(
                Task.title.like(f'%{query}%'),
                Task.description.like(f'%{query}%')
            )
        )

    if status:
        tasks = tasks.filter(Task.status == status)

    if priority is not None:
        tasks = tasks.filter(Task.priority == priority)

    if user_id is not None:
        tasks = tasks.filter(Task.user_id == user_id)

    results = tasks.all()
    output = []
    for t in results:
        output.append(t.to_dict())

    return jsonify(output), 200

def task_stats():
    return jsonify(TaskService.statistics()), 200
