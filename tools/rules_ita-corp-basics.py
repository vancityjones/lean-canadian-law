#!/usr/bin/env python3
"""Rules block ita-corp-basics: corporate basics and rates
(Income Tax Act ss. 123-125.1, Division C as it applies to
corporations: the 38% basic rate, the corporation surtax, the
refundable tax on CCPC investment income, the general rate
reduction, the personal services business tax, the provincial
abatement, the small business deduction and the manufacturing
and processing deductions, closed over the definitions they
use in ss. 2, 125(7) and 248(1)).

Encoded by the house method: the definition closure was
counted and the golden fact patterns hand-computed from the
provision text before drafting (the run record lists both),
then a machine-drafted first pass and a separate second
reading whose corrections were applied and re-judged.

This tool is the checker and the renderer, in the pattern of
tools/rules_cwb.py:

- it verifies, for every rule, that the rule's section exists
  in the structural layer (the parse cache's body section
  labels for I-3.3);
- it verifies that every quote, and every override's quoted
  words, is a verbatim substring of the provision's text in
  the official XML (same text-layer normalisation as
  tools/rules_cwb.py);
- it checks every defLink names an encoded definition rule,
  and every formula is well-formed over the declared
  variables;
- it computes each override edge's targetEncoded flag;
- it renders CaLaw/Rules/CorpBasics.lean, whose theorems
  kernel-prove the internal checks of CaLaw/Rules.lean over
  the rendered data and evaluate the encoded formulas against
  the golden fact patterns;
- it writes results/ita-corp-basics-rules.json.

Run: python3 tools/rules_ita-corp-basics.py
Then: lake build CaLaw (the slice is imported by CaLaw.lean)
"""

import json
import os
import re
import html
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "src-data", "cache.json")
XML_DIR = os.path.join(ROOT, "src-data", "laws-lois-xml", "eng", "acts")

KINDS = {"duty", "prohibition", "permission", "power", "definition",
         "penalty", "exemption", "applicationGate", "saving"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty",
          "exception", "deeming"}
VARS = {"amtTax", "taxBase", "taxB", "dayProp", "aii", "ti", "least",
        "dedMP1", "dedMP2", "psbInc", "cuAmt", "grrp", "frti",
        "psbTI", "tiep", "abi", "spi", "sci", "abl", "spl", "ftc1",
        "ftc2", "relFactor", "nonTaxTI", "sbdRate", "amtA", "amtB",
        "busLimit", "pct", "assigned", "blFirst", "blPart", "days",
        "tcec", "aaii", "sciAmt", "dedAmt", "cmpp"}

# Edge-existence combination theorems (rule id, target, kind).
COMBOS = [
    ("ITA-124-3", "124(1)", "notwithstanding"),
    ("ITA-125-3", "125(2)", "notwithstanding"),
    ("ITA-125-5A", "125(2)", "notwithstanding"),
    ("ITA-125-5A", "125(3)", "notwithstanding"),
    ("ITA-125-5A", "125(4)", "notwithstanding"),
    ("ITA-125-5.1", "125(2)", "notwithstanding"),
    ("ITA-125-5.1", "125(5)", "notwithstanding"),
    ("ITA-125-6.2", "this section", "notwithstanding"),
]


