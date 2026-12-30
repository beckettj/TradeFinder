"""Alembic runs this file every time you use an `alembic` command."""

from logging.config import fileConfig

from alembic import context

from app.db import engine
from app.tables import Base

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)

# Alembic compares this list of tables with what is really in Postgres.
target_metadata = Base.metadata

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()
