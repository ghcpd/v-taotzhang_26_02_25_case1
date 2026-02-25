"""tests.core.test_context_table_dialect

Regression tests for `BaseContext.table()` dialect-specific quoting.

The internal `_model_tables` mapping stores normalized names (usually using
standard double quotes). When users call `context.table()` and then pass the
result into `fetchdf()` or other query APIs, the returned identifier must use
quoting rules of the configured SQL dialect.

Historically the method returned the raw stored value, which caused dialects
like BigQuery, Spark, and MySQL to receive invalid double-quoted identifiers.
"""

from unittest.mock import MagicMock

import pytest

from sqlmesh.core.context import BaseContext


@pytest.mark.parametrize(
    "dialect, stored, expected",
    [
        (
            "bigquery",
            {'"project-id"."dataset"."table"': '"project-id".dataset.table'},
            "`project-id`.dataset.table",
        ),
        (
            "spark",
            {'"my-db"."my_table"': '"my-db".my_table'},
            "`my-db`.my_table",
        ),
        (
            "mysql",
            {'"special-db"."table"': '"special-db".table'},
            "`special-db`.table",
        ),
    ],
)
def test_table_returns_dialect_quoted_name(dialect, stored, expected):
    mock_context = MagicMock(spec=BaseContext)
    mock_context.default_dialect = dialect
    mock_context.default_catalog = None
    mock_context._model_tables = stored

    result = BaseContext.table(mock_context, list(stored.keys())[0])

    assert result == expected
