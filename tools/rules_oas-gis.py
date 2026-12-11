#!/usr/bin/env python3
"""Rules layer: Old Age Security Act (O-9), block oas-gis:
Guaranteed Income Supplement — Part II (ss. 10 to 18.2), closed
over the live definitions in s. 2 that Part II uses.

Encoded by the house method: a drafted first pass, a separate
blind second reading against the full official XML text (English
and French), and a fix cycle. Definition closure, golden cases,
and worked fact patterns were fixed before drafting.

This tool is the checker and renderer, in the pattern of
tools/rules_ita-gst-credit.py and tools/rules_csfa-forgiveness-recovery.py:

- verifies every rule's section exists in the structural layer
  (the parse cache's body section labels for O-9);
- verifies every quote and every override's quoted words is a
  verbatim substring of the provision's section text in the
  official XML (strip_tags normalisation);
- verifies every defLink names an encoded definition rule and
  every typed formula uses only declared variables;
- computes each override edge's targetEncoded flag (false for
  deeming edges, whose target is a subject matter);
- renders CaLaw/Rules/OasGis.lean, whose theorems kernel-prove
  the internal checks of CaLaw/Rules.lean, combination edges,
  and golden fact patterns;
- writes results/oas-gis-rules.json.

Run: python3 tools/rules_oas-gis.py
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
CHAPTER = "O-9"
BLOCK = "oas-gis"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "OasGis.lean")
NAMESPACE = "CaLaw.Rules.OasGis"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

VARS = {
    "bRounded",
    "baseSupp",
    "combined",
    "cpiRatio",
    "empInc",
    "fullPension",
    "higherSupp",
    "inc",
    "incSpouse",
    "indexedMax",
    "lowerSupp",
    "maxSupp",
    "mbiRounded",
    "otherPension",
    "otherSupp",
    "pension",
    "prevMax",
    "sec121",
    "sqf",
    "suppIfSingle",
    "taxOtherwise",
    "topupA",
    "yearsRounded",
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


def lesser(a, b):
    return {"lesser": [a, b]}


def greater(a, b):
    return {"greater": [a, b]}


def excess(a, b):
    return {"excess": [a, b]}


def edge(kind, target, words, note=""):
    return {
        "kind": kind,
        "target": target,
        "targetEncoded": False,
        "words": words,
        "note": note,
    }


def rule(rid, provision, section, kind, actor, statement,
         conditions=None, overrides=None, quote="",
         formula=None, amounts=None, def_links=None):
    return {
        "id": rid,
        "provision": provision,
        "section": section,
        "kind": kind,
        "actor": actor,
        "statement": statement,
        "conditions": conditions or [],
        "overrides": overrides or [],
        "quote": quote,
        "formula": formula,
        "amounts": amounts or [],
        "defLinks": def_links or [],
    }


DATA = [
    # =====================================================================
    # Section 2: live definitions used in Part II (19 terms + 3 income
    # earnings-exemption formula branches)
    # =====================================================================
    rule(
        "OAS-2-ALLOWANCE", "2", "2", "definition", "the Act",
        "“allowance” means the allowance authorized to be paid under Part III. Part III itself (ss. 19-26, block oas-allowance) is not encoded in this block.",
        quote="allowance means the allowance authorized to be paid under Part III;",
    ),
    rule(
        "OAS-2-APPLICANT", "2", "2", "definition", "the Act",
        "“applicant” means a person who has applied, or is deemed to have applied, for a benefit, or with respect to whom an application for a benefit has been waived.",
        quote="applicant means a person who has applied, or is deemed to have applied, for a benefit, or with respect to whom an application for a benefit has been waived;",
        def_links=["OAS-2-BENEFIT", "OAS-2-APPLICATION"],
    ),
    rule(
        "OAS-2-APPLICATION", "2", "2", "definition", "the Act",
        "“application” means an application for a benefit.",
        quote="application means an application for a benefit;",
        def_links=["OAS-2-BENEFIT"],
    ),
    rule(
        "OAS-2-BENEFIT", "2", "2", "definition", "the Act",
        "“benefit” means a pension, supplement or allowance.",
        quote="benefit means a pension, supplement or allowance;",
        def_links=["OAS-2-PENSION", "OAS-2-SUPPLEMENT", "OAS-2-ALLOWANCE"],
    ),
    rule(
        "OAS-2-COMMON-LAW-PARTNER", "2", "2", "definition", "the Act",
        "“common-law partner”, in relation to an individual, means a person who is cohabiting with the individual in a conjugal relationship at the relevant time after continuous cohabitation for at least one year; for greater certainty, in the case of death, the relevant time is the time of death.",
        conditions=[
            "the person is cohabiting with the individual in a conjugal relationship at the relevant time",
            "the person has so cohabited with the individual for a continuous period of at least one year",
        ],
        overrides=[
            edge(
                "forGreaterCertainty",
                "the relevant time in the case of an individual's death",
                "For greater certainty, in the case of an individual’s death, the “relevant time” means the time of the individual’s death",
                "clarifies that 'relevant time' means the time of death when the individual has died",
            ),
        ],
        quote="common-law partner , in relation to an individual, means a person who is cohabiting with the individual in a conjugal relationship at the relevant time, having so cohabited with the individual for a continuous period of at least one year. For greater certainty, in the case of an individual’s death, the “relevant time” means the time of the individual’s death;",
        amounts=[("cohabitation_years", 1, 1)],
    ),
    rule(
        "OAS-2-CPI", "2", "2", "definition", "the Act",
        "“Consumer Price Index”, with respect to any adjustment quarter, means the average for that adjustment quarter of the Consumer Price Index for Canada, as published by Statistics Canada under the Statistics Act, for each month in that quarter. The Statistics Act publication machinery is outside this block.",
        quote="Consumer Price Index , with respect to any adjustment quarter, means the average for that adjustment quarter of the Consumer Price Index for Canada, as published by Statistics Canada under the authority of the Statistics Act , for each month in that adjustment quarter;",
    ),
    rule(
        "OAS-2-FIRST-ADJ-Q", "2", "2", "definition", "the Act",
        "“first adjustment quarter”, in relation to a payment quarter commencing on April 1, July 1, October 1, or January 1, means the three-month period commencing on the immediately preceding November 1, February 1, May 1, or August 1 respectively.",
        conditions=[
            "(a) April 1 payment quarter -> 3 months commencing the preceding November 1",
            "(b) July 1 payment quarter -> 3 months commencing the preceding February 1",
            "(c) October 1 payment quarter -> 3 months commencing the preceding May 1",
            "(d) January 1 payment quarter -> 3 months commencing the preceding August 1",
        ],
        quote="first adjustment quarter , in relation to a payment quarter, means, (a) if the payment quarter commences on the first day of April in a payment period, the period of three months commencing on the first day of November immediately before that first day of April,",
        amounts=[("adjustment_quarter_months", 3, 1)],
        def_links=["OAS-2-PAYMENT-QUARTER", "OAS-2-PAYMENT-PERIOD"],
    ),
    rule(
        "OAS-2-INCOME-A1A", "2", "2", "definition", "the Act",
        "Earnings exemption under subparagraph (a)(i)(A) of the s. 2 definition of “income”, for benefits payable in respect of any month before July 2008: a single amount in respect of all offices and employments of that person equal to the lesser of $500 and one fifth of the person's income from office or employment for the year.",
        conditions=[
            "single combined amount in respect of all offices and employments of that person (not per job)",
            "applies for determining benefits payable in respect of any month before July 2008",
        ],
        quote="for the purpose of determining benefits payable in respect of any month before July 2008, the lesser of $500 and one fifth of the person’s income from office or employment for the year",
        formula=lesser(lit(500), rate("1/5", var("empInc"))),
        amounts=[("pre_2008_cap_dollars", 500, 1), ("pre_2008_rate", 1, 5)],
        def_links=["OAS-2-BENEFIT", "OAS-2-INCOME"],
    ),
    rule(
        "OAS-2-INCOME-A1B", "2", "2", "definition", "the Act",
        "Earnings exemption under subparagraph (a)(i)(B) of the s. 2 definition of “income”, for benefits payable in respect of any month after June 2008 and before July 2020: a single amount in respect of all offices and employments of that person equal to the lesser of $3,500 and the person's income from office or employment for the year.",
        conditions=[
            "single combined amount in respect of all offices and employments of that person (not per job)",
            "applies for determining benefits payable in respect of any month after June 2008 but before July 2020",
        ],
        quote="for the purpose of determining benefits payable in respect of any month after June 2008 but before July 2020, the lesser of $3,500 and the person’s income from office or employment for the year",
        formula=lesser(lit(3500), var("empInc")),
        amounts=[("2008_2020_cap_dollars", 3500, 1)],
        def_links=["OAS-2-BENEFIT", "OAS-2-INCOME"],
    ),
    rule(
        "OAS-2-INCOME-B1", "2", "2", "definition", "the Act",
        "Post-June 2020 combined earnings exemption under paragraph (b.1) of the s. 2 definition of “income”: from the combined amount (reduced employment income plus positive reduced self-employment earnings), deduct the lesser of $5,000 and the combined amount, plus (where combined exceeds $5,000) the lesser of $5,000 and half of the excess over $5,000.",
        conditions=[
            "applies for determining benefits payable in respect of any month after June 2020",
            "combined amount is reduced employment income under paragraph (a) plus reduced self-employment earnings under paragraph (b) if greater than zero",
        ],
        quote="for the purpose of determining benefits payable in respect of any month after June 2020, there shall be deducted from a person’s combined amount — which is equal to the aggregate of the person’s income from office or employment for the year, as reduced in accordance with paragraph (a), and the person’s self-employment earnings for the year, as reduced in accordance with paragraph (b), if those reduced self-employment earnings are greater than zero — an amount that is equal to the aggregate of (i) the lesser of $5,000 and the combined amount, and (ii) if the combined amount is greater than $5,000, the lesser of $5,000 and half of the amount by which the combined amount exceeds $5,000",
        formula=add(
            lesser(lit(5000), var("combined")),
            lesser(lit(5000), rate("1/2", excess(var("combined"), lit(5000)))),
        ),
        amounts=[
            ("full_exemption_cap_dollars", 5000, 1),
            ("partial_exemption_cap_dollars", 5000, 1),
            ("partial_exemption_threshold_dollars", 5000, 1),
            ("partial_exemption_rate", 1, 2),
        ],
        def_links=["OAS-2-BENEFIT", "OAS-2-INCOME"],
    ),
    rule(
        "OAS-2-INCOME-D", "2", "2", "definition", "the Act",
        "Dividend tax credit deduction under paragraph (d) of the s. 2 definition of “income”: three times the amount, if any, by which total ITA s. 121 deductions exceed the person's ITA s. 126(7) tax otherwise payable.",
        conditions=[
            "ITA s. 121 and s. 126(7) computations are external to this block and supplied as inputs",
            "the person's 'tax for the year otherwise payable under this Part' carries the meaning assigned by ITA s. 126(7) for the purposes of ITA paragraph 126(1)(b)",
        ],
        quote="there shall be deducted from the person’s income for the year three times the amount, if any, by which (i) the total of any amounts that may be deducted under section 121 of the Income Tax Act in computing the person’s tax payable for the year exceeds (ii) the person’s “tax for the year otherwise payable under this Part”",
        formula=mul(lit(3), excess(var("sec121"), var("taxOtherwise"))),
        amounts=[("dividend_credit_multiplier", 3, 1)],
        def_links=["OAS-2-INCOME"],
    ),
    rule(
        "OAS-2-INCOME", "2", "2", "definition", "the Act",
        "“income” of a person for a calendar year means income computed in accordance with the Income Tax Act, subject to statutory deductions and inclusions in paragraphs (a) to (e): employment deductions (a) (earnings exemption before July 2020, EI employee premiums, CPP/QPP employee contributions), self-employment deductions (b) (CPP/QPP and EI Part VII.1), post-June 2020 combined earnings exemption (b.1), exclusions (c) and (c.1) (OAS benefits, provincial equivalents, BIA 2021 s. 275 payment, CPP death benefits, means-tested social assistance, post-June 2022 pandemic benefits CERB/CRB/CWLB/EI Part VIII.4), three times excess dividend tax credit (d), and paragraph (e) adjustments (deducting ITA s. 56(1)(q.1) and s. 56(6), including ITA s. 60(y) and (z)). External statutes (ITA, CPP, EI Act, pandemic Acts) are not encoded in this block; the quantified earnings-exemption branches (a)(i)(A), (a)(i)(B), (b.1) and the (d) multiplier are encoded in sibling formula rules OAS-2-INCOME-A1A, OAS-2-INCOME-A1B, OAS-2-INCOME-B1, and OAS-2-INCOME-D.",
        conditions=[
            "starting point is the person's income for the year computed under the Income Tax Act",
            "deducts (a) employment exemption (pre-July 2020), EI employee premiums, and CPP/QPP employee contributions",
            "deducts (b) CPP/QPP self-employed contributions and EI Part VII.1 premiums from self-employment earnings",
            "deducts (b.1) post-June 2020 combined earnings exemption from combined reduced employment and positive reduced self-employment earnings",
            "deducts (c) OAS/provincial benefits, BIA 2021 s. 275 payment, CPP/QPP death benefits, and social assistance payments made on the basis of a means, needs, or income test by an ITA s. 248(1) registered charity or under a federal or provincial statutory program (excluding programs prescribed under the ITA and programs paying subparagraph (c)(i) amounts), to the extent included in income",
            "deducts (c.1) for months after June 2022, CERB, EI Part VIII.4, CRB, and CWLB payments",
            "deducts (d) three times the excess of ITA s. 121 credits over ITA s. 126(7) tax otherwise payable",
            "deducts (e) ITA s. 56(1)(q.1) and s. 56(6) inclusions and includes ITA s. 60(y) and (z) deductions",
        ],
        overrides=[
            edge(
                "exception",
                "Income Tax Act computation of income",
                "except that",
                "modifies Income Tax Act income by the deductions and inclusions in paragraphs (a) to (e)",
            ),
        ],
        quote="income of a person for a calendar year means the person’s income for the year, computed in accordance with the Income Tax Act , except that",
        def_links=["OAS-2-BENEFIT"],
    ),
    rule(
        "OAS-2-MINISTER", "2", "2", "definition", "the Act",
        "“Minister” means the Minister of Employment and Social Development.",
        quote="Minister means the Minister of Employment and Social Development;",
    ),
    rule(
        "OAS-2-PAYMENT-PERIOD", "2", "2", "definition", "the Act",
        "“payment period”, in relation to a month, means the fiscal year for months before April 1998, April 1, 1998 to June 30, 1999 for months in that span, and after June 30, 1999 the 12-month period from July 1 of one year to June 30 of the next year.",
        conditions=[
            "(a) before April 1998: the fiscal year including the month",
            "(b) April 1, 1998 to June 30, 1999: that 15-month transitional period",
            "(c) after June 30, 1999: July 1 of one year to June 30 of the next year",
        ],
        quote="payment period , in relation to a month, means (a) the fiscal year that includes the month, where the month is before April, 1998, (b) the period that begins on April 1, 1998 and ends on June 30, 1999, where that period includes the month, and (c) the period after June 30, 1999 that begins on July 1 of one year and ends on June 30 of the next year, where that period includes the month;",
    ),
    rule(
        "OAS-2-PAYMENT-QUARTER", "2", "2", "definition", "the Act",
        "“payment quarter” means a period of three months commencing on April 1, July 1, October 1, or January 1 in a payment period.",
        quote="payment quarter means a period of three months commencing on the first day of April, July, October or January in a payment period;",
        amounts=[("payment_quarter_months", 3, 1)],
        def_links=["OAS-2-PAYMENT-PERIOD"],
    ),
    rule(
        "OAS-2-PENSION", "2", "2", "definition", "the Act",
        "“pension” means a monthly pension authorized to be paid under Part I. Part I itself (ss. 3-9, block oas-pension) is not encoded in this block.",
        quote="pension means a monthly pension authorized to be paid under Part I;",
    ),
    rule(
        "OAS-2-PENSIONER", "2", "2", "definition", "the Act",
        "“pensioner” means a person whose application for a pension has been approved.",
        quote="pensioner means a person whose application for a pension has been approved;",
        def_links=["OAS-2-APPLICATION", "OAS-2-PENSION"],
    ),
    rule(
        "OAS-2-PRESCRIBED", "2", "2", "definition", "the Act",
        "“prescribed” means prescribed by the regulations. The Old Age Security Regulations themselves are not encoded in this block.",
        quote="prescribed means prescribed by the regulations;",
    ),
    rule(
        "OAS-2-RELEASE", "2", "2", "definition", "the Act",
        "“release”, in relation to an incarcerated person, means release from custody on earned remission, at expiry of a sentence, or on parole or statutory release that has not been terminated or revoked.",
        quote="release , in relation to a person who has been incarcerated, means release from custody on earned remission, at the expiry of a sentence, or on parole or statutory release that has not been terminated or revoked.",
    ),
    rule(
        "OAS-2-SECOND-ADJ-Q", "2", "2", "definition", "the Act",
        "“second adjustment quarter”, in relation to a payment quarter commencing on April 1, July 1, October 1, or January 1, means the three-month period commencing on the immediately preceding August 1, November 1, February 1, or May 1 respectively.",
        conditions=[
            "(a) April 1 payment quarter -> 3 months commencing the preceding August 1",
            "(b) July 1 payment quarter -> 3 months commencing the preceding November 1",
            "(c) October 1 payment quarter -> 3 months commencing the preceding February 1",
            "(d) January 1 payment quarter -> 3 months commencing the preceding May 1",
        ],
        quote="second adjustment quarter , in relation to a payment quarter, means, (a) if the payment quarter commences on the first day of April in a payment period, the period of three months commencing on the first day of August immediately before that first day of April,",
        amounts=[("adjustment_quarter_months", 3, 1)],
        def_links=["OAS-2-PAYMENT-QUARTER", "OAS-2-PAYMENT-PERIOD"],
    ),
    rule(
        "OAS-2-SQF", "2", "2", "definition", "the Act",
        "“special qualifying factor” of a person is 1 for any month before April 1996, and for any month after March 1996 is (a) 1 if the person is not a specially qualified individual, or (b) if a specially qualified individual, floor(years of Canadian residence after age 18 as of the last day of the preceding month) / 10. The typed formula carries branch (b) with yearsRounded supplying completed whole years of residence; pre-April 1996 and non-SQI cases evaluate to 1.",
        conditions=[
            "before April 1996: 1",
            "(a) after March 1996, not a specially qualified individual: 1",
            "(b) after March 1996, specially qualified individual: completed whole years of residence in Canada after age 18 (as of last day of preceding month) divided by 10",
        ],
        quote="special qualifying factor of a person for a month before April 1996 means one and for a month after March 1996 means (a) one, where the person is not a specially qualified individual, and (b) where the person is a specially qualified individual, the fraction of which (i) the numerator is the aggregate period (expressed in the number of years and, where the number of years is not a whole number, rounded down to the next lower whole number) as of the last day of the immediately preceding month, during which the individual has resided in Canada after attaining eighteen years of age, and (ii) the denominator is 10;",
        formula=rate("1/10", var("yearsRounded")),
        amounts=[
            ("sqf_non_sqi", 1, 1),
            ("sqf_min_age_years", 18, 1),
            ("sqf_denominator", 10, 1),
        ],
        def_links=["OAS-2-SQI"],
    ),
    rule(
        "OAS-2-SQI", "2", "2", "definition", "the Act",
        "“specially qualified individual” means a person who has not resided in Canada after age 18 for an aggregate period of 10 or more years, excluding grandfathered pensioners/allowance recipients payable for March 1996 or earlier, or for January 2001 or earlier if residing in Canada as a citizen or IRPA permanent resident before March 7, 1996. The IRPA s. 2(1) definition of permanent resident is outside this block.",
        conditions=[
            "has not resided in Canada after attaining 18 years of age for an aggregate period of 10 or more years",
            "excludes persons to whom a pension or allowance was payable for March 1996 or earlier",
            "excludes persons to whom a pension or allowance was payable for January 2001 or earlier who were residing in Canada as a Canadian citizen or IRPA permanent resident before March 7, 1996",
        ],
        quote="specially qualified individual means a person who has not resided in Canada after attaining eighteen years of age for an aggregate period of ten or more years other than such a person to whom a pension or allowance was payable",
        amounts=[("sqi_min_age_years", 18, 1), ("sqi_residence_years", 10, 1)],
        def_links=["OAS-2-PENSION", "OAS-2-ALLOWANCE"],
    ),
    rule(
        "OAS-2-SUPPLEMENT", "2", "2", "definition", "the Act",
        "“supplement” means a monthly guaranteed income supplement authorized to be paid under Part II.",
        quote="supplement means a monthly guaranteed income supplement authorized to be paid under Part II;",
    ),

    # =====================================================================
    # Section 2.1: Interpretation definitions for Part II formulas (2 rules)
    # =====================================================================
    rule(
        "OAS-2.1-1", "2.1(1)", "2.1", "definition", "the Act",
        "In this Act, a reference to the “amount of a full monthly pension” means the amount of a full monthly pension as calculated in accordance with section 7 that has not been increased under subsection 7.1(1) or (2). Sections 7 and 7.1 (Part I, block oas-pension) are not encoded in this block.",
        conditions=[
            "calculated in accordance with s. 7",
            "excludes any voluntary deferral increase under s. 7.1(1) or (2)",
        ],
        quote="In this Act, a reference to the amount of a full monthly pension means the amount of a full monthly pension, as it is calculated in accordance with section 7, that has not been increased under subsection 7.1(1) or (2).",
        def_links=["OAS-2-PENSION"],
    ),
    rule(
        "OAS-2.1-2", "2.1(2)", "2.1", "definition", "the Act",
        "The terms “pensioner’s monthly pension” in subsections 12(5) and 22(2) and “pension” in subsection 12(5.1) mean, respectively, a pensioner’s monthly pension and a pension that have not been increased under subsection 7.1(1) or (2). Subsections 7.1(1)-(2) (Part I) and 22(2) (Part III) are not encoded in this block.",
        conditions=[
            "excludes any voluntary deferral increase under s. 7.1(1) or (2)",
        ],
        quote="The terms pensioner’s monthly pension in subsections 12(5) and 22(2) and pension in subsection 12(5.1) mean, respectively, a pensioner’s monthly pension and a pension that have not been increased under subsection 7.1(1) or (2).",
        def_links=["OAS-2-PENSIONER", "OAS-2-PENSION"],
    ),

    # =====================================================================
    # Section 10: Part II definitions (3 terms)
    # =====================================================================
    rule(
        "OAS-10-BASE-CAL-YEAR", "10", "10", "definition", "the Act",
        "In Part II, “base calendar year” means the last calendar year ending before the current payment period.",
        quote="base calendar year means the last calendar year ending before the current payment period.",
        def_links=["OAS-10-CURRENT-PP"],
    ),
    rule(
        "OAS-10-CURRENT-PP", "10", "10", "definition", "the Act",
        "In Part II, “current payment period” means the payment period in respect of which an application for a supplement is made by an applicant.",
        quote="current payment period means the payment period in respect of which an application for a supplement is made by an applicant.",
        def_links=["OAS-2-PAYMENT-PERIOD", "OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-APPLICANT"],
    ),
    rule(
        "OAS-10-PREV-PP", "10", "10", "definition", "the Act",
        "In Part II, “previous payment period” means the payment period immediately before the current payment period.",
        quote="previous payment period means the payment period immediately before the current payment period.",
        def_links=["OAS-2-PAYMENT-PERIOD", "OAS-10-CURRENT-PP"],
    ),

    # =====================================================================
    # Section 11: Supplement entitlement, application gate, auto-enrolment
    # & renewal waivers, and payment prohibitions (13 rules)
    # =====================================================================
    rule(
        "OAS-11-1", "11(1)", "11", "permission", "a pensioner",
        "For each month in any payment period, a monthly guaranteed income supplement may be paid to a pensioner, subject to Part II and the regulations.",
        conditions=[
            "the recipient is a pensioner",
            "payment is for a month in a payment period",
        ],
        overrides=[
            edge("subjectTo", "this Part", "Subject to this Part and the regulations",
                 "subordinates general entitlement to all conditions and bars in Part II"),
            edge("subjectTo", "the regulations", "Subject to this Part and the regulations", ""),
        ],
        quote="Subject to this Part and the regulations, for each month in any payment period, a monthly guaranteed income supplement may be paid to a pensioner.",
        def_links=["OAS-2-PAYMENT-PERIOD", "OAS-2-SUPPLEMENT", "OAS-2-PENSIONER"],
    ),
    rule(
        "OAS-11-2", "11(2)", "11", "prohibition", "the Crown",
        "No supplement may be paid to a pensioner for a month in any payment period unless the pensioner has applied for payment of a supplement and payment for months in that year has been approved under Part II, subject to waivers under subsections 11(3.1) and 11(4).",
        conditions=[
            "an application for payment of a supplement has been made by the pensioner",
            "payment of the supplement for months in that year has been approved under Part II",
        ],
        overrides=[
            edge("subjectTo", "11(3.1)", "Subject to subsections (3.1) and (4)",
                 "yields to age-65 auto-enrolment waiver under s. 11(3.1) and renewal waiver under s. 11(4)"),
            edge("subjectTo", "11(4)", "Subject to subsections (3.1) and (4)", ""),
        ],
        quote="Subject to subsections (3.1) and (4), no supplement may be paid to a pensioner for a month in any payment period unless an application for payment of a supplement has been made by the pensioner and payment of the supplement for months in that year has been approved under this Part.",
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-PERIOD", "OAS-2-APPLICATION"],
    ),
    rule(
        "OAS-11-3", "11(3)", "11", "power", "the Minister",
        "Where an allowance ceases to be payable to a person because they reached age 65, the Minister may deem an application under subsection 11(2) to have been made by that person and approved on the day they reached age 65.",
        conditions=[
            "an allowance ceases to be payable to the person",
            "the cessation is by reason of the person having reached 65 years of age",
        ],
        overrides=[
            edge("deeming", "an application under subsection 11(2) made and approved on the day the person reached age 65",
                 "deem an application under subsection (2) to have been made by that person and approved",
                 "converts an expiring Part III allowance recipient into an approved GIS applicant at age 65"),
        ],
        quote="Where an allowance ceases to be payable to a person by reason of that person having reached sixty-five years of age, the Minister may deem an application under subsection (2) to have been made by that person and approved, on the day on which the person reached that age.",
        amounts=[("qualifying_age_years", 65, 1)],
        def_links=["OAS-2-ALLOWANCE", "OAS-2-MINISTER", "OAS-2-APPLICATION"],
    ),
    rule(
        "OAS-11-3.1", "11(3.1)", "11", "power", "the Minister",
        "The Minister may waive the subsection 11(2) application requirement for any month or months in a payment period if, on the day the person turns 65, the Minister is satisfied from information available under the Act that the person is qualified under section 11.",
        conditions=[
            "on the day the person attains 65 years of age, the Minister is satisfied based on information available under this Act that the person is qualified under s. 11 for payment of a supplement",
        ],
        quote="The Minister may, in respect of a person, waive the requirement referred to in subsection (2) for an application for payment of a supplement for any month or months in a payment period if, on the day on which the person attains 65 years of age, the Minister is satisfied, based on information available to him or her under this Act, that the person is qualified under this section for the payment of a supplement.",
        amounts=[("qualifying_age_years", 65, 1)],
        def_links=["OAS-2-MINISTER", "OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD"],
    ),
    rule(
        "OAS-11-3.2", "11(3.2)", "11", "duty", "the Minister",
        "If the Minister intends to waive the application requirement under subsection 11(3.1), the Minister shall notify the person in writing of that intention and provide the information the Minister intends to rely on to approve payment.",
        conditions=[
            "the Minister intends to waive the application requirement in respect of the person under s. 11(3.1)",
        ],
        quote="If the Minister intends to waive the requirement for an application in respect of a person under subsection (3.1), the Minister shall notify the person in writing of that intention and provide them with the information on which the Minister intends to rely to approve the payment of a supplement.",
        def_links=["OAS-2-MINISTER", "OAS-2-APPLICATION", "OAS-2-SUPPLEMENT"],
    ),
    rule(
        "OAS-11-3.3", "11(3.3)", "11", "duty", "a person notified under subsection 11(3.2)",
        "Before the day on which they attain age 65, the person shall file with the Minister a statement correcting any inaccuracies in the information provided by the Minister under subsection 11(3.2).",
        conditions=[
            "before the day on which the person attains 65 years of age",
            "there are inaccuracies in the information provided under s. 11(3.2)",
        ],
        quote="The person shall, before the day on which they attain 65 years of age, file with the Minister a statement in which the person corrects any inaccuracies in the information provided by the Minister under subsection (3.2).",
        amounts=[("qualifying_age_years", 65, 1)],
        def_links=["OAS-2-MINISTER"],
    ),
    rule(
        "OAS-11-3.4", "11(3.4)", "11", "permission", "a person notified under subsection 11(3.2)",
        "Before the day on which they attain age 65, the person may decline a waiver of the application requirement by notifying the Minister in writing.",
        conditions=[
            "before the day on which the person attains 65 years of age",
            "notifies the Minister in writing of the decision to decline",
        ],
        quote="The person may, before the day on which they attain 65 years of age, decline a waiver of the requirement for an application by notifying the Minister in writing of their decision to do so.",
        amounts=[("qualifying_age_years", 65, 1)],
        def_links=["OAS-2-APPLICATION", "OAS-2-MINISTER"],
    ),
    rule(
        "OAS-11-3.5", "11(3.5)", "11", "power", "the Minister",
        "Even if the application requirement is intended to be waived under subsection 11(3.1), the Minister may before the person attains age 65 require that the person make an application and must notify them in writing.",
        conditions=[
            "before the day on which the person attains 65 years of age",
            "if exercised, the Minister shall notify the person in writing of the requirement",
        ],
        overrides=[
            edge("notwithstanding", "11(3.1)", "Even if the requirement for an application is intended to be waived in respect of a person under subsection (3.1)",
                 "allows the Minister to override an intended auto-enrolment waiver and require an application"),
        ],
        quote="Even if the requirement for an application is intended to be waived in respect of a person under subsection (3.1), the Minister may, before the day on which the person attains 65 years of age, require that the person make an application for payment of a supplement and, in that case, the Minister shall notify the person in writing of that requirement.",
        amounts=[("qualifying_age_years", 65, 1)],
        def_links=["OAS-2-APPLICATION", "OAS-2-MINISTER", "OAS-2-SUPPLEMENT"],
    ),
    rule(
        "OAS-11-4", "11(4)", "11", "power", "the Minister",
        "The Minister may waive the subsection 11(2) application requirement for any month or months in a payment period if an application for a supplement was made in respect of any earlier payment period (automatic renewal waiver).",
        conditions=[
            "an application for payment of a supplement has been made in respect of any payment period before that payment period",
        ],
        quote="The Minister may waive the requirement referred to in subsection (2) for an application for payment of a supplement for any month or months in a payment period if an application for payment of a supplement has been made in respect of any payment period before that payment period.",
        def_links=["OAS-2-MINISTER", "OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD"],
    ),
    rule(
        "OAS-11-5", "11(5)", "11", "duty", "the Minister",
        "Where an application requirement was waived under subsection 11(4) and an application is required for subsequent months in that payment period, the Minister shall notify the pensioner in writing at least 15 days before the first such subsequent month.",
        conditions=[
            "the requirement for an application was waived under s. 11(4)",
            "an application is required for any subsequent month or months in that payment period",
            "written notice must be given not later than 15 days before that subsequent month or the first of them",
        ],
        quote="Where the requirement for an application for payment of a supplement for any month or months in a payment period has been waived under subsection (4) and an application is required for payment of a supplement for any subsequent month or months in that payment period, the Minister shall, not later than fifteen days before that subsequent month or the first of those subsequent months, notify the pensioner in writing that an application is required.",
        amounts=[("notice_days", 15, 1)],
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-2-MINISTER", "OAS-2-PENSIONER"],
    ),
    rule(
        "OAS-11-6", "11(6)", "11", "power", "the Minister",
        "Notwithstanding a waiver under subsection 11(4), the Minister may require a pensioner to apply for any waived month(s) and must notify the pensioner in writing at least 15 days before the first such month.",
        conditions=[
            "if exercised, written notice must be given not later than 15 days before that month or the first of those months",
        ],
        overrides=[
            edge("notwithstanding", "11(4)", "Notwithstanding that the requirement for an application for payment of a supplement for any month or months has been waived under subsection (4)",
                 "allows the Minister to override a renewal waiver and require a fresh application"),
        ],
        quote="Notwithstanding that the requirement for an application for payment of a supplement for any month or months has been waived under subsection (4), the Minister may require that the pensioner make an application for payment of a supplement for that month or for any of those months, and in such a case, the Minister shall, not later than fifteen days before that month or the first of those months, notify the pensioner in writing that an application is required.",
        amounts=[("notice_days", 15, 1)],
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-MINISTER", "OAS-2-PENSIONER"],
    ),
    rule(
        "OAS-11-7", "11(7)", "11", "prohibition", "the Crown",
        "No supplement may be paid to a pensioner for: (a) a month more than 11 months before receipt, deeming, or waiver of the application; (b) a month with no pension payable; (c) a month throughout which the pensioner is absent from Canada, having commenced to be absent either before or after becoming a pensioner and remained outside Canada for 6 consecutive months before that month (excluding departure month); (d) a month throughout which the pensioner is not resident in Canada, having ceased to reside in Canada either before or after becoming a pensioner 6 months before the beginning of that month; or (e) a month during which an IRPA sponsorship undertaking is in effect. IRPA sponsorship undertaking rules are outside this block.",
        conditions=[
            "(a) month is more than 11 months before the month the application is received, deemed made, or waived",
            "(b) month for which no pension may be paid to the pensioner",
            "(c) month throughout which absent from Canada, having commenced to be absent either before or after becoming a pensioner and remained outside Canada for 6 consecutive months before that month (exclusive of departure month)",
            "(d) month throughout which not resident in Canada, having ceased to reside in Canada either before or after becoming a pensioner 6 months before the beginning of that month",
            "(e) month during which an undertaking by a sponsor is in effect under the Immigration and Refugee Protection Act",
        ],
        quote="No supplement may be paid to a pensioner for (a) any month that is more than eleven months before the month in which the application is received or is deemed to have been made or in which the requirement for an application has been waived, as the case may be;",
        amounts=[
            ("max_retroactive_months", 11, 1),
            ("absence_limit_months", 6, 1),
            ("non_residence_limit_months", 6, 1),
        ],
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-APPLICATION", "OAS-2-PENSION"],
    ),
    rule(
        "OAS-11-8", "11(8)", "11", "exemption", "a person qualified before commencement (para. (a)) or a pensioner (para. (b))",
        "The sponsorship-undertaking bar in paragraph 11(7)(e) does not apply to (a) a person qualified to receive a pension or allowance immediately before paragraph (8)(a) came into force, whether or not they applied, or (b) a pensioner if a prescribed event has occurred. Prescribed events in the regulations are not encoded in this block.",
        conditions=[
            "(a) qualified to receive a pension or allowance immediately before paragraph (8)(a) came into force, whether or not applied",
            "(b) an event as provided by the regulations has occurred",
        ],
        overrides=[
            edge("exception", "11(7)", "Paragraph (7)(e) does not apply",
                 "exempts grandfathered persons and prescribed-event pensioners from the sponsorship bar in s. 11(7)(e)"),
        ],
        quote="Paragraph (7)(e) does not apply (a) to a person who was qualified to receive a pension or an allowance immediately before the day on which this paragraph comes into force, whether or not they had applied for it; or (b) to a pensioner if an event as provided by the regulations has occurred.",
        def_links=["OAS-2-PENSION", "OAS-2-ALLOWANCE", "OAS-2-PENSIONER"],
    ),

    # =====================================================================
    # Section 12: Base amounts, CPI indexation, ratchet floor, general
    # post-1997 formula, couples' combined floor, monthly base income
    # =====================================================================
    rule(
        "OAS-12-1-SINGLE", "12(1)", "12", "definition", "the Act",
        "Monthly supplement for any month in the payment quarter commencing April 1, 2005 for a person under paragraph 12(1)(a) (no pensioner spouse/common-law partner) or subparagraph 12(1)(b)(i) (before spouse/partner's pension begins): excess of $562.93 over $1 for each full $2 of monthly base income (floored at zero per French 'l’excédent sur'). Because Expr has no floor-to-multiple-of-2 operator, mbiRounded carries monthly base income already rounded down to a multiple of $2.",
        conditions=[
            "month is in the payment quarter commencing April 1, 2005",
            "applies to paragraph (a) (not described in (b)) or subparagraph (b)(i) (month before first month spouse/common-law partner's pension may be paid)",
        ],
        quote="The amount of the supplement that may be paid to a pensioner for any month in the payment quarter commencing on April 1, 2005 is, (a) in the case of a person other than a person described in paragraph (b), five hundred and sixty-two dollars and ninety-three cents,",
        formula=excess(lit("56293/100"), rate("1/2", var("mbiRounded"))),
        amounts=[("april_2005_single_max_dollars", 56293, 100), ("reduction_rate", 1, 2)],
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER", "OAS-2-PENSION", "OAS-2-COMMON-LAW-PARTNER", "OAS-12-6-A", "OAS-12-6-B"],
    ),
    rule(
        "OAS-12-1-COUPLE", "12(1)", "12", "definition", "the Act",
        "Monthly supplement for any month in the payment quarter commencing April 1, 2005 for a person under subparagraph 12(1)(b)(ii) (whose spouse or common-law partner is also a pensioner, starting with the first month the spouse/partner's pension may be paid): excess of $366.67 over $1 for each full $2 of monthly base income (floored at zero per French 'l’excédent sur'). mbiRounded carries monthly base income rounded down to a multiple of $2.",
        conditions=[
            "month is in the payment quarter commencing April 1, 2005",
            "on the day immediately before that payment quarter, had a spouse or common-law partner to whom a pension may be paid for any month in that payment quarter",
            "month is on or after the first month for which a pension may be paid to the spouse or common-law partner",
        ],
        quote="three hundred and sixty-six dollars and sixty-seven cents, minus one dollar for each full two dollars of the pensioner’s monthly base income.",
        formula=excess(lit("36667/100"), rate("1/2", var("mbiRounded"))),
        amounts=[("april_2005_couple_max_dollars", 36667, 100), ("reduction_rate", 1, 2)],
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER", "OAS-2-PENSION", "OAS-2-COMMON-LAW-PARTNER", "OAS-12-6-C2"],
    ),
    rule(
        "OAS-12-1.1-SINGLE", "12(1.1)", "12", "definition", "the Act",
        "For any month in the payment quarter commencing January 1, 2006, adds $18 to the supplement otherwise payable for a pensioner described in paragraph 12(1)(a) or subparagraph 12(1)(b)(i).",
        conditions=[
            "month is in the payment quarter commencing January 1, 2006",
            "pensioner is described in s. 12(1)(a) or s. 12(1)(b)(i)",
        ],
        quote="The amount of the supplement that may be paid to a pensioner for any month in the payment quarter commencing on January 1, 2006 is the amount of the supplement that would otherwise be payable plus (a) eighteen dollars, in the case of a person described in paragraph (1)(a) or subparagraph (1)(b)(i);",
        formula=add(var("baseSupp"), lit(18)),
        amounts=[("jan_2006_single_add_dollars", 18, 1)],
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER"],
    ),
    rule(
        "OAS-12-1.1-COUPLE", "12(1.1)", "12", "definition", "the Act",
        "For any month in the payment quarter commencing January 1, 2006, adds $14.50 to the supplement otherwise payable for a pensioner described in subparagraph 12(1)(b)(ii).",
        conditions=[
            "month is in the payment quarter commencing January 1, 2006",
            "pensioner is described in s. 12(1)(b)(ii)",
        ],
        quote="(b) fourteen dollars and fifty cents, in the case of a person described in subparagraph (1)(b)(ii).",
        formula=add(var("baseSupp"), lit("29/2")),
        amounts=[("jan_2006_couple_add_dollars", 29, 2)],
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER"],
    ),
    rule(
        "OAS-12-1.2-SINGLE", "12(1.2)", "12", "definition", "the Act",
        "For any month in the payment quarter commencing January 1, 2007, adds $18 to the supplement otherwise payable for a pensioner described in paragraph 12(1)(a) or subparagraph 12(1)(b)(i).",
        conditions=[
            "month is in the payment quarter commencing January 1, 2007",
            "pensioner is described in s. 12(1)(a) or s. 12(1)(b)(i)",
        ],
        quote="The amount of the supplement that may be paid to a pensioner for any month in the payment quarter commencing on January 1, 2007 is the amount of the supplement that would otherwise be payable plus (a) eighteen dollars, in the case of a person described in paragraph (1)(a) or subparagraph (1)(b)(i);",
        formula=add(var("baseSupp"), lit(18)),
        amounts=[("jan_2007_single_add_dollars", 18, 1)],
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER"],
    ),
    rule(
        "OAS-12-1.2-COUPLE", "12(1.2)", "12", "definition", "the Act",
        "For any month in the payment quarter commencing January 1, 2007, adds $14.50 to the supplement otherwise payable for a pensioner described in subparagraph 12(1)(b)(ii).",
        conditions=[
            "month is in the payment quarter commencing January 1, 2007",
            "pensioner is described in s. 12(1)(b)(ii)",
        ],
        quote="(b) fourteen dollars and fifty cents, in the case of a person described subparagraph (1)(b)(ii).",
        formula=add(var("baseSupp"), lit("29/2")),
        amounts=[("jan_2007_couple_add_dollars", 29, 2)],
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER"],
    ),
    rule(
        "OAS-12-2", "12(2)", "12", "definition", "the Act",
        "Subject to subsections 12(1.1) and 12(1.2), for any month in a payment quarter commencing after June 30, 2005, the supplement is the excess (floored at zero per French 'l’excédent sur') of the immediately preceding three-month period's maximum supplement multiplied by the adjustment-quarter Consumer Price Index ratio over $1 for each full $2 of monthly base income. Because Expr has no division-by-variable or floor-to-multiple-of-2 operator, cpiRatio carries the precomputed CPI ratio and mbiRounded carries monthly base income rounded down to a multiple of $2.",
        conditions=[
            "month is in any payment quarter commencing after June 30, 2005",
        ],
        overrides=[
            edge("subjectTo", "12(1.1)", "Subject to subsections (1.1) and (1.2)",
                 "yields to the January 2006 and January 2007 statutory additions"),
            edge("subjectTo", "12(1.2)", "Subject to subsections (1.1) and (1.2)", ""),
        ],
        quote="Subject to subsections (1.1) and (1.2), the amount of the supplement that may be paid to a pensioner for any month in any payment quarter commencing after June 30, 2005 is the amount obtained by multiplying",
        formula=excess(mul(var("prevMax"), var("cpiRatio")), rate("1/2", var("mbiRounded"))),
        amounts=[("reduction_rate", 1, 2)],
        def_links=[
            "OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER",
            "OAS-2-CPI", "OAS-2-FIRST-ADJ-Q", "OAS-2-SECOND-ADJ-Q",
            "OAS-12-6-A", "OAS-12-6-B", "OAS-12-6-C2",
        ],
    ),
    rule(
        "OAS-12-3", "12(3)", "12", "definition", "the Act",
        "Notwithstanding subsection 12(2), the maximum monthly supplement for any payment quarter shall not be less than the maximum monthly supplement for the immediately preceding three-month period (downward-ratchet floor).",
        overrides=[
            edge("notwithstanding", "12(2)", "Notwithstanding subsection (2)",
                 "prevents quarterly CPI indexation from reducing the maximum GIS below the previous quarter"),
        ],
        quote="Notwithstanding subsection (2), the maximum amount of the supplement that may be paid to a pensioner for any month in a payment quarter shall be not less than the maximum amount of the supplement that was or may be paid to a pensioner for any month in the three month period immediately before that payment quarter.",
        formula=greater(var("indexedMax"), var("prevMax")),
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER"],
    ),
    rule(
        "OAS-12-4", "12(4)", "12", "applicationGate", "the Act",
        "Where the Consumer Price Index for the first adjustment quarter is lower than for the second adjustment quarter, (a) no adjustment under subsection 12(2) is made for that quarter, and (b) no adjustment is made for subsequent quarters until a subsequent quarter's first adjustment quarter CPI exceeds the frozen second adjustment quarter CPI, in which case that frozen quarter is deemed the second adjustment quarter for that subsequent payment quarter.",
        conditions=[
            "CPI for the first adjustment quarter is lower than CPI for the second adjustment quarter",
            "freeze persists across subsequent payment quarters until a subsequent quarter's first adjustment quarter CPI exceeds the frozen second adjustment quarter CPI",
        ],
        overrides=[
            edge("exception", "12(2)",
                 "no supplement adjustment shall be made pursuant to subsection (2)",
                 "suspends s. 12(2) quarterly CPI adjustments during CPI deflation until recovery"),
            edge("deeming", "the second adjustment quarter relating to the subsequent payment quarter",
                 "shall be deemed to be the second adjustment quarter that relates to that subsequent payment quarter",
                 "carries forward the pre-deflation second adjustment quarter CPI baseline once CPI recovers"),
        ],
        quote="Where, in relation to any payment quarter, the Consumer Price Index for the first adjustment quarter is lower than the Consumer Price Index for the second adjustment quarter, (a) no supplement adjustment shall be made pursuant to subsection (2) in respect of that payment quarter;",
        def_links=["OAS-2-PAYMENT-QUARTER", "OAS-2-CPI", "OAS-2-FIRST-ADJ-Q", "OAS-2-SECOND-ADJ-Q", "OAS-2-SUPPLEMENT"],
    ),
    rule(
        "OAS-12-5", "12(5)", "12", "definition", "the Act",
        "Despite subsection 12(2), for any month after December 1997, the monthly supplement is determined by [(A - B) × C] - D/2, where A is the maximum supplement otherwise payable plus the amount of the full monthly pension (excluding s. 7.1(1)/(2) increases per s. 2.1(1)), B is the pensioner's monthly pension (excluding s. 7.1(1)/(2) increases per s. 2.1(2)), C is the pensioner's special qualifying factor for the month, and D is the pensioner's monthly base income rounded down to a multiple of $2. Rounding of D to a multiple of $2 is supplied via mbiRounded because Expr has no floor-to-multiple-of-2 operator.",
        conditions=[
            "month is after December 1997",
            "D is monthly base income rounded down to the next lower multiple of $2 where not already a multiple of $2",
        ],
        overrides=[
            edge("notwithstanding", "12(2)", "Despite subsection (2)",
                 "supersedes s. 12(2) with the general post-December 1997 formula incorporating partial pensions and special qualifying factor"),
        ],
        quote="Despite subsection (2), the amount of the supplement that may be paid to a pensioner for any month after December 1997 is the amount determined by the formula",
        formula=sub(
            mul(sub(add(var("maxSupp"), var("fullPension")), var("pension")), var("sqf")),
            rate("1/2", var("mbiRounded")),
        ),
        amounts=[("mbi_reduction_divisor", 1, 2)],
        def_links=[
            "OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PENSION", "OAS-2-SQF",
            "OAS-2.1-1", "OAS-2.1-2",
            "OAS-12-6-A", "OAS-12-6-B", "OAS-12-6-C2",
        ],
    ),
    rule(
        "OAS-12-5.1", "12(5.1)", "12", "power", "the Minister",
        "Notwithstanding subsection 12(2), where the aggregate monthly pensions (excluding s. 7.1(1)/(2) deferral increases per s. 2.1(2)) and supplements payable to two pensioner spouses/common-law partners is less than the pension and supplement payable to one of them if the other were not a pensioner, the Minister may pay to one of them the excess (floored at zero per French 'l’excédent du montant visé à l’alinéa a) sur le total visé à l’alinéa b)') of the supplement that would be payable if the other were not a pensioner over the other's pension and supplement.",
        conditions=[
            "both individuals are pensioners and are each other's spouse or common-law partner",
            "aggregate pensions and supplements payable to both for the month is less than the pension and supplement payable to one of them if the other were not a pensioner",
        ],
        overrides=[
            edge("notwithstanding", "12(2)", "notwithstanding subsection (2)",
                 "authorizes topping up a dual-pensioner couple so their combined OAS+GIS is never below a single-pensioner household"),
        ],
        quote="Where the aggregate of the pensions and supplements payable for a month to two pensioners each of whom is the other’s spouse or common-law partner is less than the aggregate of the pension and supplement that would be payable for that month to one of them if the other were not a pensioner, the Minister may, notwithstanding subsection (2), pay to one of them for that month",
        formula=excess(var("suppIfSingle"), add(var("otherPension"), var("otherSupp"))),
        def_links=["OAS-2-PENSION", "OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-MINISTER", "OAS-2.1-2"],
    ),
    rule(
        "OAS-12-6-A", "12(6)", "12", "definition", "the Act",
        "In section 12, “monthly base income” under paragraph (a) (for a person other than an applicant in paragraph (b) or (c)) is 1/12 of that person's income for the base calendar year.",
        conditions=[
            "person is not an applicant described in paragraph 12(6)(b) or (c)",
        ],
        quote="In this section, monthly base income means, in relation to the calculation of the supplement for a month in any given payment quarter, (a) in the case of a person other than an applicant described in paragraph (b) or (c), one-twelfth of the income of that person for the base calendar year;",
        formula=rate("1/12", var("inc")),
        amounts=[("monthly_divisor_single", 1, 12)],
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-QUARTER", "OAS-2-APPLICANT", "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR"],
    ),
    rule(
        "OAS-12-6-B", "12(6)", "12", "definition", "the Act",
        "In section 12, “monthly base income” under paragraph (b) (applicant with a non-pensioner spouse/common-law partner) and subparagraph (c)(i) (applicant whose spouse/common-law partner may be paid a pension for any month in the payment period, for months before the first month that pension may be paid) is A/24 - B/2, where A is the couple's combined base calendar year income and B is the full monthly pension (calculated without regard to s. 7(5), and excluding s. 7.1(1)/(2) increases per s. 2.1(1)) times the applicant's special qualifying factor, rounded up to a multiple of $4. Section 7(5) is in Part I (oas-pension, unencoded); rounding B up to a multiple of $4 is supplied via bRounded.",
        conditions=[
            "under para. (b): on the day immediately before the current payment period, applicant was the spouse or common-law partner of a person to whom no pension may be paid for any month in the current payment period",
            "under subpara. (c)(i): on the day immediately before the current payment period, applicant was the spouse or common-law partner of a person to whom a pension may be paid for any month in the payment period, and the month is before the first month for which that pension may be paid",
            "B is full monthly pension (without regard to s. 7(5), excluding s. 7.1(1)/(2) per s. 2.1(1)) × special qualifying factor, rounded up to the next higher multiple of $4 if not a multiple of $4",
        ],
        overrides=[
            edge("exception", "7(5)",
                 "calculated without regard to subsection 7(5)",
                 "disregards the s. 7(5) age-75 10% pension increase when computing the B offset in s. 12(6)(b)"),
        ],
        quote="(b) in the case of an applicant who, on the day immediately before the current payment period, was the spouse or common-law partner of a person to whom no pension may be paid for any month in the current payment period, the amount determined by the formula",
        formula=sub(rate("1/24", add(var("inc"), var("incSpouse"))), rate("1/2", var("bRounded"))),
        amounts=[
            ("couple_income_divisor", 1, 24),
            ("pension_offset_divisor", 1, 2),
            ("b_rounding_multiple_dollars", 4, 1),
        ],
        def_links=[
            "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-QUARTER", "OAS-2-PAYMENT-PERIOD",
            "OAS-2-APPLICANT", "OAS-10-CURRENT-PP", "OAS-2-COMMON-LAW-PARTNER",
            "OAS-2-PENSION", "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR",
            "OAS-2-PENSIONER", "OAS-2-SQF", "OAS-2.1-1",
        ],
    ),
    rule(
        "OAS-12-6-C2", "12(6)", "12", "definition", "the Act",
        "In section 12, “monthly base income” under subparagraph (c)(ii) for an applicant whose spouse/common-law partner may be paid a pension in the payment period, starting with the first month the spouse/partner's pension may be paid, is 1/24 of the couple's aggregate income for the base calendar year.",
        conditions=[
            "on the day immediately before the current payment period, applicant was the spouse or common-law partner of a person to whom a pension may be paid for any month in the payment period",
            "month is on or after the first month for which a pension may be paid to the spouse or common-law partner",
        ],
        quote="(ii) in respect of any month in that payment period commencing with the first month for which a pension may be paid to the spouse or common-law partner, one twenty-fourth of the aggregate of the incomes of the applicant and the spouse or common-law partner for the base calendar year.",
        formula=rate("1/24", add(var("inc"), var("incSpouse"))),
        amounts=[("couple_income_divisor", 1, 24)],
        def_links=[
            "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-QUARTER",
            "OAS-2-APPLICANT", "OAS-10-CURRENT-PP", "OAS-2-PAYMENT-PERIOD",
            "OAS-2-COMMON-LAW-PARTNER", "OAS-2-PENSION", "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR",
        ],
    ),

    # =====================================================================
    # Section 12.1: GIS Top-Up, July 2016 increase, CPI indexation & ratchet
    # =====================================================================
    rule(
        "OAS-12.1-1A", "12.1(1)", "12.1", "definition", "the Act",
        "Additional GIS top-up under subsection 12.1(1) paragraph (a) of C (pensioner referred to in s. 12(1)(a) who has no spouse or common-law partner) for any month in a payment quarter beginning after June 30, 2011: A × B - C/4 where A is $50 (before 12.1(2.1)/(3) adjustments), B is the pensioner's special qualifying factor, and C is 1/12 of base calendar year income in excess of $2,000, rounded down to a multiple of $4. The formula models unrounded C because Expr has no floor-to-multiple-of-4 operator (exact whenever income - $2,000 is a multiple of $48).",
        conditions=[
            "month is in a payment quarter beginning after June 30, 2011",
            "pensioner is referred to in paragraph 12(1)(a) and has no spouse or common-law partner",
            "statute rounds C down to the next lower multiple of $4 (marked gap in Expr)",
        ],
        quote="The amount that may be added to the amount of the supplement that may be paid under section 12 to a pensioner referred to in paragraph 12(1)(a) for any month in a payment quarter beginning after June 30, 2011 is the amount determined by the formula",
        formula=sub(
            mul(lit(50), var("sqf")),
            rate("1/4", rate("1/12", excess(var("inc"), lit(2000)))),
        ),
        amounts=[
            ("topup_A_base_dollars", 50, 1),
            ("topup_C_divisor", 1, 4),
            ("monthly_divisor", 1, 12),
            ("single_income_threshold_dollars", 2000, 1),
        ],
        def_links=[
            "OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER",
            "OAS-2-SQF", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR",
        ],
    ),
    rule(
        "OAS-12.1-1B", "12.1(1)", "12.1", "definition", "the Act",
        "Additional GIS top-up under subsection 12.1(1) paragraph (b) of C (pensioner referred to in s. 12(1)(a) who had a spouse or common-law partner receiving no benefit for any month in the current payment period) for any month in a payment quarter beginning after June 30, 2011: A × B - C/4 where A is $50, B is special qualifying factor, and C is 1/24 of combined base calendar year income in excess of $4,000, rounded down to a multiple of $4 (marked gap in Expr; exact whenever combined income - $4,000 is a multiple of $96).",
        conditions=[
            "month is in a payment quarter beginning after June 30, 2011",
            "pensioner is referred to in paragraph 12(1)(a) and on the day before the current payment period had a spouse or common-law partner to whom no benefit may be paid for any month in the current payment period",
            "statute rounds C down to the next lower multiple of $4 (marked gap in Expr)",
        ],
        quote="in the case of a pensioner who, on the day immediately before the current payment period, had a spouse or common-law partner to whom no benefit may be paid for any month in the current payment period, 1/24 of the aggregate of the income of the pensioner and his or her spouse or common-law partner for the base calendar year in excess of $4,000 rounded, if it is not a multiple of four dollars, to the next lower multiple of four dollars.",
        formula=sub(
            mul(lit(50), var("sqf")),
            rate("1/4", rate("1/24", excess(add(var("inc"), var("incSpouse")), lit(4000)))),
        ),
        amounts=[
            ("topup_A_base_dollars", 50, 1),
            ("topup_C_divisor", 1, 4),
            ("couple_monthly_divisor", 1, 24),
            ("couple_income_threshold_dollars", 4000, 1),
        ],
        def_links=[
            "OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER",
            "OAS-2-SQF", "OAS-10-CURRENT-PP", "OAS-2-COMMON-LAW-PARTNER",
            "OAS-2-BENEFIT", "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR",
        ],
    ),
    rule(
        "OAS-12.1-2A", "12.1(2)", "12.1", "definition", "the Act",
        "Additional GIS top-up under subsection 12.1(2) paragraph (a) of A (pensioner referred to in subparagraph 12(1)(b)(i), before spouse/partner's pension begins) for any month in a payment quarter beginning after June 30, 2011: A × B - C/4 where A is $50, B is special qualifying factor, and C is 1/24 of combined base calendar year income in excess of $4,000, rounded down to a multiple of $4 (marked gap in Expr).",
        conditions=[
            "month is in a payment quarter beginning after June 30, 2011",
            "pensioner is referred to in subparagraph 12(1)(b)(i)",
            "statute rounds C down to the next lower multiple of $4 (marked gap in Expr)",
        ],
        quote="The amount that may be added to the amount of the supplement that may be paid under section 12 to a pensioner referred to in paragraph 12(1)(b) for any month in a payment quarter beginning after June 30, 2011 is the amount determined by the formula",
        formula=sub(
            mul(lit(50), var("sqf")),
            rate("1/4", rate("1/24", excess(add(var("inc"), var("incSpouse")), lit(4000)))),
        ),
        amounts=[
            ("topup_A_base_dollars", 50, 1),
            ("topup_C_divisor", 1, 4),
            ("couple_monthly_divisor", 1, 24),
            ("couple_income_threshold_dollars", 4000, 1),
        ],
        def_links=[
            "OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER",
            "OAS-2-SQF", "OAS-2-INCOME", "OAS-2-COMMON-LAW-PARTNER", "OAS-10-BASE-CAL-YEAR",
        ],
    ),
    rule(
        "OAS-12.1-2B", "12.1(2)", "12.1", "definition", "the Act",
        "Additional GIS top-up under subsection 12.1(2) paragraph (b) of A (pensioner referred to in subparagraph 12(1)(b)(ii), both pensioners) for any month in a payment quarter beginning after June 30, 2011: A × B - C/4 where A is $35, B is special qualifying factor, and C is 1/24 of combined base calendar year income in excess of $4,000, rounded down to a multiple of $4 (marked gap in Expr).",
        conditions=[
            "month is in a payment quarter beginning after June 30, 2011",
            "pensioner is referred to in subparagraph 12(1)(b)(ii)",
            "statute rounds C down to the next lower multiple of $4 (marked gap in Expr)",
        ],
        quote="in the case of a pensioner referred to in subparagraph 12(1)(b)(ii), $35;",
        formula=sub(
            mul(lit(35), var("sqf")),
            rate("1/4", rate("1/24", excess(add(var("inc"), var("incSpouse")), lit(4000)))),
        ),
        amounts=[
            ("topup_A_couple_dollars", 35, 1),
            ("topup_C_divisor", 1, 4),
            ("couple_monthly_divisor", 1, 24),
            ("couple_income_threshold_dollars", 4000, 1),
        ],
        def_links=[
            "OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-PAYMENT-QUARTER",
            "OAS-2-SQF", "OAS-2-INCOME", "OAS-2-COMMON-LAW-PARTNER", "OAS-10-BASE-CAL-YEAR",
        ],
    ),
    rule(
        "OAS-12.1-2.1", "12.1(2.1)", "12.1", "definition", "the Act",
        "For any month in the payment quarter beginning July 1, 2016, adds $78.92 to the amount otherwise determined for A in subsection 12.1(1) and in paragraph (a) of A in subsection 12.1(2).",
        conditions=[
            "month is in the payment quarter beginning July 1, 2016",
            "applies to A in s. 12.1(1) and to paragraph (a) of A in s. 12.1(2)",
        ],
        overrides=[
            edge("exception", "12.1(1)",
                 "the amount determined for A in subsection (1) is the amount that would otherwise have been determined for A in that subsection for any month in that payment quarter plus $78.92",
                 "replaces element A of s. 12.1(1) for the July–September 2016 quarter"),
            edge("exception", "12.1(2)",
                 "the amount determined for A in subsection (2) in the case set out in paragraph (a) of A in that subsection is the amount that would otherwise have been determined in that case for A in that subsection for any month in that payment quarter plus $78.92",
                 "replaces element A para. (a) of s. 12.1(2) for the July–September 2016 quarter"),
        ],
        quote="For any month in the payment quarter beginning on July 1, 2016, (a) the amount determined for A in subsection (1) is the amount that would otherwise have been determined for A in that subsection for any month in that payment quarter plus $78.92;",
        formula=add(var("topupA"), lit("7892/100")),
        amounts=[("july_2016_topup_add_dollars", 7892, 100)],
        def_links=["OAS-2-PAYMENT-QUARTER", "OAS-12.1-1A", "OAS-12.1-1B", "OAS-12.1-2A", "OAS-12.1-3"],
    ),
    rule(
        "OAS-12.1-3", "12.1(3)", "12.1", "definition", "the Act",
        "Subject to subsection 12.1(2.1), for any month in a payment quarter beginning after September 30, 2011, the amount for A in subsection 12.1(1) or (2) is the immediately preceding three-month period's A multiplied by the ratio of the Consumer Price Index for the first adjustment quarter to that of the second adjustment quarter. Carried in prose because Expr has no division-by-variable operator.",
        conditions=[
            "month is in a payment quarter beginning after September 30, 2011",
        ],
        overrides=[
            edge("subjectTo", "12.1(2.1)", "Subject to subsection (2.1)",
                 "yields to the July 1, 2016 statutory $78.92 addition to A"),
            edge("exception", "12.1(1)",
                 "for the purpose of calculating the amount payable under subsection (1) or (2) for any month in a payment quarter beginning after September 30, 2011, the amount to be determined for A in that subsection is the amount obtained by multiplying",
                 "replaces the base A amount in s. 12.1(1) for every payment quarter after September 30, 2011"),
            edge("exception", "12.1(2)",
                 "for the purpose of calculating the amount payable under subsection (1) or (2) for any month in a payment quarter beginning after September 30, 2011, the amount to be determined for A in that subsection is the amount obtained by multiplying",
                 "replaces the base A amount in s. 12.1(2) for every payment quarter after September 30, 2011"),
        ],
        quote="Subject to subsection (2.1), for the purpose of calculating the amount payable under subsection (1) or (2) for any month in a payment quarter beginning after September 30, 2011, the amount to be determined for A in that subsection is the amount obtained by multiplying",
        def_links=["OAS-2-PAYMENT-QUARTER", "OAS-2-CPI", "OAS-2-FIRST-ADJ-Q", "OAS-2-SECOND-ADJ-Q"],
    ),
    rule(
        "OAS-12.1-4", "12.1(4)", "12.1", "definition", "the Act",
        "Despite subsection 12.1(3), the amount determined for A in any payment quarter shall not be less than the amount determined for A in the immediately preceding three-month period (top-up non-reduction floor).",
        overrides=[
            edge("notwithstanding", "12.1(3)", "Despite subsection (3)",
                 "prevents quarterly CPI indexation from reducing top-up A below the previous quarter"),
        ],
        quote="Despite subsection (3), the amount determined for A for any month in a payment quarter shall not be less than the amount determined for A for any month in the three-month period immediately before that payment quarter.",
        def_links=["OAS-2-PAYMENT-QUARTER"],
    ),
    rule(
        "OAS-12.1-5", "12.1(5)", "12.1", "applicationGate", "the Act",
        "If the Consumer Price Index for the first adjustment quarter is lower than for the second adjustment quarter, (a) no adjustment to A under subsection 12.1(3) is made for that quarter, and (b) no adjustment is made for subsequent quarters until a subsequent quarter's first adjustment quarter CPI exceeds the frozen second adjustment quarter CPI, in which case that frozen quarter is deemed the second adjustment quarter for that subsequent payment quarter.",
        conditions=[
            "CPI for the first adjustment quarter is lower than CPI for the second adjustment quarter",
            "freeze persists until a subsequent quarter's first adjustment quarter CPI exceeds the frozen second adjustment quarter CPI",
        ],
        overrides=[
            edge("exception", "12.1(3)",
                 "no adjustment to the amount determined for A shall be made under subsection (3)",
                 "suspends s. 12.1(3) quarterly CPI adjustments to top-up A during CPI deflation until recovery"),
            edge("deeming", "the second adjustment quarter relating to the subsequent payment quarter for top-up A",
                 "is deemed to be the second adjustment quarter that relates to that subsequent payment quarter",
                 "carries forward the pre-deflation second adjustment quarter CPI baseline for top-up A once CPI recovers"),
        ],
        quote="If, in relation to any payment quarter, the Consumer Price Index for the first adjustment quarter is lower than the Consumer Price Index for the second adjustment quarter, (a) no adjustment to the amount determined for A shall be made under subsection (3) in respect of that payment quarter;",
        def_links=["OAS-2-PAYMENT-QUARTER", "OAS-2-CPI", "OAS-2-FIRST-ADJ-Q", "OAS-2-SECOND-ADJ-Q"],
    ),

    # =====================================================================
    # Section 13: Pre-July 1, 1999 historical income calculation
    # =====================================================================
    rule(
        "OAS-13", "13", "13", "definition", "the Act",
        "For determining supplement payable for any month before July 1, 1999, income for a calendar year is income computed under the Income Tax Act except that deductions apply for: (a) employment earnings exemption (lesser of $500 and 1/5 of employment income, carried in the typed formula), EI employee premiums, and CPP/QPP employee contributions; (b) CPP/QPP self-employed contributions and EI Part VII.1 premiums; and (c) to the extent included, OAS/provincial benefits, Family Allowances Act / provincial equivalents, CPP/QPP death benefits, prescribed home-insulation/energy-conversion grants (ITA ss. 12(1)(u), 56(1)(s)), and qualifying social assistance. External statutes are not encoded in this block.",
        conditions=[
            "applies only for determining the amount of supplement payable for a month before July 1, 1999",
        ],
        overrides=[
            edge("exception", "Income Tax Act computation of income (pre-July 1999)",
                 "except that",
                 "modifies Income Tax Act income for pre-July 1, 1999 months via deductions in paragraphs (a) to (c)"),
        ],
        quote="For the purposes of determining the amount of supplement that may be paid to a pensioner for a month before July 1, 1999, the income for a calendar year of a person or an applicant is the income of that person or applicant for that year computed in accordance with the Income Tax Act , except that",
        formula=lesser(lit(500), rate("1/5", var("empInc"))),
        amounts=[("pre_1999_employment_cap_dollars", 500, 1), ("pre_1999_employment_rate", 1, 5)],
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PENSIONER", "OAS-2-INCOME", "OAS-2-APPLICANT", "OAS-2-BENEFIT"],
    ),

    # =====================================================================
    # Section 14: Statement of income, waivers, estimates & option-year
    # estimated income elections (10 rules)
    # =====================================================================
    rule(
        "OAS-14-1", "14(1)", "14", "duty", "an applicant for a supplement",
        "Every person who applies for a supplement for a current payment period shall include a statement of their income for the base calendar year in the application.",
        quote="Every person by whom an application for a supplement in respect of a current payment period is made shall, in the application, make a statement of the person’s income for the base calendar year.",
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-10-CURRENT-PP", "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR"],
    ),
    rule(
        "OAS-14-1.01", "14(1.01)", "14", "power", "the Minister",
        "The Minister may waive the subsection 14(1) income-statement requirement if that information has been made available to the Minister under this Act, in which case the statement is deemed to have been made for the purposes of Part II.",
        conditions=[
            "the income information has been made available to the Minister under this Act",
        ],
        overrides=[
            edge("exception", "14(1)",
                 "The Minister may waive the requirement to make a statement of income under subsection (1)",
                 "displaces the s. 14(1) duty to file a statement of income when information is already available"),
            edge("deeming", "the subsection 14(1) statement of income as made for Part II",
                 "the statement is deemed to have been made for the purposes of this Part",
                 "treats a waived income statement as filed for all Part II purposes"),
        ],
        quote="The Minister may waive the requirement to make a statement of income under subsection (1) if that information has been made available to the Minister under this Act and, in that case, the statement is deemed to have been made for the purposes of this Part.",
        def_links=["OAS-2-MINISTER", "OAS-2-INCOME"],
    ),
    rule(
        "OAS-14-1.1", "14(1.1)", "14", "power", "the Minister",
        "If the application requirement for any month was waived under subsection 11(3.1) or 11(4), the Minister may, based on available information, estimate the base calendar year income of (a) the applicant, and (b) for an applicant described in subsection 15(2), the applicant's spouse or common-law partner.",
        conditions=[
            "the requirement for an application was waived under s. 11(3.1) or s. 11(4)",
        ],
        quote="If the requirement for an application for payment of a supplement for any month has been waived under subsection 11(3.1) or (4), the Minister may, on the basis of the information available to him or her, (a) estimate the applicant’s income for the base calendar year; and (b) in the case of an applicant who is a person described in subsection 15(2), estimate the income of the applicant’s spouse or common-law partner for the base calendar year.",
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-MINISTER", "OAS-2-APPLICANT", "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR", "OAS-2-COMMON-LAW-PARTNER"],
    ),
    rule(
        "OAS-14-1.2", "14(1.2)", "14", "power", "the Minister",
        "Where a person's income for a base calendar year has been estimated under subsection 14(1.1), the Minister may require that the person make a statement of their income for any month in that year.",
        conditions=[
            "the person's income for a base calendar year has been estimated under s. 14(1.1)",
        ],
        quote="Where a person’s income for a base calendar year has been estimated under subsection (1.1), the Minister may require that the person make a statement to the Minister of their income for any month in that year.",
        def_links=["OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR", "OAS-2-MINISTER"],
    ),
    rule(
        "OAS-14-2", "14(2)", "14", "permission", "an applicant or their spouse or common-law partner who filed under paragraph 15(2)(a)",
        "If during a current payment period the person ceases to hold an office or employment or carry on a business, they may (no later than the end of the second payment period after the current payment period, in addition to the s. 14(1) or s. 15(2)(a) statement) file an estimated income statement for that calendar year equal to: (a) annualized post-cessation pension income (divided by remaining months × 12), (b) income from other offices, employments, or businesses for that year, and (c) base calendar year income calculated as though they had no office/employment/business income and no pension income. Carried in prose because annualization divides by a variable month count.",
        conditions=[
            "ceases to hold an office or employment or carry on a business in the current payment period",
            "filed not later than the end of the second payment period after the current payment period",
            "filed in addition to the s. 14(1) statement (applicant) or s. 15(2)(a) statement (spouse/common-law partner)",
        ],
        overrides=[
            edge("deeming", "base calendar year income under paragraph (c) excluding employment, business, and pension income",
                 "calculated as though, for that year, the person had no income from any office or employment or any business and no pension income",
                 "strips employment, business, and pension income from base calendar year income in the option-year estimate"),
        ],
        quote="If in a current payment period a person who is an applicant, or is an applicant’s spouse or common-law partner who has filed a statement as described in paragraph 15(2)(a), ceases to hold an office or employment or ceases to carry on a business, that person may, not later than the end of the second payment period after the current payment period,",
        amounts=[("annualization_months", 12, 1)],
        def_links=["OAS-10-CURRENT-PP", "OAS-2-APPLICANT", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-PAYMENT-PERIOD", "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR"],
    ),
    rule(
        "OAS-14-3", "14(3)", "14", "permission", "an applicant or their spouse or common-law partner who filed under paragraph 15(2)(a)",
        "Despite subsection 14(2), if the person ceases to hold an office or employment or carry on a business in the last month (December) of a calendar year ending in the current payment period, they may file an estimated income statement for the immediately following calendar year (no later than the end of the second payment period after the current payment period) equal to: (a) pension income received in that year, (b) other office/employment/business income for that year, and (c) base calendar year income calculated as though they had no office/employment/business income and no pension income.",
        conditions=[
            "ceases office/employment/business in the last month of a calendar year ending in the current payment period",
            "filed not later than the end of the second payment period after the current payment period",
            "filed in addition to the s. 14(1) or s. 15(2)(a) statement",
        ],
        overrides=[
            edge("notwithstanding", "14(2)", "Despite subsection (2)",
                 "shifts the option-year estimate to the next calendar year when cessation occurs in December"),
            edge("deeming", "base calendar year income under paragraph (c) excluding employment, business, and pension income",
                 "calculated as though, for that year, the person had no income from any office or employment or any business and no pension income",
                 "strips employment, business, and pension income from base calendar year income"),
        ],
        quote="Despite subsection (2), if in the last month of a calendar year that ends in the current payment period a person who is an applicant, or is an applicant’s spouse or common-law partner who has filed a statement as described in paragraph 15(2)(a), ceases to hold an office or employment or ceases to carry on a business, the person may, not later than the end of the second payment period after the current payment period,",
        def_links=["OAS-10-CURRENT-PP", "OAS-2-APPLICANT", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-PAYMENT-PERIOD", "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR"],
    ),
    rule(
        "OAS-14-4", "14(4)", "14", "permission", "an applicant or their spouse or common-law partner who filed under paragraph 15(2)(a)",
        "If during a current payment period the person suffers a loss of income due to termination of or reduction in pension income, they may (no later than the end of the second payment period after the current payment period, in addition to the s. 14(1) or s. 15(2)(a) statement) file an estimated income statement for that calendar year equal to: (a) annualized pension income from the month of loss onward (divided by months × 12), (b) office/employment/business income for that year, and (c) base calendar year income calculated as though they had no office/employment/business income and no pension income.",
        conditions=[
            "suffers a loss of income due to termination of or reduction in pension income during the current payment period",
            "filed not later than the end of the second payment period after the current payment period",
            "filed in addition to the s. 14(1) or s. 15(2)(a) statement",
        ],
        overrides=[
            edge("deeming", "base calendar year income under paragraph (c) excluding employment, business, and pension income",
                 "calculated as though, for that year, the person had no income from any office or employment or any business and no pension income",
                 "strips employment, business, and pension income from base calendar year income"),
        ],
        quote="If in a current payment period a person who is an applicant, or is an applicant’s spouse or common-law partner who has filed a statement as described in paragraph 15(2)(a), suffers a loss of income due to termination of or reduction in pension income, the person may, not later than the end of the second payment period after the current payment period,",
        amounts=[("annualization_months", 12, 1)],
        def_links=["OAS-10-CURRENT-PP", "OAS-2-APPLICANT", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-INCOME", "OAS-2-PAYMENT-PERIOD", "OAS-10-BASE-CAL-YEAR"],
    ),
    rule(
        "OAS-14-5", "14(5)", "14", "permission", "an applicant or their spouse or common-law partner who filed under paragraph 15(2)(a)",
        "If the person ceased holding an office or employment or carrying on a business either (a) in the last calendar year ending before the payment period, or (b) in a month before the payment period and after that calendar year, they may (not later than the end of the immediately following payment period, in addition to the s. 14(1) or s. 15(2)(a) statement) file an estimated income statement for the calendar year ending in the current payment period, using (a) full-year pension income or (b) annualized post-cessation pension income (× 12), plus other employment/business income and base calendar year income calculated as though they had no employment, business, or pension income.",
        conditions=[
            "(a) cessation occurred in the last calendar year ending before the payment period, OR (b) cessation occurred in a month after that calendar year and before the payment period",
            "filed not later than the end of the payment period immediately after the current payment period",
            "filed in addition to the s. 14(1) or s. 15(2)(a) statement",
        ],
        overrides=[
            edge("deeming", "base calendar year income under subparagraph 14(5)(a)(iii) excluding employment, business, and pension income",
                 "calculated as though, for that year, the person had no income from any office or employment or any business and no pension income",
                 "first deeming of s. 14(5) (subparagraph (a)(iii)): strips employment, business, and pension income from base calendar year income"),
            edge("deeming", "base calendar year income under subparagraph 14(5)(b)(iii) excluding employment, business, and pension income",
                 "calculated as though, for that year, the person had no income from any office or employment or any business and no pension income",
                 "second deeming of s. 14(5) (subparagraph (b)(iii))"),
        ],
        quote="If, in the circumstances described in paragraphs (a) and (b), a person who is an applicant, or is an applicant’s spouse or common-law partner who has filed a statement as described in paragraph 15(2)(a), ceases to hold an office or employment or ceases to carry on a business, the person may, not later than the end of the payment period that is immediately after the current payment period,",
        amounts=[("annualization_months", 12, 1)],
        def_links=["OAS-2-APPLICANT", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-PAYMENT-PERIOD", "OAS-10-CURRENT-PP", "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR"],
    ),
    rule(
        "OAS-14-6", "14(6)", "14", "permission", "an applicant or their spouse or common-law partner who filed under paragraph 15(2)(a)",
        "If the person suffered a loss of income due to termination of or reduction in pension income either (a) in the last calendar year ending before the payment period, or (b) in a month before the payment period and after that calendar year, they may (not later than the end of the immediately following payment period, in addition to the s. 14(1) or s. 15(2)(a) statement) file an estimated income statement for the calendar year ending in the current payment period, using (a) full-year pension income or (b) annualized pension income from the month of loss onward (× 12), plus employment/business income and base calendar year income calculated as though they had no employment, business, or pension income.",
        conditions=[
            "(a) loss suffered in the last calendar year ending before the payment period, OR (b) loss suffered in a month after that calendar year and before the payment period",
            "filed not later than the end of the payment period immediately after the current payment period",
            "filed in addition to the s. 14(1) or s. 15(2)(a) statement",
        ],
        overrides=[
            edge("deeming", "base calendar year income under subparagraph 14(6)(a)(iii) excluding employment, business, and pension income",
                 "calculated as though, for that year, the person had no income from any office or employment or any business and no pension income",
                 "first deeming of s. 14(6) (subparagraph (a)(iii)): strips employment, business, and pension income from base calendar year income"),
            edge("deeming", "base calendar year income under subparagraph 14(6)(b)(iii) excluding employment, business, and pension income",
                 "calculated as though, for that year, the person had no income from any office or employment or any business and no pension income",
                 "second deeming of s. 14(6) (subparagraph (b)(iii))"),
        ],
        quote="If, in the circumstances described in paragraph (a) or (b), a person who is an applicant, or is an applicant’s spouse or common-law partner who has filed a statement as described in paragraph 15(2)(a), suffers a loss of income due to a termination of or reduction in pension income, the person may, not later than the end of the payment period that is immediately after the current payment period,",
        amounts=[("annualization_months", 12, 1)],
        def_links=["OAS-2-APPLICANT", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-INCOME", "OAS-2-PAYMENT-PERIOD", "OAS-10-CURRENT-PP", "OAS-10-BASE-CAL-YEAR"],
    ),
    rule(
        "OAS-14-7", "14(7)", "14", "prohibition", "the Crown",
        "Where an estimated income statement is filed under subsection 14(2), (3), or (4), no supplement calculated on that statement may be paid to the applicant for any month in the current payment period before (a) the month immediately following the month shown in the statement as the cessation month, or (b) the month shown in the statement as the month in which the pension-income loss was suffered.",
        conditions=[
            "a statement of estimated income was filed under s. 14(2), (3), or (4)",
            "(a) for employment/business cessation: month is before the month immediately following the month shown in the statement as the month of cessation",
            "(b) for pension-income loss: month is before the month shown in the statement as the month in which the loss was suffered",
        ],
        quote="Where under subsection (2), (3) or (4) a statement of estimated income is filed by an applicant or an applicant’s spouse or common-law partner, no supplement calculated on the basis of that statement may be paid to the applicant for any month in the current payment period before",
        def_links=["OAS-2-INCOME", "OAS-2-APPLICANT", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-SUPPLEMENT", "OAS-10-CURRENT-PP"],
    ),

    # =====================================================================
    # Section 15: Spousal / common-law partner disclosure, processing gate,
    # waivers, involuntary-separation & incarceration directions, mid-period
    # status changes, saving clause, and notification duties (21 rules;
    # ss. 15(6) and 15(7) are repealed)
    # =====================================================================
    rule(
        "OAS-15-1", "15(1)", "15", "duty", "an applicant for a supplement",
        "Every applicant for a supplement for a payment period shall state in the application whether they have or had a spouse or common-law partner at any time during the payment period or the preceding month, and if so, their name, address, and whether to the applicant's knowledge they are a pensioner.",
        quote="Every person by whom an application for a supplement in respect of a payment period is made shall, in the application, state whether the person has or had a spouse or common-law partner at any time during the payment period or in the month before the first month of the payment period, and, if so, the name and address of the spouse or common-law partner and whether, to the person’s knowledge, the spouse or common-law partner is a pensioner.",
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-PENSIONER"],
    ),
    rule(
        "OAS-15-1.1", "15(1.1)", "15", "duty", "a person whose application was waived under subsection 11(4)",
        "If an application was waived under subsection 11(4) for a person who had no spouse or common-law partner immediately before their last paid (or applied) payment period but has one immediately before the current payment period, they must notify the Minister without delay of the date of change, the partner's name and address, and whether to their knowledge the partner is a pensioner.",
        conditions=[
            "application requirement was waived under s. 11(4)",
            "had no spouse or common-law partner immediately before the last payment period for which a supplement was paid (or, if never paid, last payment period applied for)",
            "has a spouse or common-law partner immediately before the current payment period",
        ],
        quote="If the requirement for an application for payment of a supplement for any month has been waived under subsection 11(4) for a person who did not have a spouse or common-law partner immediately before the last payment period in respect of which a supplement was paid",
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-PAYMENT-PERIOD", "OAS-10-CURRENT-PP", "OAS-2-MINISTER", "OAS-2-PENSIONER"],
    ),
    rule(
        "OAS-15-2", "15(2)", "15", "applicationGate", "the Minister",
        "Subject to subsections 15(3), 15(4.1), and 15(4.2), an application by a person who has or had a spouse or common-law partner during the payment period or the preceding month shall not be considered or dealt with until (a) the spouse/partner files a prescribed base calendar year income statement, (b) the spouse/partner applies for a supplement for the current payment period, or (c) the spouse/partner's income is estimated under subsection 14(1.1).",
        conditions=[
            "applicant has or had a spouse or common-law partner at any time during the payment period or the preceding month",
            "gate lifts once (a) spouse/partner files prescribed income statement, (b) spouse/partner applies for supplement, or (c) spouse/partner's income is estimated under s. 14(1.1)",
        ],
        overrides=[
            edge("subjectTo", "15(3)", "Subject to subsections (3), (4.1) and (4.2)",
                 "yields to Ministerial directions on non-filing/involuntary separation (15(3)), 3-month marital separation (15(4.1)), and common-law cessation (15(4.2))"),
            edge("subjectTo", "15(4.1)", "Subject to subsections (3), (4.1) and (4.2)", ""),
            edge("subjectTo", "15(4.2)", "Subject to subsections (3), (4.1) and (4.2)", ""),
        ],
        quote="Subject to subsections (3), (4.1) and (4.2), where a person makes an application for a supplement in respect of a payment period and the person has or had a spouse or common-law partner at any time during the payment period or in the month before the first month of the payment period, the application shall not be considered or dealt with until such time as",
        def_links=[
            "OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD",
            "OAS-2-COMMON-LAW-PARTNER", "OAS-2-APPLICANT", "OAS-2-PRESCRIBED",
            "OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR", "OAS-10-CURRENT-PP",
        ],
    ),
    rule(
        "OAS-15-2.1", "15(2.1)", "15", "power", "the Minister",
        "The Minister may waive the requirement to submit subsection 15(1) spousal information if it was already submitted in a joint application under subsection 19(4) (Part III, oas-allowance, not encoded in this block).",
        conditions=[
            "the information described in s. 15(1) has been submitted to the Minister in a joint application referred to in s. 19(4)",
        ],
        overrides=[
            edge("exception", "15(1)",
                 "The Minister may waive the requirement to submit the information described in subsection (1)",
                 "displaces the s. 15(1) duty to submit spousal information when already provided in a s. 19(4) joint application"),
        ],
        quote="The Minister may waive the requirement to submit the information described in subsection (1) if that information has been submitted to the Minister in a joint application referred to in subsection 19(4).",
        def_links=["OAS-2-MINISTER", "OAS-2-APPLICATION"],
    ),
    rule(
        "OAS-15-2.2", "15(2.2)", "15", "power", "the Minister",
        "The Minister may waive the requirement to file a spousal income statement under paragraph 15(2)(a) if the information is available to the Minister under this Act, in which case the statement is deemed to have been filed for Part II.",
        conditions=[
            "the spousal income information has been made available to the Minister under this Act",
        ],
        overrides=[
            edge("deeming", "the paragraph 15(2)(a) spousal statement of income as filed for Part II",
                 "the statement is deemed to have been filed for the purposes of this Part",
                 "treats a waived spousal income statement as filed for all Part II purposes"),
        ],
        quote="The Minister may waive the requirement to file a statement under paragraph (2)(a) if the information has been made available to the Minister under this Act, and, if that is the case, the statement is deemed to have been filed for the purposes of this Part.",
        def_links=["OAS-2-MINISTER"],
    ),
    rule(
        "OAS-15-2.3", "15(2.3)", "15", "duty", "the Minister",
        "If the Minister intends to waive the application requirement under subsection 11(3.1) for a person who has a spouse or common-law partner, the Minister shall notify the spouse or common-law partner in writing of that intention and provide the information regarding them that the Minister intends to rely on.",
        conditions=[
            "the Minister intends to waive the application requirement under s. 11(3.1)",
            "the person has a spouse or common-law partner",
        ],
        quote="If the Minister intends to waive the requirement for an application in respect of a person under subsection 11(3.1) and the person has a spouse or common-law partner, the Minister shall notify the spouse or common-law partner in writing of that intention and provide the spouse or common-law partner with the information regarding them on which the Minister intends to rely to approve the payment of a supplement.",
        def_links=["OAS-2-MINISTER", "OAS-2-APPLICATION", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-SUPPLEMENT"],
    ),
    rule(
        "OAS-15-2.4", "15(2.4)", "15", "duty", "the spouse or common-law partner notified under subsection 15(2.3)",
        "Before the day on which the person attains age 65, the spouse or common-law partner shall file with the Minister a statement correcting any inaccuracies in the information provided under subsection 15(2.3).",
        conditions=[
            "before the day on which the person attains 65 years of age",
            "there are inaccuracies in the information provided under s. 15(2.3)",
        ],
        quote="The person’s spouse or common-law partner shall, before the day on which the person attains 65 years of age, file with the Minister a statement in which the spouse or common-law partner corrects any inaccuracies in the information provided by the Minister under subsection (2.3).",
        amounts=[("qualifying_age_years", 65, 1)],
        def_links=["OAS-2-COMMON-LAW-PARTNER", "OAS-2-MINISTER"],
    ),
    rule(
        "OAS-15-3", "15(3)", "15", "power", "the Minister",
        "After any investigation considered necessary, the Minister may direct that a supplement application be considered and dealt with as though the applicant had no spouse or common-law partner on the last day of the previous payment period if (a) no spousal statement/application/estimate exists under s. 15(2) or s. 14(1.1), or (b) the person was involuntarily living apart from their spouse/partner in circumstances not attributable to either of them.",
        conditions=[
            "an application for a supplement in respect of a payment period has been made",
            "(a) no s. 15(2) application/statement filed/received and no s. 14(1.1) estimate made, OR (b) Minister satisfied that due to circumstances not attributable to either person, they were not living together in a dwelling maintained by either at the time of application",
        ],
        overrides=[
            edge("deeming", "the applicant's marital status on the last day of the previous payment period",
                 "as though the person did not have a spouse or common-law partner on the last day of the previous payment period",
                 "treats an involuntarily separated or non-cooperating-spouse applicant as single for GIS calculation"),
        ],
        quote="Where an application for a supplement in respect of any payment period has been made by a person, the Minister may, after any investigation of the circumstances that the Minister considers necessary, direct that the application be considered and dealt with as though the person did not have a spouse or common-law partner on the last day of the previous payment period, in any case where",
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-2-MINISTER", "OAS-2-COMMON-LAW-PARTNER", "OAS-10-PREV-PP", "OAS-2-INCOME"],
    ),
    rule(
        "OAS-15-3.1A", "15(3.1)", "15", "definition", "the Act",
        "A direction made under subsection 15(3) in respect of a payment period is deemed to be a direction made in respect of every subsequent payment period (subject to Ministerial cancellation in OAS-15-3.1B).",
        overrides=[
            edge("deeming", "continuation of a subsection 15(3) direction into every subsequent payment period",
                 "is deemed to be a direction made in respect of every subsequent payment period",
                 "carries forward an involuntary-separation or non-filing direction across payment periods until cancelled"),
        ],
        quote="A direction made under subsection (3) in respect of a payment period is deemed to be a direction made in respect of every subsequent payment period,",
        def_links=["OAS-2-PAYMENT-PERIOD"],
    ),
    rule(
        "OAS-15-3.1B", "15(3.1)", "15", "power", "the Minister",
        "After any investigation of the circumstances that the Minister considers necessary, the Minister may cancel a direction continued under subsection 15(3.1).",
        conditions=[
            "after any investigation of the circumstances that the Minister considers necessary",
        ],
        overrides=[
            edge("exception", "15(3.1)",
                 "but the Minister may, after any investigation of the circumstances that the Minister considers necessary, cancel the direction.",
                 "allows the Minister to terminate the automatic continuation of a s. 15(3) direction"),
        ],
        quote="but the Minister may, after any investigation of the circumstances that the Minister considers necessary, cancel the direction.",
        def_links=["OAS-2-MINISTER"],
    ),
    rule(
        "OAS-15-3.2", "15(3.2)", "15", "power", "the Minister",
        "After any investigation considered necessary, the Minister may direct for any month in a payment period that a supplement application be dealt with as though the applicant had no spouse or common-law partner on the last day of the previous payment period if satisfied that at any time during the preceding month the spouse/partner was incarcerated as described in subsection 5(3) (Part I, unencoded), except for the month of release.",
        conditions=[
            "Minister is satisfied that at any time during the preceding month the applicant was the spouse or common-law partner of an incarcerated person described in s. 5(3)",
            "does not apply to the month in which the spouse or common-law partner is released",
        ],
        overrides=[
            edge("deeming", "the applicant's marital status while their spouse or common-law partner is incarcerated",
                 "as though the applicant did not have a spouse or common-law partner on the last day of the previous payment period",
                 "treats the non-incarcerated spouse as single during months of spousal incarceration"),
            edge("exception", "the month in which the incarcerated spouse or common-law partner is released",
                 "except for the month in which the applicant’s spouse or common-law partner is released",
                 "excludes the release month from the incarceration single-rate direction"),
        ],
        quote="The Minister may, after any investigation that the Minister considers necessary, direct, in respect of any month in a payment period, that an application for a supplement be considered and dealt with as though the applicant did not have a spouse or common-law partner on the last day of the previous payment period if the Minister is satisfied that, at any time during the preceding month, the applicant was the spouse or common-law partner of an incarcerated person described in subsection 5(3), except for the month in which the applicant’s spouse or common-law partner is released.",
        def_links=["OAS-2-MINISTER", "OAS-2-PAYMENT-PERIOD", "OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-APPLICANT", "OAS-2-COMMON-LAW-PARTNER", "OAS-10-PREV-PP", "OAS-2-RELEASE"],
    ),
    rule(
        "OAS-15-3.3A", "15(3.3)", "15", "definition", "the Act",
        "A direction made under subsection 15(3.2) continues to apply in respect of every subsequent month until the month before the month in which the spouse or common-law partner is released (subject to Ministerial cancellation in OAS-15-3.3B).",
        quote="A direction made under subsection (3.2) continues to apply in respect of every subsequent month until the month before the month in which the spouse or common-law partner is released.",
        def_links=["OAS-2-COMMON-LAW-PARTNER", "OAS-2-RELEASE"],
    ),
    rule(
        "OAS-15-3.3B", "15(3.3)", "15", "power", "the Minister",
        "However, after any investigation of the circumstances that the Minister considers necessary, the Minister may cancel a direction continued under subsection 15(3.3).",
        conditions=[
            "after any investigation of the circumstances that the Minister considers necessary",
        ],
        overrides=[
            edge("exception", "15(3.3)",
                 "However, the Minister may, after any investigation of the circumstances that the Minister considers necessary, cancel the direction.",
                 "allows the Minister to terminate the automatic monthly continuation of a s. 15(3.2) incarceration direction"),
        ],
        quote="However, the Minister may, after any investigation of the circumstances that the Minister considers necessary, cancel the direction.",
        def_links=["OAS-2-MINISTER"],
    ),
    rule(
        "OAS-15-4", "15(4)", "15", "duty", "an applicant subject to a subsection 15(3.2) direction",
        "Every applicant who is the subject of an incarceration direction under subsection 15(3.2) shall inform the Minister without delay of their spouse or common-law partner's release.",
        quote="Every applicant who is the subject of a direction under subsection (3.2) shall inform the Minister without delay of their spouse or common-law partner’s release.",
        def_links=["OAS-2-APPLICANT", "OAS-2-MINISTER", "OAS-2-COMMON-LAW-PARTNER", "OAS-2-RELEASE"],
    ),
    rule(
        "OAS-15-4.1", "15(4.1)", "15", "duty", "the Minister",
        "For a payment period commencing after June 30, 1999, if satisfied that an applicant is separated from their spouse for a continuous period of at least 3 months (exclusive of the month of separation), the Minister shall direct that the application be dealt with as though the person ceased to have a spouse at the end of the third such month.",
        conditions=[
            "payment period commences after June 30, 1999",
            "Minister is satisfied the person is separated from their spouse for a continuous period of at least 3 months, exclusive of the month of separation",
        ],
        overrides=[
            edge("deeming", "the date the separated applicant ceased to have a spouse",
                 "as though the person had ceased to have a spouse at the end of the third such month",
                 "triggers single-rate GIS calculation after 3 full months of spousal separation"),
        ],
        quote="Where an application for a supplement in respect of a payment period that commences after June 30, 1999 has been made by a person, the Minister, if satisfied that the person is separated from the person’s spouse, having been so separated for a continuous period of at least three months, exclusive of the month in which the spouses became separated, shall direct that the application be considered and dealt with as though the person had ceased to have a spouse at the end of the third such month.",
        amounts=[("separation_months", 3, 1)],
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-2-MINISTER"],
    ),
    rule(
        "OAS-15-4.2", "15(4.2)", "15", "definition", "the Act",
        "For a payment period commencing after June 30, 1999, if an applicant ceases to have a common-law partner otherwise than by death during the payment period, the supplement for any month after the third month following cessation shall be calculated as though the person had no common-law partner on the last day of the previous payment period.",
        conditions=[
            "payment period commences after June 30, 1999",
            "applicant ceases to have a common-law partner during the payment period otherwise than by death",
            "applies to months in that payment period after the third month following the month of cessation",
        ],
        overrides=[
            edge("deeming", "the applicant's common-law partner status on the last day of the previous payment period",
                 "as though the person did not have a common-law partner on the last day of the previous payment period",
                 "shifts GIS to single rate after 3 months following non-death breakdown of common-law partnership"),
        ],
        quote="Where an application for a supplement in respect of a payment period that commences after June 30, 1999 is made by a person who at any time in the payment period ceases to have a common-law partner otherwise than by reason of the common-law partner’s death, the supplement paid to the person, for any month in that payment period after the third month following the month in which the person ceased to have a common-law partner, shall be calculated as though the person did not have a common-law partner on the last day of the previous payment period.",
        amounts=[("clp_breakdown_waiting_months", 3, 1)],
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-2-COMMON-LAW-PARTNER", "OAS-10-PREV-PP"],
    ),
    rule(
        "OAS-15-5", "15(5)", "15", "power", "the Minister",
        "For a payment period ending before July 1, 1999, if a spousal statement or application under subsection 15(2) is later filed after a subsection 15(3) direction, the Minister may review the direction and direct that any supplement paid to the applicant or the spouse or common-law partner for any month in that payment period after the month in which the review is made be calculated either as spouses/common-law partners on the last day of the previous payment period or as though they were not.",
        conditions=[
            "payment period ends before July 1, 1999",
            "a s. 15(3) direction was made and a s. 15(2) spousal statement or application is subsequently filed or received",
        ],
        overrides=[
            edge("deeming", "the couple's marital status on the last day of the previous payment period (pre-July 1999 review)",
                 "as though they had not been spouses or common-law partners on that day",
                 "allows Minister on pre-July 1999 review to maintain single-status deeming or switch to couple calculation"),
        ],
        quote="Where, after the Minister has made a direction under subsection (3) with respect to an application for a supplement made in respect of a payment period that ends before July 1, 1999, a statement or application as described in subsection (2) is filed by or received from the applicant’s spouse or common-law partner, the Minister may review the direction previously made",
        def_links=["OAS-2-MINISTER", "OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-2-APPLICANT", "OAS-2-COMMON-LAW-PARTNER", "OAS-10-PREV-PP"],
    ),
    rule(
        "OAS-15-5.1", "15(5.1)", "15", "duty", "the Minister",
        "For a payment period commencing after June 30, 1999, if a spousal statement or application under subsection 15(2) is filed after a paragraph 15(3)(a) direction, the Minister shall review the direction and direct that any supplement paid to the applicant or the spouse or common-law partner for months in that payment period after the month in which the review is completed be calculated on the basis that they were spouses/common-law partners on the last day of the previous payment period, unless another reason for a subsection 15(3) direction exists.",
        conditions=[
            "payment period commences after June 30, 1999",
            "prior direction was made under s. 15(3) based on paragraph (3)(a)",
            "a s. 15(2) spousal statement or application is subsequently filed or received",
        ],
        overrides=[
            edge("exception", "15(3)", "unless there is some other reason for a direction to be made under subsection (3)",
                 "preserves single-status treatment if another s. 15(3) ground (such as involuntary separation under (3)(b)) applies"),
        ],
        quote="Where, after the Minister has made a direction under subsection (3) based on paragraph (3)(a), with respect to an application for a supplement made in respect of a payment period that commences after June 30, 1999 and a statement or application as described in subsection (2) is filed by or received from the applicant’s spouse or common-law partner, the Minister shall review the direction previously made",
        def_links=["OAS-2-MINISTER", "OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-2-APPLICANT", "OAS-2-COMMON-LAW-PARTNER", "OAS-10-PREV-PP"],
    ),
    rule(
        "OAS-15-6.1", "15(6.1)", "15", "definition", "the Act",
        "For a payment period commencing after June 30, 1999, where an applicant (a) did not have a spouse/common-law partner immediately before a particular month but has one at the end of that month, (b) ceases to meet involuntary-separation conditions under paragraph 15(3)(b), or (c) ceases to be separated under subsection 15(4.1), the supplement shall be calculated, for any month after the month in which the person began to have a spouse or common-law partner, as though they had a spouse or common-law partner on the last day of the previous payment period. (Note: s. 15(6) is repealed; the statutory text in both EN and FR omits separate trigger-month wording for paras. (b) and (c).)",
        conditions=[
            "payment period commences after June 30, 1999",
            "(a) did not have a spouse or common-law partner immediately before a particular month in the payment period but has one at the end of that month, OR (b) no longer meets s. 15(3)(b) conditions, OR (c) ceases to be separated from their spouse under s. 15(4.1)",
            "applies to any month after the month in which the person began to have a spouse or common-law partner",
        ],
        overrides=[
            edge("deeming", "the applicant's marital status on the last day of the previous payment period on acquiring or reuniting with a partner",
                 "as though the person had a spouse or common-law partner on the last day of the previous payment period",
                 "transitions mid-period new couples or reunited spouses onto couple GIS rates"),
        ],
        quote="the calculation of the supplement shall be made, for any month after the month in which the person began to have a spouse or common-law partner, as though the person had a spouse or common-law partner on the last day of the previous payment period.",
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-2-COMMON-LAW-PARTNER", "OAS-10-PREV-PP"],
    ),
    rule(
        "OAS-15-7.1", "15(7.1)", "15", "definition", "the Act",
        "For a payment period commencing after June 30, 1999, if an applicant ceases to have a spouse during the payment period, the supplement for any month after the month of cessation shall be calculated as though the person had no spouse on the last day of the previous payment period. (Note: s. 15(7) is repealed.)",
        conditions=[
            "payment period commences after June 30, 1999",
            "applicant ceases to have a spouse at any time in the payment period",
            "applies to months in that payment period after the month of cessation",
        ],
        overrides=[
            edge("deeming", "the applicant's marital status on the last day of the previous payment period after ceasing to have a spouse",
                 "as though the person did not have a spouse on the last day of the previous payment period",
                 "transitions a pensioner to single GIS rate the month after divorce or spousal death"),
        ],
        quote="Where an application for a supplement in respect of a payment period that commences after June 30, 1999 is made by a person who at any time in the payment period ceases to have a spouse, the supplement paid to the person, for any month in that payment period after the month in which the person ceased to have a spouse, shall be calculated as though the person did not have a spouse on the last day of the previous payment period.",
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-10-PREV-PP"],
    ),
    rule(
        "OAS-15-7.2", "15(7.2)", "15", "definition", "the Act",
        "For a payment period commencing after June 30, 1999, if an applicant ceases to have a common-law partner by reason of the partner's death during the payment period, the supplement for any month after the month of death shall be calculated as though the person had no common-law partner on the last day of the previous payment period.",
        conditions=[
            "payment period commences after June 30, 1999",
            "applicant ceases to have a common-law partner during the payment period by reason of the partner's death",
            "applies to months in that payment period after the month of death",
        ],
        overrides=[
            edge("deeming", "the applicant's common-law partner status on the last day of the previous payment period after partner's death",
                 "as though the person did not have a common-law partner on the last day of the previous payment period",
                 "transitions a bereaved common-law partner to single GIS rate the month after death (without the 3-month wait of s. 15(4.2))"),
        ],
        quote="Where an application for a supplement in respect of a payment period that commences after June 30, 1999 is made by a person who at any time in the payment period ceases to have a common-law partner by reason of the common-law partner’s death, the supplement paid to the person, for any month in that payment period after the month in which the common-law partner died, shall be calculated as though the person did not have a common-law partner on the last day of the previous payment period.",
        def_links=["OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-2-COMMON-LAW-PARTNER", "OAS-10-PREV-PP"],
    ),
    rule(
        "OAS-15-8", "15(8)", "15", "saving", "the Act",
        "Nothing in subsections 15(6.1) to 15(7.2) limits or restricts the authority of the Minister to make a direction under subsections 15(3) to 15(5.1).",
        overrides=[
            edge("exception", "15(3)", "Nothing in subsections (6.1) to (7.2) shall be construed as limiting or restricting the authority of the Minister to make a direction under subsections (3) to (5.1).",
                 "saving: preserves Ministerial direction authority under ss. 15(3), (3.2), (4.1), (5), and (5.1) from being limited by ss. 15(6.1)-(7.2)"),
            edge("exception", "15(3.2)", "Nothing in subsections (6.1) to (7.2) shall be construed as limiting or restricting the authority of the Minister to make a direction under subsections (3) to (5.1).", ""),
            edge("exception", "15(4.1)", "Nothing in subsections (6.1) to (7.2) shall be construed as limiting or restricting the authority of the Minister to make a direction under subsections (3) to (5.1).", ""),
            edge("exception", "15(5)", "Nothing in subsections (6.1) to (7.2) shall be construed as limiting or restricting the authority of the Minister to make a direction under subsections (3) to (5.1).", ""),
            edge("exception", "15(5.1)", "Nothing in subsections (6.1) to (7.2) shall be construed as limiting or restricting the authority of the Minister to make a direction under subsections (3) to (5.1).", ""),
        ],
        quote="Nothing in subsections (6.1) to (7.2) shall be construed as limiting or restricting the authority of the Minister to make a direction under subsections (3) to (5.1).",
        def_links=["OAS-2-MINISTER"],
    ),
    rule(
        "OAS-15-9", "15(9)", "15", "duty", "an applicant",
        "Every applicant shall inform the Minister without delay if they separate from or cease to have a spouse or common-law partner, or if they had one at the beginning of a month not having had one at the beginning of the previous month.",
        conditions=[
            "the applicant separates from a spouse or common-law partner, OR ceases to have a spouse or common-law partner, OR had a spouse or common-law partner at the beginning of a month not having had one at the beginning of the previous month",
        ],
        quote="Every applicant shall inform the Minister without delay if they separate from, or cease to have, a spouse or common-law partner, or if they had a spouse or common-law partner at the beginning of a month, not having had a spouse or common-law partner at the beginning of the previous month.",
        def_links=["OAS-2-APPLICANT", "OAS-2-MINISTER", "OAS-2-COMMON-LAW-PARTNER"],
    ),

    # =====================================================================
    # Sections 16 to 18.2: Consideration, notification, payment in arrears,
    # adjustments, voluntary cessation, and cancellation (7 rules)
    # =====================================================================
    rule(
        "OAS-16-1", "16(1)", "16", "duty", "the Minister",
        "Without delay after receiving an application under subsection 11(2) or waiving it under subsection 11(3.1) or 11(4), the Minister shall consider entitlement and may approve payment and fix its amount, or determine that no supplement may be paid.",
        quote="The Minister shall, without delay after receiving an application for payment of a supplement under subsection 11(2) or after waiving the requirement for an application for payment of a supplement under subsection 11(3.1) or (4), as the case may be, consider whether the applicant is entitled to be paid a supplement, and may approve payment of a supplement and fix its amount, or may determine that no supplement may be paid.",
        def_links=["OAS-2-MINISTER", "OAS-2-APPLICATION", "OAS-2-SUPPLEMENT", "OAS-2-APPLICANT"],
    ),
    rule(
        "OAS-16-2", "16(2)", "16", "duty", "the Minister",
        "Where an applicant requests particulars of how their supplement was fixed, or where the Minister determines no supplement may be paid, the Minister shall forthwith notify the applicant in writing of the basis or of the refusal and reasons.",
        conditions=[
            "applicant requests particulars of the basis on which the supplement amount was fixed, OR Minister determines no supplement may be paid",
        ],
        quote="Where particulars of the basis on which the amount of any supplement that may be paid to an applicant was fixed by the Minister are requested by the applicant or where the Minister determines that no supplement may be paid to the applicant, the Minister shall forthwith in writing notify the applicant of the basis on which that amount was fixed or of the decision that no supplement may be paid to the applicant and the Minister’s reasons therefor, as the case may be.",
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-APPLICANT", "OAS-2-MINISTER"],
    ),
    rule(
        "OAS-17", "17", "17", "duty", "the Crown",
        "Payment of a supplement for any month shall be made in arrears at the end of the month, except that retroactively approved payments for the approval month and prior months may be paid at the end of the approval month or the immediately following month.",
        conditions=[
            "default timing: in arrears at the end of the month for which the supplement is payable",
            "retroactive-approval carve-out: applies where payment of a supplement in respect of months in any payment period is approved after the end of the month for which the first payment of the supplement may be made (payments for the approval month and prior months may be made at the end of the approval month or the immediately following month)",
        ],
        overrides=[
            edge("exception", "end-of-month arrears timing for retroactively approved supplement months",
                 "except that where payment of a supplement in respect of months in any payment period is approved after the end of the month for which the first payment of the supplement may be made, payments of the supplement for the month in which payment of the supplement is approved and for months before that month may be made at the end of that month or at the end of the month immediately after that month.",
                 "permits retroactive lump payment at the end of the approval month or the next month"),
        ],
        quote="Payment of a supplement for any month shall be made in arrears at the end of the month, except that where payment of a supplement in respect of months in any payment period is approved after the end of the month for which the first payment of the supplement may be made, payments of the supplement for the month in which payment of the supplement is approved and for months before that month may be made at the end of that month or at the end of the month immediately after that month.",
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD"],
    ),
    rule(
        "OAS-18", "18", "18", "duty", "the Crown",
        "Where an applicant's actual base calendar year income (“actual income”) differs from the income based on a section 14 statement or estimate (“shown income”): (a) if actual exceeds shown, any excess supplement paid shall be deducted and retained from subsequent supplement or pension payments in any prescribed manner; (b) if shown exceeds actual, the underpayment shortfall (French 'le moins-perçu est versé au demandeur'; English literal text transposes actual/shown in the counterfactual, escalated for adjudication in PR #37) shall be paid to the applicant. The typed formula expresses the excess of the higher supplement figure over the lower (paidSupp over suppOnActual for (a), or suppOnActual over paidSupp for (b)). Prescribed recovery rules in the regulations are outside this block.",
        conditions=[
            "actual income for the base calendar year does not accord with shown income calculated from a s. 14 statement or estimate",
            "(a) actual income > shown income -> excess supplement deducted and retained from subsequent supplement or pension payments as prescribed",
            "(b) shown income > actual income -> underpaid supplement shortfall paid to applicant",
        ],
        quote="Where it is determined that the income for a base calendar year (in this section referred to as the “actual income”) of an applicant for a supplement does not accord with the income of the applicant (in this section referred to as the “shown income”) calculated on the basis of a statement or an estimate made under section 14, the following adjustments shall be made:",
        formula=excess(var("higherSupp"), var("lowerSupp")),
        def_links=["OAS-2-INCOME", "OAS-10-BASE-CAL-YEAR", "OAS-2-APPLICANT", "OAS-2-SUPPLEMENT", "OAS-2-PAYMENT-PERIOD", "OAS-2-PENSION", "OAS-2-PRESCRIBED"],
    ),
    rule(
        "OAS-18.1", "18.1", "18.1", "prohibition", "the Crown",
        "If a pensioner requests in writing that their supplement cease to be payable, it ceases on the last day of the month in which the Minister approves the request and shall not resume until the later of the month after the Minister receives a new application and the month chosen by the pensioner in the application.",
        conditions=[
            "pensioner makes a written request to the Minister that their supplement cease to be payable",
            "Minister approves the request",
        ],
        quote="If a pensioner makes a request to the Minister in writing that their supplement cease to be payable, it shall cease to be payable on the last day of the month in which the Minister approves the request and shall not resume until the later of the month after the month in which the Minister receives a new application for the supplement and the month chosen by the pensioner in the application.",
        def_links=["OAS-2-PENSIONER", "OAS-2-MINISTER", "OAS-2-SUPPLEMENT", "OAS-2-APPLICATION"],
    ),
    rule(
        "OAS-18.2-1", "18.2(1)", "18.2", "permission", "a pensioner",
        "A pensioner may, in the prescribed manner and within the prescribed time after payment of a supplement has commenced, request cancellation of that supplement. Prescribed manner and time in the regulations are outside this block.",
        conditions=[
            "in the prescribed manner",
            "within the prescribed time after payment of a supplement has commenced",
        ],
        quote="A pensioner may, in the prescribed manner and within the prescribed time after payment of a supplement has commenced, request cancellation of that supplement.",
        def_links=["OAS-2-PENSIONER", "OAS-2-PRESCRIBED", "OAS-2-SUPPLEMENT"],
    ),
    rule(
        "OAS-18.2-2", "18.2(2)", "18.2", "definition", "the Act",
        "If a cancellation request under subsection 18.2(1) is granted and any supplement and related allowance is repaid within the prescribed time, (a) the application is deemed never to have been made and (b) the supplement is deemed for the purposes of this Act not to have been payable during the period in question.",
        conditions=[
            "the cancellation request is granted",
            "the amount of any supplement and related allowance is repaid within the prescribed time",
        ],
        overrides=[
            edge("deeming", "the cancelled supplement application",
                 "the application for that supplement is deemed never to have been made",
                 "first deeming of s. 18.2(2): wipes the application ab initio"),
            edge("deeming", "payability of the cancelled supplement during the period",
                 "the supplement is deemed for the purposes of this Act not to have been payable during the period in question",
                 "second deeming of s. 18.2(2): wipes payability for all purposes of the Act"),
        ],
        quote="If the request is granted and the amount of any supplement and related allowance is repaid within the prescribed time, (a) the application for that supplement is deemed never to have been made; and (b) the supplement is deemed for the purposes of this Act not to have been payable during the period in question.",
        def_links=["OAS-2-SUPPLEMENT", "OAS-2-ALLOWANCE", "OAS-2-PRESCRIBED", "OAS-2-APPLICATION"],
    ),
]

# Load-bearing combination edges proved over the encoding by `edgeExists`.
COMBOS = [
    ("OAS-11-2", "11(3.1)", "subjectTo"),
    ("OAS-11-2", "11(4)", "subjectTo"),
    ("OAS-11-6", "11(4)", "notwithstanding"),
    ("OAS-11-8", "11(7)", "exception"),
    ("OAS-12-3", "12(2)", "notwithstanding"),
    ("OAS-12-5", "12(2)", "notwithstanding"),
    ("OAS-12-5.1", "12(2)", "notwithstanding"),
    ("OAS-12.1-2.1", "12.1(1)", "exception"),
    ("OAS-12.1-2.1", "12.1(2)", "exception"),
    ("OAS-12.1-3", "12.1(2.1)", "subjectTo"),
    ("OAS-12.1-3", "12.1(1)", "exception"),
    ("OAS-12.1-3", "12.1(2)", "exception"),
    ("OAS-12.1-4", "12.1(3)", "notwithstanding"),
    ("OAS-14-1.01", "14(1)", "exception"),
    ("OAS-14-3", "14(2)", "notwithstanding"),
    ("OAS-15-2", "15(3)", "subjectTo"),
    ("OAS-15-2", "15(4.1)", "subjectTo"),
    ("OAS-15-2.1", "15(1)", "exception"),
    ("OAS-15-8", "15(3)", "exception"),
    ("OAS-12-4", "12(2)", "exception"),
    ("OAS-12.1-5", "12.1(3)", "exception"),
    ("OAS-18.2-2", "the cancelled supplement application", "deeming"),
    ("OAS-18.2-2", "payability of the cancelled supplement during the period", "deeming"),
]

EVALUATOR = r'''
/-- Whole dollars as an amount, for golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- Post-June 2020 combined earnings exemption (s. 2 income, para. (b.1)). -/
def earningsExemption2020 (combined : Amount) : Amount :=
  evalExpr [("combined", combined)] (ruleFormula rule_OAS_2_INCOME_B1)

/-- April 1, 2005 single GIS formula (s. 12(1)(a) / (b)(i)). -/
def gis2005Single (mbiRounded : Amount) : Amount :=
  evalExpr [("mbiRounded", mbiRounded)] (ruleFormula rule_OAS_12_1_SINGLE)

/-- April 1, 2005 dual-pensioner couple GIS formula (s. 12(1)(b)(ii)). -/
def gis2005Couple (mbiRounded : Amount) : Amount :=
  evalExpr [("mbiRounded", mbiRounded)] (ruleFormula rule_OAS_12_1_COUPLE)

/-- General post-December 1997 GIS formula (s. 12(5)). -/
def gisGeneral (maxSupp fullPension pension sqf mbiRounded : Amount) : Amount :=
  evalExpr [
    ("maxSupp", maxSupp),
    ("fullPension", fullPension),
    ("pension", pension),
    ("sqf", sqf),
    ("mbiRounded", mbiRounded)
  ] (ruleFormula rule_OAS_12_5)

/-- Coupled pensioners combined-entitlement floor (s. 12(5.1)). -/
def gisCoupleFloor (suppIfSingle otherPension otherSupp : Amount) : Amount :=
  evalExpr [
    ("suppIfSingle", suppIfSingle),
    ("otherPension", otherPension),
    ("otherSupp", otherSupp)
  ] (ruleFormula rule_OAS_12_5_1)

/-- Monthly base income, single branch (s. 12(6)(a)). -/
def mbiSingle (inc : Amount) : Amount :=
  evalExpr [("inc", inc)] (ruleFormula rule_OAS_12_6_A)

/-- Monthly base income, dual-pensioner couple branch (s. 12(6)(c)(ii)). -/
def mbiCouple (inc incSpouse : Amount) : Amount :=
  evalExpr [("inc", inc), ("incSpouse", incSpouse)] (ruleFormula rule_OAS_12_6_C2)

/-- GIS top-up, single pensioner (s. 12.1(1)(a)). -/
def topupSingle (sqf inc : Amount) : Amount :=
  evalExpr [("sqf", sqf), ("inc", inc)] (ruleFormula rule_OAS_12_1_1A)

/-- GIS top-up, dual-pensioner couple (s. 12.1(2)(b)). -/
def topupCouple (sqf inc incSpouse : Amount) : Amount :=
  evalExpr [("sqf", sqf), ("inc", inc), ("incSpouse", incSpouse)] (ruleFormula rule_OAS_12_1_2B)
'''

# Hand-worked fact patterns computed from the statutory text before drafting.
GOLDEN = [
    ("golden_fp1_exemption_below_5000",
     "amountEq (earningsExemption2020 (d 3000)) (d 3000) = true"),
    ("golden_fp1_exemption_mid_10000",
     "amountEq (earningsExemption2020 (d 10000)) (d 7500) = true"),
    ("golden_fp1_exemption_capped_20000",
     "amountEq (earningsExemption2020 (d 20000)) (d 10000) = true"),
    ("golden_fp2_mbi_single_4800",
     "amountEq (mbiSingle (d 4800)) (d 400) = true"),
    ("golden_fp2_gis2005_single",
     "amountEq (gis2005Single (d 400)) ⟨36293, 100⟩ = true"),
    ("golden_fp2_mbi_couple_9600",
     "amountEq (mbiCouple (d 4800) (d 4800)) (d 400) = true"),
    ("golden_fp2_gis2005_couple",
     "amountEq (gis2005Couple (d 400)) ⟨16667, 100⟩ = true"),
    ("golden_fp2_gis_general_partial_pension",
     "amountEq (gisGeneral (d 1000) (d 700) (d 350) (d 1) (d 400)) (d 1150) = true"),
    ("golden_fp2_gis_general_sqi_7_years",
     "amountEq (gisGeneral (d 1000) (d 700) (d 350) ⟨7, 10⟩ (d 400)) (d 745) = true"),
    ("golden_fp3_topup_single_at_threshold",
     "amountEq (topupSingle (d 1) (d 2000)) (d 50) = true"),
    ("golden_fp3_topup_single_3440",
     "amountEq (topupSingle (d 1) (d 3440)) (d 20) = true"),
    ("golden_fp3_topup_couple_5920",
     "amountEq (topupCouple (d 1) (d 3000) (d 2920)) (d 15) = true"),
    ("golden_fp3_topup_couple_exhausted_7360",
     "amountEq (topupCouple (d 1) (d 4000) (d 3360)) (d 0) = true"),
    ("golden_fp4_couple_combined_floor",
     "amountEq (gisCoupleFloor (d 1000) (d 300) (d 200)) (d 500) = true"),
]

INTERACTIONS = [
    ("combo_exemption_cap_reached_at_15000",
     "amountEq (earningsExemption2020 (d 15000)) (d 10000) = true"),
    ("combo_topup_single_above_couple_at_zero_income",
     "amountLe (topupCouple (d 1) (d 0) (d 0)) (topupSingle (d 1) (d 0)) = true"),
    ("combo_gis2005_single_above_couple_same_mbi",
     "amountLe (gis2005Couple (d 400)) (gis2005Single (d 400)) = true"),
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


def render(rules, labels, definition_ids, combos, path):
    lines = [
        f"-- Generated by tools/rules_{BLOCK}.py from its encoded rule data. Do not edit by hand.",
        "-- Old Age Security Act (O-9): rules block oas-gis, Guaranteed Income Supplement",
        "-- (Part II, ss. 10 to 18.2, closed over the live s. 2 definitions they use).",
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
