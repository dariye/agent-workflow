# Decisions

_Outcomes only. When a decision changes, its entry is rewritten. Git keeps the old text._

## 1. Report format: **plain files, CSV or Markdown**

Decided 2026-08-02. Users diff reports in git.
**Refused:** a database or a server.

## 2. Export never loses data: **overwrite only behind a flag and a confirmation**

Decided 2026-11-20. This replaces the choice of 2026-08-02 to refuse every overwrite, made after an early user lost a month's report by re-running export with the same name. Refusing is still the default. Three users now delete a nightly report before exporting, and one already removed the wrong file. An explicit flag replaces that workaround, and scripts pass `--yes`.
**Refused:** timestamped file names, and `--force` with no confirmation.
Accepted by Codex, run r-18 (RFC 0004, drafted by Claude Sonnet, run r-17).
