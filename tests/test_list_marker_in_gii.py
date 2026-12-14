"""GII parser must not fuse list markers into German numbers."""

from pathlib import Path
from shutil import copyfile

from quotelock.corpus.gii import parse_gii_xml

SAMPLE = Path(__file__).parent / "fixtures" / "gg_sample.xml"


def test_gii_parser_does_not_fuse_markers(tmp_path: Path):
    path = tmp_path / "gg.xml"
    copyfile(SAMPLE, path)
    parsed = parse_gii_xml(path, rank_code="binding_law", doc_id="gg")
    blob = " ".join(p["text"] for p in parsed["passages"])
    assert "1.347" not in blob
    assert "347 Euro" in blob
    assert "599 Euro" in blob
