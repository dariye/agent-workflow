# Lead flow

This reference explains how the Paseo plugin sets agent roles and adds workflow instructions.

## Roles and stages

Lead-flow sets `PASEO_FLOW_ROLE` every time an agent opens. A foreground Claude agent with no parent and no stage label becomes a lead. Other agents without a stage label get `worker`. An unrecognized stage label gives the agent `unknown`.

Start stage agents from profiles with a `flow.stage` label. Use `validate` for plan review and `settle` to decide a disputed blocker or high finding. The other labels are `build`, `review`, `second-reader` and `advisor`. Stage instructions apply to interactive sessions in any repo, including labelled agents running in the background.

## Repo rules and push guards

Under `workRoot` and `personalRoot`, interactive agents get Git, naming and hand-off rules, plus setup instructions in worktrees. Background workers are exempt from these repo instructions. Leads bring applicable product, decision, design and RFC rules into the brief. Personal instructions come from `personalGuidance` in the local config file, `~/.config/paseo/local.json`. Work leads read `<workRoot>/.paseo/guidance.json` each time they open an interactive session and fall back to the local config's legacy `workGuidance` only if that file is absent.

Leads write the brief and plan, start plan review when required, and start settle when they dispute a blocker or high finding. The user approves the plan before the build. The lead asks for approval with a page, then the full text with links, then one question (`Approve`, `Change`, `Hold`). Only the user's answer or message approves. The required reviewer appends each round to the checkout's `.handoff/review.md`. Start each round with adjacent `Reviewed: <full 40-character HEAD sha>` and `Open: <n> blocker, <n> should-fix` lines. The optional Gemini `second-reader` stage writes `review-gemini.md`.

Only leads push task branches and open draft PRs. The Claude hook checks that the latest round is clean for HEAD before either command. Where installed, the native pre-push hook checks the Paseo role and protects `main` and `master` against accidental pushes. The hook protects against mistakes by agents following the workflow, with deliberate bypass outside its protection. See the [Paseo adapter](../README.md#existing-pre-push-hooks) for Git hook setup and follow [PR-WATCH.md](PR-WATCH.md) after opening the draft.
