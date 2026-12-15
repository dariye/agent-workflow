# Paseo adapter

| Path | What it does |
|---|---|
| `lead-flow/` | Adds stage and lead rules to agent prompts and sets `PASEO_FLOW_ROLE`. |
| `lead-flow/PR-WATCH.md` | Covers checks, comments and cross-family review of fixes while a draft PR is open. |
| `worktree-placement/` | Creates worktrees for repos under either configured root in that root's `.worktrees/` directory, where agents can discover its configuration. |
| `profiles.example.json` | Profiles for drive (lead), validate (plan review), advisor, second-reader (optional Gemini review), settle, build and review. Profile notes describe when to pick each one. |
| `bin/worktree-setup` | Wraps `paseo.json` setup and reports its status in `.paseo-setup.log`. |
| `bin/project-init` | Prepares the repo's local setup, Git excludes and pre-push hook. |
| `bin/agent-pre-push` | Checks the Paseo role and protects main and master against accidental agent pushes. |

## Install

1. From the repo root, run `scripts/bootstrap` to preview the links. Run `scripts/bootstrap --apply` to create them.
2. In your local config file, `~/.config/paseo/local.json`, set `workRoot` and `personalRoot` to your work and personal repo folders. Copy the profiles you want into `daemon.agentProfiles` in `~/.paseo/config.json` and run `paseo daemon reload`.
3. Install both plugins:

   ```sh
   paseo plugin install ~/.paseo/local-plugins/lead-flow
   paseo plugin install ~/.paseo/local-plugins/worktree-placement
   ```

## How roles and guidance work

- **Stage labels.** Start stage agents with `labels: {"flow.stage": "<stage>"}`. Use `validate` for plan review and `settle` to decide a disputed blocker or high finding from plan review. The other labels are `build`, `review`, `second-reader` and `advisor`. Stage prompts apply to interactive sessions even outside the configured roots and to labelled agents running in the background.
- **Automatic roles.** A foreground Claude agent with no parent and no stage label becomes a lead. Other agents without a stage label get `worker`. An unrecognized stage label gives the agent `unknown`.
- **Repo guidance.** Lead-flow tells leads under both roots to carry applicable rules from `product.md`, `decisions.md`, `design.md` and `rfcs/` into the brief when those files exist.
- **Extra guidance.** Put personal instructions in `personalGuidance` in the local config file. Store work-only instructions in `<workRoot>/.paseo/guidance.json` as `{"workGuidance": ["extra line"]}`. Lead-flow reads this file each time a work lead starts an interactive session. It falls back to the local config's legacy `workGuidance` only if the file is absent. An empty array overrides the legacy instructions. If the file is malformed or unreadable, the lead must report its path. Agents with filesystem access can still read the file.

## Review and push

The required reviewer appends each round to `<repo toplevel>/.handoff/review.md` with these adjacent first lines for a clean round:

```text
Reviewed: <full 40-character HEAD sha>
Open: 0 blocker, 0 should-fix
```

The Claude hook checks the last round just before the lead runs `git -C <worktree> push origin <branch>` or `gh pr create --draft`. Run the push as a separate command. On personal repos, the optional `second-reader` stage uses Gemini 4 Neon and writes a separate `review-gemini.md`.

## Existing pre-push hooks

The native hook checks the Paseo role and guards against accidental pushes to `main` and `master`. The hook protects against mistakes by agents following the workflow, with deliberate bypass outside its protection.

Run `~/.paseo/bin/project-init <repo>` to prepare a checkout. It installs the wrapper only if the repo's default Git hooks directory has no `pre-push` hook and `core.hooksPath` is unset. If installation leaves the existing hook in place, an existing shell hook can call the helper with this line while Git's full ref list is still available on stdin:

```sh
[ -z "${PASEO_AGENT_ID:-}" ] || { "$HOME/.paseo/bin/agent-pre-push" "$@" || exit 1; }
```

The helper consumes stdin for leads. If the existing hook also reads the ref list, preserve and replay it to both checks when integrating by hand. Terminal sessions with no `PASEO_AGENT_ID` set keep their existing behavior.

## Model profiles

- For plan review and advice, the defaults are Codex Sol at medium on work repos and Gemini 4 Neon at medium on personal repos. Codex Sol at medium is also the default for Codex review on work repos.
- Use Opus for settle. Use Codex Luna for small builds where the plan names exact edits to docs, copy, config or a few lines in one or two files.
- Use Codex Astra (Deep) and Fable (Settle deep) only for high-stakes work or when you ask. That includes changes that span packages or services, touch a public interface, schema, migration, auth, secrets, CI or deploy, or are hard to undo.

Check available profile models with `paseo provider models <provider>`.

## Optional plugin

The `html_render` tool comes from the [artifacts-inline](https://github.com/nikuscs/paseo-plugins) Paseo plugin. When it is absent, give the user the path.
