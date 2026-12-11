#!/usr/bin/env python3
"""Generator: Justice Canada laws-lois-xml -> Lean modules + results.

Usage:
  python3 tools/generate.py parse    # parse XML, write cache JSON (src-data/cache.json)
  python3 tools/generate.py emit     # from cache: per-instrument modules, Gen/ proofs, results/*
  python3 tools/generate.py all      # parse + emit
  python3 tools/generate.py emit --only C-46   # emit one instrument (test mode)
  python3 tools/generate.py split    # relayout existing monolithic Gen/*.lean shards into
                                     # per-instrument modules + proof shards, without the XML.
                                     # `emit` writes the same layout from the cache.

Each instrument is a library module named by its consolidated chapter
(`CaLaw.Acts.En.I_3_3` for the English Income Tax Act). The module
holds `instr : Instr` and no fault proofs. `Gen/<shard>.lean` imports
those modules and proves the three fault lists with `decide`.

Source: a clone of https://github.com/justicecanada/laws-lois-xml
pointed to by --src (default: src-data/laws-lois-xml).
The XML is NOT vendored into this repo; see REPRODUCE.md.

Semantics mirror CaLaw/Basic.lean exactly:
  internalFaults: internal refs whose target label is not a section label
                  of the same instrument (flat label list, document order).
  externalFaults: external refs whose `link` chapter is not in the same
                  language's federal chapter index (missing link = "").
  defRefFaults:   DefinitionRefs whose term is not defined in the same
                  instrument.
Duplicate designations and EN/FR divergences are executable checks only
(this script); they are reported in results/, not proved in Lean.

Corrected modeling rules (fix unit, Dec 8, 2026; reported by
Advocatus, Narrative Control; see CORRECTIONS.md):
  BLOCKS: content inside a RelatedOrNotInForce element is a
  reprint of another instrument's provisions (schedules headed
  RELATED PROVISIONS / DISPOSITIONS CONNEXES) or of provisions
  not yet in force (AMENDMENTS NOT IN FORCE / MODIFICATIONS
  NON EN VIGUEUR). It is not the host instrument's in-force
  text: its sections are not host sections, its references are
  not host references, and its definitions are not host
  definitions. Block sections and references are recorded
  separately (results/block-refs.csv) with the block item's
  heading, which names the source statute.
  LABELS: a section element whose label names several
  designations ("154 and 155", "154 et 155") or an integer
  range with a shared head ("168 to 186", "168 à 186",
  "B.01.060 to B.01.066", "532.1 to 532.4") stands for each of
  those designations: the model carries one section per
  designation (subdivisions stay with the first), references
  to any constituent resolve, and the EN/FR comparison uses
  the same expansion. A range whose ends do not form an
  integer sequence under one head ("106 to 185.1",
  "70.61 to 70.8") is not enumerable: it stays one section
  with its literal label, and the divergence comparison maps
  it to a language-neutral range key so the English and
  French forms of the same range match. The comparison also
  strips the word prefix of rule-style labels ("RULE 1" /
  "RÈGLE 1" name the same designation).
  ASTERISK: a leading "*" in a source Label is a consolidation
  marker, not part of the designation. The two language sources
  apply it inconsistently (in M-0.25 the French text marks the
  repealed sections "*3", "*4", ... where the English text has
  plain "3", "4", ... for the same sections), and reference
  elements never carry it (a reference to section 213 fails
  against a label "*213" on presentation alone). The model
  strips one leading "*" from every section label. Found by
  the fix unit's cluster pass, Dec 8, 2026: 1,896 labels carry
  the marker; 46 of the 360 internal faults at the time were
  this artifact.
  QUOTES: where a schedule quotes another instrument's text,
  the quoted sections' labels carry the quote mark of their
  language ("“14" in English, "« 14." in French) and sometimes
  a trailing period. The divergence comparison strips leading
  quote marks and one trailing period; both are typography,
  not designation. 65 labels corpus-wide carry a quote mark.
  TABLES: an internal reference inside a table (TableGroup)
  is not counted as a host reference. Tables in this corpus
  systematically enumerate provisions of other instruments
  (violations tables, designation lists: the schedule's own
  heading names the other Act), and the XML tags those
  entries XRefInternal regardless. Table references are
  recorded separately (results/table-refs.csv) with their
  resolution against the host marked; the ones that do not
  resolve are a reported class, not proved faults. External
  and definition references inside tables keep host treatment:
  an external link names its target instrument explicitly, so
  its location does not change what it points at, and whether
  a term is defined in this instrument does not depend on
  where the term is used. (The web-address references found
  inside tables are excluded by the URL LINKS rule below,
  not by their location.)
  URL LINKS: an XRefExternal whose link is a web address
  (isURL="true", or an http/https link) is not a chapter
  reference at all. It is recorded separately
  (results/url-refs.csv) and never counted as an external
  reference or a fault. 102 such references sat in the proved
  external fault list before this rule, most of them inside
  table address blocks.
  CROSS-LANGUAGE LINKS: the source writes link attributes in
  either language's chapter form regardless of the citing
  file's language ("SOR-2023-135" inside the French file
  whose own chapter is "DORS/2023-135"). Each language's
  chapter index therefore also registers the other language's
  form of every chapter it contains (SOR/DORS, SI/TR,
  P.C./C.P., C.R.C. c./ch.), and a link in either form
  resolves to the same-language chapter.
  FRENCH TERMS: every Definition element carries both
  languages' terms (DefinedTermEn and DefinedTermFr). A file's
  definitions are the terms in the file's own language: the
  French files' definition lists are the French terms. (The
  first model took the English term in both languages, so
  French definition references cited French terms against an
  English list. Found by the retroactive model audit, Dec 8,
  2026.)
  QUOTED TEXT: a ConventionAgreementTreaty element annexes a
  treaty's text to the order that brings it into force, and
  ReadAsText, AmendedText, and QuotedText elements present a
  provision's adapted, amended, or quoted form. None of it is
  a second set of the host instrument's own sections: the
  adapted text is a variant reading of the sections it names
  (Employment Insurance Act sections 153.1301 to 153.1309
  present sections 44, 50, 112 and others "as read" for the
  emergency benefit; counting the read-as copies as sections
  made those designations false duplicates of themselves),
  and an annexed treaty is its own instrument. Sections,
  references, and definitions inside these elements are
  recorded separately (results/quoted-refs.csv, with the
  element named), never as host content. Reported by
  Advocatus (Narrative Control) for the read-as case, and
  found by the retroactive model audit for the treaty case.
  DEFINED TERMS: a term counts as defined in an instrument
  when its DefinedTerm element (in the file's language)
  appears anywhere in the instrument's own text, not only
  inside a Definition element. A provision can state a
  definition in its own words: Employment Insurance Act
  s. 58, "In this Part, insured participant means ...",
  carries its DefinedTerm element directly in the section's
  text, and the first model counted "insured participant" as
  undefined in its own Act. Reported by Advocatus (Narrative
  Control).
  TARGET FORMS: an internal reference is checked as the
  section designations it names. A combined target ("10 and
  15") is checked as each designation; a subdivided target
  ("317(1) and (2)", "13(2), 14(2)") is checked as its head
  designation or designations. A target that names no section
  designation ("(1)", "(f)") is recorded as written and
  faults as written.
  SCHEDULE PARTS: numbering restarts not only in schedules
  but at Parts inside a schedule (the Radiation Emitting
  Devices Regulations, C.R.C., c. 1370, bind a dozen product
  regulations into one schedule, each Part starting again at
  section 1). A schedule with PART or PARTIE headings outside
  any section gives its sections a part component in their
  context (sch2p1, sch2p2, ...; sections before the first
  Part are sch2p0), so one Part's section 1 is not a
  duplicate of another's. Found by the retroactive model
  audit.
  TOMBSTONES: a section whose whole text is a repeal note
  ("[Repealed, 2001, c. 5, s. 5]") is a placeholder, not live
  law. Tombstones stay in the section count and are flagged
  and counted as their own class; a reference that resolves
  only to a tombstone is counted separately, because its
  target exists but holds no law. Found by the retroactive
  model audit.
  CROSS-INSTRUMENT REFERENCES: an XRefInternal whose target
  is not a host section, in a provision whose own text names
  another instrument (by chapter form or by exact title), is
  that instrument's reference in substance, not a host fault:
  the Federal Public Sector Labour Relations Act's section
  2.1 listing "subsection 94(1) of the Accessible Canada
  Act" is the clearest case. The naming context is the
  nearest enclosing provision (section, subsection,
  paragraph). The enclosing section is a fallback only when
  the reference's own provision points back at an instrument
  named elsewhere in the section ("section 102 of that
  Act", "section 30 of those Regulations"): a naming that
  sits in the section for a different reference does not
  transfer. Historical notes are excluded from the context
  (an amendment-history citation names the amending
  instrument, not the reference's). A reference is
  re-attributed only
  when its target exists in a named instrument: naming alone
  is not proof, because a provision can name an instrument
  for one reference and mean its own sections by another.
  Re-attributed references are recorded in
  results/cross-refs.csv. A faulting reference that resolves
  in no named instrument stays a host fault, so the host
  fault count is an upper bound and the cross count a floor.
  Found by the retroactive model audit.
  REFERENCE CONTEXT: every reference records the element it
  sits in (text, marginal note, heading, footnote), and the
  fault files carry it as a column, because a reference in a
  marginal note is not part of the enacted text
  (Interpretation Act, s. 14). Found by the retroactive
  model audit.
  TAGGING GAPS: a reference tagged in one language version
  and printed untagged in the other is a tagging difference,
  not a content divergence. Reference-target rows are
  therefore filed separately (results/tagging-gaps.csv) and
  the divergence headline counts section-level differences
  only. Found by the retroactive model audit.
  WORD LABELS AND PUNCTUATION: the divergence comparison maps
  a label with no digit to one key: word labels name the same
  provision in each language under different words (an Act's
  own title used as a section label in the Z-series chapters;
  "Preamble" / "Préambule"). It also strips the plural rule
  prefix ("RULES " / "RÈGLES "), a trailing colon, and a
  period before a letter ("8.A" / "8A").
  SITES: a reference inside a schedule but before its first
  section carries the schedule site "schN:"; "frontmatter" is
  only content before the first section outside any schedule.
"""
import argparse, json, os, re, sys
import xml.etree.ElementTree as ET

