"""How our Python code connects to Postgres."""

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

# .env sits in the project root, two folders above this one.
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host="127.0.0.1",
    port=5432,
    database=os.environ["POSTGRES_DB"],
)

# The engine manages connections. It doesn't connect until it's first used.
engine = create_engine(DATABASE_URL)
