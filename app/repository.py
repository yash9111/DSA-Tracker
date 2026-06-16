from __future__ import annotations

from app.config import PostgresConfig
from app.db import get_connection, init_db


def add_problem_to_db(pg: PostgresConfig, name: str, url: str, review_days: int) -> None:
    """Insert a new problem and initialize its next review time."""
    init_db(pg)

    conn = None
    try:
        conn = get_connection(pg)
        query = """
            INSERT INTO Problems (name, url, review_days, last_reviewed_at, next_review_at)
            VALUES (%s, %s, %s, NULL, (CURRENT_TIMESTAMP + (%s * INTERVAL '1 day')))
        """
        with conn.cursor() as cursor:
            cursor.execute(query, (name, url, review_days, review_days))
        conn.commit()
    except Exception as e:
        print("Error inserting problem into database")
        print(e)
    finally:
        if conn is not None:
            conn.close()


def fetch_problems_for_review(pg: PostgresConfig, limit: int | None = None):
    """Fetch problems due for review (overdue + due today)."""
    init_db(pg)

    conn = None
    try:
        conn = get_connection(pg)
        base_query = """
            SELECT id, name, url, review_days, created_at, last_reviewed_at, next_review_at
            FROM Problems
            WHERE next_review_at <= CURRENT_TIMESTAMP
            ORDER BY next_review_at ASC
        """
        query = base_query + (" LIMIT %s" if limit is not None else "")

        with conn.cursor() as cursor:
            if limit is not None:
                cursor.execute(query, (limit,))
            else:
                cursor.execute(query)
            return cursor.fetchall()
    except Exception as e:
        print("Error fetching problems from db")
        print(e)
        return []
    finally:
        if conn is not None:
            conn.close()


def display_all_problems(pg: PostgresConfig):
    """Return all problems ordered by next review time."""
    init_db(pg)

    conn = None
    try:
        conn = get_connection(pg)
        query = """
            SELECT id, name, url, review_days, created_at, last_reviewed_at, next_review_at
            FROM Problems
            ORDER BY next_review_at ASC
        """
        with conn.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()
    except Exception as e:
        print("Error fetching problems from db")
        print(e)
        return []
    finally:
        if conn is not None:
            conn.close()


def delete_problem_from_db(pg: PostgresConfig, id: int) -> bool:
    """Delete by id. Returns True if a row was deleted."""
    init_db(pg)

    conn = None
    try:
        conn = get_connection(pg)
        query = "DELETE FROM Problems WHERE id = %s"
        with conn.cursor() as cursor:
            cursor.execute(query, (id,))
            deleted = cursor.rowcount
        conn.commit()
        return deleted > 0
    except Exception as e:
        print("Error deleting problem from database")
        print(e)
        return False
    finally:
        if conn is not None:
            conn.close()


def mark_problem_reviewed(pg: PostgresConfig, id: int) -> bool:
    """Mark a problem as reviewed now and compute its next review time."""
    init_db(pg)

    conn = None
    try:
        conn = get_connection(pg)
        query = """
            UPDATE Problems
            SET
                last_reviewed_at = CURRENT_TIMESTAMP,
                next_review_at = CURRENT_TIMESTAMP + (review_days * INTERVAL '1 day')
            WHERE id = %s
        """
        with conn.cursor() as cursor:
            cursor.execute(query, (id,))
            updated = cursor.rowcount
        conn.commit()
        return updated > 0
    except Exception as e:
        print("Error marking problem reviewed")
        print(e)
        return False
    finally:
        if conn is not None:
            conn.close()


def fetch_stats(pg: PostgresConfig) -> dict[str, int]:
    """Due today/overdue breakdown and total count."""
    init_db(pg)

    conn = None
    try:
        conn = get_connection(pg)
        query_total = "SELECT COUNT(*) FROM Problems"
        query_due = "SELECT COUNT(*) FROM Problems WHERE next_review_at <= CURRENT_TIMESTAMP"
        # due today: same calendar date as now
        query_due_today = "SELECT COUNT(*) FROM Problems WHERE next_review_at::date = CURRENT_DATE"

        with conn.cursor() as cursor:
            cursor.execute(query_total)
            total = cursor.fetchone()[0]
            cursor.execute(query_due)
            due_total = cursor.fetchone()[0]
            cursor.execute(query_due_today)
            due_today = cursor.fetchone()[0]

        return {
            "total": int(total),
            "due_or_overdue": int(due_total),
            "due_today": int(due_today),
        }
    except Exception as e:
        print("Error fetching stats")
        print(e)
        return {"total": 0, "due_or_overdue": 0, "due_today": 0}
    finally:
        if conn is not None:
            conn.close()

