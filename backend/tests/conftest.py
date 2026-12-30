"""Shared test setup. pytest loads this file automatically."""

import pytest
from sqlalchemy import create_engine, text

from app import db
from app.tables import Base
from ingest import nflverse

TEST_DATABASE = "tradefinder_test"


@pytest.fixture
def test_engine(monkeypatch):
    """Connect the loader to an empty test database instead of the real one."""
    # Postgres can't create a database inside a transaction, so autocommit is needed.
    with db.engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        exists = connection.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": TEST_DATABASE}
        )
        if not exists:
            connection.execute(text(f"CREATE DATABASE {TEST_DATABASE}"))

    engine = create_engine(db.DATABASE_URL.set(database=TEST_DATABASE))

    # Start every test with fresh, empty tables.
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    monkeypatch.setattr(nflverse, "engine", engine)
    yield engine
    engine.dispose()
