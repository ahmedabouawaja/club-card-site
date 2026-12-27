"""Startup lock, and lightweight column adds for existing DBs (create_all won't alter)."""
from contextlib import contextmanager

from sqlalchemy import inspect, text

from app.extensions import db

_LEAD_COLUMNS = {
    "whatsapp": "VARCHAR(30)",
    "address": "VARCHAR(255)",
    "color_hex": "VARCHAR(7)",
    "extras": "TEXT",
}


@contextmanager
def startup_lock():
    """Let one worker at a time prepare the database (gunicorn starts several at once)."""
    if db.engine.dialect.name != "postgresql":
        yield
        return
    with db.engine.begin() as conn:
        conn.execute(text("SELECT pg_advisory_xact_lock(727301)"))
        yield


def ensure_schema() -> None:
    insp = inspect(db.engine)
    if "leads" not in insp.get_table_names():
        return
    existing = {col["name"] for col in insp.get_columns("leads")}
    with db.engine.begin() as conn:
        for name, col_type in _LEAD_COLUMNS.items():
            if name not in existing:
                conn.execute(text(f"ALTER TABLE leads ADD COLUMN {name} {col_type}"))
