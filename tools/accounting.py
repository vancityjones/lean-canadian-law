#!/usr/bin/env python3
"""Layer 1 accounting checks for a rules block (see docs/lawyer-agent.md).

Three deterministic scans over a block's encoded rules, run against
the official XML text. No judgment is exercised anywhere in this
tool; every flag is an unaccounted item with the evidence string
that produced it.

  Trigger accounting (T)
    Every override/deeming trigger phrase in a rule's provision
    text must be accounted for: by an override edge whose recorded
    words cover the occurrence or its sentence (T1), by the
    replacement rule (T2), by the displacement rule (T3), or by
    the formula's shape where the statute's floor words are
    present (T4).

  Definition-closure accounting (D)
    Every defined term used in a rule's provision text must trace
    to a definition encoded in the block and linked from the rule
    (D1). A rule whose formula takes a quantity that another
    encoded provision deems, for the purposes of the rule's own
    provision, must link the deeming rules (D3, deemed-input
    provenance).

  Number accounting (N)
    Every dollar amount, percentage, and fraction in a provision
    text must appear in the formula, amounts, conditions, or
    statement of at least one of the rules that encode that
    provision text (N1). Branch rules that share one provision
    text are accounted as a group: the numbers of the text are the
    group's joint obligation.

A rule's provision text ("packet text") is taken from the official
XML. Selection is directed by the rule's provision reference: a
subsection rule gets its Subsection element, a paragraph rule its
Paragraph element. A definition rule whose provision is a whole
definitions subsection gets the Definition element that contains
its recorded quote. Where directed selection fails, the fallback
is the smallest structural element containing the quote, promoted
to the enclosing Definition element where the quote sits inside
one. This is the same quote anchoring the Layer 0 checker
(tools/rules_cwb.py) uses.

Usage:
  python3 tools/accounting.py --rules results/stage1-cwb-rules.json \
      --xml src-data/laws-lois-xml/eng/acts/I-3.3.xml \
      --vars tools/accounting-vars-cwb.json [--out report.json]

The --vars file is block data, hand-written from the statute: it
names, for each formula variable, the quantity and person the
variable carries. The deemed-input check (D3) discovers deeming
definitions from the source text itself (a scope phrase in the
enclosing subsection plus a deemed quantity in the rule's own
text) and requires in-scope rules whose formulas take a spouse
quantity to link them.

Exit status is 0 when no item is unaccounted for, 1 otherwise.
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction

# ---------------------------------------------------------------- text

WS = re.compile(r"\s+")


def norm(s):
    if s is None:
        return ""
    s = s.replace(" ", " ").replace(" ", " ").replace(" ", " ")
    s = s.replace("’", "'").replace("‘", "'")
    s = s.replace("“", '"').replace("”", '"')
    s = s.replace("−", "-").replace("–", "-").replace("—", "-")
    s = WS.sub(" ", s).strip().lower()
    # The XML wraps the French term of a definition in a parenthetical
    # set off by element boundaries; quotes in the rules files attach
    # it directly. Align the two.
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    # The XML breaks long words across lines with a hyphen
    # ("individ-ual"); join them, here and in every quoted string,
    # which passes through this same normalization.
    s = re.sub(r"([a-z])-([a-z])", r"\1\2", s)
    return s


def elem_text(el):
    return norm(" ".join(el.itertext()))


# ---------------------------------------------------------------- XML

STRUCTURAL = {"Definition", "Paragraph", "Subsection", "Section"}


def load_sections(xml_path, wanted):
    """Return ({section label: Section element}, parent map)."""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    parent = {c: p for p in root.iter() for c in p}
    sections = {}
    for el in root.iter():
        if el.tag != "Section":
            continue
        label = None
        for child in el:
            if child.tag == "Label":
                label = norm(child.text)
                break
        if label in wanted and label not in sections:
            sections[label] = el
    return sections, parent


def label_of(el):
    for child in el:
        if child.tag == "Label":
            return norm(child.text).strip("()")
    return None


def find_labelled(scope, component):
    """First element in document order inside scope whose own Label
    matches the provision path component (e.g. '1.3' or 'a')."""
    for el in scope.iter():
        if el is scope:
            continue
        if label_of(el) == component:
            return el
    return None


def smallest_containing(scope, quote):
    q = norm(quote)
    if not q:
        return None
    best = None
    for el in scope.iter():
        if el.tag not in STRUCTURAL:
            continue
        t = elem_text(el)
        if q in t and (best is None or len(t) < len(elem_text(best))):
            best = el
    return best


def packet_element(section_el, parent, rule):
    """The rule's provision element, selected as documented above."""
    provision = rule.get("provision") or ""
    section = rule.get("section") or ""
    rest = provision[len(section):] if provision.startswith(section) else ""
    path = re.findall(r"\(([\w.]+)\)", rest)
    quote = rule.get("quote")

    # A definition rule in a definitions subsection: its Definition.
    if rule.get("kind") == "definition" and len(path) <= 1:
        scope = section_el
        if path:
            sub = find_labelled(section_el, path[0])
            if sub is not None:
                scope = sub
        best = None
        for el in scope.iter():
            if el.tag != "Definition":
                continue
            t = elem_text(el)
            if norm(quote or "") and norm(quote) in t:
                if best is None or len(t) < len(elem_text(best)):
                    best = el
        if best is not None:
            return best

    # Directed navigation by provision path.
    if path:
        cur = section_el
        ok = True
        for comp in path:
            nxt = find_labelled(cur, comp)
            if nxt is None:
                ok = False
                break
            cur = nxt
        if ok:
            return cur

    # Fallback: smallest structural element containing the quote,
    # promoted to the enclosing Definition element.
    best = smallest_containing(section_el, quote)
    if best is None:
        return None
    cur = best
    while cur is not None:
        if cur.tag == "Definition":
            return cur
        cur = parent.get(cur)
    return best