def strip_tags(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def section_texts(path):
    """First Section element per label, in document order (the
    body section; schedules come later in the file)."""
    xml = open(path, encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"<Section [^>]*>(.*?)</Section>", xml, re.S):
        body = m.group(1)
        lm = re.search(r"<Label>([^<]+)</Label>", body)
        if lm:
            label = lm.group(1).strip()
            if label not in out:
                out[label] = strip_tags(body)
    return out


def lean_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def parse_rate(s):
    """'27/100' or '7.5/100' -> (num, den) as integers."""
    a, b = s.split("/")
    if "." in a:
        ip, fp = a.split(".")
        scale = 10 ** len(fp)
        return (int(ip) * scale + int(fp), int(b) * scale)
    return (int(a), int(b))


def parse_lit(s):
    if "/" in s:
        return parse_rate(s)
    return (int(s), 1)


def render_expr(e):
    (k, v), = e.items()
    if k == "lit":
        n, d = parse_lit(v)
        return f"Expr.lit ⟨{n}, {d}⟩"
    if k == "var":
        return f"Expr.var {lean_str(v)}"
    if k == "rate":
        n, d = parse_rate(v[0])
        return f"Expr.rate ⟨{n}, {d}⟩ ({render_expr(v[1])})"
    a, b = v
    return f"Expr.{k} ({render_expr(a)}) ({render_expr(b)})"


def check_expr(e, rid, failures):
    if not isinstance(e, dict) or len(e) != 1:
        failures.append(f"{rid}: malformed formula node {e!r}")
        return
    (k, v), = e.items()
    if k == "lit":
        try:
            parse_lit(v)
        except Exception:
            failures.append(f"{rid}: bad lit {v!r}")
    elif k == "var":
        if v not in VARS:
            failures.append(f"{rid}: undeclared variable {v!r}")
    elif k == "rate":
        try:
            parse_rate(v[0])
        except Exception:
            failures.append(f"{rid}: bad rate {v[0]!r}")
        check_expr(v[1], rid, failures)
    elif k in ("add", "sub", "mul", "lesser", "greater", "excess"):
        check_expr(v[0], rid, failures)
        check_expr(v[1], rid, failures)
    else:
        failures.append(f"{rid}: unknown formula node {k!r}")


def R(id, provision, section, kind, actor, statement, quote,
      conditions=None, overrides=None, formula=None, amounts=None,
      defLinks=None):
    return {"id": id, "provision": provision, "section": section,
            "kind": kind, "actor": actor, "statement": statement,
            "conditions": conditions or [],
            "overrides": overrides or [], "quote": quote,
            "formula": formula, "amounts": amounts or [],
            "defLinks": defLinks or []}


def O(kind, target, words, note=""):
    return {"kind": kind, "target": target, "words": words,
            "note": note}


DATA = [
R("ITA-2-2", "2(2)", "2", "definition", "the Act",
  "The taxable income of a taxpayer for a taxation year is the taxpayer's income for the year plus the additions and minus the deductions permitted by Division C. Every corporation rule in this slice relies on it; the Division B income computation and the Division C deductions beyond this pointer are the ita-income-basics gap, not encoded here.",
  "The taxable income of a taxpayer for a taxation year is the taxpayer’s income for the year plus the additions and minus the deductions permitted by Division C.",
  defLinks=["ITA-248-TAXPAYER"]),
R("ITA-248-CORP", "248(1)", "248", "definition", "the Act",
  "Corporation includes an incorporated company.",
  "corporation includes an incorporated company"),
R("ITA-248-TAXPAYER", "248(1)", "248", "definition", "the Act",
  "Taxpayer includes any person whether or not liable to pay tax.",
  "taxpayer includes any person whether or not liable to pay tax"),
R("ITA-248-BUSINESS", "248(1)", "248", "definition", "the Act",
  "Business includes a profession, calling, trade, manufacture or undertaking of any kind whatever and, except for the purposes of paragraph 18(2)(c), section 54.2, subsection 95(1) and paragraph 110.6(14)(f), an adventure or concern in the nature of trade, but does not include an office or employment.",
  "business includes a profession, calling, trade, manufacture or undertaking of any kind whatever and, except for the purposes of paragraph 18(2)(c), section 54.2, subsection 95(1) and paragraph 110.6(14)(f), an adventure or concern in the nature of trade but does not include an office or employment"),
R("ITA-248-CCPC", "248(1)", "248", "definition", "the Act",
  "Canadian-controlled private corporation has the meaning assigned by subsection 125(7), encoded in this slice as ITA-125-7-CCPC; the reference is recorded in the statement, not as an override edge, following the pilot's convention for definitions by cross-reference.",
  "Canadian-controlled private corporation has the meaning assigned by subsection 125(7)",
  defLinks=["ITA-125-7-CCPC"]),
R("ITA-248-CANCORP", "248(1)", "248", "definition", "the Act",
  "Canadian corporation has the meaning assigned by subsection 89(1). Subsection 89(1) is not encoded in this slice: a named gap.",
  "Canadian corporation has the meaning assigned by subsection 89(1)"),
R("ITA-248-PRIVCORP", "248(1)", "248", "definition", "the Act",
  "Private corporation has the meaning assigned by subsection 89(1), which is not encoded in this slice: a named gap.",
  "private corporation has the meaning assigned by subsection 89(1)"),
R("ITA-248-SCCPC", "248(1)", "248", "definition", "the Act",
  "A substantive CCPC is a private corporation (other than a Canadian-controlled private corporation) that is controlled, directly or indirectly in any manner whatever, by one or more individuals resident in Canada, or that would, if each share of the capital stock of a corporation that is owned by a Canadian resident individual were owned by a particular individual, be controlled by the particular individual.",
  "substantive CCPC means a private corporation (other than a Canadian-controlled private corporation) that (a) is controlled, directly or indirectly in any manner whatever, by one or more individuals resident in Canada, or (b) would, if each share of the capital stock of a corporation that is owned by a Canadian resident individual were owned by a particular individual, be controlled by the particular individual",
  defLinks=["ITA-248-PRIVCORP", "ITA-248-CCPC"]),
R("ITA-248-BUSLIMIT", "248(1)", "248", "definition", "the Act",
  "Business limit of a corporation for a taxation year means the amount determined under section 125 to be its business limit for the year; the section 125 business limit rules are encoded in this slice.",
  "business limit of a corporation for a taxation year means the amount determined under section 125 to be its business limit for the year",
  defLinks=["ITA-125-2"]),
R("ITA-123-1", "123(1)", "123", "duty", "a corporation",
  "The tax payable under Part I for a taxation year by a corporation on its taxable income or taxable income earned in Canada, as the case may be (in this section referred to as its amount taxable), is, except where otherwise provided, 38% of its amount taxable for the year. The typed formula carries the 38% rate on the amount taxable input.",
  "The tax payable under this Part for a taxation year by a corporation on its taxable income or taxable income earned in Canada, as the case may be, (in this section referred to as its “amount taxable”) for the year is, except where otherwise provided, (a) 38% of its amount taxable for the year.",
  conditions=["Except where otherwise provided"],
  formula={"rate": ["38/100", {"var": "amtTax"}]},
  amounts=[["basic rate", 38, 100]],
  defLinks=["ITA-2-2", "ITA-248-CORP"]),
R("ITA-123.1-SURTAX", "123.1", "123.1", "duty", "a corporation",
  "There shall be added to the tax otherwise payable under Part I for each taxation year by a corporation (other than a corporation that was throughout the year an investment corporation or a non-resident-owned investment corporation) an amount equal to that proportion of 5% of the amount, if any, by which the tax payable under Part I for the year, determined without reference to this section, sections 123.2 and 126 (except for the purposes of subsection 125(1) and section 125.1), subsections 127(3) and (5), 127.2(1) and 127.3(1) and paragraph 123(1)(b) and subsection 127(13) of the former Act, and as if subsection 124(1) were read without reference to the words “in a province”, exceeds the branch amount in paragraph (b), (c) or (d), that the number of days in the year after June 30, 1985 and before 1987 is of the number of days in the year. For any taxation year after 1986 the day proportion is nil and so is the surtax. The typed formula takes the branch amount and the day proportion as inputs.",
  "There shall be added to the tax otherwise payable under this Part for each taxation year by a corporation (other than a corporation that was throughout the year an investment corporation or a non-resident-owned investment corporation) an amount equal to that proportion of 5% of the amount, if any, by which",
  conditions=["The corporation was not throughout the year an investment corporation or a non-resident-owned investment corporation",
              "Paragraph (b): in the case of a Canadian-controlled private corporation to which subsection 125(1) applies, the amount, if any, by which 15% of the least of the amounts, if any, determined under paragraphs 125(1)(a) to (c) exceeds the amount, if any, determined under paragraph 125.1(1)(b)",
              "Paragraph (c): in the case of a mutual fund corporation, the least of the amounts that would be determined under paragraphs (a) to (c) of the description of A in the definition refundable capital gains tax on hand in subsection 131(6), read without reference to this section",
              "Paragraph (d): in any other case, nil",
              "The proportion counts only the days in the year that are after June 30, 1985 and before 1987"],
  formula={"mul": [{"rate": ["5/100", {"excess": [{"var": "taxBase"}, {"var": "taxB"}]}]}, {"var": "dayProp"}]},
  amounts=[["surtax rate", 5, 100], ["branch rate in paragraph (b)(i)", 15, 100]],
  defLinks=["ITA-248-CORP", "ITA-125-7-CCPC", "ITA-125-1A", "ITA-125-1B", "ITA-125-2"]),
R("ITA-123.3", "123.3", "123.3", "duty",
  "a corporation that is a Canadian-controlled private corporation throughout the year, or a substantive CCPC at any time in the year",
  "There shall be added to the tax otherwise payable under Part I for each taxation year by such a corporation an amount equal to 10 2/3% of the lesser of (a) the corporation's aggregate investment income for the year (within the meaning assigned by subsection 129(4), not encoded in this slice: a named gap) and (b) the amount, if any, by which its taxable income for the year exceeds the least of the amounts determined in respect of it for the year under paragraphs 125(1)(a) to (c).",
  "There shall be added to the tax otherwise payable under this Part for each taxation year by a corporation that is a Canadian-controlled private corporation throughout the year — or a substantive CCPC at any time in the year — an amount equal to 10 2/3% of the lesser of",
  formula={"rate": ["32/300", {"lesser": [{"var": "aii"}, {"excess": [{"var": "ti"}, {"var": "least"}]}]}]},
  amounts=[["refundable tax rate (10 2/3%)", 32, 300]],
  defLinks=["ITA-125-7-CCPC", "ITA-248-SCCPC", "ITA-2-2"]),
R("ITA-123.4-1A", "123.4(1)", "123.4", "definition", "the Act",
  "Full rate taxable income, paragraph (a): for a corporation not described in paragraph (b) or (c), the amount by which that portion of its taxable income for the year (or, for greater certainty, if the corporation is non-resident, that portion of its taxable income earned in Canada for the year) that is subject to tax under subsection 123(1) exceeds the total of (i) any amount deducted under subsection 125.1(1) divided by its general rate reduction percentage, (ii) any amount deducted under subsection 125.1(2) as determined by the formula in that subsection, (iii) its income for the year from a personal services business, and (iv) for a credit union throughout the year that deducted an amount under subsection 125(1) because of subsections 137(3) and (4), the product of the amounts determined for B and C in subsection 137(3). The typed formula takes the four amounts as inputs.",
  "full rate taxable income of a corporation for a taxation year is (a) if the corporation is not a corporation described in paragraph (b) or (c) for the year, the amount by which that portion of the corporation’s taxable income for the year (or, for greater certainty, if the corporation is non-resident, that portion of its taxable income earned in Canada for the year) that is subject to tax under subsection 123(1) exceeds the total of",
  formula={"sub": [{"var": "ti"}, {"add": [{"add": [{"add": [{"var": "dedMP1"}, {"var": "dedMP2"}]}, {"var": "psbInc"}]}, {"var": "cuAmt"}]}]},
  defLinks=["ITA-2-2", "ITA-123.4-1G", "ITA-125-7-PSB"]),
R("ITA-123.4-1B", "123.4(1)", "123.4", "definition", "the Act",
  "Full rate taxable income, paragraph (b): for a corporation that is a Canadian-controlled private corporation throughout the year or a substantive CCPC at any time in the year, the amount by which that portion of its taxable income for the year that is subject to tax under subsection 123(1) exceeds the total of (i) the amounts that would be determined under subparagraphs (a)(i) to (iv), (ii) the least of the amounts determined under paragraphs 125(1)(a) to (c), and (iii) except for a corporation that is throughout the year a cooperative corporation (subsection 136(2)) or a credit union, its aggregate investment income for the year (subsection 129(4), a named gap). The typed formula takes the component amounts as inputs; for a cooperative corporation or a credit union the aggregate investment income input is nil by the paragraph (b)(iii) exception, which the typed formula cannot branch on and which is recorded here.",
  "if the corporation is a Canadian-controlled private corporation throughout the year or a substantive CCPC at any time in the year, the amount by which that portion of the corporation’s taxable income for the year that is subject to tax under subsection 123(1) exceeds the total of",
  conditions=["Paragraph (b)(iii) does not apply to a corporation that is, throughout the year, a cooperative corporation (within the meaning assigned by subsection 136(2)) or a credit union"],
  formula={"sub": [{"var": "ti"}, {"add": [{"add": [{"add": [{"add": [{"var": "dedMP1"}, {"var": "dedMP2"}]}, {"var": "psbInc"}]}, {"var": "cuAmt"}]}, {"add": [{"var": "least"}, {"var": "aii"}]}]}]},
  defLinks=["ITA-2-2", "ITA-125-7-CCPC", "ITA-248-SCCPC", "ITA-125-7-PSB", "ITA-123.4-1G"]),
R("ITA-123.4-1C", "123.4(1)", "123.4", "definition", "the Act",
  "Full rate taxable income, paragraph (c): if the corporation is throughout the year an investment corporation, a mortgage investment corporation or a mutual fund corporation, it is nil.",
  "if the corporation is throughout the year an investment corporation, a mortgage investment corporation or a mutual fund corporation, nil",
  formula={"lit": "0"}),
R("ITA-123.4-1G", "123.4(1)", "123.4", "definition", "the Act",
  "The general rate reduction percentage of a corporation for a taxation year is the total of that proportion of 7% that the days in the year before 2008 are of the days in the year, 8.5% for the days in 2008, 9% for 2009, 10% for 2010, 11.5% for 2011 and 13% for the days after 2011; for a taxation year entirely after 2011 the percentage is 13%. Each proportion divides by the number of days in the year, a variable the Expr type cannot divide by, so the computation is carried in prose with the percentages as amounts: a marked gap of the second kind.",
  "general rate reduction percentage of a corporation for a taxation year is the total of (a) that proportion of 7% that the number of days in the taxation year that are before 2008 is of the number of days in the taxation year",
  amounts=[["rate before 2008", 7, 100], ["rate in 2008", 85, 1000],
           ["rate in 2009", 9, 100], ["rate in 2010", 10, 100],
           ["rate in 2011", 115, 1000], ["rate after 2011", 13, 100]]),
R("ITA-123.4-2", "123.4(2)", "123.4", "permission", "a corporation",
  "There may be deducted from a corporation's tax otherwise payable under Part I for a taxation year the product obtained by multiplying the corporation's general rate reduction percentage for the year by the corporation's full rate taxable income for the year.",
  "There may be deducted from a corporation’s tax otherwise payable under this Part for a taxation year the product obtained by multiplying the corporation’s general rate reduction percentage for the year by the corporation’s full rate taxable income for the year",
  formula={"mul": [{"var": "grrp"}, {"var": "frti"}]},
  defLinks=["ITA-123.4-1G", "ITA-123.4-1A", "ITA-123.4-1B", "ITA-123.4-1C"]),
R("ITA-123.5", "123.5", "123.5", "duty", "a corporation",
  "There shall be added to the tax otherwise payable under Part I for each taxation year by a corporation an amount equal to 5% of the corporation's taxable income for the year from a personal services business.",
  "There shall be added to the tax otherwise payable under this Part for each taxation year by a corporation an amount equal to 5% of the corporation’s taxable income for the year from a personal services business",
  formula={"rate": ["5/100", {"var": "psbTI"}]},
  amounts=[["personal services business rate", 5, 100]],
  defLinks=["ITA-125-7-PSB", "ITA-2-2"]),
R("ITA-124-1", "124(1)", "124", "permission", "a corporation",
  "There may be deducted from the tax otherwise payable by a corporation under Part I for a taxation year an amount equal to 10% of the corporation's taxable income earned in the year in a province.",
  "There may be deducted from the tax otherwise payable by a corporation under this Part for a taxation year an amount equal to 10% of the corporation’s taxable income earned in the year in a province",
  formula={"rate": ["10/100", {"var": "tiep"}]},
  amounts=[["provincial abatement rate", 10, 100]],
  defLinks=["ITA-124-4-TIEP"]),
R("ITA-124-3", "124(3)", "124", "prohibition", "a corporation",
  "Notwithstanding subsection 124(1), no deduction may be made under section 124 from the tax otherwise payable under Part I for a taxation year by a corporation in respect of any taxable income of the corporation for the year that is not, because of an Act of Parliament, subject to tax under Part I, or by a prescribed federal Crown corporation that is an agent of Her Majesty.",
  "Notwithstanding subsection 124(1), no deduction may be made under this section from the tax otherwise payable under this Part for a taxation year by a corporation in respect of any taxable income of the corporation for the year that is not, because of an Act of Parliament, subject to tax under this Part or by a prescribed federal Crown corporation that is an agent of Her Majesty",
  overrides=[O("notwithstanding", "124(1)", "Notwithstanding subsection 124(1)")]),
R("ITA-124-4-PROV", "124(4)", "124", "definition", "the Act",
  "In section 124, province includes the Newfoundland offshore area and the Nova Scotia offshore area.",
  "In this section, province includes the Newfoundland offshore area and the Nova Scotia offshore area"),
R("ITA-124-4-TIEP", "124(4)", "124", "definition", "the Act",
  "Taxable income earned in the year in a province means the amount determined under rules prescribed for that purpose by regulations made on the recommendation of the Minister of Finance. The prescribed rules (Reg. Part IV) are not encoded in this slice: a named gap; the amount is an input to ITA-124-1.",
  "taxable income earned in the year in a province means the amount determined under rules prescribed for the purpose by regulations made on the recommendation of the Minister of Finance",
  defLinks=["ITA-124-4-PROV"]),
R("ITA-125-1A", "125(1)", "125", "definition", "the Act",
  "The paragraph 125(1)(a) amount: the amount, if any, by which the total of (i) the total of all amounts each of which is the amount of income of the corporation for the year from an active business carried on in Canada, other than an amount described in clause (A), (B) or (C) of paragraph (a), (ii) the specified partnership income of the corporation for the year and (ii.1) the specified corporate income of the corporation for the year exceeds the total of (iii) the total of all amounts each of which is a loss of the corporation for the year from an active business carried on in Canada (other than a loss from a business carried on by it as a member of a partnership) and (iv) the specified partnership loss of the corporation for the year. The typed formula carries the total over the encoded definitions.",
  "the amount, if any, by which the total of (i) the total of all amounts each of which is the amount of income of the corporation for the year from an active business carried on in Canada, other than an amount that is",
  formula={"excess": [{"add": [{"add": [{"var": "abi"}, {"var": "spi"}]}, {"var": "sci"}]}, {"add": [{"var": "abl"}, {"var": "spl"}]}]},
  defLinks=["ITA-125-7-IAB", "ITA-125-7-SPI", "ITA-125-7-SCI", "ITA-125-7-SPL", "ITA-125-7-AB"]),
R("ITA-125-1B", "125(1)", "125", "definition", "the Act",
  "The paragraph 125(1)(b) amount: the amount, if any, by which the corporation's taxable income for the year exceeds the total of (i) 100/28 of the total of the amounts that would be deductible under subsection 126(1) from the tax for the year otherwise payable under Part I if those amounts were determined without reference to sections 123.3 and 123.4, (ii) the total of the amounts that would be deductible under subsection 126(2), determined without reference to section 123.4, multiplied by the relevant factor for the year, and (iii) the amount, if any, of the corporation's taxable income for the year that is not, because of an Act of Parliament, subject to tax under Part I. Section 126 and the relevant factor are not encoded in this slice: named gaps, carried as inputs to the typed formula.",
  "the amount, if any, by which the corporation’s taxable income for the year exceeds the total of (i) 100/28 of the total of the amounts that would be deductible under subsection 126(1) from the tax for the year otherwise payable under this Part by it if those amounts were determined without reference to sections 123.3 and 123.4",
  formula={"excess": [{"var": "ti"}, {"add": [{"add": [{"mul": [{"lit": "100/28"}, {"var": "ftc1"}]}, {"mul": [{"var": "ftc2"}, {"var": "relFactor"}]}]}, {"var": "nonTaxTI"}]}]},
  amounts=[["gross-up factor in paragraph (b)(i)", 100, 28]],
  defLinks=["ITA-2-2"]),
R("ITA-125-1", "125(1)", "125", "permission",
  "a corporation that was, throughout the taxation year, a Canadian-controlled private corporation",
  "There may be deducted from the tax otherwise payable under Part I for a taxation year by a corporation that was, throughout the taxation year, a Canadian-controlled private corporation, an amount equal to the corporation's small business deduction rate for the taxation year multiplied by the least of (a) the paragraph (1)(a) amount, (b) the paragraph (1)(b) amount and (c) the corporation's business limit for the year.",
  "There may be deducted from the tax otherwise payable under this Part for a taxation year by a corporation that was, throughout the taxation year, a Canadian-controlled private corporation, an amount equal to the corporation’s small business deduction rate for the taxation year multiplied by the least of",
  formula={"mul": [{"var": "sbdRate"}, {"lesser": [{"var": "amtA"}, {"lesser": [{"var": "amtB"}, {"var": "busLimit"}]}]}]},
  defLinks=["ITA-125-7-CCPC", "ITA-125-1A", "ITA-125-1B", "ITA-125-1.1-RATE", "ITA-125-2"]),
R("ITA-125-1.1-RATE", "125(1.1)", "125", "definition", "the Act",
  "A corporation's small business deduction rate for a taxation year is the total of that proportion of 17.5% that the days in the year before 2018 are of the days in the year, that proportion of 18% that the days in 2018 are of the days in the year, and that proportion of 19% that the days after 2018 are of the days in the year; for a taxation year entirely after 2018 the rate is 19%. The proportions divide by the number of days in the year, a variable the Expr type cannot divide by, so the computation is carried in prose with the percentages as amounts: a marked gap of the second kind. Paragraphs (d) and (e) are repealed and not encoded.",
  "a corporation’s small business deduction rate for a taxation year is the total of (a) that proportion of 17.5% that the number of days in the taxation year that are before 2018 is of the number of days in the taxation year",
  amounts=[["rate before 2018", 175, 1000], ["rate in 2018", 18, 100],
           ["rate after 2018", 19, 100]]),
R("ITA-125-2", "125(2)", "125", "definition", "the Act",
  "A corporation's business limit for a taxation year is $500,000 unless the corporation is associated in the taxation year with one or more other Canadian-controlled private corporations, in which case, except as otherwise provided in section 125, its business limit is nil. Whether corporations are associated is determined under section 256, which is not encoded in this slice: a named gap; the association status is an input.",
  "a corporation’s business limit for a taxation year is $500,000 unless the corporation is associated in the taxation year with one or more other Canadian-controlled private corporations, in which case, except as otherwise provided in this section, its business limit is nil",
  amounts=[["business limit", 500000, 1]],
  overrides=[O("exception", "125(3)", "except as otherwise provided in this section",
               "The phrase displaces the nil limit where subsections (3), (4), (5) or (5.1) provide otherwise; one quoted phrase carries the four edges."),
             O("exception", "125(4)", "except as otherwise provided in this section"),
             O("exception", "125(5)", "except as otherwise provided in this section"),
             O("exception", "125(5.1)", "except as otherwise provided in this section")],
  defLinks=["ITA-125-7-CCPC"]),
R("ITA-125-3", "125(3)", "125", "definition", "the Act",
  "Notwithstanding subsection (2), if all the Canadian-controlled private corporations that are associated with each other in a taxation year file with the Minister in prescribed form an agreement that assigns for the purpose of section 125 a percentage to one or more of them for the year, the business limit for the year of each of the corporations is (a) if the total of the percentages assigned in the agreement does not exceed 100%, $500,000 multiplied by the percentage assigned to that corporation in the agreement, and (b) in any other case, nil. The typed formula carries paragraph (a).",
  "if all the Canadian-controlled private corporations that are associated with each other in a taxation year file with the Minister in prescribed form an agreement that assigns for the purpose of this section a percentage to one or more of them for the year, the business limit for the year of each of the corporations is (a) if the total of the percentages assigned in the agreement does not exceed 100%, $500,000 multiplied by the percentage assigned to that corporation in the agreement",
  overrides=[O("notwithstanding", "125(2)", "Notwithstanding subsection (2)")],
  formula={"mul": [{"lit": "500000"}, {"var": "pct"}]},
  amounts=[["business limit", 500000, 1],
           ["total percentages cap in paragraph (a)", 100, 100]],
  defLinks=["ITA-125-7-CCPC"]),
R("ITA-125-3.1", "125(3.1)", "125", "definition", "the Act",
  "The business limit for the year of a corporation under subsection (2), (3) or (4) is reduced by the total of all amounts each of which is the portion, if any, of the business limit that the corporation assigns to another corporation under subsection (3.2).",
  "The business limit for the year of a corporation under subsection (2), (3) or (4) is reduced by the total of all amounts each of which is the portion, if any, of the business limit that the corporation assigns to another corporation under subsection (3.2)",
  formula={"sub": [{"var": "busLimit"}, {"var": "assigned"}]},
  defLinks=["ITA-125-2"]),
R("ITA-125-3.2", "125(3.2)", "125", "permission",
  "a Canadian-controlled private corporation (the first corporation)",
  "For the purpose of section 125, a Canadian-controlled private corporation may assign all or any portion of its business limit under subsection (2), (3) or (4) for a taxation year of the first corporation to another Canadian-controlled private corporation for a taxation year of the second corporation, if the conditions in paragraphs (a) to (d) hold; the amount assigned must not exceed the amount determined by the formula A − B in paragraph (c), whose cap the typed formula carries.",
  "a Canadian-controlled private corporation (in this subsection referred to as the first corporation ) may assign all or any portion of its business limit under subsection (2), (3) or (4) for a taxation year of the first corporation to another Canadian-controlled private corporation (in this subsection referred to as the second corporation ) for a taxation year of the second corporation if",
  conditions=["The second corporation has an amount of income, for its taxation year, referred to in subparagraph (a)(i) of the definition specified corporate income in subsection (7) from the provision of services or property directly to the first corporation",
              "The first corporation's taxation year ends in the second corporation's taxation year",
              "The amount assigned does not exceed A − B, where A is the amount of income referred to in the first condition and B is the portion of that amount that is deductible by the first corporation in respect of the amount of income referred to in clause (1)(a)(i)(A) or (B) for the year",
              "A prescribed form is filed with the Minister by the first corporation in its return of income for its taxation year and by the second corporation in its return of income for its taxation year"],
  formula={"sub": [{"var": "sciAmt"}, {"var": "dedAmt"}]},
  defLinks=["ITA-125-7-CCPC", "ITA-125-7-SCI", "ITA-125-2", "ITA-125-1A"]),
R("ITA-125-4", "125(4)", "125", "power", "the Minister",
  "If any of the Canadian-controlled private corporations that are associated with each other in a taxation year has failed to file with the Minister an agreement as contemplated by subsection (3) within 30 days after notice in writing by the Minister has been forwarded to any of them that such an agreement is required for the purpose of any assessment of tax under Part I, the Minister shall, for the purpose of section 125, allocate an amount to one or more of them for the taxation year; the total amount so allocated must equal the least of the amounts that would, if none of the corporations were associated with any other corporation during the year and if the Act were read without reference to subsections (5) and (5.1), be the business limits of the corporations for the year.",
  "the Minister shall, for the purpose of this section, allocate an amount to one or more of them for the taxation year",
  defLinks=["ITA-125-7-CCPC", "ITA-125-2"]),
R("ITA-125-5A", "125(5)", "125", "definition", "the Act",
  "Special rules for business limit, paragraph (a): notwithstanding subsections (2), (3) and (4), where a Canadian-controlled private corporation has more than one taxation year ending in the same calendar year and it is associated in two or more of those taxation years with another Canadian-controlled private corporation that has a taxation year ending in that calendar year, the business limit of the first corporation for each taxation year ending in the calendar year in which it is associated with the other corporation that ends after the first such taxation year ending in that calendar year is, subject to paragraph (b), an amount equal to the lesser of (i) its business limit determined under subsection (3) or (4) for the first such taxation year and (ii) its business limit determined under subsection (3) or (4) for the particular taxation year. The typed formula carries the lesser.",
  "where a Canadian-controlled private corporation (in this paragraph referred to as the “first corporation”) has more than one taxation year ending in the same calendar year and it is associated in 2 or more of those taxation years with another Canadian-controlled private corporation that has a taxation year ending in that calendar year, the business limit of the first corporation for each taxation year ending in the calendar year in which it is associated with the other corporation that ends after the first such taxation year ending in that calendar year is, subject to the application of paragraph 125(5)(b), an amount equal to the lesser of",
  overrides=[O("notwithstanding", "125(2)", "Notwithstanding subsections (2), (3) and (4)",
               "One quoted phrase carries the three edges to subsections (2), (3) and (4); the full note sits on this first edge."),
             O("notwithstanding", "125(3)", "Notwithstanding subsections (2), (3) and (4)"),
             O("notwithstanding", "125(4)", "Notwithstanding subsections (2), (3) and (4)"),
             O("subjectTo", "125(5)(b)", "subject to the application of paragraph 125(5)(b)",
               "The target is the sibling paragraph of the same subsection; no rule in the slice carries provision 125(5)(b) (ITA-125-5B carries 125(5)), so the edge is marked unencoded.")],
  formula={"lesser": [{"var": "blFirst"}, {"var": "blPart"}]},
  defLinks=["ITA-125-7-CCPC", "ITA-125-2"]),
R("ITA-125-5B", "125(5)", "125", "definition", "the Act",
  "Special rules for business limit, paragraph (b): where a Canadian-controlled private corporation has a taxation year that is less than 51 weeks, its business limit for the year is that proportion of its business limit for the year determined without reference to this paragraph that the number of days in the year is of 365. The typed formula carries the proportion over the constant 365.",
  "where a Canadian-controlled private corporation has a taxation year that is less than 51 weeks, its business limit for the year is that proportion of its business limit for the year determined without reference to this paragraph that the number of days in the year is of 365",
  conditions=["The taxation year is less than 51 weeks"],
  formula={"mul": [{"var": "busLimit"}, {"rate": ["1/365", {"var": "days"}]}]},
  amounts=[["days in a full year", 365, 1]],
  defLinks=["ITA-125-7-CCPC", "ITA-125-2"]),
R("ITA-125-5.1", "125(5.1)", "125", "definition", "the Act",
  "Business limit reduction: notwithstanding subsections (2), (3), (4) and (5), a Canadian-controlled private corporation's business limit for a particular taxation year ending in a calendar year is the amount, if any, by which its business limit otherwise determined for the particular taxation year exceeds the greater of (a) the amount determined by the formula A × B ÷ $90,000, where A is that business limit and B is 0.225% × (C − $10 million), C being the taxable capital employed in Canada (within the meaning assigned by subsection 181.2(1) or 181.3(1) or section 181.4, not encoded in this slice: a named gap) of the corporation or its associated corporations for the years described in subparagraphs (a)(i) to (iii) of the description of C, and (b) the amount determined by the formula D/$500,000 × 5(E − $50,000), where D is the amount determined for A and E is the total of the adjusted aggregate investment income of the corporation and of any corporation with which it is associated, for their taxation years ending in the preceding calendar year. Convention recorded: the two inner differences (C − $10 million) and (E − $50,000) are carried floored at zero, so the reduction cannot increase the limit; an unfloored literal reading of the inner formulas would increase it where both terms are negative, and the strain is recorded here rather than encoded.",
  "a Canadian-controlled private corporation’s business limit for a particular taxation year ending in a calendar year is the amount, if any, by which its business limit otherwise determined for the particular taxation year exceeds the greater of (a) the amount determined by the formula A × B ÷ $90,000 where A is the amount that would, but for this subsection, be the corporation’s business limit for the particular taxation year, and B is the amount determined by the formula 0.225% × (C – $10 million) where C is",
  overrides=[O("notwithstanding", "125(2)", "Notwithstanding subsections (2), (3), (4) and (5)",
               "One quoted phrase carries the four edges to subsections (2), (3), (4) and (5); the full note sits on this first edge."),
             O("notwithstanding", "125(3)", "Notwithstanding subsections (2), (3), (4) and (5)"),
             O("notwithstanding", "125(4)", "Notwithstanding subsections (2), (3), (4) and (5)"),
             O("notwithstanding", "125(5)", "Notwithstanding subsections (2), (3), (4) and (5)")],
  formula={"excess": [{"var": "busLimit"}, {"greater": [{"mul": [{"var": "busLimit"}, {"rate": ["1/90000", {"rate": ["225/100000", {"excess": [{"var": "tcec"}, {"lit": "10000000"}]}]}]}]}, {"mul": [{"rate": ["1/500000", {"var": "busLimit"}]}, {"mul": [{"lit": "5"}, {"excess": [{"var": "aaii"}, {"lit": "50000"}]}]}]}]}]},
  amounts=[["taxable capital threshold", 10000000, 1],
           ["adjusted aggregate investment income threshold", 50000, 1],
           ["divisor in paragraph (a)", 90000, 1],
           ["divisor in paragraph (b)", 500000, 1],
           ["taxable capital rate", 225, 100000],
           ["multiplier in paragraph (b)", 5, 1]],
  defLinks=["ITA-125-7-CCPC", "ITA-125-7-AAII", "ITA-125-2"]),
R("ITA-125-5.2", "125(5.2)", "125", "definition", "the Act",
  "Anti-avoidance: a particular corporation and another corporation are deemed to be associated with each other at a particular time for the purposes of paragraph (5.1)(b) if (a) the particular corporation lends or transfers property at any time, directly or indirectly, by means of a trust or by any other means whatever, to the other corporation, (b) the other corporation is, at the particular time, related to the particular corporation but is not associated with it, and (c) it may reasonably be considered that one of the reasons the loan or transfer was made was to reduce the amount determined for E in paragraph (5.1)(b) in respect of the particular corporation, or of any corporation with which it is associated, for a taxation year.",
  "A particular corporation and another corporation are deemed to be associated with each other at a particular time for the purposes of paragraph (5.1)(b) if",
  overrides=[O("deeming", "paragraph 125(5.1)(b)",
               "are deemed to be associated with each other at a particular time for the purposes of paragraph (5.1)(b)",
               "Deeming edge: the target is the association status the paragraph (5.1)(b) computation presupposes, not an encoded provision.")],
  defLinks=["ITA-125-5.1", "ITA-125-7-AAII"]),
R("ITA-125-6", "125(6)", "125", "definition", "the Act",
  "Corporate partnerships: where in a taxation year a corporation is a member of a particular partnership and in the year the corporation or a corporation with which it is associated in the year is a member of one or more other partnerships and it may reasonably be considered that one of the main reasons for the separate existence of the partnerships is to increase the amount of a deduction of any corporation under subsection 125(1), the specified partnership income of the corporation for the year shall, for the purposes of section 125, be computed in respect of those partnerships as if all amounts each of which is the income of one of the partnerships for a fiscal period ending in the year from an active business carried on in Canada were nil except for the greatest of those amounts.",
  "the specified partnership income of the corporation for the year shall, for the purposes of this section, be computed in respect of those partnerships as if all amounts each of which is the income of one of the partnerships for a fiscal period ending in the year from an active business carried on in Canada were nil except for the greatest of those amounts",
  overrides=[O("deeming", "the partnership incomes in the specified partnership income computation",
               "be computed in respect of those partnerships as if all amounts each of which is the income of one of the partnerships for a fiscal period ending in the year from an active business carried on in Canada were nil except for the greatest of those amounts",
               "The subsection directs a fictional computation; the as-if direction is carried as a deeming, as the sibling fictions in subsections (5.2), (6.1), (6.2) and (6.3) are.")],
  defLinks=["ITA-125-7-SPI"]),
R("ITA-125-6.1", "125(6.1)", "125", "definition", "the Act",
  "For the purposes of section 125, a corporation that is a member, or is deemed by this subsection to be a member, of a partnership that is a member of another partnership shall be deemed to be a member of the other partnership, and the corporation's share of the income of the other partnership for a fiscal period shall be deemed to be equal to the amount of that income to which the corporation was directly or indirectly entitled. The provision deems twice; each deeming carries its own edge.",
  "a corporation that is a member, or is deemed by this subsection to be a member, of a partnership that is a member of another partnership shall be deemed to be a member of the other partnership",
  overrides=[O("deeming", "membership of the other partnership",
               "shall be deemed to be a member of the other partnership",
               "First deeming in the provision."),
             O("deeming", "the corporation's share of the other partnership's income",
               "the corporation’s share of the income of the other partnership for a fiscal period shall be deemed to be equal to the amount of that income to which the corporation was directly or indirectly entitled")]),
R("ITA-125-6.2", "125(6.2)", "125", "definition", "the Act",
  "Notwithstanding any other provision of section 125, where a corporation is a member of a partnership that was controlled, directly or indirectly in any manner whatever, by one or more non-resident persons, by one or more public corporations (other than a prescribed venture capital corporation) or by any combination thereof at any time in its fiscal period ending in a taxation year of the corporation, the income of the partnership for that fiscal period from an active business carried on in Canada shall, for the purposes of computing the specified partnership income of a corporation for the year, be deemed to be nil.",
  "where a corporation is a member of a partnership that was controlled, directly or indirectly in any manner whatever, by one or more non-resident persons, by one or more public corporations (other than a prescribed venture capital corporation) or by any combination thereof at any time in its fiscal period ending in a taxation year of the corporation, the income of the partnership for that fiscal period from an active business carried on in Canada shall, for the purposes of computing the specified partnership income of a corporation for the year, be deemed to be nil",
  overrides=[O("notwithstanding", "this section", "Notwithstanding any other provision of this section"),
             O("deeming", "the partnership's income from an active business carried on in Canada",
               "the income of the partnership for that fiscal period from an active business carried on in Canada shall, for the purposes of computing the specified partnership income of a corporation for the year, be deemed to be nil")],
  defLinks=["ITA-125-7-SPI", "ITA-125-6.3"]),
R("ITA-125-6.3", "125(6.3)", "125", "definition", "the Act",
  "For the purposes of subsection 125(6.2), a partnership shall be deemed to be controlled by one or more persons at any time if the total of the shares of that person or those persons of the income of the partnership from any source for the fiscal period of the partnership that includes that time exceeds 1/2 of the income of the partnership from that source for that period.",
  "For the purposes of subsection 125(6.2), a partnership shall be deemed to be controlled by one or more persons at any time if the total of the shares of that person or those persons of the income of the partnership from any source for the fiscal period of the partnership that includes that time exceeds 1/2 of the income of the partnership from that source for that period",
  overrides=[O("deeming", "control of the partnership",
               "a partnership shall be deemed to be controlled by one or more persons at any time")],
  amounts=[["control threshold", 1, 2]]),
R("ITA-125-7-AA", "125(7)", "125", "definition", "the Act",
  "Active asset, of a particular corporation at any time, means property that is (a) used at that time principally in an active business carried on primarily in Canada by the particular corporation or by a Canadian-controlled private corporation related to it, (b) a share of the capital stock of another corporation connected with the particular corporation (within the meaning assigned by subsection 186(4), a named gap) where the share would be a qualified small business corporation share (subsection 110.6(1), a named gap) on the stated reading substitutions, or (c) an interest of at least 10% by fair market value in a partnership whose property met the stated 50% and all-or-substantially-all fair market value tests over the 24-month period and at that time.",
  "active asset , of a particular corporation at any time, means property that is (a) used at that time principally in an active business carried on primarily in Canada by the particular corporation or by a Canadian-controlled private corporation that is related to the particular corporation",
  amounts=[["partnership interest threshold in paragraph (c)", 10, 100],
           ["partnership property threshold in paragraph (c)", 50, 100],
           ["period in paragraph (c)(ii), months", 24, 1]],
  defLinks=["ITA-125-7-AB", "ITA-125-7-CCPC"]),
R("ITA-125-7-AB", "125(7)", "125", "definition", "the Act",
  "Active business carried on by a corporation means any business carried on by the corporation other than a specified investment business or a personal services business, and includes an adventure or concern in the nature of trade.",
  "active business carried on by a corporation means any business carried on by the corporation other than a specified investment business or a personal services business and includes an adventure or concern in the nature of trade",
  defLinks=["ITA-248-BUSINESS", "ITA-125-7-SIB", "ITA-125-7-PSB"]),
R("ITA-125-7-AAII", "125(7)", "125", "definition", "the Act",
  "Adjusted aggregate investment income, of a corporation (other than one deemed not to be a private corporation by subsection 136(1) or 137(7) or section 141.1) for a taxation year, means the amount that would be its aggregate investment income (as defined in subsection 129(4), not encoded in this slice: a named gap) for the year if paragraphs (a) and (b)(iii) of that definition and paragraph (a) of the definition income or loss in subsection 129(4) were read as subsection 125(7) restates them, and no amount were deducted under subsection 91(4) (a named gap) in computing its income for the year.",
  "adjusted aggregate investment income , of a corporation (other than a corporation that is deemed not to be a private corporation by subsection 136(1) or 137(7) or section 141.1) for a taxation year, means the amount that would be the aggregate investment income (as defined in subsection 129(4)) of the corporation for the year, if",
  defLinks=["ITA-125-7-AA"]),
R("ITA-125-7-CCPC", "125(7)", "125", "definition", "the Act",
  "Canadian-controlled private corporation means a private corporation that is a Canadian corporation, other than (a) a corporation controlled, directly or indirectly in any manner whatever, by one or more non-resident persons, by one or more public corporations (other than a prescribed venture capital corporation), by one or more corporations described in paragraph (c), or by any combination of them, (b) a corporation that would, if each share of a corporation owned by a non-resident person, a public corporation (other than a prescribed venture capital corporation) or a corporation described in paragraph (c) were owned by a particular person, be controlled by the particular person, (c) a corporation a class of the shares of the capital stock of which is listed on a designated stock exchange, or (d) in the stated applications (including subsections 89(4) to (6), (8) to (10) and 249(3.1) and the definitions excessive eligible dividend designation, general rate income pool and low rate income pool in subsection 89(1)), a corporation that has made an election under subsection 89(11) and has not revoked it under subsection 89(12).",
  "Canadian-controlled private corporation means a private corporation that is a Canadian corporation other than (a) a corporation controlled, directly or indirectly in any manner whatever, by one or more non-resident persons, by one or more public corporations (other than a prescribed venture capital corporation), by one or more corporations described in paragraph (c), or by any combination of them",
  defLinks=["ITA-248-PRIVCORP", "ITA-248-CANCORP"]),
R("ITA-125-7-DM", "125(7)", "125", "definition", "the Act",
  "Designated member, of a particular partnership in a taxation year, means a Canadian-controlled private corporation that provides (directly or indirectly, in any manner whatever) services or property to the particular partnership at any time in the corporation's taxation year where, at any time in the year, (a) the corporation is not a member of the particular partnership, and (b) either one of its shareholders holds a direct or indirect interest in the particular partnership, or, if not, the corporation does not deal at arm's length with a person that holds a direct or indirect interest in the particular partnership and it is not the case that all or substantially all of the corporation's income for the year from an active business is from providing services or property to arm's length persons or to arm's length partnerships other than the particular partnership, on the terms paragraph (b) states.",
  "designated member , of a particular partnership in a taxation year, means a Canadian-controlled private corporation that provides (directly or indirectly, in any manner whatever) services or property to the particular partnership at any time in the corporation’s taxation year where, at any time in the year,",
  defLinks=["ITA-125-7-CCPC", "ITA-125-7-IAB"]),
R("ITA-125-7-IAB", "125(7)", "125", "definition", "the Act",
  "Income of the corporation for the year from an active business means the total of (a) the corporation's income for the year from an active business carried on by it, including any income for the year pertaining to or incident to that business, other than income for the year from a source in Canada that is a property (within the meaning assigned by subsection 129(4), a named gap), and (b) the amount, if any, included under subsection 12(10.2) in computing the corporation's income for the year. The Division B income computation behind it is the ita-income-basics gap.",
  "income of the corporation for the year from an active business means the total of (a) the corporation’s income for the year from an active business carried on by it including any income for the year pertaining to or incident to that business, other than income for the year from a source in Canada that is a property (within the meaning assigned by subsection 129(4)), and (b) the amount, if any, included under subsection 12(10.2) in computing the corporation’s income for the year",
  defLinks=["ITA-125-7-AB"]),
R("ITA-125-7-PSB", "125(7)", "125", "definition", "the Act",
  "Personal services business carried on by a corporation in a taxation year means a business of providing services where (a) an individual who performs services on behalf of the corporation (an incorporated employee), or (b) any person related to the incorporated employee, is a specified shareholder of the corporation and the incorporated employee would reasonably be regarded as an officer or employee of the person or partnership to whom the services were provided but for the existence of the corporation, unless (c) the corporation employs in the business throughout the year more than five full-time employees, or (d) the amount paid or payable to the corporation in the year for the services is received or receivable from a corporation with which it was associated in the year.",
  "personal services business carried on by a corporation in a taxation year means a business of providing services where",
  amounts=[["full-time employee threshold in paragraph (c)", 5, 1]]),
R("ITA-125-7-SCI", "125(7)", "125", "definition", "the Act",
  "Specified corporate income, of a corporation for a taxation year, means the lesser of (a) the lesser of (i) the total of all amounts each of which is income (other than specified farming or fishing income) from an active business of the corporation for the year from the provision of services or property to a private corporation (directly or indirectly, in any manner whatever), where at any time in the year the corporation, one of its shareholders, or a person not dealing at arm's length with either holds a direct or indirect interest in the private corporation and the all-or-substantially-all arm's length condition in clause (B) is not met, and (ii) the total of the portions, if any, of the business limit of a private corporation described in subparagraph (i) that it assigns to the corporation under subsection (3.2), and (b) an amount that the Minister determines to be reasonable in the circumstances. The nested least-of computation is carried in prose in this definition; the amounts it produces are inputs to ITA-125-1A.",
  "specified corporate income, of a corporation for a taxation year, means the lesser of (a) the lesser of (i) the total of all amounts each of which is income (other than specified farming or fishing income of the corporation for the year) from an active business of the corporation for the year from the provision of services or property to a private corporation (directly or indirectly, in any manner whatever) if",
  defLinks=["ITA-125-7-SFFI", "ITA-125-7-IAB", "ITA-125-2"]),
R("ITA-125-7-SFFI", "125(7)", "125", "definition", "the Act",
  "Specified farming or fishing income, of a particular corporation for a taxation year, means income of the particular corporation (other than an amount included in its income under subsection 135(7)) if (a) the income is from the sale of the farming products or fishing catches of the particular corporation's farming or fishing business to another corporation, and (b) the particular corporation deals at arm's length with the other corporation.",
  "specified farming or fishing income , of a particular corporation for a taxation year, means income of the particular corporation (other than an amount included in the particular corporation’s income under subsection 135(7)), if (a) the income is from the sale of the farming products or fishing catches of the particular corporation’s farming or fishing business to another corporation, and (b) the particular corporation deals at arm’s length with the other corporation"),
R("ITA-125-7-SIB", "125(7)", "125", "definition", "the Act",
  "Specified investment business, carried on by a corporation in a taxation year, means a business (other than a business carried on by a credit union or a business of leasing property other than real or immovable property) the principal purpose of which is to derive income (including interest, dividends, rents and royalties) from property, but, except where the corporation was a prescribed labour-sponsored venture capital corporation at any time in the year, does not include a business carried on by the corporation in the year where (a) the corporation employs in the business throughout the year more than 5 full-time employees, or (b) an associated corporation provides, in the course of carrying on an active business, managerial, administrative, financial, maintenance or other similar services to the corporation in the year and the corporation could reasonably be expected to require more than 5 full-time employees if those services had not been provided.",
  "specified investment business , carried on by a corporation in a taxation year, means a business (other than a business carried on by a credit union or a business of leasing property other than real or immovable property) the principal purpose of which is to derive income (including interest, dividends, rents and royalties) from property but, except where the corporation was a prescribed labour-sponsored venture capital corporation at any time in the year, does not include a business carried on by the corporation in the year where",
  amounts=[["full-time employee threshold", 5, 1]],
  defLinks=["ITA-248-BUSINESS", "ITA-125-7-AB"]),
R("ITA-125-7-SPBL", "125(7)", "125", "definition", "the Act",
  "Specified partnership business limit, of a person for a taxation year, at any particular time, means the amount determined by the formula (K/L) × M − T, where K is the person's share of the income (determined in accordance with Subdivision J of Division B, the ita-income-basics gap) of partnerships of which the person was a member, for fiscal periods ending in the year, from active businesses carried on in Canada, L is the partnerships' income for those fiscal periods from such businesses, M is the lesser of the $500,000 business limit for an unassociated corporation and the product (Q/R) × S over the fiscal periods ending in the year (Q the amount in paragraph (a) of the description of M, R 365, S the total days in those fiscal periods), and T is the total of the amounts the person assigns under subsection (8). The formula divides by the variable L, which the Expr type cannot state, so it is carried in prose: a marked gap of the second kind.",
  "specified partnership business limit, of a person for a taxation year, at any particular time, means the amount determined by the formula (K/L) × M – T where K is",
  amounts=[["business limit in the description of M", 500000, 1],
           ["days in the description of M", 365, 1]],
  defLinks=["ITA-125-7-AB", "ITA-125-2"]),
R("ITA-125-7-SPI", "125(7)", "125", "definition", "the Act",
  "Specified partnership income of a corporation for a taxation year means the amount determined by the formula A + B, where A is the total of all amounts each of which is an amount in respect of a partnership of which the corporation was a member, or a designated member, in the year equal to the least of (a) the amount determined by the formula G − H over the partnership's active business carried on in Canada (G the corporation's shares of partnership income, its income from providing services or property to the partnership, and amounts included under subsections 34.2(2), (3) and (12), a named gap; H the amounts deducted in computing that income), (b) the corporation's specified partnership business limit for the year if it was a member, or the total assigned to it under subsection (8) (nil if none) if it was a designated member, and (c) nil in the stated services-or-property circumstances of subparagraph (c)(ii), and B is the lesser of (a) the total of the amounts determined under subparagraphs 125(1)(a)(iii) and (iv) and (b) the total of the amounts determined by the formula N − O in respect of each such partnership. The nested least-of computation is carried in prose in this definition; the amount it produces is an input to ITA-125-1A.",
  "specified partnership income of a corporation for a taxation year means the amount determined by the formula A + B where A is the total of all amounts each of which is an amount in respect of a partnership of which the corporation was a member, or a designated member, in the year equal to the least of",
  defLinks=["ITA-125-7-SPBL", "ITA-125-7-DM"]),
R("ITA-125-7-SPL", "125(7)", "125", "definition", "the Act",
  "Specified partnership loss of a corporation for a taxation year means the total of all amounts each of which is an amount in respect of a partnership of which the corporation was a member in the year determined by the formula A + B, where A is the total of the corporation's shares of the loss (determined in accordance with Subdivision J of Division B, the ita-income-basics gap) of the partnership for a fiscal period ending in the year from an active business carried on in Canada by the corporation as a member of the partnership, and B is the total of the amounts determined by the formula G − H with the amounts determined for G and H in the definition specified partnership income interchanged. The computation is carried in prose in this definition; the amount it produces is an input to ITA-125-1A.",
  "specified partnership loss of a corporation for a taxation year means the total of all amounts each of which is an amount in respect of a partnership of which the corporation was a member in the year determined by the formula A + B where A is",
  defLinks=["ITA-125-7-SPI"]),
R("ITA-125-8", "125(8)", "125", "permission",
  "a person that is a member of a partnership in a taxation year",
  "For the purpose of the definition specified partnership income in subsection (7), a person that is a member of a partnership in a taxation year may assign to a designated member of the partnership, for a taxation year of the designated member, all or any portion of the person's specified partnership business limit (determined without reference to this assignment) in respect of the person's taxation year, if the conditions in paragraphs (a) to (c) hold.",
  "a person that is a member of a partnership in a taxation year may assign to a designated member of the partnership — for a taxation year of the designated member — all or any portion of the person’s specified partnership business limit (determined without reference to this assignment) in respect of the person’s taxation year if",
  conditions=["The person is described in paragraph (b) of the definition designated member in subsection (7) in respect of the designated member in the designated member's taxation year",
              "The specified partnership business limit of the person is in respect of a fiscal period of the partnership that ends in the designated member's taxation year",
              "A prescribed form is filed with the Minister by the designated member in its return of income for its taxation year and by the person in its return of income for its taxation year"],
  defLinks=["ITA-125-7-SPBL", "ITA-125-7-DM", "ITA-125-7-SPI"]),
R("ITA-125-9", "125(9)", "125", "prohibition", "a corporation",
  "If a corporation provides services or property to a person or partnership that holds a direct or indirect interest in a particular partnership or corporation and one of the reasons for the provision of the services or property to the person or partnership, instead of to the particular partnership or corporation, is to avoid the application of subparagraph (1)(a)(ii) or (ii.1) in respect of the income from the provision of the services or property, no amount in respect of the corporation's income from the provision of the services or property is to be included in the total amount determined under paragraph (1)(a).",
  "no amount in respect of the corporation’s income from the provision of the services or property is to be included in the total amount determined under paragraph (1)(a)",
  defLinks=["ITA-125-1A"]),
R("ITA-125-10", "125(10)", "125", "definition", "the Act",
  "Computational rule: for the purpose of determining an amount for a taxation year in respect of a corporation under clause (1)(a)(i)(B) or subparagraph (1)(a)(ii.1), an amount of income is to be excluded if the amount is (a) income from an active business of the corporation for the year from the provision of services or property to another corporation with which the corporation is associated, and (b) not deductible by the associated corporation for its taxation year in respect of an amount included in the income of the associated corporation that is (i) referred to in any of clauses (1)(a)(i)(A) to (C), or (ii) reasonable to consider as being attributable to or derived from an amount referred to in clause (1)(a)(i)(C).",
  "an amount of income is to be excluded if the amount is (a) income from an active business of the corporation for the year from the provision of services or property to another corporation with which the corporation is associated (in this subsection referred to as the associated corporation ); and (b) not deductible by the associated corporation for its taxation year in respect of an amount included in the income of the associated corporation that is",
  defLinks=["ITA-125-1A", "ITA-125-7-SCI"]),
R("ITA-125.1-1", "125.1(1)", "125.1", "permission", "a corporation",
  "There may be deducted from the tax otherwise payable under Part I by a corporation for a taxation year an amount equal to the corporation's general rate reduction percentage for the taxation year (within the meaning assigned by subsection 123.4(1)) multiplied by the lesser of (a) the amount, if any, by which the corporation's Canadian manufacturing and processing profits for the year exceed, where the corporation was a Canadian-controlled private corporation throughout the year, the least of the amounts determined under paragraphs 125(1)(a) to (c) in respect of the corporation for the year, and (b) the amount, if any, by which the corporation's taxable income for the year exceeds the total of (i) where the corporation was a Canadian-controlled private corporation throughout the year, that least amount, (ii) the total of the amounts that would be deductible under subsection 126(2), determined without reference to section 123.4, multiplied by the relevant factor for the year, and (iii) where the corporation was a Canadian-controlled private corporation throughout the year, its aggregate investment income for the year (within the meaning assigned by subsection 129(4), a named gap). The typed formula carries the computation with the least amount, the section 126(2) product and the aggregate investment income as inputs; for a corporation that is not a Canadian-controlled private corporation throughout the year the two CCPC-only subtractions take nil inputs.",
  "There may be deducted from the tax otherwise payable under this Part by a corporation for a taxation year an amount equal to the corporation’s general rate reduction percentage for the taxation year (within the meaning assigned by subsection 123.4(1)) multiplied by the lesser of",
  formula={"mul": [{"var": "grrp"}, {"lesser": [{"excess": [{"var": "cmpp"}, {"var": "least"}]}, {"excess": [{"var": "ti"}, {"add": [{"var": "least"}, {"add": [{"mul": [{"var": "ftc2"}, {"var": "relFactor"}]}, {"var": "aii"}]}]}]}]}]},
  defLinks=["ITA-123.4-1G", "ITA-125.1-3-CMPP", "ITA-125-1A", "ITA-125-1B", "ITA-2-2", "ITA-125-7-CCPC", "ITA-125-2"]),
R("ITA-125.1-2", "125.1(2)", "125.1", "permission",
  "a corporation that generates electrical energy for sale, or produces steam for sale, in a taxation year",
  "A corporation that generates electrical energy for sale, or produces steam for sale, in a taxation year may deduct from its tax otherwise payable under Part I for the year an amount equal to its general rate reduction percentage for the taxation year (within the meaning assigned by subsection 123.4(1)) multiplied by the amount determined by the formula A − B, where A is the amount, if any, that would, if the definition manufacturing or processing in subsection (3) and in subsection 1104(9) of the Income Tax Regulations were read without reference to paragraph (h) of those definitions (other than for the purpose of applying section 5201 of those Regulations) and if subsection (5) applied for the purpose of subsection (1), be the lesser of (a) the amount determined under paragraph (1)(a) and (b) the amount determined under paragraph (1)(b), and B is that lesser of the amounts determined under paragraphs (1)(a) and (1)(b) computed without the modified reading. The typed formula takes A and B as inputs.",
  "A corporation that generates electrical energy for sale, or produces steam for sale, in a taxation year may deduct from its tax otherwise payable under this Part for the year an amount equal to the corporation’s general rate reduction percentage for the taxation year (within the meaning assigned by subsection 123.4(1)) multiplied by the amount determined by the formula A - B where A is",
  formula={"mul": [{"var": "grrp"}, {"sub": [{"var": "amtA"}, {"var": "amtB"}]}]},
  defLinks=["ITA-123.4-1G", "ITA-125.1-3-MP", "ITA-125.1-5"]),
R("ITA-125.1-3-CMPP", "125.1(3)", "125.1", "definition", "the Act",
  "Canadian manufacturing and processing profits of a corporation for a taxation year means such portion of the total of all amounts each of which is the income of the corporation for the year from an active business carried on in Canada as is determined under rules prescribed for that purpose by regulation made on the recommendation of the Minister of Finance to be applicable to the manufacturing or processing in Canada of goods for sale or lease. The prescribed rules (Reg. Part LII) are not encoded in this slice: a named gap; the amount is an input to ITA-125.1-1.",
  "Canadian manufacturing and processing profits of a corporation for a taxation year means such portion of the total of all amounts each of which is the income of the corporation for the year from an active business carried on in Canada as is determined under rules prescribed for that purpose by regulation made on the recommendation of the Minister of Finance",
  defLinks=["ITA-125-7-IAB"]),
R("ITA-125.1-3-MP", "125.1(3)", "125.1", "definition", "the Act",
  "Manufacturing or processing does not include (a) farming or fishing, (b) logging, (c) construction, (d) operating an oil or gas well or extracting petroleum or natural gas from a natural accumulation of petroleum or natural gas, (e) extracting minerals from a mineral resource, (f) processing (i) ore (other than iron ore or tar sands ore) from a mineral resource located in Canada to any stage not beyond the prime metal stage or its equivalent, (ii) iron ore from a mineral resource located in Canada to any stage not beyond the pellet stage or its equivalent, or (iii) tar sands ore from a mineral resource located in Canada to any stage not beyond the crude oil stage or its equivalent, (g) producing industrial minerals, (h) producing or processing electrical energy or steam, for sale, (i) processing natural gas as part of the business of selling or distributing gas in the course of operating a public utility, (j) processing heavy crude oil recovered from a natural reservoir in Canada to a stage not beyond the crude oil stage or its equivalent, (k) Canadian field processing, or (l) any manufacturing or processing of goods for sale or lease if, for any taxation year of a corporation in respect of which the expression is being applied, less than 10% of its gross revenue from all active businesses carried on in Canada was from the selling or leasing of goods manufactured or processed in Canada by it and the manufacturing or processing in Canada of goods for sale or lease, other than by it.",
  "manufacturing or processing does not include (a) farming or fishing, (b) logging, (c) construction, (d) operating an oil or gas well or extracting petroleum or natural gas from a natural accumulation of petroleum or natural gas, (e) extracting minerals from a mineral resource",
  amounts=[["gross revenue threshold in paragraph (l)", 10, 100]]),
R("ITA-125.1-4", "125.1(4)", "125.1", "definition", "the Act",
  "Determination of gross revenue: for the purposes of paragraph (l) of the definition manufacturing or processing in subsection (3), where a corporation was a member of a partnership at any time in a taxation year, (a) there shall be included in the gross revenue of the corporation for the year from all active businesses carried on in Canada that proportion of the gross revenue from each such business carried on in Canada by means of the partnership, for the fiscal period of the partnership coinciding with or ending in that year, that the corporation's share of the income of the partnership from that business for that fiscal period is of the income of the partnership from that business for that fiscal period, and (b) the same proportion of the gross revenue from each activity described in subparagraphs (l)(i) and (ii) engaged in in the course of a business carried on by means of the partnership, for the fiscal period of the partnership coinciding with or ending in that year, shall be included in the corporation's gross revenue from those activities. The proportions divide by partnership income, a variable, and are carried in prose.",
  "where a corporation was a member of a partnership at any time in a taxation year, (a) there shall be included in the gross revenue of the corporation for the year from all active businesses carried on in Canada, that proportion of the gross revenue from each such business carried on in Canada by means of the partnership, for the fiscal period of the partnership coinciding with or ending in that year, that the corporation’s share of the income of the partnership from that business for that fiscal period is of the income of the partnership from that business for that fiscal period",
  defLinks=["ITA-125.1-3-MP"]),
R("ITA-125.1-5", "125.1(5)", "125.1", "definition", "the Act",
  "Interpretation: for the purpose of the description of A in subsection (2) and for the purpose of applying the Income Tax Regulations (other than section 5201 of those Regulations) to that subsection other than the description of B, (a) electrical energy and steam are deemed to be goods, and (b) the generation of electrical energy for sale, and the production of steam for sale, are deemed to be, subject to paragraph (l) of the definition manufacturing or processing in subsection (3), manufacturing or processing. The provision deems twice; each deeming carries its own edge.",
  "For the purpose of the description of A in subsection (2) and for the purpose of applying the Income Tax Regulations (other than section 5201 of those Regulations) to that subsection other than the description of B, (a) electrical energy and steam are deemed to be goods",
  overrides=[O("deeming", "electrical energy and steam as goods",
               "electrical energy and steam are deemed to be goods",
               "First deeming in the provision."),
             O("deeming", "the generation of electrical energy and the production of steam as manufacturing or processing",
               "the generation of electrical energy for sale, and the production of steam for sale, are deemed to be, subject to paragraph (l) of the definition manufacturing or processing in subsection (3), manufacturing or processing")],
  defLinks=["ITA-125.1-3-MP"]),
]

EVALUATOR = r'''
/-- Whole dollars as an amount, for the golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- The s. 123(1) basic rate tax on the amount taxable. -/
def tax123 (amtTax : Amount) : Amount :=
  evalExpr [("amtTax", amtTax)] (ruleFormula rule_ITA_123_1)

/-- The s. 123.1 corporation surtax. -/
def surtax (taxBase taxB dayProp : Amount) : Amount :=
  evalExpr [("taxBase", taxBase), ("taxB", taxB), ("dayProp", dayProp)]
    (ruleFormula rule_ITA_123_1_SURTAX)

/-- The s. 123.3 refundable tax on a CCPC's investment income. -/
def refundTax (aii ti least : Amount) : Amount :=
  evalExpr [("aii", aii), ("ti", ti), ("least", least)]
    (ruleFormula rule_ITA_123_3)

/-- The s. 123.4(1) full rate taxable income, paragraph (a). -/
def frtiA (ti dedMP1 dedMP2 psbInc cuAmt : Amount) : Amount :=
  evalExpr [("ti", ti), ("dedMP1", dedMP1), ("dedMP2", dedMP2),
    ("psbInc", psbInc), ("cuAmt", cuAmt)] (ruleFormula rule_ITA_123_4_1A)

/-- The s. 123.4(1) full rate taxable income, paragraph (b). -/
def frtiB (ti dedMP1 dedMP2 psbInc cuAmt least aii : Amount) : Amount :=
  evalExpr [("ti", ti), ("dedMP1", dedMP1), ("dedMP2", dedMP2),
    ("psbInc", psbInc), ("cuAmt", cuAmt), ("least", least), ("aii", aii)]
    (ruleFormula rule_ITA_123_4_1B)

/-- The s. 123.4(1) full rate taxable income, paragraph (c): nil. -/
def frtiC : Amount := evalExpr [] (ruleFormula rule_ITA_123_4_1C)

/-- The s. 123.4(2) general rate reduction deduction. -/
def genDeduction (grrp frti : Amount) : Amount :=
  evalExpr [("grrp", grrp), ("frti", frti)] (ruleFormula rule_ITA_123_4_2)

/-- The s. 123.5 tax on personal services business income. -/
def psbTax (psbTI : Amount) : Amount :=
  evalExpr [("psbTI", psbTI)] (ruleFormula rule_ITA_123_5)

/-- The s. 124(1) provincial abatement. -/
def abatement (tiep : Amount) : Amount :=
  evalExpr [("tiep", tiep)] (ruleFormula rule_ITA_124_1)

/-- The s. 125(1)(a) amount. -/
def amtA125 (abi spi sci abl spl : Amount) : Amount :=
  evalExpr [("abi", abi), ("spi", spi), ("sci", sci), ("abl", abl),
    ("spl", spl)] (ruleFormula rule_ITA_125_1A)

/-- The s. 125(1)(b) amount. -/
def amtB125 (ti ftc1 ftc2 relFactor nonTaxTI : Amount) : Amount :=
  evalExpr [("ti", ti), ("ftc1", ftc1), ("ftc2", ftc2),
    ("relFactor", relFactor), ("nonTaxTI", nonTaxTI)]
    (ruleFormula rule_ITA_125_1B)

/-- The s. 125(1) small business deduction. -/
def sbd (sbdRate amtA amtB busLimit : Amount) : Amount :=
  evalExpr [("sbdRate", sbdRate), ("amtA", amtA), ("amtB", amtB),
    ("busLimit", busLimit)] (ruleFormula rule_ITA_125_1)

/-- The s. 125(3) business limit under an agreement, paragraph (a). -/
def blAgreement (pct : Amount) : Amount :=
  evalExpr [("pct", pct)] (ruleFormula rule_ITA_125_3)

/-- The s. 125(3.1) business limit after assignments under (3.2). -/
def blAfterAssign (busLimit assigned : Amount) : Amount :=
  evalExpr [("busLimit", busLimit), ("assigned", assigned)]
    (ruleFormula rule_ITA_125_3_1)

/-- The s. 125(3.2) assignment cap, A - B in paragraph (c). -/
def assignCap (sciAmt dedAmt : Amount) : Amount :=
  evalExpr [("sciAmt", sciAmt), ("dedAmt", dedAmt)]
    (ruleFormula rule_ITA_125_3_2)

/-- The s. 125(5)(a) business limit: the lesser of the two years. -/
def bl5a (blFirst blPart : Amount) : Amount :=
  evalExpr [("blFirst", blFirst), ("blPart", blPart)]
    (ruleFormula rule_ITA_125_5A)

/-- The s. 125(5)(b) short-year business limit. -/
def blShortYear (busLimit days : Amount) : Amount :=
  evalExpr [("busLimit", busLimit), ("days", days)]
    (ruleFormula rule_ITA_125_5B)

/-- The s. 125(5.1) reduced business limit. -/
def blReduced51 (busLimit tcec aaii : Amount) : Amount :=
  evalExpr [("busLimit", busLimit), ("tcec", tcec), ("aaii", aaii)]
    (ruleFormula rule_ITA_125_5_1)

/-- The s. 125.1(1) manufacturing and processing deduction. -/
def mpDeduction (grrp cmpp least ti ftc2 relFactor aii : Amount) : Amount :=
  evalExpr [("grrp", grrp), ("cmpp", cmpp), ("least", least), ("ti", ti),
    ("ftc2", ftc2), ("relFactor", relFactor), ("aii", aii)]
    (ruleFormula rule_ITA_125_1_1)

/-- The s. 125.1(2) electrical energy and steam deduction. -/
def mpElec (grrp amtA amtB : Amount) : Amount :=
  evalExpr [("grrp", grrp), ("amtA", amtA), ("amtB", amtB)]
    (ruleFormula rule_ITA_125_1_2)
'''

GOLDEN = [
    ("golden_1_basic_rate",
     "amountEq (tax123 (d 1000000)) (d 380000) = true"),
    ("golden_2_surtax",
     "amountEq (surtax (d 400000) (d 55000) ⟨1, 2⟩) (d 8625) = true"),
    ("golden_3_refundable_tax",
     "amountEq (refundTax (d 90000) (d 600000) (d 500000)) (d 9600) = true"),
    ("golden_4_frti_a",
     "amountEq (frtiA (d 900000) (d 26000) (d 0) (d 0) (d 0)) (d 874000) = true"),
    ("golden_4_gen_deduction",
     "amountEq (genDeduction ⟨13, 100⟩ (d 874000)) (d 113620) = true"),
    ("golden_5_frti_b",
     "amountEq (frtiB (d 900000) (d 26000) (d 0) (d 0) (d 0) (d 450000) (d 90000)) (d 334000) = true"),
    ("golden_5_frti_c",
     "amountEq frtiC (d 0) = true"),
    ("golden_6_psb_tax",
     "amountEq (psbTax (d 200000)) (d 10000) = true"),
    ("golden_7_abatement",
     "amountEq (abatement (d 800000)) (d 80000) = true"),
    ("golden_8_sbd_amount_a",
     "amountEq (amtA125 (d 480000) (d 20000) (d 0) (d 40000) (d 10000)) (d 450000) = true"),
    ("golden_8_sbd_amount_b",
     "amountEq (amtB125 (d 800000) (d 14000) (d 10000) (d 2) (d 30000)) (d 700000) = true"),
    ("golden_8_sbd",
     "amountEq (sbd ⟨19, 100⟩ (d 450000) (d 700000) (d 500000)) (d 85500) = true"),
    ("golden_9_bl_agreement",
     "amountEq (blAgreement ⟨40, 100⟩) (d 200000) = true"),
    ("golden_9_bl_after_assign",
     "amountEq (blAfterAssign (d 200000) (d 50000)) (d 150000) = true"),
    ("golden_10_bl51_grind",
     "amountEq (blReduced51 (d 500000) (d 12000000) (d 75000)) (d 375000) = true"),
    ("golden_10_sbd_at_reduced_limit",
     "amountEq (sbd ⟨19, 100⟩ (d 450000) (d 700000) (d 375000)) (d 71250) = true"),
    ("golden_11_short_year",
     "amountEq (blShortYear (d 500000) (d 182)) ⟨91000000, 365⟩ = true"),
    ("golden_12_mp_deduction",
     "amountEq (mpDeduction ⟨13, 100⟩ (d 600000) (d 450000) (d 800000) (d 10000) (d 2) (d 90000)) (d 19500) = true"),
    ("golden_13_mp_elec",
     "amountEq (mpElec ⟨13, 100⟩ (d 200000) (d 150000)) (d 6500) = true"),
    ("golden_14_bl5a_lesser",
     "amountEq (bl5a (d 300000) (d 200000)) (d 200000) = true"),
    ("golden_15_assign_cap",
     "amountEq (assignCap (d 80000) (d 30000)) (d 50000) = true"),
]

INTERACTIONS = [
    ("combo_sbd_capped_by_limit",
     "amountEq (sbd ⟨19, 100⟩ (d 900000) (d 900000) (d 500000)) (d 95000) = true"),
    ("combo_sbd_zero_when_amount_a_zero",
     "amountEq (sbd ⟨19, 100⟩ (d 0) (d 700000) (d 500000)) (d 0) = true"),
    ("combo_bl51_no_grind_at_thresholds",
     "amountEq (blReduced51 (d 500000) (d 10000000) (d 50000)) (d 500000) = true"),
    ("combo_bl51_full_grind",
     "amountEq (blReduced51 (d 500000) (d 50000000) (d 50000)) (d 0) = true"),
    ("combo_refund_tax_zero_without_investment_income",
     "amountEq (refundTax (d 0) (d 600000) (d 500000)) (d 0) = true"),
    ("combo_surtax_zero_after_1986",
     "amountEq (surtax (d 400000) (d 55000) (d 0)) (d 0) = true"),
]


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_ita-corp-basics.py from its "
                 "encoded rule data. Do not edit by hand.")
    lines.append("-- Income Tax Act (I-3.3): rules block ita-corp-basics, "
                 "corporate basics and rates")
    lines.append("-- (ss. 123-125.1 and the definitions they use in "
                 "ss. 2, 125(7) and 248(1)).")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("open CaLaw.Rules")
    lines.append("")
    lines.append("namespace CaLaw.Rules.CorpBasics")
    lines.append("")
    lines.append(f"def sectionLabels : List String := "
                 f"[{', '.join(lean_str(x) for x in labels)}]")
    lines.append("")
    lines.append(f"def definitionIds : List String := "
                 f"[{', '.join(lean_str(x) for x in definition_ids)}]")
    lines.append("")
    names = []
    for r in rules:
        name = "rule_" + r["id"].replace("-", "_").replace(".", "_")
        names.append(name)
        lines.append(f"def {name} : Rule :=")
        lines.append(f"  {{ id := {lean_str(r['id'])},")
        lines.append(f"    provision := {lean_str(r['provision'])},")
        lines.append(f"    sectionLabel := {lean_str(r['section'])},")
        lines.append(f"    kind := .{r['kind']},")
        lines.append(f"    actor := {lean_str(r['actor'])},")
        lines.append(f"    statement := {lean_str(r['statement'])},")
        conds = ", ".join(lean_str(c) for c in r["conditions"])
        lines.append(f"    conditions := [{conds}],")
        if r["overrides"]:
            lines.append("    overrides := [")
            for o in r["overrides"]:
                lines.append(
                    f"      {{ kind := .{o['kind']}, "
                    f"target := {lean_str(o['target'])}, "
                    f"targetEncoded := "
                    f"{'true' if o['targetEncoded'] else 'false'}, "
                    f"words := {lean_str(o['words'])}, "
                    f"note := {lean_str(o['note'])} }},")
            lines.append("    ],")
        else:
            lines.append("    overrides := [],")
        lines.append(f"    quote := {lean_str(r['quote'])},")
        if r["formula"] is not None:
            lines.append(f"    formula := some "
                         f"({render_expr(r['formula'])}),")
        else:
            lines.append("    formula := none,")
        amts = ", ".join(
            f"({lean_str(a[0])}, ⟨{a[1]}, {a[2]}⟩)" for a in r["amounts"])
        lines.append(f"    amounts := [{amts}],")
        links = ", ".join(lean_str(x) for x in r["defLinks"])
        lines.append(f"    defLinks := [{links}] }}")
        lines.append("")
    lines.append(f"def rules : List Rule := [{', '.join(names)}]")
    lines.append("")
    lines.append("theorem ids_unique : idsUnique rules = true := by decide")
    lines.append("theorem sections_exist : sectionsExist sectionLabels "
                 "rules = true := by decide")
    lines.append("theorem provisions_match_sections : "
                 "provisionsMatchSections rules = true := by decide")
    lines.append("theorem quotes_present : quotesPresent rules = true "
                 ":= by decide")
    lines.append("theorem overrides_resolve : overridesResolve rules "
                 "= true := by decide")
    lines.append("theorem def_links_resolve : defLinksResolve "
                 "definitionIds rules = true := by decide")
    for i, (rid, target, kind) in enumerate(COMBOS):
        lines.append(f"theorem combo_edge_{i + 1} : edgeExists rules "
                     f"{lean_str(rid)} {lean_str(target)} .{kind} "
                     f"= true := by decide")
    lines.append(EVALUATOR)
    for name, stmt in GOLDEN:
        lines.append(f"theorem {name} : {stmt} := by decide")
    lines.append("")
    for name, stmt in INTERACTIONS:
        lines.append(f"theorem {name} : {stmt} := by decide")
    lines.append("")
    lines.append("end CaLaw.Rules.CorpBasics")
    lines.append("")
    exported = ["rule_" + r["id"].replace("-", "_").replace(".", "_")
                for r in rules if r["formula"] is not None]
    lines.append("namespace CaLaw.Rules")
    lines.append(f"export CaLaw.Rules.CorpBasics "
                 f"({' '.join(exported)})")
    lines.append("end CaLaw.Rules")
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return len(lines)


