from __future__ import annotations

import psycopg

from app.config import PostgresConfig


def get_connection(pg: PostgresConfig):
    return psycopg.connect(
        host=pg.host,
        port=pg.port,
        dbname=pg.database,
        user=pg.user,
        password=pg.password,
    )


def init_db(pg: PostgresConfig) -> None:
    conn = None
    try:
        conn = get_connection(pg)
        query = """
        CREATE TABLE IF NOT EXISTS Problems (
            id BIGSERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            url TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            review_days INTEGER NOT NULL,
            last_reviewed_at TIMESTAMP NULL,
            next_review_at TIMESTAMP NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_problems_next_review_at
            ON Problems(next_review_at);
        """
        with conn.cursor() as cursor:
            cursor.execute(query)
        conn.commit()
    finally:
        if conn is not None:
            conn.close()

