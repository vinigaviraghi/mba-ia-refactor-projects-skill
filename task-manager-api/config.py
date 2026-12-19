import os
import secrets


def load_config():
    return {
        'SQLALCHEMY_DATABASE_URI': os.getenv('DATABASE_URL', 'sqlite:///tasks.db'),
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'SECRET_KEY': os.getenv('SECRET_KEY') or secrets.token_hex(32),
        'AUTH_TOKEN_MAX_AGE': int(os.getenv('AUTH_TOKEN_MAX_AGE', '3600')),
        'DEBUG': os.getenv('FLASK_DEBUG', '').lower() == 'true',
    }