def enclosing_subsection(el, parent):
    cur = el
    while cur is not None:
        if cur.tag == "Subsection":
            return cur
        cur = parent.get(cur)
    return None


# ---------------------------------------------------------------- terms

def extract_terms(sections, rules, packets):
    """term (normalized) -> set of rule ids that encode its definition.

    Terms come from DefinedTermEn elements in the official XML, and,
    for standalone definition rules with no Definition element, from
    the rule's own statement ("the months specified for a taxation
    year are ...", "words referring to a child of a taxpayer ...").
    """
    term_rules = {}
    packet_owner = {}
    for r in rules:
        el = packets.get(r["id"])
        if el is not None:
            packet_owner[id(el)] = r["id"]
    for label, sec in sections.items():
        for el in sec.iter():
            if el.tag != "Definition":
                continue
            owner = packet_owner.get(id(el))
            if not owner:
                continue
            for d in el.iter():
                if d.tag == "DefinedTermEn":
                    term = norm(" ".join(d.itertext()))
                    if term:
                        term_rules.setdefault(term, set()).add(owner)
    # A definition rule whose provision is a subsection, not a Definition
    # element, can still mark its term with DefinedTermEn in its own text
    # (Criminal Code s. 22(3): "For the purposes of this Act, counsel
    # includes ..."). Marginal notes are not enacted text and are skipped.
    for r in rules:
        el = packets.get(r["id"])
        if r.get("kind") != "definition" or el is None or el.tag == "Definition":
            continue
        for child in el:
            if child.tag == "MarginalNote":
                continue
            for d in child.iter():
                if d.tag == "DefinedTermEn":
                    term = norm(" ".join(d.itertext()))
                    if term:
                        term_rules.setdefault(term, set()).add(r["id"])
    for r in rules:
        if r.get("kind") != "definition":
            continue
        st = norm(r.get("statement"))
        m = re.search(r"the ([a-z][a-z ]*?) for a taxation year are\b", st)
        if m:
            term_rules.setdefault(m.group(1).strip(), set()).add(r["id"])
            continue
        m = re.search(r"words referring to an? ([a-z]+) of a taxpayer", st)
        if m:
            term_rules.setdefault(m.group(1).strip(), set()).add(r["id"])
    return term_rules


STOPWORDS = {"of", "an", "the", "a", "for", "or", "at", "any", "by", "in"}


def _stem(tok):
    if tok.endswith("s"):
        return re.escape(tok[:-1]) + "s?"
    return re.escape(tok) + "s?"


def term_pattern(term):
    """Regex matching the term, tolerating plural -s on each token and,
    for two-token terms, the reversed order ('months specified' also
    matches 'specified month')."""
    toks = [t for t in term.split() if t not in STOPWORDS]
    if not toks:
        return None
    pats = [r"\b" + r"\s+".join(_stem(t) for t in toks) + r"\b"]
    if len(toks) == 2:
        pats.append(r"\b" + r"\s+".join(_stem(t) for t in reversed(toks)) + r"\b")
    return re.compile("|".join(pats))


