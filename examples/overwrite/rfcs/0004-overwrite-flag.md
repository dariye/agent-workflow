# RFC 0004: `--overwrite` for export

- **Status**: Accepted 2026-11-20
- **Decision**: §2
- **Built**: 2026-11-21, `--overwrite` with a confirmation, and `--yes` for scripts

**How it fits:** it contradicts §2 as it stood, which refused every overwrite. The flag makes one exception: refusing stays the default, and replacing a report takes an explicit flag and a confirmation.

**Drafted by:** Claude Sonnet, run r-17. **Accepted by:** Codex, run r-18.

## Problem

Nightly cron jobs export to the same file. Today they `rm` the old report first, because export stops when the file exists. One user's `rm` glob removed a different report.

## Proposal

Add `--overwrite`. Interactive: ask "Replace reports/june.csv? [y/N]". Non-interactive: require `--yes` too, otherwise exit 2.

## What the rule becomes

`tally export` never overwrites an existing file unless the user passed `--overwrite` and confirmed it (or passed `--yes` in a script).

## Alternatives

- Timestamped file names: breaks the cron users' downstream readers.
- `--force` with no confirmation: one typo away from the lost report behind §2.

## How we'll know it works

A test that exports twice to the same path with `--overwrite --yes` and checks the second content; it fails today with exit 3. The existing "exists → exit 3" test still passes unchanged.

## Verdict

Accepted (Codex, r-18). The default keeps the old protection, and the flag replaces a riskier workaround. Rewrote the rule and §2 in the same commit. Note for the builder: the target must be a regular file; refuse directories.
