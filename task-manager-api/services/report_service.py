from sqlalchemy import case
from database import db
from models.task import Task
from models.user import User


class ReportService:
    """Own aggregate reporting queries and their domain response shape."""
    @staticmethod
    def user_productivity():
        users = User.query.all()
        rows = db.session.query(
            Task.user_id,
            db.func.count(Task.id),
            db.func.sum(case((Task.status == 'done', 1), else_=0)),
        ).group_by(Task.user_id).all()
        totals_by_user = {user_id: (total, completed or 0) for user_id, total, completed in rows}
        result = []
        for user in users:
            total, completed = totals_by_user.get(user.id, (0, 0))
            result.append({
                'user_id': user.id,
                'user_name': user.name,
                'total_tasks': total,
                'completed_tasks': completed,
                'completion_rate': round((completed / total) * 100, 2) if total else 0,
            })
        return result