SUB_KINDS = {
    "Subsection": "ss", "Paragraph": "p", "Subparagraph": "sp",
    "Clause": "cl", "Subclause": "scl", "Subsubclause": "sscl",
    "Definition": "def",
    "ContinuedSectionSubsection": "cont", "ContinuedSubsection": "cont",
    "ContinuedParagraph": "contp", "ContinuedSubparagraph": "contsp",
    "FormulaParagraph": "fp", "ContinuedDefinition": "contdef",
    "ContinuedFormulaParagraph": "contfp", "ContinuedClause": "contcl",
}

PART_RE = re.compile(
    r"^(PART|PARTIE|Part|Partie)\s+([0-9]+|[IVXLCDM]+)(?![a-z])")

def txt(e):
    if e is None:
        return ""
    return " ".join("".join(e.itertext()).split())


def _ctxtxt(e):
    """A provision's text for naming context, without its
    HistoricalNote: an amendment-history citation ("SOR/2021-57,
    s. 13") names the instrument that last amended the section,
    not the instrument a reference in it points to."""
    parts = []

    def rec(x):
        if x.tag == "HistoricalNote":
            return
        if x.text:
            parts.append(x.text)
        for c in x:
            rec(c)
            if c.tail:
                parts.append(c.tail)

    rec(e)
    return " ".join(" ".join(parts).split())

