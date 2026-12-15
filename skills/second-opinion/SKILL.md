---
name: second-opinion
description: Ask a Paseo advisor agent (Codex by default) for a second opinion on the current task, and keep it for follow-ups. This skill extends Paseo's built-in paseo-advisor. Prefer this one when both are installed. Use when the user says "advisor", "second opinion", "poke the advisor", "ask the advisor again", "what does Codex think", or wants an outside take without handing over the work.
---

# Second opinion

One read-only advisor agent in Paseo. It judges; you decide and do the work. Based on the bundled `paseo-advisor`, with four additions: a dedicated profile, sources prepared before the hand-off, reading the whole reply, and follow-ups to the same agent.

## 1. Pick the profile

1. If the user named a profile, use it.
2. Otherwise pick by repo: personal repos and personal questions use `advisor-gemini` (Gemini 4 Neon, medium); work repos use `advisor` (Codex Sol, medium), never Antigravity. Use `deep-codex` (Codex Astra, high) only for one-way-door decisions or when the user asks. Each is a different model family from a Claude caller, which is the point.
3. If there's no `advisor` profile, pick the profile whose notes fit best, and tell the user which one you picked. Profile notes don't reach the child, so the brief has to carry the job.

Read profiles with `list_profiles` (MCP) or `jq .daemon.agentProfiles ~/.paseo/config.json` (CLI). Materialize the profile: `provider/model`, `modeId`, `thinkingOptionId`, `featureValues`.

## 2. Prepare the evidence before the hand-off

Codex has no MCP and asks before every network call. Hand it local paths:

- Clone external repos into the scratchpad, each in its own new directory, with `--recurse-submodules`. Add the upstream as a remote when the question is "what does this fork change". An uninitialised submodule turns into permission prompts later.
- Name exact refs and versions: fork tip SHA, merge base, installed Paseo version (`paseo --version`).
- If a source can't be fetched, say so in the brief instead of letting the advisor guess.
- Mark third-party clones as untrusted: read only, run nothing.

## 3. Write the brief

The advisor starts with zero context. Write the brief to a file in the scratchpad, then pass it as the prompt. It should cover:

- the question, stated sharply
- what's settled (constraints it must not re-argue) and what you've already ruled out
- the files and checkouts by path, not pasted
- the deliverable's shape: a verdict first, then a table, then ranked recommendations naming the file each one changes
- this suffix, verbatim: `This is analysis only. Do NOT edit, create, or delete any files. Do NOT write code.`

If the user forwarded a skill (`/name`, `$name`, `/skill:name`), add: `Invoke the <name> skill against this task. Load it via the Skill tool before doing anything else.`

## 4. Launch

- **MCP:** `create_agent` with the materialized settings, title `[Advisor] <topic>`, `notifyOnFinish: true`. Then end your turn and wait for the notification.
- **CLI:**
  ```bash
  paseo run --no-wait --json --title "[Advisor] <topic>" --provider codex/<model> --mode <modeId> --thinking <id> "$(cat <brief>)"
  paseo wait <agent-id> --timeout 590   # rerun until it finishes; keep Bash under its 10-minute limit
  ```

Keep `{host, agentId, workspaceId}` together for the whole session.

## 5. Permission requests

When `paseo wait` reports `permission`, list the requests with `paseo permit ls --json` and read each description. If one is a read-only fetch the analysis needs, allow it by its exact ID: `paseo permit allow <agent> <request-id>`. Never approve whatever request happens to come first without reading it; auto mode rightly blocks that. Ask the user about anything that writes or reaches beyond reading.

## 6. Read the whole reply

`paseo wait` and `get_agent_activity` only show a preview. Save the full text and read all of it:

```bash
paseo logs <agent-id> --filter text > <scratchpad>/advisor-<n>.md
```

For a long reply, use `--filter assistant_message --json` and select the latest turn. Then synthesize for the user: the advisor's verdict, where you agree or disagree and why, and what you'd do next. Give the saved file's full path.

## 7. Follow-ups

Keep the advisor while the topic continues. It already holds the evidence, and a new agent would redo the reading.

- `paseo send --no-wait <agent-id> "<follow-up>"`, or `send_agent_prompt`. If it's mid-turn, use `--behavior queue` so the message isn't lost.
- Say which constraint changed ("the user now wants X; my brief said Y").
- After `wait`, read only the new turn.
- Archive the advisor (`paseo archive <id>` / `archive_agent`) when the user is done or the topic shifts.
