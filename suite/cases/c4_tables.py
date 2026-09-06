"""C4 — Table fluent falsifications (four subtypes)."""

CASES = [
    {
        "id": "c4-wrong-columns",
        "class": "C4",
        "title": "Wrong column edges must not migrate tokens",
        "fixture": {
            "kind": "table",
            "subtype": "wrong_columns",
            "rows": [
                ("Pflegegrad 2", "347 Euro"),
                ("Pflegegrad 3", "599 Euro"),
            ],
        },
        "assertions": [
            {
                "type": "row_cells_equal",
                "index": 0,
                "value": ["Pflegegrad 2", "347 Euro"],
                "reason": "left cell must keep its last token",
            },
            {
                "type": "not_contains",
                "value": "2 347 Euro",
                "reason": "migrated '2' into amount column",
            },
            {
                "type": "contains",
                "value": "347 Euro",
                "reason": "true amount string must appear",
            },
        ],
    },
    {
        "id": "c4-header-delete-rows",
        "class": "C4",
        "title": "Header-width heuristic must not delete data rows",
        "fixture": {
            "kind": "table",
            "subtype": "header_delete",
            "header_width": 38,
            "positioned_rows": [
                {
                    "y": 10,
                    "cells": ["Grad", "Betrag monatl."],
                    "is_header": True,
                },
                # this data row happens to be exactly header_width chars when joined
                {
                    "y": 20,
                    "cells": ["Pflegegrad 2", "347 Euro im Kalendermonat"],
                    "is_header": False,
                },
                {
                    "y": 30,
                    "cells": ["Pflegegrad 3", "599 Euro"],
                    "is_header": False,
                },
                {
                    "y": 40,
                    "cells": ["Pflegegrad 4", "800 Euro"],
                    "is_header": False,
                },
                {
                    "y": 50,
                    "cells": ["Pflegegrad 5", "990 Euro"],
                    "is_header": False,
                },
            ],
            # gold: 4 data rows (header excluded by flag, not width)
            "expected_data_rows": 4,
        },
        "assertions": [
            {
                "type": "row_count_gte",
                "value": 4,
                "reason": "all data rows must survive; width heuristic deletes one",
            },
            {
                "type": "contains",
                "value": "347 Euro",
                "reason": "width-matched data row must not be dropped",
            },
        ],
    },
    {
        "id": "c4-author-merge",
        "class": "C4",
        "title": "Sequential column emit must not merge two authors",
        "fixture": {
            "kind": "table",
            "subtype": "author_merge",
            "author_rows": [
                ("Anna Schmidt", "Berlin Institute"),
                ("Bernd Müller", "Cologne Clinic"),
            ],
        },
        "assertions": [
            {
                "type": "not_contains",
                "value": "Anna Schmidt Bernd Müller Berlin Institute Cologne Clinic",
                "reason": "sequential column dump merges authors into nobody's paragraph",
            },
            {
                "type": "contains",
                "value": "Anna Schmidt",
                "reason": "first author must remain attributable",
            },
            {
                "type": "row_count_gte",
                "value": 2,
                "reason": "each author-affiliation pair is its own row",
            },
        ],
    },
    {
        "id": "c4-space-join-compound",
        "class": "C4",
        "title": "Compound cell must not gain space after hyphen",
        "fixture": {
            "kind": "table",
            "subtype": "space_join_compound",
            "cell_lines": ["Online-", "Pflegekurs"],
        },
        "assertions": [
            {
                "type": "contains",
                "value": "Online-Pflegekurs",
                "reason": "compound must rejoin without space",
            },
            {
                "type": "not_contains",
                "value": "Online- Pflegekurs",
                "reason": "space after hyphen makes term unfindable",
            },
        ],
    },
]
