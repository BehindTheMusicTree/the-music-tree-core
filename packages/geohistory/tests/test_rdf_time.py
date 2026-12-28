import polars as pl
import pytest

from the_music_tree_geohistory.rdf_time import (
    ends_with_year,
    ends_with_year_expr,
    historical_year,
    historical_year_expr,
    year_after,
    year_after_expr,
)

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


END_CASES = [
    ("+1992-12-31T00:00:00Z", 11, 1993),
    ("+1992-12-30T00:00:00Z", 11, 1992),
    ("+1992-12-31T00:00:00Z", 9, 1992),
    ("+1992-12-31T00:00:00Z", None, 1992),
    ("+1992-12-00T00:00:00Z", 10, 1992),
    ("0000-12-31T00:00:00Z", 11, 1),
    ("-0043-12-31T00:00:00Z", 11, -43),
]


@pytest.mark.parametrize(("value", "precision", "expected"), END_CASES)
def test_end_year_follows_a_date_on_the_last_day_of_a_year(value, precision, expected):
    year = historical_year(value, precision)

    assert (year_after(year) if ends_with_year(value, precision) else year) == expected


def test_end_year_expressions_match_the_scalar_form():
    values, precisions, expected = zip(*END_CASES, strict=True)
    frame = pl.DataFrame({"value": values, "precision": precisions}, schema={"value": pl.String, "precision": pl.Int8})
    year = historical_year_expr(pl.col("value"), pl.col("precision"))

    years = frame.select(
        pl.when(ends_with_year_expr(pl.col("value"), pl.col("precision"))).then(year_after_expr(year)).otherwise(year)
    ).to_series()

    assert years.to_list() == list(expected)


def test_a_missing_date_never_ends_a_year():
    frame = pl.DataFrame({"value": [None], "precision": [None]}, schema={"value": pl.String, "precision": pl.Int8})

    assert ends_with_year(None, None) is False
    assert frame.select(ends_with_year_expr(pl.col("value"), pl.col("precision"))).item() is False
