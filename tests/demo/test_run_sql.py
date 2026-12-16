"""Path layout for the run/reset runner: generated files live under output/."""
from unittest.mock import MagicMock

import pytest

from src.demo import run_sql

HEADER = ("guest_id", "guest_name", "completed_stays", "total_room_revenue_usd")
ROW = ("g01", "Ada Okafor", 3, 591.0)

STUB_ETL = """def load_raw(conn, data_dir):
    conn.load_raw_called_with = str(data_dir)
"""


class _Column:
    def __init__(self, name):
        self.name = name


class _Result:
    description = [_Column(name) for name in HEADER]

    def __iter__(self):
        return iter([ROW])


def _fake_connect(final_result):
    connection = MagicMock()
    inner = connection.__enter__.return_value
    # DROP SCHEMA, CREATE SCHEMA, SET LOCAL, 01_schema.sql, 02_load.sql, 03_validate.sql
    inner.execute.side_effect = [None, None, None, None, None, final_result]
    return connection


def _generated_layout(arm_dir):
    sql_dir = arm_dir / "output" / "sql"
    sql_dir.mkdir(parents=True)
    for name in ("01_schema.sql", "02_load.sql", "03_validate.sql"):
        (sql_dir / name).write_text(f"-- {name}\n", encoding="utf-8")
    (arm_dir / "output" / "etl.py").write_text(STUB_ETL, encoding="utf-8")


def test_run_reads_and_writes_only_under_output(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(run_sql, "EXPERIMENTS", tmp_path)
    arm_dir = tmp_path / "baseline"
    _generated_layout(arm_dir)
    monkeypatch.setattr(run_sql, "connect", lambda arm: _fake_connect(_Result()))

    assert run_sql.run("baseline") == 0

    snapshot = arm_dir / "output" / "loyalty_snapshot.csv"
    assert snapshot.is_file()
    lines = snapshot.read_text(encoding="utf-8").splitlines()
    assert lines[0] == ",".join(HEADER)
    assert lines[1] == "g01,Ada Okafor,3,591.0"
    # The temporary build directory is cleaned up and nothing leaked outside output/.
    assert not list(arm_dir.rglob(".travel-build-*"))
    assert {p.name for p in arm_dir.iterdir()} == {"output"}
    assert "experiments/baseline/output/loyalty_snapshot.csv" in capsys.readouterr().out


def test_run_requires_generated_files_under_output(tmp_path, monkeypatch):
    monkeypatch.setattr(run_sql, "EXPERIMENTS", tmp_path)
    (tmp_path / "baseline").mkdir()
    connect = MagicMock(side_effect=AssertionError("must not touch the database"))
    monkeypatch.setattr(run_sql, "connect", connect)

    with pytest.raises(FileNotFoundError):
        run_sql.run("baseline")
    connect.assert_not_called()


def test_reset_removes_output_and_pre_output_layout_leftovers(tmp_path, monkeypatch):
    monkeypatch.setattr(run_sql, "EXPERIMENTS", tmp_path)
    arm_dir = tmp_path / "grounded_en"
    _generated_layout(arm_dir)
    (arm_dir / "output" / "summary.md").write_text("top guest", encoding="utf-8")
    # Leftovers from the pre-output/ layout.
    (arm_dir / "sql").mkdir()
    (arm_dir / "sql" / "01_schema.sql").write_text("-- old\n", encoding="utf-8")
    (arm_dir / "etl.py").write_text("# old\n", encoding="utf-8")
    (arm_dir / "prompt.gen.txt").write_text("old prompt\n", encoding="utf-8")
    # Committed artifacts that must survive a reset.
    (arm_dir / "expected").mkdir()
    (arm_dir / "expected" / "loyalty_snapshot.csv").write_text("fixture\n", encoding="utf-8")
    (arm_dir / "decisions").mkdir()
    (arm_dir / "decisions" / "decisions.md").write_text("log\n", encoding="utf-8")
    (arm_dir / "AGENTS.md").write_text("agreement\n", encoding="utf-8")
    connection = MagicMock()
    monkeypatch.setattr(run_sql, "connect", lambda arm: connection)

    assert run_sql.reset("grounded_en") == 0

    connection.__enter__.return_value.execute.assert_called_once_with(
        "DROP SCHEMA IF EXISTS demo CASCADE"
    )
    assert not (arm_dir / "output").exists()
    assert not (arm_dir / "sql").exists()
    assert not (arm_dir / "etl.py").exists()
    assert not (arm_dir / "prompt.gen.txt").exists()
    assert (arm_dir / "expected" / "loyalty_snapshot.csv").is_file()
    assert (arm_dir / "decisions" / "decisions.md").is_file()
    assert (arm_dir / "AGENTS.md").is_file()
