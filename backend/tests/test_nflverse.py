
import polars as pl
from sqlalchemy import func, select

from app.tables import Player
from ingest import nflverse


def fake_report(player_id, position, status, updated):
    """Make one row that looks like nflverse's injury data."""
    return {
        "gsis_id": player_id,
        "position": position,
        "season": 2024,
        "week": 15,
        "report_status": status,
        "report_primary_injury": "Ankle",
        "practice_status": None,
        "date_modified": updated,
    }

def test_newest_injury_report_comes_last(monkeypatch):
    fake_data = pl.DataFrame([
        fake_report("player-1", "TE", "Out", "2024-12-15"),
        fake_report("player-1", "TE", "Questionable", "2024-12-14"),
    ])
    monkeypatch.setattr(nflverse.nfl, "load_injuries", lambda seasons: fake_data)

    rows = nflverse.download_injuries([2024])

    assert rows[-1]["report_status"] == "Out"


def test_other_positions_are_removed(monkeypatch):
    fake_data = pl.DataFrame([
        fake_report("player-1", "TE", "Out", "2024-12-15"),
        fake_report("player-2", "LB", "Out", "2024-12-15"),
    ])
    monkeypatch.setattr(nflverse.nfl, "load_injuries", lambda seasons: fake_data)

    rows = nflverse.download_injuries([2024])

    assert len(rows)==1
    assert rows[0]["player_id"]=="player-1"

def test_saving_twice_does_not_create_duplicates(test_engine):
    players = [{"player_id": "player-1", "name": "Test Player", "position": "WR"}]

    nflverse.save(Player, players)
    nflverse.save(Player, players)

    with test_engine.connect() as connection:
        count = connection.scalar(select(func.count()).select_from(Player))

    assert count == 1

def test_updating_existing_player(test_engine):
    player1 = {"player_id": "player-1", "name": "Test Player", "position": "WR"}
    nflverse.save(Player, [player1])
    player2 = {"player_id": "player-1", "name": "Test Player", "position": "TE"}
    nflverse.save(Player, [player2])

    with test_engine.connect() as connection:
        assert connection.scalar(select(Player.position)) == 'TE'

def test_injuries_load_without_update_dates(monkeypatch):
    fake_data = pl.DataFrame([fake_report("player-1", "TE", "Out", None)]).drop("date_modified")
    monkeypatch.setattr(nflverse.nfl, "load_injuries", lambda seasons: fake_data)

    rows = nflverse.download_injuries([2026])

    assert len(rows) == 1


def test_only_the_current_season_loads_by_default(monkeypatch):
    # Pretend it's the 2027 season.
    monkeypatch.setattr(nflverse.nfl, "get_current_season", lambda: 2027)

    rows = nflverse.seasons_to_load(load_all=False)
    assert (rows == [2027]), f"Expected only the current season, got {rows}"