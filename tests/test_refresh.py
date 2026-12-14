"""Use the checked-in snapshot, no network and no live DB."""
import json
import shutil
import zipfile
from pathlib import Path

import pytest

from quotelock import cli
from quotelock.corpus import refresh
from quotelock.corpus.gii import parse_gii_xml

SOURCES = Path(__file__).resolve().parents[1] / "sources"
GG = "gii/gg_full.xml"


def test_committed_manifest_contains_real_snapshot_only():
    manifest = json.loads((SOURCES / "manifest.json").read_text())
    assert [doc["path"] for doc in manifest] == [GG]
    assert not list(SOURCES.rglob("*sample*.xml"))
    with pytest.raises(TypeError):
        parse_gii_xml(SOURCES / GG)
    snapshot = parse_gii_xml(SOURCES / GG, rank_code="binding_law")
    links = {p["coordinate"]: p["link"] for p in snapshot["passages"]}
    assert links["gg_full:Art 1"] == "https://www.gesetze-im-internet.de/gg/art_1.html"
    assert links["gg_full:Art 12a"].endswith("/art_12a.html")
    assert len(links) == len(snapshot["passages"])


def test_refresh_validates_snapshot_before_replacing(tmp_path, monkeypatch):
    dest = tmp_path / "sources"
    shutil.copytree(SOURCES, dest)
    (dest / GG).write_text("previous")

    def fetch(url, path):
        with zipfile.ZipFile(path, "w") as archive:
            archive.write(SOURCES / GG, "BJNR000010949.xml")
        return True

    monkeypatch.setattr(refresh, "_fetch", fetch)
    stats = refresh.refresh(dest)
    assert stats["fetched_live"]
    assert [doc["path"] for doc in stats["manifest"]] == [GG]
    assert (dest / GG).read_bytes() == (SOURCES / GG).read_bytes()
    assert not list(dest.rglob("*sample*.xml"))


@pytest.mark.parametrize("response", ["offline", "broken", "empty", "demo", "truncated"])
def test_failed_refresh_leaves_snapshot_untouched(response, tmp_path, monkeypatch):
    dest = tmp_path / "sources"
    shutil.copytree(SOURCES, dest)

    def fetch(url, path):
        if response == "offline":
            return False
        if response == "broken":
            path.write_bytes(b"not an archive")
            return True
        with zipfile.ZipFile(path, "w") as archive:
            if response == "demo":
                archive.write(Path(__file__).parent / "fixtures/gg_sample.xml", "gg.xml")
            if response == "truncated":
                archive.writestr("gg.xml", (SOURCES / GG).read_bytes()[:3000])
        return True

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(refresh, "_fetch", fetch)
    assert cli.main(["refresh"]) != 0
    for name in (GG, "manifest.json"):
        assert (dest / name).read_bytes() == (SOURCES / name).read_bytes()
    assert not list(dest.rglob("*sample*.xml"))


def test_cli_rejects_empty_store(tmp_path):
    store = tmp_path / "bad.db"
    store.touch()
    claim = tmp_path / "claim"
    claim.write_text("Test.")
    assert cli.main(["check", "--db", str(store), str(claim)]) == 2
    assert store.stat().st_size == 0


def test_fetch_checks_robots_before_requesting_archive(tmp_path, monkeypatch):
    from io import BytesIO

    requests = []

    def blocked(request, timeout):
        requests.append(request.full_url)
        return BytesIO(b"User-agent: *\nDisallow: /gg/\n")

    monkeypatch.setattr(refresh.urllib.request, "urlopen", blocked)
    with pytest.raises(PermissionError):
        refresh._fetch(refresh.GG_URL, tmp_path / "archive.zip")
    assert requests == ["https://www.gesetze-im-internet.de/robots.txt"]
    assert not (tmp_path / "archive.zip").exists()
