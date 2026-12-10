# Continuity

Three directions, run in this order. Read only; every finding ends in a proposal, never an edit. Cap at ten findings unless the user asks for more; when capping, say how many were dropped and of which severity.

## 0. Setup

1. `python3 ~/.claude/skills/storyboard/scripts/status.py --json` → dialect, cast list, scene list, `files.design` and `design_sections`, RFC table, gate violations (direction 3 is mostly done here).
2. Build the **cast map**: for each Cast entry (or, in `house` dialect, each noun in Capabilities and Constraints / `use-cases.md`), find its code. Start from names: `grep -ril <entity>` over `src/`, schema files, route files. Record `entity → [files]`. No index for v0; if the repo is too big to read the referenced files, say so and ask which context to scan.
3. Build the **scene map**: for each Scene, find the route/handler/test that implements it. Acceptance criteria lines are the search terms; test names are the best evidence.
4. Read `git log --since=<last continuity run> --stat` (date from `storyboard/continuity.log`, or the last 30 commits) to focus on what moved.

## 1. Code vs rules

Walk the cast map, then the scene map, then Style. Report code that:

| Finding | Severity | How to spot |
|---|---|---|
| Contradicts a cast **invariant** ("would never") | **1 invariant** | Invariant says never X; code path does X. Quote both: the rule with its decision ref, the file:line. |
| Implements a **scene not in product.md** | **2 undocumented** | A route, command, or UI action with no Scene naming it. |
| Adds an **entity with no cast entry** | **2 undocumented** | A table, class, Durable Object, service, or type that persists or is exposed, with no `###` under Cast. |
| Violates **Style** | **3 style** | Forbidden pattern or dependency present; a scene without the test Style demands; naming drift. |

Severity order is fixed: 1 > 2 > 3. Within a level, order by how recently the code changed. Do not report style findings if the cap is already reached by 1 and 2.

Confidence: only report a finding you can point at with a file and line. A suspicion without a location goes in one closing sentence, not a finding.

## 1b. Code vs design

Only when `design.md` exists (`files.design` in the status JSON). Design says how the thing looks and behaves; this direction asks whether what shipped still matches. Severity **design**, below undocumented and above style.

| Dimension | How to spot |
|---|---|
| **UI** | A view, card, column, empty state or piece of wording that design describes and the templates do not render — or renders differently. Design's own words are the search terms. |
| **Functionality** | An interaction design specifies (what a click does, what sorts, what is hidden behind "show all") behaving otherwise in the handler. |
| **Data** | A field design shows to the reader with no column or query behind it; a column the reader sees that design never mentions. |
| **API** | A route, parameter or response shape that design or product describes differently from the handler; an endpoint no artifact names. |
| **MCP** | Tools exposed to agents that no artifact names, or a described tool that is missing; the tool list is a public surface like any route. |
| **How it works** | The mechanism design explains — order of operations, what runs on a schedule, what is cached — contradicted by the code. This is where ordering constraints recorded as decisions get checked. |

One finding per divergence, quoting design's sentence and the file:line. Design prose is descriptive by nature, so only report a divergence a reader would notice; "the wording differs slightly" is not a finding.

## 2. Rules vs code

Still fictional: Scenes and Cast members with no implementation found in step 0. Report as one finding per scene or cast member, severity **fictional** (listed after code-vs-rules findings). Distinguish "no code at all" from "code but no test for the acceptance criteria". A scene that is deliberately post-v1 should be marked `TODO(build)` in product.md rather than reported every run; propose that marking.

## 3. RFCs vs rules

`status.py` computes these. Report each as severity **rfc**, above style but below undocumented:

- Accepted RFC whose `adds` names a decision or rule that does not exist.
- `contradicts` RFC with status `accepted` and empty `supersedes`.
- RFC with `supersedes: D-nnn` where D-nnn is still `active`.
- RFC referencing a decision or `product.md#anchor` that does not exist.
- Rule with no decision reference and no `[axiom]` (outside `## Context`).
- Decision marked superseded whose supporting rule still reads as before (check the rule cites the new decision).
- In `house`: README row status disagrees with the RFC's Status line; accepted RFC whose Status names a § that does not exist.

## Report format

```
## Continuity — <date> — <n> findings (<n> shown)

### 1. <one-line title>  [invariant]
Rule: <quoted rule> (<D-nnn / §N>)
Code: <path:line> — <what it does>
Proposal: update code | update rules | record decision — <one sentence>

### 2. …
```

Then:

```
Not scanned: <contexts/dirs skipped and why>
Dropped by cap: <n> style, <n> fictional
Next: <one command>
```

Append to `storyboard/continuity.log` (create if missing):

```
2026-09-09 7 findings (1 invariant, 2 undocumented, 1 design, 1 rfc, 2 fictional, 1 style)
```

## Proposals

Exactly one of three per finding, phrased as the diff the user would approve:

- **Update the rules**: the code is right, the spec drifted. Quote the new rule sentence; it needs a decision, so pair with `decide`.
- **Update the code**: the rule is right. Name the file and the change in one sentence.
- **Record a decision**: neither is obviously right; both are defensible. Propose `decide <topic>` with the two options as chosen/rejected candidates.

Never apply any of them inside `continuity`. If the user picks, hand off to `decide`, `rfc`, or a normal edit, in that order of preference for rule changes.
