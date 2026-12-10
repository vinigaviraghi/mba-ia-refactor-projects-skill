"""Request-scoped SQLite connections and schema initialization."""

import os
import sqlite3

from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    if "db" not in g:
        connection = sqlite3.connect(current_app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db(app):
    """Create tables and seed a fresh database with demo records."""
    path = app.config["DATABASE"]
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with sqlite3.connect(path) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL,
                descricao TEXT NOT NULL DEFAULT '', preco REAL NOT NULL,
                estoque INTEGER NOT NULL, categoria TEXT NOT NULL,
                ativo INTEGER NOT NULL DEFAULT 1,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE, senha TEXT NOT NULL,
                tipo TEXT NOT NULL DEFAULT 'cliente',
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
                status TEXT NOT NULL DEFAULT 'pendente', total REAL NOT NULL,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS itens_pedido (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pedido_id INTEGER NOT NULL REFERENCES pedidos(id) ON DELETE CASCADE,
                produto_id INTEGER NOT NULL REFERENCES produtos(id),
                quantidade INTEGER NOT NULL, preco_unitario REAL NOT NULL
            );
        """)
        # Upgrade legacy demo databases that stored raw passwords in-place.
        for (user_id, stored_password) in db.execute("SELECT id, senha FROM usuarios"):
            if not stored_password.startswith(("scrypt:", "pbkdf2:")):
                db.execute("UPDATE usuarios SET senha = ? WHERE id = ?",
                           (generate_password_hash(stored_password), user_id))
        if db.execute("SELECT COUNT(*) FROM produtos").fetchone()[0] == 0:
            db.executemany(
                "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
                [
                    ("Notebook Gamer", "Notebook potente para jogos", 5999.99, 10, "informatica"),
                    ("Mouse Wireless", "Mouse sem fio ergonômico", 89.90, 50, "informatica"),
                    ("Teclado Mecânico", "Teclado mecânico RGB", 299.90, 30, "informatica"),
                    ("Monitor 27''", "Monitor 27 polegadas 144hz", 1899.90, 15, "informatica"),
                    ("Headset Gamer", "Headset com microfone", 199.90, 25, "informatica"),
                    ("Cadeira Gamer", "Cadeira ergonômica", 1299.90, 8, "moveis"),
                    ("Webcam HD", "Webcam 1080p", 249.90, 20, "informatica"),
                    ("Hub USB", "Hub USB 3.0 7 portas", 79.90, 40, "informatica"),
                    ("SSD 1TB", "SSD NVMe 1TB", 449.90, 35, "informatica"),
                    ("Camiseta Dev", "Camiseta estampa código", 59.90, 100, "vestuario"),
                ],
            )
            db.executemany(
                "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
                [
                    ("Admin", "admin@loja.com", generate_password_hash(os.environ.get("DEMO_ADMIN_PASSWORD", "admin123")), "admin"),
                    ("João Silva", "joao@email.com", generate_password_hash("123456"), "cliente"),
                    ("Maria Santos", "maria@email.com", generate_password_hash("senha123"), "cliente"),
                ],
            )


def reset_db():
    db = get_db()
    db.execute("DELETE FROM itens_pedido")
    db.execute("DELETE FROM pedidos")
    db.execute("DELETE FROM produtos")
    db.execute("DELETE FROM usuarios")
    db.commit()
