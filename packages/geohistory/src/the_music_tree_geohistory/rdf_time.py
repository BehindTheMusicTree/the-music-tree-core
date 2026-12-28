"""Historical years (BCE negative, no year 0) of Wikidata RDF time literals.

RDF writes a BCE date of year precision or finer in XSD 1.1, where year 0 is 1 BCE (`-0752` is 753 BCE). A coarser
date keeps the historical number (`-4000` is 4000 BCE). JSON times already use historical numbering and must not go
through this module. A year that cannot be decided is null.

Spans are `[start, end)`, so an end dated 31 December (day precision) ends in the following year: that year was
reached in full. RDF converts Julian dates to Gregorian: from the 4th century a Julian 31 December lands in January and
already reads as the following year, while a much earlier one lands before 31 December and keeps its year.
"""

import re

import polars as pl

YEAR_PATTERN = r"^\+?(-?\d+)-"
YEAR_PRECISION = 9
DAY_PRECISION = 11
LAST_DAY_PATTERN = r"^\+?-?\d+-12-31(T|$)"


def historical_year(value: str | None, precision: int | None) -> int | None:
    match = re.match(YEAR_PATTERN, value or "")
    if match is None:
        return None
    year = int(match[1])
    if year > 0:
        return year
    if precision is None:
        return None
    if precision >= YEAR_PRECISION:
        return year - 1
    return year or None


def historical_year_expr(value: pl.Expr, precision: pl.Expr) -> pl.Expr:
    year = value.str.extract(YEAR_PATTERN, 1).cast(pl.Int64)
    return (
        pl.when(year > 0)
        .then(year)
        .when(precision.is_null())
        .then(None)
        .when(precision >= YEAR_PRECISION)
        .then(year - 1)
        .when(year < 0)
        .then(year)
        .otherwise(None)
    )


def year_after(year: int) -> int:
    return year + 1 if year != -1 else 1


def year_after_expr(year: pl.Expr) -> pl.Expr:
    return pl.when(year == -1).then(1).otherwise(year + 1)


def ends_with_year(value: str | None, precision: int | None) -> bool:
    return precision is not None and precision >= DAY_PRECISION and re.match(LAST_DAY_PATTERN, value or "") is not None


def ends_with_year_expr(value: pl.Expr, precision: pl.Expr) -> pl.Expr:
    return ((precision >= DAY_PRECISION) & value.str.contains(LAST_DAY_PATTERN)).fill_null(False)
