"""C5 — Multi-column reading-order interleave."""

CASES = [
    {
        "id": "c5-two-column-body",
        "class": "C5",
        "title": "Two-column body must not interleave lines across corridors",
        "fixture": {
            "kind": "columns",
            "items": [
                # left column (x=10)
                {"x": 10, "y": 10, "text": "Der Versicherte"},
                {"x": 10, "y": 20, "text": "erhält Leistungen"},
                {"x": 10, "y": 30, "text": "nach Absatz 1."},
                # right column (x=200)
                {"x": 200, "y": 10, "text": "Die Kasse prüft"},
                {"x": 200, "y": 20, "text": "den Antrag binnen"},
                {"x": 200, "y": 30, "text": "drei Wochen."},
            ],
        },
        "assertions": [
            {
                "type": "contains",
                "value": "Der Versicherte erhält Leistungen nach Absatz 1.",
                "reason": "left column must read as contiguous prose",
            },
            {
                "type": "contains",
                "value": "Die Kasse prüft den Antrag binnen drei Wochen.",
                "reason": "right column must read as contiguous prose",
            },
            {
                "type": "not_contains",
                "value": "Der Versicherte Die Kasse prüft erhält Leistungen",
                "reason": "y-order interleave across columns",
            },
        ],
    },
]
