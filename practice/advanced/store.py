"""Persist settlement and actions atomically, including their time anchor."""
import json
import random
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from .rules import advance_time, apply_action, new_pet


def connect(path):
    connection = sqlite3.connect(str(path), timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def timestamp(now):
    return int(time.time()) if now is None else now


def init_db(path, name="小芽", personality="gentle", now=None):
    pet = new_pet(name, timestamp(now), personality)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(path)) as connection, connection:
        connection.execute("CREATE TABLE IF NOT EXISTS town (id INTEGER PRIMARY KEY CHECK(id=1), state TEXT NOT NULL)")
        connection.execute("CREATE TABLE IF NOT EXISTS journal (id INTEGER PRIMARY KEY, action TEXT NOT NULL, created_at INTEGER NOT NULL)")
        connection.execute("INSERT OR IGNORE INTO town VALUES (1, ?)", (json.dumps(pet, ensure_ascii=False),))


def read_state(connection):
    return json.loads(connection.execute("SELECT state FROM town WHERE id=1").fetchone()["state"])


def save_state(connection, pet):
    connection.execute("UPDATE town SET state=? WHERE id=1", (json.dumps(pet, ensure_ascii=False),))


def get_pet(path, now=None):
    with closing(connect(path)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        pet = read_state(connection)
        result = advance_time(pet, timestamp(now))
        if result != pet:
            save_state(connection, result)
        return result


def act(path, action, item=None, now=None, rng=None):
    instant = timestamp(now)
    with closing(connect(path)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        pet = advance_time(read_state(connection), instant)
        roll = (rng or random.random)() if action == "explore" else 0.0
        result = apply_action(pet, action, item, roll)
        save_state(connection, result)
        label = action if item is None else action + ":" + item
        connection.execute("INSERT INTO journal(action, created_at) VALUES (?, ?)", (label, instant))
        return result


def events(path):
    with closing(connect(path)) as connection:
        return [dict(row) for row in connection.execute("SELECT id,action,created_at FROM journal ORDER BY id DESC LIMIT 20")]