def main():
    cache = json.load(open(CACHE))
    acts = {inst["chapter"]: inst for inst in cache["en-acts"]}
    inst = acts["I-3.3"]
    labels = [s["label"] for s in inst["sections"] if s["ctx"] == "body"]
    texts = section_texts(os.path.join(XML_DIR, inst["file"]))
    rules = DATA
    failures = []
    ids = [r["id"] for r in rules]
    if len(ids) != len(set(ids)):
        failures.append("duplicate rule ids")
    definition_ids = [r["id"] for r in rules if r["kind"] == "definition"]
    provisions = {r["provision"] for r in rules}
    for r in rules:
        if r["kind"] not in KINDS:
            failures.append(f"{r['id']}: bad kind {r['kind']}")
        if r["section"] not in labels:
            failures.append(
                f"{r['id']}: section {r['section']} not in the "
                f"structural layer for I-3.3")
        text = texts.get(r["section"])
        if text is None:
            failures.append(f"{r['id']}: no XML text for section "
                            f"{r['section']}")
            continue
        if r["quote"] not in text:
            failures.append(
                f"{r['id']}: quote is not a verbatim substring of "
                f"s. {r['section']} text")
        for o in r["overrides"]:
            if o["kind"] not in OKINDS:
                failures.append(f"{r['id']}: bad override kind "
                                f"{o['kind']}")
            if o["words"] not in text:
                failures.append(
                    f"{r['id']}: override words for target "
                    f"{o['target']} not a verbatim substring of "
                    f"s. {r['section']} text")
            o["targetEncoded"] = o["target"] in provisions
        for link in r["defLinks"]:
            if link not in definition_ids:
                failures.append(
                    f"{r['id']}: defLink {link} is not an encoded "
                    f"definition rule")
        if r["formula"] is not None:
            check_expr(r["formula"], r["id"], failures)
        for a in r["amounts"]:
            if len(a) != 3 or not isinstance(a[1], int) \
                    or not isinstance(a[2], int) or a[2] <= 0:
                failures.append(f"{r['id']}: bad amounts entry {a!r}")
    path = os.path.join(ROOT, "CaLaw", "Rules", "CorpBasics.lean")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    render(rules, labels, definition_ids, path)
    with open(os.path.join(ROOT, "results", "ita-corp-basics-rules.json"),
              "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=1, ensure_ascii=False)
    print(f"I-3.3 corp-basics block: {len(rules)} rules, "
          f"{sum(len(r['overrides']) for r in rules)} override edges, "
          f"{sum(len(r['defLinks']) for r in rules)} definition links, "
          f"rendered CorpBasics.lean")
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words, section, defLink and formula "
          "checks pass")


if __name__ == "__main__":
    main()
