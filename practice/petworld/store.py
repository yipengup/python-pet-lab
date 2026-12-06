"""SQLite repository; every action and its event commit in one transaction."""
import sqlite3
from contextlib import closing
from pathlib import Path
from .rules import apply_action


def connect(path):
    connection = sqlite3.connect(str(path), timeout=5)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(path, name="小芽"):
    if not isinstance(name, str) or not name.strip() or len(name) > 40:
        raise ValueError("名字需要 1～40 个字符")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(path)) as connection, connection:
        connection.execute("CREATE TABLE IF NOT EXISTS pet (id INTEGER PRIMARY KEY CHECK(id=1), name TEXT NOT NULL, energy INTEGER NOT NULL, hunger INTEGER NOT NULL, berries INTEGER NOT NULL, mood TEXT NOT NULL)")
        connection.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, action TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
        connection.execute("INSERT OR IGNORE INTO pet VALUES (1, ?, 50, 60, 5, ?)", (name.strip(), "期待冒险"))


def get_pet(path):
    with closing(connect(path)) as connection:
        return dict(connection.execute("SELECT name,energy,hunger,berries,mood FROM pet WHERE id=1").fetchone())


def events(path):
    with closing(connect(path)) as connection:
        return [dict(row) for row in connection.execute("SELECT id,action,created_at FROM events ORDER BY id DESC LIMIT 20")]


def act(path, action):
    with closing(connect(path)) as connection, connection:
        # Reserve the write before reading so concurrent actions cannot lose updates.
        connection.execute("BEGIN IMMEDIATE")
        pet = dict(connection.execute("SELECT name,energy,hunger,berries,mood FROM pet WHERE id=1").fetchone())
        result = apply_action(pet, action)
        connection.execute("UPDATE pet SET energy=?,hunger=?,berries=?,mood=? WHERE id=1", (result["energy"],result["hunger"],result["berries"],result["mood"]))
        connection.execute("INSERT INTO events(action) VALUES (?)", (action,))
        return result
