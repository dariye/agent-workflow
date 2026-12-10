#!/usr/bin/env python3
"""storyboard status: parse product/decisions/rfcs, compute completeness, check the RFC gate.

Supports two dialects:
  spec  : product.md / decisions.md ("## D-014 — Title", refs "[D-014]"), RFCs with YAML frontmatter
  house : PRODUCT.md / DECISIONS.md, refs "§14", RFCs with bullet headers. Two spellings of a
          decision heading are read: "## 14. Title — **choice**" and "## §14 — Title".

House product files are not all shaped alike, so the section list is detected from the file
when its headings are not the ones this script knows. A third artifact, DESIGN.md, is read
when present: how it looks and behaves, as opposed to what is true (product) and why
(decisions).

Beads (optional): when the repo has a `.beads/` directory and `bd` is on PATH, decision
beads are read (`bd list --type decision --json`). Open ones count as open questions; closed
ones whose external ref or title names a decision (`§14` / `D-014`) are the reasoning record
for that entry. A decision with no bead, or a bead with no decision, is a warning. Pass
--no-beads to skip.

Usage: status.py [--root DIR] [--json] [--no-beads]
Stdlib only. Read-only (bd is only listed, never written).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field, asdict
from typing import Optional

SPEC_SECTIONS = ["Premise", "Structure", "Cast", "Scenes", "Style"]
HOUSE_SECTIONS = [
    "Platform", "Users", "Product Purpose", "Positioning", "Operating Context",
    "Capabilities and Constraints", "Brand Commitments", "Evidence on Hand",
    "Product Principles", "Accessibility",
]
REQUIRED_FIELDS = {
    "Premise": ["Problem", "For", "Wedge", "Non-goals", "v1 is done when"],
    "Structure": ["Bounded contexts", "Data flow", "Trust boundaries", "Architectural bets"],
    "Style": ["Stack", "Testing"],
}
CAST_REQUIRED = ["Owns", "Invariants", "Lifecycle"]
SCENE_REQUIRED = ["Actor", "Trigger", "Happy path", "Failure paths", "Acceptance", "Cast involved"]

RE_DREF = re.compile(r"\[D-(\d{3,})\]")
RE_SREF = re.compile(r"§\s?(\d+)")
RE_AXIOM = re.compile(r"\[axiom\]", re.I)
RE_TODO = re.compile(r"TODO\(decide\):?\s*(.*)")
RE_SPEC_DEC = re.compile(r"^## D-(\d{3,})\s+[—-]+\s*(.+?)\s*$")
RE_HOUSE_DEC = re.compile(r"^## (\d+)\.\s+(.+?)\s*$")
# Clarity spelling: "## §14 — The sheet is read before anything guesses"
RE_HOUSE_DEC_SECTION = re.compile(r"^## §\s?(\d+)\s*[—–-]+\s*(.+?)\s*$")
RE_H2 = re.compile(r"^## (.+?)\s*$")
RE_H3 = re.compile(r"^### (.+?)\s*$")


# ---------- helpers ----------

def find_ci(root: str, name: str) -> Optional[str]:
    """Case-insensitive lookup at the root, then under docs/ (house repos keep rfcs/ there)."""
    for base in (root, os.path.join(root, "docs")):
        try:
            for entry in os.listdir(base):
                if entry.lower() == name.lower():
                    return os.path.join(base, entry)
        except FileNotFoundError:
            continue
    return None


def read(path: Optional[str]) -> str:
    if not path or not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def split_sections(text: str, level: int = 2) -> list[tuple[str, str]]:
    """Return [(heading, body)] for headings of `level` (## or ###). Body excludes deeper headings? No: keeps them."""
    pat = re.compile(r"^" + "#" * level + r" (.+?)\s*$", re.M)
    matches = list(pat.finditer(text))
    out = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out.append((m.group(1).strip(), text[start:end]))
    return out


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def field_present(body: str, name: str) -> bool:
    return re.search(r"\*\*" + re.escape(name) + r"\*\*\s*:", body, re.I) is not None


def field_text(body: str, name: str) -> str:
    m = re.search(r"\*\*" + re.escape(name) + r"\*\*\s*:\s*(.*)", body, re.I)
    return m.group(1).strip() if m else ""


# ---------- data ----------

@dataclass
class Decision:
    id: str            # "D-014" or "§14"
    title: str
    status: str        # active | superseded by ...
    supports: list[str] = field(default_factory=list)


@dataclass
class RFC:
    path: str
    id: str
    title: str
    status: str
    classification: str
    touches: list[str] = field(default_factory=list)
    supersedes: list[str] = field(default_factory=list)
    adds: list[str] = field(default_factory=list)
    header_style: str = "yaml"


@dataclass
class Report:
    root: str
    dialect: str
    files: dict = field(default_factory=dict)
    sections: dict = field(default_factory=dict)      # heading -> {present, complete, missing, todos}
    sections_source: str = "expected"                 # expected | detected (house files differ per project)
    design_sections: dict = field(default_factory=dict)
    cast: list[str] = field(default_factory=list)
    scenes: list[str] = field(default_factory=list)
    scene_cast_warnings: list[str] = field(default_factory=list)
    unreferenced_rules: list[str] = field(default_factory=list)
    descriptive_hints: list[str] = field(default_factory=list)
    todos: list[str] = field(default_factory=list)
    decisions: list[dict] = field(default_factory=list)
    rfcs: list[dict] = field(default_factory=list)
    rfc_by_status: dict = field(default_factory=dict)
    rfc_by_classification: dict = field(default_factory=dict)
    gate_violations: list[str] = field(default_factory=list)
    beads: dict = field(default_factory=dict)         # enabled, open, mapped, missing_bead, orphan_bead, error
    last_review: Optional[str] = None
    last_continuity: Optional[str] = None
    next_command: str = ""
    ready_for_build: bool = False


# ---------- beads ----------

RE_BEAD_REF = re.compile(r"(§\s?(\d+)|D-(\d{3,}))")


def bead_ref(b: dict) -> Optional[str]:
    """The decision a bead records, from its external ref or its title: '§14' or 'D-014'."""
    for key in ("external_ref", "externalRef", "external_reference", "title"):
        v = b.get(key)
        if not v:
            continue
        m = RE_BEAD_REF.search(str(v))
        if m:
            return f"§{int(m.group(2))}" if m.group(2) else f"D-{int(m.group(3)):03d}"
    return None


def empty_beads() -> dict:
    return {"enabled": False, "open": [], "mapped": 0, "missing_bead": [], "orphan_bead": [], "error": None}


def read_beads(root: str, decisions: list["Decision"]) -> dict:
    out = empty_beads()
    if not os.path.isdir(os.path.join(root, ".beads")) or not shutil.which("bd"):
        return out
    out["enabled"] = True
    try:
        # --all: bd list hides closed issues by default, and the closed ones are the records
        p = subprocess.run(["bd", "list", "--type", "decision", "--all", "--json", "--limit", "0"],
                           cwd=root, capture_output=True, text=True, timeout=30)
        beads = json.loads(p.stdout) if p.stdout.strip() else []
        if not isinstance(beads, list):
            beads = []
    except (subprocess.SubprocessError, json.JSONDecodeError, OSError) as e:
        out["error"] = f"bd list failed: {e}"
        return out
    by_ref: dict[str, str] = {}
    for b in beads:
        status = str(b.get("status", "")).lower()
        ref = bead_ref(b)
        if status in ("closed", "done"):
            if ref:
                by_ref.setdefault(ref, b.get("id", "?"))
        else:
            out["open"].append({"id": b.get("id", "?"), "title": b.get("title", ""), "status": status})
    dec_ids = {d.id for d in decisions}
    out["mapped"] = sum(1 for r in by_ref if r in dec_ids)
    out["orphan_bead"] = [f"{bid} records {r}, which is not in the decisions file"
                          for r, bid in by_ref.items() if r not in dec_ids]
    if by_ref:  # beads are in use as decision records; every decision should have one
        out["missing_bead"] = [d.id for d in decisions if d.id not in by_ref]
    return out


# ---------- decisions ----------

def parse_decisions(text: str, dialect: str) -> list[Decision]:
    out: list[Decision] = []
    for heading, body in split_sections(text, 2):
        m = RE_SPEC_DEC.match("## " + heading)
        if m and dialect == "spec":
            did = f"D-{int(m.group(1)):03d}"
            st = re.search(r"^status:\s*(.+)$", body, re.M)
            sup = re.search(r"^supports:\s*(.+)$", body, re.M)
            out.append(Decision(
                id=did, title=m.group(2),
                status=(st.group(1).strip() if st else "active"),
                supports=[s.strip() for s in sup.group(1).split(",")] if sup else [],
            ))
            continue
        m = RE_HOUSE_DEC.match("## " + heading) or RE_HOUSE_DEC_SECTION.match("## " + heading)
        if m and dialect == "house":
            status = "active"
            if re.search(r"_\(\s*(Superseded|Retired|Withdrawn)", body, re.I) or re.search(r"\bsuperseded by\b", body[:400], re.I):
                status = "superseded"
            out.append(Decision(id=f"§{int(m.group(1))}", title=m.group(2), status=status))
    return out


# ---------- rfcs ----------

def parse_list(v: str) -> list[str]:
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        v = v[1:-1]
    return [x.strip().strip("'\"") for x in re.split(r",\s*", v) if x.strip()]


def parse_rfc(path: str, text: str) -> RFC:
    rid = os.path.basename(path).split("-")[0]
    rfc = RFC(path=path, id=f"RFC-{rid}", title="", status="draft", classification="")
    fm = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if fm:
        for line in fm.group(1).splitlines():
            line = re.sub(r"\s+#.*$", "", line)  # strip trailing comments
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            k, v = k.strip().lower(), v.strip()
            if k == "id":
                rfc.id = v
            elif k == "title":
                rfc.title = v
            elif k == "status":
                rfc.status = v.lower()
            elif k == "classification":
                rfc.classification = v.lower()
            elif k == "touches":
                rfc.touches = parse_list(v)
            elif k == "supersedes":
                rfc.supersedes = parse_list(v)
            elif k == "adds":
                rfc.adds = parse_list(v)
        return rfc
    rfc.header_style = "bullets"
    h1 = re.search(r"^# (.+?)\s*$", text, re.M)
    if h1:
        rfc.title = re.sub(r"^RFC[- ]?\d+:\s*", "", h1.group(1))
    def bullet(name: str) -> str:
        m = re.search(r"^- \*\*" + name + r"\*\*\s*:\s*(.+?)(?=^- \*\*|\n\n|\Z)", text, re.M | re.S)
        return " ".join(m.group(1).split()) if m else ""
    st = bullet("Status")
    if st:
        low = st.lower()
        # House status lines are prose ("Accepted 2026-08-13. Recorded as §20", "Refused; …",
        # "MIT source accepted … self-host remains draft"). Refusal wins, then acceptance.
        if re.search(r"\b(refus|reject)", low):
            rfc.status = "rejected"
        elif "accepted" in low:
            rfc.status = "accepted"
        elif "withdrawn" in low:
            rfc.status = "withdrawn"
        elif "proposed" in low:
            rfc.status = "proposed"
        else:
            rfc.status = "draft"
        # accepted RFCs in house dialect name the § they became
        rfc.adds = [f"§{n}" for n in RE_SREF.findall(st)] if rfc.status == "accepted" else []
    cl = bullet("Classification")
    if cl:
        rfc.classification = cl.split()[0].lower()
    dep = bullet("Depends on")
    if dep:
        rfc.touches = [f"§{n}" for n in RE_SREF.findall(dep)]
    sup = bullet("Supersedes")
    if sup:
        rfc.supersedes = [f"§{n}" for n in RE_SREF.findall(sup)] or parse_list(sup)
    return rfc


# ---------- product ----------

def house_sections_for(names: list[str]) -> tuple[list[str], str]:
    """A house product file is whatever its author wrote. Use the known list when the file
    actually uses it; otherwise take the file's own headings, minus the prose ones."""
    known = [n for n in HOUSE_SECTIONS
             if any(h.lower() == n.lower() or h.lower().startswith(n.lower()) for h in names)]
    if len(known) >= 2:
        return HOUSE_SECTIONS, "expected"
    detected = [n for n in names if n.lower() not in ("context", "contents", "table of contents")]
    return (detected, "detected") if detected else (HOUSE_SECTIONS, "expected")


def analyse_product(text: str, dialect: str, rep: Report) -> None:
    sections = split_sections(text, 2)
    names = [h for h, _ in sections]
    if dialect == "spec":
        expected = SPEC_SECTIONS
    else:
        expected, rep.sections_source = house_sections_for(names)
    for exp in expected:
        body = next((b for h, b in sections if h.lower() == exp.lower() or h.lower().startswith(exp.lower())), None)
        info = {"present": body is not None, "complete": False, "missing": [], "todos": 0}
        if body is not None:
            info["todos"] = len(RE_TODO.findall(body))
            if dialect == "spec":
                if exp in REQUIRED_FIELDS:
                    info["missing"] = [f for f in REQUIRED_FIELDS[exp] if not field_present(body, f)]
                elif exp == "Cast":
                    entries = split_sections(body, 3)
                    rep.cast = [h for h, _ in entries]
                    if not entries:
                        info["missing"].append("at least one ### entry")
                    for h, b in entries:
                        miss = [f for f in CAST_REQUIRED if not field_present(b, f)]
                        if miss:
                            info["missing"].append(f"{h}: {', '.join(miss)}")
                elif exp == "Scenes":
                    entries = split_sections(body, 3)
                    rep.scenes = [h for h, _ in entries]
                    if not entries:
                        info["missing"].append("at least one ### scene")
                    for h, b in entries:
                        miss = [f for f in SCENE_REQUIRED if not field_present(b, f)]
                        if miss:
                            info["missing"].append(f"{h}: {', '.join(miss)}")
                info["complete"] = not info["missing"] and info["todos"] == 0
            else:
                info["complete"] = bool(body.strip()) and info["todos"] == 0
        rep.sections[exp] = info

    # Cross-check scenes -> cast (spec only)
    if dialect == "spec" and rep.scenes:
        cast_l = {c.lower() for c in rep.cast}
        scenes_body = next((b for h, b in sections if h.lower() == "scenes"), "")
        for h, b in split_sections(scenes_body, 3):
            involved = field_text(b, "Cast involved")
            for name in re.split(r",|;| and ", involved):
                name = name.strip().strip(".")
                if name and name.lower() not in cast_l and name.lower() not in ("none", "n/a"):
                    rep.scene_cast_warnings.append(f"Scene '{h}' names '{name}' with no Cast entry")

    # TODOs (whole file)
    rep.todos = [f"product: {t.strip()}" for t in RE_TODO.findall(text)]

    # Unreferenced rules: bullet lines outside Context with no decision ref / axiom / TODO
    for heading, body in sections:
        if heading.lower() == "context":
            continue
        for line in body.splitlines():
            s = line.strip()
            if not s.startswith(("-", "*")) or len(s) < 12:
                continue
            if RE_DREF.search(s) or RE_SREF.search(s) or RE_AXIOM.search(s) or RE_TODO.search(s):
                continue
            if dialect == "spec" and re.match(r"^[-*]\s+\*\*(Actor|Trigger|Happy path|Failure paths|Acceptance|Cast involved)\*\*", s, re.I):
                continue  # scene fields carry no decision refs by design
            if dialect == "house":
                continue  # house prose does not carry per-line refs; report only in spec
            rep.unreferenced_rules.append(f"{heading}: {s[:90]}")

    # Descriptive-sentence hints (spec only, heuristic)
    if dialect == "spec":
        for heading, body in sections:
            if heading.lower() == "context":
                continue
            for line in body.splitlines():
                if re.search(r"\b(users? can|you can|allows? users|lets? (users|people)|it is possible to)\b", line, re.I):
                    rep.descriptive_hints.append(f"{heading}: {line.strip()[:90]}")


# ---------- gate ----------

def check_gate(rep: Report, decisions: list[Decision], rfcs: list[RFC], product_text: str) -> None:
    dec_by_id = {d.id: d for d in decisions}
    anchors = {f"{os.path.basename(rep.files.get('product') or 'product.md').lower()}#{slug(h)}"
               for h, _ in split_sections(product_text, 2)} | \
              {f"{os.path.basename(rep.files.get('product') or 'product.md').lower()}#{slug(h)}"
               for h, _ in split_sections(product_text, 3)} | \
              {f"{os.path.basename(rep.files.get('product') or 'product.md').lower()}#cast-{slug(h)}"
               for h in rep.cast} | \
              {f"{os.path.basename(rep.files.get('product') or 'product.md').lower()}#scene-{slug(h)}"
               for h in rep.scenes}

    def is_dec(ref: str) -> bool:
        return bool(re.match(r"^(D-\d+|§\d+)$", ref))

    def exists(ref: str) -> bool:
        if is_dec(ref):
            return ref in dec_by_id
        return ref.lower() in anchors or ref.lower().split("#")[0] in ("product.md", "decisions.md")

    for r in rfcs:
        tag = f"{r.id} ({os.path.basename(r.path)})"
        if r.status == "accepted":
            if r.classification == "contradicts" and not r.supersedes:
                rep.gate_violations.append(f"{tag}: accepted + contradicts with empty supersedes")
            if r.classification in ("extends", "contradicts") and not r.adds:
                rep.gate_violations.append(f"{tag}: accepted + {r.classification} with empty adds")
            for a in r.adds:
                if is_dec(a) and a not in dec_by_id:
                    rep.gate_violations.append(f"{tag}: adds {a} which does not exist")
        for s in r.supersedes:
            if is_dec(s):
                d = dec_by_id.get(s)
                if not d:
                    rep.gate_violations.append(f"{tag}: supersedes {s} which does not exist")
                elif r.status == "accepted" and d.status.startswith("active"):
                    rep.gate_violations.append(f"{tag}: accepted but {s} is still active")
        for t in r.touches:
            if is_dec(t) and t not in dec_by_id:
                rep.gate_violations.append(f"{tag}: touches {t} which does not exist")
        if r.status not in ("draft", "proposed", "accepted", "rejected", "withdrawn"):
            rep.gate_violations.append(f"{tag}: unknown status '{r.status}'")
        if r.classification and r.classification not in ("within", "extends", "contradicts"):
            rep.gate_violations.append(f"{tag}: unknown classification '{r.classification}'")
        if not r.classification and r.status in ("draft", "proposed") and r.header_style == "yaml":
            rep.gate_violations.append(f"{tag}: no classification")

    # superseded decisions: does some rule cite the superseder?
    for d in decisions:
        m = re.search(r"superseded by\s+(D-\d+|§\d+)", d.status)
        if m and m.group(1) not in product_text:
            rep.gate_violations.append(f"{d.id} superseded by {m.group(1)} but no rule cites {m.group(1)}")


# ---------- main ----------

def build(root: str, use_beads: bool = True) -> Report:
    product = find_ci(root, "product.md")
    decisions = find_ci(root, "decisions.md")
    design = find_ci(root, "design.md")
    rfcs_dir = find_ci(root, "rfcs")
    dialect = "spec"
    if (product and os.path.basename(product) == "PRODUCT.md") or (decisions and os.path.basename(decisions) == "DECISIONS.md"):
        dialect = "house"
    dec_text = read(decisions)
    if dec_text and RE_HOUSE_DEC.search(dec_text.replace("\n## ", "\n## ")) and not RE_SPEC_DEC.search(dec_text):
        if re.search(r"^## \d+\.", dec_text, re.M):
            dialect = "house"
    if dec_text and re.search(r"^## §\s?\d+", dec_text, re.M):
        dialect = "house"
    if dec_text and re.search(r"^## D-\d{3,}", dec_text, re.M):
        dialect = "spec"

    rep = Report(root=root, dialect=dialect)
    rep.files = {
        "product": os.path.relpath(product, root) if product else None,
        "decisions": os.path.relpath(decisions, root) if decisions else None,
        "design": os.path.relpath(design, root) if design else None,
        "rfcs": os.path.relpath(rfcs_dir, root) if rfcs_dir else None,
        "handoff": "storyboard/README.md" if os.path.isfile(os.path.join(root, "storyboard", "README.md")) else None,
    }
    product_text = read(product)
    if product_text:
        analyse_product(product_text, dialect, rep)

    design_text = read(design)
    if design_text:
        # Design is not interrogated into required fields; it is read so continuity can ask
        # whether the built thing still looks and behaves the way this says.
        for heading, body in split_sections(design_text, 2):
            rep.design_sections[heading] = {
                "todos": len(RE_TODO.findall(body)),
                "empty": not body.strip(),
            }
        rep.todos += [f"design: {t.strip()}" for t in RE_TODO.findall(design_text)]

    decs = parse_decisions(dec_text, dialect) if dec_text else []
    rep.decisions = [asdict(d) for d in decs]

    rfcs: list[RFC] = []
    if rfcs_dir and os.path.isdir(rfcs_dir):
        for name in sorted(os.listdir(rfcs_dir)):
            if re.match(r"^\d{4}-.*\.md$", name):
                p = os.path.join(rfcs_dir, name)
                rfcs.append(parse_rfc(p, read(p)))
    rep.rfcs = [dict(asdict(r), path=os.path.relpath(r.path, root)) for r in rfcs]
    for r in rfcs:
        rep.rfc_by_status[r.status] = rep.rfc_by_status.get(r.status, 0) + 1
        key = r.classification or "unclassified"
        rep.rfc_by_classification[key] = rep.rfc_by_classification.get(key, 0) + 1

    check_gate(rep, decs, rfcs, product_text)

    rep.beads = read_beads(root, decs) if use_beads else empty_beads()
    for b in rep.beads["open"]:
        rep.todos.append(f"bead {b['id']}: {b['title']}")

    log = os.path.join(root, "storyboard", "continuity.log")
    if os.path.isfile(log):
        lines = [l.strip() for l in read(log).splitlines() if l.strip()]
        rep.last_continuity = lines[-1] if lines else None
    rlog = os.path.join(root, "storyboard", "review.log")
    if os.path.isfile(rlog):
        lines = [l.strip() for l in read(rlog).splitlines() if l.strip()]
        rep.last_review = lines[-1] if lines else None

    rep.ready_for_build = (
        bool(rep.files["product"])
        and all(i.get("present") and i.get("complete") for i in rep.sections.values())
        and not rep.todos
        and not rep.unreferenced_rules
        and not rep.gate_violations
        and not rep.scene_cast_warnings
    )
    rep.next_command = suggest(rep)
    return rep


def suggest(rep: Report) -> str:
    if not rep.files["product"]:
        return "/storyboard product <idea>  (no product file yet)"
    if rep.gate_violations:
        return "/storyboard continuity  (gate violations need attention)"
    if rep.dialect == "spec":
        for s in SPEC_SECTIONS:
            info = rep.sections.get(s, {})
            if not info.get("present") or not info.get("complete"):
                return f"/storyboard product  (resume at {s})"
    if rep.todos:
        n_beads = len(rep.beads.get("open", []))
        n_todo = len(rep.todos) - n_beads
        parts = []
        if n_todo:
            parts.append(f"{n_todo} open TODO(decide)")
        if n_beads:
            parts.append(f"{n_beads} open decision bead{'s' if n_beads != 1 else ''}")
        return f"/storyboard decide  ({', '.join(parts)})"
    if rep.unreferenced_rules:
        return f"/storyboard decide  ({len(rep.unreferenced_rules)} rules without a decision or [axiom])"
    if not rep.files["handoff"]:
        return "/storyboard handoff"
    if rep.rfc_by_status.get("draft") or rep.rfc_by_status.get("proposed"):
        return "/storyboard rfc accept <id>  (drafts waiting)"
    return "/storyboard continuity"


def render(rep: Report) -> str:
    o = []
    o.append(f"storyboard status — {rep.root}")
    o.append(f"dialect: {rep.dialect}   product: {rep.files['product']}   design: {rep.files.get('design')}   decisions: {rep.files['decisions']}   rfcs: {rep.files['rfcs']}   handoff: {rep.files['handoff']}")
    o.append("")
    o.append(f"sections ({rep.sections_source} for this project):")
    for name, info in rep.sections.items():
        mark = "✓" if info["complete"] else ("○" if info["present"] else "✗")
        extra = ""
        if info["missing"]:
            extra += "  missing: " + "; ".join(info["missing"][:4]) + ("…" if len(info["missing"]) > 4 else "")
        if info["todos"]:
            extra += f"  TODO(decide): {info['todos']}"
        o.append(f"  {mark} {name}{extra}")
    if rep.cast:
        o.append(f"cast ({len(rep.cast)}): " + ", ".join(rep.cast))
    if rep.scenes:
        o.append(f"scenes ({len(rep.scenes)}): " + ", ".join(rep.scenes))
    for w in rep.scene_cast_warnings:
        o.append(f"  ! {w}")
    if rep.todos:
        o.append("")
        o.append(f"open TODO(decide) ({len(rep.todos)}):")
        for t in rep.todos[:15]:
            o.append(f"  - {t}")
    if rep.unreferenced_rules:
        o.append("")
        o.append(f"rules with no decision ref and no [axiom] ({len(rep.unreferenced_rules)}):")
        for r in rep.unreferenced_rules[:10]:
            o.append(f"  - {r}")
    if rep.descriptive_hints:
        o.append("")
        o.append(f"possibly descriptive (not a rule) ({len(rep.descriptive_hints)}):")
        for r in rep.descriptive_hints[:5]:
            o.append(f"  - {r}")
    if rep.design_sections:
        empty = [h for h, i in rep.design_sections.items() if i["empty"]]
        o.append("")
        o.append(f"design sections ({len(rep.design_sections)}): " + ", ".join(rep.design_sections))
        if empty:
            o.append("  ! empty: " + ", ".join(empty))
    active = sum(1 for d in rep.decisions if d["status"].startswith("active"))
    o.append("")
    o.append(f"decisions: {len(rep.decisions)} ({active} active, {len(rep.decisions) - active} superseded)")
    o.append(f"rfcs: {len(rep.rfcs)}  by status: {rep.rfc_by_status}  by classification: {rep.rfc_by_classification}")
    if rep.gate_violations:
        o.append("")
        o.append(f"gate violations ({len(rep.gate_violations)}):")
        for g in rep.gate_violations[:20]:
            o.append(f"  ! {g}")
    b = rep.beads
    if b.get("enabled"):
        o.append("")
        if b.get("error"):
            o.append(f"beads: {b['error']}")
        else:
            n = len(b["open"])
            o.append(f"beads: {b['mapped']} decisions with a record bead, {n} open decision bead{'s' if n != 1 else ''}")
            for w in b["missing_bead"][:10]:
                o.append(f"  ! {w} has no record bead")
            for w in b["orphan_bead"][:10]:
                o.append(f"  ! {w}")
    o.append("")
    o.append(f"last continuity: {rep.last_continuity or 'never'}")
    o.append(f"last review: {rep.last_review or 'never'}")
    o.append(f"ready for build (shape only; needs a clean review): {'yes' if rep.ready_for_build else 'no'}")
    o.append(f"next: {rep.next_command}")
    return "\n".join(o)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.getcwd())
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-beads", action="store_true", help="do not read decision beads")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    rep = build(root, use_beads=not a.no_beads)
    if a.json:
        print(json.dumps(asdict(rep), indent=2, ensure_ascii=False))
    else:
        print(render(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
