# Brief: implement RFC 0004 (`--overwrite`)

## Goal

`tally export --overwrite` replaces an existing report after confirmation, per §2 and RFC 0004.

## Evidence

- Rule: the export rule in `product.md`, and §2 in `decisions.md`, both rewritten on 2026-11-20.
- Export entry point: `src/export.ts:41` (`assertTargetFree` throws `TargetExists`, mapped to exit 3 at `src/cli.ts:88`).
- Prompts already exist for `tally prune`: `src/prompt.ts:12` (`confirm()`, returns false when stdin is not a TTY).

## Constraints

- Without `--overwrite`, behavior and exit codes stay exactly as they are (§2, and the exit codes rule in `product.md`).
- `--overwrite` without a TTY and without `--yes`: exit 2.
- Target must be a regular file (RFC verdict).

## Done when

`tests/export.test.ts` has a test that fails on main and passes on the branch; `npm test` green; `tally export --help` lists the flag.
