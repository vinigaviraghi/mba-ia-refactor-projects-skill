from datetime import datetime
from database import db
from models.task import Task


class TaskService:
    """Own task-level derived business data shared by the API."""
    @staticmethod
    def is_overdue(task, now=None):
        now = now or datetime.utcnow()
        return bool(task.due_date and task.due_date < now and task.status not in ('done', 'cancelled'))

    @staticmethod
    def statistics():
        totals = {status: Task.query.filter_by(status=status).count()
                  for status in ('pending', 'in_progress', 'done', 'cancelled')}
        total = Task.query.count()
        overdue = Task.query.filter(
            Task.due_date < datetime.utcnow(),
            Task.status.notin_(('done', 'cancelled')),
        ).count()
        return {
            'total': total,
            **totals,
            'overdue': overdue,
            'completion_rate': round((totals['done'] / total) * 100, 2) if total else 0,
        }
