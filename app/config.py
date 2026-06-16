from __future__ import annotations

from configparser import ConfigParser
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PostgresConfig:
    host: str
    port: int
    database: str
    user: str
    password: str


def load_postgres_config(config_path: str | Path = "config.ini") -> PostgresConfig:
    config = ConfigParser()
    config.read(str(config_path))

    db_config = config["postgres"]
    return PostgresConfig(
        host=db_config["host"],
        port=int(db_config["port"]),
        database=db_config["database"],
        user=db_config["user"],
        password=db_config["password"],
    )

