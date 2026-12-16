from unittest.mock import Mock

import pytest

from src.db import postgres_connector


def test_connect_uses_environment_settings(monkeypatch):
    settings = {
        "POSTGRES_HOST": "db.example.test",
        "POSTGRES_PORT": "5432",
        "POSTGRES_DATABASE": "travel_demo",
        "POSTGRES_USER": "travel_user",
        "POSTGRES_PASSWORD": "test-password",
    }
    for name, value in settings.items():
        monkeypatch.setenv(name, value)

    connection = object()
    connect_mock = Mock(return_value=connection)
    monkeypatch.setattr(postgres_connector.psycopg, "connect", connect_mock)

    result = postgres_connector.connect("bare")

    assert result is connection
    connect_mock.assert_called_once_with(
        host="db.example.test",
        port="5432",
        dbname="travel_demo",
        user="travel_user",
        password="test-password",
        connect_timeout=5,
    )


def test_connect_rejects_unknown_arm(monkeypatch):
    connect_mock = Mock()
    monkeypatch.setattr(postgres_connector.psycopg, "connect", connect_mock)

    with pytest.raises(ValueError, match="Unknown demo arm: invalid"):
        postgres_connector.connect("invalid")

    connect_mock.assert_not_called()
