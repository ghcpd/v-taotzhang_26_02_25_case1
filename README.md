# Dialect-specific quoting fix for `context.table()`

## Problem
`sqlmesh.core.context.BaseContext.table()` returns the physical table name for a model.
Internally, SQLMesh stores model/table mappings in a normalized format that commonly uses
standard double-quoted identifiers (e.g., `"project-id".dataset.table`).

For dialects such as **BigQuery**, **Spark**, and **MySQL**, identifiers containing special
characters (like hyphens in project or database names) must be quoted using **backticks**.
When the table name was returned with double quotes and then passed to `fetchdf()` or other
query APIs, dialects like BigQuery would raise errors such as:

```
Unexpected string literal
```

## What changed
1. **`BaseContext.table()` now re-renders stored table names using the configured dialect**.
   - The method still normalizes the model name as before.
   - It then parses the stored physical name and re-serializes it with
     `sqlglot` using `self.default_dialect`.
   - If no dialect is configured, or parsing fails for some reason, the old
     behavior (returning the raw stored name) is preserved.

   **File modified:** `basecode/sqlmesh/core/context.py`

2. **Added regression tests for dialect quoting**.
   - Ensures BigQuery / Spark / MySQL receive backtick-quoted names for
     hyphenated identifiers.

   **File added:** `basecode/tests/core/test_context_table_dialect.py`

3. **Existing standalone test script** `test_table_dialect.py` remains unchanged
   and now passes.

## How to test
From the repository root:

```powershell
# Run the standalone regression script
python test_table_dialect.py

# Run the SQLMesh test suite (optional but recommended)
pytest basecode/tests -q
```

Both should pass after the fix.

## Notes
This change is intentionally limited to the **user-facing output** of
`context.table()` so that internal snapshot naming and dependency tracking
remain stable.
