# Templates

Exact skeletons for the three artifacts and the hand-off README. Headings are fixed: agents locate sections by them and diffs stay readable. Two dialects; `status.py` reports which one a repo uses. Never mix them in one repo.

## Dialect summary

| | `spec` (default for new repos) | `house` (athing.link style) |
|---|---|---|
| Files | `product.md`, `decisions.md`, `rfcs/` | `PRODUCT.md`, `DECISIONS.md`, `rfcs/`, `rfcs/README.md` index |
| Decision id | `D-014`, heading `## D-014 — Title` | `§14`, heading `## 14. Title — **choice**` |
| Rule reference | `… no account. [D-014]` | `… no account (DECISIONS.md §14)` or `(§14)` |
| Axiom | `[axiom]` | `[axiom]` |
| Decision mutability | Append-only; `status: superseded by D-031` | Amended in place: `_(Amended YYYY-MM-DD: …)_` or `_(Rewritten YYYY-MM-DD. …)_` note at the top of the section, body edited |
| RFC header | YAML frontmatter | Bullet list: Status, Author, Date, Depends on; then `Sketch: … Verdict: **…**` |
| RFC status values | draft, proposed, accepted, rejected, withdrawn | Draft, Accepted YYYY-MM-DD (Recorded as §N), Refused, Withdrawn |
| Accepted RFC | Fold into product/decisions; RFC stays as history with `adds` | Fold into DECISIONS §N; status line and README row name the § |

Whichever dialect, the classification (`within` / `extends` / `contradicts`) and the gate are identical. In `house`, put `classification` and `supersedes` as extra header bullets (`- **Classification**: contradicts`, `- **Supersedes**: §14`) so `status.py` can check the gate.

---

## product.md

```markdown
# <Product name>

## Context

<Descriptive prose is allowed only here: what exists today, where the idea came from, links.>

## Premise

- **Problem**: <one sentence, the pain in the user's words>. [D-001]
- **For**: <who exactly; who is explicitly not the audience>. [D-002]
- **Wedge**: <the one thing done so well that nothing else matters for v1>. [D-003]
- **Non-goals**: <bullet per non-goal, each a rule: "v1 has no accounts">. [D-004]
- **v1 is done when**: <checkable statements>. [D-005]

## Structure

- **Bounded contexts**: <name each; one line on what it owns>. [D-nnn]
- **Data flow**: <from where to where, what crosses each boundary>. [D-nnn]
- **External systems**: <each, and what we trust it for>. [D-nnn]
- **Trust boundaries**: <what is authenticated, what is public, what is a capability>. [D-nnn]
- **Architectural bets**: <the choices that cannot be retrofitted, each with its decision>. [D-nnn]

## Cast

### <Entity or service name>

- **Owns**: <data / responsibility it alone holds>. [D-nnn]
- **Exposes**: <surface: routes, methods, events>. [D-nnn]
- **Invariants**: <"would never" statements, one per line>. [D-nnn]
- **Lifecycle**: <created when, changes how, dies when>. [D-nnn]
- **Relationships**: <cast members it references and how>. [D-nnn]

## Scenes

### <Scene name, a verb phrase>

- **Actor**: <cast member or human role>
- **Trigger**: <what starts it>
- **Happy path**: <numbered steps>
- **Failure paths**: <each: condition → what the actor sees / what the system does>
- **Acceptance**: <checkable criteria, one per line; each should map to a test>
- **Cast involved**: <names from Cast; each must have a ### above>

## Style

- **Stack**: <languages, runtimes, frameworks; versions if they matter>. [D-nnn]
- **Patterns to use**: <…>. [D-nnn]
- **Patterns to avoid**: <…>. [D-nnn]
- **Testing**: <what must have a test, what kind, where>. [D-nnn]
- **Naming**: <…>. [axiom]
- **Errors and logging**: <…>. [D-nnn]
```

Required fields per section (a section is complete when every one is a rule, a `[D-nnn]`/`§N` reference or `[axiom]`, with no `TODO(decide)`):

| Section | Required |
|---|---|
| Premise | Problem, For, Wedge, at least one Non-goal, v1-done |
| Structure | Bounded contexts, Data flow, Trust boundaries, at least one bet (External systems may be "none") |
| Cast | At least one entry; each entry has Owns, Invariants, Lifecycle |
| Scenes | At least one scene; each has Actor, Trigger, Happy path, at least one Failure path, Acceptance, Cast involved |
| Style | Stack, Testing (rest may be `[axiom]` one-liners) |

