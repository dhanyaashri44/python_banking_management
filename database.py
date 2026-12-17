import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    acc_no  INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL,
    salt    BLOB NOT NULL,
    pin     BLOB NOT NULL,
    balance INTEGER NOT NULL DEFAULT 0 CHECK (balance >= 0)  -- in paise
);
CREATE TABLE IF NOT EXISTS transactions (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    acc_no  INTEGER NOT NULL,
    type    TEXT NOT NULL,
    amount  INTEGER NOT NULL,
    balance INTEGER NOT NULL,
    created TEXT DEFAULT (datetime('now', 'localtime'))
);
"""


def connect(path="bank.db"):
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn
