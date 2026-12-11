#!/usr/bin/env python3
"""Rules layer: Income Tax Act (I-3.3), block ita-ccb:
Canada Child Benefit — Subdivision a.1 of Division E of Part I
(ss. 122.6 to 122.64; s. 122.64 repealed), closed over the live
definitions in s. 122.6 and s. 252(1)/(2)(a) they use.

Encoded by the house method: a drafted first pass, a separate
blind second reading against the full official XML text (English
and French), and a fix cycle. Definition closure, golden cases,
and worked fact patterns were fixed before drafting.

Run: python3 tools/rules_ita-ccb.py
Then: lake build CaLaw (the slice is imported by CaLaw.lean)
"""

import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "src-data", "cache.json")
XML_DIR = os.path.join(ROOT, "src-data", "laws-lois-xml", "eng", "acts")
CHAPTER = "I-3.3"
BLOCK = "ita-ccb"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "CanadaChildBenefit.lean")
NAMESPACE = "CaLaw.Rules.CanadaChildBenefit"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

VARS = {
    "adj",
    "adjE",
    "cpiFactor",
    "custodyFactor",
    "fA",
    "fB",
    "fedE",
    "fedTotal",
    "inc",
    "incSpouse",
    "nAge6To17",
    "nDisabled",
    "nUnder6",
    "priorAmt",
    "provTotal",
    "valA",
    "valE",
    "valM",
    "valN",
    "valO",
    "valQ",
}

KINDS = {
    "duty", "prohibition", "permission", "power", "definition",
    "penalty", "exemption", "applicationGate", "saving",
}
OKINDS = {
    "subjectTo", "notwithstanding", "forGreaterCertainty",
    "exception", "deeming",
}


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


def excess(a, b):
    return {"excess": [a, b]}


def lesser(a, b):
    return {"lesser": [a, b]}


def greater(a, b):
    return {"greater": [a, b]}


def edge(kind, target, words, note=""):
    return {"kind": kind, "target": target, "words": words, "note": note}


def rule(rid, provision, section, kind, actor, statement, *,
         conditions=(), overrides=(), quote="",
         formula=None, amounts=(), def_links=()):
    return {
        "id": rid,
        "provision": provision,
        "section": section,
        "kind": kind,
        "actor": actor,
        "statement": statement,
        "conditions": list(conditions),
        "overrides": list(overrides),
        "quote": quote,
        "formula": formula,
        "amounts": list(amounts),
        "defLinks": list(def_links),
    }


