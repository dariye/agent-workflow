# Paseo adapter

| Path | What it does |
|---|---|
| `lead-flow/` | Paseo plugin. Adds the working rules to agents' system prompts when they open: the git rule, the naming rule and the inline-pages rule for every agent; the setup-log rule in worktrees; and, for lead agents (Claude, no parent agent), the flow (drive, plan review when needed, the user approves, build, cross-family review, draft PR) plus research, profiles, worktree and rename rules. Only under the roots in `~/.config/paseo/local.json`. |
| `lead-flow/PR-WATCH.md` | What a lead does after opening a draft PR: subscribe to the change request, fix review comments and failing checks on the same branch, stop when it merges or closes. |
| `profiles.example.json` | The stage profiles (`daemon.agentProfiles`): Drive, Scout, Validate, Advisor, Gemini second reader, Settle, Build, Review. The notes say what each stage does; lead agents pick a profile by its notes. Model IDs change, so check them with `paseo provider models <provider>`. |
| `bin/worktree-setup` | Wraps a repo's `paseo.json` worktree setup command and writes `.paseo-setup.log` (`status: running / ok / FAILED`), so agents wait for setup instead of installing by hand. |
| `bin/project-init` | Prepares a repo under one of the roots for Paseo worktrees: a local `paseo.json`, exclude lines, `.worktreeinclude` candidates, and `--probe` to try a throwaway worktree. |

The rules mention a few things this repo doesn't ship: the `html_render` tool comes from the [artifacts-inline](https://github.com/nikuscs/paseo-plugins) Paseo plugin, and the rules fall back to giving a path when it's missing. `show-me` and `excalidraw-diagrams` are optional skills.
