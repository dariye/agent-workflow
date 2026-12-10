# Review

Rules vs rules. Run before `handoff`, whenever `ready_for_build` first turns true, and after any iteration that edited more than one section. Read only; every finding ends in a `decide` topic, never an edit.

## Who reads

Not the author session. Spawn a fresh general-purpose subagent with no conversation context and give it: the repo path, the dialect, this file's "Standing questions" and "Report format", and nothing else. The author session wrote the text and reads what it meant; the reviewer must read what it says.

## What the reviewer reads

1. `product.md` (or `PRODUCT.md`) whole, top to bottom, once.
2. Every `###` under Cast a second time, in pairs: each entry's Owns/Exposes against its own Invariants, then against every Scene that names it.
3. `decisions.md` only to check that a superseded decision's rule text no longer reads as before.
4. `rfcs/` only for `accepted` and `proposed`: does product.md already contain what they say, and only that.

## Standing questions

| Question | Severity if the answer is bad | What to look for |
|---|---|---|
| Do two rules about the same cast member disagree? | **1 contradiction** | "owns committing back" vs "never pushes"; a scene step that a cast invariant forbids; a Style path that no cast entry writes. |
| Is a value referenced before it can exist? | **1 contradiction** | A render that names the merge commit it will later be merged as; an id used before its insert; a cursor compared to a future HEAD. |
| Where does the system's output re-enter its input, and what excludes it? | **2 loop** | Its own commits, files, events, PRs, emails pulled back in as new changes. If nothing excludes them, say what the loop generates on every cycle. |
| Does scene A's result trigger scene B, and B trigger A? | **2 loop** | Follow each scene's last step into the trigger of every other scene. |
| What does the first run on an empty system do? | **3 gap** | No data, no cursor, no prior output, no first entity. Which cast lifecycle says who creates the first instance, and does any scene run it? |
| Which "one X per Y" breaks when there are two? | **3 gap** | One diff → one edit → one file, when a change touches two topics. One owner per line when a line is proposed by a machine. |
| Which failure path lands in a state no scene leaves? | **3 gap** | "pending", "flagged", "refused", "draft" with no path out. |
| Which sentences use words from a superseded design? | **4 stale** | Compare vocabulary in rules against the `chosen` text of superseded decisions: dashboard, hook, trailer, whatever the pivot left behind. |
| Which numbers or fields have no unit, tokenizer, cadence, or filler? | **5 vague** | "2,000 tokens" without a tokenizer; "next alarm" without a period; "owner" without a rule for who fills it. |

Severity order is fixed. Cap 12 findings; when capping, say how many of each severity were dropped. Report only what you can quote: two rule sentences for a contradiction, the rule and the missing rule for a gap. A suspicion with no quote goes in one closing sentence.

## Report format

```
## Review — <date> — <commit> — <n> findings (<n> shown)

### 1. <one-line title>  [contradiction]
Rule A: "<quoted>" (<section>#<anchor>, D-nnn)
Rule B: "<quoted>" (<section>#<anchor>, D-nnn)
Decide: <one-line topic for `decide`, with the two obvious options>

### 2. <title>  [loop]
Output: "<quoted rule producing it>"
Input: "<quoted rule consuming it>"
Excluded by: nothing found
Decide: <topic>

…
Clean: <yes | no>   (yes only when no finding is severity 1–3)
Dropped by cap: <n> stale, <n> vague
```

The caller appends one line to `storyboard/review.log`:

```
2026-09-10 8830b65 9 findings (2 contradiction, 1 loop, 5 gap, 0 stale, 1 vague) clean=no
```

## After the review

The caller, in the author session:

- For each finding of severity 1–3: write `TODO(decide): <title>` into product.md at the rule it concerns, or run `decide` on it now if the user is present. Either way `ready_for_build` goes false until resolved.
- Severity 4: fix the wording in the same commit, no decision needed, unless the stale words hide a real disagreement (then it is severity 1).
- Severity 5: `decide` or `[axiom]`, the user picks.
- Commit: `storyboard: review — <n> findings → TODO(decide)`.
- Re-run `review` after the fixes; `handoff` needs a clean line for the current commit.
