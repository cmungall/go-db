"""Paths to the SQL DDL, view definitions and lookup data shipped with go-db."""

from importlib.resources import files
from pathlib import Path

SQL_DIR = Path(str(files(__name__)))
GAF_DDL_PATH = SQL_DIR / "gaf.ddl.sql"
GO_RULES_PATH = SQL_DIR / "go_rules.sql"
ADHOC_VIEWS_PATH = SQL_DIR / "adhoc.sql"
GO_REFS_CSV_PATH = SQL_DIR / "go_refs.csv"
