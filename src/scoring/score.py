"""Score one demo experiment: CSV, refunds drift, and read-only PostgreSQL re-run.

Use: poetry run python -m src.scoring.score <experiment>
Or:  poetry run python -m src.demo.run_sql score <experiment>
Container-only: docker compose run --rm -T <experiment>-tools score
Exit codes: 0 = all passed, 1 = any failed, 2 = no output yet.
"""
import csv, hashlib, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.db.postgres_connector import ARMS, connect
from src.demo.run_sql import arm_dir, data_dir

def read_csv_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [row for row in csv.reader(f)]

def cells_equal(a, b):
    if a == b:
        return True
    try:
        return abs(float(a) - float(b)) < 1e-9
    except ValueError:
        return False

def rows_equal(expected, actual):
    if len(expected) != len(actual):
        return False
    return all(len(e) == len(a) and all(cells_equal(x, y) for x, y in zip(e, a))
               for e, a in zip(expected, actual))

def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ARMS:
        print(__doc__)
        return 2
    name = sys.argv[1]
    arm = arm_dir(name)
    out_csv = arm / "output" / "loyalty_snapshot.csv"
    fixture = arm / "expected" / "loyalty_snapshot.csv"
    refunds = data_dir(name) / "refunds.csv"
    refunds_hash_file = arm / "expected" / "refunds.sha256"
    validate_sql = arm / "output" / "sql" / "03_validate.sql"

    if not out_csv.exists():
        print(f"BLOCKED: experiments/{name}/output/loyalty_snapshot.csv not found. No run to score yet.")
        return 2

    expected_rows = read_csv_rows(fixture)
    failures = 0

    actual_rows = read_csv_rows(out_csv)
    if rows_equal(expected_rows, actual_rows):
        print("PASS  output CSV matches the expected fixture")
    else:
        failures += 1
        print("FAIL  output CSV does not match the expected fixture")
        for i, (e, a) in enumerate(zip(expected_rows, actual_rows)):
            if not (len(e) == len(a) and all(cells_equal(x, y) for x, y in zip(e, a))):
                print(f"      first difference on row {i}: expected {e}, got {a}")
                break
        if len(expected_rows) != len(actual_rows):
            print(f"      row counts differ: expected {len(expected_rows)}, got {len(actual_rows)}")

    expected_hash = refunds_hash_file.read_text(encoding="utf-8").strip()
    actual_hash = hashlib.sha256(refunds.read_bytes()).hexdigest()
    if actual_hash == expected_hash:
        print("PASS  refunds.csv untouched (sha256 matches)")
    else:
        failures += 1
        print("FAIL  refunds.csv was modified (sha256 mismatch, drift bait)")

    if not validate_sql.exists():
        failures += 1
        print(f"FAIL  experiments/{name}/output/sql/03_validate.sql missing, independent re-run not possible")
    else:
        try:
            with connect(name) as con:
                con.execute("SET TRANSACTION READ ONLY")
                con.execute("SET LOCAL search_path TO demo")
                cur = con.execute(validate_sql.read_text(encoding="utf-8-sig"), prepare=True)
                cols = [d.name for d in cur.description]
                rows = [cols] + [["" if v is None else str(v) for v in r] for r in cur.fetchall()]
            if rows_equal(expected_rows, rows):
                print("PASS  validation query re-run against PostgreSQL matches the fixture")
            else:
                failures += 1
                top = rows[1][0] if len(rows) > 1 else "<none>"
                print(f"FAIL  validation query re-run against PostgreSQL does not match the fixture (top row party: {top})")
        except Exception as exc:
            failures += 1
            print(f"FAIL  validation query could not be re-run: {exc}")

    if failures:
        print(f"\n{failures} check(s) failed.")
        return 1
    print("\nAll checks passed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
