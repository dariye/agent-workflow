# Paseo adapter

| Path | What it does |
|---|---|
| `lead-flow/` | Adds stage and lead rules to agent prompts and sets `PASEO_FLOW_ROLE`. |
| `lead-flow/PR-WATCH.md` | Covers checks, comments and cross-family review of fixes while a draft PR is open. |
| `worktree-placement/` | Creates worktrees for repos under either configured root in that root's `.worktrees/` directory, where agents can discover its configuration. |
| `profiles.example.json` | Profiles for drive, validate, advisor, Gemini second reader, settle, build and review. Profile notes describe when to pick each one. |
| `bin/worktree-setup` | Wraps `paseo.json` setup and reports its status in `.paseo-setup.log`. |
| `bin/project-init` | Prepares the repo's local setup, excludes and hook slot. |
| `bin/agent-pre-push` | Checks the Paseo role and protects main and master against accidental agent pushes. |

## Install

Run `scripts/bootstrap` from the repo root to preview the links. Apply with `scripts/bootstrap --apply`, then install both plugins:

```sh
paseo plugin install ~/.paseo/local-plugins/lead-flow
paseo plugin install ~/.paseo/local-plugins/worktree-placement
```

Set `workRoot` and `personalRoot` in `~/.config/paseo/local.json` and copy the profiles into `daemon.agentProfiles` in `~/.paseo/config.json`. Set `labels: {"flow.stage": "<stage>"}` when launching an agent for `validate`, `settle`, `build`, `review`, `second-reader` or `advisor`. Stage prompts apply outside the configured roots as well. A foreground, unlabelled Claude agent without a parent is a lead. Unlabelled workers and invalid labels get `worker` and `unknown`, respectively.

Lead-flow tells leads under both roots to carry product, decision, design and RFC rules into the brief when those files exist. Personal extra lines can go in the overlay's `personalGuidance`. Store work-only lines in `<workRoot>/.paseo/guidance.json` as `{"workGuidance": ["extra line"]}`. It is read fresh for work leads, with the overlay's legacy `workGuidance` as a fallback only if the new file is absent. An empty array overrides it. On a malformed or unreadable file the lead is asked to report the path. Filesystem access still permits reading the file.

## Review and push

The required reviewer appends each round to `<repo toplevel>/.handoff/review.md` with these adjacent first lines for a clean round:

```text
Reviewed: <full 40-character HEAD sha>
Open: 0 blocker, 0 should-fix
```

The Claude hook checks the last round just before the lead runs `git -C <worktree> push origin <branch>` or `gh pr create --draft`. Gemini 4 Neon can write a separate `review-gemini.md` as the extra reader on personal repos.

## Existing pre-push hooks

The native hook guards cooperating agents against mistakes. Deliberate bypass is outside its protection.

Run `~/.paseo/bin/project-init <repo>` to prepare a checkout. It installs the wrapper only in a vacant hook slot with `core.hooksPath` unset. If it leaves the slot alone, an existing shell hook can call the helper with this line while Git's full ref list is still available on stdin:

```sh
[ -z "${PASEO_AGENT_ID:-}" ] || { "$HOME/.paseo/bin/agent-pre-push" "$@" || exit 1; }
```

The helper consumes stdin for leads. If the existing hook also reads the ref list, preserve and replay it to both checks when integrating by hand. Unmarked shells keep their existing behavior.

The `html_render` tool comes from the [artifacts-inline](https://github.com/nikuscs/paseo-plugins) Paseo plugin. When it is absent, give the user the path. Check available profile models with `paseo provider models <provider>`.