def frame_end(text):
    """End of a definition's opening frame: the first ' means ' /
    ' is ' / ' include' in the packet text, or 0. Uses of other
    defined terms inside the frame (the term being defined and its
    relational anchor, 'an eligible spouse of an eligible
    individual ... means') are frame uses, not content uses."""
    idx = None
    for pat in (" means ", " is ", " include"):
        i = text.find(pat)
        if i >= 0 and (idx is None or i < idx):
            idx = i
    return idx if idx is not None else 0


# ---------------------------------------------------------------- formulas

def formula_numbers(e, acc):
    if isinstance(e, dict):
        for k, v in e.items():
            if k == "lit":
                try:
                    acc.add(Fraction(v))
                except Exception:
                    pass
            elif k == "rate":
                try:
                    acc.add(Fraction(v[0]))
                except Exception:
                    pass
                formula_numbers(v[1], acc)
            elif isinstance(v, list):
                for x in v:
                    formula_numbers(x, acc)
    return acc


def formula_vars(e, acc):
    if isinstance(e, dict):
        for k, v in e.items():
            if k == "var":
                acc.add(v)
            elif isinstance(v, list):
                for x in v:
                    formula_vars(x, acc)
            elif isinstance(v, dict):
                formula_vars(v, acc)
    return acc


def formula_top(e):
    if isinstance(e, dict) and len(e) == 1:
        return next(iter(e))
    return None


# ---------------------------------------------------------------- checks

TRIGGERS = [
    ("subject to", re.compile(r"\bsubject to\b")),
    ("notwithstanding", re.compile(r"\bnotwithstanding\b")),
    ("does not apply", re.compile(r"\bdoes not apply\b")),
    ("shall not apply", re.compile(r"\bshall not apply\b")),
    ("despite", re.compile(r"\bdespite\b")),
    ("in the absence of", re.compile(r"\bin the absence of\b")),
    ("deemed", re.compile(r"\b(?:is|are|shall be) deemed\b|\bdeemed to\b")),
    ("as if (provision)", re.compile(r"\bas if (?:section|subsection|paragraph)\b")),
]

FLOOR_PHRASE = re.compile(r"\bamounts?, if any\b")
FLOOR_FORMULA = re.compile(r"amount, if any, determined by the formula")


def sentences(text):
    parts = re.split(r"(?<=[.;])\s+", text)
    out, pos = [], 0
    for p in parts:
        i = text.find(p, pos)
        out.append((i, i + len(p), p))
        pos = i + len(p)
    return out


