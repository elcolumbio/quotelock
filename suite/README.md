# quotelock corruption suite

Public fidelity fixtures: does extracted text still **say what the document said**?

Not layout quality. Not “did some text come out”. Every case asserts a **specific** corruption class.

| ID | Class |
| --- | --- |
| C1 | List-marker fusion into German numbers |
| C2 | Length threshold deleting short amending clauses |
| C3 | Hyphen triad (soft / compound / suspended) |
| C4 | Table fluent falsifications (4 subtypes) |
| C5 | Multi-column reading-order interleave |

```bash
make check-extraction-naive   # naive must fail every case
make check-extraction         # correct must pass every case
uv run python -m quotelock check-extraction correct
```

Rule: a corpus that promises verbatim may not improve its source.
