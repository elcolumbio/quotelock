"""C3 — Hyphen triad: soft break / real compound / suspended hyphen."""

CASES = [
    {
        "id": "c3-soft-break",
        "class": "C3",
        "title": "Soft hyphen break: join and drop hyphen",
        "fixture": {
            "kind": "hyphen_lines",
            "hyphen_case": "soft",
            "lines": ["Absiche-", "rung der Pflege"],
        },
        "assertions": [
            {
                "type": "contains",
                "value": "Absicherung",
                "reason": "soft break must rejoin without hyphen",
            },
            {
                "type": "not_contains",
                "value": "Absiche-rung",
                "reason": "hyphen must be dropped for soft break",
            },
        ],
    },
    {
        "id": "c3-compound",
        "class": "C3",
        "title": "Real compound: keep hyphen, no space",
        "fixture": {
            "kind": "hyphen_lines",
            "hyphen_case": "compound",
            "lines": ["Online-", "Kurse für Angehörige"],
        },
        "assertions": [
            {
                "type": "contains",
                "value": "Online-Kurse",
                "reason": "compound hyphen must be kept",
            },
            {
                "type": "not_contains",
                "value": "OnlineKurse",
                "reason": "must not glue without hyphen",
            },
            {
                "type": "not_contains",
                "value": "Online- Kurse",
                "reason": "must not insert space after compound hyphen",
            },
        ],
    },
    {
        "id": "c3-suspended",
        "class": "C3",
        "title": "Suspended hyphen: keep hyphen and space",
        "fixture": {
            "kind": "hyphen_lines",
            "hyphen_case": "suspended",
            "lines": ["An-", "und Zugehörige"],
        },
        "assertions": [
            {
                "type": "contains",
                "value": "An- und",
                "reason": "suspended hyphen keeps hyphen AND following space",
            },
            {
                "type": "not_contains",
                "value": "An-und",
                "reason": "must not glue suspended hyphen to und",
            },
            {
                "type": "not_contains",
                "value": "Anund",
                "reason": "must not drop hyphen entirely",
            },
        ],
    },
]