def run_checks(rules, packets, texts, term_rules, varmap, parent):
    flags = []

    def flag(rule_id, field, check, evidence, target=None):
        f = {"rule": rule_id, "field": field, "check": check,
             "evidence": evidence}
        if target:
            f["target"] = target
        flags.append(f)

    # Deeming definitions discovered from source text (for D3): a
    # definition rule whose enclosing subsection scopes it to named
    # provisions ("for the purposes of subsections (2) and (3)") and
    # whose own text deems a named person's named quantity.
    deemings = []  # {rule, scope:set(provision), quantity, person}
    for r in rules:
        if r.get("kind") != "definition":
            continue
        own = texts.get(r["id"]) or ""
        q = re.search(
            r"the eligible (individual|spouse)'s ([a-z ]*? income) "
            r"for the year is deemed", own)
        if not q:
            continue
        sub = enclosing_subsection(packets.get(r["id"]), parent)
        scope_text = elem_text(sub) if sub is not None else own
        m = re.search(
            r"for the purposes of subsections? ((?:\([\d.]+\)(?: and )?)+)",
            scope_text)
        if not m:
            continue
        scope = {f"{r['section']}({n})"
                 for n in re.findall(r"\(([\d.]+)\)", m.group(1))}
        deemings.append({
            "rule": r["id"], "scope": scope,
            "quantity": q.group(2).strip(),
            "person": "individual" if q.group(1) == "individual" else "spouse",
        })

    term_pats = {term: term_pattern(term) for term in term_rules}

    for r in rules:
        text = texts.get(r["id"])
        rid = r["id"]
        if text is None:
            flag(rid, "quote", "T0", "quote not found in the official XML; "
                 "packet text unavailable")
            continue
        edges = r.get("overrides") or []
        edge_spans = []
        for e in edges:
            w = norm(e.get("words"))
            if w:
                i = text.find(w)
                if i >= 0:
                    edge_spans.append((i, i + len(w)))
        sents = sentences(text)

        def sentence_of(pos):
            for (a, b, s) in sents:
                if a <= pos < b:
                    return (a, b)
            return (0, len(text))

        # ---- T1: trigger phrases accounted by a covering edge
        for name, pat in TRIGGERS:
            for m in pat.finditer(text):
                covered = any(a <= m.start() < b for (a, b) in edge_spans)
                if not covered:
                    (sa, sb) = sentence_of(m.start())
                    covered = any(not (b < sa or a > sb)
                                  for (a, b) in edge_spans)
                if not covered:
                    flag(rid, "overrides", "T1",
                         f"trigger '{name}' in the provision text is not "
                         f"covered by any override edge's words: "
                         f"...{text[max(0, m.start()-60):m.start()+80]}...")

        # ---- T2: replacement accounting
        if "replaced by" in text:
            named = set()
            for m in re.finditer(
                    r"subsections? ([\d.]+)\((\d+)\)(?: and \((\d+)\))?", text):
                named.add(f"{m.group(1)}({m.group(2)})")
                if m.group(3):
                    named.add(f"{m.group(1)}({m.group(3)})")
            targets = {norm(e.get("target")) for e in edges}
            for tgt in sorted(named):
                if tgt not in targets:
                    flag(rid, "overrides", "T2",
                         f"the provision replaces the amounts of {tgt} "
                         f"but no override edge targets it", target=tgt)

        # ---- T3: displacement accounting
        m = re.search(r"for the purposes of subsection \(([\d.]+)\)", text)
        if m and re.search(r"\bis not an?\b|\bdoes not apply\b|\bshall not\b",
                           text):
            tgt = f"{r['section']}({m.group(1)})"
            targets = {norm(e.get("target")) for e in edges}
            if tgt not in targets:
                flag(rid, "overrides", "T3",
                     f"the provision operates 'for the purposes of "
                     f"subsection ({m.group(1)})' and negates a status "
                     f"under it, but no override edge targets {tgt}",
                     target=tgt)

        # ---- T4: formula floor accounting
        floor = bool(FLOOR_FORMULA.search(text))
        if not floor:
            for (a, b, s) in sents:
                if FLOOR_PHRASE.search(s) and "deemed" in s:
                    floor = True
                    break
        if floor and r.get("formula") is not None:
            if formula_top(r["formula"]) == "sub":
                flag(rid, "formula", "T4",
                     "the statute deems paid 'the amount, if any' but the "
                     "formula's top operation is a bare subtraction (sub), "
                     "which can go negative; no floor at zero is encoded")
        if floor and r.get("formula") is None \
                and "if any" not in norm(r.get("statement")):
            flag(rid, "formula", "T4",
                 "the statute's floor words ('the amount, if any') are "
                 "carried neither by a formula nor by the statement")

        # ---- D1: defined terms used must be linked
        # The frame holds the term being defined. A definition rule that
        # owns no recognised term (s. 22(1), a party rule the pilot
        # carries as a definition) has no frame to skip.
        owns_term = any(rid in o for o in term_rules.values())
        fend = frame_end(text) if r.get("kind") == "definition" and owns_term else 0
        actor = norm(r.get("actor"))
        for term, owners in term_rules.items():
            if rid in owners:
                continue
            pat = term_pats[term]
            if pat is None:
                continue
            # A definition's actor names the person the definition is
            # about ("an individual, in relation to an eligible
            # individual"); a term carried by the actor is the
            # definition's relational anchor, not a content use.
            if r.get("kind") == "definition" and pat.search(actor):
                continue
            uses = [m for m in pat.finditer(text) if m.start() >= fend]
            # A pointer definition whose meaning is assigned by this
            # rule's own section ("taxable capital gain ... has the
            # meaning assigned by section 38") needs no link back.
            sec = re.escape(r.get("section") or "")
            if sec and any(re.search(r"meaning assigned by (?:sub)?section " + sec + r"\b",
                                     texts.get(o) or "") for o in owners):
                continue
            if uses and not (set(r.get("defLinks") or []) & owners):
                flag(rid, "defLinks", "D1",
                     f"defined term '{term}' is used in the provision "
                     f"text but its definition "
                     f"({', '.join(sorted(owners))}) is not linked",
                     target=sorted(owners)[0])

        # ---- D3: deemed-input provenance
        if varmap and r.get("formula") is not None:
            vars_used = formula_vars(r["formula"], set())
            persons = {varmap[v]["person"] for v in vars_used if v in varmap}
            spouse_branch = "spouse" in persons
            required = {}
            for v in vars_used:
                info = varmap.get(v)
                if not info:
                    continue
                for o in term_rules.get(info["quantity"], set()):
                    required[o] = f"defines '{info['quantity']}' used as {v}"
                if info["person"] == "spouse":
                    for o in term_rules.get("eligible spouse", set()):
                        required[o] = "defines 'eligible spouse'"
                if spouse_branch:
                    for d in deemings:
                        if (d["quantity"] == info["quantity"]
                                and r.get("provision") in d["scope"]):
                            required[d["rule"]] = (
                                f"deems the {d['person']}'s {d['quantity']} "
                                f"for the purposes of {r.get('provision')}")
            linked = set(r.get("defLinks") or [])
            for o, why in sorted(required.items()):
                if o not in linked:
                    flag(rid, "defLinks", "D3",
                         f"formula input provenance unlinked: {o} {why}",
                         target=o)

    # ---- N1: number accounting, grouped by shared provision text
    groups = {}
    for r in rules:
        el = packets.get(r["id"])
        if el is not None:
            groups.setdefault(id(el), []).append(r)
    for members in groups.values():
        text = texts[members[0]["id"]]
        carried = set()
        for r in members:
            carried |= formula_numbers(r.get("formula"), set())
            for a in (r.get("amounts") or []):
                vals = a if isinstance(a, (list, tuple)) else [a]
                for x in vals:
                    if isinstance(x, (int, float)):
                        carried.add(Fraction(x).limit_denominator(10**9))
            prose = norm(r.get("statement")) + " " + " ".join(
                norm(c) for c in (r.get("conditions") or []))
            for m in re.finditer(r"\$?([\d,]+(?:\.\d+)?)", prose):
                try:
                    carried.add(Fraction(m.group(1).replace(",", "")))
                except Exception:
                    pass
        names = ", ".join(r["id"] for r in members)
        seen = set()
        for m in re.finditer(r"\$([\d,]+(?:\.\d+)?)", text):
            val = Fraction(m.group(1).replace(",", ""))
            if val not in carried and val not in seen:
                seen.add(val)
                flag(members[0]["id"], "amounts", "N1",
                     f"dollar amount ${m.group(1)} in the provision text "
                     f"appears in no formula, amounts, conditions, or "
                     f"statement of the rules encoding it ({names})")
        for m in re.finditer(r"(\d+(?:\.\d+)?)\s?%", text):
            val = Fraction(m.group(1))
            ok = val in carried or any(c != 0 and val == c * 100
                                       for c in carried)
            if not ok and val not in seen:
                seen.add(val)
                flag(members[0]["id"], "amounts", "N1",
                     f"percentage {m.group(1)}% in the provision text "
                     f"appears in no formula, amounts, conditions, or "
                     f"statement of the rules encoding it ({names})")
        for m in re.finditer(r"(?<![\d.])(\d+)/(\d+)(?![\d)])", text):
            val = Fraction(int(m.group(1)), int(m.group(2)))
            if val not in carried and val not in seen:
                seen.add(val)
                flag(members[0]["id"], "amounts", "N1",
                     f"fraction {m.group(1)}/{m.group(2)} in the provision "
                     f"text appears in no formula, amounts, conditions, "
                     f"or statement of the rules encoding it ({names})")
    return flags


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rules", required=True)
    ap.add_argument("--xml", required=True)
    ap.add_argument("--vars")
    ap.add_argument("--out")
    args = ap.parse_args()

    data = json.load(open(args.rules))
    rules = data["rules"] if isinstance(data, dict) else data
    varmap = None
    if args.vars:
        varmap = json.load(open(args.vars))["variables"]

    wanted = {r["section"] for r in rules}
    sections, parent = load_sections(args.xml, wanted)
    missing = wanted - set(sections)
    if missing:
        print(f"sections not found in XML: {sorted(missing)}", file=sys.stderr)
        return 2

    packets, texts = {}, {}
    for r in rules:
        el = packet_element(sections[r["section"]], parent, r)
        packets[r["id"]] = el
        texts[r["id"]] = elem_text(el) if el is not None else None

    term_rules = extract_terms(sections, rules, packets)
    flags = run_checks(rules, packets, texts, term_rules, varmap, parent)

    report = {
        "rules": len(rules),
        "terms": {t: sorted(o) for t, o in sorted(term_rules.items())},
        "flags": flags,
        "unaccounted": len(flags),
    }
    if args.out:
        json.dump(report, open(args.out, "w"), indent=1)
    for f in flags:
        print(f"{f['rule']} [{f['field']}/{f['check']}] {f['evidence']}")
    print(f"accounting: {len(rules)} rules, {len(flags)} unaccounted items")
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
