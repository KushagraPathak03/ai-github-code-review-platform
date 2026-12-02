import os
from pathlib import Path

from sqlalchemy import URL, create_engine
from sqlalchemy.engine import Connection, Engine

from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory

ROOT = Path(__file__).resolve().parents[1]


def database_url() -> URL | None:
    password = os.environ.get("POSTGRES_PASSWORD")
    if not password:
        return None
    return URL.create(
        "postgresql+psycopg",
        username=os.getenv("POSTGRES_USER", "review"),
        password=password,
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.getenv("POSTGRES_DB", "review"),
    )


def create_database_engine(url: URL) -> Engine:
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_size=2,
        max_overflow=1,
        pool_timeout=3,
        connect_args={"connect_timeout": 3, "options": "-c statement_timeout=3000"},
    )


def migration_config() -> Config:
    return Config(str(ROOT / "alembic.ini"))


def schema_is_current(connection: Connection) -> bool:
    expected = ScriptDirectory.from_config(migration_config()).get_heads()
    current = MigrationContext.configure(connection).get_current_heads()
    return set(current) == set(expected)
