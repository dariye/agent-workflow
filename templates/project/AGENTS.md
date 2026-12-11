# Agents in this repo

Read `product.md` before changing behaviour. It holds the rules this product keeps; `decisions.md` holds why.

## Changing a rule

- A change that breaks or adds a rule starts as an RFC in `rfcs/` (copy `rfcs/0000-template.md`). Name the rule (`§n`) it changes.
- **Three hands:** the agent that drafts an RFC does not accept it; the agent that accepts it does not build it; the agent that builds it does not review it. Mark your hand with a `Co-Authored-By:` trailer naming your model, plus `Run: <id>` on every commit.
- Accepting is its own commit. It touches only `rfcs/`, `product.md` and `decisions.md`, and records the reason. Amend with dated lines; never rewrite history in these files.
- Until an RFC is accepted, nobody builds it.

## Shipping a change

- Work in a worktree on a task branch. Hand-off files go in `.handoff/` (git-ignored): `brief.md`, `plan.md`, `build-notes.md`, `review.md`.
- The user approves the plan before any build and merges the PR. Only the lead pushes the task branch and opens a draft PR once review is clean for HEAD.
- Merge the base into a pushed branch. Never rewrite a pushed commit or force-push, and never ask another agent to.
- The reviewer comes from a different model family than the builder. They read the brief, the plan and the diff, then `build-notes.md` last, and verify its claims themselves.
- A finding left open records `settles: <issue, PR or the user's call>; lapses: <date or event>` and still counts as open.
- Never skip git hooks. If one fails, fix what it reports or stop and say so.

## Checks

Run before you say done: `<your test command>`. Paste the result, with the commit it ran on.
