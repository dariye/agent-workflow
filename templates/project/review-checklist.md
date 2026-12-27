# Review checklist

Read `brief.md`, `plan.md`, the repo rules and the diff. Read `build-notes.md` last and verify its claims independently.

- [ ] Does the diff do what the plan says, and nothing the plan doesn't?
- [ ] Is every rule and decision (`§N`) the change touches either kept or changed by an accepted RFC?
- [ ] Is there a test that fails without the change? Was it shown failing?
- [ ] Were any existing tests loosened or re-pinned to make them pass?
- [ ] Did the required checks run on HEAD?
- [ ] Every finding left open has a settles/lapses line and is still counted.
- [ ] Public interfaces, data, migrations, auth, secrets: changed on purpose?
- [ ] Hands: builder and reviewer are different model families; the RFC's accepter didn't build it.

Write findings to `.handoff/review.md` with `file:line`, severity (blocker, should-fix, nit) and why.
