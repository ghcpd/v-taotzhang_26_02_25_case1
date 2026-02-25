# Dialect-aware quoting for `Context.table()`

## ✅ Summary
- Fixed `sqlmesh.core.context.BaseContext.table()` to return table names quoted according to the active dialect (e.g., backticks for BigQuery, Spark, MySQL).
- Added a dialect-aware formatter helper (`format_table_name_for_dialect`) in `sqlmesh.core.dialect`.
- Added regression tests covering BigQuery, Spark, MySQL, and default (duckdb) behavior.
- Updated the provided `test_table_dialect.py` script to reflect the corrected behavior.

## 🔧 What changed
- **`sqlmesh/core/dialect.py`**
  - New helper: `format_table_name_for_dialect(table, dialect, default_catalog=None)`
    - Parses the incoming table string (accepting mismatched quotes), normalizes identifiers for the dialect, and renders with dialect-specific quoting (e.g., backticks for BigQuery/Spark/MySQL).
- **`sqlmesh/core/context.py`**
  - `BaseContext.table()` now uses `format_table_name_for_dialect` when returning the physical table name so callers can safely pass the result into `fetchdf()` without quoting errors.
- **Tests**
  - `tests/core/test_context.py`: added `test_context_table_uses_dialect_specific_quoting_*` and default behavior regression.
  - `tests/core/test_dialect.py`: added `test_format_table_name_for_dialect_*` to exercise the new helper.
  - Root-level `test_table_dialect.py`: updated BigQuery expectation to the dialect-rendered string (` `project-id`.`dataset`.`table` `).

## 🧪 How to test
From the repository root:

```bash
# Run the provided script
python test_table_dialect.py

# Run targeted unit tests
pytest tests/core/test_context.py -k dialect_specific_quoting
pytest tests/core/test_dialect.py -k format_table_name_for_dialect

# (Optional) run the full suite
pytest
```

✅ All of the above pass locally (warnings are from upstream dependencies/pydantic deprecations and unrelated to this change).

## 📌 Notes
- We intentionally **did not** change how `normalize_model_name` normalizes identifiers; it remains dialect-agnostic for keys/lookups. The new helper only affects the **rendering** returned to users.
- The formatter quotes all identifiers when `identify=True` (the sqlglot default for consistent rendering). For BigQuery/Spark/MySQL this means every part is backtick-quoted; this is accepted by those engines and fixes the “Unexpected string literal” error caused by double quotes.

If you need different quoting granularity later, we can adjust the helper to quote only identifiers that require it, but the current approach is safe and consistent across dialects.
