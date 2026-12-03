"""Tests for building the packaged GO_REF table."""

import duckdb
from click.testing import CliRunner

from go_db import LoaderConfiguration, load_ddl
from go_db.cli import main
from go_db.main import bulk_load_go_db
from go_db.sql import GO_REFS_CSV_PATH
from tests import INPUT_DIR

GOREFS_YAML = """\
- id: GO_REF:0000002
  title: Gene Ontology annotation through association of InterPro records with GO
    terms
  is_obsolete: false
- id: GO_REF:0000001
  title: OBSOLETE GO Consortium unpublished data, with a comma
  is_obsolete: true
"""


def test_refresh_gorefs_cli(tmp_path):
    """Test that the CLI turns a local gorefs.yaml into a CSV DuckDB can read."""
    source = tmp_path / "gorefs.yaml"
    source.write_text(GOREFS_YAML)
    output = tmp_path / "go_refs.csv"
    result = CliRunner().invoke(main, ["refresh-gorefs", "--source", str(source), "--output", str(output)])
    assert result.exit_code == 0, result.output
    assert output.read_text().startswith(f"# source: {source} retrieved: ")
    rows = duckdb.sql(f"SELECT id, title FROM read_csv('{output}', header=true, comment='#') ORDER BY id").fetchall()  # noqa: S608
    assert rows == [
        ("GO_REF:0000001", "OBSOLETE GO Consortium unpublished data, with a comma"),
        ("GO_REF:0000002", "Gene Ontology annotation through association of InterPro records with GO terms"),
    ]


def test_packaged_go_refs_loaded(tmp_path, monkeypatch):
    """Test that load_ddl reads the packaged GO_REF table regardless of the working directory."""
    monkeypatch.chdir(tmp_path)
    config = LoaderConfiguration(db=":memory:", go_db_path=str(INPUT_DIR / "go-nucleus.db"))
    bulk_load_go_db(config)
    load_ddl(config)
    (n,) = config.connection.sql("SELECT count(*) FROM go_ref").fetchone()
    assert n == len(GO_REFS_CSV_PATH.read_text().splitlines()) - 2
    (title,) = config.connection.sql("SELECT title FROM go_ref WHERE id = 'GO_REF:0000002'").fetchone()
    assert "InterPro" in title
