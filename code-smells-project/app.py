"""Flask composition root."""

import os

from flask import Flask
from flask_cors import CORS

import controllers
from database import close_db, init_db
from routes import api


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "local-development-key-change-me"),
        DATABASE=os.environ.get("DATABASE_PATH", os.path.join(os.path.dirname(__file__), "loja.db")),
        ADMIN_TOKEN=os.environ.get("ADMIN_TOKEN"),
        DEBUG=False,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("APP_ENV", "development").lower() == "production",
    )
    if test_config:
        app.config.update(test_config)
    if not app.testing and os.environ.get("APP_ENV", "development").lower() == "production":
        if not os.environ.get("SECRET_KEY"):
            raise RuntimeError("SECRET_KEY must be set in production")
    CORS(app)
    app.register_blueprint(api)
    app.teardown_appcontext(close_db)
    controllers.register_error_handlers(app)
    init_db(app)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(host=os.environ.get("HOST", "127.0.0.1"),
            port=int(os.environ.get("PORT", "5000")), debug=False)
