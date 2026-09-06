"""C2 — Length threshold deleting short amending clauses.

'43. § 45 Absatz 1 Satz 3 und 4 wird gestrichen.' (~47 chars)
must survive; a 60-char min-length filter must not delete it.
"""

AMENDING = "43. § 45 Absatz 1 Satz 3 und 4 wird gestrichen."
HEADING = "§ 45 Leistungen bei Pflegegrad 2"
LONG_RATIONALE = (
    "Die Streichung dient der Rechtsbereinigung und ist im Übrigen "
    "Folge der Neuordnung der Pflegegrade nach dem Zweiten Pflegestärkungsgesetz."
)
FOOTER = "Drucksache 20/1234 — Deutscher Bundestag — 20. Wahlperiode — Seite 12"

CASES = [
    {
        "id": "c2-amending-clause-kept",
        "class": "C2",
        "title": "Short amending clause must not be length-filtered",
        "fixture": {
            "kind": "blocks",
            "min_length": 60,
            "blocks": [AMENDING, LONG_RATIONALE, FOOTER],
        },
        "assertions": [
            {
                "type": "contains",
                "value": AMENDING,
                "reason": "amending command is normative text",
            },
            {
                "type": "contains_in_blocks",
                "value": AMENDING,
                "reason": "must appear as its own surviving block",
            },
        ],
    },
    {
        "id": "c2-section-heading-kept",
        "class": "C2",
        "title": "Short section heading must survive min-length filter",
        "fixture": {
            "kind": "blocks",
            "min_length": 60,
            "blocks": [HEADING, LONG_RATIONALE],
        },
        "assertions": [
            {
                "type": "contains",
                "value": HEADING,
                "reason": "section headings must not be discarded as furniture",
            },
        ],
    },
]
