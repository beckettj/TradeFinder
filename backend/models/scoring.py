"""Turns raw stats into fantasy points."""

import polars as pl
from sqlalchemy import select

from app.db import engine
from app.tables import WeeklyStats

# Points for each stat in standard PPR scoring. Kickers aren't included yet.
PPR = {
    "passing_yards": 0.04,
    "passing_tds": 4,
    "passing_interceptions": -2,
    "passing_2pt_conversions": 2,
    "rushing_yards": 0.1,
    "rushing_tds": 6,
    "rushing_2pt_conversions": 2,
    "receptions": 1,
    "receiving_yards": 0.1,
    "receiving_tds": 6,
    "receiving_2pt_conversions": 2,
    "fumbles_lost_total": -2,
    "fumble_recovery_tds": 6,
    "special_teams_tds": 6,
}


def add_points(stats: pl.DataFrame, scoring: dict[str, float]) -> pl.DataFrame:
    """Add a "points" column, using one league's scoring rules."""
    parts = [pl.col(stat) * value for stat, value in scoring.items()]
    return stats.with_columns(points=pl.sum_horizontal(parts))


if __name__ == "__main__":
    with engine.connect() as connection:
        stats = pl.read_database(select(WeeklyStats), connection)
    scored = add_points(stats, PPR)
    jefferson = scored.filter(pl.col("player_id") == "00-0036322", pl.col("season") == 2026)
    print(jefferson.select("week", "points").sort("week"))