def parse_file(path, lang=None):
    root = ET.parse(path).getroot()
    chapter = ""
    for tag in ("ConsolidatedNumber", "InstrumentNumber"):
        e = root.find(f".//{tag}")
        if e is not None and txt(e):
            chapter = txt(e)
            break
    title = ""
    for tag in ("ShortTitle", "LongTitle"):
        e = root.find(f".//{tag}")
        if e is not None and txt(e):
            title = txt(e)
            break
    sections, defs = [], []
    internal, external, defrefs = [], [], []
    url_refs = []
    block_sections, block_refs = [], []
    table_refs = []
    quoted_sections, quoted_refs = [], []
    sched = [0]
    block = {"depth": 0, "heading": ""}
    tbl = {"depth": 0}
    quoted = {"depth": 0, "tag": ""}
    last_heading = [""]
    ctx_stack = []
    sec_depth = [0]
    sched_state = {"base": None, "part": 0, "mode": False}

    def site_of(ctx, label):
        return f"{ctx}:{label}"

    def schedule_has_parts(schedule_el):
        # a schedule carries Parts when a PART / PARTIE heading
        # stands in it outside any section and outside set-aside
        # content; numbering restarts at each Part (see
        # SCHEDULE PARTS in the module docstring)
        parent = {c: p for p in schedule_el.iter() for c in p}
        for h in schedule_el.iter("Heading"):
            if not PART_RE.match(txt(h)):
                continue
            a, bad = h, False
            while a in parent:
                a = parent[a]
                if a.tag in ("Section", "RelatedOrNotInForce",
                             "ConventionAgreementTreaty", "ReadAsText",
                             "AmendedText", "QuotedText"):
                    bad = True
                    break
            if not bad:
                return True
        return False

    def naming_contexts():
        if not ctx_stack:
            return "", ""
        nearest = ctx_stack[-1][1]
        section = ""
        for tag, text in reversed(ctx_stack):
            if tag == "Section":
                section = text
                break
        return nearest, section

    def add_internal(site, raw, context, where):
        # an internal reference names section designations; a
        # combined or subdivided form ("10 and 15",
        # "317(1) and (2)", "13(2), 14(2)") is checked as the
        # designations it names (see TARGET FORMS in the
        # module docstring)
        cons = expand_label(raw)
        if cons is not None:
            for c in cons:
                internal.append([site, c, context, where])
            return
        if "(" in raw:
            heads = []
            for p in re.split(r",\s+|\s+and\s+|\s+et\s+|\s+or\s+|\s+ou\s+", raw):
                h = p.split("(")[0].strip().rstrip(",.").strip()
                if h and re.fullmatch(r"[A-Za-z0-9.]+", h) and \
                        any(ch.isdigit() for ch in h):
                    heads.append(h)
            if heads:
                for h in heads:
                    internal.append([site, h, context, where])
                return
        internal.append([site, raw, context, where])

    def walk(e, ctx, cur_site, where="text"):
        if e.tag == "MarginalNote":
            where = "marginalNote"
        elif e.tag == "Heading":
            where = "heading"
        elif e.tag == "Footnote":
            where = "footnote"
        if e.tag == "RelatedOrNotInForce":
            # reprinted or not-in-force material: not the host's
            # in-force text (see the module docstring)
            saved = block["heading"]
            for c in e:
                if c.tag == "Heading":
                    block["heading"] = txt(c)
                    break
            block["depth"] += 1
            for c in e:
                walk(c, ctx, cur_site, where)
            block["depth"] -= 1
            block["heading"] = saved
            return
        if e.tag in ("TableGroup", "table"):
            tbl["depth"] += 1
            for c in e:
                walk(c, ctx, cur_site, where)
            tbl["depth"] -= 1
            return
        if e.tag in ("ConventionAgreementTreaty", "ReadAsText",
                     "AmendedText", "QuotedText"):
            # quoted or annexed text: an annexed treaty, or a
            # provision's adapted or amended form presented as
            # a variant reading. It is not a second set of the
            # host's own sections (see QUOTED TEXT in the
            # module docstring)
            saved_tag = quoted["tag"]
            quoted["tag"] = e.tag
            quoted["depth"] += 1
            for c in e:
                walk(c, ctx, cur_site, where)
            quoted["depth"] -= 1
            quoted["tag"] = saved_tag
            return
        if e.tag == "Schedule":
            sched[0] += 1
            base = f"sch{sched[0]}"
            mode = schedule_has_parts(e)
            saved = (sched_state["base"], sched_state["part"],
                     sched_state["mode"])
            sched_state["base"] = base
            sched_state["part"] = 0
            sched_state["mode"] = mode
            ctx0 = base + ("p0" if mode else "")
            for c in e:
                walk(c, ctx0, site_of(ctx0, ""), where)
            sched_state["base"] = saved[0]
            sched_state["part"] = saved[1]
            sched_state["mode"] = saved[2]
            return
        if e.tag == "Heading":
            h = txt(e)
            last_heading[0] = h
            if sched_state["mode"] and sec_depth[0] == 0 and \
                    block["depth"] == 0 and quoted["depth"] == 0 and \
                    PART_RE.match(h):
                sched_state["part"] += 1
        in_block = block["depth"] > 0
        in_quoted = quoted["depth"] > 0
        if e.tag == "Section":
            lab = ""
            for c in e:
                if c.tag == "Label":
                    lab = txt(c)
                    break
            if lab.startswith("*"):
                # consolidation marker, not designation (see
                # ASTERISK in the module docstring)
                lab = lab[1:].strip()
            if lab.endswith(".") and len(lab) > 1:
                # a trailing period is punctuation, the same
                # ruling as in the divergence comparison
                lab = lab[:-1].rstrip()
            subs = []
            for d in e.iter():
                if d.tag in SUB_KINDS and d is not e:
                    if d.tag == "Definition":
                        term = ""
                        # every Definition carries both languages'
                        # terms; a file's definitions are the terms
                        # in the file's own language (see FRENCH
                        # TERMS in the module docstring)
                        ttags = ("DefinedTermFr", "DefinedTermEn",
                                 "DefinedTerm") if lang == "fr" else \
                                ("DefinedTermEn", "DefinedTermFr",
                                 "DefinedTerm")
                        for ttag in ttags:
                            t = d.find(f".//{ttag}")
                            if t is not None and txt(t):
                                term = txt(t)
                                break
                        subs.append(f"def:{term}")
                        if term and not in_block and not in_quoted:
                            defs.append(term)
                    else:
                        slab = ""
                        for c in d:
                            if c.tag == "Label":
                                slab = txt(c)
                                break
                        subs.append(f"{SUB_KINDS[d.tag]}:{slab}")
            # a repealed placeholder ("[Repealed, 2001, c. 5,
            # s. 5]" as the section's whole text) is counted
            # and flagged, not treated as live law (see
            # TOMBSTONES in the module docstring)
            body_txt = " ".join(txt(c) for c in e
                                if c.tag not in ("Label", "MarginalNote"))
            tomb = 1 if re.match(r"^\[(Repealed|Abrogé)", body_txt) else 0
            eff_ctx = ctx
            if sched_state["base"]:
                eff_ctx = sched_state["base"] + (
                    f"p{sched_state['part']}" if sched_state["mode"]
                    else "")
            rec = {"ctx": eff_ctx, "label": lab, "subs": subs, "t": tomb}
            if in_block:
                block_sections.append(rec)
            elif in_quoted:
                quoted_sections.append(rec)
            else:
                sections.append(rec)
            cur_site = site_of(eff_ctx, lab)
        if e.tag == "XRefInternal":
            if in_block:
                block_refs.append(["internal", cur_site, txt(e),
                                   block["heading"]])
            elif in_quoted:
                quoted_refs.append(["internal", cur_site, txt(e), quoted["tag"]])
            elif tbl["depth"] > 0:
                table_refs.append([cur_site, txt(e),
                                   last_heading[0]])
            else:
                _near, _sec = naming_contexts()
                add_internal(cur_site, txt(e), (_near, _sec), where)
        elif e.tag == "XRefExternal":
            if in_block:
                block_refs.append(["external", cur_site,
                                   e.get("link") or "", block["heading"]])
            else:
                link = e.get("link") or ""
                if e.get("isURL") == "true" or \
                        link.startswith(("http://", "https://")):
                    # a web address, not a chapter reference
                    # (see URL LINKS in the module docstring)
                    url_refs.append([cur_site, link])
                elif in_quoted:
                    quoted_refs.append(["external", cur_site, link, quoted["tag"]])
                else:
                    external.append([cur_site, link, "", where])
        elif e.tag == "DefinitionRef":
            if in_block:
                block_refs.append(["defref", cur_site, txt(e),
                                   block["heading"]])
            elif in_quoted:
                quoted_refs.append(["defref", cur_site, txt(e), quoted["tag"]])
            else:
                defrefs.append([cur_site, txt(e), "", where])
        # the naming context for cross-instrument attribution
        # is the nearest enclosing provision's own text, with
        # the enclosing section as fallback (see
        # CROSS-INSTRUMENT REFERENCES in the module docstring)
        pushed = e.tag in ("Section", "Subsection", "Provision",
                           "Paragraph", "Subparagraph", "Clause",
                           "Subclause")
        if pushed:
            ctx_stack.append((e.tag, _ctxtxt(e)[:1600]))
        is_sec = e.tag == "Section"
        if is_sec:
            sec_depth[0] += 1
        for c in e:
            walk(c, ctx, cur_site, where)
        if is_sec:
            sec_depth[0] -= 1
        if pushed:
            ctx_stack.pop()

    walk(root, "body", "frontmatter")
    # Defined terms count wherever the term element appears in
    # the instrument's own text, not only inside a Definition
    # element: a provision can state a definition in its own
    # words ("In this Part, insured participant means ...",
    # Employment Insurance Act s. 58, where the DefinedTerm
    # element sits directly in the section's text). Terms
    # inside set-aside content (blocks, quoted or annexed
    # text) are not the host's definitions. See DEFINED TERMS
    # in the module docstring.
    _SETASIDE = ("RelatedOrNotInForce", "ConventionAgreementTreaty",
                 "ReadAsText", "AmendedText", "QuotedText")
    _parent = {c: p for p in root.iter() for c in p}
    _primary = "DefinedTermFr" if lang == "fr" else "DefinedTermEn"
    _seen = set(defs)
    for e in root.iter():
        if e.tag not in (_primary, "DefinedTerm"):
            continue
        a, aside = e, False
        while a in _parent:
            a = _parent[a]
            if a.tag in _SETASIDE:
                aside = True
                break
        if aside:
            continue
        t = txt(e)
        if t and t not in _seen:
            _seen.add(t)
            defs.append(t)
    # combined and ranged labels stand for each designation
    expanded = []
    for s in sections:
        cons = expand_label(s["label"])
        if cons is None:
            expanded.append(s)
        else:
            for i, c in enumerate(cons):
                expanded.append({"ctx": s["ctx"], "label": c,
                                 "subs": s["subs"] if i == 0 else [],
                                 "t": s.get("t", 0)})
    return {"chapter": chapter, "title": title, "sections": expanded,
            "defs": defs, "internalRefs": internal, "externalRefs": external,
            "defRefs": defrefs, "blockSections": block_sections,
            "blockRefs": block_refs, "tableRefs": table_refs,
            "urlRefs": url_refs, "quotedSections": quoted_sections,
            "quotedRefs": quoted_refs}


_DESIG = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.]*$")


