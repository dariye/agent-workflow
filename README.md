# agent-workflow

How one person ships with a crew of coding agents from different model families, and how projects change without agents quietly rewriting their own rules.

It's two things that fit together:

- **A project practice** for changing a product on purpose: rules in `product.md`, evidence in `decisions.md`, changes as RFCs, and "three hands" so the agent that proposes a change never accepts it, builds it and approves it alone.
- **A delivery flow** that runs on [Paseo](https://paseo.sh) with Claude Code as the lead: a Claude lead plans, Codex builds, a reviewer from the other model family checks the diff, and the human approves the plan and merges.

This is a curated public copy of a working setup. The live version is in [dariye/.dotfiles](https://github.com/dariye/.dotfiles); the idea of publishing a curated library comes from [meta-team](https://github.com/gertsylvest/meta-team).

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
2. **Ship it.** The lead agent (Claude) writes `.handoff/brief.md` and `plan.md` in its worktree. A public CLI flag is an interface change, so the plan gets reviewed: Codex writes `plan-review.md`, and a settle step merges the two plans. The user approves. Codex builds with tests; a fresh Claude reviewer gets the brief, the plan and the diff, never the builder's own summary. Once review is clean the lead opens a draft PR and watches it (checks, comments) until the user merges.
3. **Keep what matters.** The amended rule, the accepted RFC and the regression test live in git. The hand-off files stay local and disposable.

A small fix that a rule already covers skips the RFC, and can skip plan review if the lead says why at the top of `plan.md`.

## Why the rules exist

Each rule here came from something that went wrong:

- **Three hands.** One agent once drafted, accepted, built and approved five RFCs in single commits. The tests were re-pinned along with the CSS, and the page drifted from its design in nine places while every check stayed green.
- **Cross-family review.** A reviewer from the same model family tends to share the builder's blind spots. Codex builds go to Claude for review, and Claude builds go to Codex.
- **Hand-off files, not chat summaries.** Each stage starts fresh, so it reads `brief.md`, `plan.md` and the diff. A summary from the previous agent would carry its framing along.
- **The human approves plans and merges.** Agents can push a task branch and open a draft PR. Marking it ready and merging stay with the human.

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
| [`adapters/paseo/`](adapters/paseo/) | The `lead-flow` plugin that puts the flow into agents' prompts, `PR-WATCH.md`, the stage profiles, and two worktree scripts. |
| [`scripts/leak-check`](scripts/leak-check) | Pre-commit and CI check that blocks secrets and employer-specific text from a public repo. |

## Try it

**Just the practice (git only).** Copy `templates/project/` into a repo and read `examples/overwrite/` once. Draft your first RFC in one agent session, then accept or refuse it in a different session.

**The skills (Claude Code).** Link or copy `skills/storyboard` and `skills/second-opinion` into `~/.claude/skills/`. The second-opinion skill needs Paseo.

**The full flow (Claude Code + Paseo + Codex).**

```bash
git clone https://github.com/dariye/agent-workflow
cd agent-workflow
scripts/bootstrap          # shows what it would link; changes nothing
scripts/bootstrap --apply  # links skills, subagents, hooks and the lead-flow plugin
```

Then:

1. Add the hook entries from `adapters/claude/settings.example.json` to `~/.claude/settings.json`.
2. Copy the profiles you want from `adapters/paseo/profiles.example.json` into `daemon.agentProfiles` in `~/.paseo/config.json`, and run `paseo daemon reload`.
3. Tell lead-flow where your projects live in `~/.config/paseo/local.json`:

   ```json
   { "workRoot": "~/code/work", "personalRoot": "~/code/personal", "workGuidance": [], "personalGuidance": [] }
   ```

4. Install the plugin: `paseo plugin install ~/.paseo/local-plugins/lead-flow`.
5. Start a Claude agent in Paseo under one of the roots and give it a task.

You need Claude Code, Paseo 0.20 or later, an authenticated Codex provider in Paseo, `jq`, and `gh` for draft PRs. Tested with Paseo 0.20.3.

Lead-flow only adds its rules to agents whose working directory is under one of the two roots. Profile model IDs change with providers, so check them against `paseo provider models <provider>`.

## Contributing

Issues and PRs are welcome. When a run of the flow teaches you something, describe it with a small made-up reproduction. Please don't paste real transcripts: they carry other people's code and context.

## License

MIT. See [LICENSE](LICENSE) and [THIRD_PARTY.md](THIRD_PARTY.md).
