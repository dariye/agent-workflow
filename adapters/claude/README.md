# Claude Code adapter

| Path | What it does |
|---|---|
| `agents/scout.md` | Research subagent on Sonnet: one stated question, facts with `path:line` or links, optionally written to `.handoff/research/<topic>.md`. Lead agents send broad sweeps here instead of reading everything themselves. |
| `agents/web-scout.md` | The same for the web only, on Haiku. |
| `hooks/no-git-hook-bypass.sh` | Denies `--no-verify`, `commit -n`, `core.hooksPath` and similar. |
| `hooks/guard-main-push.sh` | Asks before commits and pushes to main or master. Lets a worktree task branch's first push and `gh pr create --draft` through, so lead agents can open draft PRs. |
| `settings.example.json` | The `hooks` block to merge into `~/.claude/settings.json`. |