def expand_label(label):
    """Constituent designations of a combined or ranged label,
    or None if the label is a single (or non-enumerable) one.
    A pair's sides must both look like designations (contain a
    digit, no spaces), so heading-style labels never split."""
    m = re.match(r"^(.+?) (?:and|et|or|ou) (.+)$", label)
    if m:
        a, b = m.group(1).strip(), m.group(2).strip()
        # a part can carry the label's punctuation with it
        # ("152. and 153" splits to "152." and "153")
        a = a[:-1].rstrip() if a.endswith(".") else a
        b = b[:-1].rstrip() if b.endswith(".") else b
        if (_DESIG.match(a) and _DESIG.match(b)
                and any(ch.isdigit() for ch in a)
                and any(ch.isdigit() for ch in b)):
            return [a, b]
        return None
    m = re.match(r"^(.+?) (?:to|à) (.+)$", label)
    if m:
        a, b = m.group(1).strip(), m.group(2).strip()
        a = a[:-1].rstrip() if a.endswith(".") else a
        b = b[:-1].rstrip() if b.endswith(".") else b
        ma = re.match(r"^(.*?)(\d+)$", a)
        mb = re.match(r"^(.*?)(\d+)$", b)
        if ma and mb and ma.group(1) == mb.group(1):
            lo, hi = int(ma.group(2)), int(mb.group(2))
            if 0 <= hi - lo <= 500:
                w = len(ma.group(2))
                return [f"{ma.group(1)}{str(i).zfill(w)}"
                        for i in range(lo, hi + 1)]
    return None


def chapter_alias(c):
    """The other language's spelling of a canon chapter form, or
    None. The Justice XML writes link attributes in either
    language's chapter form regardless of the citing file's
    language (a French regulation's link may read "SOR-2023-135"
    where its own chapter is "DORS/2023-135"), so each language's
    index also registers the other language's form of every
    chapter it contains. See CROSS-LANGUAGE LINKS in the module
    docstring."""
    for a, b in (("SOR/", "DORS/"), ("SI/", "TR/"),
                 ("P.C. ", "C.P. "), ("C.R.C., c. ", "C.R.C., ch. ")):
        if c.startswith(a):
            return b + c[len(a):]
        if c.startswith(b):
            return a + c[len(b):]
    return None


def canon_label(label):
    """Language-neutral key for the EN/FR divergence comparison:
    rule-style word prefixes are stripped, and a non-enumerable
    range label maps to a range key."""
    for p in ("RULES ", "RÈGLES ", "RULE ", "RÈGLE "):
        if label.upper().startswith(p):
            label = label[len(p):]
            break
    # quote marks and a trailing period are typography (see
    # QUOTES in the module docstring); a leading asterisk is
    # already stripped at parse, but strip again so this key
    # is safe on any label source
    label = label.lstrip("*“”«»\"' ").rstrip()
    if label.endswith("."):
        label = label[:-1]
    if label.endswith(":"):
        label = label[:-1].rstrip()
    # a period before a letter is a spelling variant of the
    # same designation ("8.A" in English, "8A" in French)
    label = re.sub(r"\.(?=[A-Za-z])", "", label)
    # word labels name the same provision in each language
    # under different words: an Act's own title used as a
    # section label in the Z-series chapters, "Preamble" /
    # "Préambule". Designations always carry a digit.
    if not any(ch.isdigit() for ch in label):
        return "wordlabel"
    # a range label maps to a range key whether or not it was
    # enumerable at parse (prefix or punctuation noise can
    # keep a range literal at parse while its stripped form
    # would expand; the key is the same either way)
    m = re.match(r"^(.+?) (?:to|à) (.+)$", label)
    if m:
        return f"range:{m.group(1).strip()}|{m.group(2).strip()}"
    if " " in label:
        # a spaced label that is not a range: either a title
        # (a word label) or a designation written with one
        # space ("260. 1"). A title can despace to plain
        # letters ("Loi corrective de 1991"), so the despace
        # reading is accepted only for one space and a short
        # designation-shaped result.
        despaced = label.replace(" ", "")
        if label.count(" ") == 1 and len(despaced) <= 8 and \
                re.fullmatch(r"[A-Za-z0-9.]+", despaced):
            return despaced
        return "wordlabel"
    return label

def collect(src):
    groups = {}
    layout = {
        "en-acts": "eng/acts", "en-regs": "eng/regulations",
        "fr-acts": "fra/lois", "fr-regs": "fra/reglements",
    }
    for gname, sub in layout.items():
        d = os.path.join(src, sub)
        files = sorted(f for f in os.listdir(d) if f.endswith(".xml"))
        out = []
        for f in files:
            rec = parse_file(os.path.join(d, f), lang=gname[:2])
            rec["file"] = f
            if not rec["chapter"]:
                rec["chapter"] = f[:-4].replace("_", " ")
            out.append(rec)
        groups[gname] = out
        print(f"{gname}: {len(out)} instruments", file=sys.stderr)
    return groups

# ---------------- Lean emission ----------------

def esc(s):
    return (s.replace("\\", "\\\\").replace('"', '\\"')
             .replace("\n", " ").replace("\r", " "))

def lean_str(s):
    return '"' + esc(s) + '"'

def lean_str_list(xs):
    return "[" + ", ".join(lean_str(x) for x in xs) + "]"

def lean_pairs(xs):
    return "[" + ", ".join(f"({lean_str(a)}, {lean_str(b)})" for a, b in xs) + "]"

CHUNK = 250

def chunked(name, items, render):
    """Emit chunk defs of at most CHUNK items and return the join expression.
    One giant list literal overflows the elaborator stack on the big
    instruments (Criminal Code: 1,835 sections, 10,756 subdivisions)."""
    if len(items) <= CHUNK:
        return [], render[0](items)
    lines, names = [], []
    for ci in range(0, len(items), CHUNK):
        nm = f"{name}_{ci // CHUNK}"
        lines.append(f"def {nm} : {render[1]} := {render[0](items[ci:ci + CHUNK])}")
        names.append(nm)
    return lines, " ++ ".join(names)

def lean_triples(xs):
    return "[" + ", ".join("(%s, %s, %d)" % (lean_str(a), lean_str(b), n) for a, b, n in xs) + "]"

ITEM_BUDGET = 2000

# One module per instrument, inside the CaLaw library. The chapter
# becomes a single Lean identifier: "I-3.3" -> I_3_3, "C.R.C., c. 10"
# -> C_R_C_c_10. Checked: the consolidated chapters in this corpus
# do not collide under this mapping, within a language and kind.
GROUP_NS = {
    "en-acts": "CaLaw.Acts.En",
    "fr-acts": "CaLaw.Acts.Fr",
    "en-regs": "CaLaw.Regs.En",
    "fr-regs": "CaLaw.Regs.Fr",
}
KIND_LABEL = {
    "en-acts": "English Act",
    "fr-acts": "French Act",
    "en-regs": "English regulation",
    "fr-regs": "French regulation",
}
LEAN_KEYWORDS = {
    "end", "by", "def", "true", "false", "Type", "Prop", "sorry", "axiom",
    "theorem", "import", "namespace", "section", "variable", "abbrev", "where",
    "in", "if", "then", "else", "match", "with", "do", "let", "fun", "from",
    "open", "export", "public", "private", "protected", "partial", "unsafe",
    "noncomputable", "mutual", "syntax", "macro", "elab", "inductive",
    "structure", "class", "instance", "deriving", "universe", "prelude",
    "meta", "opaque", "have", "show", "example", "return", "instr",
}

def chapter_ident(chapter):
    ident = re.sub(r"[^A-Za-z0-9]+", "_", chapter).strip("_")
    if not ident or ident[0].isdigit():
        ident = "C_" + ident
    if ident in LEAN_KEYWORDS:
        ident += "_"
    return ident

