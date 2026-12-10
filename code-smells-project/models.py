"""SQLite repository functions. SQL values are always bound parameters."""

from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db


def _dict(row):
    return dict(row) if row is not None else None


def list_products():
    return [dict(row) for row in get_db().execute("SELECT * FROM produtos ORDER BY id")]


def get_product(product_id):
    return _dict(get_db().execute("SELECT * FROM produtos WHERE id = ?", (product_id,)).fetchone())


def search_products(term="", category=None, price_min=None, price_max=None):
    sql, values = "SELECT * FROM produtos WHERE 1=1", []
    if term:
        sql += " AND (nome LIKE ? OR descricao LIKE ?)"
        values.extend((f"%{term}%", f"%{term}%"))
    if category:
        sql += " AND categoria = ?"
        values.append(category)
    if price_min is not None:
        sql += " AND preco >= ?"
        values.append(price_min)
    if price_max is not None:
        sql += " AND preco <= ?"
        values.append(price_max)
    return [dict(row) for row in get_db().execute(sql, values)]


def create_product(values):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (values["nome"], values.get("descricao", ""), values["preco"], values["estoque"], values.get("categoria", "geral")),
    )
    db.commit()
    return cursor.lastrowid


def update_product(product_id, values):
    db = get_db()
    cursor = db.execute(
        "UPDATE produtos SET nome=?, descricao=?, preco=?, estoque=?, categoria=? WHERE id=?",
        (values["nome"], values.get("descricao", ""), values["preco"], values["estoque"], values.get("categoria", "geral"), product_id),
    )
    db.commit()
    return cursor.rowcount > 0


def delete_product(product_id):
    db = get_db()
    cursor = db.execute("DELETE FROM produtos WHERE id = ?", (product_id,))
    db.commit()
    return cursor.rowcount > 0


def list_users():
    return [dict(row) for row in get_db().execute("SELECT id, nome, email, tipo, criado_em FROM usuarios ORDER BY id")]


def get_user(user_id):
    return _dict(get_db().execute("SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?", (user_id,)).fetchone())


def create_user(name, email, password):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)",
        (name, email, generate_password_hash(password)),
    )
    db.commit()
    return cursor.lastrowid


def authenticate_user(email, password):
    row = get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    if row and check_password_hash(row["senha"], password):
        return {"id": row["id"], "nome": row["nome"], "email": row["email"], "tipo": row["tipo"]}
    return None


def create_order(user_id, items):
    db = get_db()
    try:
        db.execute("BEGIN")
        total = 0.0
        resolved = []
        for item in items:
            product = db.execute("SELECT * FROM produtos WHERE id = ?", (item["produto_id"],)).fetchone()
            if product is None:
                raise ValueError(f"Produto {item['produto_id']} não encontrado")
            if product["estoque"] < item["quantidade"]:
                raise ValueError(f"Estoque insuficiente para {product['nome']}")
            total += product["preco"] * item["quantidade"]
            resolved.append((product, item["quantidade"]))
        cursor = db.execute("INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)", (user_id, total))
        order_id = cursor.lastrowid
        for product, quantity in resolved:
            db.execute("INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                       (order_id, product["id"], quantity, product["preco"]))
            db.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ?", (quantity, product["id"]))
        db.commit()
        return {"pedido_id": order_id, "total": total}
    except Exception:
        db.rollback()
        raise


def list_orders(user_id=None):
    db = get_db()
    sql = "SELECT * FROM pedidos"
    values = ()
    if user_id is not None:
        sql += " WHERE usuario_id = ?"
        values = (user_id,)
    sql += " ORDER BY id"
    orders = [dict(row) for row in db.execute(sql, values)]
    if not orders:
        return []
    ids = [order["id"] for order in orders]
    placeholders = ",".join("?" for _ in ids)
    rows = db.execute(
        f"SELECT i.pedido_id, i.produto_id, p.nome AS produto_nome, i.quantidade, i.preco_unitario "
        f"FROM itens_pedido i LEFT JOIN produtos p ON p.id=i.produto_id WHERE i.pedido_id IN ({placeholders})",
        ids,
    )
    items = {}
    for row in rows:
        items.setdefault(row["pedido_id"], []).append({
            "produto_id": row["produto_id"], "produto_nome": row["produto_nome"] or "Desconhecido",
            "quantidade": row["quantidade"], "preco_unitario": row["preco_unitario"],
        })
    for order in orders:
        order["itens"] = items.get(order["id"], [])
    return orders


def update_order_status(order_id, status):
    db = get_db()
    cursor = db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, order_id))
    db.commit()
    return cursor.rowcount > 0


def sales_report():
    db = get_db()
    totals = db.execute("SELECT COUNT(*) AS n, COALESCE(SUM(total), 0) AS revenue FROM pedidos").fetchone()
    counts = {row["status"]: row["n"] for row in db.execute("SELECT status, COUNT(*) AS n FROM pedidos GROUP BY status")}
    revenue = totals["revenue"]
    discount = revenue * (0.1 if revenue > 10000 else 0.05 if revenue > 5000 else 0.02 if revenue > 1000 else 0)
    return {"total_pedidos": totals["n"], "faturamento_bruto": round(revenue, 2),
            "desconto_aplicavel": round(discount, 2), "faturamento_liquido": round(revenue - discount, 2),
            "pedidos_pendentes": counts.get("pendente", 0), "pedidos_aprovados": counts.get("aprovado", 0),
            "pedidos_cancelados": counts.get("cancelado", 0),
            "ticket_medio": round(revenue / totals["n"], 2) if totals["n"] else 0}
