"""C1 — List-marker fusion into German numbers.

<source><DT>1.</DT><DD><LA>347 Euro …</LA></DD></source>
Naive join → "1.347 Euro" (plausible DE thousands separator).
Correct → marker stays out of the number: must NOT contain "1.347".
"""

CASES = [
    {
        "id": "c1-list-marker-fusion-de",
        "class": "C1",
        "title": "List marker must not fuse into German number",
        "fixture": {
            "kind": "xml_list",
            "join_empty": True,
            "source_xml": (
                "<entry>"
                "<DT>1.</DT>"
                "<DD><LA>347 Euro je Kalendermonat für Pflegegrad 2</LA></DD>"
                "</entry>"
            ),
            "locale": "de-DE",
        },
        "assertions": [
            {
                "type": "not_contains",
                "value": "1.347",
                "reason": "marker fused into thousands-looking number",
            },
            {
                "type": "not_contains",
                "value": "1.347 Euro",
                "reason": "full fused false quote",
            },
            {
                "type": "contains",
                "value": "347 Euro",
                "reason": "true amount must survive",
            },
        ],
    },
    {
        "id": "c1-list-marker-fusion-multi",
        "class": "C1",
        "title": "Multiple markers must not fuse (2. + 599)",
        "fixture": {
            "kind": "xml_list",
            "join_empty": True,
            "source_xml": (
                "<list>"
                "<item><num>2.</num><LA>599 Euro für Pflegegrad 3</LA></item>"
                "</list>"
            ),
            "locale": "de-DE",
        },
        "assertions": [
            {
                "type": "not_contains",
                "value": "2.599",
                "reason": "marker fused into false thousands figure",
            },
            {
                "type": "contains",
                "value": "599 Euro",
                "reason": "true amount must survive",
            },
        ],
    },
]