def instrument_ns(gname, chapter):
    return GROUP_NS[gname] + "." + chapter_ident(chapter)

def group_of_shard(path):
    base = os.path.basename(path)
    if base.endswith(".lean"):
        base = base[:-5]
    return base.rsplit("-", 1)[0]

def unescape_lean(s):
    out = []
    i = 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            n = s[i + 1]
            out.append({"n": "\n", "r": "\r"}.get(n, n))
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)

def write_instrument_module(outdir, gname, chapter, title, body):
    ns = instrument_ns(gname, chapter)
    path = os.path.join(outdir, ns.replace(".", os.sep) + ".lean")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    comment_title = " ".join(title.split())
    text = "\n".join([
        "-- Generated by tools/generate.py. Do not edit by hand.",
        "-- %s (%s), %s." % (comment_title, chapter, KIND_LABEL[gname]),
        "-- Data only. Fault proofs for this instrument are in Gen/.",
        "import CaLaw.Basic",
        "",
        "set_option maxRecDepth 8192",
        "set_option maxHeartbeats 0",
        "",
        "namespace %s" % ns,
        "",
        body,
        "",
        "end %s" % ns,
        "",
    ])
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return ns

def check_shard_text(name, imports, theorems):
    lines = [
        "-- Generated shard %s by tools/generate.py. Do not edit by hand." % name,
        "-- Fault proofs only. Instrument data is imported from CaLaw.Acts / CaLaw.Regs.",
        "import CaLaw.Basic",
        "import CaLaw.Index",
    ]
    lines += ["import %s" % ns for ns in imports]
    lines += [
        "",
        "set_option maxRecDepth 8192",
        "set_option maxHeartbeats 0",
        "",
        "namespace CaLaw.Gen",
        "",
    ]
    lines += theorems
    if not lines[-1] == "":
        lines.append("")
    lines.append("end CaLaw.Gen")
    return "\n".join(lines) + "\n"

def clean_instrument_outputs(outdir):
    """Remove previously emitted instrument modules and proof shards."""
    for rel in ("CaLaw/Acts", "CaLaw/Regs"):
        root = os.path.join(outdir, rel)
        if not os.path.isdir(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root, topdown=False):
            for fn in filenames:
                if fn.endswith(".lean"):
                    os.remove(os.path.join(dirpath, fn))
            if dirpath != root:
                try:
                    os.rmdir(dirpath)
                except OSError:
                    pass
    gen = os.path.join(outdir, "Gen")
    if os.path.isdir(gen):
        for fn in os.listdir(gen):
            if fn.endswith(".lean"):
                os.remove(os.path.join(gen, fn))

def lean_instr(rec, ext_triples, int_triples, defr_triples):
    lines = []
    # Sections are chunked by item budget (sections + their subdivision
    # strings), not by section count: the Income Tax Act has sections
    # with over 1,300 subdivisions (s. 248), and a 250-section chunk of
    # it overflowed the elaborator recursion limit (maxRecDepth 8192).
    sec_chunks, cur, cur_items = [], [], 0
    for s in rec["sections"]:
        item = "{ ctx := %s, label := %s, subs := %s }" % (
            lean_str(s["ctx"]), lean_str(s["label"]), lean_str_list(s["subs"]))
        w = 1 + len(s["subs"])
        if cur and cur_items + w > ITEM_BUDGET:
            sec_chunks.append(cur)
            cur, cur_items = [], 0
        cur.append(item)
        cur_items += w
    if cur:
        sec_chunks.append(cur)
    if len(sec_chunks) <= 1:
        sec_expr = "[" + ", ".join(sec_chunks[0] if sec_chunks else []) + "]"
    else:
        names = []
        for ci, ch in enumerate(sec_chunks):
            nm = "sections_%d" % ci
            lines.append("def %s : List Section := [%s]" % (nm, ", ".join(ch)))
            names.append(nm)
        sec_expr = " ++ ".join(names)
    trip_type = "List (String × String × Nat)"
    l2, defs_expr = chunked("defs", rec["defs"],
                            (lambda xs: lean_str_list(xs), "List String"))
    lines += l2
    if not l2:
        defs_expr = lean_str_list(rec["defs"])
    l2, int_expr = chunked("internalRefs", int_triples,
                           (lambda ys: lean_triples(ys), trip_type))
    lines += l2
    if not l2:
        int_expr = lean_triples(int_triples)
    l2, defr_expr = chunked("defRefs", defr_triples,
                            (lambda ys: lean_triples(ys), trip_type))
    lines += l2
    if not l2:
        defr_expr = lean_triples(defr_triples)
    l2, ext_expr = chunked("externalRefs", ext_triples,
                           (lambda ys: lean_triples(ys), trip_type))
    lines += l2
    if not l2:
        ext_expr = lean_triples(ext_triples)
    lines.append("def instr : Instr := { chapter := %s, title := %s, sections := %s, "
                 "defs := %s, internalRefs := %s, externalRefs := %s, defRefs := %s }"
                 % (lean_str(rec["chapter"]), lean_str(rec["title"]),
                    sec_expr, defs_expr, int_expr, ext_expr, defr_expr))
    return "\n".join(lines)

def canon(ch):
    """Canonical chapter form for matching `link` attributes to index
    chapters. The XML writes the same chapter several ways:
    `C.R.C.,_c._945` in a link vs `C.R.C., c. 945` in the index,
    `SOR-87-19` in a link vs `SOR/87-19` in the index, en dashes
    for hyphens. Canonicalisation is generator-side (executable);
    the Lean check then verifies the matched index chapter string
    sits at the claimed index position."""
    c = ch.replace("_", " ").replace("–", "-").strip()
    c = re.sub(r"^(SOR|DORS|SI|TR)-", r"\1/", c)
    return c

def _norm_title(t):
    return re.sub(r"\s+", " ", t.replace("’", "'")).strip().lower()


_CHAPTER_PATS = (
    r"\bSOR/\d{4}-\d+\b", r"\bDORS/\d{4}-\d+\b",
    r"\bSI/\d{4}-\d+\b", r"\bTR/\d{4}-\d+\b",
    r"\bC\.R\.C\.,\s*c\.\s*\d+\b", r"\bC\.R\.C\.,\s*ch\.\s*\d+\b",
)
_TITLE_RE = re.compile(
    r"([A-ZÀ-Þ][^,;()]{2,90}?\s+"
    r"(?:Act|Regulations|Regulation|Rules|Order|Loi|Règlements|"
    r"Règlement))(?![a-z])")


def _named_candidates(context, host, resolver):
    """The other instruments a provision's text names, in
    order: explicit chapter forms first, then exact titles
    (longest first). Each entry is (chapter, in_index). See
    CROSS-INSTRUMENT REFERENCES in the module docstring."""
    out, seen = [], set()

    def add(cand):
        if cand == host:
            return
        ch = resolver["bycanon"].get(canon(cand), cand)
        if ch not in seen:
            seen.add(ch)
            out.append((ch, canon(cand) in resolver["chpos"]))

    if not context:
        return out
    for pat in _CHAPTER_PATS:
        m = re.search(pat, context)
        if m:
            add(re.sub(r"\s+", " ", m.group(0)))
    m = re.search(r"S\.C\.,?\s*(\d{4}),\s*c\.\s*(\d+)", context)
    if m:
        add(f"{m.group(1)}, c. {m.group(2)}")
    m = re.search(r"L\.C\.,?\s*(\d{4}),\s*ch\.\s*(\d+)", context)
    if m:
        add(f"{m.group(1)}, ch. {m.group(2)}")
    m = re.search(r"R\.S\.C\.,?\s*1985,\s*c\.\s*([A-Z][A-Za-z0-9.\-]*)",
                  context)
    if m:
        add(m.group(1))
    m = re.search(r"L\.R\.C\.,?\s*\(?1985\)?,\s*ch\.\s*"
                  r"([A-Z][A-Za-z0-9.\-]*)", context)
    if m:
        add(m.group(1))
    # titles: the provision names an instrument when the
    # instrument's exact title appears in its text. Titles do
    # not share one shape ("Criminal Code" has no "Act";
    # French titles put "Loi" first), so the match is against
    # the index's own title list.
    norm_ctx = _norm_title(context)
    for t, ch in resolver["titles_sorted"]:
        if ch != host and len(t) >= 6 and t in norm_ctx and \
                ch not in seen:
            seen.add(ch)
            out.append((ch, True))
    return out


