"""Database pool — PostgreSQL via asyncpg. Falls back gracefully for SQLite dev mode."""

try:
    import asyncpg
    HAS_ASYNCPG = True
except ImportError:
    HAS_ASYNCPG = False

if HAS_ASYNCPG:
    from .config import DATABASE_URL

    _pool: asyncpg.Pool | None = None

    async def get_pool() -> asyncpg.Pool:
        global _pool
        if _pool is None:
            _pool = await asyncpg.create_pool(
                dsn=DATABASE_URL,
                min_size=2,
                max_size=10,
            )
        return _pool

    async def close_pool() -> None:
        global _pool
        if _pool:
            await _pool.close()
            _pool = None
else:
    # Placeholder — will be patched by main_sqlite.py
    async def get_pool():
        raise RuntimeError("No database backend available. Use main_sqlite.py for dev mode.")

    async def close_pool():
        pass
