"""Domain workflows and input rules independent of Flask responses."""

import math

import models

VALID_CATEGORIES = {"informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"}
VALID_ORDER_STATUSES = {"pendente", "aprovado", "enviado", "entregue", "cancelado"}


class ServiceError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def _body_object(body):
    if not isinstance(body, dict) or not body:
        raise ServiceError("Dados inválidos")
    return body


def _product_data(body, creating=True):
    body = _body_object(body)
    required = ("nome", "preco", "estoque")
    if any(key not in body for key in required):
        raise ServiceError("Nome, preço e estoque são obrigatórios")
    name, price, stock = body["nome"], body["preco"], body["estoque"]
    if not isinstance(name, str) or not 2 <= len(name) <= 200:
        raise ServiceError("Nome deve ter entre 2 e 200 caracteres")
    if isinstance(price, bool) or not isinstance(price, (int, float)) or not math.isfinite(price) or price < 0:
        raise ServiceError("Preço inválido")
    if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
        raise ServiceError("Estoque inválido")
    category = body.get("categoria", "geral")
    if not isinstance(category, str) or category not in VALID_CATEGORIES:
        raise ServiceError("Categoria inválida")
    return {"nome": name, "descricao": str(body.get("descricao", "")), "preco": price,
            "estoque": stock, "categoria": category}


def product_create(body):
    return models.create_product(_product_data(body))


def product_update(product_id, body):
    data = _product_data(body, creating=False)
    if not models.update_product(product_id, data):
        raise ServiceError("Produto não encontrado", 404)


def product_delete(product_id):
    if not models.delete_product(product_id):
        raise ServiceError("Produto não encontrado", 404)


def product_search(args):
    term, category = args.get("q", ""), args.get("categoria")
    try:
        price_min = float(args["preco_min"]) if args.get("preco_min") is not None else None
        price_max = float(args["preco_max"]) if args.get("preco_max") is not None else None
    except (ValueError, TypeError):
        raise ServiceError("Faixa de preço inválida") from None
    if any(value is not None and (not math.isfinite(value) or value < 0) for value in (price_min, price_max)):
        raise ServiceError("Faixa de preço inválida")
    if price_min is not None and price_max is not None and price_min > price_max:
        raise ServiceError("Preço mínimo maior que o máximo")
    return models.search_products(term, category, price_min, price_max)


def user_create(body):
    body = _body_object(body)
    name, email, password = body.get("nome"), body.get("email"), body.get("senha")
    if not all(isinstance(value, str) and value.strip() for value in (name, email, password)):
        raise ServiceError("Nome, email e senha são obrigatórios")
    if len(password) < 8:
        raise ServiceError("Senha deve ter pelo menos 8 caracteres")
    try:
        return models.create_user(name.strip(), email.strip().lower(), password)
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            raise ServiceError("Email já cadastrado", 409) from None
        raise


def order_create(body):
    body = _body_object(body)
    user_id, items = body.get("usuario_id"), body.get("itens")
    if not isinstance(user_id, int) or isinstance(user_id, bool) or user_id < 1:
        raise ServiceError("Usuario ID inválido")
    if not models.get_user(user_id):
        raise ServiceError("Usuário não encontrado", 404)
    if not isinstance(items, list) or not items:
        raise ServiceError("Pedido deve ter pelo menos 1 item")
    normalized = []
    for item in items:
        if not isinstance(item, dict):
            raise ServiceError("Item inválido")
        product_id, quantity = item.get("produto_id"), item.get("quantidade")
        if not isinstance(product_id, int) or isinstance(product_id, bool) or product_id < 1:
            raise ServiceError("Produto inválido")
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 1:
            raise ServiceError("Quantidade inválida")
        normalized.append({"produto_id": product_id, "quantidade": quantity})
    try:
        return models.create_order(user_id, normalized)
    except ValueError as exc:
        raise ServiceError(str(exc), 400) from None


def order_status(order_id, body):
    body = _body_object(body)
    status = body.get("status")
    if status not in VALID_ORDER_STATUSES:
        raise ServiceError("Status inválido")
    if not models.update_order_status(order_id, status):
        raise ServiceError("Pedido não encontrado", 404)