_ANAPHOR_RE = re.compile(
    r"that Act|that law|that statute|those Regulations|"
    r"that Regulation|those Rules|that Order|"
    r"cette loi|ladite loi|ce règlement|ces règlements|"
    r"ledit règlement|ce décret", re.I)


def faults(rec, chpos, nchapters, resolver=None):
    labels = [s["label"] for s in rec["sections"]]
    lset = set(labels)
    tomb_labels = {s["label"] for s in rec["sections"] if s.get("t")}
    live_labels = {s["label"] for s in rec["sections"] if not s.get("t")}
    internal, cross = [], []
    for i, r in enumerate(rec["internalRefs"]):
        if r[1] in lset:
            continue
        hit = None
        if resolver:
            ctxs = r[2] if isinstance(r[2], (list, tuple)) else (r[2], "")
            # the section context is a fallback only when the
            # reference's own provision points back at an
            # instrument named elsewhere in the section ("section
            # 102 of that Act", "section 30 of those
            # Regulations"): a naming that sits in the section
            # for a different reference does not transfer. (The
            # Marine Personnel Regulations, s. 332(2)(a)(i), cite
            # "paragraphes 93(1) ou 94(1) de la Loi", where "Loi"
            # is a defined term for the Canada Shipping Act,
            # 2001; the Canada Labour Code is named in the same
            # section only for other references, and an unguarded
            # fallback mis-attributed the two references to it.)
            use = [ctxs[0]]
            if len(ctxs) > 1 and _ANAPHOR_RE.search(ctxs[0] or ""):
                use = list(ctxs)
            cands, seen_ch = [], set()
            for cx in use:
                for ch, in_index in _named_candidates(
                        cx, rec["chapter"], resolver):
                    if ch not in seen_ch:
                        seen_ch.add(ch)
                        cands.append((ch, in_index))
            # a reference is re-attributed only when it resolves
            # in a named instrument: naming alone is not proof,
            # because a provision can name an instrument for one
            # reference and mean its own sections by another
            for ch, in_index in cands:
                if in_index and \
                        r[1] in resolver["desigs"].get(ch, ()):
                    hit = ch
                    break
        if hit is None:
            internal.append(r)
        else:
            cross.append([i, r[0], r[1], hit, "resolves"])
    external = [r for r in rec["externalRefs"] if canon(r[1]) not in chpos]
    dset = set(rec["defs"])
    defrefs = [r for r in rec["defRefs"] if r[1] not in dset]
    totomb = [r for r in rec["internalRefs"]
              if r[1] in tomb_labels and r[1] not in live_labels]
    return internal, external, defrefs, cross, totomb

def weight(rec):
    nsubs = sum(len(s["subs"]) for s in rec["sections"])
    nrefs = len(rec["internalRefs"]) + len(rec["externalRefs"]) + len(rec["defRefs"])
    return 30 * len(rec["sections"]) + nsubs + 15 * nrefs + 200

