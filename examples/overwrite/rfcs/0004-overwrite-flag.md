---
id: RFC-0004
title: Overwrite flag for export
status: accepted
classification: contradicts
touches: [product.md#2-export-never-loses-data, D-002]
supersedes: [D-002]
adds: [D-003]
date: 2026-11-20
---

# RFC-0004: `--overwrite` for export

- **Changes rule:** §2
- **Drafted by:** Claude Sonnet, run r-17
- **Accepted by:** Codex, run r-18

## Classification

The flag creates an exception to the absolute overwrite ban in §2 and D-002. D-003 keeps the ban as the default and requires explicit opt-in and confirmation before replacing a report.

## Problem

Nightly cron jobs export to the same file. Today they `rm` the old report first, because §2 makes export stop when the file exists. One user's `rm` glob removed a different report.

## Proposal

Add `--overwrite`. Interactive: ask "Replace reports/june.csv? [y/N]". Non-interactive: require `--yes` too, otherwise exit 2.

## What the rule becomes

§2: export never overwrites an existing file unless the user passed `--overwrite` and confirmed it (or passed `--yes` in a script).

## Alternatives

- Timestamped file names: breaks the cron users' downstream readers.
- `--force` with no confirmation: one typo away from D-002's lost report.

## How we'll know it works

A test that exports twice to the same path with `--overwrite --yes` and checks the second content; it fails today with exit 3. The existing "exists → exit 3" test still passes unchanged.

## Verdict

Accepted (Codex, r-18). The default keeps D-002's protection; the flag replaces a riskier workaround. Amended §2 and recorded D-003 in the same commit. Note for the builder: the target must be a regular file; refuse directories.
