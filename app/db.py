import sqlite3

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    email TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY,
    owner_id INTEGER NOT NULL,
    customer TEXT NOT NULL,
    amount REAL NOT NULL,
    card_last4 TEXT NOT NULL,
    note TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author TEXT NOT NULL,
    body TEXT NOT NULL
);
"""

SEED = """
INSERT OR IGNORE INTO users (id, username, password, role, email) VALUES
    (1, 'admin', 'Sup3rAdm1n!', 'admin', 'admin@lab.local'),
    (2, 'mohamed', 'Password123', 'user', 'mohamed@lab.local'),
    (3, 'sara', 'Sara2026!', 'user', 'sara@lab.local');

INSERT OR IGNORE INTO invoices (id, owner_id, customer, amount, card_last4, note) VALUES
    (1001, 2, 'Mohamed Abualsaud', 120.50, '4242', 'monthly subscription'),
    (1002, 3, 'Sara Ibrahim', 890.00, '1881', 'annual plan'),
    (1003, 1, 'Lab Admin', 15400.75, '0001', 'internal budget transfer');

INSERT OR IGNORE INTO comments (id, author, body) VALUES
    (1, 'mohamed', 'This lab is for learning only, there is no real data here.'),
    (2, 'sara', 'Nice lab, the SSRF page is my favourite.');
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    connection = sqlite3.connect(app.config["DATABASE"])
    connection.executescript(SCHEMA)
    connection.executescript(SEED)
    connection.commit()
    connection.close()
