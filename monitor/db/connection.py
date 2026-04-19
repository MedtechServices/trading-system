import logging
import psycopg2
import psycopg2.extras
from config.config import DB_CONFIG

logger = logging.getLogger(__name__)


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def fetch_all(query: str, params=None) -> list[dict]:
    try:
        with get_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(query, params)
                return [dict(row) for row in cur.fetchall()]
    except Exception as e:
        logger.error("DB query failed: %s | query: %s", e, query[:120])
        return []


def fetch_one(query: str, params=None) -> dict | None:
    rows = fetch_all(query, params)
    return rows[0] if rows else None
