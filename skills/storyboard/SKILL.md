---
name: storyboard
version: 0.5
description: "Turn a rough product idea into a buildable, rules-only spec and keep it buildable as the product evolves: product.md (rules), decisions.md (evidence), rfcs/ (how it changes), gated so no RFC silently overrides a rule or decision. Use whenever the user says 'spec out', 'write a spec for', 'flesh out this idea', 'plan this before we build', 'what do we need to decide', 'what did we decide about X', 'is this allowed by the product', 'does the code still match the spec/product', or proposes a feature or change in a repo that has a product.md / PRODUCT.md (offer to write it as an RFC). Also offer once, then back off, when a greenfield 'build X' is more than a script. Also use when the user wants to keep iterating on the spec until it is ready to build ('keep speccing', 'iterate until ready', 'loop on the spec'). Triggers on '/storyboard', '/product', '/decide', '/rfc', '/continuity', '/handoff', '/refine', '/review'. Do NOT trigger for bug fixes, or in a repo with no product.md when the user says they just want to build."
argument-hint: "[status | product <idea> | decide <topic> | refine | review | rfc <idea> | rfc accept <id> | continuity | handoff | compact]"
allowed-tools: Bash(python3 ~/.claude/skills/storyboard/scripts/status.py*), Bash(python3 ~/.claude/skills/storyboard/scripts/compact.py*), Bash(bd:*), Bash(git:*), Bash(ls:*), Bash(find:*), Bash(grep:*), Bash(rg:*)
---

# Storyboard

A buildable spec has every decision resolved. Storyboard asks targeted questions until the decisions are settled. It writes the rules in `product.md` and records the reasons in `decisions.md`. Later changes go through a written proposal (RFC). The repo holds the spec.

## Artifacts

- `product.md` (rules): everything normative; prose only under `## Context`; every rule cites its decision(s) or is `[axiom]`.
- `decisions.md` (outcomes): one entry per decision, ≤5 lines: choice, "Decided <date>. Reasoning: <bead id>.", **Refused**, **Tear out**, cross-refs. Ids never change. Mechanism (state machine, schema) lives in product.md once; the entry points at it. Superseding edits the rule it supports in the same change.
- beads (lifecycle + reasoning) when the repo has `.beads/`: open question = open `decision` bead with options and evidence; deciding closes it and its full text is the entry's record (`--external-ref "§N"`/`"D-014"`, label `decision-record`; `bd show <id>` reads the why). No `.beads/`: the entry carries a one-line why instead of a bead id.
- `rfcs/NNNN-slug.md` (evolution): classified `within` / `extends` / `contradicts`; a `contradicts` RFC cannot be `accepted` until `supersedes` names what it overturns and the rules are edited.
- `design.md` (optional, when present): how it looks and behaves. Product = what is true, design = what it looks like, decisions = why. Never interrogated; `continuity` checks the build against it.

Skeletons, required fields, both dialects: `references/templates.md`.

product.md sections, written in this order (later sections reference only earlier ones):
1. Premise: problem, who for, wedge, explicit non-goals, v1-done.
2. Structure: bounded contexts, data flow, external systems, trust boundaries, architectural bets.
3. Cast: one `###` per entity/service: owns, exposes, invariants ("would never"), lifecycle, relationships.
4. Scenes: one `###` per journey: actor, trigger, happy path, failure paths, checkable acceptance, cast involved.
5. Style: stack, patterns to use/avoid, testing rules, naming, error/logging conventions.

## Dialects: detect first

Start every command with `python3 ~/.claude/skills/storyboard/scripts/status.py --json` (text without `--json`; `--root <dir>` for another repo). It finds files case-insensitively and reports `dialect`:
- `spec` (default for new repos): `product.md`, `decisions.md` with `## D-014 — Title` and `[D-014]` refs, RFCs with YAML frontmatter.
- `house`: `PRODUCT.md`, `DECISIONS.md`, refs `§14`; RFC bullet header (`- **Status**:`, `- **Depends on**:`) plus `Sketch … Verdict:`; `rfcs/README.md` index; decisions amended in place via dated `_(Amended YYYY-MM-DD …)_` notes. Two decision headings are read: `## 14. Title — **choice**` (athing, ends **Refused:** / **Tear out if**) and `## §14 — Title` (clarity, dated prose, cited from code not rules).

