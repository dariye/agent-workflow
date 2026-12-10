# Decisions

## D1 Plain files only (2026-08-02)

- **Rule:** §1
- **Because:** users diff reports in git.

## D2 Never overwrite (2026-08-02)

- **Rule:** §2
- **Because:** an early user lost a month's report by re-running export with the same name.

## D3 Allow overwrite, behind a flag and a confirmation (2026-11-20)

- **Rule:** §2 amended
- **Decided:** keep "never overwrite" as the default; allow `--overwrite` with an interactive confirmation, or `--yes` for scripts.
- **Because:** three users run export nightly from cron into the same file and delete it first with `rm`, which has already removed the wrong file once. A flag is safer than the workaround. D2's reason still holds for the default.
- **Accepted by:** Codex, run r-18 (RFC drafted by Claude Sonnet, run r-17)
