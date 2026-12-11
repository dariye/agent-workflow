# Claude Code adapter

| Path | What it does |
|---|---|
| `agents/scout.md` | Research subagent on Sonnet: one stated question, facts with `path:line` or links, optionally written to `.handoff/research/<topic>.md`. Lead agents send broad sweeps here instead of reading everything themselves. |
| `agents/web-scout.md` | The same for the web only, on Haiku. |
| `hooks/no-git-hook-bypass.sh` | Denies `--no-verify`, `commit -n`, `core.hooksPath` and similar. |
| `hooks/guard-main-push.sh` | For Paseo agents, lets a lead push the current task branch or open a draft PR after a clean review of HEAD. Asks before commits on main or master. |
| `settings.example.json` | The `hooks` block to merge into `~/.claude/settings.json`. |
