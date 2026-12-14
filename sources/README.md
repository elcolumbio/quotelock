# sources/

Committed snapshots only. `make corpus` reads **exclusively** from here (no network).

The default manifest contains the bundled GG snapshot. The examples under `tests/fixtures/` are synthetic.
`make refresh` downloads the [GG archive](https://www.gesetze-im-internet.de/gg/xml.zip) and validates the document identity and article coverage before replacing the snapshot. An unsuccessful refresh exits with an error and keeps the previous file. Review any changes before committing. Rebuild the database with `make corpus`.

Reference adapter: gesetze-im-internet.de (see `research/RECOMMENDATION.md`).
