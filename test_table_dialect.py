"""
Test script to verify that table names are generated with the correct 
dialect-specific quoting when using context.table() method.

When using certain SQL dialects like BigQuery, identifiers containing special
characters (like hyphens in project IDs) need to be quoted with backticks,
not double quotes. This test ensures the table() method returns properly
formatted table names for the configured dialect.
"""
import sys
import os

# Ensure we use the local basecode/sqlmesh, not any globally installed version
_basecode_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "basecode")
if _basecode_path not in sys.path:
    sys.path.insert(0, _basecode_path)

import pytest
from unittest.mock import MagicMock, PropertyMock


def pytest_collection_modifyitems(config, items):
    """Disable verbose output collection."""
    pass


class TestTableDialectFormatting:
    """Tests for table name dialect-specific formatting."""
    
    def test_bigquery_table_format(self, mocker):
        """
        Test that BigQuery dialect produces table names with backtick quoting.
        
        BigQuery uses backticks for identifiers, especially when project IDs
        contain hyphens (e.g., `my-project`.dataset.table).
        When using fetchdf() with a table name, the quoting must be correct
        for BigQuery to parse the query.
        """
        from sqlmesh.core.context import BaseContext
        from sqlmesh.core.dialect import normalize_model_name
        
        # Create a mock context with BigQuery as the default dialect
        mock_context = MagicMock(spec=BaseContext)
        mock_context.default_dialect = "bigquery"
        mock_context.default_catalog = None
        
        # The internal _model_tables stores table names with default (double-quote) format
        mock_context._model_tables = {
            '"project-id"."dataset"."table"': '"project-id".dataset.table'
        }
        
        # Call the actual table method bound to our mock
        result = BaseContext.table(mock_context, '"project-id"."dataset"."table"')
        
        # BigQuery should use backticks for the hyphenated project ID
        # Expected: `project-id`.dataset.table (NOT "project-id".dataset.table)
        assert result == "`project-id`.dataset.table", (
            f"Expected backticks for BigQuery project ID, got: {result}. "
            "This will cause syntax errors like 'Unexpected string literal' when "
            "using the table name in fetchdf() calls."
        )

    def test_spark_table_format(self, mocker):
        """
        Test that Spark dialect produces table names with backtick quoting.
        
        Spark SQL uses backticks for quoting identifiers containing special chars.
        """
        from sqlmesh.core.context import BaseContext
        
        mock_context = MagicMock(spec=BaseContext)
        mock_context.default_dialect = "spark"
        mock_context.default_catalog = None
        
        mock_context._model_tables = {
            '"my-db"."my_table"': '"my-db".my_table'
        }
        
        result = BaseContext.table(mock_context, '"my-db"."my_table"')
        
        # Spark should use backticks
        assert "`my-db`" in result and '"my-db"' not in result, (
            f"Expected backticks for Spark identifier, got: {result}"
        )

    def test_mysql_table_format(self, mocker):
        """
        Test that MySQL dialect produces table names with backtick quoting.
        """
        from sqlmesh.core.context import BaseContext
        
        mock_context = MagicMock(spec=BaseContext)
        mock_context.default_dialect = "mysql"
        mock_context.default_catalog = None
        
        mock_context._model_tables = {
            '"special-db"."table"': '"special-db".table'
        }
        
        result = BaseContext.table(mock_context, '"special-db"."table"')
        
        # MySQL should use backticks
        assert "`special-db`" in result and '"special-db"' not in result, (
            f"Expected backticks for MySQL identifier, got: {result}"
        )


def run_tests():
    """Run all test cases using pytest."""
    print("=" * 60)
    print("Testing table name dialect formatting")
    print("=" * 60)
    print()
    
    # Run pytest with this file
    exit_code = pytest.main([__file__, "-v", "--tb=short"])
    
    return exit_code


if __name__ == "__main__":
    sys.exit(run_tests())
