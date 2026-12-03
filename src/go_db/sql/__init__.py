"""Paths to the SQL DDL and view definitions shipped with go-db."""

from pathlib import Path

SQL_DIR = Path(__file__).parent
GAF_DDL_PATH = SQL_DIR / "gaf.ddl.sql"
GO_RULES_PATH = SQL_DIR / "go_rules.sql"
ADHOC_VIEWS_PATH = SQL_DIR / "adhoc.sql"
