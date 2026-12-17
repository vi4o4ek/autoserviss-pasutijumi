"""Savienojums ar PostgreSQL. Adrese tiek ņemta no vides mainīgā DATABASE_URL."""
import os
from pathlib import Path

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

_pool = None


def get_pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        url = os.environ.get("DATABASE_URL")
        if not url:
            raise RuntimeError("Nav iestatīts vides mainīgais DATABASE_URL")
        _pool = ConnectionPool(
            url, min_size=1, max_size=5, kwargs={"row_factory": dict_row}, open=False
        )
        _pool.open(wait=True, timeout=60)
    return _pool


def query(sql, params=(), readonly=True):
    """Izpilda vaicājumu un atgriež rindu sarakstu. Pēc noklusējuma tikai lasīšanas režīmā."""
    with get_pool().connection() as conn:
        conn.read_only = readonly
        cur = conn.execute(sql, params)
        return cur.fetchall() if cur.description else []


def init_db():
    """Izveido tabulas, ja to vēl nav, un ieliek sākuma datus, ja tabulas ir tukšas."""
    from .seed import seed

    schema = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    with get_pool().connection() as conn:
        conn.read_only = False
        conn.execute(schema)
        seed(conn)


def close_pool():
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None