DATA = [
    # =====================================================================
    # Section 122.6 & Section 252: Definition closure (9 live terms)
    # Note: adjusted earned income and earned income in s. 122.6 are repealed.
    # =====================================================================
    rule(
        "ITA-122.6-AI", "122.6", "122.6", "definition", "the Act",
        "In Subdivision a.1, “adjusted income” of an individual for a taxation year means the total of the income for the year of the individual and of the person who was the individual's cohabiting spouse or common-law partner at the end of the year, both computed as if no amount were (a) included under para. 56(1)(q.1), s. 56(6), s. 79 (disposition gain), or s. 40(3.21), or (b) deductible under para. 20(1)(ww) or para. 60(y) or (z). The typed formula sums the two adjusted income inputs (incSpouse = 0 if none); external income-computation provisions (ss. 3, 20(1)(ww), 40(3.21), 56(1)(q.1), 56(6), 60(y)-(z), 79) are outside this block.",
        conditions=[
            "sums income for the year of the individual and of the person who was the individual's cohabiting spouse or common-law partner at the end of the year (if any)",
            "(a) excludes inclusions under para. 56(1)(q.1), s. 56(6), gains on dispositions to which s. 79 applies, and gains described in s. 40(3.21)",
            "(b) excludes deductions under para. 20(1)(ww) or para. 60(y) or (z)",
        ],
        quote="adjusted income , of an individual for a taxation year, means the total of all amounts each of which would be the income for the year of the individual or of the person who was the individual’s cohabiting spouse or common-law partner at the end of the year",
        formula=add(var("inc"), var("incSpouse")),
        def_links=["ITA-122.6-COHAB", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-7B"],
    ),
    rule(
        "ITA-122.6-BTY", "122.6", "122.6", "definition", "the Act",
        "In Subdivision a.1, “base taxation year” in relation to a month means (a) for any of the first 6 months of a calendar year (January to June), the taxation year that ended on December 31 of the second preceding calendar year, and (b) for any of the last 6 months of a calendar year (July to December), the taxation year that ended on December 31 of the preceding calendar year.",
        conditions=[
            "(a) month is in the first 6 months of a calendar year -> taxation year ended December 31 of the second preceding calendar year",
            "(b) month is in the last 6 months of a calendar year -> taxation year ended December 31 of the preceding calendar year",
        ],
        quote="base taxation year in relation to a month means (a) where the month is any of the first 6 months of a calendar year, the taxation year that ended on December 31 of the second preceding calendar year, and (b) where the month is any of the last 6 months of a calendar year, the taxation year that ended on December 31 of the preceding calendar year;",
        amounts=[("first_half_months", 6, 1), ("second_half_months", 6, 1)],
    ),
    rule(
        "ITA-122.6-COHAB", "122.6", "122.6", "definition", "the Act",
        "In Subdivision a.1, “cohabiting spouse or common-law partner” of an individual at any time means the person who at that time is the individual's spouse or common-law partner and is not living separate and apart from the individual; a person is not considered to be living separate and apart unless they were living separate and apart at that time because of a breakdown of their marriage or common-law partnership for a period of at least 90 days that includes that time. Act-level definitions of 'spouse' and 'common-law partner' (s. 248(1)) are outside this block.",
        conditions=[
            "is the individual's spouse or common-law partner at that time",
            "is not living separate and apart from the individual at that time",
            "living separate and apart requires breakdown of marriage or common-law partnership for a period of at least 90 days that includes that time",
        ],
        quote="cohabiting spouse or common-law partner of an individual at any time means the person who at that time is the individual’s spouse or common-law partner and who is not at that time living separate and apart from the individual and, for the purpose of this definition, a person shall not be considered to be living separate and apart from an individual at any time unless they were living separate and apart at that time, because of a breakdown of their marriage or common-law partnership, for a period of at least 90 days that includes that time;",
        amounts=[("separation_min_days", 90, 1)],
    ),
    rule(
        "ITA-122.6-EI", "122.6", "122.6", "definition", "the Act",
        "In Subdivision a.1, “eligible individual” in respect of a qualified dependant at any time means a person who at that time: (a) resides with the qualified dependant; (b) is a parent who (i) primarily fulfils care and upbringing and is not a shared-custody parent, or (ii) is a shared-custody parent; (c) is resident in Canada (or, if cohabiting spouse/partner of a s. 250(1) deemed resident throughout the year, was resident in Canada in any preceding taxation year); (d) is not described in para. 149(1)(a) or (b); and (e) is, or has a cohabiting spouse/partner who is, a Canadian citizen, IRPA permanent resident, IRPA temporary resident resident in Canada throughout the preceding 18 months (French para. (e)(ii) also explicitly adds 'ou titulaire d’un permis de séjour temporaire' [temporary resident permit holder]), IRPA protected person, a person determined before that time to be a member of a class defined in the Humanitarian Designated Classes Regulations made under the Immigration Act, or an Indian under the Indian Act. Interpretive rules (f)-(i): female-parent primary-caregiver presumption unless prescribed circumstances apply; prescribed care-and-upbringing factors; an individual shall not fail to qualify as a parent under s. 252 solely because of receipt of federal, provincial, or Indigenous governing body social assistance for the dependant's benefit. External statutes (IRPA, Indian Act, CSA Act, ITA ss. 149(1), 250(1)) and Income Tax Regulations are outside this block.",
        conditions=[
            "(a) resides with the qualified dependant",
            "(b) is a parent of the qualified dependant who (i) primarily fulfils care and upbringing and is not a shared-custody parent, or (ii) is a shared-custody parent",
            "(c) is resident in Canada, or is the cohabiting spouse/partner of a s. 250(1) deemed full-year resident and was resident in Canada in any preceding taxation year",
            "(d) is not described in paragraph 149(1)(a) or 149(1)(b)",
            "(e) the person or their cohabiting spouse/partner is a Canadian citizen, IRPA s. 2(1) permanent resident, IRPA temporary resident resident in Canada throughout the preceding 18-month period (FR also names temporary resident permit holders), IRPA protected person, determined before that time to be a member of a class defined in the Humanitarian Designated Classes Regulations made under the Immigration Act, or an Indian under the Indian Act",
            "(f)-(g) where the qualified dependant resides with the female parent, the female parent is presumed primary caregiver except in prescribed circumstances",
            "(h) prescribed factors shall be considered in determining what constitutes care and upbringing",
            "(i) an individual shall not fail to qualify as a s. 252 parent solely because of receipt of social assistance under a program of Canada, a province, or a CSA Act s. 2 Indigenous governing body for the dependant's benefit",
        ],
        quote="eligible individual in respect of a qualified dependant at any time means a person who at that time (a) resides with the qualified dependant,",
        amounts=[("temp_resident_min_months", 18, 1)],
        def_links=["ITA-122.6-QD", "ITA-122.6-SCP", "ITA-122.6-COHAB", "ITA-252-2A-PARENT"],
    ),
    rule(
        "ITA-122.6-QD", "122.6", "122.6", "definition", "the Act",
        "In Subdivision a.1, “qualified dependant” at any time means a person who at that time (a) has not attained the age of 18 years, (b) is not a person in respect of whom an amount was deducted under para. (a) of B in s. 118(1) by their spouse or common-law partner for the base taxation year in relation to that month, and (c) is not a person in respect of whom a special allowance under the Children's Special Allowances Act is payable for that month. Section 118(1) and the Children's Special Allowances Act are outside this block.",
        conditions=[
            "(a) has not attained the age of 18 years at that time",
            "(b) no amount was deducted in respect of the person under s. 118(1) B(a) by their spouse or common-law partner for the base taxation year for that month",
            "(c) no special allowance under the Children's Special Allowances Act is payable in respect of the person for that month",
        ],
        quote="qualified dependant at any time means a person who at that time (a) has not attained the age of 18 years,",
        amounts=[("qd_max_age_years", 18, 1)],
        def_links=["ITA-122.6-BTY"],
    ),
    rule(
        "ITA-122.6-ROI", "122.6", "122.6", "definition", "the Act",
        "In Subdivision a.1, “return of income” filed by an individual for a taxation year means (a) where resident in Canada throughout the year, the individual's Part I return of income filed or required to be filed (excluding returns under ss. 70(2), 104(23), para. 128(2)(e), or s. 150(4)), and (b) in any other case, a prescribed form containing prescribed information filed with the Minister. Excluded return provisions and prescribed forms are outside this block.",
        conditions=[
            "(a) resident in Canada throughout the year -> Part I return of income filed or required to be filed, excluding returns under s. 70(2), s. 104(23), para. 128(2)(e), or s. 150(4)",
            "(b) in any other case -> prescribed form containing prescribed information filed with the Minister",
        ],
        quote="return of income filed by an individual for a taxation year means (a) where the individual was resident in Canada throughout the year, the individual’s return of income (other than a return of income filed under subsection 70(2) or 104(23), paragraph 128(2)(e) or subsection 150(4)) that is filed or required to be filed under this Part for the year, and (b) in any other case, a prescribed form containing prescribed information, that is filed with the Minister;",
    ),
    rule(
        "ITA-122.6-SCP", "122.6", "122.6", "definition", "the Act",
        "In Subdivision a.1, “shared-custody parent” in respect of a qualified dependant at a particular time means, where the female-parent presumption in para. (f) of “eligible individual” does not apply, an individual who is one of the two parents of the qualified dependant who (a) are not cohabiting spouses or common-law partners of each other at that time, (b) reside with the qualified dependant either (i) at least 40% of the time in that month or (ii) on an approximately equal basis, and (c) primarily fulfil care and upbringing when residing with the dependant, determined considering prescribed factors. Prescribed factors in the Income Tax Regulations are outside this block.",
        conditions=[
            "the para. (f) presumption in the definition of 'eligible individual' does not apply in respect of the qualified dependant",
            "individual is one of the two parents of the qualified dependant",
            "(a) the two parents are not cohabiting spouses or common-law partners of each other at that time",
            "(b) each resides with the qualified dependant either (i) at least 40% of the time in that month or (ii) on an approximately equal basis",
            "(c) each primarily fulfils responsibility for care and upbringing when residing with the qualified dependant, considering prescribed factors",
        ],
        quote="shared-custody parent in respect of a qualified dependant at a particular time means, where the presumption referred to in paragraph (f) of the definition eligible individual does not apply in respect of the qualified dependant, an individual who is one of the two parents of the qualified dependant",
        amounts=[("shared_custody_min_share", 40, 100)],
        def_links=["ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.6-COHAB", "ITA-252-2A-PARENT"],
    ),
    rule(
        "ITA-252-1-CHILD", "252(1)", "252", "definition", "the Act",
        "Act-wide inclusive extension of “child” of a taxpayer: includes (a) a person of whom the taxpayer is the legal parent, (b) a person wholly dependent on the taxpayer for support of whom the taxpayer has (or immediately before age 19 had), in law or in fact, custody and control, (c) a child of the taxpayer's spouse or common-law partner, and (e) a spouse or common-law partner of a child of the taxpayer (para. (d) repealed). Act-level definitions of 'spouse' and 'common-law partner' are outside this block.",
        conditions=[
            "applies throughout the Income Tax Act as a non-exhaustive extension of 'child of a taxpayer'",
            "includes (a) legal parent, (b) wholly dependent with custody and control (or immediately before age 19), (c) child of spouse/common-law partner, (e) spouse/common-law partner of child",
        ],
        quote="In this Act, words referring to a child of a taxpayer include (a) a person of whom the taxpayer is the legal parent;",
        amounts=[("child_custody_age_years", 19, 1)],
    ),
    rule(
        "ITA-252-2A-PARENT", "252(2)(a)", "252", "definition", "the Act",
        "Act-wide inclusive extension of “parent” of a taxpayer: includes a person (i) whose child the taxpayer is, (ii) whose child the taxpayer had previously been within the meaning of para. 252(1)(b), or (iii) who is a parent of the taxpayer's spouse or common-law partner.",
        conditions=[
            "applies throughout the Income Tax Act as a non-exhaustive extension of 'parent of a taxpayer'",
            "includes (i) person whose child the taxpayer is, (ii) person whose child the taxpayer previously was under s. 252(1)(b), (iii) parent of taxpayer's spouse or common-law partner",
        ],
        quote="In this Act, words referring to (a) a parent of a taxpayer include a person (i) whose child the taxpayer is, (ii) whose child the taxpayer had previously been within the meaning of paragraph 252(1)(b), or (iii) who is a parent of the taxpayer’s spouse or common-law partner;",
        def_links=["ITA-252-1-CHILD"],
    ),
    rule(
        "ITA-257", "257", "257", "definition", "the Act",
        "Act-wide negative-formula floor: except as specifically otherwise provided, where an amount or number required under the Income Tax Act to be determined or calculated by an algebraic formula would otherwise be negative, it is deemed to be nil ($0). Governs the algebraic formulas E − Q (A), N − O (M), and (A/B) − 1 in s. 122.61, ensuring each sub-formula is floored at zero before A and M are summed in (A + M) / 12.",
        conditions=[
            "an amount or number is required under the Income Tax Act to be determined or calculated by or in accordance with an algebraic formula",
            "no specific provision provides otherwise",
            "the calculated result would, but for s. 257, be a negative amount or number",
        ],
        overrides=[
            edge("exception", "any specific provision of this Act providing otherwise",
                 "Except as specifically otherwise provided",
                 "yields to any specific ITA provision that explicitly allows a negative formula result"),
            edge("deeming", "negative result of any algebraic formula under the Income Tax Act",
                 "if the amount or number when so determined or calculated would, but for this section, be a negative amount or number, it shall be deemed to be nil",
                 "floors negative algebraic formula results (including s. 122.61(1) A = E − Q and M = N − O) at nil"),
        ],
        quote="Except as specifically otherwise provided, where an amount or a number is required under this Act to be determined or calculated by or in accordance with an algebraic formula, if the amount or number when so determined or calculated would, but for this section, be a negative amount or number, it shall be deemed to be nil.",
    ),

    # =====================================================================
    # Section 122.61(1): Master CCB & CDB formula and all statutory tiers
    # =====================================================================
    rule(
        "ITA-122.61-1", "122.61(1)", "122.61", "definition", "the Act",
        "Deemed monthly Canada Child Benefit overpayment: if a person (and, if demanded by the Minister, their cohabiting spouse or common-law partner at year-end) has filed a return of income for a taxation year, an overpayment on account of Part I liability is deemed to have arisen during a month for which that year is the base taxation year, equal to (A + M) / 12, where A = E − Q (base CCB) and M = N − O (Child Disability Benefit). Carried as kind 'definition' (statutory deeming/computation). Note: s. 122.61(1) writes bare algebraic subtractions E − Q and N − O in both English and French because ITA s. 257 (encoded as ITA-257 in this block) deems any negative algebraic formula result to be nil before valA and valM are summed.",
        conditions=[
            "person has filed a return of income for the base taxation year",
            "if the Minister so demands, the person's cohabiting spouse or common-law partner at the end of the base taxation year has also filed a return of income for that year",
            "month is a month in relation to which that taxation year is the base taxation year",
        ],
        overrides=[
            edge("deeming", "monthly CCB overpayment on account of Part I tax liability",
                 "an overpayment on account of the person’s liability under this Part for the year is deemed to have arisen during a month in relation to which the year is the base taxation year",
                 "deems the monthly CCB + CDB amount to be an overpayment of Part I tax"),
        ],
        quote="If a person and, if the Minister so demands, the person’s cohabiting spouse or common-law partner at the end of a taxation year have filed a return of income for the year, an overpayment on account of the person’s liability under this Part for the year is deemed to have arisen during a month in relation to which the year is the base taxation year, equal to the amount determined by the formula",
        formula=rate("1/12", add(var("valA"), var("valM"))),
        amounts=[("monthly_divisor", 1, 12)],
        def_links=[
            "ITA-122.6-COHAB", "ITA-122.6-ROI", "ITA-122.6-BTY",
            "ITA-122.61-1-A", "ITA-122.61-1-M", "ITA-122.62-7B", "ITA-257",
        ],
    ),
    rule(
        "ITA-122.61-1-A", "122.61(1)", "122.61", "definition", "the Act",
        "Component A of the subsection 122.61(1) CCB formula: A = E − Q (maximum annual base benefit minus income-tested reduction). Encoded as printed bare subtraction matching s. 122.61(1) verbatim; ITA s. 257 (linked as ITA-257) deems any negative result of this algebraic formula to be nil before summing with M in (A + M) / 12.",
        conditions=[
            "valE is the annual maximum benefit under description E",
            "valQ is the applicable annual income-tested reduction under description Q",
            "any negative result is deemed nil by ITA s. 257 (ITA-257) before summing into (A + M) / 12",
        ],
        quote="where A is the amount determined by the formula E − Q",
        formula=sub(var("valE"), var("valQ")),
        def_links=[
            "ITA-122.61-1-E", "ITA-122.61-1-Q-LOW",
            "ITA-122.61-1-Q-MID-1", "ITA-122.61-1-Q-MID-2",
            "ITA-122.61-1-Q-MID-3", "ITA-122.61-1-Q-MID-4",
            "ITA-122.61-1-Q-HIGH-1", "ITA-122.61-1-Q-HIGH-2",
            "ITA-122.61-1-Q-HIGH-3", "ITA-122.61-1-Q-HIGH-4",
            "ITA-257",
        ],
    ),
    rule(
        "ITA-122.61-1-E", "122.61(1)", "122.61", "definition", "the Act",
        "Component E of the subsection 122.61(1) CCB formula (statutory base amounts before s. 122.61(5) annual CPI indexation): $6,400 per qualified dependant under age 6 at the beginning of the month plus $5,400 per other qualified dependant (ages 6 to 17) in respect of whom the person was an eligible individual at the beginning of the month.",
        conditions=[
            "nUnder6 is the number of qualified dependants for whom the person was an eligible individual at the beginning of the month who have not reached age 6 at the beginning of the month",
            "nAge6To17 is the number of other qualified dependants (age 6 to 17) for whom the person was an eligible individual at the beginning of the month",
        ],
        quote="E is the total of (a) the product obtained by multiplying $6,400 by the number of qualified dependants in respect of whom the person was an eligible individual at the beginning of the month who have not reached the age of six years at the beginning of the month, and (b) the product obtained by multiplying $5,400 by the number of qualified dependants, other than those qualified dependants referred to in paragraph (a), in respect of whom the person was an eligible individual at the beginning of the month,",
        formula=add(mul(lit(6400), var("nUnder6")), mul(lit(5400), var("nAge6To17"))),
        amounts=[
            ("under6_base_dollars", 6400, 1),
            ("under6_age_cutoff_years", 6, 1),
            ("age6to17_base_dollars", 5400, 1),
        ],
        def_links=["ITA-122.6-QD", "ITA-122.6-EI", "ITA-122.62-9", "ITA-122.62-10", "ITA-122.62-11"],
    ),
    rule(
        "ITA-122.61-1-Q-LOW", "122.61(1)", "122.61", "definition", "the Act",
        "Component Q paragraph (a) of subsection 122.61(1): if the person's adjusted income for the base taxation year is less than or equal to $30,000 (base threshold before s. 122.61(5) indexation), Q is nil ($0).",
        conditions=[
            "person's adjusted income for the base taxation year is less than or equal to $30,000",
        ],
        quote="and Q is (a) if the person’s adjusted income for the year is less than or equal to $30,000, nil,",
        formula=lit(0),
        amounts=[("tier1_threshold_dollars", 30000, 1)],
        def_links=["ITA-122.6-AI", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-Q-MID-1", "122.61(1)", "122.61", "definition", "the Act",
        "Component Q subparagraph (b)(i) of subsection 122.61(1): if adjusted income is greater than $30,000 and less than or equal to $65,000 and the person is an eligible individual for only 1 qualified dependant, Q is 7% of adjusted income in excess of $30,000.",
        conditions=[
            "adjusted income for the year > $30,000 and <= $65,000",
            "at the beginning of the month, eligible individual in respect of only 1 qualified dependant",
        ],
        quote="(i) only one qualified dependant, 7% of the person’s adjusted income for the year in excess of $30,000,",
        formula=rate("7/100", excess(var("adj"), lit(30000))),
        amounts=[
            ("tier1_threshold_dollars", 30000, 1),
            ("tier2_threshold_dollars", 65000, 1),
            ("tier1_rate_1child", 7, 100),
        ],
        def_links=["ITA-122.6-AI", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-Q-MID-2", "122.61(1)", "122.61", "definition", "the Act",
        "Component Q subparagraph (b)(ii) of subsection 122.61(1): if adjusted income is greater than $30,000 and less than or equal to $65,000 and the person is an eligible individual for only 2 qualified dependants, Q is 13.5% of adjusted income in excess of $30,000.",
        conditions=[
            "adjusted income for the year > $30,000 and <= $65,000",
            "at the beginning of the month, eligible individual in respect of only 2 qualified dependants",
        ],
        quote="(ii) only two qualified dependants, 13.5% of the person’s adjusted income for the year in excess of $30,000,",
        formula=rate("135/1000", excess(var("adj"), lit(30000))),
        amounts=[
            ("tier1_threshold_dollars", 30000, 1),
            ("tier2_threshold_dollars", 65000, 1),
            ("tier1_rate_2children", 135, 1000),
        ],
        def_links=["ITA-122.6-AI", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-Q-MID-3", "122.61(1)", "122.61", "definition", "the Act",
        "Component Q subparagraph (b)(iii) of subsection 122.61(1): if adjusted income is greater than $30,000 and less than or equal to $65,000 and the person is an eligible individual for only 3 qualified dependants, Q is 19% of adjusted income in excess of $30,000.",
        conditions=[
            "adjusted income for the year > $30,000 and <= $65,000",
            "at the beginning of the month, eligible individual in respect of only 3 qualified dependants",
        ],
        quote="(iii) only three qualified dependants, 19% of the person’s adjusted income for the year in excess of $30,000,",
        formula=rate("19/100", excess(var("adj"), lit(30000))),
        amounts=[
            ("tier1_threshold_dollars", 30000, 1),
            ("tier2_threshold_dollars", 65000, 1),
            ("tier1_rate_3children", 19, 100),
        ],
        def_links=["ITA-122.6-AI", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-Q-MID-4", "122.61(1)", "122.61", "definition", "the Act",
        "Component Q subparagraph (b)(iv) of subsection 122.61(1): if adjusted income is greater than $30,000 and less than or equal to $65,000 and the person is an eligible individual for more than 3 qualified dependants, Q is 23% of adjusted income in excess of $30,000.",
        conditions=[
            "adjusted income for the year > $30,000 and <= $65,000",
            "at the beginning of the month, eligible individual in respect of more than 3 qualified dependants",
        ],
        quote="(iv) more than three qualified dependants, 23% of the person’s adjusted income for the year in excess of $30,000,",
        formula=rate("23/100", excess(var("adj"), lit(30000))),
        amounts=[
            ("tier1_threshold_dollars", 30000, 1),
            ("tier2_threshold_dollars", 65000, 1),
            ("tier1_rate_4plus", 23, 100),
        ],
        def_links=["ITA-122.6-AI", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-Q-HIGH-1", "122.61(1)", "122.61", "definition", "the Act",
        "Component Q subparagraph (c)(i) of subsection 122.61(1): if adjusted income is greater than $65,000 and the person is an eligible individual for only 1 qualified dependant, Q is $2,450 plus 3.2% of adjusted income in excess of $65,000.",
        conditions=[
            "adjusted income for the year > $65,000",
            "at the beginning of the month, eligible individual in respect of only 1 qualified dependant",
        ],
        quote="(i) only one qualified dependant, the total of $2,450 and 3.2% of the person’s adjusted income for the year in excess of $65,000,",
        formula=add(lit(2450), rate("32/1000", excess(var("adj"), lit(65000)))),
        amounts=[
            ("tier2_base_1child_dollars", 2450, 1),
            ("tier2_threshold_dollars", 65000, 1),
            ("tier2_rate_1child", 32, 1000),
        ],
        def_links=["ITA-122.6-AI", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-Q-HIGH-2", "122.61(1)", "122.61", "definition", "the Act",
        "Component Q subparagraph (c)(ii) of subsection 122.61(1): if adjusted income is greater than $65,000 and the person is an eligible individual for only 2 qualified dependants, Q is $4,725 plus 5.7% of adjusted income in excess of $65,000.",
        conditions=[
            "adjusted income for the year > $65,000",
            "at the beginning of the month, eligible individual in respect of only 2 qualified dependants",
        ],
        quote="(ii) only two qualified dependants, the total of $4,725 and 5.7% of the person’s adjusted income for the year in excess of $65,000,",
        formula=add(lit(4725), rate("57/1000", excess(var("adj"), lit(65000)))),
        amounts=[
            ("tier2_base_2children_dollars", 4725, 1),
            ("tier2_threshold_dollars", 65000, 1),
            ("tier2_rate_2children", 57, 1000),
        ],
        def_links=["ITA-122.6-AI", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-Q-HIGH-3", "122.61(1)", "122.61", "definition", "the Act",
        "Component Q subparagraph (c)(iii) of subsection 122.61(1): if adjusted income is greater than $65,000 and the person is an eligible individual for only 3 qualified dependants, Q is $6,650 plus 8% of adjusted income in excess of $65,000.",
        conditions=[
            "adjusted income for the year > $65,000",
            "at the beginning of the month, eligible individual in respect of only 3 qualified dependants",
        ],
        quote="(iii) only three qualified dependants, the total of $6,650 and 8% of the person’s adjusted income for the year in excess of $65,000,",
        formula=add(lit(6650), rate("8/100", excess(var("adj"), lit(65000)))),
        amounts=[
            ("tier2_base_3children_dollars", 6650, 1),
            ("tier2_threshold_dollars", 65000, 1),
            ("tier2_rate_3children", 8, 100),
        ],
        def_links=["ITA-122.6-AI", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-Q-HIGH-4", "122.61(1)", "122.61", "definition", "the Act",
        "Component Q subparagraph (c)(iv) of subsection 122.61(1): if adjusted income is greater than $65,000 and the person is an eligible individual for more than 3 qualified dependants, Q is $8,050 plus 9.5% of adjusted income in excess of $65,000.",
        conditions=[
            "adjusted income for the year > $65,000",
            "at the beginning of the month, eligible individual in respect of more than 3 qualified dependants",
        ],
        quote="(iv) more than three qualified dependants, the total of $8,050 and 9.5% of the person’s adjusted income for the year in excess of $65,000,",
        formula=add(lit(8050), rate("95/1000", excess(var("adj"), lit(65000)))),
        amounts=[
            ("tier2_base_4plus_dollars", 8050, 1),
            ("tier2_threshold_dollars", 65000, 1),
            ("tier2_rate_4plus", 95, 1000),
        ],
        def_links=["ITA-122.6-AI", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-M", "122.61(1)", "122.61", "definition", "the Act",
        "Component M of subsection 122.61(1) (Child Disability Benefit annual entitlement): M = N − O. Encoded as printed bare subtraction matching s. 122.61(1) verbatim; ITA s. 257 (linked as ITA-257) deems any negative result of this algebraic formula to be nil before summing with A in (A + M) / 12 (preventing a phased-out CDB from clawing back base CCB).",
        conditions=[
            "valN is the annual maximum Child Disability Benefit under description N",
            "valO is the applicable Child Disability Benefit phase-out under description O",
            "any negative result is deemed nil by ITA s. 257 (ITA-257) before summing into (A + M) / 12",
        ],
        quote="M is the amount determined by the formula N – O",
        formula=sub(var("valN"), var("valO")),
        def_links=["ITA-122.61-1-N", "ITA-122.61-1-O-LOW", "ITA-122.61-1-O-1", "ITA-122.61-1-O-2", "ITA-257"],
    ),
    rule(
        "ITA-122.61-1-N", "122.61(1)", "122.61", "definition", "the Act",
        "Component N of subsection 122.61(1): $2,730 (base amount before s. 122.61(5) indexation) multiplied by the number of qualified dependants in respect of whom both (a) an amount may be deducted under s. 118.3 (disability tax credit) for the taxation year that includes the month, and (b) the person is an eligible individual at the beginning of the month. Section 118.3 is outside this block.",
        conditions=[
            "nDisabled is the number of qualified dependants for whom (a) an amount may be deducted under s. 118.3 for the taxation year including the month and (b) the person is an eligible individual at the beginning of the month",
        ],
        quote="N is the product obtained by multiplying $2,730 by the number of qualified dependants in respect of whom both (a) an amount may be deducted under section 118.3 for the taxation year that includes the month, and (b) the person is an eligible individual at the beginning of the month,",
        formula=mul(lit(2730), var("nDisabled")),
        amounts=[("cdb_base_dollars", 2730, 1)],
        def_links=["ITA-122.6-QD", "ITA-122.6-EI", "ITA-122.62-9", "ITA-122.62-10", "ITA-122.62-12"],
    ),
    rule(
        "ITA-122.61-1-O-LOW", "122.61(1)", "122.61", "definition", "the Act",
        "Component O paragraph (a) of subsection 122.61(1): if the person's adjusted income for the base taxation year is less than or equal to $65,000 (base threshold before s. 122.61(5) indexation), O is nil ($0).",
        conditions=[
            "adjusted income for the year <= $65,000",
        ],
        quote="and O is (a) if the person’s adjusted income for the year is less than or equal to $65,000, nil,",
        formula=lit(0),
        amounts=[("cdb_threshold_dollars", 65000, 1)],
        def_links=["ITA-122.6-AI", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-O-1", "122.61(1)", "122.61", "definition", "the Act",
        "Component O subparagraph (b)(i) of subsection 122.61(1): if adjusted income exceeds $65,000 and the person is an eligible individual for only 1 disabled qualified dependant described in N, O is 3.2% of adjusted income in excess of $65,000.",
        conditions=[
            "adjusted income for the year > $65,000",
            "eligible individual in respect of only 1 qualified dependant described in N",
        ],
        quote="(i) where the person is an eligible individual in respect of only one qualified dependant described in N, 3.2% of the person’s adjusted income for the year in excess of $65,000,",
        formula=rate("32/1000", excess(var("adj"), lit(65000))),
        amounts=[("cdb_threshold_dollars", 65000, 1), ("cdb_rate_1child", 32, 1000)],
        def_links=["ITA-122.6-AI", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.61-1-N", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1-O-2", "122.61(1)", "122.61", "definition", "the Act",
        "Component O subparagraph (b)(ii) of subsection 122.61(1): if adjusted income exceeds $65,000 and the person is an eligible individual for 2 or more disabled qualified dependants described in N, O is 5.7% of adjusted income in excess of $65,000.",
        conditions=[
            "adjusted income for the year > $65,000",
            "eligible individual in respect of two or more qualified dependants described in N",
        ],
        quote="(ii) where the person is an eligible individual in respect of two or more qualified dependants described in N, 5.7% of the person’s adjusted income for the year in excess of $65,000.",
        formula=rate("57/1000", excess(var("adj"), lit(65000))),
        amounts=[("cdb_threshold_dollars", 65000, 1), ("cdb_rate_2plus", 57, 1000)],
        def_links=["ITA-122.6-AI", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.61-1-N", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),

    # =====================================================================
    # Section 122.61(1.01) to (7): COVID supplements, shared custody,
    # lump-sum threshold, residence/bankruptcy, protection, indexation, rounding
    # =====================================================================
    rule(
        "ITA-122.61-1.01", "122.61(1.01)", "122.61", "definition", "the Act",
        "COVID-19 May 2020 additional amount: if the month in s. 122.61(1) is May 2020, each dollar amount in paragraphs (a) and (b) of E (as adjusted under s. 122.61(5)) is deemed for that month to be equal to that adjusted amount plus $3,600 (producing +$300 for May 2020 after division by 12). For greater certainty, s. 122.61(5) annual indexation does not take this $3,600 addition into account.",
        conditions=[
            "month referred to in s. 122.61(1) is May 2020",
            "adjE carries the s. 122.61(5)-adjusted dollar amount in E(a) or E(b)",
        ],
        overrides=[
            edge("deeming", "paragraphs (a) and (b) of description E in s. 122.61(1) for May 2020",
                 "is deemed, for that month, to be equal to that amount (as adjusted under subsection (5)) plus an additional amount of $3,600",
                 "adds $3,600 annual ($300 monthly) to E(a) and E(b) for May 2020"),
            edge("exception", "122.61(1)",
                 "each amount expressed in dollars referred to in paragraphs (a) and (b) of the description of E in subsection (1) is deemed, for that month, to be equal to that amount (as adjusted under subsection (5)) plus an additional amount of $3,600",
                 "replaces the E(a) and E(b) base amounts in s. 122.61(1) for May 2020"),
            edge("forGreaterCertainty", "122.61(5)",
                 "For greater certainty, the adjustment in subsection (5) shall not take into account this additional amount.",
                 "excludes the one-time $3,600 May 2020 addition from subsequent CPI indexation"),
        ],
        quote="If the month referred to in subsection (1) is May 2020, each amount expressed in dollars referred to in paragraphs (a) and (b) of the description of E in subsection (1) is deemed, for that month, to be equal to that amount (as adjusted under subsection (5)) plus an additional amount of $3,600. For greater certainty, the adjustment in subsection (5) shall not take into account this additional amount.",
        formula=add(var("adjE"), lit(3600)),
        amounts=[("may_2020_annual_add_dollars", 3600, 1)],
        def_links=["ITA-122.61-1-E", "ITA-122.61-5"],
    ),
    rule(
        "ITA-122.61-1.1", "122.61(1.1)", "122.61", "definition", "the Act",
        "Shared-custody parent monthly CCB overpayment: notwithstanding s. 122.61(1), if an eligible individual is a shared-custody parent in respect of one or more qualified dependants at the beginning of a month, the monthly overpayment deemed by s. 122.61(1) is 1/2 × (A + B), where A is the s. 122.61(1) formula without this subsection and B is the s. 122.61(1) formula without this subsection and without subpara. (b)(ii) of 'eligible individual' in s. 122.6.",
        conditions=[
            "eligible individual is a shared-custody parent in respect of one or more qualified dependants at the beginning of the month",
            "fA is the amount determined by the formula in s. 122.61(1) calculated without reference to s. 122.61(1.1)",
            "fB is the amount determined by the formula in s. 122.61(1) calculated without reference to s. 122.61(1.1) and s. 122.6 'eligible individual' subpara. (b)(ii)",
        ],
        overrides=[
            edge("notwithstanding", "122.61(1)", "Notwithstanding subsection (1)",
                 "replaces the s. 122.61(1) monthly overpayment with 100% of the non-shared-custody benefit plus 50% of the shared-custody increment"),
            edge("exception", "122.6",
                 "calculated without reference to this subsection and subparagraph (b)(ii) of the definition eligible individual in section 122.6",
                 "displaces subpara. (b)(ii) of 'eligible individual' in s. 122.6 when computing component B"),
        ],
        quote="Notwithstanding subsection (1), if an eligible individual is a shared-custody parent in respect of one or more qualified dependants at the beginning of a month, the overpayment deemed by subsection (1) to have arisen during the month is equal to the amount determined by the formula",
        formula=rate("1/2", add(var("fA"), var("fB"))),
        amounts=[("shared_custody_factor", 1, 2)],
        def_links=["ITA-122.6-EI", "ITA-122.6-SCP", "ITA-122.6-QD", "ITA-122.61-1"],
    ),
    rule(
        "ITA-122.61-1.2-LOW", "122.61(1.2)", "122.61", "definition", "the Act",
        "COVID-19 2021 Young Child Supplement (adjusted income <= $120,000 branch): if the Minister determines before 2024 that a positive overpayment (> nil) is deemed under s. 122.61(1) (ignoring s. 122.61(2) lump-sum consolidation) for Jan, Apr, Jul, or Oct 2021, deems an additional overpayment per qualified dependant under age 6 equal to custodyFactor × $300 (custodyFactor = 0.5 for a shared-custody parent, 1 otherwise), when adjusted income for 2019 (Jan/Apr 2021) or 2020 (Jul/Oct 2021) is <= $120,000. For other months, B is nil.",
        conditions=[
            "Minister determines before 2024 that a positive (> nil) overpayment arises under s. 122.61(1) (without reference to s. 122.61(2)) for the month",
            "qualified dependant has not reached age 6 at the beginning of the month and person was an eligible individual for that dependant",
            "month is January 2021 or April 2021 with 2019 adjusted income <= $120,000, OR July 2021 or October 2021 with 2020 adjusted income <= $120,000",
            "custodyFactor is 0.5 if shared-custody parent in respect of the dependant, 1 otherwise",
        ],
        overrides=[
            edge("deeming", "COVID-19 2021 young child supplement overpayment on account of Part I liability",
                 "an overpayment on account of the person’s liability under this Part for the year is deemed to have arisen during the month",
                 "deems an additional 2021 quarterly payment per child under age 6"),
            edge("forGreaterCertainty", "positive overpayment threshold under s. 122.61(1)",
                 "(for greater certainty, in an amount greater than nil)",
                 "clarifies that a nil deemed overpayment does not trigger the 2021 young child supplement"),
            edge("exception", "122.61(2)",
                 "if this section were read without reference to subsection (2)",
                 "ignores s. 122.61(2) small-payment consolidation when checking whether an overpayment arose in the month"),
        ],
        quote="If the Minister determines before 2024 that an overpayment (for greater certainty, in an amount greater than nil) on account of a person’s liability under this Part for a taxation year is deemed to have arisen during a month under subsection (1), or would be so deemed if this section were read without reference to subsection (2), then an overpayment on account of the person’s liability under this Part for the year is deemed to have arisen during the month",
        formula=mul(var("custodyFactor"), lit(300)),
        amounts=[
            ("ycs_shared_custody_factor", 1, 2),
            ("ycs_full_custody_factor", 1, 1),
            ("ycs_income_threshold_dollars", 120000, 1),
            ("ycs_low_income_amount_dollars", 300, 1),
            ("ycs_under6_age_years", 6, 1),
        ],
        def_links=["ITA-122.6-QD", "ITA-122.6-EI", "ITA-122.6-SCP", "ITA-122.6-AI", "ITA-122.61-1", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-1.2-HIGH", "122.61(1.2)", "122.61", "definition", "the Act",
        "COVID-19 2021 Young Child Supplement (adjusted income > $120,000 branch): under the same pre-2024 positive-overpayment condition as ITA-122.61-1.2-LOW, deems an additional overpayment per qualified dependant under age 6 equal to custodyFactor × $150 (custodyFactor = 0.5 for a shared-custody parent, 1 otherwise), when adjusted income for 2019 (Jan/Apr 2021) or 2020 (Jul/Oct 2021) exceeds $120,000. For months other than Jan, Apr, Jul, or Oct 2021, B is nil.",
        conditions=[
            "Minister determines before 2024 that a positive (> nil) overpayment arises under s. 122.61(1) (without reference to s. 122.61(2)) for the month",
            "qualified dependant has not reached age 6 at the beginning of the month and person was an eligible individual for that dependant",
            "month is January 2021 or April 2021 with 2019 adjusted income > $120,000, OR July 2021 or October 2021 with 2020 adjusted income > $120,000",
            "custodyFactor is 0.5 if shared-custody parent in respect of the dependant, 1 otherwise",
        ],
        overrides=[
            edge("deeming", "COVID-19 2021 young child supplement overpayment on account of Part I liability (high-income tier)",
                 "an overpayment on account of the person’s liability under this Part for the year is deemed to have arisen during the month",
                 "deems an additional 2021 quarterly payment per child under age 6 at the $150 tier"),
            edge("forGreaterCertainty", "positive overpayment threshold under s. 122.61(1)",
                 "(for greater certainty, in an amount greater than nil)",
                 "clarifies that a nil deemed overpayment does not trigger the 2021 young child supplement"),
            edge("exception", "122.61(2)",
                 "if this section were read without reference to subsection (2)",
                 "ignores s. 122.61(2) small-payment consolidation when checking eligibility"),
        ],
        quote="(ii) $150 in any other case, and (c) in any other case, nil.",
        formula=mul(var("custodyFactor"), lit(150)),
        amounts=[
            ("ycs_shared_custody_factor", 1, 2),
            ("ycs_full_custody_factor", 1, 1),
            ("ycs_income_threshold_dollars", 120000, 1),
            ("ycs_high_income_amount_dollars", 150, 1),
            ("ycs_under6_age_years", 6, 1),
        ],
        def_links=["ITA-122.6-QD", "ITA-122.6-EI", "ITA-122.6-SCP", "ITA-122.6-AI", "ITA-122.61-1", "ITA-122.61-3", "ITA-122.61-3.1", "ITA-122.62-5B", "ITA-122.62-6B"],
    ),
    rule(
        "ITA-122.61-2", "122.61(2)", "122.61", "definition", "the Act",
        "Small-payment lump-sum consolidation: notwithstanding s. 122.61(1), if a particular month is the first month in which a deemed overpayment under s. 122.61(1) for the base taxation year is less than $20 (or such other prescribed amount), any such overpayment reasonably expected at the end of that month to arise in another month for the same base taxation year is deemed to arise during the particular month and not during the other month. Carried in prose because summing over a variable number of remaining months has no Expr operator; prescribed alternative threshold in the Regulations is outside this block.",
        conditions=[
            "particular month is the first month in which an overpayment < $20 (or prescribed amount) is deemed under s. 122.61(1) for that base taxation year",
            "another overpayment is reasonably expected at the end of that month to arise during another month for the same base taxation year",
        ],
        overrides=[
            edge("notwithstanding", "122.61(1)", "Notwithstanding subsection (1)",
                 "consolidates small monthly CCB payments (< $20/month) into a single lump sum in the first month"),
            edge("deeming", "consolidated small monthly CCB overpayments arising in the first month only",
                 "is deemed to arise under that subsection during the particular month and not during the other month",
                 "shifts all remaining expected months' payments for the base year into the first month"),
        ],
        quote="Notwithstanding subsection (1), if a particular month is the first month during which an overpayment that is less than $20 (or such other amount as is prescribed) is deemed under that subsection to have arisen on account of a person’s liability under this Part for the base taxation year in relation to the particular month, any such overpayment that would, but for this subsection, reasonably be expected at the end of the particular month to arise during another month in relation to which the year is the base taxation year is deemed to arise under that subsection during the particular month and not during the other month.",
        amounts=[("small_payment_threshold_dollars", 20, 1)],
        def_links=["ITA-122.6-BTY", "ITA-122.61-1"],
    ),
    rule(
        "ITA-122.61-3", "122.61(3)", "122.61", "definition", "the Act",
        "Non-residents and part-year residents: for the purposes of s. 122.61, if a person was non-resident at any time in a taxation year, the person's income for the year is, for greater certainty, deemed to be the amount that would have been their income for the year had they been resident in Canada throughout the year (world income).",
        conditions=[
            "person was non-resident in Canada at any time in the taxation year",
        ],
        overrides=[
            edge("forGreaterCertainty", "world-income computation for non-residents and part-year residents under s. 122.61",
                 "is, for greater certainty, deemed to be the amount that would have been the person’s income for the year had the person been resident in Canada throughout the year",
                 "confirms world-income basis for non-resident and part-year resident years"),
            edge("deeming", "income for the taxation year of a non-resident or part-year resident under s. 122.61",
                 "deemed to be the amount that would have been the person’s income for the year had the person been resident in Canada throughout the year",
                 "deems hypothetical full-year Canadian-resident income for s. 122.61"),
        ],
        quote="For the purposes of this section, if a person was non-resident at any time in a taxation year, the person’s income for the year is, for greater certainty, deemed to be the amount that would have been the person’s income for the year had the person been resident in Canada throughout the year.",
    ),
    rule(
        "ITA-122.61-3.1", "122.61(3.1)", "122.61", "definition", "the Act",
        "Effect of bankruptcy: for the purposes of Subdivision a.1, where an individual becomes bankrupt in a taxation year, (a) the individual's income for the year includes their income for the pre-bankruptcy taxation year beginning January 1 of that calendar year, and (b) the total s. 63 child-care expense deductions for the year includes the s. 63 amount deducted for that pre-bankruptcy taxation year (para. (c) repealed). Section 63 and s. 128 bankruptcy rules are outside this block.",
        conditions=[
            "individual becomes bankrupt in a taxation year",
            "(a) includes income for the taxation year beginning January 1 of the calendar year of bankruptcy",
            "(b) includes s. 63 child-care deductions for the taxation year beginning January 1 of the calendar year of bankruptcy",
        ],
        quote="For the purposes of this Subdivision, where in a taxation year an individual becomes bankrupt, (a) the individual’s income for the year shall include the individual’s income for the taxation year that begins on January 1 of the calendar year that includes the date of bankruptcy;",
    ),
    rule(
        "ITA-122.61-4", "122.61(4)", "122.61", "prohibition", "any creditor, person, or the Crown",
        "Protection of CCB refunds: a refund of an amount deemed by s. 122.61 to be an overpayment (a) is not subject to bankruptcy or insolvency law, (b) cannot be assigned, charged, attached, or given as security, (c) does not qualify as a refund of tax under the Tax Rebate Discounting Act, (d) cannot be retained by deduction or set-off under the Financial Administration Act, and (e) is not garnishable moneys under the Family Orders and Agreements Enforcement Assistance Act. The four external statutes are outside this block.",
        conditions=[
            "applies to any refund of an amount deemed by s. 122.61 to be an overpayment on account of Part I liability",
        ],
        overrides=[
            edge("exception", "any law relating to bankruptcy or insolvency",
                 "shall not be subject to the operation of any law relating to bankruptcy or insolvency",
                 "displaces bankruptcy and insolvency laws for CCB refunds"),
            edge("exception", "Tax Rebate Discounting Act",
                 "does not qualify as a refund of tax for the purposes of the Tax Rebate Discounting Act",
                 "excludes CCB refunds from tax-rebate discounting"),
            edge("exception", "Financial Administration Act",
                 "cannot be retained by way of deduction or set-off under the Financial Administration Act",
                 "bars federal Crown set-off under the FAA against CCB refunds"),
            edge("exception", "Family Orders and Agreements Enforcement Assistance Act",
                 "is not garnishable moneys for the purposes of the Family Orders and Agreements Enforcement Assistance Act",
                 "exempts CCB refunds from garnishment under the FOAEAA"),
        ],
        quote="A refund of an amount deemed by this section to be an overpayment on account of a person’s liability under this Part for a taxation year (a) shall not be subject to the operation of any law relating to bankruptcy or insolvency; (b) cannot be assigned, charged, attached or given as security;",
        def_links=["ITA-122.61-1", "ITA-122.61-1.1", "ITA-122.61-1.2-LOW", "ITA-122.61-1.2-HIGH"],
    ),
    rule(
        "ITA-122.61-5", "122.61(5)", "122.61", "definition", "the Act",
        "Annual CPI indexation: for any base taxation year after 2016, each dollar amount in s. 122.61(1) is adjusted to the prior year's unrounded amount (ignoring s. 122.61(7) rounding) plus that amount multiplied by the prescribed/rounded-to-nearest-0.001 factor (A/B) − 1 (floored at zero by ITA s. 257; where A is the s. 117.1(4) CPI for the 12 months ended September 30 of the base taxation year and B is the CPI for the preceding 12-month period). In the typed formula, cpiFactor carries the precomputed prescribed/rounded (A/B) − 1 factor because Expr has no division-by-variable or rounding operator. Section 117.1(4) and prescribed adjustments are outside this block.",
        conditions=[
            "base taxation year in relation to the particular month is after 2016",
            "priorAmt is the amount that would, but for s. 122.61(7), be the relevant amount used under s. 122.61(1) for the month one year earlier",
            "cpiFactor is (A/B) − 1 adjusted as prescribed and rounded to the nearest one-thousandth (halfway rounded up; floored at zero by ITA s. 257)",
        ],
        overrides=[
            edge("exception", "122.61(1)",
                 "Each amount expressed in dollars in subsection (1) shall be adjusted so that, where the base taxation year in relation to a particular month is after 2016, the amount to be used under that subsection for the month is the total of",
                 "replaces the printed base dollar amounts in s. 122.61(1) with annually CPI-indexed amounts after 2016"),
            edge("exception", "122.61(7)",
                 "the amount that would, but for subsection (7), be the relevant amount used under subsection (1) for the month that is one year before the particular month",
                 "bases each year's indexation on the prior unrounded amount rather than the s. 122.61(7)-rounded amount"),
        ],
        quote="Each amount expressed in dollars in subsection (1) shall be adjusted so that, where the base taxation year in relation to a particular month is after 2016, the amount to be used under that subsection for the month is the total of",
        formula=add(var("priorAmt"), mul(var("priorAmt"), var("cpiFactor"))),
        amounts=[("cpi_period_months", 12, 1), ("cpi_factor_rounding_unit", 1, 1000)],
        def_links=["ITA-122.6-BTY", "ITA-122.61-1", "ITA-257"],
    ),
    rule(
        "ITA-122.61-6", "122.61(6)", "122.61", "definition", "the Act",
        "Historical additions to the pre-2016 NCB supplement (July 2005 and July 2006): replaces each amount referred to in description F in s. 122.61(1) with $185 plus the amount otherwise determined under s. 122.61(5) for (a) July 2005 to June 2006, and (b) July 2006 to June 2007 (applying s. 122.61(5) to the para. (a) amount). Note: description F was removed from s. 122.61(1) by the 2016 CCB replacement, so this subsection is an unrepealed historical relic in the consolidation.",
        conditions=[
            "(a) months after June 2005 and before July 2006: $185 plus the s. 122.61(5) amount",
            "(b) months after June 2006 and before July 2007: $185 plus s. 122.61(5) applied to the para. (a) amount",
        ],
        overrides=[
            edge("exception", "122.61(5)",
                 "is to be replaced with the amount that is the total of $185 and the amount otherwise determined under subsection (5) for those months",
                 "replaces the s. 122.61(5) indexed amount for historical NCB description F in July 2005–June 2007"),
        ],
        quote="Each amount referred to in the description of F in subsection (1) that is to be used for the purpose of determining the amount deemed to be an overpayment arising during months that are (a) after June 2005 and before July 2006, is to be replaced with the amount that is the total of $185 and the amount otherwise determined under subsection (5) for those months;",
        formula=add(lit(185), var("priorAmt")),
        amounts=[("ncb_2005_2006_add_dollars", 185, 1)],
        def_links=["ITA-122.61-1", "ITA-122.61-5"],
    ),
    rule(
        "ITA-122.61-6.1", "122.61(6.1)", "122.61", "definition", "the Act",
        "Historical provincial-agreement CPI factor (July 2001 to June 2002): notwithstanding s. 122.61(5), for any s. 122.63 provincial agreement regarding overpayments arising after June 2001 and before July 2002, the subpara. (5)(b)(ii) adjustment factor for a para. (6)(b) month is deemed to be 0.012 (12/1000). Note: following later amendments to s. 122.61(6), paragraph (6)(b) now designates July 2006–June 2007, creating a residual historical cross-reference mismatch.",
        conditions=[
            "applies for purposes of a s. 122.63 provincial agreement",
            "relates to overpayments deemed to arise during months after June 2001 and before July 2002",
            "applies to the subparagraph (5)(b)(ii) factor for a month referred to in paragraph 122.61(6)(b)",
        ],
        overrides=[
            edge("notwithstanding", "122.61(5)", "Notwithstanding subsection (5)",
                 "replaces the s. 122.61(5)(b)(ii) CPI factor with fixed 0.012 for July 2001–June 2002 provincial agreements"),
            edge("deeming", "subparagraph 122.61(5)(b)(ii) adjustment factor for July 2001–June 2002 provincial agreements",
                 "is deemed to be 0.012",
                 "fixes the adjustment factor at 0.012"),
        ],
        quote="Notwithstanding subsection (5), for the purposes of any agreement referred to in section 122.63 with respect to overpayments deemed to arise during months that are after June 2001 and before July 2002, the amount determined under subparagraph (5)(b)(ii) for a month referred to in paragraph (6)(b) is deemed to be 0.012.",
        formula=lit("12/1000"),
        amounts=[("prov_agreement_2001_factor", 12, 1000)],
        def_links=["ITA-122.61-5", "ITA-122.61-6"],
    ),
    rule(
        "ITA-122.61-7", "122.61(7)", "122.61", "definition", "the Act",
        "Dollar rounding of indexed amounts: if an amount referred to in s. 122.61(1), when adjusted under s. 122.61(5), is not a multiple of $1, it shall be rounded to the nearest multiple of $1, with equidistant (halfway) values rounded to the higher multiple. Carried in prose because Expr has no nearest-dollar rounding operator.",
        conditions=[
            "an amount referred to in s. 122.61(1), after adjustment under s. 122.61(5), is not a multiple of $1",
        ],
        overrides=[
            edge("exception", "122.61(5)",
                 "it shall be rounded to the nearest multiple of one dollar or, where it is equidistant from 2 such consecutive multiples, to the higher thereof",
                 "rounds s. 122.61(5) adjusted amounts to the nearest dollar (halfway up) when applied under s. 122.61(1)"),
        ],
        quote="If an amount referred to in subsection (1), when adjusted as provided in subsection (5), is not a multiple of one dollar, it shall be rounded to the nearest multiple of one dollar or, where it is equidistant from 2 such consecutive multiples, to the higher thereof.",
        amounts=[("rounding_unit_dollars", 1, 1)],
        def_links=["ITA-122.61-1", "ITA-122.61-5"],
    ),

    # =====================================================================
    # Section 122.62: Notice gate, extensions, marital events, death of child
    # =====================================================================
    rule(
        "ITA-122.62-1", "122.62(1)", "122.62", "applicationGate", "the Act",
        "11-month notice gate for eligible-individual status: for the purposes of Subdivision a.1, a person may be considered an eligible individual in respect of a qualified dependant at the beginning of a month only if the person has, no later than 11 months after the end of the month, filed with the Minister a notice in prescribed form containing prescribed information. Prescribed form and information are outside this block.",
        conditions=[
            "person has filed with the Minister a notice in prescribed form containing prescribed information",
            "notice is filed no later than 11 months after the end of the month",
        ],
        overrides=[
            edge("subjectTo", "122.6",
                 "a person may be considered to be an eligible individual in respect of a particular qualified dependant at the beginning of a month only if",
                 "gates s. 122.6 eligible-individual status on timely filing of the prescribed notice"),
        ],
        quote="For the purposes of this Subdivision, a person may be considered to be an eligible individual in respect of a particular qualified dependant at the beginning of a month only if the person has, no later than 11 months after the end of the month, filed with the Minister a notice in prescribed form containing prescribed information.",
        amounts=[("notice_deadline_months", 11, 1)],
        def_links=["ITA-122.6-EI", "ITA-122.6-QD"],
    ),
    rule(
        "ITA-122.62-2", "122.62(2)", "122.62", "power", "the Minister",
        "Ministerial extension of notice deadline: the Minister may, on or before the day that is 10 years after the beginning of the month referred to in s. 122.62(1), extend the time for filing a notice under s. 122.62(1).",
        conditions=[
            "extension is granted on or before the day that is 10 years after the beginning of the month referred to in s. 122.62(1)",
        ],
        overrides=[
            edge("exception", "122.62(1)",
                 "extend the time for filing a notice under that subsection",
                 "allows the Minister to relax the 11-month filing deadline in s. 122.62(1) up to 10 years"),
        ],
        quote="The Minister may, on or before the day that is 10 years after the beginning of the month referred to in subsection (1), extend the time for filing a notice under that subsection.",
        amounts=[("extension_limit_years", 10, 1)],
    ),
    rule(
        "ITA-122.62-3", "122.62(3)", "122.62", "exemption", "a person who is an eligible individual at the beginning of 1993",
        "1993 transitional grandfathering: where at the beginning of 1993 a person is an eligible individual in respect of a qualified dependant, s. 122.62(1) does not apply if that qualified dependant was an 'eligible child' of the individual for the 1992 taxation year under s. 122.2(2) subpara. (a)(i). Section 122.2(2) is outside this block.",
        conditions=[
            "at the beginning of 1993, person is an eligible individual in respect of the qualified dependant",
            "qualified dependant was an eligible child under s. 122.2(2) subpara. (a)(i) for the 1992 taxation year",
        ],
        overrides=[
            edge("exception", "122.62(1)", "subsection 122.62(1) does not apply to the person in respect of the qualified dependant",
                 "exempts grandfathered 1992 eligible-child claimants from the s. 122.62(1) notice gate"),
        ],
        quote="Where at the beginning of 1993 a person is an eligible individual in respect of a qualified dependant, subsection 122.62(1) does not apply to the person in respect of the qualified dependant if the qualified dependant was an eligible child (within the meaning assigned by subsection 122.2(2) because of subparagraph (a)(i) of the definition eligible child in that subsection) of the individual for the 1992 taxation year.",
        def_links=["ITA-122.6-EI", "ITA-122.6-QD"],
    ),
    rule(
        "ITA-122.62-4", "122.62(4)", "122.62", "duty", "a person who ceases to be an eligible individual",
        "Duty to notify cessation of eligibility: where during a particular month a person ceases to be an eligible individual in respect of a qualified dependant (otherwise than because the dependant attains age 18), the person shall notify the Minister before the end of the first month following that particular month.",
        conditions=[
            "during a particular month, the person ceases to be an eligible individual in respect of a particular qualified dependant",
            "cessation is not because of the qualified dependant attaining the age of 18 years",
        ],
        quote="Where during a particular month a person ceases to be an eligible individual in respect of a particular qualified dependant (otherwise than because of the qualified dependant attaining the age of 18 years), the person shall notify the Minister of that fact before the end of the first month following the particular month.",
        amounts=[("cessation_carveout_age_years", 18, 1)],
        def_links=["ITA-122.6-EI", "ITA-122.6-QD"],
    ),
    rule(
        "ITA-122.62-5A", "122.62(5)", "122.62", "duty", "an eligible individual",
        "Duty to notify death of cohabiting spouse or common-law partner: if the cohabiting spouse or common-law partner of an eligible individual in respect of a qualified dependant dies, the eligible individual shall notify the Minister in prescribed form before the end of the first calendar month beginning after that event. Prescribed form is outside this block.",
        conditions=[
            "the cohabiting spouse or common-law partner of an eligible individual in respect of a qualified dependant dies",
        ],
        quote="If the cohabiting spouse or common-law partner of an eligible individual in respect of a qualified dependant dies, (a) the eligible individual shall notify the Minister in prescribed form of that event before the end of the first calendar month that begins after that event;",
        def_links=["ITA-122.6-COHAB", "ITA-122.6-EI", "ITA-122.6-QD"],
    ),
    rule(
        "ITA-122.62-5B", "122.62(5)", "122.62", "definition", "the Act",
        "Deemed adjusted income after death of cohabiting spouse or common-law partner: subject to s. 122.62(8), for determining s. 122.61(1) or (1.2) overpayments arising in the first calendar month beginning after the spouse/partner's death and any subsequent month for that first month's base taxation year, the eligible individual's adjusted income is deemed equal to the eligible individual's own income for that year.",
        conditions=[
            "cohabiting spouse or common-law partner of an eligible individual in respect of a qualified dependant dies",
            "applies to the first calendar month beginning after the death and subsequent months for that first month's base taxation year",
        ],
        overrides=[
            edge("subjectTo", "122.62(8)", "subject to subsection (8)",
                 "yields to s. 122.62(8) if a later marital-status event occurs in the same calendar month"),
            edge("deeming", "adjusted income after death of cohabiting spouse or common-law partner",
                 "the eligible individual’s adjusted income for the year is deemed to be equal to the eligible individual’s income for the year",
                 "excludes the deceased spouse/partner's income from adjusted income starting the month after death"),
        ],
        quote="(b) subject to subsection (8), for the purpose of determining the amount deemed under subsection 122.61(1) or (1.2) to be an overpayment arising in that first month and any subsequent month on account of the eligible individual’s liability under this Part for the base taxation year in relation to that first month, the eligible individual’s adjusted income for the year is deemed to be equal to the eligible individual’s income for the year.",
        def_links=["ITA-122.6-COHAB", "ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.6-BTY", "ITA-122.6-AI", "ITA-122.61-1", "ITA-122.61-1.2-LOW", "ITA-122.61-1.2-HIGH"],
    ),
    rule(
        "ITA-122.62-6A", "122.62(6)", "122.62", "duty", "an eligible individual",
        "Duty to notify separation from cohabiting spouse or common-law partner: if a person ceases to be an eligible individual's cohabiting spouse or common-law partner, the eligible individual shall notify the Minister in prescribed form before the end of the first calendar month beginning after that event. Prescribed form is outside this block.",
        conditions=[
            "a person ceases to be an eligible individual's cohabiting spouse or common-law partner",
        ],
        quote="If a person ceases to be an eligible individual’s cohabiting spouse or common-law partner, (a) the eligible individual shall notify the Minister in prescribed form of that event before the end of the first calendar month that begins after that event;",
        def_links=["ITA-122.6-COHAB", "ITA-122.6-EI"],
    ),
    rule(
        "ITA-122.62-6B", "122.62(6)", "122.62", "definition", "the Act",
        "Deemed adjusted income after separation from cohabiting spouse or common-law partner: subject to s. 122.62(8), for determining s. 122.61(1) or (1.2) overpayments arising in the first calendar month beginning after separation and any subsequent month for that first month's base taxation year, the eligible individual's adjusted income is deemed equal to the eligible individual's own income for that year.",
        conditions=[
            "a person ceases to be an eligible individual's cohabiting spouse or common-law partner",
            "applies to the first calendar month beginning after separation and subsequent months for that first month's base taxation year",
        ],
        overrides=[
            edge("subjectTo", "122.62(8)", "subject to subsection (8)",
                 "yields to s. 122.62(8) if a later marital-status event occurs in the same calendar month"),
            edge("deeming", "adjusted income after separation from cohabiting spouse or common-law partner",
                 "the eligible individual’s adjusted income for the year is deemed to be equal to the eligible individual’s income for the year",
                 "excludes the former spouse/partner's income from adjusted income starting the month after separation"),
        ],
        quote="If a person ceases to be an eligible individual’s cohabiting spouse or common-law partner, (a) the eligible individual shall notify the Minister in prescribed form of that event before the end of the first calendar month that begins after that event; and (b) subject to subsection (8), for the purpose of determining the amount deemed under subsection 122.61(1) or (1.2) to be an overpayment arising in that first month and any subsequent month on account of the eligible individual’s liability under this Part for the base taxation year in relation to that first month, the eligible individual’s adjusted income for the year is deemed to be equal to the eligible individual’s income for the year.",
        def_links=["ITA-122.6-COHAB", "ITA-122.6-EI", "ITA-122.6-BTY", "ITA-122.6-AI", "ITA-122.61-1", "ITA-122.61-1.2-LOW", "ITA-122.61-1.2-HIGH"],
    ),
    rule(
        "ITA-122.62-7A", "122.62(7)", "122.62", "duty", "an eligible individual",
        "Duty to notify acquiring a new cohabiting spouse or common-law partner: if a taxpayer becomes the cohabiting spouse or common-law partner of an eligible individual, the eligible individual shall notify the Minister in prescribed form before the end of the first calendar month beginning after that event. Prescribed form is outside this block.",
        conditions=[
            "a taxpayer becomes the cohabiting spouse or common-law partner of an eligible individual",
        ],
        quote="If a taxpayer becomes the cohabiting spouse or common-law partner of an eligible individual, (a) the eligible individual shall notify the Minister in prescribed form of that event before the end of the first calendar month that begins after that event;",
        def_links=["ITA-122.6-COHAB", "ITA-122.6-EI"],
    ),
    rule(
        "ITA-122.62-7B", "122.62(7)", "122.62", "definition", "the Act",
        "Deemed cohabiting spouse/partner at end of base taxation year upon acquiring a new partner: subject to s. 122.62(8), for determining s. 122.61(1) or (1.2) overpayments arising in the first calendar month beginning after the event and any subsequent month for that first month's base taxation year, the taxpayer is deemed to have been the eligible individual's cohabiting spouse or common-law partner at the end of the base taxation year in relation to that month.",
        conditions=[
            "a taxpayer becomes the cohabiting spouse or common-law partner of an eligible individual",
            "applies to the first calendar month beginning after the event and subsequent months for that first month's base taxation year",
        ],
        overrides=[
            edge("subjectTo", "122.62(8)", "subject to subsection (8)",
                 "yields to s. 122.62(8) if a later marital-status event occurs in the same calendar month"),
            edge("deeming", "cohabiting spouse or common-law partner status at end of base taxation year",
                 "the taxpayer is deemed to have been the eligible individual’s cohabiting spouse or common-law partner at the end of the base taxation year in relation to that month",
                 "brings the new spouse/partner's base-year income into adjusted income starting the month after the event"),
        ],
        quote="(b) subject to subsection (8), for the purpose of determining the amount deemed under subsection 122.61(1) or (1.2) to be an overpayment arising in that first month and any subsequent month on account of the eligible individual’s liability under this Part for the base taxation year in relation to that first month, the taxpayer is deemed to have been the eligible individual’s cohabiting spouse or common-law partner at the end of the base taxation year in relation to that month.",
        def_links=["ITA-122.6-COHAB", "ITA-122.6-EI", "ITA-122.6-BTY", "ITA-122.61-1", "ITA-122.61-1.2-LOW", "ITA-122.61-1.2-HIGH"],
    ),
    rule(
        "ITA-122.62-8", "122.62(8)", "122.62", "applicationGate", "the Act",
        "Ordering of marital-status events in the same calendar month: if more than one event referred to in ss. 122.62(5) to (7) occurs in a calendar month, only the subsection relating to the last of those events to have occurred applies.",
        conditions=[
            "more than one event referred to in ss. 122.62(5), (6), and (7) occurs in the same calendar month",
        ],
        overrides=[
            edge("exception", "122.62(5)", "only the subsection relating to the last of those events to have occurred applies",
                 "displaces earlier marital-status events in the same calendar month"),
            edge("exception", "122.62(6)", "only the subsection relating to the last of those events to have occurred applies", ""),
            edge("exception", "122.62(7)", "only the subsection relating to the last of those events to have occurred applies", ""),
        ],
        quote="If more than one event referred to in subsections (5) to (7) occur in a calendar month, only the subsection relating to the last of those events to have occurred applies.",
    ),
    rule(
        "ITA-122.62-9", "122.62(9)", "122.62", "definition", "the Act",
        "Death of child — continued qualified-dependant status for 6 months: for the purposes of Subdivision a.1 (other than s. 122.62(4) cessation-notice duty), a person is deemed to be a qualified dependant at the beginning of a month if (a) the person died in any of the 6 preceding months, (b) the person's date of birth was not 18 years or more before the beginning of the month, and (c) the person was a qualified dependant immediately before death.",
        conditions=[
            "(a) person died in any of the 6 preceding months",
            "(b) person's date of birth was not 18 years or more prior to the beginning of the month",
            "(c) person was a qualified dependant immediately prior to their death",
        ],
        overrides=[
            edge("deeming", "qualified dependant status during the 6 months following a child's death",
                 "a person is deemed to be a qualified dependant at the beginning of a month",
                 "extends qualified-dependant status for up to 6 months after death while child would have been under 18"),
            edge("exception", "122.62(4)", "(other than subsection (4))",
                 "preserves the s. 122.62(4) duty to notify the Minister upon ceasing to be an eligible individual"),
        ],
        quote="For the purposes of this Subdivision (other than subsection (4)), a person is deemed to be a qualified dependant at the beginning of a month if (a) the person died in any of the six preceding months; (b) the person’s date of birth was not 18 years or more prior to the beginning of the month; and (c) the person was a qualified dependant immediately prior to their death.",
        amounts=[("death_continuation_months", 6, 1), ("death_continuation_age_limit_years", 18, 1)],
        def_links=["ITA-122.6-QD"],
    ),
    rule(
        "ITA-122.62-10", "122.62(10)", "122.62", "definition", "the Act",
        "Death of child — continued eligible-individual status: for the purposes of Subdivision a.1 (other than s. 122.62(4) cessation-notice duty), a person is deemed to be an eligible individual in respect of a qualified dependant at the beginning of a month if (a) that dependant is a qualified dependant because of s. 122.62(9), (b) the person was an eligible individual in respect of that dependant immediately before death, and (c) at the beginning of the month the person satisfies paras. (c) to (e) of 'eligible individual' in s. 122.6.",
        conditions=[
            "(a) qualified dependant is a qualified dependant at the beginning of that month because of s. 122.62(9)",
            "(b) person was an eligible individual in respect of the qualified dependant immediately before the dependant's death",
            "(c) at the beginning of the month, person satisfies paras. (c) to (e) of 'eligible individual' in s. 122.6",
        ],
        overrides=[
            edge("deeming", "eligible individual status during the 6 months following a child's death",
                 "a person is deemed to be an eligible individual in respect of a qualified dependant at the beginning of a month",
                 "maintains parent's eligible-individual status alongside s. 122.62(9)"),
            edge("exception", "122.62(4)", "(other than subsection (4))",
                 "preserves the s. 122.62(4) duty to notify the Minister upon the child's death"),
        ],
        quote="For the purposes of this Subdivision (other than subsection (4)), a person is deemed to be an eligible individual in respect of a qualified dependant at the beginning of a month if (a) that qualified dependant is a qualified dependant at the beginning of that month because of subsection (9);",
        def_links=["ITA-122.6-EI", "ITA-122.6-QD", "ITA-122.62-9"],
    ),
    rule(
        "ITA-122.62-11", "122.62(11)", "122.62", "definition", "the Act",
        "Death of child — deemed age for description E: for the purposes of paragraphs (a) and (b) of description E in s. 122.61(1) (under-6 vs 6–17 rate tiers), if a person is deemed to be a qualified dependant at the beginning of a month under s. 122.62(9), the person is deemed to be the age at the beginning of that month that they would have been had they not died.",
        conditions=[
            "person is deemed to be a qualified dependant at the beginning of a month because of s. 122.62(9)",
        ],
        overrides=[
            edge("deeming", "age of deceased child for paragraphs (a) and (b) of description E in s. 122.61(1)",
                 "the person is deemed to be the age at the beginning of that month that the person would have been at the beginning of that month had the person not died",
                 "determines whether a deceased child transitions from the under-6 ($6,400) to the 6–17 ($5,400) rate during the 6-month continuation period"),
        ],
        quote="For the purposes of paragraphs (a) and (b) of the description of E in subsection 122.61(1), if a person is deemed to be a qualified dependant at the beginning of a month because of subsection (9), the person is deemed to be the age at the beginning of that month that the person would have been at the beginning of that month had the person not died.",
        def_links=["ITA-122.6-QD", "ITA-122.61-1-E", "ITA-122.62-9"],
    ),
    rule(
        "ITA-122.62-12", "122.62(12)", "122.62", "definition", "the Act",
        "Death of child — disability tax credit continuation across calendar year boundary: for the purposes of paragraph (a) of description N in s. 122.61(1), if a person died on or after July 1 of a particular taxation year and an amount could have been deducted in respect of that person under s. 118.3 for that taxation year, an amount is deemed to be deductible under s. 118.3 in respect of that person for the immediately following taxation year. Section 118.3 is outside this block.",
        conditions=[
            "person died on or after July 1 of a particular taxation year",
            "an amount could have been deducted in respect of that person under s. 118.3 for that taxation year",
        ],
        overrides=[
            edge("deeming", "section 118.3 deductibility for the taxation year following a post-July-1 child death",
                 "an amount is deemed to be deductible under section 118.3 in respect of that person for the immediately following taxation year",
                 "ensures Child Disability Benefit continuation under s. 122.62(9) is not cut off on January 1"),
        ],
        quote="For the purposes of paragraph (a) of the description of N in subsection 122.61(1), if a person died on or after July 1 of a particular taxation year and an amount could have been deducted in respect of that person under section 118.3 for that taxation year, an amount is deemed to be deductible under section 118.3 in respect of that person for the immediately following taxation year.",
        def_links=["ITA-122.61-1-N"],
    ),

    # =====================================================================
    # Section 122.63: Provincial agreements (3 rules)
    # Note: s. 122.64 is repealed [2013, c. 40, s. 53].
    # =====================================================================
    rule(
        "ITA-122.63-1", "122.63(1)", "122.63", "power", "the Minister of Finance",
        "Provincial restructuring agreements: the Minister of Finance may enter into an agreement with a provincial government whereby the amounts determined under description E in s. 122.61(1) for persons resident in the province are replaced, for calculating s. 122.61(1) overpayments, by amounts determined under the agreement. Actual provincial agreement schedules live outside the statute book.",
        conditions=[
            "agreement is between the Minister of Finance and the government of a province",
            "applies to persons resident in the province for calculating overpayments deemed under s. 122.61(1)",
        ],
        overrides=[
            edge("exception", "122.61(1)",
                 "the amounts determined under the description of E in subsection 122.61(1) with respect to persons resident in the province shall, for the purpose of calculating overpayments deemed to arise under that subsection, be replaced by amounts determined in accordance with the agreement",
                 "replaces federal E amounts in s. 122.61(1) for residents of a participating province"),
        ],
        quote="The Minister of Finance may enter into an agreement with the government of a province whereby the amounts determined under the description of E in subsection 122.61(1) with respect to persons resident in the province shall, for the purpose of calculating overpayments deemed to arise under that subsection, be replaced by amounts determined in accordance with the agreement.",
        def_links=["ITA-122.61-1", "ITA-122.61-1-E"],
    ),
    rule(
        "ITA-122.63-2", "122.63(2)", "122.63", "duty", "the Minister of Finance",
        "Minimum 85% per-child floor for provincial agreements: amounts determined under description E for a base taxation year because of a s. 122.63(1) agreement must be based on the age or number of qualified dependants (or both) and must result in an amount per qualified dependant not less than 85% of the amount that would otherwise be determined under E. The typed formula computes the 85% minimum floor on fedE.",
        conditions=[
            "amounts determined under description E for a base taxation year because of a s. 122.63(1) agreement",
            "must be based on the age of qualified dependants, the number of qualified dependants, or both",
            "per-dependant amount must be not less than 85% of the federal E amount for that dependant",
        ],
        quote="The amounts determined under the description of E in subsection 122.61(1) for a base taxation year because of any agreement entered into with a province and referred to in subsection (1) shall be based on the age of qualified dependants of eligible individuals, or on the number of such qualified dependants, or both, and shall result in an amount in respect of a qualified dependant that is not less, in respect of that qualified dependant, than 85% of the amount that would otherwise be determined under that description in respect of that qualified dependant for that year.",
        formula=rate("85/100", var("fedE")),
        amounts=[("prov_agreement_min_share", 85, 100)],
        def_links=["ITA-122.6-BTY", "ITA-122.6-QD", "ITA-122.6-EI", "ITA-122.61-1-E"],
    ),
    rule(
        "ITA-122.63-3", "122.63(3)", "122.63", "duty", "the government of the province",
        "101% federal cost-cap reimbursement: any s. 122.63(1) agreement with a province must provide that where the agreement results in total s. 122.61(1) overpayments for persons subject to the agreement exceeding 101% of the total that would otherwise have been deemed under s. 122.61(1), the province shall reimburse the excess to the Government of Canada.",
        conditions=[
            "operation of a s. 122.63(1) agreement results in total s. 122.61(1) overpayments (provTotal) exceeding 101% of the otherwise-payable federal total (fedTotal)",
        ],
        quote="Any agreement entered into with a province and referred to in subsection (1) shall provide that, where the operation of the agreement results in a total of all amounts, each of which is an amount deemed under subsection 122.61(1) to be an overpayment on account of the liability under this Part for a taxation year of a person subject to the agreement, that exceeds 101% of the total of such overpayments that would have otherwise been deemed to have arisen under subsection 122.61(1), the excess shall be reimbursed by the government of the province to the Government of Canada.",
        formula=excess(var("provTotal"), rate("101/100", var("fedTotal"))),
        amounts=[("prov_reimbursement_cap_rate", 101, 100)],
        def_links=["ITA-122.61-1"],
    ),
]

# Load-bearing combination edges proved over the encoding by `edgeExists`.
COMBOS = [
    ("ITA-122.61-1.01", "122.61(1)", "exception"),
    ("ITA-122.61-1.01", "122.61(5)", "forGreaterCertainty"),
    ("ITA-122.61-1.1", "122.61(1)", "notwithstanding"),
    ("ITA-122.61-1.1", "122.6", "exception"),
    ("ITA-122.61-1.2-LOW", "122.61(2)", "exception"),
    ("ITA-122.61-1.2-HIGH", "122.61(2)", "exception"),
    ("ITA-122.61-2", "122.61(1)", "notwithstanding"),
    ("ITA-122.61-5", "122.61(1)", "exception"),
    ("ITA-122.61-5", "122.61(7)", "exception"),
    ("ITA-122.61-6", "122.61(5)", "exception"),
    ("ITA-122.61-6.1", "122.61(5)", "notwithstanding"),
    ("ITA-122.61-7", "122.61(5)", "exception"),
    ("ITA-122.62-1", "122.6", "subjectTo"),
    ("ITA-122.62-2", "122.62(1)", "exception"),
    ("ITA-122.62-3", "122.62(1)", "exception"),
    ("ITA-122.62-5B", "122.62(8)", "subjectTo"),
    ("ITA-122.62-6B", "122.62(8)", "subjectTo"),
    ("ITA-122.62-7B", "122.62(8)", "subjectTo"),
    ("ITA-122.62-8", "122.62(5)", "exception"),
    ("ITA-122.62-8", "122.62(6)", "exception"),
    ("ITA-122.62-8", "122.62(7)", "exception"),
    ("ITA-122.62-9", "122.62(4)", "exception"),
    ("ITA-122.62-10", "122.62(4)", "exception"),
    ("ITA-122.63-1", "122.61(1)", "exception"),
]

EVALUATOR = r'''
/-- Whole dollars as an amount, for golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- Master monthly CCB + CDB formula `(A + M) / 12` (s. 122.61(1)). -/
def ccbMonthly (valA valM : Amount) : Amount :=
  evalExpr [("valA", valA), ("valM", valM)] (ruleFormula rule_ITA_122_61_1)

/-- Monthly CCB + CDB composing ITA s. 257 nil-floor on `A` and `M` independently. -/
def ccbMonthlyS257 (rawA rawM : Amount) : Amount :=
  ccbMonthly (amountMax (d 0) rawA) (amountMax (d 0) rawM)

/-- Annual base CCB `A = E - Q` (s. 122.61(1)). -/
def ccbAnnualA (valE valQ : Amount) : Amount :=
  evalExpr [("valE", valE), ("valQ", valQ)] (ruleFormula rule_ITA_122_61_1_A)

/-- Maximum annual base CCB `E = 6400*nUnder6 + 5400*nAge6To17` (s. 122.61(1)). -/
def ccbMaxE (nUnder6 nAge6To17 : Amount) : Amount :=
  evalExpr [("nUnder6", nUnder6), ("nAge6To17", nAge6To17)] (ruleFormula rule_ITA_122_61_1_E)

/-- Middle-bracket Q (`$30,000 < adj <= $65,000`) for 1, 2, 3, and 4+ children. -/
def ccbQMid1 (adj : Amount) : Amount := evalExpr [("adj", adj)] (ruleFormula rule_ITA_122_61_1_Q_MID_1)
def ccbQMid2 (adj : Amount) : Amount := evalExpr [("adj", adj)] (ruleFormula rule_ITA_122_61_1_Q_MID_2)
def ccbQMid3 (adj : Amount) : Amount := evalExpr [("adj", adj)] (ruleFormula rule_ITA_122_61_1_Q_MID_3)
def ccbQMid4 (adj : Amount) : Amount := evalExpr [("adj", adj)] (ruleFormula rule_ITA_122_61_1_Q_MID_4)

/-- High-bracket Q (`adj > $65,000`) for 1, 2, 3, and 4+ children. -/
def ccbQHigh1 (adj : Amount) : Amount := evalExpr [("adj", adj)] (ruleFormula rule_ITA_122_61_1_Q_HIGH_1)
def ccbQHigh2 (adj : Amount) : Amount := evalExpr [("adj", adj)] (ruleFormula rule_ITA_122_61_1_Q_HIGH_2)
def ccbQHigh3 (adj : Amount) : Amount := evalExpr [("adj", adj)] (ruleFormula rule_ITA_122_61_1_Q_HIGH_3)
def ccbQHigh4 (adj : Amount) : Amount := evalExpr [("adj", adj)] (ruleFormula rule_ITA_122_61_1_Q_HIGH_4)

/-- Annual Child Disability Benefit `M = N - O` (s. 122.61(1)). -/
def cdbAnnualM (valN valO : Amount) : Amount :=
  evalExpr [("valN", valN), ("valO", valO)] (ruleFormula rule_ITA_122_61_1_M)

/-- Maximum annual CDB `N = 2730 * nDisabled` (s. 122.61(1)). -/
def cdbMaxN (nDisabled : Amount) : Amount :=
  evalExpr [("nDisabled", nDisabled)] (ruleFormula rule_ITA_122_61_1_N)

/-- CDB phase-out `O` above `$65,000` for 1 and 2+ disabled dependants. -/
def cdbO1 (adj : Amount) : Amount := evalExpr [("adj", adj)] (ruleFormula rule_ITA_122_61_1_O_1)
def cdbO2 (adj : Amount) : Amount := evalExpr [("adj", adj)] (ruleFormula rule_ITA_122_61_1_O_2)

/-- Shared-custody monthly CCB `1/2 * (fA + fB)` (s. 122.61(1.1)). -/
def ccbSharedCustody (fA fB : Amount) : Amount :=
  evalExpr [("fA", fA), ("fB", fB)] (ruleFormula rule_ITA_122_61_1_1)

/-- May 2020 COVID-19 +$3,600 annual addition to E (s. 122.61(1.01)). -/
def ccbMay2020E (adjE : Amount) : Amount :=
  evalExpr [("adjE", adjE)] (ruleFormula rule_ITA_122_61_1_01)

/-- 2021 COVID-19 Young Child Supplement (s. 122.61(1.2), low and high income tiers). -/
def ccbYcsLow (custodyFactor : Amount) : Amount :=
  evalExpr [("custodyFactor", custodyFactor)] (ruleFormula rule_ITA_122_61_1_2_LOW)
def ccbYcsHigh (custodyFactor : Amount) : Amount :=
  evalExpr [("custodyFactor", custodyFactor)] (ruleFormula rule_ITA_122_61_1_2_HIGH)

/-- Provincial agreement 85% floor (s. 122.63(2)) and 101% reimbursement (s. 122.63(3)). -/
def provFloor85 (fedE : Amount) : Amount :=
  evalExpr [("fedE", fedE)] (ruleFormula rule_ITA_122_63_2)
def provReimburse101 (provTotal fedTotal : Amount) : Amount :=
  evalExpr [("provTotal", provTotal), ("fedTotal", fedTotal)] (ruleFormula rule_ITA_122_63_3)
'''

# Hand-worked fact patterns computed from the statutory text before drafting.
GOLDEN = [
    ("golden_fp1_low_income_1child_under6_monthly",
     "amountEq (ccbMonthly (ccbAnnualA (ccbMaxE (d 1) (d 0)) (d 0)) (d 0)) ⟨1600, 3⟩ = true"),
    ("golden_fp2_mid_income_50000_1child_Q",
     "amountEq (ccbQMid1 (d 50000)) (d 1400) = true"),
    ("golden_fp2_mid_income_50000_1child_monthly",
     "amountEq (ccbMonthly (ccbAnnualA (ccbMaxE (d 1) (d 0)) (ccbQMid1 (d 50000))) (d 0)) ⟨1250, 3⟩ = true"),
    ("golden_fp3_continuity_65000_1child",
     "amountEq (ccbQMid1 (d 65000)) (ccbQHigh1 (d 65000)) = true"),
    ("golden_fp3_continuity_65000_2children",
     "amountEq (ccbQMid2 (d 65000)) (ccbQHigh2 (d 65000)) = true"),
    ("golden_fp3_continuity_65000_3children",
     "amountEq (ccbQMid3 (d 65000)) (ccbQHigh3 (d 65000)) = true"),
    ("golden_fp3_continuity_65000_4children",
     "amountEq (ccbQMid4 (d 65000)) (ccbQHigh4 (d 65000)) = true"),
    ("golden_fp4_high_income_85000_2children_E",
     "amountEq (ccbMaxE (d 1) (d 1)) (d 11800) = true"),
    ("golden_fp4_high_income_85000_2children_Q",
     "amountEq (ccbQHigh2 (d 85000)) (d 5865) = true"),
    ("golden_fp4_high_income_85000_2children_monthly",
     "amountEq (ccbMonthly (ccbAnnualA (ccbMaxE (d 1) (d 1)) (ccbQHigh2 (d 85000))) (d 0)) ⟨5935, 12⟩ = true"),
    ("golden_fp5_cdb_1disabled_75000_annual",
     "amountEq (cdbAnnualM (cdbMaxN (d 1)) (cdbO1 (d 75000))) (d 2410) = true"),
    ("golden_fp5_ccb_plus_cdb_75000_monthly",
     "amountEq (ccbMonthly (ccbAnnualA (ccbMaxE (d 1) (d 0)) (ccbQHigh1 (d 75000))) (cdbAnnualM (cdbMaxN (d 1)) (cdbO1 (d 75000)))) ⟨1510, 3⟩ = true"),
    ("golden_fp6_cdb_2disabled_75000_annual",
     "amountEq (cdbAnnualM (cdbMaxN (d 2)) (cdbO2 (d 75000))) (d 4890) = true"),
    ("golden_fp7_shared_custody_half",
     "amountEq (ccbSharedCustody (d 500) (d 0)) (d 250) = true"),
    ("golden_fp8_may2020_add_3600",
     "amountEq (ccbMay2020E (d 6400)) (d 10000) = true"),
    ("golden_fp9_ycs2021_low_shared",
     "amountEq (ccbYcsLow ⟨1, 2⟩) (d 150) = true"),
    ("golden_fp9_ycs2021_high_shared",
     "amountEq (ccbYcsHigh ⟨1, 2⟩) (d 75) = true"),
    ("golden_fp10_prov_floor_85pct",
     "amountEq (provFloor85 (d 6400)) (d 5440) = true"),
    ("golden_fp10_prov_reimburse_101pct",
     "amountEq (provReimburse101 (d 105000) (d 100000)) (d 4000) = true"),
    ("golden_fp11_s257_prevents_negative_cdb_clawback_at_160000",
     "amountEq (ccbMonthlyS257 (ccbAnnualA (ccbMaxE (d 1) (d 0)) (ccbQHigh1 (d 160000))) (cdbAnnualM (cdbMaxN (d 1)) (cdbO1 (d 160000)))) ⟨455, 6⟩ = true"),
]

INTERACTIONS = [
    ("combo_q_mid_monotone_child_count_50000",
     "amountLe (ccbQMid1 (d 50000)) (ccbQMid2 (d 50000)) = true"),
    ("combo_q_high_monotone_child_count_80000",
     "amountLe (ccbQHigh3 (d 80000)) (ccbQHigh4 (d 80000)) = true"),
    ("combo_cdb_O2_ge_O1_at_80000",
     "amountLe (cdbO1 (d 80000)) (cdbO2 (d 80000)) = true"),
    ("combo_prov_reimburse_zero_at_101pct",
     "amountEq (provReimburse101 (d 101000) (d 100000)) (d 0) = true"),
]


def strip_tags(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def section_texts(path):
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


def lean_name(rid):
    return "rule_" + rid.replace("-", "_").replace(".", "_")


def parse_rate(s):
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
        if not isinstance(v, list) or len(v) != 2:
            failures.append(f"{rid}: malformed rate {v!r}")
            return
        try:
            parse_rate(v[0])
        except Exception:
            failures.append(f"{rid}: bad rate {v[0]!r}")
        check_expr(v[1], rid, failures)
    elif k in ("add", "sub", "mul", "excess", "lesser", "greater"):
        if not isinstance(v, list) or len(v) != 2:
            failures.append(f"{rid}: malformed {k} {v!r}")
            return
        check_expr(v[0], rid, failures)
        check_expr(v[1], rid, failures)
    else:
        failures.append(f"{rid}: unknown formula node {k!r}")


def render(rules, labels, definition_ids, combos, path):
    lines = [
        f"-- Generated by tools/rules_{BLOCK}.py from its encoded rule data. Do not edit by hand.",
        "-- Income Tax Act (I-3.3): rules block ita-ccb, Canada Child Benefit",
        "-- (Subdivision a.1, ss. 122.6 to 122.64 [122.64 repealed], closed over s. 122.6 and s. 252).",
        "import CaLaw.Rules",
        "",
        "set_option maxRecDepth 8192",
        "set_option maxHeartbeats 0",
        "",
        f"namespace {NAMESPACE}",
        "",
        "open CaLaw.Rules",
        "",
        f"def sectionLabels : List String := [{', '.join(lean_str(x) for x in labels)}]",
        "",
        f"def definitionIds : List String := [{', '.join(lean_str(x) for x in definition_ids)}]",
        "",
    ]
    names = []
    for r in rules:
        name = lean_name(r["id"])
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
                    f"targetEncoded := {'true' if o['targetEncoded'] else 'false'}, "
                    f"words := {lean_str(o['words'])}, "
                    f"note := {lean_str(o['note'])} }},")
            lines.append("    ],")
        else:
            lines.append("    overrides := [],")
        lines.append(f"    quote := {lean_str(r['quote'])},")
        if r["formula"] is not None:
            lines.append(f"    formula := some ({render_expr(r['formula'])}),")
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
    lines += [
        "theorem ids_unique : idsUnique rules = true := by decide",
        "theorem sections_exist : sectionsExist sectionLabels rules = true := by decide",
        "theorem provisions_match_sections : provisionsMatchSections rules = true := by decide",
        "theorem quotes_present : quotesPresent rules = true := by decide",
        "theorem overrides_resolve : overridesResolve rules = true := by decide",
        "theorem def_links_resolve : defLinksResolve definitionIds rules = true := by decide",
        "",
    ]
    for i, (rid, target, kind) in enumerate(combos):
        lines.append(
            f"theorem combo_edge_{i + 1} : edgeExists rules {lean_str(rid)} "
            f"{lean_str(target)} .{kind} = true := by decide")
    lines.append(EVALUATOR)
    for name, stmt in GOLDEN:
        lines.append(f"theorem {name} : {stmt} := by decide")
    lines.append("")
    for name, stmt in INTERACTIONS:
        lines.append(f"theorem {name} : {stmt} := by decide")
    lines += ["", f"end {NAMESPACE}", ""]
    formula_names = [lean_name(r["id"]) for r in rules if r["formula"] is not None]
    if formula_names:
        lines.append("namespace CaLaw.Rules")
        lines.append(f"export {NAMESPACE} ({' '.join(formula_names)})")
        lines.append("end CaLaw.Rules")
        lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    cache = json.load(open(CACHE, encoding="utf-8"))
    acts = {inst["chapter"]: inst for inst in cache["en-acts"]}
    inst = acts[CHAPTER]
    labels = [s["label"] for s in inst["sections"] if s["ctx"] == "body"]
    texts = section_texts(os.path.join(XML_DIR, inst["file"]))
    rules = DATA
    failures = []
    ids = [r["id"] for r in rules]
    if len(ids) != len(set(ids)):
        failures.append("duplicate rule ids")
    names = [lean_name(r["id"]) for r in rules]
    if len(names) != len(set(names)):
        failures.append("duplicate Lean definition names")
    definition_ids = [r["id"] for r in rules if r["kind"] == "definition"]
    provisions = {r["provision"] for r in rules}
    for r in rules:
        if r["kind"] not in KINDS:
            failures.append(f"{r['id']}: bad kind {r['kind']}")
        if r["section"] not in labels:
            failures.append(f"{r['id']}: section {r['section']} not in structural layer for {CHAPTER}")
        if not (r["provision"] == r["section"] or r["provision"].startswith(r["section"] + "(")):
            failures.append(f"{r['id']}: provision {r['provision']} does not match section {r['section']}")
        text = texts.get(r["section"])
        if text is None:
            failures.append(f"{r['id']}: no XML text for section {r['section']}")
            continue
        if not r["quote"] or r["quote"] not in text:
            failures.append(f"{r['id']}: quote is not a verbatim substring of s. {r['section']} text")
        for o in r["overrides"]:
            if o["kind"] not in OKINDS:
                failures.append(f"{r['id']}: bad override kind {o['kind']}")
            if o["words"] not in text:
                failures.append(f"{r['id']}: override words for target {o['target']} not a verbatim substring of s. {r['section']} text")
            o["targetEncoded"] = (o["kind"] != "deeming" and o["target"] in provisions)
        for link in r["defLinks"]:
            if link not in definition_ids:
                failures.append(f"{r['id']}: defLink {link} is not an encoded definition rule")
        if r["formula"] is not None:
            check_expr(r["formula"], r["id"], failures)
        for a in r["amounts"]:
            if len(a) != 3 or not isinstance(a[1], int) or not isinstance(a[2], int) or a[2] <= 0:
                failures.append(f"{r['id']}: bad amounts entry {a!r}")
    for rid, target, kind in COMBOS:
        if not any(r["id"] == rid and any(o["target"] == target and o["kind"] == kind for o in r["overrides"]) for r in rules):
            failures.append(f"combo {rid} -> {target} ({kind}): no such edge")
    if failures:
        print(f"{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    os.makedirs(os.path.dirname(SLICE), exist_ok=True)
    render(rules, labels, definition_ids, COMBOS, SLICE)
    with open(EXPORT, "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=1, ensure_ascii=False)
        f.write("\n")
    edges = [o for r in rules for o in r["overrides"]]
    resolved = sum(1 for o in edges if o["targetEncoded"])
    print(
        f"{CHAPTER} {BLOCK}: {len(rules)} rules ({len(definition_ids)} definitions), "
        f"{len(edges)} override edges ({resolved} resolved inside the block, "
        f"{len(edges) - resolved} marked unencoded), {len(COMBOS)} combination theorems"
    )
    print("all quote, override-words and section checks pass")


if __name__ == "__main__":
    main()
