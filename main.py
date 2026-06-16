from __future__ import annotations

from app.cli import entry
from app.config import load_postgres_config


def main() -> None:
    pg = load_postgres_config("config.ini")
    entry(pg)


if __name__ == "__main__":
    main()

