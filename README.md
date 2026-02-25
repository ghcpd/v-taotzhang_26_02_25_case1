# Table Name Dialect-Specific Quoting Fix

## Problem

When using SQLMesh with dialects like BigQuery, Spark, or MySQL, the `context.table()` method was returning table names with incorrect quoting characters. This caused issues when table names contained special characters like hyphens (e.g., in BigQuery project IDs like `my-project`).

### Example of the Issue

**Original Behavior (Broken):**
- BigQuery: Method returns `"project-id".dataset.table` (double quotes)
- BigQuery Expected: `\`project-id\`.dataset.table` (backticks)
- Impact: When using this table name in `fetchdf()` calls, BigQuery throws "Unexpected string literal" syntax errors

**Root Cause:**
The `BaseContext.table()` method was returning table names directly from the internal `_model_tables` dictionary without converting them to use the dialect-specific quoting style. All table names were stored with double quotes (the standard SQL identifier quoting), but different SQL dialects have different quoting conventions:

- **BigQuery, MySQL, Spark**: Use backticks (`` ` ``) for identifiers with special characters
- **PostgreSQL, Snowflake, Redshift**: Use double quotes (`"`)
- **SQL Server**: Uses square brackets (`[]`)

## Solution

Modified the `BaseContext.table()` method to:

1. Retrieve the table name from `_model_tables` (stored with normalized quoting)
2. Parse it as SQL using `parse_one()` from SQLGlot
3. Re-generate the SQL using the `.sql()` method with the configured dialect

This ensures that identifiers are quoted with the correct characters for the target dialect.

### Changed Files

**[basecode/sqlmesh/core/context.py](basecode/sqlmesh/core/context.py)**

#### Before:
```python
def table(self, model_name: str) -> str:
    """Gets the physical table name for a given model."""
    model_name = normalize_model_name(model_name, self.default_catalog, self.default_dialect)
    return self._model_tables[model_name]
```

#### After:
```python
def table(self, model_name: str) -> str:
    """Gets the physical table name for a given model.

    Args:
        model_name: The model name.

    Returns:
        The physical table name with dialect-specific quoting.
    """
    model_name = normalize_model_name(model_name, self.default_catalog, self.default_dialect)
    # We generate SQL for the default dialect because the table name may be used in a
    # fetchdf call and so the quotes need to be correct (eg. backticks for bigquery)
    return parse_one(self._model_tables[model_name]).sql(dialect=self.default_dialect)
```

#### Import Addition:
Added `parse_one` to the imports from `sqlmesh.core.dialect`.

## How It Works

1. **Parsing**: `parse_one()` converts the stored table name string (with generic double-quote formatting) into SQLGlot's internal AST representation
2. **Re-generation**: `.sql(dialect=self.default_dialect)` generates SQL for the specified dialect, automatically using the correct quoting style for that dialect
3. **Result**: Returns a properly quoted table name that works with dialect-specific SQL engines

### Example Transformations

| Stored (Generic) | BigQuery | Spark | MySQL |
|---|---|---|---|
| `"project-id"."dataset"."table"` | `` `project-id`.dataset.table`` | `` `project-id`.dataset.table`` | `` `project-id`.dataset.table`` |
| `"my-db"."schema"."my_table"` | `` `my-db`.schema.my_table`` | `` `my-db`.schema.my_table`` | `` `my-db`.schema.my_table`` |

## Testing

A comprehensive test suite (`test_table_dialect.py`) validates the fix across multiple dialects:

**Tests Included:**
- `test_bigquery_table_format`: Verifies BigQuery uses backtick quoting for hyphenated project IDs
- `test_spark_table_format`: Verifies Spark uses backtick quoting
- `test_mysql_table_format`: Verifies MySQL uses backtick quoting

**Running Tests:**
```bash
python test_table_dialect.py
```

**Results:**
```
============================= 3 passed in 2.98s ==============================
```

## Impact

- **Fixed**: `context.table()` now returns correct, dialect-specific quoted identifiers
- **Fixed**: `fetchdf()` calls using returned table names now work correctly with BigQuery and other dialects
- **Backward Compatible**: Existing code continues to work as the returned format is more correct, not fundamentally different
- **Scope**: This fix applies to `BaseContext` and all subclasses (`ExecutionContext`, `PushdownContext`, etc.)

## Technical Details

### Why SQLGlot?

SQLGlot is SQLMesh's SQL parsing and generation library. It:
- Understands SQL syntax across multiple dialects
- Handles proper identifier quoting rules for each dialect
- Prevents manual quote character manipulation that could be error-prone

### Performance Consideration

The `parse_one().sql()` conversion is relatively lightweight:
- Parsing transforms a simple table name string to an AST
- SQL generation from the AST is fast for simple identifiers
- The overhead is negligible compared to actual database operations

## Related Methods

This fix specifically addresses `BaseContext.table()`. Related methods that work with table identifiers:

- `normalize_model_name()`: Normalizes model names with dialect consideration
- `context.fetchdf()`: Uses returned table names to fetch data
- `snap shot.table_name()`: Generates initial physical table names
