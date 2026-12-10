"""API route registration."""

from flask import Blueprint

import controllers

api = Blueprint("api", __name__)

api.add_url_rule("/", "index", controllers.index, methods=["GET"])
api.add_url_rule("/produtos", "list_products", controllers.list_products, methods=["GET"])
api.add_url_rule("/produtos/busca", "search_products", controllers.search_products, methods=["GET"])
api.add_url_rule("/produtos/<int:product_id>", "get_product", controllers.get_product, methods=["GET"])
api.add_url_rule("/produtos", "create_product", controllers.create_product, methods=["POST"])
api.add_url_rule("/produtos/<int:product_id>", "update_product", controllers.update_product, methods=["PUT"])
api.add_url_rule("/produtos/<int:product_id>", "delete_product", controllers.delete_product, methods=["DELETE"])
api.add_url_rule("/usuarios", "list_users", controllers.list_users, methods=["GET"])
api.add_url_rule("/usuarios/<int:user_id>", "get_user", controllers.get_user, methods=["GET"])
api.add_url_rule("/usuarios", "create_user", controllers.create_user, methods=["POST"])
api.add_url_rule("/login", "login", controllers.login, methods=["POST"])
api.add_url_rule("/pedidos", "create_order", controllers.create_order, methods=["POST"])
api.add_url_rule("/pedidos", "list_orders", controllers.list_orders, methods=["GET"])
api.add_url_rule("/pedidos/usuario/<int:user_id>", "list_user_orders", controllers.list_user_orders, methods=["GET"])
api.add_url_rule("/pedidos/<int:order_id>/status", "update_order_status", controllers.update_order_status, methods=["PUT"])
api.add_url_rule("/relatorios/vendas", "sales_report", controllers.sales_report, methods=["GET"])
api.add_url_rule("/health", "health_check", controllers.health_check, methods=["GET"])
api.add_url_rule("/admin/reset-db", "reset_database", controllers.reset_database, methods=["POST"])
api.add_url_rule("/admin/query", "execute_query", controllers.execute_query, methods=["POST"])
