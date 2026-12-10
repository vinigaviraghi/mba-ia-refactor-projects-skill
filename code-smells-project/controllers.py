"""Thin HTTP controllers; domain rules live in services."""

import hmac
import logging

from flask import current_app, jsonify, request, session
from werkzeug.exceptions import HTTPException

import models
import services
from database import get_db, reset_db

logger = logging.getLogger(__name__)


def index():
    return jsonify({"mensagem": "Bem-vindo à API da Loja", "versao": "1.0.0",
                    "endpoints": {"produtos": "/produtos", "usuarios": "/usuarios", "pedidos": "/pedidos",
                                  "login": "/login", "relatorios": "/relatorios/vendas", "health": "/health"}})


def list_products():
    return jsonify({"dados": models.list_products(), "sucesso": True})


def search_products():
    rows = services.product_search(request.args)
    return jsonify({"dados": rows, "total": len(rows), "sucesso": True})


def get_product(product_id):
    product = models.get_product(product_id)
    if product is None:
        raise services.ServiceError("Produto não encontrado", 404)
    return jsonify({"dados": product, "sucesso": True})


def create_product():
    product_id = services.product_create(request.get_json(silent=True))
    return jsonify({"dados": {"id": product_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def update_product(product_id):
    services.product_update(product_id, request.get_json(silent=True))
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"})


def delete_product(product_id):
    services.product_delete(product_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"})


def list_users():
    require_admin()
    return jsonify({"dados": models.list_users(), "sucesso": True})


def get_user(user_id):
    user = models.get_user(user_id)
    if user is None:
        raise services.ServiceError("Usuário não encontrado", 404)
    return jsonify({"dados": user, "sucesso": True})


def create_user():
    user_id = services.user_create(request.get_json(silent=True))
    return jsonify({"dados": {"id": user_id}, "sucesso": True}), 201


def login():
    body = request.get_json(silent=True)
    if (not isinstance(body, dict) or not isinstance(body.get("email"), str)
            or not isinstance(body.get("senha"), str) or not body["email"].strip() or not body["senha"]):
        raise services.ServiceError("Email e senha são obrigatórios")
    user = models.authenticate_user(body["email"].strip().lower(), body["senha"])
    if user is None:
        return jsonify({"erro": "Email ou senha inválidos", "sucesso": False}), 401
    session["user_id"] = user["id"]
    session["user_type"] = user["tipo"]
    return jsonify({"dados": user, "sucesso": True, "mensagem": "Login OK"})


def create_order():
    result = services.order_create(request.get_json(silent=True))
    return jsonify({"dados": result, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


def list_orders():
    require_admin()
    return jsonify({"dados": models.list_orders(), "sucesso": True})


def list_user_orders(user_id):
    if session.get("user_id") != user_id and session.get("user_type") != "admin":
        require_admin()
    return jsonify({"dados": models.list_orders(user_id), "sucesso": True})


def update_order_status(order_id):
    require_admin()
    services.order_status(order_id, request.get_json(silent=True))
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"})


def sales_report():
    require_admin()
    return jsonify({"dados": models.sales_report(), "sucesso": True})


def health_check():
    db = get_db()
    db.execute("SELECT 1").fetchone()
    counts = {table: db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
              for table in ("produtos", "usuarios", "pedidos")}
    return jsonify({"status": "ok", "database": "connected", "counts": counts, "versao": "1.0.0"})


def reset_database():
    require_admin()
    reset_db()
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True})


def execute_query():
    # Retain the route for clients while explicitly disabling arbitrary SQL.
    return jsonify({"erro": "Endpoint desativado"}), 410


def require_admin():
    expected = current_app.config.get("ADMIN_TOKEN")
    supplied = request.headers.get("X-Admin-Token", "")
    if not expected or not hmac.compare_digest(supplied, expected):
        raise services.ServiceError("Acesso não autorizado", 401)


def register_error_handlers(app):
    @app.errorhandler(services.ServiceError)
    def handle_service_error(error):
        return jsonify({"erro": str(error)}), error.status

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            return jsonify({"erro": error.description}), error.code
        logger.exception("Unhandled request error", exc_info=error)
        return jsonify({"erro": "Erro interno do servidor"}), 500
