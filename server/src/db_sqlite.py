"""Database adapter using sqlite3 (dev mode — no PostgreSQL needed)."""

import sqlite3
import threading
from contextlib import contextmanager
from typing import Any

DB_PATH = "/home/hermesuser/wishlist/wishlist.db"

from decimal import Decimal

_local = threading.local()


def _get_conn() -> sqlite3.Connection:
    if not hasattr(_local, "conn") or _local.conn is None:
        _local.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        _local.conn.row_factory = sqlite3.Row
        _local.conn.execute("PRAGMA journal_mode=WAL")
        _local.conn.execute("PRAGMA foreign_keys=ON")
    return _local.conn


def _convert_params(params: tuple | list | None) -> tuple:
    """Convert $1-style params to ?-style for sqlite3."""
    if params is None:
        return ()
    return tuple(params)


def _convert_query(query: str) -> str:
    """Replace $1, $2, ... with ? for sqlite3 compatibility."""
    import re
    # Replace $N with ? while preserving $ in strings (simple approach)
    parts = re.split(r"(\$\d+)", query)
    result = []
    for part in parts:
        if re.match(r"\$\d+", part):
            result.append("?")
        else:
            result.append(part)
    return "".join(result)


class FakePool:
    """Mimics asyncpg.Pool interface for sqlite3."""

    def fetch(self, query: str, *params: Any) -> list[dict]:
        conn = _get_conn()
        q = _convert_query(query)
        p = params if params else ()
        p = tuple(float(v) if isinstance(v, Decimal) else v for v in p)
        cur = conn.execute(q, p)
        rows = cur.fetchall()
        return [dict(r) for r in rows]

    def fetchrow(self, query: str, *params: Any) -> dict | None:
        conn = _get_conn()
        q = _convert_query(query)
        p = params if params else ()
        p = tuple(float(v) if isinstance(v, Decimal) else v for v in p)
        cur = conn.execute(q, p)
        row = cur.fetchone()
        return dict(row) if row else None

    def fetchval(self, query: str, *params: Any) -> Any:
        conn = _get_conn()
        q = _convert_query(query)
        p = params if params else ()
        p = tuple(float(v) if isinstance(v, Decimal) else v for v in p)
        cur = conn.execute(q, p)
        row = cur.fetchone()
        return row[0] if row else None

    def execute(self, query: str, *params: Any) -> str:
        conn = _get_conn()
        q = _convert_query(query)
        p = params if params else ()
        p = tuple(float(v) if isinstance(v, Decimal) else v for v in p)
        cur = conn.execute(q, p)
        conn.commit()
        return f"OK {cur.rowcount}"


_pool = FakePool()


def get_pool_sync() -> FakePool:
    _init_schema()
    return _pool


def _init_schema():
    """Create tables and seed data from schema.sql."""
    conn = _get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS categories (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            color TEXT DEFAULT '#7c3aed',
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS items (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            image_url TEXT,
            product_url TEXT,
            price REAL NOT NULL DEFAULT 0,
            need_level INTEGER NOT NULL CHECK (need_level BETWEEN 1 AND 10),
            want_level INTEGER NOT NULL CHECK (want_level BETWEEN 1 AND 10),
            category_id TEXT REFERENCES categories(id) ON DELETE SET NULL,
            notes TEXT,
            purchased INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        );

        CREATE INDEX IF NOT EXISTS idx_items_category ON items(category_id);
        CREATE INDEX IF NOT EXISTS idx_items_purchased ON items(purchased);
    """)
    # Seed categories if empty
    count = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
    if count == 0:
        conn.executescript("""
            INSERT INTO categories (id, name, color) VALUES
                ('elec', 'Electronics', '#7c3aed'),
                ('cloth', 'Clothing', '#a855f7'),
                ('home', 'Home', '#c084fc'),
                ('books', 'Books', '#8b5cf6'),
                ('other', 'Other', '#a78bfa');
        """)
    conn.commit()
