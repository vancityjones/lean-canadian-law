#!/usr/bin/env python3
"""Design Plan v2 checks, warn-only phase.

Rules are in docs/design-plan.md. In the warn-first phase this
script prints warnings and always exits 0. A warning becomes a
failure only in the pull request that lands the core feature the
rule describes, per the plan. Checks must pass clean of errors on
main as it stands: a crash here is a bug in this script.

Checks:
1. No `sorry`, `admit`, or `native_decide` in CaLaw/ or Rules/.
2. docs/rules-blocks.json parses, block IDs are unique, and every
   status is one of the known values.
3. docs/scoring-v2.json parses and carries the eight v2 weights.
4. Any federalPicture data found in the tree validates its
   schemaVersion and block stage values against
   docs/federal-picture.schema.json (light check, no dependency).
5. Every rules slice carries its closing section: the
   sectionLabels list and the five closing kernel theorems named
   in docs/rule-shape.md (ids_unique, sections_exist,
   provisions_match_sections, quotes_present, overrides_resolve).
   A slice is a Lean file under CaLaw/Rules/ or Rules/ that
   defines the block's rules (individual rule values, the
   aggregated `rules` list, or both); Properties files prove
   extra theorems over a slice and are not slices. A slice that splits
   its rules into rulesPart lists may prove a closing theorem
   part by part (<name>_part_N, one per part).
6. Every block with status "done" carries its statement hash in
   its registry notes ("Statement hash: stmt-..."). The hash is
   what the claim, the pull request, and the registry note are
   checked against each other with; a done block with no hash
   on record cannot be re-checked and its verification runs
   cannot be labelled against it.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
warnings = []

def warn(msg):
    warnings.append(msg)
    print(f"::warning::design-rules: {msg}")

# 1. sorry scan
pat = re.compile(r"\b(sorry|admit|native_decide)\b")
for base in ("CaLaw", "Rules"):
    d = os.path.join(ROOT, base)
    if not os.path.isdir(d):
        continue
    for dirpath, _, files in os.walk(d):
        for f in files:
            if f.endswith(".lean"):
                path = os.path.join(dirpath, f)
                for i, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
                    if pat.search(line) and not line.strip().startswith("--"):
                        warn(f"{os.path.relpath(path, ROOT)}:{i}: forbidden token in Lean file")

# 2. registry
try:
    reg = json.load(open(os.path.join(ROOT, "docs/rules-blocks.json")))
    ids = [b["id"] for b in reg["blocks"]]
    if len(ids) != len(set(ids)):
        warn("rules-blocks.json: duplicate block IDs")
    for b in reg["blocks"]:
        if b.get("status") not in ("done", "claimed", "unclaimed", "in-progress"):
            warn(f"rules-blocks.json: block {b.get('id')} has unknown status {b.get('status')!r}")
except Exception as e:
    warn(f"rules-blocks.json could not be checked: {e}")

# 6. statement hash on record for done blocks
try:
    for b in reg["blocks"]:
        if b.get("status") == "done" and "stmt-" not in (b.get("notes") or ""):
            warn(f"rules-blocks.json: block {b.get('id')} is done but its notes carry no statement hash")
except Exception as e:
    warn(f"rules-blocks.json statement hash check could not run: {e}")

# 3. scoring
try:
    sc = json.load(open(os.path.join(ROOT, "docs/scoring-v2.json")))
    need = {"newBlock","liftBlock","bilingualProof","anomalyFinding","independentCheck","machinery","perRule","perTypedRuleBonus"}
    missing = need - set(sc.get("weights", {}))
    if missing:
        warn(f"scoring-v2.json: missing weights {sorted(missing)}")
except Exception as e:
    warn(f"scoring-v2.json could not be checked: {e}")

# 4. block stage values, if any overlay data exists in the tree
stages = {"prose-encoded", "logic-lifted", "bilingual-m3-verified"}
for dirpath, _, files in os.walk(ROOT):
    if ".git" in dirpath:
        continue
    for f in files:
        if f == "federal-picture.json":
            try:
                fp = json.load(open(os.path.join(dirpath, f)))
                if fp.get("schemaVersion") != 1:
                    warn(f"{f}: schemaVersion is not 1")
                for bid, st in (fp.get("blockStages") or {}).items():
                    if st not in stages:
                        warn(f"{f}: block {bid} has unknown stage {st!r}")
            except Exception as e:
                warn(f"{f} could not be checked: {e}")

# 5. closing section of every rules slice
closing_theorems = ("ids_unique", "sections_exist", "provisions_match_sections",
                    "quotes_present", "overrides_resolve")
for base in ("CaLaw/Rules", "Rules"):
    d = os.path.join(ROOT, base)
    if not os.path.isdir(d):
        continue
    for f in sorted(os.listdir(d)):
        if not f.endswith(".lean") or f.endswith("Properties.lean"):
            continue
        path = os.path.join(d, f)
        text = open(path, encoding="utf-8", errors="replace").read()
        # A slice defines the block's rules: individual rule values,
        # the aggregated `rules` list, or both. A file that defines
        # neither is not a slice, whatever its name.
        if not (re.search(r"^def rule_\w+\s*:\s*Rule\b", text, re.M)
                or re.search(r"^def rules\s*:", text, re.M)):
            continue
        rel = os.path.relpath(path, ROOT)
        if not re.search(r"^def sectionLabels\s*:", text, re.M):
            warn(f"{rel}: slice is missing its closing section: no sectionLabels list")
        # A slice that splits its rules into rulesPart lists may prove
        # a closing theorem part by part (theorem <name>_part_N, one
        # per part, as RegisteredPlans does for ids_unique). That
        # discharges the same obligation; anything less does not.
        n_parts = len(re.findall(r"^def rulesPart\d+\s*:", text, re.M))
        for name in closing_theorems:
            if re.search(r"^theorem " + name + r"\s*:", text, re.M):
                continue
            parts = set(re.findall(r"^theorem (" + name + r"_part_\d+)\s*:", text, re.M))
            if n_parts and len(parts) >= n_parts:
                continue
            warn(f"{rel}: slice is missing its closing theorem {name}")

print(f"design-rules: {len(warnings)} warning(s), warn-only phase, exiting 0")
sys.exit(0)
