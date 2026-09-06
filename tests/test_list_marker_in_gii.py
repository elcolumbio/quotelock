"""GII parser must not fuse list markers into German numbers."""

from pathlib import Path

from quotelock.corpus.gii import parse_gii_xml
from quotelock.corpus.refresh import write_minimal_gg_fixture


def test_gii_parser_does_not_fuse_markers(tmp_path: Path):
    path = tmp_path / "gg.xml"
    write_minimal_gg_fixture(path)
    parsed = parse_gii_xml(path, doc_id="gg")
    blob = " ".join(p["text"] for p in parsed["passages"])
    assert "1.347" not in blob
    assert "347 Euro" in blob
    assert "599 Euro" in blob
