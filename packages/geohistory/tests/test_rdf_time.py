import polars as pl
import pytest

from the_music_tree_geohistory.rdf_time import historical_year, historical_year_expr

CASES = [
    ("-0752-01-01T00:00:00Z", 9, -753),
    ("-0659-02-11T00:00:00Z", 11, -660),
    ("0000-01-01T00:00:00Z", 9, -1),
    ("-0700-01-01T00:00:00Z", 7, -700),
    ("-4000-01-01T00:00:00Z", 6, -4000),
    ("0476-01-01T00:00:00Z", 9, 476),
    ("+0476-00-00T00:00:00Z", None, 476),
    ("0000-01-01T00:00:00Z", 7, None),
    ("-0752-01-01T00:00:00Z", None, None),
    (None, 9, None),
    ("Q42", 9, None),
    ("1800", 9, None),
]


@pytest.mark.parametrize(("value", "precision", "expected"), CASES)
def test_historical_year(value, precision, expected):
    assert historical_year(value, precision) == expected


def test_historical_year_expr_matches_the_scalar_form():
    values, precisions, expected = zip(*CASES, strict=True)
    frame = pl.DataFrame({"value": values, "precision": precisions}, schema={"value": pl.String, "precision": pl.Int8})

    years = frame.select(historical_year_expr(pl.col("value"), pl.col("precision"))).to_series()

    assert years.to_list() == list(expected)
