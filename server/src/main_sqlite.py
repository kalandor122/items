"""Dev server entry point — uses SQLite instead of PostgreSQL."""

import asyncio
import functools
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db_sqlite import get_pool_sync, _pool as sqlite_pool


# ── Monkey-patch: wrap sqlite pool methods to be awaitable ──

def _make_awaitable(fn):
    @functools.wraps(fn)
    async def wrapper(*args, **kwargs):
        return await asyncio.to_thread(fn, *args, **kwargs)
    return wrapper

sqlite_pool.fetch = _make_awaitable(sqlite_pool.fetch)
sqlite_pool.fetchrow = _make_awaitable(sqlite_pool.fetchrow)
sqlite_pool.fetchval = _make_awaitable(sqlite_pool.fetchval)
sqlite_pool.execute = _make_awaitable(sqlite_pool.execute)


# ── Patch db.get_pool BEFORE importing routes ──

async def _get_pool():
    get_pool_sync()  # ensure schema init
    return sqlite_pool

from . import db as _db_mod
_db_mod.get_pool = _get_pool


# ── Now import routes (they'll use patched db.get_pool) ──

from .routes import items, categories, haul


# ── Create app ──

app = FastAPI(title="Wishlist Manager (dev)", version="1.0.0-dev")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "db": "sqlite"}


app.include_router(items.router, prefix="/api/items", tags=["items"])
app.include_router(categories.router, prefix="/api/categories", tags=["categories"])
app.include_router(haul.router, prefix="/api/haul", tags=["haul"])
