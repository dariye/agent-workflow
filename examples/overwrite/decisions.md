# Decisions

_Outcomes only. Supersede an entry when its decision changes._

## D-001 — Plain files only
date: 2026-08-02
status: active
supports: product.md#1-reports-are-plain-files
chosen: export CSV and Markdown as plain files
reasoning: users diff reports in git.

## D-002 — Never overwrite
date: 2026-08-02
status: superseded by D-003
supports: product.md#2-export-never-loses-data
chosen: refuse to overwrite an existing report
reasoning: an early user lost a month's report by re-running export with the same name.

## D-003 — Allow overwrite behind a flag and a confirmation
date: 2026-11-20
status: active
supports: product.md#2-export-never-loses-data
chosen: keep the D-002 default and allow `--overwrite` with confirmation or `--yes` for scripts
reasoning: three users delete a nightly report before exporting and one already removed the wrong file. An explicit flag replaces that workaround.
accepted: Codex, run r-18 (RFC-0004 drafted by Claude Sonnet, run r-17)
