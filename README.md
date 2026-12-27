# agent-workflow

How one person ships with a crew of coding agents from different model families, and how projects change without agents quietly rewriting their own rules.

It's two things that fit together:

- **A project practice** for changing a product on purpose. Keep the rules in `product.md` and the reasons in `decisions.md`. Propose a new or changed rule in a written request for comments (RFC). The "three hands" rule gives drafting, accepting and building to separate agent sessions. A different session reviews the build.
- **A delivery flow** that runs on [Paseo](https://paseo.sh), a local tool that lets coding agents start and coordinate other agents. Claude Code leads and writes the plan, Codex builds, and a reviewer from a different model family checks the changes. You approve the plan and merge the pull request (PR).

This is a curated public copy of a working setup. See the [live source](https://github.com/dariye/.dotfiles) and [Third-party notes](THIRD_PARTY.md). The idea of publishing a curated library comes from [meta-team](https://github.com/gertsylvest/meta-team). We also borrowed four practices from meta-team. Pushed Git history is append-only, findings left open carry a note on what will resolve them and when the exception expires, each stage ends with short lessons, and the editable diagram source sits next to the image.

## One change, end to end

The example in [`examples/overwrite/`](examples/overwrite/) follows a small export tool. Its `product.md` promises: *export never overwrites an existing file*. Someone wants an `--overwrite` flag.

![From idea to merge. Decide rule changes first. The lead plans, a second agent checks the plan when needed, and you approve it. The builder starts with tests. An agent from a different model family reviews the build and can send findings back for up to two rounds. The lead opens a draft pull request, and you merge it.](docs/flow.svg)

<sub>You approve the plan and you merge. Agents handle the steps in between. [Editable diagram](docs/flow.excalidraw) and [generator](docs/diagrams/flow.gen.py).</sub>

1. **Decide whether the product should change.** The RFC names the rule it would break and why. A different session accepts it by rewriting the rule and recording the reason, or refuses it. Until then no builder may implement it. [precedent](https://github.com/dariye/precedent) sets the format: its skill writes these files, and `precedent check` confirms that what they cite exists.
2. **Ship it.** The lead agent (Claude) works in a Git worktree, a separate checkout on the task branch. It writes the goal and facts in `brief.md` and the approach in `plan.md`. These hand-off files pass context between sessions and stay in the local `.handoff/` folder.

   A public CLI flag changes the interface, so Codex reviews the plan in `plan-review.md`. The lead applies the findings it accepts. If it disputes a blocker or high-severity finding, a separate session called `settle` decides the point.

   After you approve the plan, Codex builds with tests and writes `build-notes.md`. A fresh Claude reviewer reads the brief, plan and diff, then verifies the build notes. Once review is clean, the lead opens a draft PR and follows checks and comments until you merge.
3. **Keep what matters.** The new rule, the accepted RFC and the regression test live in git. The hand-off files stay local and disposable.

A small fix that a rule already covers skips the RFC, and can skip plan review if the lead says why at the top of `plan.md`.

## Why the rules exist

Each rule here came from something that went wrong:

- **Three hands.** One agent once drafted, accepted, built and approved five RFCs in single commits. The tests were re-pinned along with the CSS, and the page drifted from its design in nine places while every check stayed green.
- **Cross-family review.** A reviewer from the same model family tends to share the builder's blind spots. Codex builds go to Claude for review, and Claude builds go to Codex.
- **Hand-off files, not chat summaries.** Each stage starts fresh, so it reads `brief.md`, `plan.md` and the diff. A summary from the previous agent would carry its framing along.
- **You approve the plan and you merge.** Only the lead pushes the task branch and opens a draft PR. The latest review must cover the exact commit being pushed (HEAD) and report zero open blockers or should-fix findings. You mark the PR ready and merge it.
- **Pushed history is append-only.** Rewriting a pushed commit changes the SHAs a review covered, so the clean round no longer matches what ships.
- **Lessons come back with the work.** Each stage reports what slowed it while it still remembers, and the lead keeps only the lessons that would change a rule.

## What it's been used for

From 10 November to 10 December 2026, the author merged 42 PRs across six personal repositories with this setup, and the flow evolved along the way. On 10 December alone, four plugin PRs were built by Codex, reviewed by Claude Opus and merged. These numbers show use. They don't show time saved, fewer defects, or how often every stage ran: none of that has been measured.

## What's here

| Path | What it is |
|---|---|
| [`examples/overwrite/`](examples/overwrite/) | The worked example: product rules, decisions, the accepted RFC, and the hand-off files of the build. All fictional. |
| [`templates/project/`](templates/project/) | Starting files for your own project: `AGENTS.md`, `product.md`, `decisions.md`, `precedent.toml`, an RFC template and index, hand-off templates, a review checklist. |
| [precedent](https://github.com/dariye/precedent) (its own repo) | The command and skill that write and check `product.md`, `decisions.md` and RFCs. |
| [`skills/second-opinion/`](skills/second-opinion/) | Claude Code skill that asks a Paseo advisor agent (Codex by default) for a read-only second opinion. |
| [`adapters/claude/`](adapters/claude/) | The `scout` (Sonnet) and `web-scout` (Haiku) research subagents, and two git guards: no skipped hooks, and ask before commits or pushes to main. |
| [`adapters/paseo/`](adapters/paseo/) | The `lead-flow` and `worktree-placement` plugins, stage profiles, PR watch and worktree scripts. |
| [`scripts/leak-check`](scripts/leak-check) | Pre-commit and CI check that blocks secrets and employer-specific text from a public repo. |

## Try it

**Just the practice (git only).** Copy `templates/project/` into a repo and read `examples/overwrite/` once. Draft your first RFC in one agent session, then accept or refuse it in a different session. To check the citations, install precedent ([Install](https://github.com/dariye/precedent#install)) and run `precedent check`.

**The skills (Claude Code).** Install the precedent command as its [Install](https://github.com/dariye/precedent#install) section says, and add its skill with `npx skills add dariye/precedent` (add `-g` for all your projects). Link or copy `skills/second-opinion` into `~/.claude/skills/`. The second-opinion skill needs Paseo. If you linked a skill that has since left this repo, delete the dead link in `~/.claude/skills/`.

**The full flow (Claude Code + Paseo + Codex).**

You need Claude Code, Paseo 0.20 or later, an authenticated Codex provider in Paseo, `jq`, and `gh` for draft PRs. Tested with Paseo 0.20.3.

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

### How the full flow runs

- **Stages.** The lead starts each stage with a Paseo profile and a matching `flow.stage` label. The lead uses `validate` for plan review, `settle` for disputed blockers or high findings, and `build`, `review`, `second-reader` or `advisor` for the other stages as needed. Stage rules apply in interactive sessions in any repo. Worktrees for repos under the configured roots stay under their source root. The lead carries applicable product, decision, design and RFC rules into the brief.
- **Push guard.** The required reviewer appends each round to `.handoff/review.md` in the task checkout. The Claude hook checks that the latest round is clean for HEAD before a lead pushes or opens a draft PR. The optional Git pre-push hook checks the Paseo role and guards against accidental pushes to `main` or `master`. The hook protects against mistakes by agents following the workflow, with deliberate bypass outside its protection.
- **Models.** The lead picks the stage's default profile for routine work and the small build profile for exact, small edits. The lead picks a deeper profile for high-stakes work, such as changes to public interfaces, schemas, auth or CI, or when you ask for one. See the [Paseo adapter](adapters/paseo/README.md#model-profiles).

## Contributing

Issues and PRs are welcome. When a run of the flow teaches you something, describe it with a small made-up reproduction. Please don't paste real transcripts: they carry other people's code and context.

## License

MIT. See [LICENSE](LICENSE) and [THIRD_PARTY.md](THIRD_PARTY.md).
