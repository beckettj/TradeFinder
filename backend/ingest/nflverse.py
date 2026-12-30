
"""Downloads NFL data from nflverse and saves it to Postgres."""

import nflreadpy as nfl
import polars as pl
from sqlalchemy.dialects.postgresql import insert

from app.db import engine
from app.tables import Injury, Player, WeeklyStats


def download_players() -> list[dict]:
    """Return every NFL player, using our column names."""
    players = nfl.load_players()
    selected = players.select(
        player_id="gsis_id",
        name="display_name",
        position="position",
    )
    return selected.to_dicts()

POSITIONS = ["QB", "RB", "WR", "TE", "K"]

def download_weekly_stats(seasons: list[int]) -> list[dict]:
    """Return one row per fantasy player, per season, per week."""
    stats = nfl.load_player_stats(seasons)
    columns = [column.name for column in WeeklyStats.__table__.columns]
    return stats.filter(pl.col("position").is_in(POSITIONS)).select(columns).to_dicts()

def download_injuries(seasons: list[int]) -> list[dict]:
    """Return one row per fantasy player, per week on the injury report."""
    injuries = nfl.load_injuries(seasons)
    fantasy = injuries.filter(pl.col("position").is_in(POSITIONS)).sort("date_modified")
    selected = fantasy.select(
        player_id="gsis_id",
        season="season",
        week="week",
        report_status="report_status",
        report_primary_injury="report_primary_injury",
        practice_status="practice_status",
    )
    return selected.to_dicts()


def save(table, rows: list[dict]) -> None:
    """Add new rows and update the ones we already have."""
    columns = [column.name for column in table.__table__.columns]
    keys = [column.name for column in table.__table__.primary_key]

    statement = insert(table)
    statement = statement.on_conflict_do_update(
        index_elements=keys,
        set_={name: statement.excluded[name] for name in columns if name not in keys},
    )
    with engine.begin() as connection:
        connection.execute(statement, rows)


if __name__ == "__main__":
    players = download_players()
    stats = download_weekly_stats(list(range(2016, 2027)))
    injuries=download_injuries(list(range(2016, 2027)))
    save(Player, players)
    save(WeeklyStats, stats)
    save(Injury,injuries)
    print("Saved", len(players), "players,", len(stats), "weekly rows, and", len(injuries), "injuries")