`house` dialect PRODUCT.md keeps its own headings (Platform, Users, Product Purpose, Positioning, Operating Context, Capabilities and Constraints, Brand Commitments, Evidence on Hand, Product Principles, Accessibility). Map: Premise ≈ Users + Product Purpose + Positioning; Structure ≈ Capabilities and Constraints; Cast/Scenes live in `use-cases.md` and the test suite; Style ≈ AGENTS.md. `status.py` reports completeness for those headings instead. Do not restructure an existing PRODUCT.md into the five sections unless asked.

---

## decisions.md entry

### `spec`

```markdown
## D-014 — Edit URL is the only credential
date: 2026-08-11
status: active
supports: product.md#cast-thing, product.md#premise
chosen: a capability URL per Thing; no accounts, no email
rejected: magic-link accounts; anonymous + optional claim
reasoning: <bead id>            # no .beads/: a one-line why instead
refused: <optional; things this decision keeps out even if asked later>
tear out if: <optional; the observation that would make this decision wrong>
```

`status` is exactly `active` or `superseded by D-031`. Ids are zero-padded to three digits and never reused. Five to seven lines; the argument, evidence and history are on the bead. The file header:

```markdown
# Decisions

_Outcomes only; the reasoning is the bead each entry names. Never edit an entry's meaning; supersede it. Where anything else disagrees, this file wins._
```

### `house`

```markdown
## 14. Edit URL is the only credential — **a capability URL per Thing**

Decided 2026-08-11. Reasoning: proj-a3f2. See §20 for the claim flow.
**Refused:** magic-link accounts, anonymous + optional claim.
**Tear out** if <observation>.
```

At most five lines after the heading. An entry is rewritten to current truth when a later decision changes it (the bead keeps the old text and a dated note); no `_(Amended …)_` chains. Without `.beads/`, the "Reasoning:" line is one sentence of why. Repos that predate this form may still carry long entries and amendment notes; `compact` converts them.

---

## RFC

### `spec`: `rfcs/NNNN-slug.md`

```markdown
---
id: RFC-0007
title: Link bundles
status: draft            # draft | proposed | accepted | rejected | withdrawn
classification: within   # within | extends | contradicts
touches: [product.md#cast-thing, D-014]
supersedes: []           # required non-empty when classification is contradicts
adds: []                 # required non-empty when accepted with extends or contradicts
date: 2026-09-09
---

# RFC-0007: Link bundles

## Classification

<One paragraph: why within/extends/contradicts, naming the exact rules and decisions. For contradicts: what would have to be superseded and why the earlier decision no longer holds.>

## Motivation

## Proposal

## Changes to product.md

<Rules added or edited, quoted as they will read.>

## What this does not change

## Acceptance criteria

<Checkable, one per line.>
```

### `house`: `rfcs/NNNN-slug.md`

```markdown
# RFC 0043: <Title>

- **Status**: Draft
- **Author**: <name>
- **Date**: 2026-09-09
- **Classification**: within | extends | contradicts
- **Depends on**: DECISIONS.md §5 (<why>), §9 (<why>), PRODUCT.md (<clause>)
- **Supersedes**: §14        (only when contradicts)

This does not amend `DECISIONS.md` until accepted.

Sketch: <one concrete scene in two or three sentences>. Verdict: **fits, as … / extends … / contradicts §14 because …**

## Summary
## Scene
## Proposal
## What stays refused
## Tests that lock it
```

On acceptance the Status line becomes `Accepted 2026-09-12. Recorded as DECISIONS.md §62.` and the README row gets the §.

### `house`: `rfcs/README.md` row

```markdown
| [0043](0043-slug.md) | <Title> | Draft | |
```

---

## storyboard/README.md (written by `handoff`)

```markdown
# Building from this repo

This repo is the spec. Read in this order, then build.

1. `product.md` (or `PRODUCT.md`), top to bottom: Premise, Structure, Cast, Scenes, Style. Everything outside `## Context` is a rule.
2. `decisions.md` (or `DECISIONS.md`): why each rule has its shape. Where anything disagrees, this file wins.
3. `rfcs/` filtered to status `accepted`. Anything else is not built.

Rules for the building agent:

- Build only what the rules and accepted RFCs say. Acceptance criteria under each Scene are the tests.
- If something you need is not covered, write an RFC (`rfcs/NNNN-slug.md`, status `draft`) and stop. Do not guess.
- Never append to `decisions.md` without the user confirming the decision in one line.
- Cite the decision in code comments where a rule shaped the code: `// D-014` / `// DECISIONS.md §14`.
- When code and rules disagree, run `/continuity` rather than editing either silently.

Open items right now: <count> `TODO(decide)`, <count> draft RFCs. See `/storyboard` for the live list.
```
