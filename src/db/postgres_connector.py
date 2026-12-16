"""Connection settings for the local demo databases.

One PostgreSQL instance hosts three isolated databases, one per demo
experiment. Every connection uses the single master user from .env; there
are no per-experiment roles. Copy .env.template to .env and fill in the
placeholders.
"""
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

ARMS = ("baseline", "grounded_en", "grounded_es")


def database_name(arm):
    """Return the PostgreSQL database that belongs to a demo experiment.

    Names are built from POSTGRES_DB_PREFIX (default "travel"), giving
    travel_baseline, travel_grounded_en and travel_grounded_es by default.
    """
    if arm not in ARMS:
        raise ValueError(f"Unknown demo experiment: {arm}")
    prefix = os.getenv("POSTGRES_DB_PREFIX", "travel")
    return f"{prefix}_{arm}"


def _settings():
    return {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": os.getenv("POSTGRES_PORT", "5432"),
        "user": os.getenv("POSTGRES_USER"),
        "password": os.getenv("POSTGRES_PASSWORD"),
        "connect_timeout": 5,
    }


def connect(arm):
    """Connect as the master user to the database of one demo experiment."""
    return psycopg.connect(dbname=database_name(arm), **_settings())


def connect_admin():
    """Connect as the master user to the maintenance database.

    POSTGRES_MAINTENANCE_DB (default "postgres") is the default PostgreSQL
    database, used only for the initial connection and existence checks.
    """
    return psycopg.connect(
        dbname=os.getenv("POSTGRES_MAINTENANCE_DB", "postgres"), **_settings()
    )
