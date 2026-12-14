"""Inserted paragraph must not shift findings — coordinate + fingerprint."""

from pathlib import Path

from quotelock.corpus import db
from quotelock.corpus.gii import parse_gii_xml
from quotelock.check.findings import reload_finding


def _write_xml(path: Path, extra_norm: str = "") -> None:
    path.write_text(
        f"""<?xml version="1.0" encoding="UTF-8"?>
<dokumente>
  <norm>
    <metadaten><jurabk>T</jurabk><enbez>Art 1</enbez></metadaten>
    <textdaten><text><Content>
      <P>Alpha passage one remains stable.</P>
    </Content></text></textdaten>
  </norm>
  {extra_norm}
  <norm>
    <metadaten><jurabk>T</jurabk><enbez>Art 2</enbez></metadaten>
    <textdaten><text><Content>
      <P>Beta passage two about freedom.</P>
    </Content></text></textdaten>
  </norm>
</dokumente>
""",
        encoding="utf-8",
    )


def test_insert_paragraph_preserves_coordinate_fingerprint(tmp_path: Path):
    xml1 = tmp_path / "v1.xml"
    _write_xml(xml1)
    parsed1 = parse_gii_xml(xml1, rank_code="binding_law", doc_id="t")
    db_path = tmp_path / "c.db"
    conn = db.connect(db_path)
    db.upsert_document(conn, parsed1["document"])
    for p in parsed1["passages"]:
        db.upsert_passage(conn, p)
    conn.commit()

    art2 = [p for p in parsed1["passages"] if "Art 2" in p["coordinate"]][0]
    finding = {
        "sentence": "Beta passage two about freedom.",
        "outcome": "passage_confirmed",
        "quotation": {
            "coordinate": art2["coordinate"],
            "text": art2["text"],
            "text_fingerprint": art2["text_fingerprint"],
            "link": art2["link"],
        },
    }

    # Insert a new norm between Art 1 and Art 2 (ordering shift)
    xml2 = tmp_path / "v2.xml"
    inserted = """
  <norm>
    <metadaten><jurabk>T</jurabk><enbez>Art 1a</enbez></metadaten>
    <textdaten><text><Content>
      <P>Inserted paragraph that would shift row ids.</P>
    </Content></text></textdaten>
  </norm>
"""
    _write_xml(xml2, extra_norm=inserted)
    parsed2 = parse_gii_xml(xml2, rank_code="binding_law", doc_id="t")
    # rebuild passages
    conn.execute("DELETE FROM passages")
    db.upsert_document(conn, parsed2["document"])
    for p in parsed2["passages"]:
        db.upsert_passage(conn, p)
    conn.commit()

    reloaded = reload_finding(conn, finding)
    assert reloaded is not None
    assert reloaded["status"] == "ok"
    assert reloaded["quotation"]["coordinate"] == art2["coordinate"]
    assert reloaded["quotation"]["text_fingerprint"] == art2["text_fingerprint"]
    assert "Beta passage two" in reloaded["quotation"]["text"]
    conn.close()


def test_changed_text_marks_recheck(tmp_path: Path):
    xml1 = tmp_path / "v1.xml"
    _write_xml(xml1)
    parsed1 = parse_gii_xml(xml1, rank_code="binding_law", doc_id="t")
    db_path = tmp_path / "c.db"
    conn = db.connect(db_path)
    db.upsert_document(conn, parsed1["document"])
    for p in parsed1["passages"]:
        db.upsert_passage(conn, p)
    conn.commit()
    art1 = [p for p in parsed1["passages"] if "Art 1" in p["coordinate"]][0]
    finding = {
        "sentence": "Alpha",
        "outcome": "passage_confirmed",
        "quotation": {
            "coordinate": art1["coordinate"],
            "text": art1["text"],
            "text_fingerprint": art1["text_fingerprint"],
            "link": art1["link"],
        },
    }

    # Change Art 1 text but keep coordinate
    xml2 = tmp_path / "v2.xml"
    xml2.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<dokumente>
  <norm>
    <metadaten><jurabk>T</jurabk><enbez>Art 1</enbez></metadaten>
    <textdaten><text><Content>
      <P>Alpha passage one was AMENDED substantially.</P>
    </Content></text></textdaten>
  </norm>
</dokumente>
""",
        encoding="utf-8",
    )
    parsed2 = parse_gii_xml(xml2, rank_code="binding_law", doc_id="t")
    conn.execute("DELETE FROM passages")
    for p in parsed2["passages"]:
        db.upsert_passage(conn, p)
    conn.commit()

    reloaded = reload_finding(conn, finding)
    assert reloaded is not None
    assert reloaded["status"] == "recheck"
    conn.close()
