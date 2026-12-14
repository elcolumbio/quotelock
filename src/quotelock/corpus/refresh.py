"""Refresh the bundled GG snapshot. Leave the reviewed manifest alone."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from quotelock.corpus.gii import parse_gii_xml

GG_URL = "https://www.gesetze-im-internet.de/gg/xml.zip"
GG_PATH = "gii/gg_full.xml"
USER_AGENT = "quotelock/0.1 (+https://github.com/elcolumbio/quotelock; research corpus snapshot)"


def _fetch(url: str, dest: Path, timeout: int = 60) -> bool:
    robots = urllib.robotparser.RobotFileParser()
    policy = urllib.request.Request(
        "https://www.gesetze-im-internet.de/robots.txt", headers={"User-Agent": USER_AGENT}
    )
    try:
        with urllib.request.urlopen(policy, timeout=timeout) as response:
            robots.parse(response.read().decode("utf-8-sig").splitlines())
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
    else:
        if not robots.can_fetch(USER_AGENT, url):
            raise PermissionError("robots.txt disallows the GG archive")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        dest.write_bytes(response.read())
    return True


def refresh(sources: Path) -> dict:
    manifest = json.loads((sources / "manifest.json").read_text(encoding="utf-8"))
    entries = [doc for doc in manifest if doc["path"] == GG_PATH]
    if len(entries) != 1 or entries[0].get("rank") != "binding_law":
        raise ValueError("Expected one explicitly ranked GG snapshot in manifest.json")
    target = sources / GG_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        archive_path = Path(tmp) / "download.zip"
        candidate = Path(tmp) / target.name
        if not _fetch(GG_URL, archive_path):
            raise OSError("GG download failed")
        with zipfile.ZipFile(archive_path) as archive:
            members = [m for m in archive.infolist() if m.filename.lower().endswith(".xml")]
            if len(members) != 1:
                raise ValueError("Expected a single XML document in the GG archive")
            candidate.write_bytes(archive.read(members[0]))

        # A valid ZIP can still contain the wrong act or an incomplete export.
        root = ET.parse(candidate).getroot()
        if root.get("doknr") != "BJNR000010949":
            raise ValueError("Unexpected GG document identifier")
        parsed = parse_gii_xml(candidate, rank_code=entries[0]["rank"], doc_id="gg_full")
        coordinates = {p["coordinate"] for p in parsed["passages"]}
        if len(coordinates) < 140 or not {"gg_full:Art 1", "gg_full:Art 146"} <= coordinates:
            raise ValueError("Incomplete GG snapshot")
        candidate.replace(target)
    return {"manifest": manifest, "fetched_live": True}


def main() -> int:
    try:
        stats = refresh(Path.cwd() / "sources")
    except (OSError, ValueError, KeyError, ET.ParseError, zipfile.BadZipFile) as exc:
        print(f"Refresh failed. Previous snapshot retained. {exc}", file=sys.stderr)
        return 2
    print(f"Refreshed GG. Manifest entries: {len(stats['manifest'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
