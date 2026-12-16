from unittest.mock import Mock

import pytest

from src.db import postgres_connector


@pytest.fixture
def settings(monkeypatch):
    values = {
        "POSTGRES_HOST": "db.example.test",
        "POSTGRES_PORT": "5432",
        "POSTGRES_USER": "travel_admin",
        "POSTGRES_PASSWORD": "test-password",
    }
    for name, value in values.items():
        monkeypatch.setenv(name, value)
    return values


def test_connect_uses_environment_settings(monkeypatch, settings):
    connection = object()
    connect_mock = Mock(return_value=connection)
    monkeypatch.setattr(postgres_connector.psycopg, "connect", connect_mock)

    result = postgres_connector.connect("baseline")

    assert result is connection
    connect_mock.assert_called_once_with(
        host="db.example.test",
        port="5432",
        dbname="travel_baseline",
        user="travel_admin",
        password="test-password",
        connect_timeout=5,
    )


@pytest.mark.parametrize("arm,database", [
    ("baseline", "travel_baseline"),
    ("grounded_en", "travel_grounded_en"),
    ("grounded_es", "travel_grounded_es"),
])
def test_connect_maps_each_experiment_to_its_database(monkeypatch, settings, arm, database):
    monkeypatch.delenv("POSTGRES_DB_PREFIX", raising=False)
    connect_mock = Mock()
    monkeypatch.setattr(postgres_connector.psycopg, "connect", connect_mock)

    postgres_connector.connect(arm)

    assert connect_mock.call_args.kwargs["dbname"] == database


def test_database_name_uses_prefix(monkeypatch):
    monkeypatch.setenv("POSTGRES_DB_PREFIX", "demo")
    assert postgres_connector.database_name("grounded_es") == "demo_grounded_es"


def test_connect_rejects_unknown_experiment(monkeypatch):
    connect_mock = Mock()
    monkeypatch.setattr(postgres_connector.psycopg, "connect", connect_mock)

    with pytest.raises(ValueError, match="Unknown demo experiment: invalid"):
        postgres_connector.connect("invalid")

    connect_mock.assert_not_called()
