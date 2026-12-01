"""Transactional SQL migrations across SQLite and PostgreSQL."""
import os
from pathlib import Path
from sqlalchemy import create_engine, text

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///water_treatment.db"))


def migrate(db):
    with db.begin() as conn:
        if db.dialect.name == "postgresql":
            conn.execute(text("SELECT pg_advisory_xact_lock(120137)"))
        elif db.dialect.name == "sqlite":
            conn.exec_driver_sql("BEGIN IMMEDIATE")
        conn.exec_driver_sql(
            "CREATE TABLE IF NOT EXISTS water_migrations (version VARCHAR(32) PRIMARY KEY)"
        )
        installed = set(
            conn.execute(text("SELECT version FROM water_migrations")).scalars()
        )
        files = sorted(Path(__file__).with_name("migrations").glob("*.sql"))
        if installed - {path.stem for path in files}:
            raise RuntimeError("Database requires a newer application")
        for path in files:
            if path.stem in installed:
                continue
            for statement in path.read_text(encoding="utf-8").split(";"):
                if statement.strip():
                    conn.exec_driver_sql(statement)
            conn.execute(
                text("INSERT INTO water_migrations VALUES (:version)"),
                {"version": path.stem},
            )
