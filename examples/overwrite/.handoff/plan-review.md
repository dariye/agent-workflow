Verdict: revise

# Plan review (Codex)

1. **medium** `src/export.ts:41` Overwriting in place loses the old report if the write fails half-way. That breaks "never loses data" (§2 title). Write to `<target>.tmp` and rename. → taken into plan.md.
2. **low** `tests/export.test.ts:112` Test names should cite §2 so a later reader finds the rule. → taken into plan.md.
3. Checked: `confirm()` really returns false without a TTY (`src/prompt.ts:15`). Claim holds.
