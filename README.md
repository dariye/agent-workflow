# agent-workflow

How one person ships with a crew of coding agents from different model families, and how projects change without agents quietly rewriting their own rules.

It's two things that fit together:

- **A project practice** for changing a product on purpose: rules in `product.md`, evidence in `decisions.md`, changes as RFCs, and "three hands" so the agent that proposes a change never accepts it, builds it and approves it alone.
- **A delivery flow** that runs on [Paseo](https://paseo.sh) with Claude Code as the lead: a Claude lead plans, Codex builds, a reviewer from the other model family checks the diff, and the user approves the plan and merges.

This is a curated public copy of a working setup. See the [live source](https://github.com/dariye/.dotfiles) and [Third-party notes](THIRD_PARTY.md). The idea of publishing a curated library comes from [meta-team](https://github.com/gertsylvest/meta-team).

## One change, end to end

The example in [`examples/overwrite/`](examples/overwrite/) follows a small export tool. Its `product.md` promises: *export never overwrites an existing file*. Someone wants an `--overwrite` flag.

```mermaid
flowchart LR
  A[RFC drafted<br/>names rule §2] --> B{Accepted by a<br/>different hand?}
  B -- no --> X[Refused, reason in decisions.md]
  B -- yes --> C[Rule §2 amended<br/>with the reason]
  C --> D[Lead: brief.md + plan.md]
  D --> E[Plan review<br/>Codex validates]
  E --> F{The user<br/>approves?}
  F -- yes --> G[Codex builds]
  G --> H[Claude reviews<br/>brief + plan + diff]
  H --> I[Draft PR, watched]
  I --> J[The user merges]
```

1. **Decide whether the product should change.** The RFC names the rule it would break and why. A different session accepts it by amending the rule and recording the reason, or refuses it. Until then no builder may implement it. The `storyboard` skill runs this.
2. **Ship it.** The lead agent (Claude) writes `.handoff/brief.md` and `plan.md` in its worktree. A public CLI flag is an interface change, so the plan gets reviewed: Codex writes findings in `plan-review.md` and the lead applies accepted findings. Settle runs when the lead disputes a blocker or high finding. The user approves. Codex builds with tests; a fresh Claude reviewer reads the brief, the plan and the diff, then verifies the build notes. Once review is clean the lead opens a draft PR and watches it (checks, comments) until the user merges.
3. **Keep what matters.** The amended rule, the accepted RFC and the regression test live in git. The hand-off files stay local and disposable.

A small fix that a rule already covers skips the RFC, and can skip plan review if the lead says why at the top of `plan.md`.

## Why the rules exist

Each rule here came from something that went wrong:

- **Three hands.** One agent once drafted, accepted, built and approved five RFCs in single commits. The tests were re-pinned along with the CSS, and the page drifted from its design in nine places while every check stayed green.
- **Cross-family review.** A reviewer from the same model family tends to share the builder's blind spots. Codex builds go to Claude for review, and Claude builds go to Codex.
- **Hand-off files, not chat summaries.** Each stage starts fresh, so it reads `brief.md`, `plan.md` and the diff. A summary from the previous agent would carry its framing along.
- **The user approves plans and merges.** Only the lead pushes the task branch and opens a draft PR after a clean review for HEAD. The user marks it ready and merges it.

## What it's been used for

From 10 November to 10 December 2026, the author merged 42 PRs across six personal repositories with this setup, and the flow evolved along the way. On 10 December alone, four plugin PRs were built by Codex, reviewed by Claude Opus and merged. These numbers show use. They don't show time saved, fewer defects, or how often every stage ran: none of that has been measured.

## What's here

| Path | What it is |
|---|---|
| [`examples/overwrite/`](examples/overwrite/) | The worked example: product rules, decisions, the RFC before and after acceptance, and the hand-off files of the build. All fictional. |
| [`templates/project/`](templates/project/) | Starting files for your own project: `AGENTS.md`, `product.md`, `decisions.md`, an RFC template, hand-off templates, a review checklist. |
| [`skills/storyboard/`](skills/storyboard/) | Claude Code skill that writes and gates `product.md`, `decisions.md` and RFCs. |
| [`skills/second-opinion/`](skills/second-opinion/) | Claude Code skill that asks a Paseo advisor agent (Codex by default) for a read-only second opinion. |
| [`adapters/claude/`](adapters/claude/) | The `scout` (Sonnet) and `web-scout` (Haiku) research subagents, and two git guards: no skipped hooks, and ask before commits or pushes to main. |
| [`adapters/paseo/`](adapters/paseo/) | The `lead-flow` and `worktree-placement` plugins, stage profiles, PR watch and worktree scripts. |
| [`scripts/leak-check`](scripts/leak-check) | Pre-commit and CI check that blocks secrets and employer-specific text from a public repo. |

## Try it

**Just the practice (git only).** Copy `templates/project/` into a repo and read `examples/overwrite/` once. Draft your first RFC in one agent session, then accept or refuse it in a different session.

**The skills (Claude Code).** Link or copy `skills/storyboard` and `skills/second-opinion` into `~/.claude/skills/`. The second-opinion skill needs Paseo.

**The full flow (Claude Code + Paseo + Codex).**

```bash
git clone https://github.com/dariye/agent-workflow
cd agent-workflow
scripts/bootstrap          # shows what it would link; changes nothing
scripts/bootstrap --apply  # links skills, subagents, hooks, scripts and both Paseo plugins
```

Then:

1. Add the hook entries from `adapters/claude/settings.example.json` to `~/.claude/settings.json`.
2. Copy the profiles you want from `adapters/paseo/profiles.example.json` into `daemon.agentProfiles` in `~/.paseo/config.json`, and run `paseo daemon reload`.
3. Tell both plugins where your projects live in `~/.config/paseo/local.json`:

   ```json
   { "workRoot": "~/code/work", "personalRoot": "~/code/personal" }
   ```

4. Install both plugins:

   ```sh
   paseo plugin install ~/.paseo/local-plugins/lead-flow
   paseo plugin install ~/.paseo/local-plugins/worktree-placement
   ```
5. Start a Claude agent in Paseo under one of the roots and give it a task. For repos where you want native push enforcement, see [the Paseo adapter](adapters/paseo/README.md#existing-pre-push-hooks).

You need Claude Code, Paseo 0.20 or later, an authenticated Codex provider in Paseo, `jq`, and `gh` for draft PRs. Tested with Paseo 0.20.3.

Start later stages with a profile and the matching `flow.stage` label: `validate`, `settle`, `build`, `review`, `second-reader` or `advisor`. Lead-flow applies stage rules wherever the agent opens and adds the lead workflow under the configured roots. The worktree-placement plugin keeps those worktrees under their source root. The lead carries product, decision, design and RFC rules into the brief when those files exist.

The required reviewer appends each round to the pushed checkout's `.handoff/review.md`, starting with adjacent `Reviewed: <full 40-character HEAD sha>` and `Open: <n> blocker, <n> should-fix` lines. The lead pushes with `git -C <worktree> push origin <branch>` in a separate command. The Claude hook checks for a clean last round for HEAD. Where installed, the native pre-push helper checks the Paseo role and protects main and master against mistakes by cooperating agents. Deliberate bypass is outside its protection.

Gemini 4 Neon is an optional extra reader for personal repos and writes `review-gemini.md`. The Scout profile is retired in favor of the existing scout subagents. Fable handles settle on disputed findings, so the Opus settle profile is also retired. Check profile model IDs with `paseo provider models <provider>`.

## Contributing

Issues and PRs are welcome. When a run of the flow teaches you something, describe it with a small made-up reproduction. Please don't paste real transcripts: they carry other people's code and context.

## License

MIT. See [LICENSE](LICENSE) and [THIRD_PARTY.md](THIRD_PARTY.md).
