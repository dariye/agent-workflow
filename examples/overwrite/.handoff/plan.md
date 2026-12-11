Plan review: full (changes a public CLI interface)

# Plan: `--overwrite`

## Approach

Add the flag in `src/cli.ts`, pass `{ overwrite, yes }` to `exportReport`. In `assertTargetFree`, when the target exists and `overwrite` is set: refuse non-regular files (exit 2), then `confirm()` unless `yes`; declined → exit 3 as today.

## Steps

1. Test first: export twice with `--overwrite --yes`, expect second content. Show it failing on main.
2. Tests: no TTY without `--yes` → exit 2; target is a directory → exit 2; declined prompt → exit 3, file unchanged.
3. Implement in `src/export.ts` and `src/cli.ts`. Help text.
4. Cite §2 in the export test names so readers can find the rule.

## Risks and open questions

- Write to a temp file and rename, so a failed write doesn't leave half a report (would violate §2's spirit). Added per plan review.
