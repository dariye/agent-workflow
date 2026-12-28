# Example: adding `--overwrite` to a tool that promises never to overwrite

A fictional CLI, `tally export`, writes reports to files. Read the files in this order:

1. [`product.md`](product.md): the rule that export never overwrites a file without `--overwrite` and a confirmation. Before RFC 0004 it had no exception.
2. [`rfcs/0004-overwrite-flag.md`](rfcs/0004-overwrite-flag.md): the proposal, first drafted by one agent, then accepted in a separate commit by another, which rewrote the rule and decision §2.
3. [`decisions.md`](decisions.md): §2 records why refusing stayed the default, why the flag was allowed and what it replaced.
4. [`.handoff/`](.handoff/): what the delivery flow produced. `brief.md` and `plan.md` from the Claude lead, `plan-review.md` from Codex, then `review.md` from the Claude reviewer of the Codex build. In a real repo `.handoff/` is git-ignored; it's checked in here so you can read it.

The commits a real run leaves look like this:

```text
a1c3f0e  rfc 0004: draft --overwrite flag            Co-Authored-By: Claude Sonnet   Run: r-17
b72d9e1  rfc 0004: accept, rewrite the rule and §2       Co-Authored-By: Codex           Run: r-18
c90e44a  export: add --overwrite with confirmation     Co-Authored-By: Codex           Run: r-19
d01f7b2  export: refuse --overwrite on a directory     Co-Authored-By: Codex           Run: r-19   (review fix)
```

[`precedent.toml`](precedent.toml) lets [precedent](https://github.com/dariye/precedent) check that every `§` and RFC number in `product.md`, `decisions.md` and `rfcs/` points at something. Run `precedent check` in this folder, or `scripts/check-example` from the root.

One session drafted the RFC. Codex accepted it in session r-18 and built it in a separate session, r-19. Claude reviewed the build.
