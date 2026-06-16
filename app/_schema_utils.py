from __future__ import annotations

import psycopg


def column_exists(conn: psycopg.Connection, table: str, column: str) -> bool:
    """Check whether a column exists in a given table."""
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT 1
            FROM information_schema.columns
            WHERE table_name = %s
              AND column_name = %s
            LIMIT 1;
            """,
            (table, column),
        )
        return cursor.fetchone() is not None


def ensure_columns(conn: psycopg.Connection, table: str, columns_ddl: list[tuple[str, str]]) -> None:
    """Ensure multiple columns exist on a table.

    columns_ddl: list of (column_name, ddl_fragment) where ddl_fragment includes the full
    column definition, e.g. "next_review_at TIMESTAMP NOT NULL DEFAULT NOW()".
    """
    for col_name, ddl_fragment in columns_ddl:
        if not column_exists(conn, table, col_name):
            with conn.cursor() as cursor:
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN {ddl_fragment};".replace(';;',';'))

