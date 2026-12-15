# Question bank

Grouped by section, in the order the outline is built. Each question names what it **eliminates**: a good question closes a branch, a bad one opens a topic. Ask one at a time; offer two or three concrete options plus "something else" where the space is known. Roughly six per session, then write.

Every answer becomes: one restated line for confirmation → one decision entry (chosen / rejected / why) → the rule it supports with the reference attached.

## Premise (ask before anything technical)

| Question | Eliminates | Typical options |
|---|---|---|
| Who is the first user, by name if possible, and what are they doing when they reach for this? | "everyone"; abstract personas | a person you know / a role in a known team / a segment |
| What do they do today instead? | building something nobody is switching from | a chat thread / a spreadsheet / an existing product / nothing |
| What is the one thing v1 must do so well that nothing else matters? | feature lists | pick from the user's own list |
| What is deliberately **not** in v1 even though people will ask? | scope creep by default | accounts / notifications / payments / mobile / admin |
| How will you know v1 is done? Name one observable thing. | endless v1 | "N real users did X" / a URL on a clipboard / a passing scenario suite |
| Who is explicitly not the audience? | serving two masters | consumers vs teams / hobbyists vs professionals |

Stop here if the user only wanted the premise sharpened. The Premise alone is a useful artifact.

## Structure

| Question | Eliminates | Typical options |
|---|---|---|
| How many bounded contexts does v1 have, and what does each own? | one big ball / premature microservices | one / two or three named / "same as the cast" |
| Where does data live and who can reach it? | ambiguous storage story | one store / per-tenant object / client-only |
| What external systems does v1 depend on, and what happens when each is down? | silent dependencies | none / list; per item: fail closed / degrade / queue |
| What is public, what needs auth, what is a capability (knowing the URL is the right)? | undefined trust | public / capability URL / account-gated |
| Which choice can never be retrofitted? (URL shape, id scheme, storage engine, tenancy) | reversible-looking irreversibles | name the bet, record it as a decision now |
| One tenant per user, or many? | data-model rework | one / many / no tenant concept |
| Where does this system's own output re-enter its input (its commits, its files, its events)? What excludes it? | self-triggering loops | excluded by path / by author / by marker / nothing (say why safe) |
| First run on an empty system: no data, no cursor, no prior output. What exists after it? | undefined bootstrap | a bootstrap scene / a manual step named in the hand-off / nothing needed (say why) |
| How often does anything periodic run, and what waits on it? | undefined cadence | a number with a unit; or "event-driven, never periodic" |

## Cast (one entity at a time)

| Question | Eliminates | Typical options |
|---|---|---|
| Name the nouns in the premise. Which are entities, which are just fields? | over-modelling | entity / field of another / not in v1 |
| For `<X>`: what does it own that nothing else may write? | shared mutable state | list |
| For `<X>`: what would it never do? Finish "X would never …" three times. | undocumented invariants | never expose Y / never outlive Z / never accept unauthenticated W |
| For `<X>`: how is it created, how does it change, how does it die? | immortal data | explicit lifecycle; TTL / manual / never |
| For `<X>`: which other cast members may it reference, and does it own them or point at them? | tangled relationships | owns / references / none |
| Two `<X>` with the same name: same thing or collision? | identity ambiguity | same / collision, last write wins / collision, refuse |

## Scenes (one journey at a time)

| Question | Eliminates | Typical options |
|---|---|---|
| Who starts it and what did they just do? | vague triggers | human role / cast member / timer |
| Walk the happy path in five steps or fewer. Where does it end? | sprawling flows | numbered steps |
| Name the first thing that goes wrong. What does the actor see? | silent failure | error copy / fallback / retry / nothing, by design |
| Second failure: what if the external system is down or slow? | unhandled dependency | fail closed / degrade / queue |
| What is the checkable statement that says this scene works? | untestable acceptance | "given / when / then" lines |
| Which cast members are involved? Any not yet in Cast? | phantom entities | list; add cast entry or drop |
| Every "one X per Y" in this scene: what happens when there are two? | cardinality breaks | one wins (which) / N of them / refuse |
| Every value this scene writes: does it exist at the moment it is written? (a merge commit before the merge, an id before the insert) | unknowable-at-time facts | use what exists then / compute after / content hash |
| Does this scene's result trigger another scene? Which, and does that one trigger this one back? | scene loops | none / named scene / loop, broken by <rule> |

## Style

| Question | Eliminates | Typical options |
|---|---|---|
| Stack, with versions that matter. | agent picks its favourite | user's list |
| What must always have a test, and what kind? | untested surface | every scene / every invariant / units only |
| Patterns to avoid because they burned you before? | repeat mistakes | list |
| Naming: files, routes, database columns, copy voice. | inconsistent drift | conventions or `[axiom]` |
| What does an error look like to the user and in the log? | ad hoc errors | shape and destination |
| Anything the agent may never introduce (a dependency, a service, a third-party script)? | supply-chain surprises | list |

## Before declaring ready (asked by `review`, not by the author)

| Question | Eliminates |
|---|---|
| Do any two rules about the same cast member disagree? Read every `###` twice: once for what it does, once for what it never does. | contradictions between sections |
| Which sentences use words from a design that a decision has since superseded? | stale text after a pivot |
| Which numbers lack a unit, tokenizer, cadence, or owner? Which "owner" fields have no rule for who fills them? | vague constants |
| Which failure path names a state ("pending", "flagged", "refused") that no scene ever leaves? | dead-end states |

## Follow-ups that apply in any section

- **Vague answer**: "Pick one for v1; we can supersede it later with an RFC." Then offer the two most likely.
- **"I don't know yet"**: write `TODO(decide): <question>` in the section, move on, do not return to it this session.
- **Answer contradicts an earlier rule**: "That conflicts with <rule> [D-nnn], which chose <X> because <why>. Keep <X>, or supersede it?" Once. Then do what the user says and log a superseding decision.
- **Answer is a feature, not a rule**: rewrite it as a normative sentence and read it back: "So the rule is: a Thing has exactly one edit URL. Right?"
- **Answer sounds plausible but the user is guessing**: mark it `TODO(decide)`; blank beats plausible.
