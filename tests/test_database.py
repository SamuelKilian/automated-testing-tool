from unittest.mock import Mock

import pytest

from src.incident_api import database


def test_create_database_url_uses_database_url_environment_variable(monkeypatch):
    database_url = "postgresql+psycopg2://test"
    monkeypatch.setenv("DATABASE_URL", database_url)

    assert database._create_database_url() == database_url


def test_get_db_requires_database_configuration(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("INCIDENT_DB_PASSWORD", raising=False)

    with pytest.raises(RuntimeError, match="Set DATABASE_URL or INCIDENT_DB_PASSWORD"):
        next(database.get_db())


def test_get_db_closes_session_when_generator_is_closed(monkeypatch):
    session = Mock()
    monkeypatch.setenv("DATABASE_URL", "test-database-url")
    monkeypatch.setattr(database, "SessionLocal", Mock(return_value=session))

    db_generator = database.get_db()

    assert next(db_generator) is session
    db_generator.close()

    session.close.assert_called_once_with()
