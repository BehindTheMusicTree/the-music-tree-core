"""Historical years (BCE negative, no year 0) of Wikidata RDF time literals.

RDF writes a BCE date of year precision or finer in XSD 1.1, where year 0 is 1 BCE (`-0752` is 753 BCE). A coarser
date keeps the historical number (`-4000` is 4000 BCE). JSON times already use historical numbering and must not go
through this module. A year that cannot be decided is null.
"""

import re

import polars as pl

YEAR_PATTERN = r"^\+?(-?\d+)-"
YEAR_PRECISION = 9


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