House product files differ per project: `sections_source` is `expected` (the ten known headings) or `detected` (the file's own). Read one existing decision before writing one — the repo's spelling beats the template.

Honour the dialect found; never convert unless asked. In `house`, "supersede" = dated rewrite note + edited body; gate rules unchanged. No files: ask dialect once, default `spec` (`house` if the user already keeps a `DECISIONS.md`).

## Commands

`/storyboard <command>`, or aliases `/product` `/decide` `/refine` `/review` `/rfc` `/continuity` `/handoff`. No argument = `status`.

**status**: run `status.py`; report section completeness, open `TODO(decide)` and open decision beads, RFCs by status and classification, gate violations, decision↔bead mismatches, last continuity (`storyboard/continuity.log`), last review (`storyboard/review.log`), one suggested next command. Writes nothing. `ready_for_build` is a shape check; only a clean `review` says the rules agree with each other.

**product [idea]**: write product.md section by section, in order. Interrogate until each section's required fields (templates.md) are resolved. ~6 questions per session, then write what you have, marking gaps `TODO(decide): …` (or an open `decision` bead when the repo has `.beads/`). Every resolved question becomes a decision entry, referenced from the rule it created. New product → start at Premise; else resume at the first incomplete section `status.py` reports. Question bank: `references/questions.md`. Premise alone must be useful; do not push into Structure if the user only wanted the premise sharpened.

**decide [topic]**: one decision. Ask chosen, rejected, why, one at a time. Propose the rules it supports and add the ref to each. With beads, same turn: create or reuse the question's bead with the reasoning (`bd create "§N Title" --type decision -l decision-record --external-ref "§N" --body-file …`; `bd close <id> --reason "decided <date>; recorded as §N"`), then the ≤5-line entry naming the bead id. Wording fixes and edges inside a mechanism product.md already states are not new entries: fix product.md citing the existing decision, note the edge on its bead. Supersedes: mark the old one `superseded by D-nnn` (house: rewrite the entry to current truth; the bead keeps history) and edit the affected rule in the same turn. Refuse to write a decision the user has not confirmed in one restated line.

**refine**: the loop, for a spec not yet buildable. Each iteration:
1. `status.py --json`. If `ready_for_build` → run `review`. Clean for the current commit → `handoff`, save, report "ready for build", stop. Not clean → file each finding as an open `decision` bead (label `spec-review`, severity in the title; no `.beads/`: `TODO(decide): <finding>` at the rule it concerns), save, go to step 2.
2. Do what `next_command` says: `product` (one section, ~6 questions), `decide` (one open bead, TODO(decide) or unreferenced rule), or `handoff`. Never `rfc accept` or `continuity` from here. After an iteration that edited rules in more than one section (supersession round, pivot), run `review` before the checkpoint regardless of `ready_for_build`.
Review cap: agree one with the user before the first review (adayoff: five). At the cap, hand off regardless; open beads stay for the builder to resolve when the tests reach them.
3. Save: in the spec repo, `git add` the spec files (product, decisions, `rfcs/`, `storyboard/`, `docs/`) and `git commit -m "storyboard: <section or topic> — D-nnn..D-mmm"`. No repo → `git init` first. Nothing refine writes stays uncommitted; an iteration that wrote nothing commits nothing.
4. Checkpoint, one AskUserQuestion: **Continue** (next iteration) · **Pause** (stop; `status` gives the resume point next time) · **Build now** (run `handoff` with remaining TODO(decide) listed as open items, save, stop).

Exhaustion: a TODO(decide) the user deferred this session is not re-asked; when every remaining gap is a deferred TODO, report "exhausted for now" and offer Pause or Build now. Invoking `refine` again later resumes from `status`, so the loop survives sessions. Interrogation rules apply unchanged.

**rfc <idea>**:
1. Read all of product.md and decisions.md.
2. Write the RFC as `draft` with the next free number.
3. Classify: `within` = consistent with every rule and active decision; `extends` = area the rules don't cover, accepting must add ≥1 rule and ≥1 decision listed in `adds`; `contradicts` = conflicts with a rule or active decision, blocked until `supersedes` names what it overturns.
4. Explain the classification in one paragraph naming the exact rules (`product.md#cast-thing`) and decisions. For `contradicts`, list what must be superseded; the body must argue why the earlier decision no longer holds, not restate the idea.
5. house: add the row to `rfcs/README.md`.
Never accept from here.

**rfc accept <id>**: the gate. Re-classify against current rules, then refuse unless: `contradicts` → `supersedes` non-empty, each named decision now marked superseded, each affected rule edited in this change; `extends`/`contradicts` → `adds` non-empty and every named decision/rule exists after the change; `within` → nothing extra. On refusal, name exactly which decision or rule blocks and the unblocking edit. On acceptance: apply `adds`/`supersedes`, set `status: accepted` + date, fold rules and decisions into product.md/decisions.md (product.md stays sufficient alone); the RFC remains as history naming what it became. A coding agent reading a non-`accepted` RFC stops.

**review** (standing questions, severities, report format: `references/review.md`): rules vs rules. Spawn a fresh general-purpose subagent with no session context and hand it only the repo path, dialect and review.md; the author session must not review its own text (it reads what it meant, not what it says). Severity: contradiction > loop > gap > stale > vague; cap 12. Each finding quotes the rules involved and proposes one `decide` topic. Never edits. Caller appends to `storyboard/review.log`: `YYYY-MM-DD <commit> <n> findings (<n> contradiction, <n> loop, <n> gap, <n> stale, <n> vague) clean=<yes|no>`; clean = no finding of severity 1–3.

**continuity** (details, severity, report format: `references/continuity.md`):
- Code vs rules: code contradicting a cast invariant, implementing a scene not in product.md, adding an entity with no cast entry, violating style. Severity: invariant > undocumented > style.
- Code vs design (when `design.md` exists): what shipped against what design says across UI, functionality, data shape, API, MCP surface, and how it works. Severity `design`, between undocumented and style.
- Rules vs code: scenes and cast with no implementation (still fictional).
- RFCs vs rules: accepted RFCs whose `adds` don't exist; `contradicts` accepted without `supersedes`; rules with no decision and no `[axiom]`.
Read the files the cast references first; no index in v0. Cap 10 findings unless asked, highest severity first. One proposal per finding: update rules, update code, or record a decision. Never edit silently. Append to `storyboard/continuity.log`: `YYYY-MM-DD <n> findings (<n> invariant, <n> undocumented, <n> style, <n> fictional, <n> rfc)`.

**handoff**: refuse unless `storyboard/review.log` has a clean entry for the current spec commit (user override, or the review cap reached: then the README lists open findings by bead id). Write/refresh `storyboard/README.md` for the building agent (skeleton in templates.md): read product.md in section order, then decisions.md, then `rfcs/` filtered to `accepted`; build only what rules and accepted RFCs say; if uncovered, write an RFC and stop rather than guess; append nothing to decisions.md without the user; open questions = `bd list --type decision`. Nothing else is assembled. Not `/handover` (absence handover).

**compact**: `python3 ~/.claude/skills/storyboard/scripts/compact.py --dry-run`, then without. Shrinks a house `DECISIONS.md` to the ≤5-line form; each entry's full text goes into a closed `decision-record` bead (existing reused). Refuses on uncommitted changes to the file (git history is the undo). Run after a build slice ships or past ~300 lines. Then read the file once, add the cross-refs the script cannot infer (an entry pointing at a later `§`), commit.

## Interrogation

- One question at a time. 2-3 concrete options + "something else" where the space is known; open questions where not. AskUserQuestion for discrete options, plain prompt otherwise.
- Eliminate branches: "one org per user or many?" over "tell me about users."
- Restate in one line, in the user's words, before writing.
- "I don't know yet" → `TODO(decide)`; don't nag this session, `status` surfaces it.
- Answer contradicts an earlier rule: push back once, naming rule + decision; then defer and log a superseding decision.
- Never invent details to fill a section. Blank beats plausible.
- Edge-of-frame questions, once per section in Structure and Scenes (bank in questions.md): what feeds back into the input; what the first run on an empty system does; what happens when a one-to-one becomes many. The author will not raise these unprompted.
- After a scripted rewrite of a section, re-read the whole section before saving; patching only the sentences you remember is how stale text survives.
- Never write a decision the user did not explicitly confirm.

## Triggering etiquette

- Feature/change proposed in a repo with a product file: offer `rfc` in one line; run if accepted.
- Greenfield "build X" bigger than a script: offer to storyboard once, one sentence; if declined, build and don't offer again this session.
- "Does the code still match?" → `continuity`; "is this allowed?" → `rfc` classification only; "what did we decide about X?" → grep decisions.md.
- Bug fixes: stay out.
- Building from a tracker issue (beads, Jira): check the change against rules and design as it lands, not weeks later. Settled a question the docs don't answer → `decide`; contradicts a rule → `rfc`; merely implements an existing rule → neither. Cite the decision where the repo cites them (in code, or on the rule), and name the `§N` in the close note.

## Writing rules for product.md

- Normative only outside `## Context`: "A Thing has exactly one edit URL and no account", not "users can edit their thing." Flag descriptive sentences when touching a section.
- Rule with no decision ref: self-evident → `[axiom]`; else unexamined → `decide`. Ask which.
- Scene naming a cast member with no `###` under Cast = warning; add the entry or fix the scene.
- Headings fixed per section so agents can locate them and diffs stay readable.
