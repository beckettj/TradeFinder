import polars as pl
import pytest

from models.scoring import add_points


def test_points_follow_the_rules_passed_in():
    game = pl.DataFrame([{"receptions": 10, "receiving_yards": 50}])

    full = add_points(game, {"receptions": 1, "receiving_yards": 0.1})
    half = add_points(game, {"receptions": 0.5, "receiving_yards": 0.1})

    assert full["points"][0] == pytest.approx(15)
    assert half["points"][0] == pytest.approx(10)