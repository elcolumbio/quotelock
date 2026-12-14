"""All corruption suite cases. One case per known class (and table subtypes)."""

from __future__ import annotations

from suite.cases import c1_list_marker
from suite.cases import c2_length_threshold
from suite.cases import c3_hyphen_triad
from suite.cases import c4_tables
from suite.cases import c5_columns


def all_cases():
    cases = []
    cases.extend(c1_list_marker.CASES)
    cases.extend(c2_length_threshold.CASES)
    cases.extend(c3_hyphen_triad.CASES)
    cases.extend(c4_tables.CASES)
    cases.extend(c5_columns.CASES)
    return cases