def emit(cache, outdir, only=None):
    groups = cache
    os.makedirs(os.path.join(outdir, "Gen"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "CaLaw"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "results"), exist_ok=True)
    chapters = {}
    for lang in ("en", "fr"):
        ch = []
        for g in (f"{lang}-acts", f"{lang}-regs"):
            ch += [r["chapter"] for r in groups[g]]
        chapters[lang] = ch
    # Index module
    with open(os.path.join(outdir, "CaLaw", "Index.lean"), "w") as f:
        f.write("/-! Generated by tools/generate.py from the Justice Canada\n"
                "    laws-lois-xml chapter lists. Do not edit by hand. -/\n")
        f.write("namespace CaLaw\n\n")
        for lang in ("en", "fr"):
            ch = chapters[lang]
            chunks = [ch[i:i + 400] for i in range(0, len(ch), 400)]
            for ci, chunk in enumerate(chunks):
                f.write(f"def chapters{lang.upper()}Part{ci} : List String :=\n  {lean_str_list(chunk)}\n\n")
            joined = f"chapters{lang.upper()}Part{len(chunks) - 1}"
            for ci in range(len(chunks) - 2, -1, -1):
                joined = f"chapters{lang.upper()}Part{ci} ++ ({joined})"
            f.write(f"def chapters{lang.upper()} : List String :=\n  {joined}\n\n")
        f.write("end CaLaw\n")
    results = {"instruments": {}, "sections": 0, "subdivisions": 0,
               "internalRefs": 0, "externalRefs": 0, "defRefs": 0,
               "blockSections": 0,
               "blockRefs": {"internal": 0, "external": 0, "defref": 0},
               "tableRefs": {"total": 0, "unresolved": 0},
               "urlRefs": 0,
               "quotedSections": 0,
               "quotedRefs": {"internal": 0, "external": 0, "defref": 0},
               "tombstoneSections": 0, "refsToTombstones": 0,
               "crossRefs": {"resolves": 0},
               "defRefsInMarginalNotes": 0,
               "faults": {"internal": 0, "external": 0, "defRefs": 0,
                          "externalMissingLink": 0, "duplicates": 0}}
    fault_rows = {"internal": [], "external": [], "defRefs": []}
    block_rows = []
    table_rows = []
    url_rows = []
    quoted_rows = []
    cross_rows = []
    dup_rows = []
    # cross-instrument resolvers, one per language: the chapter
    # index in canonical form, chapter titles, and each
    # instrument's designation set
    resolvers = {}
    for lang in ("en", "fr"):
        recs_l = groups[f"{lang}-acts"] + groups[f"{lang}-regs"]
        chpos_l = {}
        for pos, c in enumerate(chapters[lang]):
            chpos_l.setdefault(canon(c), pos)
        for pos, c in enumerate(chapters[lang]):
            al = chapter_alias(canon(c))
            if al:
                chpos_l.setdefault(al, pos)
        bycanon = {}
        for r in recs_l:
            bycanon.setdefault(canon(r["chapter"]), r["chapter"])
            al = chapter_alias(canon(r["chapter"]))
            if al:
                bycanon.setdefault(al, r["chapter"])
        titles = {}
        for r in recs_l:
            if r.get("title"):
                titles.setdefault(_norm_title(r["title"]), r["chapter"])
        resolvers[lang] = {
            "chpos": chpos_l, "bycanon": bycanon, "titles": titles,
            "titles_sorted": sorted(titles.items(),
                                    key=lambda kv: -len(kv[0])),
            "desigs": {r["chapter"]: {s["label"] for s in r["sections"]}
                       for r in recs_l}}
    shard_files = []
    seen_mod = {}
    if only is None:
        clean_instrument_outputs(outdir)
    for gname in ("en-acts", "en-regs", "fr-acts", "fr-regs"):
        lang = gname[:2]
        recs = groups[gname]
        results["instruments"][gname] = len(recs)
        # shard packing, sequential by chapter order
        shards, cur, curw = [], [], 0
        for rec in recs:
            w = weight(rec)
            if cur and curw + w > 120000:
                shards.append(cur); cur, curw = [], 0
            cur.append(rec); curw += w
        if cur:
            shards.append(cur)
        for si, shard in enumerate(shards, 1):
            name = f"{gname}-{si:02d}"
            imports, theorems = [], []
            chpos = {}
            for pos, c in enumerate(chapters[lang]):
                chpos.setdefault(canon(c), pos)
            for pos, c in enumerate(chapters[lang]):
                al = chapter_alias(canon(c))
                if al:
                    chpos.setdefault(al, pos)
            for rec in shard:
                if only and rec["chapter"] != only:
                    continue
                fi, fe, fd, cross, totomb = faults(
                    rec, chpos, len(chapters[lang]),
                    resolver=resolvers[lang])
                cross_idx = {c[0] for c in cross}
                ext_triples = []
                for r in rec["externalRefs"]:
                    site, link = r[0], r[1]
                    pos = chpos.get(canon(link))
                    if pos is None:
                        ext_triples.append((site, link, len(chapters[lang])))
                    else:
                        ext_triples.append((site, chapters[lang][pos], pos))
                labpos = {}
                for pos, s in enumerate(rec["sections"]):
                    labpos.setdefault(s["label"], pos)
                int_triples = [(r[0], r[1],
                                labpos.get(r[1], len(rec["sections"])))
                               for i, r in enumerate(rec["internalRefs"])
                               if i not in cross_idx]
                defpos = {}
                for pos, t in enumerate(rec["defs"]):
                    defpos.setdefault(t, pos)
                defr_triples = [(site, term, defpos.get(term, len(rec["defs"])))
                                for site, term, *_ in rec["defRefs"]]
                ns = instrument_ns(gname, rec["chapter"])
                if ns in seen_mod:
                    raise SystemExit("module name collision: %s (%s and %s)"
                                     % (ns, seen_mod[ns], rec["chapter"]))
                seen_mod[ns] = rec["chapter"]
                body = lean_instr(rec, ext_triples, int_triples, defr_triples)
                write_instrument_module(outdir, gname, rec["chapter"], rec["title"], body)
                ident = chapter_ident(rec["chapter"])
                pairs = lambda rows: [(r[0], r[1]) for r in rows]
                imports.append(ns)
                theorems.append("theorem %s_internal : internalFaults %s.instr = %s := by decide"
                                % (ident, ns, lean_pairs(pairs(fi))))
                theorems.append("theorem %s_external : externalFaults chapters%s %s.instr = %s := by decide"
                                % (ident, lang.upper(), ns, lean_pairs(pairs(fe))))
                theorems.append("theorem %s_defrefs : defRefFaults %s.instr = %s := by decide"
                                % (ident, ns, lean_pairs(pairs(fd))))
                theorems.append("")
                results["sections"] += len(rec["sections"])
                results["subdivisions"] += sum(len(s["subs"]) for s in rec["sections"])
                results["internalRefs"] += len(rec["internalRefs"]) - len(cross)
                results["externalRefs"] += len(rec["externalRefs"])
                results["defRefs"] += len(rec["defRefs"])
                results["tombstoneSections"] += sum(
                    1 for s in rec["sections"] if s.get("t"))
                results["refsToTombstones"] += len(totomb)
                results["defRefsInMarginalNotes"] += sum(
                    1 for r in rec["defRefs"] if r[3] == "marginalNote")
                for _, site, target, named, outcome in cross:
                    results["crossRefs"][outcome] += 1
                    cross_rows.append([gname, rec["chapter"], site,
                                       target, named, outcome])
                results["blockSections"] += len(rec.get("blockSections", []))
                for kind, site, target, heading in rec.get("blockRefs", []):
                    results["blockRefs"][kind] += 1
                    block_rows.append([gname, rec["chapter"], site, kind,
                                       target, heading])
                for site, link in rec.get("urlRefs", []):
                    results["urlRefs"] += 1
                    url_rows.append([gname, rec["chapter"], site, link])
                results["quotedSections"] += len(rec.get("quotedSections", []))
                for kind, site, target, element in rec.get("quotedRefs", []):
                    results["quotedRefs"][kind] += 1
                    quoted_rows.append([gname, rec["chapter"], site,
                                        kind, target, element])
                labset = {s["label"] for s in rec["sections"]}
                for site, target, context in rec.get("tableRefs", []):
                    resolves = target in labset
                    results["tableRefs"]["total"] += 1
                    if not resolves:
                        results["tableRefs"]["unresolved"] += 1
                    table_rows.append([gname, rec["chapter"], site, target,
                                       "yes" if resolves else "no", context])
                results["faults"]["internal"] += len(fi)
                results["faults"]["external"] += len(fe)
                results["faults"]["defRefs"] += len(fd)
                results["faults"]["externalMissingLink"] += sum(1 for r in fe if r[1] == "")
                bd = results["faults"].setdefault("externalBreakdown",
                        {"missingLink": 0, "gazette": 0, "const": 0, "notInIndex": 0})
                for r in fe:
                    if r[1] == "":
                        bd["missingLink"] += 1
                    elif r[1] in ("gazette", "const"):
                        bd[r[1]] += 1
                    else:
                        bd["notInIndex"] += 1
                for kind, rows, fl in (("internal", fault_rows["internal"], fi),
                                       ("external", fault_rows["external"], fe),
                                       ("defRefs", fault_rows["defRefs"], fd)):
                    for r in fl:
                        rows.append([gname, rec["chapter"], r[0], r[1],
                                     r[3] if len(r) > 3 else "text"])
                # duplicates (executable only)
                seen, dups = set(), set()
                for s in rec["sections"]:
                    k = (s["ctx"], s["label"])
                    if k in seen:
                        dups.add(k)
                    seen.add(k)
                for ctx, lab in sorted(dups):
                    dup_rows.append([gname, rec["chapter"], f"{ctx}:{lab}"])
                results["faults"]["duplicates"] += len(dups)
            if only and not imports:
                continue
            path = os.path.join(outdir, "Gen", name + ".lean")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(check_shard_text(name, imports, theorems))
            shard_files.append(path)
    # EN/FR divergences (executable only)
    def pairkey(ch):
        return (ch.replace("DORS", "SOR").replace("TR/", "SI/")
                  .replace(", ch. ", ", c. ").replace(" art. ", " s. ")
                  .replace("C.P. ", "P.C. ").replace("–", "-"))
    div_rows = []
    for kind in ("acts", "regs"):
        en = {pairkey(r["chapter"]): r for r in groups[f"en-{kind}"]}
        fr = {pairkey(r["chapter"]): r for r in groups[f"fr-{kind}"]}
        for k in sorted(set(en) | set(fr)):
            if k not in en:
                div_rows.append([kind, k, "instrument only in French", "", ""])
                continue
            if k not in fr:
                div_rows.append([kind, k, "instrument only in English", "", ""])
                continue
            a, b = en[k], fr[k]
            # Compare designation multisets first: schedule
            # numbering by document order (ctx) can differ
            # between versions when one carries an extra empty
            # schedule element, which is not a content
            # divergence. If the multisets agree but the ctx
            # assignment differs, report that as one row.
            from collections import Counter as _Counter
            ca = _Counter(canon_label(s["label"]) for s in a["sections"])
            cb = _Counter(canon_label(s["label"]) for s in b["sections"])
            sa = {(s["ctx"], canon_label(s["label"]))
                  for s in a["sections"]}
            sb = {(s["ctx"], canon_label(s["label"]))
                  for s in b["sections"]}
            if ca == cb:
                if sa != sb:
                    div_rows.append([kind, k, "schedule numbering "
                                     "differs between versions", "", ""])
            else:
                ctx_of_a, ctx_of_b = {}, {}
                for s in a["sections"]:
                    ctx_of_a.setdefault(canon_label(s["label"]), s["ctx"])
                for s in b["sections"]:
                    ctx_of_b.setdefault(canon_label(s["label"]), s["ctx"])
                for lab in sorted((ca - cb).elements()):
                    div_rows.append([kind, k, "section only in English",
                                     f"{ctx_of_a[lab]}:{lab}", ""])
                for lab in sorted((cb - ca).elements()):
                    div_rows.append([kind, k, "section only in French",
                                     "", f"{ctx_of_b[lab]}:{lab}"])
            ra = {r[1] for r in a["internalRefs"]}
            rb = {r[1] for r in b["internalRefs"]}
            for t in sorted(ra - rb):
                div_rows.append([kind, k, "internal ref target only in English", t, ""])
            for t in sorted(rb - ra):
                div_rows.append([kind, k, "internal ref target only in French", "", t])
    # reference-target rows are a tagging gap between the two
    # language versions (one tags a reference the other prints
    # untagged), not a content divergence: they are counted
    # and filed separately (see TAGGING GAPS in the docstring)
    gap_rows = [r for r in div_rows
                if r[2].startswith("internal ref target")]
    div_rows = [r for r in div_rows
                if not r[2].startswith("internal ref target")]
    results["divergences"] = len(div_rows)
    results["taggingGaps"] = len(gap_rows)
    results["shards"] = len(shard_files)
    # write results
    with open(os.path.join(outdir, "results", "counts.json"), "w") as f:
        json.dump(results, f, indent=1, ensure_ascii=False)
    for kind, rows in fault_rows.items():
        with open(os.path.join(outdir, "results", f"faults-{kind}.csv"), "w") as f:
            f.write("group,chapter,site,target,context\n")
            for r in rows:
                f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "cross-refs.csv"), "w") as f:
        f.write("group,chapter,site,target,named_instrument,outcome\n")
        for r in cross_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "duplicates.csv"), "w") as f:
        f.write("group,chapter,designation\n")
        for r in dup_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "divergences.csv"), "w") as f:
        f.write("kind,chapter,divergence,english,french\n")
        for r in div_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "tagging-gaps.csv"), "w") as f:
        f.write("kind,chapter,divergence,english,french\n")
        for r in gap_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "block-refs.csv"), "w") as f:
        f.write("group,chapter,site,kind,target,source_heading\n")
        for r in block_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "table-refs.csv"), "w") as f:
        f.write("group,chapter,site,target,resolves_against_host,context_heading\n")
        for r in table_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "url-refs.csv"), "w") as f:
        f.write("group,chapter,site,url\n")
        for r in url_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "quoted-refs.csv"), "w") as f:
        f.write("group,chapter,site,kind,target,element\n")
        for r in quoted_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    print(json.dumps(results, indent=1, ensure_ascii=False))
    return results

