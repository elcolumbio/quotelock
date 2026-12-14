"""Gesetze-im-Internet (GII) XML adapter.

Parses committed snapshots under sources/gii/. Does not touch the network.
Separators belong in the parse: structural <DT>/<num> markers are never
fused into following prose (see suite C1).
"""

from __future__ import annotations

import hashlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Iterator

from quotelock.corpus.db import text_fingerprint
from quotelock.ranks import require_rank


GII_BASE = "https://www.gesetze-im-internet.de"


def _local(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[-1]
    return tag


def _text_of(el: ET.Element, *, skip_structural: bool = True) -> str:
    """Collect prose; structural enumeration markers stay out of the stream."""
    parts: list[str] = []

    def walk(node: ET.Element) -> None:
        tag = _local(node.tag)
        if skip_structural and tag in {"DT", "num", "Number", "marker"}:
            # emit marker with trailing boundary, never fuse
            marker = (node.text or "").strip()
            if marker:
                parts.append(marker)
            if node.tail and node.tail.strip():
                parts.append(node.tail.strip())
            return
        if node.text and node.text.strip():
            parts.append(node.text.strip())
        for child in node:
            walk(child)
            if child.tail and child.tail.strip():
                parts.append(child.tail.strip())

    walk(el)
    # join with spaces — "1." + "347 Euro" → "1. 347 Euro"
    return re.sub(r"\s+", " ", " ".join(parts)).strip()


def parse_gii_xml(
    path: Path,
    *,
    rank_code: str,
    doc_id: str | None = None,
) -> dict[str, Any]:
    """Parse one GII-style XML file into a document + passages."""
    rank = require_rank(rank_code)
    raw = path.read_bytes()
    root = ET.fromstring(raw)

    # GII XML uses various shapes; support a minimal subset + our fixtures
    title = _find_title(root, path)
    stand = _find_stand(root)
    slug = doc_id or path.stem.lower().replace(" ", "_")
    jurabk = _find_text(root, {"jurabk", "Jurabk", "abbr"}) or slug

    passages: list[dict[str, Any]] = []
    for coord, text, section_slug in _iter_sections(root, jurabk):
        if not text.strip():
            continue
        # namespace coordinate by doc_id so multiple snapshots of the same act do not collide
        coord = f"{slug}:{coord.split(':', 1)[-1]}"
        link = f"{GII_BASE}/{jurabk.lower()}/"
        if section_slug:
            link += f"{section_slug}.html"
        passages.append(
            {
                "coordinate": coord,
                "doc_id": slug,
                "text": text,
                "text_fingerprint": text_fingerprint(text),
                "link": link,
            }
        )

    # If no section structure, treat whole body as one passage
    if not passages:
        body = _text_of(root)
        if body:
            passages.append(
                {
                    "coordinate": f"{slug}:body",
                    "doc_id": slug,
                    "text": body,
                    "text_fingerprint": text_fingerprint(body),
                    "link": f"{GII_BASE}/{jurabk.lower()}/",
                }
            )

    fp = hashlib.sha256(raw).hexdigest()[:16]
    return {
        "document": {
            "doc_id": slug,
            "title": title,
            "source_path": str(path),
            "source_url": f"{GII_BASE}/{jurabk.lower()}/",
            "stand": stand,
            "rank_code": rank.code,
            "rank_label": rank.label,
            "rank_numeric": rank.numeric,
            "rank_binds": rank.binds,
            "fingerprint": fp,
        },
        "passages": passages,
    }


def _find_title(root: ET.Element, path: Path) -> str:
    for cand in ("title", "Title", "langue", "Langue", "amtabk"):
        t = _find_text(root, {cand})
        if t:
            return t
    return path.stem


def _find_stand(root: ET.Element) -> str | None:
    return _find_text(root, {"stand", "Stand", "standangabe", "date"})


def _find_text(root: ET.Element, names: set[str]) -> str | None:
    for el in root.iter():
        if _local(el.tag) in names and (el.text or "").strip():
            return el.text.strip()
    return None


def _iter_sections(
    root: ET.Element, jurabk: str
) -> Iterator[tuple[str, str, str]]:
    """Yield (coordinate, text, section_slug) for recognisable section nodes."""
    section_tags = {"norm", "section", "§", "para", "article", "Passage", "passage"}
    for el in root.iter():
        tag = _local(el.tag)
        if tag.lower() not in {t.lower() for t in section_tags} and tag not in {
            "norm",
            "section",
        }:
            # also match enorme/norm from GII
            if tag not in {"norm", "Norm"}:
                continue
        # GII <norm> has <metadaten>/<jurabk> and <textdaten>
        meta_enbez = None
        for child in el:
            ct = _local(child.tag).lower()
            if ct == "metadaten":
                for m in child:
                    if _local(m.tag).lower() in {"enbez", "enbez"}:
                        meta_enbez = (m.text or "").strip()
                    if _local(m.tag).lower() == "enbez":
                        meta_enbez = (m.text or "").strip()
        enbez = meta_enbez or el.attrib.get("id") or el.attrib.get("name")
        textdaten = None
        for child in el:
            if _local(child.tag).lower() == "textdaten":
                textdaten = child
                break
        if textdaten is not None:
            text = _extract_gii_text(textdaten)
        else:
            text = _text_of(el)

        if not enbez:
            continue
        # build stable coordinate
        coord = f"{jurabk}:{enbez}"
        slug = _section_slug(enbez)
        if text.strip():
            yield coord, text, slug


def _extract_gii_text(textdaten: ET.Element) -> str:
    """Extract text from GII textdaten/text/Content, keeping list boundaries."""
    content = None
    for el in textdaten.iter():
        if _local(el.tag) == "Content":
            content = el
            break
    if content is None:
        return _text_of(textdaten)

    parts: list[str] = []
    for child in content:
        tag = _local(child.tag)
        if tag in {"P", "p"}:
            parts.append(_paragraph_with_list_boundaries(child))
        elif tag in {"table", "Table"}:
            parts.append(_text_of(child))
        else:
            parts.append(_text_of(child))
    return re.sub(r"\s+", " ", " ".join(p for p in parts if p)).strip()


def _paragraph_with_list_boundaries(p: ET.Element) -> str:
    """Walk a paragraph; DL/DT/DD get spaces between marker and body."""
    chunks: list[str] = []
    if p.text and p.text.strip():
        chunks.append(p.text.strip())
    for child in p:
        tag = _local(child.tag)
        if tag == "DL":
            for item in child:
                it = _local(item.tag)
                if it == "DT":
                    m = (item.text or "").strip()
                    if m:
                        chunks.append(m)
                elif it == "DD":
                    chunks.append(_text_of(item, skip_structural=True))
                else:
                    chunks.append(_text_of(item))
        elif tag in {"DT", "num"}:
            m = (child.text or "").strip()
            if m:
                chunks.append(m)
        else:
            chunks.append(_text_of(child))
        if child.tail and child.tail.strip():
            chunks.append(child.tail.strip())
    return " ".join(c for c in chunks if c)


def _section_slug(enbez: str) -> str:
    """Articles use art_N. Fall back to the act index for unknown headings."""
    article = re.fullmatch(r"Art[.]?\s*(\d+[a-z]?)", enbez)
    if article:
        return f"art_{article[1]}"
    section = re.fullmatch(r"§\s*(\d+[a-z]?)", enbez)
    return f"__{section[1]}" if section else ""
