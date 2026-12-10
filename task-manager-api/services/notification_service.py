import logging
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage


class NotificationService:
    def __init__(self):
        self.notifications = []
        self.email_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
        self.email_port = int(os.getenv('SMTP_PORT', '587'))
        self.email_user = os.getenv('SMTP_USER', '')
        self.email_password = os.getenv('SMTP_PASSWORD', '')

    def send_email(self, to, subject, body):
        if not self.email_user or not self.email_password:
            logging.getLogger(__name__).info('Email delivery is not configured')
            return False
        message = EmailMessage()
        message['Subject'] = subject
        message['From'] = self.email_user
        message['To'] = to
        message.set_content(body)
        try:
            with smtplib.SMTP(self.email_host, self.email_port, timeout=10) as server:
                server.starttls()
                server.login(self.email_user, self.email_password)
                server.send_message(message)
            return True
        except (smtplib.SMTPException, OSError):
            logging.getLogger(__name__).exception('Email delivery failed')
            return False

    def notify_task_assigned(self, user, task):
        body = f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\nPrioridade: {task.priority}\nStatus: {task.status}"
        self.send_email(user.email, f'Nova task atribuída: {task.title}', body)
        self.notifications.append({'type': 'task_assigned', 'user_id': user.id, 'task_id': task.id, 'timestamp': datetime.utcnow()})

    def notify_task_overdue(self, user, task):
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, f'Task atrasada: {task.title}', body)

    def get_notifications(self, user_id):
        return [notification for notification in self.notifications if notification['user_id'] == user_id]