def split_blocks(body):
    """Instrument blocks in an old monolithic shard.
    A new block starts at `def instr_` once the current block
    already contains a theorem."""
    blocks, cur = [], []
    for line in body:
        if line.startswith("def instr_") and cur and any(x.startswith("theorem") for x in cur):
            blocks.append(cur)
            cur = [line]
        else:
            cur.append(line)
    if cur and any(x.strip() for x in cur):
        blocks.append(cur)
    return blocks

def rename_instr_ids(line, idx_name):
    line = line.replace(idx_name + "_", "")
    return re.sub(r"\b%s\b" % idx_name, "instr", line)

def split_shard_file(path, outdir, seen_mod):
    """Rewrite one monolithic shard into data modules plus a proof shard.
    The Lean terms and the theorem right-hand sides are preserved."""
    lines = open(path, encoding="utf-8").read().splitlines()
    if "namespace CaLaw.Gen" not in lines or "end CaLaw.Gen" not in lines:
        raise SystemExit("%s: not a generated shard" % path)
    if not any(l.startswith("def instr_") for l in lines):
        raise SystemExit("%s: already split (no inline instr defs)" % path)
    gname = group_of_shard(path)
    if gname not in GROUP_NS:
        raise SystemExit("%s: unknown shard group %s" % (path, gname))
    name = os.path.basename(path)[:-5]
    body = lines[lines.index("namespace CaLaw.Gen") + 1 : lines.index("end CaLaw.Gen")]
    imports, theorems = [], []
    n_instr = 0
    for block in split_blocks(body):
        instr_lines = [l for l in block if re.match(r"def instr_\d+ : Instr ", l)]
        if len(instr_lines) != 1:
            raise SystemExit("%s: expected one instr def per block, got %d" % (path, len(instr_lines)))
        m = re.search(
            r'def (instr_\d+) : Instr := \{ chapter := "(.*?)", title := "(.*?)", sections',
            instr_lines[0])
        if not m:
            raise SystemExit("%s: could not read chapter from instr def" % path)
        idx_name = m.group(1)
        chapter = unescape_lean(m.group(2))
        title = unescape_lean(m.group(3))
        ns = instrument_ns(gname, chapter)
        if ns in seen_mod:
            raise SystemExit("module name collision: %s (%s and %s)"
                             % (ns, seen_mod[ns], chapter))
        seen_mod[ns] = chapter
        data, thms = [], []
        for l in block:
            if l.startswith("theorem "):
                thms.append(l)
            elif l.strip():
                data.append(l)
        if len(thms) != 3:
            raise SystemExit("%s %s: expected 3 theorems, got %d" % (path, chapter, len(thms)))
        renamed = [rename_instr_ids(l, idx_name) for l in data]
        joined = "\n".join(renamed)
        if re.search(r"\binstr_\d+", joined):
            raise SystemExit("%s %s: instr id left after rename" % (path, chapter))
        write_instrument_module(outdir, gname, chapter, title, joined)
        ident = chapter_ident(chapter)
        for l in thms:
            mt = re.match(r"theorem instr_\d+_(internal|external|defrefs) : (.*) := by decide$", l)
            if not mt:
                raise SystemExit("%s: unexpected theorem line" % path)
            kind, rest = mt.group(1), mt.group(2)
            if " = " not in rest:
                raise SystemExit("%s: theorem has no '='" % path)
            lhs, rhs = rest.split(" = ", 1)
            if idx_name not in lhs:
                raise SystemExit("%s: theorem does not cite %s" % (path, idx_name))
            lhs = re.sub(r"\b%s\b" % idx_name, "%s.instr" % ns, lhs)
            new = "theorem %s_%s : %s = %s := by decide" % (ident, kind, lhs, rhs)
            # The fault list itself must be byte-identical.
            if new.split(" = ", 1)[1] != l.split(" = ", 1)[1]:
                raise SystemExit("%s %s: theorem RHS changed" % (path, chapter))
            theorems.append(new)
        theorems.append("")
        imports.append(ns)
        n_instr += 1
    out = os.path.join(outdir, "Gen", name + ".lean")
    with open(out, "w", encoding="utf-8") as f:
        f.write(check_shard_text(name, imports, theorems))
    return n_instr

def split_existing(outdir):
    gen = os.path.join(outdir, "Gen")
    files = sorted(f for f in os.listdir(gen) if f.endswith(".lean"))
    seen_mod = {}
    total = 0
    for fn in files:
        total += split_shard_file(os.path.join(gen, fn), outdir, seen_mod)
    print("split %d shards into %d instrument modules" % (len(files), total), file=sys.stderr)
    return total

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["parse", "emit", "all", "split"])
    ap.add_argument("--src", default="src-data/laws-lois-xml")
    ap.add_argument("--out", default=".")
    ap.add_argument("--cache", default="src-data/cache.json")
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    if a.mode == "split":
        split_existing(a.out)
        return
    cache = None
    if a.mode in ("parse", "all"):
        cache = collect(a.src)
        with open(a.cache, "w") as f:
            json.dump(cache, f, ensure_ascii=False)
        print(f"cache written: {a.cache}", file=sys.stderr)
    if a.mode in ("emit", "all"):
        if cache is None:
            with open(a.cache) as f:
                cache = json.load(f)
        emit(cache, a.out, only=a.only)

if __name__ == "__main__":
    main()
