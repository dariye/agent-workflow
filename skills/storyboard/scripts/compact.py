#!/usr/bin/env python3
"""storyboard compact: shrink a house-dialect DECISIONS.md to outcomes, moving each entry's
full text into a closed `decision` bead.

For every `## N. Title — **choice**` entry:
  1. A bead is created (`bd create "§N Title" --type decision -l decision-record
     --external-ref "§N" --body-file …`) holding the entry as it stands, and closed. An
     existing closed bead whose external ref is §N is reused, not duplicated.
  2. The entry is rewritten to at most five lines: the heading unchanged, one line
     "Decided <date>. Reasoning: <bead id>.", then any **Refused:** and **Tear out** lines
     kept verbatim. Everything else (body prose, amendment notes) lives in the bead.

The date is the first YYYY-MM-DD found in the entry, else --date (today). The file header
above the first entry is kept and a one-line "_Compacted <date> …_" note is appended to it.

Refuses to run when DECISIONS.md has uncommitted changes (so git history is the undo) unless
--force. --dry-run prints the result and creates no beads.

Usage: compact.py [--root DIR] [--date YYYY-MM-DD] [--dry-run] [--force] [--label LABEL]
Stdlib only; shells out to `bd` and `git`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

RE_ENTRY = re.compile(r"^## (\d+)\. ", re.M)
RE_DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
RE_KEEP = re.compile(r"^\*\*(Refused|Tear out)\b", re.I)


def sh(args: list[str], cwd: str, check: bool = True) -> str:
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"{' '.join(args)}: {p.stderr.strip() or p.stdout.strip()}")
    return p.stdout


def existing_beads(root: str) -> dict[str, str]:
    """§N -> bead id for closed decision beads that record an entry."""
    out: dict[str, str] = {}
    try:
        beads = json.loads(sh(["bd", "list", "--type", "decision", "--status", "closed", "--json", "--limit", "0"], root) or "[]")
    except (RuntimeError, json.JSONDecodeError):
        return out
    for b in beads:
        for key in ("external_ref", "externalRef", "title"):
            m = re.search(r"§\s?(\d+)", str(b.get(key) or ""))
            if m:
                out.setdefault(f"§{int(m.group(1))}", b.get("id", ""))
                break
    return out


def keep_lines(body: str) -> list[str]:
    """Blocks starting with **Refused** or **Tear out**, each joined to one line. A block ends
    at a blank line, at the next **bold** line, or at a 'Decided …' line, so the function is
    the same on the long form (paragraphs) and on its own compact output (no blank lines)."""
    kept: list[str] = []
    cur: list[str] = []
    def flush():
        if cur:
            kept.append(" ".join(" ".join(cur).split()))
            cur.clear()
    for line in body.splitlines():
        s = line.strip()
        if RE_KEEP.match(s):
            flush()
            cur.append(s)
        elif cur and s and not s.startswith("**") and not s.startswith("Decided ") and not s.startswith("_("):
            cur.append(s)
        else:
            flush()
    flush()
    return kept


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.getcwd())
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--label", default="decision-record")
    a = ap.parse_args()
    root = os.path.abspath(a.root)

    path = next((os.path.join(root, n) for n in os.listdir(root) if n.lower() == "decisions.md"), None)
    if not path:
        print("no DECISIONS.md here", file=sys.stderr)
        return 2
    if os.path.basename(path) != "DECISIONS.md":
        print("compact supports the house dialect (DECISIONS.md with '## N. Title — **choice**') only", file=sys.stderr)
        return 2
    text = open(path, encoding="utf-8").read()
    if not RE_ENTRY.search(text):
        print("no '## N. ' entries found", file=sys.stderr)
        return 2
    if not a.dry_run and not a.force:
        if sh(["git", "status", "--porcelain", "--", os.path.basename(path)], root, check=False).strip():
            print("DECISIONS.md has uncommitted changes; commit first so git history is the undo (or --force)", file=sys.stderr)
            return 3
    if not a.dry_run and not os.path.isdir(os.path.join(root, ".beads")):
        print("no .beads/ here; run `bd init` first", file=sys.stderr)
        return 2
    if not a.dry_run and not shutil.which("bd"):
        print("bd not on PATH", file=sys.stderr)
        return 2

    parts = RE_ENTRY.split(text)
    header = parts[0].rstrip()
    if "_Compacted " not in header:
        header += f"\n\n_Compacted {a.date}: each entry is the outcome; the reasoning and history live in the closed `decision` bead it names (`bd show <id>`). Long form in git history before this commit._\n"
    existing = {} if a.dry_run else existing_beads(root)
    entries_out, created, reused = [], 0, 0
    tmpdir = tempfile.mkdtemp(prefix="storyboard-compact-")
    lines_before = text.count("\n")

    for i in range(1, len(parts), 2):
        n = int(parts[i]); chunk = parts[i + 1]
        title, _, body = chunk.partition("\n")
        title, body = title.strip(), body.strip()
        ref = f"§{n}"
        m = RE_DATE.search(body)
        date = m.group(1) if m else a.date
        if a.dry_run:
            bid = "<bead>"
        elif ref in existing:
            bid, reused = existing[ref], reused + 1
        else:
            short = re.sub(r"\s+—\s+\*\*.*\*\*\s*$", "", title)[:110]
            f = os.path.join(tmpdir, f"{n:03d}.md")
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(f"# {ref}. {title}\n\nDecision record as it stood on {a.date}, moved from DECISIONS.md when the file was compacted. The outcome stays in DECISIONS.md {ref}; this bead holds the reasoning, refusals and amendment history.\n\n{body}\n")
            out = sh(["bd", "create", f"{ref} {short}", "--type", "decision", "-l", a.label,
                      "--external-ref", ref, "--body-file", f], root)
            mm = re.search(r"\b([a-z0-9]+-[a-z0-9]{2,})\b", out)
            if not mm:
                print(f"could not read the bead id for {ref}: {out.strip()}", file=sys.stderr)
                return 1
            bid = mm.group(1)
            sh(["bd", "close", bid, "--reason", f"decided {date}; recorded as {ref}"], root)
            created += 1
        lines = [f"## {n}. {title}", "", f"Decided {date}. Reasoning: {bid}."] + keep_lines(body)
        entries_out.append("\n".join(lines))

    result = header.rstrip() + "\n\n" + "\n\n".join(entries_out) + "\n"
    if a.dry_run:
        sys.stdout.write(result)
        print(f"\n--- dry run: {len(entries_out)} entries, {lines_before} -> {result.count(chr(10))} lines, no beads created", file=sys.stderr)
        return 0
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(result)
    print(f"compacted {len(entries_out)} entries: {lines_before} -> {result.count(chr(10))} lines; beads created {created}, reused {reused}")
    print("next: read the file, add cross-references where an entry points at a later §, then commit")
    return 0


if __name__ == "__main__":
    sys.exit(main())
