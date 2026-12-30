
"""Downloads NFL data from nflverse and saves it to Postgres."""
import sys

import nflreadpy as nfl
import polars as pl
from sqlalchemy.dialects.postgresql import insert

from app.db import engine
from app.tables import Injury, Player, SleeperPlayer, WeeklyStats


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
    if "date_modified" in injuries.columns:
        injuries = injuries.sort("date_modified")
    fantasy = injuries.filter(pl.col("position").is_in(POSITIONS))
    selected = fantasy.select(
        player_id="gsis_id",
        season="season",
        week="week",
        report_status="report_status",
        report_primary_injury="report_primary_injury",
        practice_status="practice_status",
    )
    return selected.to_dicts()

def download_sleeper_ids(known_players: list[str]) -> list[dict]:
    """Return one row per player we can confidently link to Sleeper."""
    ids = nfl.load_ff_playerids().drop_nulls(["sleeper_id", "gsis_id"])
    unambiguous = ids.filter(
        ~pl.col("sleeper_id").is_duplicated(),
        ~pl.col("gsis_id").is_duplicated(),
    )
    linked = unambiguous.filter(pl.col("gsis_id").is_in(known_players))
    selected = linked.select(
        # Sleeper's IDs are text, but nflverse stores them as numbers.
        sleeper_id=pl.col("sleeper_id").cast(pl.String),
        player_id="gsis_id",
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

def seasons_to_load(load_all: bool) -> list[int]:
    """Return every season since 2016, or only the current one."""
    current = nfl.get_current_season()
    if load_all:
        return list(range(2016, current+1))
    return [current]


if __name__ == "__main__":
    seasons = seasons_to_load(load_all="--all" in sys.argv)
    players = download_players()
    known_players = [player["player_id"] for player in players]
    sleeper_ids = download_sleeper_ids(known_players)
    stats = download_weekly_stats(seasons)
    injuries=download_injuries(seasons)
    save(Player, players)
    save(WeeklyStats, stats)
    save(Injury,injuries)
    save(SleeperPlayer, sleeper_ids)
    print("Saved", len(players), "players,", len(stats), "weekly rows, and", len(injuries), "injuries")



