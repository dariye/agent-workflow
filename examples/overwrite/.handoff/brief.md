# Brief: implement RFC-0004 (`--overwrite`)

## Goal

`tally export --overwrite` replaces an existing report after confirmation, per amended §2.

## Evidence

- Rule: `product.md` §2 (amended 2026-11-20), D-003 in `decisions.md`.
- Export entry point: `src/export.ts:41` (`assertTargetFree` throws `TargetExists`, mapped to exit 3 at `src/cli.ts:88`).
- Prompts already exist for `tally prune`: `src/prompt.ts:12` (`confirm()`, returns false when stdin is not a TTY).

## Constraints

- Without `--overwrite`, behaviour and exit codes stay exactly as they are (§2, §3).
- `--overwrite` without a TTY and without `--yes`: exit 2.
- Target must be a regular file (RFC verdict).

## Done when

`tests/export.test.ts` has a test that fails on main and passes on the branch; `npm test` green; `tally export --help` lists the flag.
