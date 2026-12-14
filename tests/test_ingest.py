"""Corpus ingestion and read-only search with isolated synthetic XML."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from quotelock.corpus import db
from quotelock.corpus.loader import build_corpus
from quotelock.freshness import check_freshness


DRAFT = {"path": "gii/draft.xml", "doc_id": "test", "rank": "draft"}


def manifest(sources, *entries):
    (sources / "manifest.json").write_text(json.dumps(entries), encoding="utf-8")


def xml(sources, texts):
    sections = "".join(
        f'<section id="{i:04d}">{text}</section>' for i, text in enumerate(texts)
    )
    (sources / DRAFT["path"]).write_text(f"<dokumente>{sections}</dokumente>", encoding="utf-8")


@pytest.fixture
def corpus(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sources = tmp_path / "sources"
    (sources / "gii").mkdir(parents=True)
    xml(sources, ["First example", "Second example", "Third example"])
    manifest(sources, DRAFT)
    return sources, tmp_path / "data" / "corpus.db"


def test_no_discovery_or_default_rank(corpus):
    sources, path = corpus
    (sources / "manifest.json").unlink()
    with pytest.raises(SystemExit, match="manifest"):
        build_corpus(sources, path)
    for entry in [{"path": DRAFT["path"]}, dict(DRAFT, rank=None), dict(DRAFT, rank="")]:
        manifest(sources, entry)
        with pytest.raises(ValueError, match="explicit rank"):
            build_corpus(sources, path)
    assert not path.exists()


def test_explicit_draft_stays_non_numeric_and_read_only(corpus):
    sources, path = corpus
    stats = build_corpus(sources, path)
    assert stats["ranks"] == {"draft": 1}
    with closing(db.open_corpus(path)) as conn:
        [row] = db.lookup_by_anchors(conn, ["First"])
        assert row["rank_code"] == "draft" and row["rank_numeric"] is None
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            conn.execute("DELETE FROM passages")
    with closing(db.connect(path)) as conn:
        doc = dict(conn.execute("SELECT * FROM documents").fetchone())
        with pytest.raises(ValueError, match="cannot change"):
            db.upsert_document(conn, dict(doc, rank_code="binding_law"))


def test_bad_second_source_preserves_published_database(corpus, capsys):
    from quotelock import cli

    sources, path = corpus
    build_corpus(sources, path)
    before = path.read_bytes()
    xml(sources, ["Changed", "another", "one more"])
    bad = {"path": "gii/second.xml", "rank": "secondary"}
    manifest(sources, DRAFT, bad)
    (sources / bad["path"]).write_text("<broken>", encoding="utf-8")
    assert cli.main(["corpus"]) == 2
    assert "invalid XML in gii/second.xml" in capsys.readouterr().err
    assert path.read_bytes() == before
    assert list(path.parent.iterdir()) == [path]
    with closing(db.open_corpus(path)) as conn:
        assert db.lookup_by_anchors(conn, ["First"])
        assert not db.lookup_by_anchors(conn, ["Changed"])


def test_validate_stored_counts_and_reject_duplicate_document_ids(corpus):
    sources, path = corpus
    build_corpus(sources, path)
    before = path.read_bytes()
    manifest(sources, DRAFT, dict(DRAFT, rank="binding_law"))
    with pytest.raises(ValueError, match="duplicate document"):
        build_corpus(sources, path)
    manifest(sources, DRAFT)
    (sources / DRAFT["path"]).write_text(
        "<dokumente>" + '<section id="one">Same</section>' * 3 + "</dokumente>",
        encoding="utf-8",
    )
    with pytest.raises(SystemExit, match="implausibly small"):
        build_corpus(sources, path)
    assert path.read_bytes() == before


def test_empty_source_rejected_even_alongside_a_valid_one(corpus):
    sources, path = corpus
    entry = {"path": "empty.xml", "rank": "draft"}
    (sources / entry["path"]).write_text("<dokumente/>", encoding="utf-8")
    manifest(sources, DRAFT, entry)
    with pytest.raises(SystemExit, match="implausibly small"):
        build_corpus(sources, path)
    assert not path.exists()


def test_only_files_inside_sources_can_be_ingested(corpus):
    sources, path = corpus
    outside = sources.parent / "other.xml"
    outside.write_bytes((sources / DRAFT["path"]).read_bytes())
    (sources / "escaped.xml").symlink_to(outside)
    for candidate in ["../other.xml", "escaped.xml", str(outside)]:
        manifest(sources, dict(DRAFT, path=candidate))
        with pytest.raises(ValueError, match="under sources"):
            build_corpus(sources, path)
    assert not path.exists()


def test_conflicting_rank_cannot_pass_freshness(corpus):
    sources, path = corpus
    build_corpus(sources, path)
    with closing(db.connect(path)) as conn:
        conn.execute("UPDATE documents SET rank_numeric = 100 WHERE rank_code = 'draft'")
        conn.commit()
    with pytest.raises(sqlite3.DatabaseError, match="inconsistent rank"):
        db.open_corpus(path)
    assert check_freshness(path, sources) == 2


def test_readers_fail_closed_on_unusable_store(corpus, capsys):
    sources, path = corpus
    assert check_freshness(path, sources) == 2
    assert not path.exists()
    path.parent.mkdir()
    path.touch()
    assert check_freshness(path, sources) == 2
    assert path.stat().st_size == 0
    with closing(db.connect(path)) as conn:
        with pytest.raises(sqlite3.DatabaseError, match="empty corpus"):
            db.lookup_by_anchors(conn, ["First"])
    assert check_freshness(path, sources) == 2
    build_corpus(sources, path)
    with closing(db.connect(path)) as conn:
        conn.execute("DELETE FROM passages")
        conn.commit()
    assert check_freshness(path, sources) == 2
    assert not Path("data/freshness.json").exists()
    assert "could not look" in capsys.readouterr().err


def test_freshness_checks_the_exact_source_and_rebuild_publishes_changes(corpus):
    sources, path = corpus
    build_corpus(sources, path)
    assert check_freshness(path, sources) == 0
    original = sources / DRAFT["path"]
    original.rename(sources / original.name)
    assert check_freshness(path, sources) == 1
    xml(sources, ["Revised", "Second", "Third"])
    assert check_freshness(path, sources) == 1
    build_corpus(sources, path)
    assert check_freshness(path, sources) == 0
    with closing(db.open_corpus(path)) as conn:
        assert db.lookup_by_anchors(conn, ["Revised"])


def test_search_limit_applies_to_complete_literal_matches(corpus):
    sources, path = corpus
    xml(sources, ["anchor only"] * 100 + ["anchor both", "100%_literal", "100Xxliteral"])
    build_corpus(sources, path)
    with closing(db.open_corpus(path)) as conn:
        [match] = db.lookup_by_anchors(conn, ["anchor", "both"])
        assert match["text"] == "anchor both"
        assert db.lookup_by_anchors(conn, ["anchor", "both"], limit=1) == [match]
        assert db.lookup_by_anchors(conn, ["anchor"], limit=0) == []
        assert len(db.lookup_by_anchors(conn, ["anchor"], limit=3)) == 3
        assert len(db.lookup_by_anchors(conn, ["anchor"])) == 20
        assert [p["text"] for p in db.lookup_by_anchors(conn, ["%_"])] == ["100%_literal"]
