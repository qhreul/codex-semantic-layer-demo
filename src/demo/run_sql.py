"""Run the generated SQL and Python ETL, or score/reset a demo experiment."""
import argparse
import csv
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import psycopg

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.db.postgres_connector import ARMS, connect, database_name
from src.demo import make_prompt

EXPERIMENTS = ROOT / "experiments"
SHARED_DATA = ROOT / "data" / "csv"


def arm_dir(arm):
    """Return the experiment folder for one demo experiment."""
    return EXPERIMENTS / arm


def data_dir(arm):
    """Return the CSV folder for one demo experiment.

    An experiment with its own data/ folder (grounded_es) uses it; the
    others use the shared data/csv/ folder.
    """
    local = arm_dir(arm) / "data"
    if (local / "bookings.csv").is_file():
        return local
    return SHARED_DATA


def run(arm):
    path = arm_dir(arm)
    output = path / "output"
    sql = [(output / "sql" / f).read_text(encoding="utf-8-sig") for f in (
        "01_schema.sql", "02_load.sql", "03_validate.sql"
    )]
    spec = importlib.util.spec_from_file_location("travel_etl", output / "etl.py")
    etl = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(etl)
    output.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix=".travel-build-", dir=output) as name:
        snapshot = Path(name) / "loyalty_snapshot.csv"
        with connect(arm) as conn:
            conn.execute("DROP SCHEMA IF EXISTS demo CASCADE")
            conn.execute("CREATE SCHEMA demo")
            conn.execute("SET LOCAL search_path TO demo")
            conn.execute(sql[0], prepare=False)
            etl.load_raw(conn, data_dir(arm))
            conn.execute(sql[1], prepare=False)
            # The validation is a single SELECT; the independent score enforces
            # a read-only transaction against the committed state.
            cursor = conn.execute(sql[2], prepare=True)
            with snapshot.open("w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file, lineterminator="\n")
                writer.writerow([column.name for column in cursor.description])
                writer.writerows(cursor)
        snapshot.replace(output / "loyalty_snapshot.csv")
    print(f"Wrote experiments/{arm}/output/loyalty_snapshot.csv from {database_name(arm)}.demo.")
    return 0


def reset(arm):
    with connect(arm) as conn:
        conn.execute("DROP SCHEMA IF EXISTS demo CASCADE")
    # output/ holds every generated artifact; sql/, etl.py and prompt.gen.txt
    # directly in the experiment folder are leftovers from older layouts.
    for name in ("output", "sql", "etl.py", "prompt.gen.txt"):
        path = arm_dir(arm) / name
        if path.is_symlink() or path.is_file():
            path.unlink()
        elif path.is_dir():
            shutil.rmtree(path)
    print(f"Reset {arm}: removed the demo schema and the generated output/ folder.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prompt", "run", "score", "reset", "versions"))
    parser.add_argument("arm", nargs="?", choices=ARMS)
    args = parser.parse_args()
    container_arm = os.environ.get("TRAVEL_CONTAINER_ARM")
    if container_arm and args.arm and args.arm != container_arm:
        parser.error("the experiment does not match this Compose service")
    arm = args.arm or container_arm
    if arm not in ARMS or not (data_dir(arm) / "bookings.csv").is_file():
        parser.error("supply a demo experiment: " + ", ".join(ARMS))
    try:
        if args.action == "prompt":
            make_prompt.write(arm)
            return 0
        if args.action == "score":
            return subprocess.call(
                [sys.executable, "-m", "src.scoring.score", arm], cwd=str(ROOT)
            )
        if args.action == "versions":
            with connect(arm) as conn:
                version, database, user = conn.execute("SELECT version(), current_database(), current_user").fetchone()
            print(f"Python {sys.version.split()[0]}, Psycopg {psycopg.__version__}\n{version}\n{database} as {user}")
            return 0
        return {"run": run, "reset": reset}[args.action](arm)
    except (OSError, csv.Error, psycopg.Error, ValueError, TypeError, AttributeError) as exc:
        print(f"{args.action} could not finish: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
