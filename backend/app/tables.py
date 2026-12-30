"""The database tables, described as Python classes."""

from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """SQLAlchemy keeps track of every table that inherits from this."""


class Player(Base):
    """One row per player."""

    __tablename__ = "players"

    player_id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    position: Mapped[str | None]


class WeeklyStats(Base):
    """One row per player, per season, per week."""

    __tablename__ = "weekly_stats"

    # Together these three columns form one composite primary key, so loading
    # the same week twice can never create a duplicate row.
    player_id: Mapped[str] = mapped_column(ForeignKey("players.player_id"), primary_key=True)
    season: Mapped[int] = mapped_column(primary_key=True)
    week: Mapped[int] = mapped_column(primary_key=True)

    # Raw stats only. Fantasy points depend on each league's scoring settings,
    # so they are calculated later instead of being stored here.
    #
    # Column names match nflverse's, so the loader doesn't have to translate them.
    # Stats are 0 when a player did nothing. Only EPA can be missing.

    # Game details. Team and position are stored per week because they can change.
    season_type: Mapped[str]  # REG (regular season) or POST (playoffs)
    game_id: Mapped[str]
    team: Mapped[str]
    opponent_team: Mapped[str]
    position: Mapped[str]

    # Passing
    completions: Mapped[int]
    attempts: Mapped[int]
    passing_yards: Mapped[int]
    passing_tds: Mapped[int]
    passing_interceptions: Mapped[int]
    sacks_suffered: Mapped[int]
    passing_air_yards: Mapped[int]
    passing_first_downs: Mapped[int]
    passing_2pt_conversions: Mapped[int]
    # EPA (expected points added): how much a player's plays helped the team score.
    passing_epa: Mapped[float | None]

    # Rushing
    carries: Mapped[int]
    rushing_yards: Mapped[int]
    rushing_tds: Mapped[int]
    rushing_first_downs: Mapped[int]
    rushing_2pt_conversions: Mapped[int]
    rushing_epa: Mapped[float | None]

    # Receiving
    targets: Mapped[int]
    receptions: Mapped[int]
    receiving_yards: Mapped[int]
    receiving_tds: Mapped[int]
    receiving_air_yards: Mapped[int]
    receiving_yards_after_catch: Mapped[int]
    receiving_first_downs: Mapped[int]
    receiving_2pt_conversions: Mapped[int]
    receiving_epa: Mapped[float | None]
    target_share: Mapped[float]  # share of the team's targets, where 0.25 is 25%
    air_yards_share: Mapped[float]

    # Fumbles and returns
    fumbles_total: Mapped[int]
    fumbles_lost_total: Mapped[int]
    fumble_recovery_tds: Mapped[int]
    special_teams_tds: Mapped[int]
    punt_return_yards: Mapped[int]
    kickoff_return_yards: Mapped[int]

    # Kicking. Leagues often give more points for longer field goals, so they are
    # counted by distance in yards. "60_" means 60 or more.
    fg_att: Mapped[int]
    fg_made: Mapped[int]
    fg_made_0_19: Mapped[int]
    fg_made_20_29: Mapped[int]
    fg_made_30_39: Mapped[int]
    fg_made_40_49: Mapped[int]
    fg_made_50_59: Mapped[int]
    fg_made_60_: Mapped[int]
    fg_missed: Mapped[int]
    fg_missed_0_19: Mapped[int]
    fg_missed_20_29: Mapped[int]
    fg_missed_30_39: Mapped[int]
    fg_missed_40_49: Mapped[int]
    fg_missed_50_59: Mapped[int]
    fg_missed_60_: Mapped[int]
    pat_att: Mapped[int]
    pat_made: Mapped[int]
    pat_missed: Mapped[int]

class Injury(Base):
    """One row per player, per season, per week."""

    __tablename__ = "injuries"

    player_id: Mapped[str] = mapped_column(ForeignKey("players.player_id"), primary_key=True)
    season: Mapped[int] = mapped_column(primary_key=True)
    week: Mapped[int] = mapped_column(primary_key=True)

    # Injury details
    report_status: Mapped[str | None]
    report_primary_injury: Mapped[str | None]
    practice_status: Mapped[str | None]

class SleeperPlayer(Base):
    """Links each Sleeper player ID to our player_id."""

    __tablename__ = "sleeper_players"

    sleeper_id: Mapped[str] = mapped_column(primary_key=True)
    player_id: Mapped[str] = mapped_column(ForeignKey("players.player_id"), unique=True)