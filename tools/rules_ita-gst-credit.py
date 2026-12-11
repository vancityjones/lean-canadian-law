#!/usr/bin/env python3
"""Rules block ita-gst-credit: the GST/HST credit
(Income Tax Act s. 122.5, closed over the definitions it uses
in ss. 122.6 and 252(1)).

Encoded by the house method: a machine-drafted first pass, a
separate second reading, a fix cycle. The definition closure,
the golden cases and the hand-computed fact patterns were fixed
before drafting; they are listed in the block's pull request.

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
- it renders CaLaw/Rules/GstHstCredit.lean, whose theorems
  kernel-prove the internal checks of CaLaw/Rules.lean over the
  rendered data, evaluate the encoded formulas against the
  golden fact patterns, and prove the recorded combination
  facts;
- it writes results/ita-gst-credit-rules.json.

The A amount in each payment formula depends on the family
situation (a qualified relation or not, qualified dependants or
not). As in the CWB slice, each payment subsection is carried
as one rule per branch: "single" (no qualified relation, no
qualified dependant), "couple" (a qualified relation, any number
of qualified dependants) and "parent" (no qualified relation,
one or more qualified dependants).

Dollar amounts are the ones printed in the consolidated text.
Subsection 117.1(1) indexes the amounts in subsections (3) and,
for taxation years that begin after 2026, (3.005); indexation is
not encoded.

Run: python3 tools/rules_ita-gst-credit.py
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

# Formula variables.
#   inc     the individual's income for the taxation year
#   incQR   the qualified relation's income for the taxation year
#   adj     the individual's adjusted income (s. 122.5(1))
#   n       the number of qualified dependants
#   c       1 if paragraph (c) of A applies (no qualified relation,
#           and entitled to the s. 118(1) B(b) amount for a qualified
#           dependant), otherwise 0
#   prior3  the C amount of (3.001) to (3.004): an amount deemed
#           paid under subsection (3)
#   fA, fB  the A and B amounts of the shared-custody formulas
VARS = {"inc", "incQR", "adj", "n", "c", "prior3", "fA", "fB"}


def lit(x):
    return {"lit": str(x)}


def var(x):
    return {"var": x}


def add(a, b):
    return {"add": [a, b]}


def sub(a, b):
    return {"sub": [a, b]}


def mul(a, b):
    return {"mul": [a, b]}


def rate(r, e):
    return {"rate": [r, e]}


def lesser(a, b):
    return {"lesser": [a, b]}


def excess(a, b):
    return {"excess": [a, b]}


def money(n):
    return f"${n:,}"


# The six payment subsections. base: paragraphs (a), (b), (c);
# per: paragraphs (d), (e) and the cap in (f); frate and floor:
# the rate and threshold in (f); brate and bthreshold: B; form:
# "quarter" (1/4 of the excess of A over B), "minusC" (A - B - C),
# "quarterMinusC" (0.25 x (A - B) - C).
PAYMENTS = [
    {"sub": "3", "base": 213, "per": 112, "frate": "2/100",
     "floor": 6911, "brate": "5/100", "bthreshold": 27749,
     "form": "quarter", "bmonth": True,
     "heading": "the GST/HST credit for each month specified for a taxation year"},
    {"sub": "3.001", "base": 580, "per": 306, "frate": "2/100",
     "floor": 9412, "brate": "5/100", "bthreshold": 37789,
     "form": "minusC", "bmonth": True,
     "heading": "the COVID-19 additional deemed payment (month specified in subsection (4.1))"},
    {"sub": "3.002", "base": 918, "per": 483, "frate": "6/100",
     "floor": 9919, "brate": "15/100", "bthreshold": 39826,
     "form": "quarterMinusC", "bmonth": False,
     "heading": "the additional deemed payment of October 2022 (month specified in subsection (4.2))"},
    {"sub": "3.003", "base": 918, "per": 483, "frate": "6/100",
     "floor": 9919, "brate": "15/100", "bthreshold": 39826,
     "form": "quarterMinusC", "bmonth": False,
     "heading": "the additional deemed payment of January 2023 (month specified in subsection (4.3))"},
    {"sub": "3.004", "base": 1047, "per": 552, "frate": "6/100",
     "floor": 11337, "brate": "15/100", "bthreshold": 45521,
     "form": "quarterMinusC", "bmonth": False,
     "heading": "the additional deemed payment of January 2026 (month specified in subsection (4.4))"},
    {"sub": "3.005", "base": 445, "per": 234, "frate": "2/100",
     "floor": 11564, "brate": "5/100", "bthreshold": 46432,
     "form": "quarter", "bmonth": True,
     "heading": "the additional deemed payment for the months specified in subsection (4.5), July 2026 to April 2031"},
]

FORM_WORDS = {
    "quarter": "an amount equal to ¼ of the amount, if any, determined by the formula A - B",
    "minusC": "an amount determined by the formula A − B − C",
    "quarterMinusC": "an amount determined by the formula 0.25 × (A − B) − C",
}
# The (3.005) text writes "1/4" where (3) writes "¼", and "A − B" with a minus sign.
FORM_WORDS_3005 = "an amount equal to 1/4 of the amount, if any, determined by the formula A − B"
# (3.002) writes "(A – B)" with an en dash.
FORM_WORDS_3002 = "an amount determined by the formula 0.25 × (A – B) – C"

DEEM_WORDS = ("is deemed to have paid during the specified month on account "
              "of their tax payable under this Part for the taxation year")

C_TEXT = {
    "3.001": "C is the total amount that the eligible individual is deemed to have paid under subsection (3) on account of their tax payable for the specified months of July 2019, October 2019, January 2020 and April 2020",
    "3.002": "C is the amount that the eligible individual is deemed to have paid under subsection (3) during the specified month on account of their tax payable for the taxation year",
    "3.003": "C is the amount that the eligible individual is deemed to have paid under subsection (3) during the specified month on account of their tax payable for the taxation year",
    "3.004": "C is the amount that the eligible individual is deemed to have paid under subsection (3) during the specified month on account of their tax payable for the taxation year",
}

PAY_LINKS = ["ITA-122.5-1-EI", "ITA-122.5-1-ROI", "ITA-122.5-1-QR",
             "ITA-122.5-1-QD", "ITA-122.5-1-AI", "ITA-122.5-6.2", "ITA-122.5-7"]
# The rule that fixes the months specified for each payment subsection.
MONTH_RULE = {"3": "ITA-122.5-4", "3.001": "ITA-122.5-4.1", "3.002": "ITA-122.5-4.2",
              "3.003": "ITA-122.5-4.3", "3.004": "ITA-122.5-4.4", "3.005": "ITA-122.5-4.5"}


def payment_rules(p):
    s = p["sub"]
    base, per = p["base"], p["per"]
    b_expr = rate(p["brate"], excess(var("adj"), lit(p["bthreshold"])))
    a_single = add(lit(base), lesser(lit(per), rate(p["frate"], excess(var("inc"), lit(p["floor"])))))
    a_couple = add(add(lit(base), lit(base)), mul(lit(per), var("n")))
    a_parent = add(add(add(lit(base), mul(lit(base), var("c"))),
                       mul(lit(per), sub(var("n"), var("c")))), lit(per))

    def wrap(a):
        if p["form"] == "quarter":
            return rate("1/4", excess(a, b_expr))
        if p["form"] == "minusC":
            return sub(sub(a, b_expr), var("prior3"))
        return sub(rate("1/4", sub(a, b_expr)), var("prior3"))

    pct_f = {"2/100": "2%", "6/100": "6%"}[p["frate"]]
    pct_b = {"5/100": "5%", "15/100": "15%"}[p["brate"]]
    month_words = (" in relation to the specified month" if p["bmonth"] else "")
    b_words = (f"B is {pct_b} of the amount, if any, by which the individual's adjusted income "
               f"for the taxation year{month_words} exceeds {money(p['bthreshold'])}")
    if p["form"] == "quarter":
        form_desc = "one quarter of the amount, if any, by which A exceeds B"
        floor_note = "If A does not exceed B, no amount is deemed paid."
    elif p["form"] == "minusC":
        form_desc = "A minus B minus C"
        floor_note = ("The text states no floor at zero for A − B − C; the formula is "
                      "encoded as printed, and a negative result is not given a meaning here.")
    else:
        form_desc = "0.25 times (A minus B), minus C"
        floor_note = ("The text states no floor at zero for 0.25 × (A − B) − C; the formula is "
                      "encoded as printed, and a negative result is not given a meaning here.")
    c_note = f" {C_TEXT[s]}." if s in C_TEXT else ""
    if s == "3.005":
        fw = FORM_WORDS_3005
    elif s == "3.002":
        fw = FORM_WORDS_3002
    else:
        fw = FORM_WORDS[p["form"]]

    def overrides():
        return [{"kind": "deeming",
                 "target": "payment on account of tax payable under this Part",
                 "words": DEEM_WORDS,
                 "note": "The credit is delivered as an amount deemed paid on account of tax during the specified month."}]

    common = [
        "The individual is an eligible individual in relation to a month specified for a taxation year",
        "The individual files a return of income for the taxation year",
    ]
    fr = p["frate"].split("/")
    br = p["brate"].split("/")
    common_amts = [["adjusted income threshold in B", p["bthreshold"], 1],
                   ["rate in B", int(br[0]), int(br[1])]]
    if p["form"] != "minusC":
        common_amts.append(["fraction of the formula amount", 1, 4])
    amts_single = [["amount in paragraph (a) of A", base, 1],
                   ["cap in paragraph (f) of A", per, 1],
                   ["income threshold in paragraph (f) of A", p["floor"], 1],
                   ["rate in paragraph (f) of A", int(fr[0]), int(fr[1])]] + common_amts
    amts_couple = [["amount in paragraphs (a) and (b) of A", base, 1],
                   ["amount per qualified dependant in paragraph (d) of A", per, 1]] + common_amts
    amts_parent = [["amount in paragraphs (a) and (c) of A", base, 1],
                   ["amount in paragraphs (d) and (e) of A", per, 1]] + common_amts
    out = []
    flat = s
    out.append({
        "id": f"ITA-122.5-{flat}-single",
        "provision": f"122.5({s})",
        "section": "122.5",
        "kind": "duty",
        "actor": "an eligible individual in relation to a month specified for a taxation year, with no qualified relation and no qualified dependant in relation to the specified month, who files a return of income for the taxation year",
        "statement": (f"Subsection 122.5({s}), {p['heading']}, single branch: an eligible individual who files a return of income "
                      f"for the taxation year is deemed to have paid during the specified month, on account of tax payable under this Part "
                      f"for the taxation year, {form_desc}, where A is {money(base)} plus the lesser of {money(per)} and {pct_f} of the amount, "
                      f"if any, by which the individual's income for the taxation year exceeds {money(p['floor'])} (paragraphs (a) and (f)), "
                      f"and {b_words}.{c_note} {floor_note}"),
        "conditions": common + ["The individual has no qualified relation and no qualified dependant in relation to the specified month"],
        "overrides": overrides(),
        "quote": (f"(f) if the individual has no qualified relation and no qualified dependant, in relation to the specified month, "
                  f"the lesser of {money(per)} and {pct_f} of the amount, if any, by which the individual’s income for the taxation year "
                  f"exceeds {money(p['floor'])}"),
        "formula": wrap(a_single),
        "amounts": amts_single,
        "defLinks": PAY_LINKS + [MONTH_RULE[s]],
    })
    out.append({
        "id": f"ITA-122.5-{flat}-couple",
        "provision": f"122.5({s})",
        "section": "122.5",
        "kind": "duty",
        "actor": "an eligible individual in relation to a month specified for a taxation year, with a qualified relation in relation to the specified month, who files a return of income for the taxation year",
        "statement": (f"Subsection 122.5({s}), {p['heading']}, couple branch: an eligible individual with a qualified relation who files a "
                      f"return of income for the taxation year is deemed to have paid during the specified month, on account of tax payable "
                      f"under this Part for the taxation year, {form_desc}, where A is {money(base)} for the individual plus {money(base)} for "
                      f"the qualified relation plus {money(per)} times the number of qualified dependants (paragraphs (a), (b) and (d); "
                      f"paragraphs (c), (e) and (f) apply only where there is no qualified relation), and {b_words}.{c_note} {floor_note}"),
        "conditions": common + ["The individual has a qualified relation in relation to the specified month",
                                "The number of qualified dependants may be zero or more"],
        "overrides": overrides(),
        "quote": f"(b) {money(base)} for the qualified relation, if any, of the individual in relation to the specified month,",
        "formula": wrap(a_couple),
        "amounts": amts_couple,
        "defLinks": PAY_LINKS + [MONTH_RULE[s]],
    })
    out.append({
        "id": f"ITA-122.5-{flat}-parent",
        "provision": f"122.5({s})",
        "section": "122.5",
        "kind": "duty",
        "actor": "an eligible individual in relation to a month specified for a taxation year, with no qualified relation and one or more qualified dependants in relation to the specified month, who files a return of income for the taxation year",
        "statement": (f"Subsection 122.5({s}), {p['heading']}, single-parent branch: an eligible individual with no qualified relation and "
                      f"one or more qualified dependants who files a return of income for the taxation year is deemed to have paid during the "
                      f"specified month, on account of tax payable under this Part for the taxation year, {form_desc}, where A is the total "
                      f"of {money(base)} (paragraph (a)); a further {money(base)} if the individual is entitled to deduct an amount for the "
                      f"taxation year under subsection 118(1) because of paragraph (b) of the description of B in that subsection in respect "
                      f"of a qualified dependant (paragraph (c)); {money(per)} times the number of qualified dependants other than the one "
                      f"counted under paragraph (c) (paragraph (d)); and {money(per)} (paragraph (e)); and {b_words}.{c_note} {floor_note} "
                      f"The variable c is 1 where paragraph (c) applies and 0 otherwise."),
        "conditions": common + ["The individual has no qualified relation in relation to the specified month",
                                "The individual has one or more qualified dependants in relation to the specified month",
                                "Paragraph (c) of A applies only if the individual is entitled to deduct an amount for the taxation year under subsection 118(1) because of paragraph (b) of the description of B in that subsection in respect of a qualified dependant"],
        "overrides": overrides(),
        "quote": (f"(e) if the individual has no qualified relation and has one or more qualified dependants, in relation to the "
                  f"specified month, {money(per)}"),
        "formula": wrap(a_parent),
        "amounts": amts_parent,
        "defLinks": PAY_LINKS + [MONTH_RULE[s]],
    })
    return out


SHARED = [
    ("3.01", "3", "Notwithstanding subsection (3)",
     "the amount deemed by subsection (3) to have been paid during a specified month is equal to the amount determined by the following formula: 1/2 × (A + B)"),
    ("3.02", "3.001", "Notwithstanding subsection (3.001)",
     "the amount deemed by subsection (3.001) to have been paid during the specified month is equal to the amount determined by the following formula: 0.5(A + B)"),
    ("3.03", "3.002", "Notwithstanding subsection (3.002)",
     "the amount deemed by subsection (3.002) to have been paid during the specified month is equal to the amount determined by the following formula: 0.5 × (A + B)"),
    ("3.04", "3.003", "Notwithstanding subsection (3.003)",
     "the amount deemed by subsection (3.003) to have been paid during the specified month is equal to the amount determined by the formula 0.5 × (A + B)"),
    ("3.05", "3.004", "Notwithstanding subsection (3.004)",
     "the amount deemed by subsection (3.004) to have been paid during the specified month is equal to the amount determined by the formula 0.5 × (A + B)"),
    ("3.06", "3.005", "Notwithstanding subsection (3.005)",
     "the amount deemed by subsection (3.005) to have been paid during the specified month is equal to the amount determined by the formula 0.5 × (A + B)"),
]


def shared_rule(s, target, words, form):
    return {
        "id": f"ITA-122.5-{s}",
        "provision": f"122.5({s})",
        "section": "122.5",
        "kind": "definition",
        "actor": "the Act",
        "statement": (f"Notwithstanding subsection 122.5({target}), where an eligible individual is a shared-custody parent (within the "
                      f"meaning of section 122.6, with qualified dependant read as defined in subsection 122.5(1)) in respect of one or more "
                      f"qualified dependants at the beginning of a month, the amount deemed by subsection 122.5({target}) to have been paid "
                      f"during the specified month is one half of (A + B), where A is the amount determined by the formula in subsection "
                      f"122.5({target}) calculated without reference to this subsection, and B is that amount calculated without reference "
                      f"to this subsection and to subparagraph (b)(ii) of the definition eligible individual in section 122.6. Carried as a "
                      f"definition of the deemed amount, by the computation convention. The section 122.6 definition of eligible individual "
                      f"is not encoded in this block."
                      + (" As printed, subsection (3.03) opens a parenthesis after 'section 122.6' and does not close it; "
                         "the statement reads the parenthetical as ending after 'subsection (1)', as in subsections (3.01) and (3.02)."
                         if s == "3.03" else "")),
        "conditions": ["The eligible individual is a shared-custody parent in respect of one or more qualified dependants at the beginning of a month",
                       "For this purpose, qualified dependant in section 122.6 has the meaning assigned by subsection 122.5(1)",
                       f"A is the subsection 122.5({target}) amount calculated without reference to this subsection",
                       f"B is the subsection 122.5({target}) amount calculated without reference to this subsection and to subparagraph (b)(ii) of the definition eligible individual in section 122.6"],
        "overrides": [{"kind": "notwithstanding", "target": f"122.5({target})", "words": words,
                       "note": f"Replaces the amount subsection ({target}) would otherwise deem paid, for a shared-custody parent."}],
        "quote": form,
        "formula": rate("1/2", add(var("fA"), var("fB"))),
        "amounts": [["fraction of A + B", 1, 2]],
        "defLinks": ["ITA-122.6-SCP", "ITA-122.5-1-QD", "ITA-122.5-1-EI"],
    }


MONTHS = [
    ("4.1", "3.001", "May 2020 (or an earlier month designated by the Minister); taxation year 2018",
     "the month specified in subsection (3.001) is May 2020 (or an earlier month designated by the Minister) and the taxation year is the 2018 taxation year"),
    ("4.2", "3.002", "October 2022; taxation year 2021",
     "the month specified in subsection (3.002) is October 2022 and the taxation year is the 2021 taxation year"),
    ("4.3", "3.003", "January 2023; taxation year 2021",
     "the month specified in subsection (3.003) is January 2023 and the taxation year is the 2021 taxation year"),
    ("4.4", "3.004", "January 2026; taxation year 2024",
     "the month specified in subsection (3.004) is January 2026 and the taxation year is the 2024 taxation year"),
]


def month_rule(s, target, summary, quote):
    gap = (" The Minister's power to designate an earlier month is not encoded as a separate power rule."
           if s == "4.1" else "")
    return {
        "id": f"ITA-122.5-{s}",
        "provision": f"122.5({s})",
        "section": "122.5",
        "kind": "definition",
        "actor": "the Act",
        "statement": (f"Notwithstanding subsection 122.5(4) and for the purposes of section 122.5, the month specified for subsection "
                      f"122.5({target}) is fixed: {summary}.{gap}"),
        "conditions": ["Applies for the purposes of section 122.5", f"Applies to the payment under subsection 122.5({target})"],
        "overrides": [{"kind": "notwithstanding", "target": "122.5(4)", "words": "Notwithstanding subsection (4) and for the purposes of this section",
                       "note": "Displaces the general schedule of months specified for this payment."}],
        "quote": quote,
        "formula": None,
        "amounts": [],
        "defLinks": [],
    }




DEFS = [
    {"id": "ITA-122.5-1-AI", "provision": "122.5(1)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("Adjusted income of an individual for a taxation year, in relation to a month specified for the taxation year, is the total "
                   "of the individual's income for the taxation year and the income for the taxation year of the individual's qualified "
                   "relation, if any, in relation to the specified month, both calculated as if no amount were included under paragraph "
                   "56(1)(q.1) or subsection 56(6), in respect of any gain from a disposition of property to which section 79 applies, or "
                   "in respect of a gain described in subsection 40(3.21), and as if no amount were deductible under paragraph 20(1)(ww) "
                   "or 60(y) or (z). The formula carries the total; the exclusions are carried in the conditions, as the inputs' definition."),
     "conditions": ["Both incomes are calculated as if no amount were included under paragraph 56(1)(q.1) or subsection 56(6)",
                    "Both incomes are calculated as if no amount were included in respect of any gain from a disposition of property to which section 79 applies",
                    "Both incomes are calculated as if no amount were included in respect of a gain described in subsection 40(3.21)",
                    "Both incomes are calculated as if no amount were deductible under paragraph 20(1)(ww) or 60(y) or (z)",
                    "The qualified relation's income is counted only if there is a qualified relation in relation to the specified month"],
     "overrides": [],
     "quote": "means the total of the individual’s income for the taxation year and the income for the taxation year of the individual’s qualified relation, if any, in relation to the specified month, both calculated as if in computing that income no amount were",
     "formula": add(var("inc"), var("incQR")), "amounts": [], "defLinks": ["ITA-122.5-1-QR"]},
    {"id": "ITA-122.5-1-COHAB", "provision": "122.5(1)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": "In section 122.5, cohabiting spouse or common-law partner of an individual at any time has the meaning assigned by section 122.6.",
     "conditions": [], "overrides": [],
     "quote": "has the meaning assigned by section 122.6",
     "formula": None, "amounts": [], "defLinks": ["ITA-122.6-COHAB"]},
    {"id": "ITA-122.5-1-EI", "provision": "122.5(1)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("An eligible individual, in relation to a month specified for a taxation year, is an individual other than a trust who "
                   "has, before the specified month, attained the age of 19 years, or who was, at any time before the specified month, a "
                   "parent who resided with their child or married or in a common-law partnership. Subsection 122.5(2) takes certain "
                   "persons out of the definition, and subsection 122.5(5) leaves only one eligible individual where two would qualify as "
                   "each other's qualified relation. The s. 252(2)(a) extended meaning of parent, used by paragraph (b)(i), is not "
                   "encoded in this block."),
     "conditions": ["The individual is not a trust",
                    "At least one of: the individual attained the age of 19 years before the specified month; at any time before the specified month the individual was a parent who resided with their child; at any time before the specified month the individual was married or in a common-law partnership"],
     "overrides": [],
     "quote": "means an individual (other than a trust) who (a) has, before the specified month, attained the age of 19 years; or (b) was, at any time before the specified month, (i) a parent who resided with their child, or (ii) married or in a common-law partnership.",
     "formula": None, "amounts": [["minimum age in paragraph (a)", 19, 1]], "defLinks": ["ITA-252-1-CHILD"]},
    {"id": "ITA-122.5-1-QD", "provision": "122.5(1)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("A qualified dependant of an individual, in relation to a month specified for a taxation year, is a person who at the "
                   "beginning of the specified month is the individual's child or is dependent for support on the individual or on the "
                   "individual's cohabiting spouse or common-law partner, resides with the individual, is under the age of 19 years, is "
                   "not an eligible individual in relation to the specified month, and is not a qualified relation of any individual in "
                   "relation to the specified month. All five paragraphs must be met."),
     "conditions": ["At the beginning of the specified month, the person is the individual's child or is dependent for support on the individual or on the individual's cohabiting spouse or common-law partner",
                    "At the beginning of the specified month, the person resides with the individual",
                    "At the beginning of the specified month, the person is under the age of 19 years",
                    "The person is not an eligible individual in relation to the specified month",
                    "The person is not a qualified relation of any individual in relation to the specified month"],
     "overrides": [],
     "quote": "means a person who at the beginning of the specified month (a) is the individual’s child or is dependent for support on the individual or on the individual’s cohabiting spouse or common-law partner; (b) resides with the individual; (c) is under the age of 19 years; (d) is not an eligible individual in relation to the specified month; and (e) is not a qualified relation of any individual in relation to the specified month.",
     "formula": None, "amounts": [["age limit in paragraph (c)", 19, 1]],
     "defLinks": ["ITA-252-1-CHILD", "ITA-122.5-1-COHAB", "ITA-122.5-1-EI", "ITA-122.5-1-QR"]},
    {"id": "ITA-122.5-1-QR", "provision": "122.5(1)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("The qualified relation of an individual, in relation to a month specified for a taxation year, is the person, if any, "
                   "who at the beginning of the specified month is the individual's cohabiting spouse or common-law partner."),
     "conditions": ["The person is the individual's cohabiting spouse or common-law partner at the beginning of the specified month"],
     "overrides": [],
     "quote": "means the person, if any, who, at the beginning of the specified month, is the individual’s cohabiting spouse or common-law partner.",
     "formula": None, "amounts": [], "defLinks": ["ITA-122.5-1-COHAB"]},
    {"id": "ITA-122.5-1-ROI", "provision": "122.5(1)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("A return of income of a person for a taxation year is, for a person resident in Canada at the end of the taxation year, "
                   "the person's return of income (other than a return under subsection 70(2) or 104(23), paragraph 128(2)(e) or "
                   "subsection 150(4)) that is required to be filed for the year, or would be required if the person had tax payable "
                   "under this Part for the year; and in any other case, a prescribed form containing prescribed information filed for "
                   "the taxation year with the Minister."),
     "conditions": ["Paragraph (a) applies to a person resident in Canada at the end of the taxation year",
                    "Paragraph (a) excludes a return of income under subsection 70(2) or 104(23), paragraph 128(2)(e) or subsection 150(4)",
                    "Paragraph (b) applies in any other case"],
     "overrides": [],
     "quote": "(a) for a person who is resident in Canada at the end of the taxation year, the person’s return of income (other than a return of income under subsection 70(2) or 104(23), paragraph 128(2)(e) or subsection 150(4)) that is required to be filed for the taxation year or that would be required to be filed if the person had tax payable under this Part for the taxation year; and (b) in any other case, a prescribed form containing prescribed information that is filed for the taxation year with the Minister.",
     "formula": None, "amounts": [], "defLinks": []},
    {"id": "ITA-122.6-COHAB", "provision": "122.6", "section": "122.6", "kind": "definition",
     "actor": "the Act",
     "statement": ("The cohabiting spouse or common-law partner of an individual at any time is the person who at that time is the "
                   "individual's spouse or common-law partner and is not at that time living separate and apart from the individual. A "
                   "person is not considered to be living separate and apart from the individual at any time unless they were living "
                   "separate and apart at that time, because of a breakdown of their marriage or common-law partnership, for a period of "
                   "at least 90 days that includes that time."),
     "conditions": ["The person is the individual's spouse or common-law partner at that time",
                    "The person is not living separate and apart from the individual at that time",
                    "Living separate and apart counts only if it is because of a breakdown of the marriage or common-law partnership, for a period of at least 90 days that includes that time"],
     "overrides": [],
     "quote": "means the person who at that time is the individual’s spouse or common-law partner and who is not at that time living separate and apart from the individual and, for the purpose of this definition, a person shall not be considered to be living separate and apart from an individual at any time unless they were living separate and apart at that time, because of a breakdown of their marriage or common-law partnership, for a period of at least 90 days that includes that time;",
     "formula": None, "amounts": [["separate-and-apart period, in days", 90, 1]], "defLinks": []},
    {"id": "ITA-122.6-SCP", "provision": "122.6", "section": "122.6", "kind": "definition",
     "actor": "the Act",
     "statement": ("A shared-custody parent in respect of a qualified dependant at a particular time is, where the presumption in "
                   "paragraph (f) of the section 122.6 definition of eligible individual does not apply in respect of the qualified "
                   "dependant, an individual who is one of the two parents of the qualified dependant who are not at that time cohabiting "
                   "spouses or common-law partners of each other, reside with the qualified dependant either at least 40% of the time in "
                   "the month in which the particular time occurs or on an approximately equal basis, and primarily fulfil the "
                   "responsibility for the care and upbringing of the qualified dependant when residing with the qualified dependant, as "
                   "determined in consideration of prescribed factors. The section 122.6 definition of eligible individual, and its "
                   "paragraph (f) presumption, are not encoded in this block."),
     "conditions": ["The presumption in paragraph (f) of the definition eligible individual in section 122.6 does not apply in respect of the qualified dependant",
                    "The two parents are not at that time cohabiting spouses or common-law partners of each other",
                    "The parents reside with the qualified dependant either at least 40% of the time in the month in which the particular time occurs, or on an approximately equal basis",
                    "The parents primarily fulfil the responsibility for the care and upbringing of the qualified dependant when residing with the qualified dependant, as determined in consideration of prescribed factors"],
     "overrides": [],
     "quote": "means, where the presumption referred to in paragraph (f) of the definition eligible individual does not apply in respect of the qualified dependant, an individual who is one of the two parents of the qualified dependant who",
     "formula": None, "amounts": [["minimum share of residence time in the month", 40, 100]],
     "defLinks": ["ITA-122.6-COHAB"]},
    {"id": "ITA-252-1-CHILD", "provision": "252(1)", "section": "252", "kind": "definition",
     "actor": "the Act",
     "statement": ("In the Act, words referring to a child of a taxpayer include a person of whom the taxpayer is the legal parent; a "
                   "person who is wholly dependent on the taxpayer for support and of whom the taxpayer has, or immediately before the "
                   "person attained the age of 19 years had, in law or in fact, the custody and control; a child of the taxpayer's spouse "
                   "or common-law partner; and a spouse or common-law partner of a child of the taxpayer. The extension adds to the "
                   "ordinary meaning of child; it does not replace it."),
     "conditions": ["The extended meaning applies throughout the Act"],
     "overrides": [],
     "quote": "In this Act, words referring to a child of a taxpayer include",
     "formula": None, "amounts": [["age reference in paragraph (b)", 19, 1]], "defLinks": []},
]

OTHER = [
    {"id": "ITA-122.5-2", "provision": "122.5(2)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("Notwithstanding subsection 122.5(1), a person is not an eligible individual, a qualified relation or a qualified "
                   "dependant, in relation to a month specified for a taxation year, if the person died before the specified month; is "
                   "confined to a prison or similar institution for a period of at least 90 days that includes the first day of the "
                   "specified month; is at the beginning of the specified month a non-resident person (other than one who is at that time "
                   "the cohabiting spouse or common-law partner of a person deemed under subsection 250(1) to be resident in Canada "
                   "throughout the taxation year that includes the first day of the specified month, and who was resident in Canada at any "
                   "time before the specified month); is at the beginning of the specified month a person described in paragraph 149(1)(a) "
                   "or (b); or is a person in respect of whom a special allowance under the Children's Special Allowances Act is payable "
                   "for the specified month. Any one of paragraphs (a) to (e) suffices. Carried as a definition of the reach of the three "
                   "defined terms."),
     "conditions": ["(a) the person died before the specified month",
                    "(b) the person is confined to a prison or similar institution for a period of at least 90 days that includes the first day of the specified month",
                    "(c) the person is a non-resident person at the beginning of the specified month, unless the person is at that time the cohabiting spouse or common-law partner of a person deemed under subsection 250(1) to be resident in Canada throughout the taxation year that includes the first day of the specified month and was resident in Canada at any time before the specified month",
                    "(d) the person is at the beginning of the specified month a person described in paragraph 149(1)(a) or (b)",
                    "(e) a special allowance under the Children's Special Allowances Act is payable in respect of the person for the specified month",
                    "Any one of paragraphs (a) to (e) suffices"],
     "overrides": [{"kind": "notwithstanding", "target": "122.5(1)", "words": "Notwithstanding subsection (1), a person is not an eligible individual, is not a qualified relation and is not a qualified dependant",
                    "note": "Narrows the three definitions in subsection (1); the defined terms keep their own rules. The carve-out inside paragraph (c) is a condition, not an edge."}],
     "quote": "Notwithstanding subsection (1), a person is not an eligible individual, is not a qualified relation and is not a qualified dependant, in relation to a month specified for a taxation year, if the person",
     "formula": None, "amounts": [["prison confinement period, in days", 90, 1]],
     "defLinks": ["ITA-122.5-1-EI", "ITA-122.5-1-QR", "ITA-122.5-1-QD", "ITA-122.5-1-COHAB"]},
    {"id": "ITA-122.5-3.1", "provision": "122.5(3.1)", "section": "122.5", "kind": "applicationGate",
     "actor": "an eligible individual in relation to a particular month specified for a taxation year",
     "statement": ("Subsection 122.5(3.2) applies in respect of an eligible individual in relation to a particular month specified for a "
                   "taxation year, and each subsequent month specified for the taxation year, if the amount deemed by that subsection to "
                   "have been paid by the eligible individual during the particular month is less than $50, and it is reasonable to "
                   "conclude that the amount deemed by that subsection to have been paid during each subsequent month specified for the "
                   "taxation year will be less than $50. Strain: as printed, 'that subsection' refers back to subsection (3.2), which "
                   "makes the test circular, since the amount (3.2) deems paid in the particular month is the consolidated total. The "
                   "encoding reads it as the amount that subsections (3) and (3.005) would otherwise deem paid in each month; the text "
                   "does not state that reading."),
     "conditions": ["The amount deemed by that subsection to have been paid by the eligible individual during the particular month specified for the taxation year is less than $50",
                    "It is reasonable to conclude that the amount deemed by that subsection to have been paid during each subsequent month specified for the taxation year will be less than $50",
                    "Both paragraphs (a) and (b) must be met"],
     "overrides": [{"kind": "subjectTo", "target": "122.5(3.2)", "words": "Subsection (3.2) applies in respect of an eligible individual",
                    "note": "Application gate: subsection (3.2) applies only when both paragraphs (a) and (b) hold."}],
     "quote": "Subsection (3.2) applies in respect of an eligible individual in relation to a particular month specified for a taxation year, and each subsequent month specified for the taxation year, if",
     "formula": None, "amounts": [["small-payment threshold", 50, 1]], "defLinks": ["ITA-122.5-1-EI"]},
    {"id": "ITA-122.5-3.2A", "provision": "122.5(3.2)", "section": "122.5", "kind": "duty",
     "actor": "an eligible individual in respect of whom subsection 122.5(3.2) applies",
     "statement": ("If subsection 122.5(3.2) applies, the total of the amounts that would otherwise be deemed by subsections 122.5(3) and "
                   "(3.005) to have been paid on account of the eligible individual's tax payable under this Part for the taxation year "
                   "during the particular month specified for the taxation year, and during each subsequent month specified for the "
                   "taxation year, is deemed to have been paid during the particular specified month. The consolidation is carried in prose; "
                   "the formula field is not used."),
     "conditions": ["Subsection 122.5(3.2) applies, as fixed by subsection 122.5(3.1)",
                    "The amounts consolidated are those deemed by subsections 122.5(3) and (3.005)"],
     "overrides": [{"kind": "deeming", "target": "consolidated payment in the particular specified month",
                    "words": "is deemed to have been paid by the eligible individual on account of their tax payable under this Part for the taxation year during the particular specified month for the taxation year",
                    "note": "The amounts of the particular month and every subsequent month of the taxation year are paid together in the particular month."}],
     "quote": "If this subsection applies, the total of the amounts that would otherwise be deemed by subsections (3) and (3.005) to have been paid on account of the eligible individual’s tax payable under this Part for the taxation year during the particular month specified for the taxation year, and during each subsequent month specified for the taxation year, is deemed to have been paid by the eligible individual on account of their tax payable under this Part for the taxation year during the particular specified month for the taxation year",
     "formula": None, "amounts": [], "defLinks": ["ITA-122.5-1-EI"]},
    {"id": "ITA-122.5-3.2B", "provision": "122.5(3.2)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("The amount deemed by subsections 122.5(3) and (3.005) to have been paid by the eligible individual during the subsequent "
                   "months specified for the taxation year is deemed, except for the purpose of subsection 122.5(3.2), not to have been "
                   "paid, to the extent that it is included in the amount deemed paid in the particular month. This stops the same amount "
                   "being paid twice."),
     "conditions": ["Subsection 122.5(3.2) applies",
                    "Only to the extent that the amount is included in an amount deemed paid by subsection 122.5(3.2)",
                    "Except for the purpose of subsection 122.5(3.2)"],
     "overrides": [{"kind": "deeming", "target": "amounts deemed paid in the subsequent months under subsections (3) and (3.005)",
                    "words": "is deemed, except for the purpose of this subsection, not to have been paid to the extent that it is included in an amount deemed to have been paid by this subsection",
                    "note": "The subsequent months' amounts are deemed not paid, so the consolidated payment is not paid a second time."}],
     "quote": "the amount deemed by subsections (3) and (3.005) to have been paid by the eligible individual during those subsequent months specified for the taxation year is deemed, except for the purpose of this subsection, not to have been paid to the extent that it is included in an amount deemed to have been paid by this subsection.",
     "formula": None, "amounts": [], "defLinks": ["ITA-122.5-1-EI"]},
    {"id": "ITA-122.5-4", "provision": "122.5(4)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("For the purposes of section 122.5, the months specified for a taxation year are July and October of the immediately "
                   "following taxation year and January and April of the second immediately following taxation year. Subsections "
                   "122.5(4.1) to (4.5) fix other months for particular payments."),
     "conditions": ["Applies for the purposes of section 122.5"],
     "overrides": [],
     "quote": "For the purposes of this section, the months specified for a taxation year are July and October of the immediately following taxation year and January and April of the second immediately following taxation year.",
     "formula": None, "amounts": [], "defLinks": []},
    {"id": "ITA-122.5-4.5", "provision": "122.5(4.5)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("Notwithstanding subsection 122.5(4) and for the purposes of section 122.5, the months specified in subsection "
                   "122.5(3.005) are July 2026, October 2026, January 2027, April 2027, July 2027, October 2027, January 2028, April 2028, "
                   "July 2028, October 2028, January 2029, April 2029, July 2029, October 2029, January 2030, April 2030, July 2030, "
                   "October 2030, January 2031 and April 2031. For a month specified in July or October, the taxation year is the "
                   "immediately preceding taxation year; for January or April, it is the second preceding taxation year."),
     "conditions": ["Applies for the purposes of section 122.5",
                    "Twenty months, from July 2026 to April 2031",
                    "July or October: the taxation year is the immediately preceding taxation year",
                    "January or April: the taxation year is the second preceding taxation year"],
     "overrides": [{"kind": "notwithstanding", "target": "122.5(4)", "words": "Notwithstanding subsection (4) and for the purposes of this section, the months specified in subsection (3.005)",
                    "note": "Fixes the months for the (3.005) payment instead of the general schedule."}],
     "quote": "the months specified in subsection (3.005) are July 2026, October 2026, January 2027, April 2027, July 2027, October 2027, January 2028, April 2028, July 2028, October 2028, January 2029, April 2029, July 2029, October 2029, January 2030, April 2030, July 2030, October 2030, January 2031 and April 2031",
     "formula": None, "amounts": [], "defLinks": []},
    {"id": "ITA-122.5-4.6", "provision": "122.5(4.6)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("Notwithstanding subsection 122.5(3), the amount that an eligible individual in relation to a month specified in "
                   "subsection 122.5(4.5) is deemed to have paid during the specified month under subsection 122.5(3) is deemed to be nil "
                   "for that specified month. For those twenty months the (3.005) payment takes the place of the (3) payment."),
     "conditions": ["The month is a month specified in subsection 122.5(4.5)"],
     "overrides": [{"kind": "notwithstanding", "target": "122.5(3)", "words": "Notwithstanding subsection (3)",
                    "note": "Switches off the subsection (3) amount for the months in subsection (4.5)."},
                   {"kind": "deeming", "target": "the subsection (3) amount for the specified month", "words": "is deemed to be nil for that specified month",
                    "note": ""}],
     "quote": "the amount that an eligible individual in relation to a month specified in subsection (4.5) is deemed to have paid during the specified month on account of their tax payable under this Part for the taxation year under subsection (3) is deemed to be nil for that specified month.",
     "formula": None, "amounts": [], "defLinks": ["ITA-122.5-1-EI", "ITA-122.5-4.5"]},
    {"id": "ITA-122.5-5", "provision": "122.5(5)", "section": "122.5", "kind": "applicationGate",
     "actor": "two individuals each the qualified relation of the other, and the Minister",
     "statement": ("If an individual is a qualified relation of another individual in relation to a month specified for a taxation year "
                   "and both would be, but for subsection 122.5(5), eligible individuals in relation to the specified month, only the "
                   "individual that the Minister designates is the eligible individual in relation to the specified month. The Minister's "
                   "designation is carried in the condition, not as a separate power rule."),
     "conditions": ["The individual is a qualified relation of another individual in relation to the specified month",
                    "Both individuals would be eligible individuals in relation to the specified month but for this subsection",
                    "Only the individual the Minister designates is the eligible individual"],
     "overrides": [{"kind": "exception", "target": "122.5(1)", "words": "both those individuals would be, but for this subsection, eligible individuals in relation to the specified month, only the individual that the Minister designates is the eligible individual in relation to the specified month",
                    "note": "One credit per couple: the eligible-individual definition yields only the designated individual."}],
     "quote": "If an individual is a qualified relation of another individual in relation to a month specified for a taxation year and both those individuals would be, but for this subsection, eligible individuals in relation to the specified month, only the individual that the Minister designates is the eligible individual in relation to the specified month.",
     "formula": None, "amounts": [], "defLinks": ["ITA-122.5-1-QR", "ITA-122.5-1-EI"]},
    {"id": "ITA-122.5-6a", "provision": "122.5(6)(a)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("If a person would, but for subsection 122.5(6), be the qualified dependant of two or more individuals in relation to a "
                   "month specified for a taxation year, the person is deemed to be a qualified dependant, in relation to that month, of "
                   "the one of those individuals on whom those individuals agree."),
     "conditions": ["The person would, but for subsection 122.5(6), be the qualified dependant of two or more individuals in relation to the month",
                    "Those individuals agree on one of them"],
     "overrides": [{"kind": "deeming", "target": "qualified dependant status, by agreement", "words": "the person is deemed to be a qualified dependant, in relation to that month, of the one of those individuals on whom those individuals agree",
                    "note": ""}],
     "quote": "the person is deemed to be a qualified dependant, in relation to that month, of the one of those individuals on whom those individuals agree;",
     "formula": None, "amounts": [], "defLinks": ["ITA-122.5-1-QD"]},
    {"id": "ITA-122.5-6b", "provision": "122.5(6)(b)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("In the absence of an agreement under paragraph 122.5(6)(a), the person is deemed to be, in relation to that month, a "
                   "qualified dependant of the individuals, if any, who are, at the beginning of that month, eligible individuals (within "
                   "the meaning of section 122.6, with qualified dependant read as defined in subsection 122.5(1)) in respect of that "
                   "person. The section 122.6 definition of eligible individual is not encoded in this block."),
     "conditions": ["The person would, but for subsection 122.5(6), be the qualified dependant of two or more individuals in relation to the month",
                    "There is no agreement under paragraph 122.5(6)(a)",
                    "Eligible individual is read in the section 122.6 sense, at the beginning of the month"],
     "overrides": [{"kind": "deeming", "target": "qualified dependant status, absent agreement", "words": "in the absence of an agreement referred to in paragraph (a), the person is deemed to be, in relation to that month, a qualified dependant of the individuals, if any, who are, at the beginning of that month, eligible individuals",
                    "note": "The section 122.6 eligible-individual test decides, absent agreement."}],
     "quote": "in the absence of an agreement referred to in paragraph (a), the person is deemed to be, in relation to that month, a qualified dependant of the individuals, if any, who are, at the beginning of that month, eligible individuals (within the meaning assigned by section 122.6, but with the words qualified dependant in that section having the meaning assigned by subsection (1)) in respect of that person;",
     "formula": None, "amounts": [], "defLinks": ["ITA-122.5-1-QD"]},
    {"id": "ITA-122.5-6c", "provision": "122.5(6)(c)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("In any other case, the person is deemed to be, in relation to that month, a qualified dependant only of the individual "
                   "that the Minister designates."),
     "conditions": ["The person would, but for subsection 122.5(6), be the qualified dependant of two or more individuals in relation to the month",
                    "Neither paragraph 122.5(6)(a) nor paragraph 122.5(6)(b) settles the case"],
     "overrides": [{"kind": "deeming", "target": "qualified dependant status, by Minister's designation", "words": "in any other case, the person is deemed to be, in relation to that month, a qualified dependant only of the individual that the Minister designates",
                    "note": ""}],
     "quote": "in any other case, the person is deemed to be, in relation to that month, a qualified dependant only of the individual that the Minister designates.",
     "formula": None, "amounts": [], "defLinks": ["ITA-122.5-1-QD"]},
    {"id": "ITA-122.5-6.1", "provision": "122.5(6.1)", "section": "122.5", "kind": "duty",
     "actor": "an individual",
     "statement": ("An individual shall notify the Minister, before the end of the month following the month in which the event occurs, "
                   "when the individual ceases to be an eligible individual, when a person becomes or ceases to be the individual's "
                   "qualified relation, or when a person ceases to be a qualified dependant of the individual otherwise than because of "
                   "attaining the age of 19 years."),
     "conditions": ["One of the events in paragraphs (a) to (c) occurs",
                    "(a) the individual ceases to be an eligible individual",
                    "(b) a person becomes or ceases to be the individual's qualified relation",
                    "(c) a person ceases to be a qualified dependant of the individual, otherwise than because of attaining the age of 19 years",
                    "Deadline: before the end of the month following the month in which the event occurs"],
     "overrides": [],
     "quote": "An individual shall notify the Minister of the occurrence of any of the following events before the end of the month following the month in which the event occurs:",
     "formula": None, "amounts": [["age that ends qualified-dependant status without notice", 19, 1]],
     "defLinks": ["ITA-122.5-1-EI", "ITA-122.5-1-QR", "ITA-122.5-1-QD"]},
    {"id": "ITA-122.5-6.2", "provision": "122.5(6.2)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("For the purpose of section 122.5, the income of a person who is non-resident at any time in a taxation year is deemed "
                   "to be equal to the amount that would be the person's income for the year if the person were resident in Canada "
                   "throughout the year."),
     "conditions": ["Applies for the purpose of section 122.5",
                    "The person is non-resident at any time in the taxation year"],
     "overrides": [{"kind": "deeming", "target": "income of a non-resident or part-year resident", "words": "is deemed to be equal to the amount that would, if the person were resident in Canada throughout the year, be the person’s income for the year",
                    "note": ""}],
     "quote": "For the purpose of this section, the income of a person who is non-resident at any time in a taxation year is deemed to be equal to the amount that would, if the person were resident in Canada throughout the year, be the person’s income for the year.",
     "formula": None, "amounts": [], "defLinks": []},
    {"id": "ITA-122.5-7", "provision": "122.5(7)", "section": "122.5", "kind": "definition",
     "actor": "the Act",
     "statement": ("For the purpose of section 122.5, if an individual becomes bankrupt in a taxation year, the individual's income for "
                   "the taxation year includes the individual's income for the taxation year that begins on January 1 of the calendar "
                   "year that includes the date of bankruptcy."),
     "conditions": ["Applies for the purpose of section 122.5",
                    "The individual becomes bankrupt in the taxation year"],
     "overrides": [],
     "quote": "For the purpose of this section, if in a taxation year an individual becomes bankrupt, the individual’s income for the taxation year shall include the individual’s income for the taxation year that begins on January 1 of the calendar year that includes the date of bankruptcy.",
     "formula": None, "amounts": [], "defLinks": []},
]

DATA = DEFS + OTHER[:1]
for _p in PAYMENTS:
    DATA += payment_rules(_p)
for _s in SHARED:
    DATA.append(shared_rule(*_s))
DATA += OTHER[1:4]
DATA.append(OTHER[4])
for _m in MONTHS:
    DATA.append(month_rule(*_m))
DATA += OTHER[5:]

KINDS = {"duty", "prohibition", "permission", "power", "definition",
         "penalty", "exemption", "applicationGate", "saving"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty",
          "exception", "deeming"}

# Edge-existence combination theorems (rule id, target, kind).
COMBOS = [
    ("ITA-122.5-3.01", "122.5(3)", "notwithstanding"),
    ("ITA-122.5-4.6", "122.5(3)", "notwithstanding"),
    ("ITA-122.5-3.06", "122.5(3.005)", "notwithstanding"),
    ("ITA-122.5-2", "122.5(1)", "notwithstanding"),
    ("ITA-122.5-4.5", "122.5(4)", "notwithstanding"),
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


def render_amount(pair):
    return f"⟨{pair[0]}, {pair[1]}⟩"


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



EVALUATOR = r'''
/-- Whole dollars as an amount, for the golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- The s. 122.5(3) quarterly amount, single branch, from the
    encoded rule's own formula. -/
def pay3Single (inc adj : Amount) : Amount :=
  evalExpr [("inc", inc), ("adj", adj)] (ruleFormula rule_ITA_122_5_3_single)

/-- The s. 122.5(3) quarterly amount, couple branch. -/
def pay3Couple (n adj : Amount) : Amount :=
  evalExpr [("n", n), ("adj", adj)] (ruleFormula rule_ITA_122_5_3_couple)

/-- The s. 122.5(3) quarterly amount, single-parent branch; c is
    1 where paragraph (c) of A applies, 0 otherwise. -/
def pay3Parent (n c adj : Amount) : Amount :=
  evalExpr [("n", n), ("c", c), ("adj", adj)] (ruleFormula rule_ITA_122_5_3_parent)

/-- The s. 122.5(3.004) January 2026 payment, single branch. -/
def pay3004Single (inc adj prior3 : Amount) : Amount :=
  evalExpr [("inc", inc), ("adj", adj), ("prior3", prior3)]
    (ruleFormula rule_ITA_122_5_3_004_single)

/-- The s. 122.5(3.005) quarterly amount, July 2026 to April
    2031, single branch. -/
def pay3005Single (inc adj : Amount) : Amount :=
  evalExpr [("inc", inc), ("adj", adj)] (ruleFormula rule_ITA_122_5_3_005_single)

/-- The s. 122.5(3.01) shared-custody amount. -/
def shared301 (fA fB : Amount) : Amount :=
  evalExpr [("fA", fA), ("fB", fB)] (ruleFormula rule_ITA_122_5_3_01)

/-- The s. 122.5(1) adjusted income total. -/
def adjustedIncome (inc incQR : Amount) : Amount :=
  evalExpr [("inc", inc), ("incQR", incQR)] (ruleFormula rule_ITA_122_5_1_AI)
'''

# Fact patterns computed by hand from the printed amounts, before drafting.
GOLDEN = [
    ("golden_fp1_single_20000",
     "amountEq (pay3Single (d 20000) (d 20000)) ⟨325, 4⟩ = true"),
    ("golden_fp2_single_30000",
     "amountEq (pay3Single (d 30000) (d 30000)) ⟨21245, 400⟩ = true"),
    ("golden_fp3_single_phasein_8000",
     "amountEq (pay3Single (d 8000) (d 8000)) ⟨58695, 1000⟩ = true"),
    ("golden_fp4_couple_two_children",
     "amountEq (pay3Couple (d 2) (d 40000)) ⟨93625, 10000⟩ = true"),
    ("golden_fp5_single_parent",
     "amountEq (pay3Parent (d 1) (d 1) (d 25000)) ⟨269, 2⟩ = true"),
    ("golden_fp6_3005_single",
     "amountEq (pay3005Single (d 20000) (d 20000)) ⟨15343, 100⟩ = true"),
    ("golden_fp7_3004_single",
     "amountEq (pay3004Single (d 20000) (d 20000) ⟨325, 4⟩) ⟨310445, 1000⟩ = true"),
    ("golden_fp8_shared_custody",
     "amountEq (shared301 (d 100) (d 60)) (d 80) = true"),
    ("golden_adjusted_income_total",
     "amountEq (adjustedIncome (d 30000) (d 10000)) (d 40000) = true"),
]

INTERACTIONS = [
    ("combo_single_fully_phased_out",
     "amountEq (pay3Single (d 40000) (d 34249)) (d 0) = true"),
    ("combo_couple_above_single_at_same_income",
     "amountLe (pay3Single (d 20000) (d 20000)) (pay3Couple (d 0) (d 20000)) = true"),
    ("combo_small_payment_below_3_1_threshold",
     "(amountLe (pay3Couple (d 2) (d 40000)) (d 50) && !amountLe (d 50) (pay3Couple (d 2) (d 40000))) = true"),
    # Paragraph (c) adds $213 but takes that dependant out of paragraph (d), so the
    # yearly difference is 213 - 112 = 101, a quarter of it per month specified.
    ("combo_parent_c_net_101",
     "amountEq (amountSub (pay3Parent (d 1) (d 1) (d 25000)) (pay3Parent (d 1) (d 0) (d 25000))) ⟨101, 4⟩ = true"),
]


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_ita-gst-credit.py from its "
                 "encoded rule data. Do not edit by hand.")
    lines.append("-- Income Tax Act (I-3.3): rules block ita-gst-credit, "
                 "the GST/HST credit")
    lines.append("-- (s. 122.5 and the definitions it uses in ss. 122.6 "
                 "and 252(1)).")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("namespace CaLaw.Rules.GstHstCredit")
    lines.append("")
    lines.append("open CaLaw.Rules")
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
    lines.append("end CaLaw.Rules.GstHstCredit")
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
        if r["section"] not in labels:  # structural layer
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
    path = os.path.join(ROOT, "CaLaw", "Rules",
                        "GstHstCredit.lean")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    render(rules, labels, definition_ids, path)
    with open(os.path.join(ROOT, "results", "ita-gst-credit-rules.json"),
              "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=1, ensure_ascii=False)
    print(f"I-3.3 GST/HST credit block: {len(rules)} rules, "
          f"{sum(len(r['overrides']) for r in rules)} override edges, "
          f"{sum(len(r['defLinks']) for r in rules)} definition links, "
          f"rendered GstHstCredit.lean")
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words, section, defLink and formula "
          "checks pass")


if __name__ == "__main__":
    main()
