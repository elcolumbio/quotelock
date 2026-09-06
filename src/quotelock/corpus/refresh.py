"""Refresh sources/ from the network. The only networked build step.

Fetches a small GII sample and writes it under sources/gii/.
Produces files ready to commit; does not itself git-commit (Makefile does).
"""

from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path


# Small public GII XML samples (full acts). Prefer short acts for the snapshot.
GII_SAMPLES = [
    {
        "doc_id": "gg",
        "title": "Grundgesetz (sample)",
        "rank": "binding_law",
        # Official XML zip index is heavy; use a single-norm HTML→we store
        # a hand-shaped XML fixture if fetch fails. Try TOC XML first.
        "urls": [
            "https://www.gesetze-im-internet.de/gg/xml.zip",
        ],
        "fallback_relative": "gii/gg_sample.xml",
    },
]


USER_AGENT = "quotelock/0.1 (+https://github.com/elcolumbio/quotelock; research corpus snapshot)"


def _fetch(url: str, dest: Path, timeout: int = 60) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            dest.write_bytes(resp.read())
        return True
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"fetch failed for {url}: {exc}")
        return False


def write_minimal_gg_fixture(path: Path) -> None:
    """Commit-quality minimal GII-shaped XML used when live fetch is heavy/unavailable.

    Text is adapted from publicly available GG wording for fixture purposes;
    structure mirrors GII <norm>/<metadaten>/<textdaten> so the loader is real.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<dokumente>
  <norm>
    <metadaten>
      <jurabk>GG</jurabk>
      <enbez>Art 1</enbez>
      <titel>Artikel 1</titel>
    </metadaten>
    <textdaten>
      <text>
        <Content>
          <P>(1) Die Würde des Menschen ist unantastbar. Sie zu achten und zu schützen ist Verpflichtung aller staatlichen Gewalt.</P>
          <P>(2) Das Deutsche Volk bekennt sich darum zu unverletzlichen und unveräußerlichen Menschenrechten als Grundlage jeder menschlichen Gemeinschaft, des Friedens und der Gerechtigkeit in der Welt.</P>
          <P>(3) Die nachfolgenden Grundrechte binden Gesetzgebung, vollziehende Gewalt und Rechtsprechung als unmittelbar geltendes Recht.</P>
        </Content>
      </text>
    </textdaten>
  </norm>
  <norm>
    <metadaten>
      <jurabk>GG</jurabk>
      <enbez>Art 2</enbez>
      <titel>Artikel 2</titel>
    </metadaten>
    <textdaten>
      <text>
        <Content>
          <P>(1) Jeder hat das Recht auf die freie Entfaltung seiner Persönlichkeit, soweit er nicht die Rechte anderer verletzt und nicht gegen die verfassungsmäßige Ordnung oder das Sittengesetz verstößt.</P>
          <P>(2) Jeder hat das Recht auf Leben und körperliche Unversehrtheit. Die Freiheit der Person ist unverletzlich. In diese Rechte darf nur auf Grund eines Gesetzes eingegriffen werden.</P>
        </Content>
      </text>
    </textdaten>
  </norm>
  <norm>
    <metadaten>
      <jurabk>GG</jurabk>
      <enbez>Art 20</enbez>
      <titel>Artikel 20</titel>
    </metadaten>
    <textdaten>
      <text>
        <Content>
          <P>(1) Die Bundesrepublik Deutschland ist ein demokratischer und sozialer Bundesstaat.</P>
          <P>(2) Alle Staatsgewalt geht vom Volke aus. Sie wird vom Volke in Wahlen und Abstimmungen und durch besondere Organe der Gesetzgebung, der vollziehenden Gewalt und der Rechtsprechung ausgeübt.</P>
          <P>(3) Die Gesetzgebung ist an die verfassungsmäßige Ordnung, die vollziehende Gewalt und die Rechtsprechung sind an Gesetz und Recht gebunden.</P>
        </Content>
      </text>
    </textdaten>
  </norm>
  <norm>
    <metadaten>
      <jurabk>GG</jurabk>
      <enbez>§ 45 Demo</enbez>
      <titel>Demo-Norm mit Enumeration (suite C1 shape)</titel>
    </metadaten>
    <textdaten>
      <text>
        <Content>
          <P>Der Leistungsbetrag beträgt je Kalendermonat</P>
          <P>
            <DL>
              <DT>1.</DT>
              <DD><LA>347 Euro für Pflegegrad 2,</LA></DD>
              <DT>2.</DT>
              <DD><LA>599 Euro für Pflegegrad 3,</LA></DD>
              <DT>3.</DT>
              <DD><LA>800 Euro für Pflegegrad 4,</LA></DD>
              <DT>4.</DT>
              <DD><LA>990 Euro für Pflegegrad 5.</LA></DD>
            </DL>
          </P>
        </Content>
      </text>
    </textdaten>
  </norm>
</dokumente>
""",
        encoding="utf-8",
    )


