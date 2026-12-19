"""Signed-token authentication and route-level authorization helpers."""
from functools import wraps

from flask import current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from database import db
from models.user import User


def _unauthorized():
    return jsonify({'error': 'Autenticação necessária'}), 401


def _authenticate():
    header = request.headers.get('Authorization', '')
    if not header.startswith('Bearer '):
        return None
    token = header.removeprefix('Bearer ').strip()
    if not token:
        return None
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt='task-manager-auth')
    try:
        payload = serializer.loads(token, max_age=current_app.config['AUTH_TOKEN_MAX_AGE'])
    except (BadSignature, SignatureExpired):
        return None
    user_id = payload.get('user_id') if isinstance(payload, dict) else None
    user = db.session.get(User, user_id)
    if not user or not user.active:
        return None
    g.current_user = user
    return user


def require_auth(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not _authenticate():
            return _unauthorized()
        return view(*args, **kwargs)
    return wrapped


def require_roles(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = _authenticate()
            if not user:
                return _unauthorized()
            if user.role not in roles:
                return jsonify({'error': 'Permissão insuficiente'}), 403
            return view(*args, **kwargs)
        return wrapped
    return decorator


def require_owner_or_roles(parameter, *roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = _authenticate()
            if not user:
                return _unauthorized()
            if user.role not in roles and user.id != kwargs.get(parameter):
                return jsonify({'error': 'Permissão insuficiente'}), 403
            return view(*args, **kwargs)
        return wrapped
    return decorator
