from unittest.mock import Mock

import psycopg
import pytest

from src.db import create_databases


def _admin_connection(monkeypatch, existing_databases):
    monkeypatch.setenv("POSTGRES_DB_PREFIX", "travel")
    connection = Mock()
    connection.__enter__ = Mock(return_value=connection)
    connection.__exit__ = Mock(return_value=False)
    existence_results = iter(existing_databases)
    statements = []

    def execute(statement, parameters=None):
        statements.append((statement, parameters))
        if statement.startswith("SELECT"):
            return Mock(fetchone=Mock(return_value=next(existence_results)))
        return Mock()

    connection.execute.side_effect = execute
    connect_admin = Mock(return_value=connection)
    monkeypatch.setattr(create_databases, "connect_admin", connect_admin)
    return connection, connect_admin, statements


def test_main_creates_databases_that_do_not_exist(monkeypatch, capsys):
    connection, connect_admin, statements = _admin_connection(
        monkeypatch, [None, None, None]
    )

    result = create_databases.main()

    assert result == 0
    connect_admin.assert_called_once_with()
    assert connection.autocommit is True
    assert statements == [
        ("SELECT 1 FROM pg_database WHERE datname = %s", ("travel_baseline",)),
        ('CREATE DATABASE "travel_baseline"', None),
        ("SELECT 1 FROM pg_database WHERE datname = %s", ("travel_grounded_en",)),
        ('CREATE DATABASE "travel_grounded_en"', None),
        ("SELECT 1 FROM pg_database WHERE datname = %s", ("travel_grounded_es",)),
        ('CREATE DATABASE "travel_grounded_es"', None),
    ]
    assert capsys.readouterr().out == (
        "Created database travel_baseline.\n"
        "Created database travel_grounded_en.\n"
        "Created database travel_grounded_es.\n"
        "Done. Register one server in pgAdmin with the master user to see all three databases.\n"
    )


def test_main_leaves_existing_databases_unchanged(monkeypatch, capsys):
    _, _, statements = _admin_connection(monkeypatch, [object(), None, object()])

    result = create_databases.main()

    assert result == 0
    assert [statement for statement, _ in statements if statement.startswith("CREATE")] == [
        'CREATE DATABASE "travel_grounded_en"'
    ]
    assert capsys.readouterr().out == (
        "Database travel_baseline already exists; leaving it unchanged.\n"
        "Created database travel_grounded_en.\n"
        "Database travel_grounded_es already exists; leaving it unchanged.\n"
        "Done. Register one server in pgAdmin with the master user to see all three databases.\n"
    )


@pytest.mark.parametrize(
    "error",
    [OSError("connection failed"), psycopg.OperationalError("connection failed")],
)
def test_main_reports_connection_errors(monkeypatch, capsys, error):
    connect_admin = Mock(side_effect=error)
    monkeypatch.setattr(create_databases, "connect_admin", connect_admin)

    result = create_databases.main()

    assert result == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == f"Database setup could not finish: {error}\n"
