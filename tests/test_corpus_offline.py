"""Corpus build is offline and aborts when truncated."""

import json
from pathlib import Path
from shutil import copyfile

import pytest

from quotelock.corpus.loader import build_corpus

SAMPLE = Path(__file__).parent / "fixtures" / "gg_sample.xml"


def test_build_from_sources_and_abort_when_truncated(tmp_path: Path):
    sources = tmp_path / "sources"
    gii = sources / "gii"
    gii.mkdir(parents=True)
    copyfile(SAMPLE, gii / "gg_sample.xml")
    (sources / "manifest.json").write_text(
        json.dumps(
            [
                {
                    "path": "gii/gg_sample.xml",
                    "adapter": "gii",
                    "rank": "binding_law",
                    "doc_id": "gg",
                }
            ]
        ),
        encoding="utf-8",
    )
    db_path = tmp_path / "corpus.db"
    stats = build_corpus(sources, db_path, min_documents=1, min_passages=3)
    assert stats["passages"] >= 3
    assert db_path.exists()

    # Truncate: empty xml
    (gii / "gg_sample.xml").write_text(
        '<?xml version="1.0"?><dokumente></dokumente>\n', encoding="utf-8"
    )
    db2 = tmp_path / "corpus2.db"
    with pytest.raises(SystemExit, match="implausibly small"):
        build_corpus(sources, db2, min_documents=1, min_passages=3)


def test_refuse_ingest_without_rank(tmp_path: Path):
    sources = tmp_path / "sources"
    gii = sources / "gii"
    gii.mkdir(parents=True)
    copyfile(SAMPLE, gii / "gg_sample.xml")
    (sources / "manifest.json").write_text(
        json.dumps(
            [
                {
                    "path": "gii/gg_sample.xml",
                    "adapter": "gii",
                    "rank": "not_a_real_rank",
                    "doc_id": "gg",
                }
            ]
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown rank"):
        build_corpus(sources, tmp_path / "c.db")