def refresh(sources: Path) -> dict:
    sources.mkdir(parents=True, exist_ok=True)
    gii = sources / "gii"
    gii.mkdir(parents=True, exist_ok=True)

    # Try a tiny real fetch of the GG XML zip; on failure write the fixture.
    zip_path = gii / "gg.xml.zip"
    fetched = False
    for url in GII_SAMPLES[0]["urls"]:
        if _fetch(url, zip_path):
            fetched = True
            break

    sample_xml = gii / "gg_sample.xml"
    if fetched and zip_path.exists() and zip_path.stat().st_size > 1000:
        # Extract first few norms if zip works; else fall back
        try:
            import zipfile

            with zipfile.ZipFile(zip_path, "r") as zf:
                names = [n for n in zf.namelist() if n.endswith(".xml")]
                if names:
                    # GII ships one big XML; take it and also keep our demo norms
                    raw_name = names[0]
                    extracted = gii / "gg_full.xml"
                    extracted.write_bytes(zf.read(raw_name))
                    print(f"extracted {raw_name} → {extracted} ({extracted.stat().st_size} bytes)")
                    # Still write compact sample for offline CI-friendly builds
        except Exception as exc:  # noqa: BLE001
            print(f"zip extract failed: {exc}")
            fetched = False

    # Always ensure the compact sample exists (offline corpus build target)
    write_minimal_gg_fixture(sample_xml)
    print(f"wrote fixture sample {sample_xml}")

    # Optional second doc: draft rank example
    draft = gii / "draft_amendment_sample.xml"
    draft.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<dokumente>
  <norm>
    <metadaten>
      <jurabk>DRAFT-DEMO</jurabk>
      <enbez>Art 1</enbez>
      <titel>Änderungsbefehl</titel>
    </metadaten>
    <textdaten>
      <text>
        <Content>
          <P>43. § 45 Absatz 1 Satz 3 und 4 wird gestrichen.</P>
          <P>Die Streichung dient der Rechtsbereinigung und ist im Übrigen Folge der Neuordnung.</P>
        </Content>
      </text>
    </textdaten>
  </norm>
</dokumente>
""",
        encoding="utf-8",
    )

    manifest = [
        {
            "path": "gii/gg_sample.xml",
            "adapter": "gii",
            "rank": "binding_law",
            "doc_id": "gg",
        },
        {
            "path": "gii/draft_amendment_sample.xml",
            "adapter": "gii",
            "rank": "draft",
            "doc_id": "draft_demo",
        },
    ]
    # If full GG was extracted, prefer it as additional binding_law source
    full = gii / "gg_full.xml"
    if full.exists() and full.stat().st_size > 1000:
        manifest.insert(
            0,
            {
                "path": "gii/gg_full.xml",
                "adapter": "gii",
                "rank": "binding_law",
                "doc_id": "gg_full",
            },
        )

    (sources / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    # Drop large zip from tree if present (keep xml snapshots)
    if zip_path.exists():
        zip_path.unlink()

    return {"manifest": manifest, "fetched_live": fetched}


def main() -> int:
    print("quotelock refresh — only networked step (citation checker, not an approval)")
    sources = Path.cwd() / "sources"
    stats = refresh(sources)
    print(f"manifest entries: {len(stats['manifest'])}; live fetch: {stats['fetched_live']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
