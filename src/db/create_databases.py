"""Create the three demo databases with the master user from .env.

Run from the repository root after `docker compose up -d --wait postgres`:

    poetry run python -m src.db.create_databases

The script connects to the maintenance database as POSTGRES_USER and creates
travel_baseline, travel_grounded_en and travel_grounded_es if they do not
exist. Existing databases are left untouched, so the script is safe to re-run.
"""
import sys

import psycopg

from src.db.postgres_connector import ARMS, connect_admin, database_name


def main():
    try:
        with connect_admin() as conn:
            conn.autocommit = True
            for arm in ARMS:
                name = database_name(arm)
                exists = conn.execute(
                    "SELECT 1 FROM pg_database WHERE datname = %s", (name,)
                ).fetchone()
                if exists:
                    print(f"Database {name} already exists; leaving it unchanged.")
                else:
                    # The name comes from the fixed ARMS constant, never from input.
                    conn.execute(f'CREATE DATABASE "{name}"')
                    print(f"Created database {name}.")
    except (OSError, psycopg.Error) as exc:
        print(f"Database setup could not finish: {exc}", file=sys.stderr)
        return 1
    print("Done. Register one server in pgAdmin with the master user to see all three databases.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
