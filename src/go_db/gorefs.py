"""
Build the GO_REF lookup table (id, title) shipped with go-db.

The canonical source is ``metadata/gorefs.yaml`` in the geneontology/go-site repository.
"""

import csv
import io
from datetime import date
from urllib.request import urlopen

import yaml

GOREFS_YAML_URL = "https://raw.githubusercontent.com/geneontology/go-site/master/metadata/gorefs.yaml"


def gorefs_to_rows(gorefs_yaml: str) -> list[tuple[str, str]]:
    """
    Extract ``(id, title)`` pairs from the text of a go-site ``gorefs.yaml`` file.

    >>> rows = gorefs_to_rows('''
    ... - id: GO_REF:0000002
    ...   title: Gene Ontology annotation through association of InterPro records with GO
    ...     terms
    ... - id: GO_REF:0000001
    ...   title: OBSOLETE GO Consortium unpublished data
    ... ''')
    >>> for row in rows:
    ...     print(row)
    ('GO_REF:0000001', 'OBSOLETE GO Consortium unpublished data')
    ('GO_REF:0000002', 'Gene Ontology annotation through association of InterPro records with GO terms')
    """
    return sorted((entry["id"], entry["title"]) for entry in yaml.safe_load(gorefs_yaml))


def gorefs_to_csv(gorefs_yaml: str, source: str, retrieved: date) -> str:
    r"""
    Render a go-site ``gorefs.yaml`` file as the CSV that ``load_ddl`` reads into the ``go_ref`` table.

    The first line is a ``#`` comment recording the source and retrieval date.

    >>> print(gorefs_to_csv("- id: GO_REF:0000003\n  title: EC mapping", "gorefs.yaml", date(2026, 1, 2)), end="")
    # source: gorefs.yaml retrieved: 2026-01-02
    id,title
    GO_REF:0000003,EC mapping
    """
    out = io.StringIO()
    out.write(f"# source: {source} retrieved: {retrieved.isoformat()}\n")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["id", "title"])
    writer.writerows(gorefs_to_rows(gorefs_yaml))
    return out.getvalue()


def fetch_gorefs_yaml(url: str = GOREFS_YAML_URL) -> str:
    """Download ``gorefs.yaml`` from go-site."""
    with urlopen(url) as response:  # noqa: S310 - url is a fixed https go-site endpoint by default
        return response.read().decode("utf-8")
