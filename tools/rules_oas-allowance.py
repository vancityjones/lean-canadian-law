#!/usr/bin/env python3
"""Rules block oas-allowance: the Allowance (Old Age Security Act,
Part III, ss. 19 to 26, closed over the s. 2 and s. 22(1)
definitions Part III turns on).

Encoded by the house method: a machine-drafted first pass, a
separate second reading, a fix cycle. The definition closure,
the golden cases and the hand-computed fact patterns were fixed
before drafting; they are listed in the block's pull request.

This tool is the checker and the renderer, in the pattern of
tools/rules_cwb.py:

- it verifies, for every rule, that the rule's section exists
  in the structural layer (the parse cache's body section
  labels for O-9);
- it verifies that every quote, and every override's quoted
  words, is a verbatim substring of the provision's text in
  the official XML (same text-layer normalisation as
  tools/rules_cwb.py);
- it checks every defLink names an encoded definition rule,
  and every formula is well-formed over the declared
  variables;
- it computes each override edge's targetEncoded flag;
- it renders CaLaw/Rules/OasAllowance.lean, whose theorems
  kernel-prove the internal checks of CaLaw/Rules.lean over the
  rendered data, evaluate the encoded formulas against the
  golden fact patterns, and prove the recorded combination
  facts;
- it writes results/oas-allowance-rules.json.

Scope limits, stated plainly:

- Only the body text counts. Sections 26.01 and 26.02 and a
  second s. 24 sit in the not-in-force amendments after the
  body of O-9.xml; they are not encoded (the section text
  reader takes the first, body, occurrence of each label).
- Rounding is not expressible in Expr. Every rounded quantity
  (rounded pension equivalent; the "next higher multiple of
  four dollars" thresholds; the "next lower multiple of four
  (two) dollars" incomes) stays in prose in the rule that
  defines it, and formulas take the already-rounded quantity
  as an input variable whose name says so (R4up, R4down,
  R2down).
- CPI indexation enters as an input ratio (cpiRatio); the
  Consumer Price Index itself is in prose.
- The pension equivalent (s. 7) and the supplement
  equivalent (s. 12) are not printed in Part III; they are
  input variables, and Parts I and II are outside the block.

Run: python3 tools/rules_oas-allowance.py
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
CHAPTER = "O-9"

# Formula variables (amounts in dollars a month unless stated).
#   incP, incS, incV  income for the base calendar year (yearly) of the
#                     pensioner, the spouse or common-law partner, the survivor
#   mji, mis          monthly joint income; monthly income of the survivor
#   thrS4up, thrV4up  four-thirds of the rounded pension equivalent times the
#                     spouse's (survivor's) special qualifying factor, already
#                     rounded up to the next higher multiple of $4
#   mjiR4down, misR4down  MJI (MIS) already rounded down to a multiple of $4
#   rjiR4down         residual joint income, rounded down to a multiple of $4
#   risR2down         residual income of the survivor, rounded down to a
#                     multiple of $2
#   pe, se, ses       pension equivalent; supplement equivalent; supplement
#                     equivalent for the survivor
#   sqfP, sqfS, sqfV  special qualifying factor of the pensioner, the spouse
#                     or common-law partner, the survivor
#   fmp, mp           full monthly pension; the pensioner's monthly pension
#   supPartII, allowS the Part II supplement; the allowance payable to the
#                     spouse or common-law partner (s. 22(6))
#   sesOther          SES that would otherwise be payable (s. 22(4.1)(b), (c))
#   sesPrevQ          SES for a month of the three months before the quarter
#   aOther, aPrevQ    the s. 22.1 A amount otherwise determined; A for a
#                     month of the three months before the quarter
#   cpiRatio          CPI(first adjustment quarter) / CPI(second)
#   cR4down           the s. 22.1 C amount, rounded down to a multiple of $4
#   empRed            s. 2 income, para. (b.1): the person's income from office
#                     or employment for the year, as reduced under para. (a)
#   seRed             s. 2 income, para. (b.1): the person's self-employment
#                     earnings for the year, as reduced under para. (b)
VARS = {"incP", "incS", "incV", "mji", "mis", "thrS4up", "thrV4up",
        "mjiR4down", "misR4down", "rjiR4down", "risR2down", "pe", "se",
        "ses", "sqfP", "sqfS", "sqfV", "fmp", "mp", "supPartII", "allowS",
        "sesOther", "sesPrevQ", "aOther", "aPrevQ", "cpiRatio", "cR4down",
        "empRed", "seRed"}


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


def E(kind, target, words, note=""):
    return {"kind": kind, "target": target, "words": words, "note": note}


def R(rid, prov, kind, actor, statement, conditions, quote,
      overrides=(), formula=None, amounts=(), links=()):
    return {"id": rid, "provision": prov, "section": prov.split("(")[0],
            "kind": kind, "actor": actor, "statement": statement,
            "conditions": list(conditions), "overrides": list(overrides),
            "quote": quote, "formula": formula,
            "amounts": [list(a) for a in amounts], "defLinks": list(links)}


ACT = "the Act"
MIN = "the Minister"
NO_FLOOR = ("The text prints the formula with no 'if any' floor at zero; it is "
            "encoded as printed, and a negative result is not given a meaning here.")

# Definition rule ids.
ALLOW, APPL, BEN, CLP, CPI = "OAS-2-ALLOW", "OAS-2-APPL", "OAS-2-BEN", "OAS-2-CLP", "OAS-2-CPI"
FAQ, SAQ, INC, PP, PQ = "OAS-2-FAQ", "OAS-2-SAQ", "OAS-2-INC", "OAS-2-PP", "OAS-2-PQ"
PENS, REL, SQF, SQI = "OAS-2-PENS", "OAS-2-REL", "OAS-2-SQF", "OAS-2-SQI"
INC_B1 = "OAS-2-INC-B1"
SUPP, SURV = "OAS-2-SUPP", "OAS-2-SURV"
BCY, CPP, INC22 = "OAS-22-1-BCY", "OAS-22-1-CPP", "OAS-22-1-INC"
MIS, MJI, MJISP, PE = "OAS-22-1-MIS", "OAS-22-1-MJI", "OAS-22-1-MJI-SP", "OAS-22-1-PE"
RIS, RJI, RPE, RSE = "OAS-22-1-RIS", "OAS-22-1-RJI", "OAS-22-1-RPE", "OAS-22-1-RSE"
SE, SES = "OAS-22-1-SE", "OAS-22-1-SES"
FSDM, MANSL = "OAS-21.1-6", "OAS-21.1-7"

# ------------------------------------------------------------ s. 2

S2 = [
    R(ALLOW, "2", "definition", ACT,
      "Allowance means the allowance authorized to be paid under Part III (ss. 19 to 26).",
      [], "allowance means the allowance authorized to be paid under Part III"),
    R(APPL, "2", "definition", ACT,
      ("Applicant means a person who has applied, or is deemed to have applied, for a benefit, or with respect "
       "to whom an application for a benefit has been waived. The definition refers to deemed applications made "
       "elsewhere in the Act; it does not itself deem, so it carries no deeming edge. Benefit and application are "
       "not encoded (named gaps)."),
      [], "applicant means a person who has applied, or is deemed to have applied, for a benefit, or with respect to whom an application for a benefit has been waived"),
    R(BEN, "2", "definition", ACT,
      "Beneficiary means a person to whom payment of a benefit has been approved. Benefit is not encoded (named gap).",
      [], "beneficiary means a person to whom payment of a benefit has been approved"),
    R(CLP, "2", "definition", ACT,
      ("Common-law partner, in relation to an individual, means a person who is cohabiting with the individual in "
       "a conjugal relationship at the relevant time, having so cohabited for a continuous period of at least one "
       "year; for greater certainty, on the individual's death the relevant time is the time of death. Former "
       "common-law partner, used in s. 19, is not defined in the Act (named gap)."),
      ["Cohabiting with the individual in a conjugal relationship at the relevant time",
       "Having so cohabited for a continuous period of at least one year",
       "On the individual's death, the relevant time is the time of the individual's death"],
      "common-law partner , in relation to an individual, means a person who is cohabiting with the individual in a conjugal relationship at the relevant time, having so cohabited with the individual for a continuous period of at least one year.",
      [E("forGreaterCertainty", "relevant time, in the definition common-law partner",
         "For greater certainty, in the case of an individual’s death, the “relevant time” means the time of the individual’s death",
         "Fixes the relevant time on death; nothing outside the definition is overridden.")],
      amounts=[["minimum continuous cohabitation, in years", 1, 1]]),
    R(CPI, "2", "definition", ACT,
      ("The Consumer Price Index, for an adjustment quarter, is the average for that quarter of the Consumer Price "
       "Index for Canada published by Statistics Canada under the Statistics Act, for each month in the quarter. "
       "The published index is outside the statute book: a gap of the second kind."),
      [], "Consumer Price Index , with respect to any adjustment quarter, means the average for that adjustment quarter of the Consumer Price Index for Canada, as published by Statistics Canada under the authority of the Statistics Act , for each month in that adjustment quarter",
      links=[FAQ, SAQ]),
    R(FAQ, "2", "definition", ACT,
      ("The first adjustment quarter, in relation to a payment quarter, is the three months beginning on November 1 "
       "before an April quarter, February 1 before a July quarter, May 1 before an October quarter, and August 1 "
       "before a January quarter."),
      ["(a) April payment quarter: the three months beginning on the first day of November immediately before",
       "(b) July payment quarter: the three months beginning on the first day of February immediately before",
       "(c) October payment quarter: the three months beginning on the first day of May immediately before",
       "(d) January payment quarter: the three months beginning on the first day of August immediately before"],
      "first adjustment quarter , in relation to a payment quarter, means, (a) if the payment quarter commences on the first day of April in a payment period, the period of three months commencing on the first day of November immediately before that first day of April",
      links=[PQ, PP]),
    R(SAQ, "2", "definition", ACT,
      ("The second adjustment quarter, in relation to a payment quarter, is the three months beginning on August 1 "
       "before an April quarter, November 1 before a July quarter, February 1 before an October quarter, and May 1 "
       "before a January quarter."),
      ["(a) April payment quarter: the three months beginning on the first day of August immediately before",
       "(b) July payment quarter: the three months beginning on the first day of November immediately before",
       "(c) October payment quarter: the three months beginning on the first day of February immediately before",
       "(d) January payment quarter: the three months beginning on the first day of May immediately before"],
      "second adjustment quarter , in relation to a payment quarter, means, (a) if the payment quarter commences on the first day of April in a payment period, the period of three months commencing on the first day of August immediately before that first day of April",
      links=[PQ, PP]),
    R(INC, "2", "definition", ACT,
      ("Income of a person for a calendar year is the person's income for the year computed under the Income Tax "
       "Act, except that: (a) from income from office or employment there are deducted a single amount for all "
       "offices and employments (for months before July 2008, the lesser of $500 and one fifth of that income; for "
       "months after June 2008 and before July 2020, the lesser of $3,500 and that income), employee's premiums "
       "under the Employment Insurance Act, and employee's contributions under the Canada Pension Plan or a "
       "provincial pension plan; (b) from self-employment earnings there are deducted CPP or provincial pension "
       "plan contributions on those earnings and the premium under Part VII.1 of the Employment Insurance Act; "
       "(b.1) for months after June 2020, from the combined amount (income from office or employment as reduced by "
       "(a), plus self-employment earnings as reduced by (b) if those reduced earnings are greater than zero) "
       "there is deducted the lesser of $5,000 and the combined amount, plus, if the combined amount is greater "
       "than $5,000, the lesser of $5,000 and half of the excess over $5,000; (c) to the extent included in "
       "income, there are deducted benefits under this Act and similar payments under a provincial law, the "
       "payment under the program referred to in s. 275 of the Budget Implementation Act, 2021, No. 1, CPP or "
       "provincial pension plan death benefits, and means-, needs- or income-tested social assistance payments by "
       "a registered charity or under a federal or provincial program (other than a program prescribed under the "
       "Income Tax Act or one paying amounts in (c)(i)); (c.1) for months after June 2022, payments under the "
       "Canada Emergency Response Benefit Act, Part VIII.4 of the Employment Insurance Act, the Canada Recovery "
       "Benefits Act and the Canada Worker Lockdown Benefit Act are deducted; (d) three times the amount, if any, "
       "by which the s. 121 ITA credits exceed the person's tax for the year otherwise payable (s. 126(7) ITA) is "
       "deducted; (e) amounts under ITA s. 56(1)(q.1) or 56(6) are deducted and amounts deductible under ITA "
       "s. 60(y) or (z) are included. The Income Tax Act computation is outside the block and enters as an "
       "input; the (b.1) deduction is typed in OAS-2-INC-B1. The deductions in (a)(i)(A), (a)(i)(B) and (d) are "
       "not typed in this block: they stay in this prose."),
      ["Computed in accordance with the Income Tax Act, which is not encoded",
       "Adjusted by paragraphs (a), (b), (b.1), (c), (c.1), (d) and (e) of the definition, each by its own dates",
       "The paragraph (c) deductions apply only to the extent the amounts were included in computing income"],
      "income of a person for a calendar year means the person’s income for the year, computed in accordance with the Income Tax Act , except that",
      [E("exception", "the person's income for the year, computed in accordance with the Income Tax Act",
         "computed in accordance with the Income Tax Act , except that",
         "Paragraphs (a) to (e) adjust the ITA-computed income; the target is outside the slice.")],
      amounts=[["employment deduction cap for months before July 2008, in dollars", 500, 1],
               ["fraction of employment income in (a)(i)(A)", 1, 5],
               ["employment deduction cap for months after June 2008 and before July 2020, in dollars", 3500, 1],
               ["combined-amount deduction tier for months after June 2020, in dollars", 5000, 1],
               ["fraction of the excess over $5,000 in (b.1)(ii)", 1, 2],
               ["multiplier of the unused s. 121 credit in paragraph (d)", 3, 1]],
      links=[INC_B1]),
    R(INC_B1, "2", "definition", ACT,
      ("Paragraph (b.1) of the definition income: for benefits payable for any month after June 2020, there is "
       "deducted from the person's combined amount (income from office or employment as reduced under paragraph "
       "(a), plus self-employment earnings as reduced under paragraph (b) if those reduced earnings are greater "
       "than zero) the total of (i) the lesser of $5,000 and the combined amount and (ii) if the combined amount "
       "is greater than $5,000, the lesser of $5,000 and half of the amount by which it exceeds $5,000. The formula "
       "gives the deduction; 'greater than zero' is carried as the greater of zero and the reduced self-employment "
       "earnings (seRed), and (ii) needs no separate test because the excess over $5,000 is zero at or below "
       "$5,000. The reductions under (a) and (b) are inputs (empRed, seRed)."),
      ["Benefits payable in respect of any month after June 2020",
       "Self-employment earnings count only if, as reduced under paragraph (b), they are greater than zero"],
      "(b.1) for the purpose of determining benefits payable in respect of any month after June 2020, there shall be deducted from a person’s combined amount",
      formula=add(lesser(lit(5000), add(var("empRed"), greater(lit(0), var("seRed")))),
                  lesser(lit(5000), rate("1/2", excess(add(var("empRed"), greater(lit(0), var("seRed"))), lit(5000))))),
      amounts=[["deduction tier, in dollars", 5000, 1], ["fraction of the excess over $5,000", 1, 2]],
      links=[]),
    R(PP, "2", "definition", ACT,
      ("A payment period, in relation to a month, is the fiscal year including the month (months before April "
       "1998); the period April 1, 1998 to June 30, 1999; and, after June 30, 1999, the period from July 1 of one "
       "year to June 30 of the next that includes the month."),
      [], "payment period , in relation to a month, means (a) the fiscal year that includes the month, where the month is before April, 1998, (b) the period that begins on April 1, 1998 and ends on June 30, 1999, where that period includes the month, and (c) the period after June 30, 1999 that begins on July 1 of one year and ends on June 30 of the next year, where that period includes the month"),
    R(PQ, "2", "definition", ACT,
      "A payment quarter is a period of three months beginning on the first day of April, July, October or January in a payment period.",
      [], "payment quarter means a period of three months commencing on the first day of April, July, October or January in a payment period",
      links=[PP]),
    R(PENS, "2", "definition", ACT,
      "A pensioner is a person whose application for a pension has been approved. Pension (Part I) is not encoded.",
      [], "pensioner means a person whose application for a pension has been approved"),
    R(REL, "2", "definition", ACT,
      ("Release, in relation to a person who has been incarcerated, means release from custody on earned "
       "remission, at the expiry of a sentence, or on parole or statutory release that has not been terminated or "
       "revoked."),
      [], "release , in relation to a person who has been incarcerated, means release from custody on earned remission, at the expiry of a sentence, or on parole or statutory release that has not been terminated or revoked"),
    R(SQF, "2", "definition", ACT,
      ("The special qualifying factor of a person is one for a month before April 1996; for a month after March "
       "1996 it is one where the person is not a specially qualified individual, and otherwise the fraction whose "
       "numerator is the person's aggregate years of residence in Canada after age 18 as of the last day of the "
       "preceding month (rounded down to a whole number of years) and whose denominator is 10. Carried in prose, "
       "with no formula: Expr cannot select between the branches (months before April 1996, paragraph (a) and "
       "paragraph (b)), so the factor is not typed here; the Part III formulas take it as an input (sqfP, sqfS, "
       "sqfV)."),
      ["Months before April 1996: one",
       "Months after March 1996, not a specially qualified individual: one",
       "Months after March 1996, a specially qualified individual: whole years of residence in Canada after age 18, over 10"],
      "special qualifying factor of a person for a month before April 1996 means one and for a month after March 1996 means (a) one, where the person is not a specially qualified individual, and (b) where the person is a specially qualified individual, the fraction of which",
      amounts=[["denominator of the fraction", 10, 1], ["age after which residence counts, in years", 18, 1]],
      links=[SQI]),
    R(SQI, "2", "definition", ACT,
      ("A specially qualified individual is a person who has not resided in Canada after age 18 for an aggregate "
       "of ten or more years, other than a person to whom a pension or allowance was payable for March 1996 or "
       "earlier, or for January 2001 or earlier where, before March 7, 1996, the person was residing in Canada as "
       "a Canadian citizen or a permanent resident under the Immigration and Refugee Protection Act."),
      ["Aggregate residence in Canada after age 18 of less than ten years",
       "Excludes a person to whom a pension or allowance was payable for March 1996 or an earlier month",
       "Excludes a person to whom a pension or allowance was payable for January 2001 or an earlier month who, before March 7, 1996, resided in Canada as a citizen or permanent resident"],
      "specially qualified individual means a person who has not resided in Canada after attaining eighteen years of age for an aggregate period of ten or more years other than such a person to whom a pension or allowance was payable",
      amounts=[["minimum aggregate residence, in years", 10, 1], ["age after which residence counts, in years", 18, 1]],
      links=[ALLOW]),
    R(SUPP, "2", "definition", ACT,
      "Supplement means a monthly guaranteed income supplement authorized to be paid under Part II. Part II is outside the block (oas-gis).",
      [], "supplement means a monthly guaranteed income supplement authorized to be paid under Part II"),
    R(SURV, "2", "definition", ACT,
      ("A survivor is a person whose spouse or common-law partner has died and who has not since become the "
       "spouse or common-law partner of another person. Spouse is not defined in the Act as it stands (named gap)."),
      [], "survivor means a person whose spouse or common-law partner has died and who has not thereafter become the spouse or common-law partner of another person",
      links=[CLP]),
]

# ------------------------------------------------------------ s. 19

S19_6_CHAPEAU = ("No allowance may be paid under section 19 to the spouse or common-law partner of a pensioner, "
                 "under an application, for ")
S19 = [
    R("OAS-19-1", "19(1)", "permission", "the Minister, paying an allowance to the spouse, common-law partner or former common-law partner of a pensioner",
      ("Subject to the Act and the regulations, an allowance may be paid to the spouse, common-law partner or "
       "former common-law partner of a pensioner for a month in a payment period if the applicable conditions are "
       "met: paragraph (a) for a spouse, paragraph (a.1) for a former common-law partner, and paragraphs (b) and "
       "(c) for all three (a common-law partner has no separation condition). Spouse and former common-law partner "
       "are not defined in the Act as it stands (named gaps); the regulations are not encoded."),
      ["(a) A spouse is not separated from the pensioner, or has separated from the pensioner where the separation commenced after June 30, 1999 and not more than three months before the month in the payment period",
       "(a.1) A former common-law partner has separated from the pensioner where the separation commenced after June 30, 1999 and not more than three months before the month in the payment period",
       "(b) The person has attained sixty years of age but has not attained sixty-five years of age",
       "(c) The person has resided in Canada after attaining eighteen years of age and before the day their application is approved for an aggregate period of at least ten years and, where that period is less than twenty years, was resident in Canada on the day before the day their application is approved"],
      "an allowance may be paid to the spouse, common-law partner or former common-law partner of a pensioner for a month in a payment period if",
      [E("subjectTo", "this Act and the regulations", "Subject to this Act and the regulations",
         "Eligibility is limited by the rest of the Act (among others ss. 19(2), (4), (5) and (6)) and by the regulations, which are not encoded.")],
      amounts=[["minimum age in paragraph (b), in years", 60, 1], ["age at which eligibility ends in paragraph (b), in years", 65, 1],
               ["age after which residence counts in paragraph (c), in years", 18, 1],
               ["minimum aggregate residence in paragraph (c), in years", 10, 1],
               ["aggregate residence below which residence on the day before approval is required, in years", 20, 1],
               ["maximum months between the separation and the month, in paragraphs (a) and (a.1)", 3, 1]],
      links=[ALLOW, PENS, CLP, PP]),
    R("OAS-19-1.1", "19(1.1)", "definition", ACT,
      ("For the purposes of subsection 19(1), common-law partners do not become former common-law partners if the "
       "sole reason for their separation is that one of them is an incarcerated person described in subsection "
       "5(3) or paragraph 19(6)(f). Subsection 5(3) is not encoded."),
      ["Applies for the purposes of subsection 19(1)",
       "The sole reason for the separation is that one partner is an incarcerated person described in subsection 5(3) or paragraph 19(6)(f)"],
      "For the purposes of subsection (1), common-law partners do not become former common-law partners if the sole reason for their separation is that one of the partners is an incarcerated person described in subsection 5(3) or paragraph 19(6)(f).",
      [E("deeming", "former common-law partner status for subsection 19(1)",
         "common-law partners do not become former common-law partners if the sole reason for their separation is that one of the partners is an incarcerated person",
         "Status fiction: a separation due only to incarceration does not end the common-law partnership for s. 19(1).")],
      links=[CLP]),
    R("OAS-19-1.2", "19(1.2)", "definition", ACT,
      ("For the purposes of paragraph 19(1)(a), a spouse is not considered separated from the pensioner if the "
       "sole reason for the separation is that the pensioner is an incarcerated person described in subsection "
       "5(3), which is not encoded."),
      ["Applies for the purposes of paragraph 19(1)(a)",
       "The sole reason for the separation is that the pensioner is an incarcerated person described in subsection 5(3)"],
      "For the purposes of paragraph (1)(a), a spouse is not considered to be separated from the pensioner if the sole reason for the separation is that the pensioner is an incarcerated person described in subsection 5(3).",
      [E("deeming", "separation from the pensioner under paragraph 19(1)(a)",
         "a spouse is not considered to be separated from the pensioner if the sole reason for the separation is that the pensioner is an incarcerated person",
         "Status fiction for paragraph 19(1)(a).")],
      links=[PENS]),
    R("OAS-19-2", "19(2)", "applicationGate", "a person claiming an allowance under section 19",
      ("A person is eligible for an allowance under section 19 only if, on the day before the day their "
       "application is approved, they are a Canadian citizen or, if not, legally resident in Canada, or, on the "
       "day before they ceased to reside in Canada, they were a Canadian citizen or, if not, legally resident. "
       "Carried as a gate on subsection 19(1). The meaning of legal residence is left to regulations under "
       "subsection 19(3), which are not encoded."),
      ["(a) On the day before the day the application is approved, a Canadian citizen or, if not, legally resident in Canada; or",
       "(b) On the day before the day the person ceased to reside in Canada, a Canadian citizen or, if not, legally resident in Canada"],
      "A person is eligible for an allowance under this section only if (a) on the day preceding the day on which that person’s application for an allowance is approved that person is a Canadian citizen or, if not, is legally resident in Canada; or",
      [E("subjectTo", "19(1)", "A person is eligible for an allowance under this section only if",
         "Gate edge (rule-shape convention): legal residence or citizenship conditions every allowance under s. 19.")],
      links=[ALLOW]),
    R("OAS-19-3", "19(3)", "power", "the Governor in Council",
      "The Governor in Council may make regulations respecting the meaning of legal residence for subsection 19(2). The regulations are not encoded.",
      [], "The Governor in Council may make regulations respecting the meaning of legal residence for the purposes of subsection (2)."),
    R("OAS-19-4", "19(4)", "prohibition", MIN,
      ("Subject to subsection 19(4.1), no allowance may be paid under section 19 to the spouse or common-law "
       "partner of a pensioner in any payment period unless a joint application of the pensioner and the spouse "
       "or common-law partner, or an application described in section 30, has been made for that payment period "
       "and payment has been approved under Part III. Section 30 is not encoded. The subsection names the spouse "
       "or common-law partner only, not the former common-law partner of s. 19(1)."),
      ["A joint application of the pensioner and the spouse or common-law partner, or an application described in section 30, has been made for the payment period",
       "Payment of the allowance has been approved under Part III"],
      "no allowance may be paid under this section to the spouse or common-law partner of a pensioner in any payment period unless a joint application of the pensioner and the spouse or common-law partner, or an application described in section 30, has been made for payment of an allowance in respect of that payment period and payment of the allowance has been approved under this Part",
      [E("subjectTo", "19(4.1)", "Subject to subsection (4.1)", "The Minister's waiver displaces the application requirement.")],
      links=[ALLOW, PENS, CLP, PP]),
    R("OAS-19-4.01", "19(4.01)", "permission", "the spouse or common-law partner of a pensioner who is an incarcerated person described in subsection 5(3)",
      ("If the pensioner is an incarcerated person described in subsection 5(3), the spouse or common-law partner "
       "may apply for an allowance individually, and for subsection 19(4) that application is considered and "
       "dealt with as though it were a joint application. Subsection 5(3) is not encoded."),
      ["The pensioner is an incarcerated person described in subsection 5(3)"],
      "If the pensioner is an incarcerated person described in subsection 5(3), their spouse or common-law partner may apply for an allowance individually",
      [E("deeming", "joint application of the pensioner and the spouse or common-law partner, for subsection 19(4)",
         "that application shall be considered and dealt with as though it were a joint application of the pensioner and the spouse or common-law partner",
         "The individual application is treated as the joint application s. 19(4) requires.")],
      links=[PENS, CLP, ALLOW]),
    R("OAS-19-4.1", "19(4.1)", "power", MIN,
      ("The Minister may waive the subsection 19(4) application requirement for any month or months in a payment "
       "period if an application for an allowance has been made for an earlier payment period."),
      ["An application for payment of an allowance has been made in respect of a payment period before that payment period"],
      "The Minister may waive the requirement referred to in subsection (4) for an application for payment of an allowance for any month or months in a payment period if an application for payment of an allowance has been made in respect of any payment period before that payment period.",
      [E("exception", "19(4)", "The Minister may waive the requirement referred to in subsection (4)",
         "The waiver displaces the application requirement of s. 19(4) for the months waived.")],
      links=[ALLOW, PP]),
    R("OAS-19-4.2", "19(4.2)", "duty", MIN,
      ("Where the application requirement has been waived under subsection 19(4.1) for some months of a payment "
       "period and an application is required for later months in it, the Minister must notify the spouse or "
       "common-law partner in writing, not later than fifteen days before the first of those later months, that "
       "an application is required."),
      ["The requirement was waived under subsection 19(4.1) for a month or months in the payment period",
       "An application is required for a subsequent month or months in that payment period"],
      "the Minister shall, not later than fifteen days before that subsequent month or the first of those subsequent months, notify the spouse or common-law partner in writing that an application is required",
      amounts=[["minimum notice before the subsequent month, in days", 15, 1]],
      links=[ALLOW, CLP, PP]),
    R("OAS-19-4.3A", "19(4.3)", "power", MIN,
      ("Even where the application requirement has been waived under subsection 19(4.1), the Minister may "
       "require that an application under subsection 19(4) be made for any of the months waived."),
      ["The requirement for an application for the month or months has been waived under subsection 19(4.1)"],
      "the Minister may require that an application referred to in subsection (4) be made for payment of an allowance for that month or for any of those months",
      [E("notwithstanding", "19(4.1)", "Notwithstanding that the requirement for an application for any month or months has been waived under subsection (4.1)",
         "The Minister can withdraw the effect of a waiver.")],
      links=[ALLOW]),
    R("OAS-19-4.3B", "19(4.3)", "duty", MIN,
      ("Where the Minister requires an application under subsection 19(4.3), the Minister must notify the spouse "
       "or common-law partner in writing, not later than fifteen days before the first month concerned, that an "
       "application is required."),
      ["The Minister has required an application under subsection 19(4.3)"],
      "the Minister shall, not later than fifteen days before that month or the first of those months, notify the spouse or common-law partner in writing that an application is required",
      amounts=[["minimum notice before the month, in days", 15, 1]],
      links=[CLP]),
    R("OAS-19-5", "19(5)", "prohibition", MIN,
      ("An allowance under section 19 ceases to be payable at the end of the month in which the spouse, "
       "common-law partner or former common-law partner dies, becomes the spouse or common-law partner of "
       "another person, or no longer meets the conditions of subsection 19(1). Carried as a prohibition on "
       "payment for later months."),
      ["The person in respect of whom the allowance is paid dies, becomes the spouse or common-law partner of another person, or no longer meets the conditions in subsection 19(1)"],
      "An allowance under this section ceases to be payable on the expiration of the month in which the spouse, common-law partner or former common-law partner in respect of whom it is paid dies, becomes the spouse or common-law partner of another person, or no longer meets the conditions set out in subsection (1).",
      links=[ALLOW, CLP]),
    R("OAS-19-6-a", "19(6)(a)", "prohibition", MIN,
      (S19_6_CHAPEAU + "any month more than 11 months before the month in which the application is received or "
       "is deemed to have been made, or in which the requirement for an application has been waived. The deeming "
       "of an application's date is made elsewhere (not by this paragraph), so the paragraph carries no deeming edge."),
      ["The month is more than 11 months before the month of receipt, deemed application, or waiver, as the case may be"],
      "(a) any month that is more than 11 months before the month in which the application is received or is deemed to have been made or in which the requirement for an application has been waived, as the case may be;",
      amounts=[["maximum retroactivity, in months", 11, 1]],
      links=[ALLOW, PENS, CLP]),
    R("OAS-19-6-b", "19(6)(b)", "prohibition", MIN,
      S19_6_CHAPEAU + "any month for which no supplement may be paid to the pensioner. Subsection 19(6.1) takes some cases out.",
      ["No supplement may be paid to the pensioner for the month"],
      "(b) any month for which no supplement may be paid to the pensioner;",
      links=[ALLOW, PENS, CLP, SUPP]),
    R("OAS-19-6-c", "19(6)(c)", "prohibition", MIN,
      (S19_6_CHAPEAU + "any month throughout which the spouse or common-law partner is absent from Canada, having "
       "left Canada before or after becoming entitled to an allowance and having remained outside Canada before "
       "that month for six consecutive months, not counting the month of departure."),
      ["Absent from Canada throughout the month",
       "Remained outside Canada before the month for six consecutive months, exclusive of the month of departure"],
      "(c) any month throughout which the spouse or common-law partner is absent from Canada, having left Canada either before or after becoming entitled to an allowance under this Part and having remained outside Canada before that month for six consecutive months, exclusive of the month in which he left Canada;",
      amounts=[["consecutive months outside Canada", 6, 1]],
      links=[ALLOW, PENS, CLP]),
    R("OAS-19-6-d", "19(6)(d)", "prohibition", MIN,
      (S19_6_CHAPEAU + "any month during which a sponsor's undertaking under the Immigration and Refugee Protection "
       "Act is in effect for the spouse or common-law partner. That Act is not encoded; subsection 19(6.2) takes "
       "some cases out."),
      ["An undertaking by a sponsor under the Immigration and Refugee Protection Act is in effect for the person during the month"],
      "(d) any month during which the spouse or common-law partner is a person in respect of whom an undertaking by a sponsor is in effect as provided under the Immigration and Refugee Protection Act ;",
      links=[ALLOW, PENS, CLP]),
    R("OAS-19-6-e", "19(6)(e)", "prohibition", MIN,
      (S19_6_CHAPEAU + "any month before the month in which paragraph 19(6)(e) came into force, in the case of a "
       "common-law partner who was not a spouse (in the meaning spouse had before that coming into force), "
       "despite subsection 23(2). The former meaning of spouse is not encoded."),
      ["The person is a common-law partner who was not a spouse, in the former meaning, immediately before the paragraph came into force",
       "The month is before the month in which the paragraph came into force"],
      "(e) in the case of a common-law partner who was not a spouse immediately before the coming into force of this paragraph (“spouse” having in this paragraph the meaning that it had immediately before that coming into force), notwithstanding subsection 23(2), any month before the month in which this paragraph comes into force; or",
      [E("notwithstanding", "23(2)", "notwithstanding subsection 23(2)",
         "The earlier effective date for approvals under s. 23(2) cannot reach months before the paragraph's coming into force.")],
      links=[ALLOW, PENS, CLP]),
    R("OAS-19-6-f", "19(6)(f)", "prohibition", MIN,
      (S19_6_CHAPEAU + "any period of incarceration, except its first month, during which the spouse or "
       "common-law partner is serving a sentence in a penitentiary, or a sentence exceeding 90 days in a "
       "provincial prison (Prisons and Reformatories Act s. 2(1)) where the province has an agreement under "
       "section 41 of the Department of Employment and Social Development Act. Those Acts are not encoded."),
      ["The first month of the period of incarceration is excluded",
       "The spouse or common-law partner is incarcerated and subject to a sentence of imprisonment that is (i) to be served in a penitentiary by virtue of any Act of Parliament, or",
       "(ii) a sentence that exceeds 90 days and is to be served in a prison, as defined in subsection 2(1) of the Prisons and Reformatories Act, if the government of the province in which the prison is located has entered into an agreement under section 41 of the Department of Employment and Social Development Act"],
      "(f) any period of incarceration — exclusive of the first month of that period — during which the spouse or common-law partner is subject to a sentence of imprisonment",
      amounts=[["sentence length a provincial sentence must exceed, in days", 90, 1]],
      links=[ALLOW, PENS, CLP]),
    R("OAS-19-6.1", "19(6.1)", "exemption", "the spouse or common-law partner of a pensioner",
      ("Paragraph 19(6)(b) does not apply in respect of a month for which a supplement would be payable to the "
       "pensioner if the pensioner's special qualifying factor for that month were one, or if the pensioner were "
       "not precluded from receiving a supplement by subsection 5(3) (not encoded)."),
      ["(a) A supplement would be payable to the pensioner if the pensioner's special qualifying factor for the month were equal to one; or",
       "(b) A supplement would be payable to the pensioner if the pensioner were not precluded from receiving it by subsection 5(3)"],
      "Paragraph (6)(b) does not apply to a spouse or common-law partner of a pensioner in respect of a month for which a supplement would be payable to the pensioner if (a) the special qualifying factor of that pensioner for that month were equal to one; or (b) the pensioner were not precluded from receiving a supplement by virtue of the application of subsection 5(3).",
      [E("exception", "19(6)(b)", "Paragraph (6)(b) does not apply", "Takes these spouses and partners out of the bar in 19(6)(b).")],
      links=[CLP, PENS, SUPP, SQF]),
    R("OAS-19-6.2", "19(6.2)", "exemption", "the spouse or common-law partner of a pensioner",
      ("Paragraph 19(6)(d) does not apply to a spouse or common-law partner who was qualified to receive an "
       "allowance immediately before the paragraph came into force (whether or not they had applied), or if an "
       "event provided by the regulations has occurred. The regulations are not encoded."),
      ["(a) Qualified to receive an allowance immediately before the day the paragraph came into force, whether or not they had applied; or",
       "(b) An event provided by the regulations has occurred"],
      "Paragraph (6)(d) does not apply to a spouse or common-law partner (a) who was qualified to receive an allowance immediately before the day on which this paragraph comes into force, whether or not they had applied for it; or (b) if an event as provided by the regulations has occurred.",
      [E("exception", "19(6)(d)", "Paragraph (6)(d) does not apply", "Takes these spouses and partners out of the sponsorship bar in 19(6)(d).")],
      links=[CLP, ALLOW]),
    R("OAS-19-6.3", "19(6.3)", "duty", MIN,
      ("An allowance suspended under paragraph 19(6)(f) must resume for the month in which the spouse or "
       "common-law partner is released, but only if they have notified the Minister in writing, before or after "
       "release, and continue to be eligible."),
      ["The allowance was suspended by virtue of paragraph 19(6)(f)",
       "(a) The person has notified the Minister in writing before or after their release",
       "(b) The person continues to be eligible for an allowance"],
      "Payment of an allowance that is suspended by virtue of paragraph (6)(f) shall resume in respect of the month in which the spouse or common-law partner is released but only if they (a) have notified the Minister in writing before or after their release; and (b) continue to be eligible for an allowance.",
      links=[ALLOW, CLP, REL]),
    R("OAS-19-7", "19(7)", "definition", ACT,
      ("The amount of the allowance payable under section 19 to the spouse or common-law partner of a pensioner "
       "is determined under subsection 22(3). A definition by cross-reference; the amount is carried by the "
       "OAS-22-3 branch rules."),
      [], "The amount of the allowance that may be paid under this section to the spouse or common-law partner of a pensioner shall be determined in accordance with subsection 22(3).",
      links=[ALLOW, CLP, PENS]),
    R("OAS-19-8", "19(8)", "power", MIN,
      ("Where an application has been made under subsection 19(4) for a payment period, the Minister may, after "
       "any investigation the Minister considers necessary, direct that for calculating the allowance the "
       "monthly joint income be determined without the pensioner's income for the base calendar year, where "
       "satisfied that the spouse or common-law partner, for reasons attributable to neither of them, was not "
       "living with the pensioner in a dwelling maintained by either of them when the application was made."),
      ["An application has been made under subsection 19(4) for the payment period",
       "The Minister is satisfied that, as a result of circumstances not attributable to the pensioner or the spouse or common-law partner, the spouse or common-law partner was not living with the pensioner in a dwelling maintained by one or the other of them at the time the application was made"],
      "the Minister may, after any investigation of the circumstances that he or she considers necessary, direct that for the purpose of calculating the allowance, the monthly joint income , as defined in subsection 22(1), be determined without taking into account the pensioner’s income for the base calendar year",
      [E("exception", "22(1)", "be determined without taking into account the pensioner’s income for the base calendar year",
         "Displacement (pattern 18): a direction under s. 19(8) removes the pensioner's income from the s. 22(1) monthly joint income used to calculate the allowance; the computational side is the spouse-only branch of the definition (OAS-22-1-MJI-SP, para. (b)), which lasts until the direction is cancelled under s. 19(9).")],
      links=[ALLOW, MJI, MJISP, PENS, CLP, INC, BCY, PP]),
    R("OAS-19-9A", "19(9)", "definition", ACT,
      "A direction made under subsection 19(8) for a payment period is deemed to be a direction made for every subsequent payment period.",
      [], "A direction made under subsection (8) in respect of a payment period is deemed to be a direction made in respect of every subsequent payment period",
      [E("deeming", "direction under subsection 19(8) for subsequent payment periods",
         "A direction made under subsection (8) in respect of a payment period is deemed to be a direction made in respect of every subsequent payment period",
         "The direction continues until cancelled under the same subsection.")],
      links=[PP]),
    R("OAS-19-9B", "19(9)", "power", MIN,
      "The Minister may, after any investigation the Minister considers necessary, cancel a direction made under subsection 19(8).",
      [], "the Minister may, after any investigation of the circumstances that he or she considers necessary, cancel the direction"),
]

S20 = [
    R("OAS-20A", "20", "power", "the Minister (the text does not name who suspends)",
      ("Payment of an allowance under section 19 or 21 may be suspended if the beneficiary fails to comply with "
       "any provision of the Act or the regulations. Resumption is the companion rule OAS-20B."),
      ["The allowance is payable under section 19 or 21",
       "The beneficiary fails to comply with any of the provisions of the Act or the regulations"],
      "Payment of an allowance under section 19 or 21 may be suspended if the beneficiary fails to comply with any of the provisions of this Act or the regulations",
      links=[ALLOW, BEN]),
    R("OAS-20B", "20", "permission", "the Minister (the text does not name who resumes)",
      "Payment of an allowance suspended under section 20 may be resumed when the beneficiary complies with the provisions not complied with.",
      ["Payment was suspended under section 20", "The beneficiary complies with those provisions"],
      "but payment may be resumed when the beneficiary complies with those provisions",
      links=[ALLOW, BEN]),
]

# ------------------------------------------------------------ s. 21

S21_9_CHAPEAU = "No allowance may be paid under section 21 to a survivor, under an application, for "
S21 = [
    R("OAS-21-1", "21(1)", "permission", "the Minister, paying an allowance to a survivor",
      ("Subject to the Act and the regulations, for each month in any payment period an allowance may be paid to "
       "a survivor who has attained sixty but not sixty-five years of age and who has resided in Canada after age "
       "18 and before approval for an aggregate of at least ten years and, where that period is under twenty "
       "years, was resident in Canada on the day before approval. The regulations are not encoded."),
      ["(a) The survivor has attained sixty years of age but has not attained sixty-five years of age",
       "(b) The survivor has resided in Canada after attaining eighteen years of age and before the day their application is approved for an aggregate period of at least ten years and, where that period is less than twenty years, was resident in Canada on the day before the day their application is approved"],
      "an allowance may be paid to a survivor who (a) has attained sixty years of age but has not attained sixty-five years of age",
      [E("subjectTo", "this Act and the regulations", "Subject to this Act and the regulations",
         "Eligibility is limited by the rest of the Act (among others ss. 21(2), (4), (7) to (9) and 21.1) and by the regulations, which are not encoded.")],
      amounts=[["minimum age in paragraph (a), in years", 60, 1], ["age at which eligibility ends in paragraph (a), in years", 65, 1],
               ["age after which residence counts in paragraph (b), in years", 18, 1],
               ["minimum aggregate residence in paragraph (b), in years", 10, 1],
               ["aggregate residence below which residence on the day before approval is required, in years", 20, 1]],
      links=[ALLOW, SURV, PP]),
    R("OAS-21-2", "21(2)", "applicationGate", "a survivor claiming an allowance under section 21",
      ("A survivor is eligible for an allowance under section 21 only if, on the day before approval, they are a "
       "Canadian citizen or, if not, legally resident in Canada, or, on the day before they ceased to reside in "
       "Canada, they were. Carried as a gate on subsection 21(1); legal residence is left to regulations under "
       "subsection 21(3), not encoded."),
      ["(a) On the day before the day the application is approved, a Canadian citizen or, if not, legally resident in Canada; or",
       "(b) On the day before the day the survivor ceased to reside in Canada, a Canadian citizen or, if not, legally resident in Canada"],
      "A survivor is eligible for an allowance under this section only if (a) on the day preceding the day on which their application for an allowance is approved they are a Canadian citizen or, if not, are legally resident in Canada; or",
      [E("subjectTo", "21(1)", "A survivor is eligible for an allowance under this section only if",
         "Gate edge (rule-shape convention): legal residence or citizenship conditions every allowance under s. 21.")],
      links=[SURV, ALLOW]),
    R("OAS-21-3", "21(3)", "power", "the Governor in Council",
      "The Governor in Council may make regulations respecting the meaning of legal residence for subsection 21(2). The regulations are not encoded.",
      [], "The Governor in Council may make regulations respecting the meaning of legal residence for the purposes of subsection (2)."),
    R("OAS-21-4", "21(4)", "prohibition", MIN,
      ("Subject to subsections 21(5) and (5.1), no allowance may be paid to a survivor under section 21 in any "
       "payment period unless the survivor has applied for that payment period and payment has been approved "
       "under Part III."),
      ["The survivor has made an application for an allowance in respect of the payment period",
       "Payment of the allowance has been approved under Part III"],
      "no allowance may be paid to a survivor under this section in any payment period unless the survivor has made an application for an allowance in respect of that payment period and payment of the allowance has been approved under this Part",
      [E("subjectTo", "21(5)", "Subject to subsections (5) and (5.1)",
         "The joint-application exception and the Minister's waiver displace the application requirement."),
       E("subjectTo", "21(5.1)", "Subject to subsections (5) and (5.1)")],
      links=[ALLOW, SURV, PP]),
    R("OAS-21-5", "21(5)", "exemption", "the survivor of a pensioner",
      ("Where the spouses or common-law partners made a joint application under section 19, before the "
       "pensioner's death, for months in the payment period of the death or the following one, the survivor "
       "need not apply under subsection 21(4) for an allowance under section 21 for months in the payment period "
       "covered by the joint application."),
      ["Before the pensioner's death the spouses or common-law partners made a joint application under section 19 for months in the payment period of the death or the following payment period",
       "Applies to months in the payment period in respect of which the joint application was made"],
      "Where the spouses or the common-law partners had, before the death of the pensioner, made a joint application for the allowance under section 19 for months in the payment period of the pensioner’s death or the following payment period, no application is required to be made by the pensioner’s survivor under subsection (4) in respect of the payment of an allowance under this section for months in the payment period in respect of which the joint application was made.",
      [E("exception", "21(4)", "no application is required to be made by the pensioner’s survivor under subsection (4)",
         "Takes these survivors out of the application requirement.")],
      links=[ALLOW, CLP, PENS, SURV, PP]),
    R("OAS-21-5.1", "21(5.1)", "power", MIN,
      ("The Minister may waive the subsection 21(4) application requirement for any month or months in a payment "
       "period if an application for an allowance has been made for an earlier payment period."),
      ["An application for payment of an allowance has been made in respect of a payment period before that payment period"],
      "The Minister may waive the requirement referred to in subsection (4) for an application for payment of an allowance for any month or months in a payment period if an application for payment of an allowance has been made in respect of any payment period before that payment period.",
      [E("exception", "21(4)", "The Minister may waive the requirement referred to in subsection (4)",
         "The waiver displaces the application requirement of s. 21(4) for the months waived.")],
      links=[ALLOW, PP]),
    R("OAS-21-5.2", "21(5.2)", "duty", MIN,
      ("Where the requirement has been waived under subsection 21(5.1) for some months of a payment period and "
       "an application is required for later months in it, the Minister must notify the survivor in writing, not "
       "later than fifteen days before the first of those later months, that an application is required."),
      ["The requirement was waived under subsection 21(5.1) for a month or months in the payment period",
       "An application is required for a subsequent month or months in that payment period"],
      "the Minister shall, not later than fifteen days before that subsequent month or the first of those subsequent months, notify the survivor in writing that an application is required",
      amounts=[["minimum notice before the subsequent month, in days", 15, 1]],
      links=[ALLOW, SURV, PP]),
    R("OAS-21-5.3A", "21(5.3)", "power", MIN,
      "Even where the requirement has been waived under subsection 21(5.1), the Minister may require the survivor to apply for any of the months waived.",
      ["The requirement for an application for the month or months has been waived under subsection 21(5.1)"],
      "the Minister may require that the survivor make such an application for that month or for any of those months",
      [E("notwithstanding", "21(5.1)", "Notwithstanding that the requirement for an application for payment of an allowance for any month or months has been waived under subsection (5.1)",
         "The Minister can withdraw the effect of a waiver.")],
      links=[SURV, ALLOW]),
    R("OAS-21-5.3B", "21(5.3)", "duty", MIN,
      ("Where the Minister requires an application under subsection 21(5.3), the Minister must notify the "
       "survivor in writing, not later than fifteen days before the first month concerned, that an application "
       "is required."),
      ["The Minister has required an application under subsection 21(5.3)"],
      "the Minister shall, not later than fifteen days before that month or the first of those months, notify the survivor in writing that an application is required",
      amounts=[["minimum notice before the month, in days", 15, 1]],
      links=[SURV]),
    R("OAS-21-6", "21(6)", "permission", "the Minister, paying an allowance to a survivor",
      ("An allowance may be paid under section 21 beginning with the month after the later of the month in which "
       "the applicant becomes a survivor and the month in which the applicant attains sixty years of age."),
      ["The first month is the month after the later of the month of becoming a survivor and the month of attaining sixty years of age"],
      "An allowance may be paid under this section commencing with the month following the month in which the applicant becomes a survivor or attains sixty years of age, whichever is later.",
      amounts=[["age, in years", 60, 1]],
      links=[ALLOW, APPL, SURV]),
    R("OAS-21-7", "21(7)", "prohibition", MIN,
      "Despite subsections 21(6) and 23(2), no allowance may be paid under section 21 for any month before September 1985.",
      ["The month is before September 1985"],
      "no allowance may be paid under this section for any month prior to September, 1985",
      [E("notwithstanding", "21(6)", "Notwithstanding subsections (6) and 23(2)",
         "Neither the commencement rule nor the earlier effective date of approval reaches months before September 1985."),
       E("notwithstanding", "23(2)", "Notwithstanding subsections (6) and 23(2)")],
      links=[ALLOW]),
    R("OAS-21-7.1", "21(7.1)", "prohibition", MIN,
      ("For a survivor who was not a widow immediately before subsection 21(7.1) came into force (widow in its "
       "former meaning, not encoded): no allowance may be paid unless the survivor became a survivor on or after "
       "January 1, 1998, and none for any month before the month in which the subsection came into force."),
      ["The survivor was not a widow, in the former meaning, immediately before the subsection came into force",
       "(a) No allowance unless the survivor became a survivor on or after January 1, 1998",
       "(b) No allowance for any month before the month in which the subsection came into force"],
      "(a) no allowance may be paid under this section unless the survivor became a survivor on or after January 1, 1998; and",
      links=[SURV, ALLOW]),
    R("OAS-21-8", "21(8)", "prohibition", MIN,
      ("An allowance under section 21 ceases to be payable at the end of the month in which the survivor dies, "
       "attains sixty-five years of age or ceases to be a survivor. Carried as a prohibition on payment for later "
       "months."),
      ["The survivor dies, attains sixty-five years of age or ceases to be a survivor"],
      "An allowance under this section ceases to be payable on the expiration of the month in which the survivor in respect of whom it is paid dies, attains sixty-five years of age or ceases to be a survivor.",
      amounts=[["age at which the allowance ceases, in years", 65, 1]],
      links=[ALLOW, SURV]),
    R("OAS-21-9-a", "21(9)(a)", "prohibition", MIN,
      (S21_9_CHAPEAU + "any month more than 11 months before the month in which the application is received or is "
       "deemed to have been made, or in which the requirement for an application has been waived. The deeming of "
       "an application's date is made elsewhere, so the paragraph carries no deeming edge."),
      ["The month is more than 11 months before the month of receipt, deemed application, or waiver, as the case may be"],
      "(a) any month more than 11 months before the month in which the application is received or is deemed to have been made or in which the requirement for an application has been waived, as the case may be;",
      amounts=[["maximum retroactivity, in months", 11, 1]],
      links=[ALLOW, SURV]),
    R("OAS-21-9-b", "21(9)(b)", "prohibition", MIN,
      (S21_9_CHAPEAU + "any month throughout which the survivor is absent from Canada, having left before or after "
       "becoming entitled and having remained out of Canada before that month for six consecutive months, not "
       "counting the month of departure."),
      ["Absent from Canada throughout the month",
       "Remained out of Canada before the month for six consecutive months, exclusive of the month of departure"],
      "(b) any month throughout which the survivor is absent from Canada, having absented themself from Canada either before or after becoming entitled to an allowance under this Part and having remained out of Canada before that month for six consecutive months, exclusive of the month in which they left Canada; or",
      amounts=[["consecutive months outside Canada", 6, 1]],
      links=[ALLOW, SURV]),
    R("OAS-21-9-c", "21(9)(c)", "prohibition", MIN,
      (S21_9_CHAPEAU + "any month during which a sponsor's undertaking under the Immigration and Refugee Protection "
       "Act is in effect for the survivor. That Act is not encoded; subsection 21(9.1) takes some cases out."),
      ["An undertaking by a sponsor under the Immigration and Refugee Protection Act is in effect for the survivor during the month"],
      "(c) any month during which the survivor is a person in respect of whom an undertaking by a sponsor is in effect as provided under the Immigration and Refugee Protection Act ; or",
      links=[ALLOW, SURV]),
    R("OAS-21-9-d", "21(9)(d)", "prohibition", MIN,
      (S21_9_CHAPEAU + "any period of incarceration, except its first month, during which the survivor is serving "
       "a sentence in a penitentiary, or a sentence exceeding 90 days in a provincial prison where the province "
       "has an agreement under section 41 of the Department of Employment and Social Development Act. Those Acts "
       "are not encoded."),
      ["The first month of the period of incarceration is excluded",
       "The survivor is incarcerated and subject to a sentence of imprisonment that is (i) to be served in a penitentiary by virtue of any Act of Parliament, or",
       "(ii) a sentence that exceeds 90 days and is to be served in a prison, as defined in subsection 2(1) of the Prisons and Reformatories Act, if the government of the province in which the prison is located has entered into an agreement under section 41 of the Department of Employment and Social Development Act"],
      "(d) any period of incarceration — exclusive of the first month of that period — during which the survivor is subject to a sentence of imprisonment",
      amounts=[["sentence length a provincial sentence must exceed, in days", 90, 1]],
      links=[ALLOW, SURV]),
    R("OAS-21-9.1", "21(9.1)", "exemption", "a survivor",
      ("Paragraph 21(9)(c) does not apply to a survivor who was qualified to receive an allowance immediately "
       "before the paragraph came into force (whether or not they had applied), or if an event provided by the "
       "regulations has occurred. The regulations are not encoded."),
      ["(a) Qualified to receive an allowance immediately before the day the paragraph came into force, whether or not they had applied; or",
       "(b) An event provided by the regulations has occurred"],
      "Paragraph (9)(c) does not apply to a survivor (a) who was qualified to receive an allowance immediately before the day on which this paragraph comes into force, whether or not they had applied for it; or (b) if an event as provided by the regulations has occurred.",
      [E("exception", "21(9)(c)", "Paragraph (9)(c) does not apply", "Takes these survivors out of the sponsorship bar in 21(9)(c).")],
      links=[SURV, ALLOW]),
    R("OAS-21-9.2", "21(9.2)", "duty", MIN,
      ("An allowance suspended under paragraph 21(9)(d) must resume for the month in which the survivor is "
       "released, but only if they have notified the Minister in writing, before or after release, and continue "
       "to be eligible."),
      ["The allowance was suspended by virtue of paragraph 21(9)(d)",
       "(a) The survivor has notified the Minister in writing before or after their release",
       "(b) The survivor continues to be eligible for an allowance"],
      "Payment of an allowance suspended by virtue of paragraph (9)(d) shall resume in respect of the month in which the survivor is released but only if they (a) have notified the Minister in writing before or after their release; and (b) continue to be eligible for an allowance.",
      links=[ALLOW, SURV, REL]),
    R("OAS-21-10", "21(10)", "definition", ACT,
      ("The amount of the allowance payable under section 21 to a survivor is determined under subsection 22(4). "
       "A definition by cross-reference; the amount is carried by the OAS-22-4 branch rules."),
      [], "The amount of the allowance that may be paid under this section to a survivor shall be determined in accordance with subsection 22(4).",
      links=[ALLOW, SURV]),
    R("OAS-21-11", "21(11)", "applicationGate", ACT,
      ("Where subsection 21(5) applies, subsection 21(10) also applies to the months of the payment period "
       "covered by the joint application that fall after the pensioner's death. Carried as a gate extending the "
       "reach of 21(10)."),
      ["Subsection 21(5) applies",
       "Months in the payment period in respect of which the joint application was made that are after the pensioner's death"],
      "Where subsection (5) applies, subsection (10) also applies in respect of months in the payment period in respect of which the joint application was made and that are after the pensioner’s death.",
      [E("subjectTo", "21(10)", "Where subsection (5) applies, subsection (10) also applies",
         "Gate edge (rule-shape convention); the gate extends, rather than limits, the months 21(10) reaches.")],
      links=[PENS, PP]),
    R("OAS-21-12", "21(12)", "definition", ACT,
      ("A person's eligibility for an allowance under section 21 in respect of a deceased spouse or common-law "
       "partner is not affected by another person's eligibility in respect of the same deceased. Carried as a "
       "scope provision."),
      [], "A person’s eligibility for an allowance under this section in respect of a deceased spouse or common-law partner is not affected by the eligibility of another person for an allowance under this section in respect of that deceased spouse or common-law partner.",
      links=[ALLOW, CLP]),
]

# ------------------------------------------------------------ s. 21.1

S21_1 = [
    R("OAS-21.1-1", "21.1(1)", "prohibition", MIN,
      ("Despite section 21, an allowance under section 21 is not payable to an individual who would otherwise "
       "be entitled to it on the death of their spouse or common-law partner if the Minister is informed and "
       "satisfied that the individual has been convicted of the first or second degree murder or manslaughter of "
       "that spouse or common-law partner."),
      ["The individual would otherwise have been entitled to the allowance as a result of the death of their spouse or common-law partner",
       "The Minister is informed and satisfied that the individual has been convicted of first or second degree murder or manslaughter of that spouse or common-law partner"],
      "an allowance under that section is not payable to an individual who otherwise would have been entitled to receive such an allowance as a result of the death of their spouse or common-law partner if the Minister is informed and satisfied that the individual has been convicted of first or second degree murder or manslaughter of that spouse or common-law partner",
      [E("notwithstanding", "21(1)", "Despite section 21",
         "The words name section 21 as a whole; the edge aims at the payment permission in 21(1), the rule that carries the entitlement.")],
      links=[ALLOW, CLP, FSDM, MANSL]),
    R("OAS-21.1-2A", "21.1(2)", "saving", "an individual whose conviction is reversed, withdrawn or stayed",
      ("If the Minister is informed and satisfied that the individual's conviction for first or second degree "
       "murder or manslaughter of their spouse or common-law partner has been reversed, the charges withdrawn, or "
       "the proceedings stayed and not recommenced in time, and all rights of appeal are exhausted, the "
       "entitlement under section 21 becomes payable as if subsection 21.1(1) had never applied."),
      ["The conviction has been reversed, the charges have been withdrawn, or the proceedings were stayed and not recommenced within the required time",
       "All rights of appeal have been exhausted",
       "The Minister is informed and satisfied of the above"],
      "the individual’s entitlement to the allowance to which they would otherwise have been entitled under section 21 becomes payable in accordance with that section as if subsection (1) had never applied",
      [E("exception", "21.1(1)", "as if subsection (1) had never applied",
         "Saving: restores the section 21 entitlement against 21.1(1).")],
      links=[ALLOW, CLP, FSDM, MANSL]),
    R("OAS-21.1-2B", "21.1(2)", "duty", MIN,
      "In the case described in subsection 21.1(2), any amount recovered from the person must be repaid.",
      ["The conditions of subsection 21.1(2) are met"],
      "any amount recovered from the person shall be repaid",
      [E("exception", "21.1(4)", "any amount recovered from the person shall be repaid",
         "Displacement: amounts recovered under 21.1(4) are returned once the conviction is reversed, the charges withdrawn or the proceedings stayed and appeals exhausted.")]),
    R("OAS-21.1-3", "21.1(3)", "power", MIN,
      ("If an individual has been convicted by a court outside Canada of an offence that would have been first or "
       "second degree murder or manslaughter in Canada, the Minister may deem that conviction to be such a "
       "conviction for section 21.1."),
      ["Conviction by a court outside Canada",
       "The offence, if committed in Canada, would have constituted first or second degree murder or manslaughter"],
      "If an individual has been convicted by a court outside Canada in respect of an offence that, if it had been committed in Canada, would have constituted first or second degree murder or manslaughter, the Minister may deem that conviction to be a conviction of first or second degree murder or manslaughter for the purposes of this section.",
      [E("deeming", "a conviction outside Canada, as a conviction for section 21.1",
         "the Minister may deem that conviction to be a conviction of first or second degree murder or manslaughter for the purposes of this section",
         "A power to deem: the fiction operates when the Minister exercises it.")],
      links=[FSDM, MANSL]),
    R("OAS-21.1-4A", "21.1(4)", "definition", ACT,
      ("A person who has received an allowance and of whom the Minister is later informed and satisfied that they "
       "were convicted of the first or second degree murder or manslaughter of the spouse or common-law partner "
       "whose death gave the entitlement is deemed not to have been entitled to it; the amount is a debt due to "
       "Her Majesty under section 37 (not encoded)."),
      ["The person has received an allowance referred to in section 21.1",
       "The Minister is subsequently informed and satisfied that the person has been convicted of first or second degree murder or manslaughter of their spouse or common-law partner whose death would otherwise have resulted in the person having been entitled to that allowance"],
      "shall be deemed not to have been entitled to receive such an allowance",
      [E("deeming", "entitlement to an allowance already received",
         "shall be deemed not to have been entitled to receive such an allowance",
         "Retroactive fiction; the debt itself arises under s. 37, outside the block.")],
      links=[ALLOW, CLP, FSDM, MANSL]),
    R("OAS-21.1-4B", "21.1(4)", "duty", MIN,
      "In the case described in subsection 21.1(4), the Minister must recover the amounts, including any paid before the date of conviction.",
      ["The person is deemed under subsection 21.1(4) not to have been entitled"],
      "the Minister shall recover those amounts, including any amounts paid before the date of the individual’s conviction",
      links=[ALLOW]),
    R("OAS-21.1-5", "21.1(5)", "applicationGate", ACT,
      ("For greater certainty, section 21.1 applies to any first or second degree murder or manslaughter "
       "conviction of which the Minister is informed before, on or after the section came into force."),
      [], "For greater certainty, this section applies in respect of any first or second degree murder or manslaughter conviction of which the Minister is informed before, on or after the coming into force of this section.",
      [E("forGreaterCertainty", "21.1(1)",
         "For greater certainty, this section applies in respect of any first or second degree murder or manslaughter conviction of which the Minister is informed before, on or after the coming into force of this section",
         "Temporal reach of the whole section; edges aim at its bar (21.1(1)) and its recovery rule (21.1(4))."),
       E("forGreaterCertainty", "21.1(4)",
         "For greater certainty, this section applies in respect of any first or second degree murder or manslaughter conviction of which the Minister is informed before, on or after the coming into force of this section")],
      links=[FSDM, MANSL]),
    R(FSDM, "21.1(6)", "definition", ACT,
      "For section 21.1, first or second degree murder means murder within the meaning of section 231 of the Criminal Code, which is not encoded.",
      [], "For the purpose of this section, first or second degree murder means murder within the meaning of section 231 of the Criminal Code"),
    R(MANSL, "21.1(7)", "definition", ACT,
      "For section 21.1, manslaughter means manslaughter within the meaning of the Criminal Code, which is not encoded.",
      [], "For the purpose of this section, manslaughter means manslaughter within the meaning of the Criminal Code"),
    R("OAS-21.1-8", "21.1(8)", "exemption", "an individual convicted of manslaughter",
      ("Section 21.1 does not apply to an individual convicted of manslaughter who is released on the conditions "
       "of a probation order under paragraph 731(1)(a) of the Criminal Code (not encoded)."),
      ["Convicted of manslaughter",
       "Released on the conditions prescribed in a probation order under paragraph 731(1)(a) of the Criminal Code"],
      "This section does not apply to an individual who is convicted of manslaughter if the individual is released on the conditions prescribed in a probation order under paragraph 731(1)(a) of the Criminal Code",
      [E("exception", "21.1(1)", "This section does not apply",
         "The words take the individual out of the whole section; edges aim at its bar (21.1(1)) and its recovery rule (21.1(4))."),
       E("exception", "21.1(4)", "This section does not apply")],
      links=[MANSL]),
]

# ------------------------------------------------------------ s. 22(1)

ROUND_B = ("B is the product of four-thirds of the rounded pension equivalent and the {who}'s special qualifying "
           "factor for the month, rounded, where it is not a multiple of four dollars, to the next higher multiple "
           "of four dollars. The rounding is not expressible in Expr: B enters the formula as the input {v}, "
           "already rounded, and the product and its rounding stay in this prose.")

S22_1 = [
    R(BCY, "22(1)", "definition", ACT,
      "In section 22, base calendar year has the same meaning as in section 10, which is outside the block (Part II).",
      [], "base calendar year has the same meaning as in section 10"),
    R(CPP, "22(1)", "definition", ACT,
      "In section 22, the current payment period is the payment period in respect of which an application for an allowance is made under Part III.",
      [], "current payment period means the payment period in respect of which an application for an allowance is made under this Part",
      links=[PP, ALLOW]),
    R(INC22, "22(1)", "definition", ACT,
      ("In section 22, income, for determining benefits under Part III for a month before July 1, 1999, means "
       "income calculated as prescribed by section 13, which is outside the block. For later months the s. 2 "
       "definition governs."),
      ["Applies to benefits for months before July 1, 1999"],
      "income , for the purposes of determining the amount of benefits under this Part that may be paid for a month before July 1, 1999, means the income calculated as prescribed by section 13"),
    R(MIS, "22(1)", "definition", ACT,
      ("The monthly income of a survivor in a current payment period is one-twelfth of the survivor's income for "
       "the base calendar year (the s. 2 meaning of income, or the 22(1) meaning for months before July 1, 1999)."),
      [], "monthly income of a survivor in a current payment period is the amount that equals one-twelfth of their income for the base calendar year",
      formula=rate("1/12", var("incV")), amounts=[["fraction of the yearly income", 1, 12]],
      links=[SURV, CPP, INC, INC22, BCY]),
    R(MJI, "22(1)", "definition", ACT,
      ("The monthly joint income of a pensioner and their spouse or common-law partner in a current payment "
       "period is 1/12 of the total of both of their incomes for the base calendar year. The spouse-only branch "
       "for the periods in paragraphs (a) and (b) is the rule OAS-22-1-MJI-SP."),
      ["Except, for calculating the allowance to the pensioner's spouse or common-law partner under subsection (3), during the periods in paragraphs (a) and (b) of the definition, when the amount is 1/12 of the spouse's or common-law partner's income alone (OAS-22-1-MJI-SP)"], "monthly joint income of a pensioner and their spouse or common-law partner in a current payment period is the amount that equals 1/12 of the total of both of their incomes for the base calendar year",
      formula=rate("1/12", add(var("incP"), var("incS"))), amounts=[["fraction of the yearly incomes", 1, 12]],
      links=[PENS, CLP, CPP, INC, INC22, BCY]),
    R(MJISP, "22(1)", "definition", ACT,
      ("For calculating the allowance to the pensioner's spouse or common-law partner under subsection 22(3), "
       "the monthly joint income is 1/12 of the spouse's or partner's income alone for the base calendar year "
       "during (a) the months the pensioner is an incarcerated person described in subsection 5(3) (not "
       "encoded), excluding the first month of incarceration and the month of release, or (b) where a direction "
       "under subsection 19(8) has not been cancelled under subsection 19(9), the months, excluding the first, "
       "in which the spouse or partner is not living with the pensioner in a dwelling maintained by either. "
       "The direction is made under OAS-19-8, a power rule, which a definition link cannot target; the link goes "
       "to OAS-19-9A, the rule that carries the direction to every later payment period."),
      ["Applies only for calculating the allowance under subsection 22(3)",
       "(a) Months during which the pensioner is an incarcerated person described in subsection 5(3), exclusive of the first month of incarceration and the month of release; or",
       "(b) Where a direction under subsection 19(8) for the spouse or common-law partner has not been cancelled under subsection 19(9), the months, exclusive of the first month, during which the spouse or common-law partner is not living with the pensioner in a dwelling maintained by one or the other of them"],
      "for the purpose of calculating the allowance that may be paid to the pensioner’s spouse or common-law partner under subsection (3) for either of the following periods, it is the amount that equals 1/12 of the income of the spouse or common-law partner for the base calendar year",
      formula=rate("1/12", var("incS")), amounts=[["fraction of the yearly income", 1, 12]],
      links=[MJI, PENS, CLP, ALLOW, CPP, INC, INC22, BCY, REL, "OAS-19-9A"]),
    R(PE, "22(1)", "definition", ACT,
      ("The pension equivalent, for a month in a payment quarter, is the full monthly pension payable for that "
       "month under section 7, not increased under subsection 7(5). Section 7 is outside the block: the pension "
       "equivalent is an input (pe) to the formulas."),
      [], "pension equivalent means, in respect of any month in a payment quarter, the amount of the full monthly pension payable for that month under section 7 that has not been increased under subsection 7(5)",
      links=[PQ]),
    R(RIS, "22(1)", "definition", ACT,
      ("The residual income of the survivor for a month in a current payment period is A - B, where A is the "
       "monthly income of the survivor in the current payment period, and " + ROUND_B.format(who="survivor", v="thrV4up")
       + " " + NO_FLOOR),
      ["A is the monthly income of the survivor in the current payment period",
       "B is four-thirds of the rounded pension equivalent times the survivor's special qualifying factor for the month, rounded up to the next higher multiple of four dollars where it is not one"],
      "residual income of the survivor for a month in a current payment period means the amount determined by the formula A - B where A is the monthly income of the survivor in the current payment period, and B is the product",
      formula=sub(var("mis"), var("thrV4up")),
      amounts=[["four-thirds multiplier in B", 4, 3], ["rounding multiple for B, in dollars", 4, 1]],
      links=[SURV, CPP, MIS, RPE, SQF]),
    R(RJI, "22(1)", "definition", ACT,
      ("The residual joint income of a pensioner and the pensioner's spouse or common-law partner for a month in "
       "a current payment period is A - B, where A is their monthly joint income in the current payment period "
       "and " + ROUND_B.format(who="spouse's or common-law partner", v="thrS4up") + " " + NO_FLOOR),
      ["A is the monthly joint income of the pensioner and the spouse or common-law partner in the current payment period",
       "B is four-thirds of the rounded pension equivalent times the spouse's or common-law partner's special qualifying factor for the month, rounded up to the next higher multiple of four dollars where it is not one"],
      "residual joint income of a pensioner and the pensioner’s spouse or common-law partner for a month in a current payment period means the amount determined by the formula A - B where A is the monthly joint income of the pensioner and the pensioner’s spouse or common-law partner in the current payment period, and B is the product",
      formula=sub(var("mji"), var("thrS4up")),
      amounts=[["four-thirds multiplier in B", 4, 3], ["rounding multiple for B, in dollars", 4, 1]],
      links=[PENS, CLP, CPP, MJI, MJISP, RPE, SQF]),
    R(RPE, "22(1)", "definition", ACT,
      ("The rounded pension equivalent is the pension equivalent rounded up to the next higher multiple of three "
       "dollars when it is not a multiple of three dollars. Rounding is not expressible in Expr; carried in prose."),
      [], "rounded pension equivalent means the pension equivalent rounded to the next higher multiple of three dollars when the pension equivalent is not a multiple of three dollars",
      amounts=[["rounding multiple, in dollars", 3, 1]],
      links=[PE]),
    R(RSE, "22(1)", "definition", ACT,
      ("The rounded supplement equivalent is the supplement equivalent rounded up to the next higher multiple of "
       "one dollar when it is not a multiple of one dollar. Rounding is carried in prose. No operative provision "
       "of Part III was found to use the term."),
      [], "rounded supplement equivalent means the supplement equivalent rounded to the next higher multiple of one dollar when the supplement equivalent is not a multiple of one dollar",
      amounts=[["rounding multiple, in dollars", 1, 1]],
      links=[SE]),
    R(SE, "22(1)", "definition", ACT,
      ("The supplement equivalent, for a month in a payment quarter, is the supplement that would be payable for "
       "that month under subsection 12(1), (1.1), (1.2), (2), (3) or (4) to a pensioner whose spouse or "
       "common-law partner is also a pensioner, where both have no income in the base calendar year and both "
       "receive a full pension. Section 12 is outside the block: the supplement equivalent is an input (se)."),
      [], "supplement equivalent means, in respect of any month in a payment quarter, the amount of the supplement that would be payable for that month under subsection 12(1), (1.1), (1.2), (2), (3) or (4), as the case may be, to a pensioner whose spouse or common-law partner is also a pensioner when both the pensioner and the spouse or common-law partner have no income in the base calendar year and both are in receipt of a full pension",
      links=[PQ, SUPP, PENS, CLP, INC, INC22, BCY]),
    R(SES, "22(1)", "definition", ACT,
      ("The supplement equivalent for the survivor, for a month in a payment quarter, is the amount determined "
       "under subsection 22(4.1), (4.2), (4.3) or (4.4). A definition by cross-reference."),
      [], "supplement equivalent for the survivor means, in respect of any month in a payment quarter, the amount determined under subsection (4.1), (4.2), (4.3) or (4.4), as the case may be",
      links=[PQ, SURV]),
]

# ------------------------------------------------------------ s. 22(2) to (7)

THR_NOTE = ("The threshold is four-thirds of the rounded pension equivalent times the {who}'s special qualifying "
            "factor, rounded up to the next higher multiple of four dollars; the rounding is not expressible in "
            "Expr, so the branch condition compares against that already-rounded product, and the formula takes "
            "the input {v} (the {inc} already rounded down to a multiple of {m} dollars).")
S22 = [
    R("OAS-22-2", "22(2)", "definition", ACT,
      ("Where, under Part III, an application has been made and approved or the requirement has been waived for "
       "the spouse or common-law partner of a pensioner for a month in a payment quarter, the supplement payable "
       "to the pensioner for that month, in place of the Part II amount, is [(A - B) x C] - D/4, where A is the "
       "supplement equivalent plus the full monthly pension for the month, B is the pensioner's monthly pension, "
       "C is the pensioner's special qualifying factor, and D is the residual joint income rounded down, where "
       "not a multiple of four dollars, to the next lower multiple of four dollars (input rjiR4down; the rounding "
       "is not expressible in Expr). The full monthly pension and the monthly pension are Part I quantities "
       "(inputs fmp and mp). " + NO_FLOOR + " Carried as a definition of the supplement amount, by the "
       "computation convention."),
      ["An application has been made and approved, or the requirement for an application has been waived, under Part III in respect of the spouse or common-law partner of the pensioner for the month",
       "D is the residual joint income for the month rounded down to the next lower multiple of four dollars where it is not one"],
      "the amount of the supplement that may be paid for that month to the pensioner, in lieu of the amount of the supplement provided under Part II for that month, is the amount determined by the formula [(A - B) × C] - D/4",
      [E("exception", "Part II supplement amount", "in lieu of the amount of the supplement provided under Part II for that month",
         "Replacement: displaces the Part II supplement amount; Part II is outside the block (oas-gis).")],
      formula=sub(mul(sub(add(var("se"), var("fmp")), var("mp")), var("sqfP")), rate("1/4", var("rjiR4down"))),
      amounts=[["fraction of D", 1, 4], ["rounding multiple for D, in dollars", 4, 1]],
      links=[SUPP, SE, PENS, CLP, SQF, RJI, PQ]),
    R("OAS-22-2.1", "22(2.1)", "prohibition", MIN,
      "No supplement under subsection 22(2) may be paid to an incarcerated person described in subsection 5(3) (not encoded) for any month for which no pension may be paid.",
      ["The pensioner is an incarcerated person described in subsection 5(3)", "No pension may be paid for the month"],
      "No supplement under subsection (2) may be paid to an incarcerated person described in subsection 5(3) for any month for which no pension may be paid.",
      [E("exception", "22(2)", "No supplement under subsection (2) may be paid",
         "Bars the 22(2) supplement for months for which no pension may be paid to an incarcerated person described in s. 5(3) (not encoded).")],
      links=[SUPP]),
    R("OAS-22-3-a", "22(3)(a)", "definition", ACT,
      ("The allowance under section 19 for a month in a payment quarter to the spouse or common-law partner of a "
       "pensioner, where there is no monthly joint income in the current payment period, is the pension "
       "equivalent times the spouse's or partner's special qualifying factor plus the supplement equivalent "
       "times that factor. Carried as a definition of the amount, by the computation convention."),
      ["There is no monthly joint income of the pensioner and the spouse or common-law partner in the current payment period"],
      "(a) where there is no monthly joint income of the pensioner and spouse or common-law partner in the current payment period, the total of",
      formula=add(mul(var("pe"), var("sqfS")), mul(var("se"), var("sqfS"))),
      links=[ALLOW, PQ, PENS, CLP, MJI, MJISP, CPP, PE, SE, SQF]),
    R("OAS-22-3-b", "22(3)(b)", "definition", ACT,
      ("Where the monthly joint income in the current payment period is equal to or less than the threshold, "
       "the allowance is (A x B) + C, where A is the supplement equivalent, B is the spouse's or common-law "
       "partner's special qualifying factor, and C is the greater of zero and (D x B) - 3/4 E, D being the "
       "pension equivalent and E the monthly joint income rounded down, where not a multiple of four dollars, to "
       "the next lower multiple of four dollars. " + THR_NOTE.format(
           who="spouse's or common-law partner", v="mjiR4down", inc="monthly joint income", m="four")),
      ["The monthly joint income in the current payment period is equal to or less than four-thirds of the rounded pension equivalent times the spouse's or common-law partner's special qualifying factor, rounded up to the next higher multiple of four dollars where it is not one",
       "E is the monthly joint income rounded down to the next lower multiple of four dollars where it is not one"],
      "the amount determined by the formula (A × B) + C where A is the supplement equivalent in respect of the month, B is the spouse’s or common-law partner’s special qualifying factor for the month, and C is the greater of zero and the amount determined by the formula (D × B) - 3/4 E",
      formula=add(mul(var("se"), var("sqfS")),
                  greater(lit(0), sub(mul(var("pe"), var("sqfS")), rate("3/4", var("mjiR4down"))))),
      amounts=[["fraction of E", 3, 4], ["four-thirds multiplier in the threshold", 4, 3],
               ["rounding multiple for the threshold and for E, in dollars", 4, 1]],
      links=[ALLOW, PQ, PENS, CLP, MJI, MJISP, CPP, PE, RPE, SE, SQF]),
    R("OAS-22-3-c", "22(3)(c)", "definition", ACT,
      ("Where the monthly joint income in the current payment period is more than the threshold, the allowance "
       "is (A x B) - C/4, where A is the supplement equivalent, B is the spouse's or common-law partner's special "
       "qualifying factor, and C is the residual joint income for the month rounded down, where not a multiple "
       "of four dollars, to the next lower multiple of four dollars. " + THR_NOTE.format(
           who="spouse's or common-law partner", v="rjiR4down", inc="residual joint income", m="four") + " " + NO_FLOOR),
      ["The monthly joint income in the current payment period is more than four-thirds of the rounded pension equivalent times the spouse's or common-law partner's special qualifying factor, rounded up to the next higher multiple of four dollars where it is not one",
       "C is the residual joint income rounded down to the next lower multiple of four dollars where it is not one"],
      "the amount determined by the formula (A × B) - C/4 where A is the supplement equivalent in respect of the month, B is the spouse’s or common-law partner’s special qualifying factor for the month, and C is the residual joint income of the pensioner and spouse or common-law partner for that month rounded, where that income is not a multiple of four dollars, to the next lower multiple of four dollars",
      formula=sub(mul(var("se"), var("sqfS")), rate("1/4", var("rjiR4down"))),
      amounts=[["fraction of C", 1, 4], ["four-thirds multiplier in the threshold", 4, 3],
               ["rounding multiple for the threshold and for C, in dollars", 4, 1]],
      links=[ALLOW, PQ, PENS, CLP, MJI, MJISP, CPP, RJI, RPE, SE, SQF]),
    R("OAS-22-4-a", "22(4)(a)", "definition", ACT,
      ("The allowance under section 21 for a month in a payment quarter to a survivor, where there is no monthly "
       "income of the survivor in the current payment period, is the pension equivalent times the survivor's "
       "special qualifying factor plus the supplement equivalent for the survivor times that factor. The text "
       "says 'the pension equivalent of the survivor'; the defined term is pension equivalent. Carried as a "
       "definition of the amount, by the computation convention."),
      ["There is no monthly income of the survivor in the current payment period"],
      "(a) where there is no monthly income of the survivor in the current payment period, the total of",
      formula=add(mul(var("pe"), var("sqfV")), mul(var("ses"), var("sqfV"))),
      links=[ALLOW, PQ, SURV, MIS, CPP, PE, SES, SQF]),
    R("OAS-22-4-b", "22(4)(b)", "definition", ACT,
      ("Where the monthly income of the survivor in the current payment period is equal to or less than the "
       "threshold, the allowance is (A x B) + C, where A is the supplement equivalent for the survivor, B is the "
       "survivor's special qualifying factor, and C is the greater of zero and (D x B) - 3/4 E, D being the "
       "pension equivalent and E the monthly income of the survivor rounded down, where not a multiple of four "
       "dollars, to the next lower multiple of four dollars. " + THR_NOTE.format(
           who="survivor", v="misR4down", inc="monthly income of the survivor", m="four")),
      ["The monthly income of the survivor in the current payment period is equal to or less than four-thirds of the rounded pension equivalent times the survivor's special qualifying factor, rounded up to the next higher multiple of four dollars where it is not one",
       "E is the monthly income of the survivor rounded down to the next lower multiple of four dollars where it is not one"],
      "the amount determined by the formula (A × B) + C where A is the supplement equivalent for the survivor in respect of the month, B is the survivor’s special qualifying factor for the month, and C is the greater of zero and the amount determined by the formula (D × B) - 3/4 E",
      formula=add(mul(var("ses"), var("sqfV")),
                  greater(lit(0), sub(mul(var("pe"), var("sqfV")), rate("3/4", var("misR4down"))))),
      amounts=[["fraction of E", 3, 4], ["four-thirds multiplier in the threshold", 4, 3],
               ["rounding multiple for the threshold and for E, in dollars", 4, 1]],
      links=[ALLOW, PQ, SURV, MIS, CPP, PE, RPE, SES, SQF]),
    R("OAS-22-4-c", "22(4)(c)", "definition", ACT,
      ("Where the monthly income of the survivor in the current payment period is more than the threshold, the "
       "allowance is (A x B) - C/2, where A is the supplement equivalent for the survivor, B is the survivor's "
       "special qualifying factor, and C is the residual income of the survivor for the month rounded down, "
       "where not a multiple of two dollars, to the next lower multiple of two dollars. " + THR_NOTE.format(
           who="survivor", v="risR2down", inc="residual income of the survivor", m="two") + " " + NO_FLOOR),
      ["The monthly income of the survivor in the current payment period is more than four-thirds of the rounded pension equivalent times the survivor's special qualifying factor, rounded up to the next higher multiple of four dollars where it is not one",
       "C is the residual income of the survivor rounded down to the next lower multiple of two dollars where it is not one"],
      "the amount determined by the formula (A × B) - C/2 where A is the supplement equivalent for the survivor in respect of the month, B is the survivor’s special qualifying factor for the month, and C is the residual income of the survivor in respect of the month rounded, where that residual income is not a multiple of two dollars, to the next lower multiple of two dollars",
      formula=sub(mul(var("ses"), var("sqfV")), rate("1/2", var("risR2down"))),
      amounts=[["fraction of C", 1, 2], ["four-thirds multiplier in the threshold", 4, 3],
               ["rounding multiple for the threshold, in dollars", 4, 1], ["rounding multiple for C, in dollars", 2, 1]],
      links=[ALLOW, PQ, SURV, MIS, CPP, RIS, RPE, SES, SQF]),
    R("OAS-22-4.1-a", "22(4.1)(a)", "definition", ACT,
      "The supplement equivalent for the survivor is $454.09 for any month in the payment quarter beginning April 1, 2005.",
      ["Months in the payment quarter commencing on April 1, 2005"],
      "(a) four hundred and fifty-four dollars and nine cents, for any month in the payment quarter commencing on April 1, 2005;",
      formula=lit("45409/100"), amounts=[["amount for the April 1, 2005 payment quarter, in dollars", 45409, 100]],
      links=[SES, PQ]),
    R("OAS-22-4.1-b", "22(4.1)(b)", "definition", ACT,
      "For any month in the payment quarter beginning January 1, 2006, the supplement equivalent for the survivor is the amount otherwise payable plus eighteen dollars.",
      ["Months in the payment quarter commencing on January 1, 2006"],
      "(b) the amount of the supplement equivalent for the survivor that would otherwise be payable plus eighteen dollars, for any month in the payment quarter commencing on January 1, 2006; and",
      formula=add(var("sesOther"), lit(18)), amounts=[["increase, in dollars", 18, 1]],
      links=[SES, PQ]),
    R("OAS-22-4.1-c", "22(4.1)(c)", "definition", ACT,
      "For any month in the payment quarter beginning January 1, 2007, the supplement equivalent for the survivor is the amount otherwise payable plus eighteen dollars.",
      ["Months in the payment quarter commencing on January 1, 2007"],
      "(c) the amount of the supplement equivalent for the survivor that would otherwise be payable plus eighteen dollars, for any month in the payment quarter commencing on January 1, 2007.",
      formula=add(var("sesOther"), lit(18)), amounts=[["increase, in dollars", 18, 1]],
      links=[SES, PQ]),
    R("OAS-22-4.2", "22(4.2)", "definition", ACT,
      ("Subject to paragraphs 22(4.1)(b) and (c), the supplement equivalent for the survivor for a month in a "
       "payment quarter beginning after June 30, 2005 is the amount for a month of the preceding three months "
       "times the ratio of the Consumer Price Index for the first adjustment quarter to that for the second "
       "adjustment quarter relating to the payment quarter. The ratio enters as the input cpiRatio; the index "
       "itself stays in prose."),
      ["Payment quarters commencing after June 30, 2005",
       "cpiRatio is the Consumer Price Index for the first adjustment quarter over the Consumer Price Index for the second adjustment quarter, both relating to the payment quarter"],
      "the amount of the supplement equivalent for the survivor for any month in a payment quarter commencing after June 30, 2005 is the amount obtained by multiplying",
      [E("subjectTo", "22(4.1)(b)", "Subject to paragraphs (4.1)(b) and (c)",
         "The two eighteen-dollar increases are added to the indexed amount."),
       E("subjectTo", "22(4.1)(c)", "Subject to paragraphs (4.1)(b) and (c)")],
      formula=mul(var("sesPrevQ"), var("cpiRatio")),
      links=[SES, PQ, CPI, FAQ, SAQ]),
    R("OAS-22-4.3", "22(4.3)", "definition", ACT,
      ("Despite subsection 22(4.2), the supplement equivalent for the survivor for a month in a payment quarter "
       "may not be less than the amount for a month of the preceding three months. Encoded as the greater of the "
       "indexed amount and the preceding amount: the reading of 'may not be less than' as a floor on the "
       "(4.2) product."),
      [], "the amount of the supplement equivalent for the survivor for any month in a payment quarter may not be less than the amount of the supplement equivalent for the survivor for any month in the three-month period immediately before that payment quarter",
      [E("notwithstanding", "22(4.2)", "Despite subsection (4.2)", "A floor on the indexation result.")],
      formula=greater(mul(var("sesPrevQ"), var("cpiRatio")), var("sesPrevQ")),
      links=[SES, PQ]),
    R("OAS-22-4.4", "22(4.4)", "definition", ACT,
      ("If, for a payment quarter, the Consumer Price Index for the first adjustment quarter is lower than for "
       "the second, no adjustment under subsection 22(4.2) is made for that quarter, nor for any later quarter "
       "until the index for a later first adjustment quarter is higher than the index for the second adjustment "
       "quarter of the quarter of the decline; that second adjustment quarter is then deemed to be the second "
       "adjustment quarter of the later quarter. Carried in prose."),
      ["The Consumer Price Index for the first adjustment quarter is lower than the Consumer Price Index for the second adjustment quarter"],
      "If, in relation to any payment quarter, the Consumer Price Index for the first adjustment quarter is lower than the Consumer Price Index for the second adjustment quarter",
      [E("exception", "22(4.2)", "no adjustment of the supplement equivalent for the survivor is to be made under subsection (4.2) in respect of that payment quarter",
         "Suspends the indexation after a fall in the index."),
       E("deeming", "the second adjustment quarter of the later payment quarter",
         "is deemed to be the second adjustment quarter that relates to that subsequent payment quarter",
         "The pre-decline index stays the comparison base until it is passed.")],
      links=[CPI, FAQ, SAQ, SES, PQ]),
    R("OAS-22-5", "22(5)", "permission", "the pensioner whose spouse's or common-law partner's allowance is suspended or terminated",
      ("Where the allowance payable to the spouse or common-law partner of a pensioner is suspended or "
       "terminated for a month, the pensioner may, despite subsection 22(2), be paid the Part II supplement for "
       "that month. Part II is outside the block."),
      ["The allowance payable to the spouse or common-law partner under Part III is suspended or terminated for the month"],
      "Where the allowance payable to the spouse or common-law partner of a pensioner under this Part is suspended or terminated for any month, the pensioner may, notwithstanding subsection (2), be paid, for that month, the amount of supplement provided under Part II.",
      [E("notwithstanding", "22(2)", "notwithstanding subsection (2)", "Reinstates the Part II supplement in place of the 22(2) amount.")],
      links=[ALLOW, CLP, PENS, SUPP]),
    R("OAS-22-6", "22(6)", "permission", "the pensioner whose couple's Part III amounts fall short of the Part II supplement",
      ("Where, by reason of the monthly joint income, the allowance to the spouse or common-law partner plus the "
       "supplement to the pensioner under Part III for a month is less than the Part II supplement, the pensioner "
       "may, despite subsection 22(2), be paid the Part II supplement minus the allowance, if any, payable to the "
       "spouse or partner for that month. The Part II supplement is an input (supPartII). The words 'if any' "
       "qualify the allowance, which may be nil (allowS is then zero); they are not a floor on the result, so the "
       "subtraction is encoded without a floor. The branch condition keeps the result positive whenever the Part "
       "III supplement is not negative."),
      ["By reason of the monthly joint income, the allowance payable to the spouse or common-law partner plus the Part III supplement payable to the pensioner for the month is less than the Part II supplement"],
      "the pensioner may, notwithstanding subsection (2), be paid, for that month, the amount of supplement provided under Part II minus the amount, if any, of allowance payable to that pensioner’s spouse or common-law partner for that month",
      [E("notwithstanding", "22(2)", "notwithstanding subsection (2)", "Replaces the 22(2) amount with the Part II amount net of the allowance.")],
      formula=sub(var("supPartII"), var("allowS")),
      links=[ALLOW, CLP, PENS, SUPP, MJI]),
    R("OAS-22-7", "22(7)", "definition", ACT,
      "For subsections 22(5) and (6), an application made and approved under Part III is deemed made and approved under Part II.",
      ["Applies for the purposes of subsections 22(5) and (6)"],
      "For the purposes of subsections (5) and (6), an application made and approved under this Part shall be deemed to have been made and approved under Part II.",
      [E("deeming", "application made and approved under Part II",
         "an application made and approved under this Part shall be deemed to have been made and approved under Part II",
         "Lets the Part II supplement be paid under 22(5) and (6) without a Part II application.")]),
]

# ------------------------------------------------------------ s. 22.1

C_NOTE = ("C before rounding is {frac} of the {who} for the base calendar year in excess of ${floor}; it is then "
          "rounded down, where not a multiple of four dollars, to the next lower multiple of four dollars. The "
          "formula carries the unrounded C; the rounding is not expressible in Expr and the payment rule takes the "
          "rounded C as the input cR4down. Base calendar year is defined in s. 22(1) for s. 22 and in s. 10 for "
          "Part II; s. 22.1 has no definition of its own, and the link records the reading that it uses the same "
          "meaning.")
TOPUP_NOTE = ("The printed A (${a}) is A for the July to September 2011 quarter only; after that quarter A is set "
              "by subsection 22.1(4){extra}. The formula does not compose that, so as encoded it "
              "gives the amount for the July to September 2011 quarter. C is the rounded amount (input cR4down) "
              "defined in the companion rule. ")
S22_1x = [
    R("OAS-22.1-1", "22.1(1)", "definition", ACT,
      ("The amount that may be added to the supplement payable under subsection 22(2) to a pensioner for a month "
       "in a payment quarter beginning after June 30, 2011 is A x B - C/4, where A is $35 and B is the "
       "pensioner's special qualifying factor. " + TOPUP_NOTE.format(a=35, extra="") + NO_FLOOR),
      ["Months in a payment quarter beginning after June 30, 2011",
       "The pensioner is a pensioner referred to in subsection 22(2)"],
      "The amount that may be added to the amount of the supplement that may be paid to a pensioner referred to in subsection 22(2) for any month in a payment quarter beginning after June 30, 2011 is the amount determined by the formula A × B – C/4 where A is $35; B is the pensioner’s special qualifying factor for the month; and",
      formula=sub(mul(lit(35), var("sqfP")), rate("1/4", var("cR4down"))),
      amounts=[["A, in dollars", 35, 1], ["fraction of C", 1, 4]],
      links=[SUPP, PENS, PQ, SQF, "OAS-22.1-1-C"]),
    R("OAS-22.1-1-C", "22.1(1)", "definition", ACT,
      C_NOTE.format(frac="1/24", who="aggregate of the incomes of the pensioner and the spouse or common-law partner", floor="4,000"),
      ["C is rounded down to the next lower multiple of four dollars where it is not one"],
      "C is 1/24 of the aggregate of the income of the pensioner and his or her spouse or common-law partner for the base calendar year in excess of $4,000 rounded, if it is not a multiple of four dollars, to the next lower multiple of four dollars",
      formula=rate("1/24", excess(add(var("incP"), var("incS")), lit(4000))),
      amounts=[["income floor, in dollars", 4000, 1], ["fraction of the excess", 1, 24], ["rounding multiple, in dollars", 4, 1]],
      links=[INC, PENS, CLP, BCY]),
    R("OAS-22.1-2", "22.1(2)", "definition", ACT,
      ("The amount that may be added to the allowance payable under subsection 22(3) to a spouse or common-law "
       "partner for a month in a payment quarter beginning after June 30, 2011 is A x B - C/4, where A is $35 and "
       "B is the spouse's or common-law partner's special qualifying factor. " + TOPUP_NOTE.format(a=35, extra="")
       + NO_FLOOR),
      ["Months in a payment quarter beginning after June 30, 2011",
       "The spouse or common-law partner is one referred to in subsection 22(3)"],
      "The amount that may be added to the amount of the allowance that may be paid to a spouse or common-law partner referred to in subsection 22(3) for any month in a payment quarter beginning after June 30, 2011 is the amount determined by the formula A × B – C/4 where A is $35; B is the special qualifying factor for the spouse or common-law partner for the month; and",
      formula=sub(mul(lit(35), var("sqfS")), rate("1/4", var("cR4down"))),
      amounts=[["A, in dollars", 35, 1], ["fraction of C", 1, 4]],
      links=[ALLOW, CLP, PQ, SQF, "OAS-22.1-2-C"]),
    R("OAS-22.1-2-C", "22.1(2)", "definition", ACT,
      C_NOTE.format(frac="1/24", who="aggregate of the incomes of the pensioner and the spouse or common-law partner", floor="4,000"),
      ["C is rounded down to the next lower multiple of four dollars where it is not one"],
      "C is 1/24 of the aggregate of the income of the pensioner and his or her spouse or common-law partner for the base calendar year in excess of $4,000 rounded, if it is not a multiple of four dollars, to the next lower multiple of four dollars",
      formula=rate("1/24", excess(add(var("incP"), var("incS")), lit(4000))),
      amounts=[["income floor, in dollars", 4000, 1], ["fraction of the excess", 1, 24], ["rounding multiple, in dollars", 4, 1]],
      links=[INC, PENS, CLP, BCY]),
    R("OAS-22.1-3", "22.1(3)", "definition", ACT,
      ("The amount that may be added to the allowance payable under subsection 22(4) to a survivor for a month "
       "in a payment quarter beginning after June 30, 2011 is A x B - C/4, where A is $50 and B is the "
       "survivor's special qualifying factor. " + TOPUP_NOTE.format(
           a=50, extra=" and, for the quarter beginning July 1, 2016, subsection 22.1(3.1)")
       + NO_FLOOR),
      ["Months in a payment quarter beginning after June 30, 2011",
       "The survivor is one referred to in subsection 22(4)"],
      "The amount that may be added to the amount of the allowance that may be paid to a survivor referred to in subsection 22(4) for any month in a payment quarter beginning after June 30, 2011 is the amount determined by the formula A × B – C/4 where A is $50; B is the survivor’s special qualifying factor for the month; and",
      formula=sub(mul(lit(50), var("sqfV")), rate("1/4", var("cR4down"))),
      amounts=[["A, in dollars", 50, 1], ["fraction of C", 1, 4]],
      links=[ALLOW, SURV, PQ, SQF, "OAS-22.1-3-C"]),
    R("OAS-22.1-3-C", "22.1(3)", "definition", ACT,
      C_NOTE.format(frac="1/12", who="survivor's income", floor="2,000"),
      ["C is rounded down to the next lower multiple of four dollars where it is not one"],
      "C is 1/12 of the survivor’s income for the base calendar year in excess of $2,000 rounded, if it is not a multiple of four dollars, to the next lower multiple of four dollars",
      formula=rate("1/12", excess(var("incV"), lit(2000))),
      amounts=[["income floor, in dollars", 2000, 1], ["fraction of the excess", 1, 12], ["rounding multiple, in dollars", 4, 1]],
      links=[INC, SURV, BCY]),
    R("OAS-22.1-3.1", "22.1(3.1)", "definition", ACT,
      ("For any month in the payment quarter beginning July 1, 2016, the A amount of subsection 22.1(3) is the "
       "amount otherwise determined for A plus $78.92." + " No override edge runs from this subsection to 22.1(3): the text carries no override words for one."),
      ["Months in the payment quarter beginning on July 1, 2016"],
      "The amount determined for A in subsection (3) for any month in the payment quarter beginning on July 1, 2016 is the amount that would otherwise have been determined for A in that subsection for any month in that payment quarter plus $78.92.",
      formula=add(var("aOther"), lit("7892/100")), amounts=[["increase, in dollars", 7892, 100]],
      links=[PQ, "OAS-22.1-3", "OAS-22.1-4"]),
    R("OAS-22.1-4", "22.1(4)", "definition", ACT,
      ("Subject to subsection 22.1(3.1), for months in a payment quarter beginning after September 30, 2011, A "
       "in subsections 22.1(1) to (3) is the A for a month of the preceding three months times the ratio of the "
       "Consumer Price Index for the first adjustment quarter to that for the second adjustment quarter relating "
       "to the payment quarter. The ratio enters as the input cpiRatio; the index itself stays in prose. Its only "
       "override words are 'Subject to subsection (3.1)'." + " No override edge runs from this subsection to 22.1(1), (2) or (3): the text carries no override words for one."),
      ["Payment quarters beginning after September 30, 2011",
       "cpiRatio is the Consumer Price Index for the first adjustment quarter over the Consumer Price Index for the second adjustment quarter, both relating to the payment quarter"],
      "for the purpose of calculating the amount payable under any of subsections (1) to (3) for any month in a payment quarter beginning after September 30, 2011, the amount to be determined for A in that subsection is the amount obtained by multiplying",
      [E("subjectTo", "22.1(3.1)", "Subject to subsection (3.1)", "The July 2016 increase to the survivor's A is added on top of indexation.")],
      formula=mul(var("aPrevQ"), var("cpiRatio")),
      links=[PQ, CPI, FAQ, SAQ, "OAS-22.1-1", "OAS-22.1-2", "OAS-22.1-3"]),
    R("OAS-22.1-5", "22.1(5)", "definition", ACT,
      ("Despite subsection 22.1(4), A for a month in a payment quarter may not be less than A for a month of the "
       "preceding three months. Encoded as the greater of the indexed amount and the preceding amount."),
      [], "the amount determined for A for any month in a payment quarter shall not be less than the amount determined for A for any month in the three-month period immediately before that payment quarter",
      [E("notwithstanding", "22.1(4)", "Despite subsection (4)", "A floor on the indexation result.")],
      formula=greater(mul(var("aPrevQ"), var("cpiRatio")), var("aPrevQ")),
      links=[PQ, "OAS-22.1-1", "OAS-22.1-2", "OAS-22.1-3"]),
    R("OAS-22.1-6", "22.1(6)", "definition", ACT,
      ("If, for a payment quarter, the Consumer Price Index for the first adjustment quarter is lower than for "
       "the second, no adjustment to A under subsection 22.1(4) is made for that quarter, nor for any later "
       "quarter until the index for a later first adjustment quarter is higher than the index for the second "
       "adjustment quarter of the quarter of the decline; that second adjustment quarter is then deemed to be the "
       "second adjustment quarter of the later quarter. Carried in prose."),
      ["The Consumer Price Index for the first adjustment quarter is lower than the Consumer Price Index for the second adjustment quarter"],
      "If, in relation to any payment quarter, the Consumer Price Index for the first adjustment quarter is lower than the Consumer Price Index for the second adjustment quarter",
      [E("exception", "22.1(4)", "no adjustment to the amount determined for A shall be made under subsection (4) in respect of that payment quarter",
         "Suspends the indexation after a fall in the index."),
       E("deeming", "the second adjustment quarter of the later payment quarter",
         "is deemed to be the second adjustment quarter that relates to that subsequent payment quarter",
         "The pre-decline index stays the comparison base until it is passed.")],
      links=[CPI, FAQ, SAQ, PQ]),
]

# ------------------------------------------------------------ ss. 23 to 26

S23_26 = [
    R("OAS-23-1", "23(1)", "duty", MIN,
      ("Payment of an allowance under Part III must begin in the first month after the application is approved; "
       "where approval comes after the last day of the month of receipt, the approval may be effective as of an "
       "earlier date, not before the day of receipt, as prescribed by regulation (not encoded)."),
      ["Where the application is approved after the last day of the month in which it was received, the approval may be effective as of an earlier date prescribed by regulation, not before the day the application was received"],
      "Payment of an allowance to any person under this Part shall commence in the first month after the application therefor has been approved",
      links=[ALLOW]),
    R("OAS-23-1.1", "23(1.1)", "prohibition", MIN,
      "Where the application requirement has been waived, payment of the allowance must not begin more than eleven months before the month of the waiver.",
      ["The requirement for an application has been waived under Part III"],
      "Where the requirement for an application for payment of an allowance has been waived under this Part, the payment of the allowance shall not commence more than eleven months before the month in which the requirement for an application is waived.",
      amounts=[["maximum retroactivity, in months", 11, 1]],
      links=[ALLOW]),
    R("OAS-23-2", "23(2)", "permission", MIN,
      ("Despite subsection 23(1), where the applicant attained sixty years of age before the day the application "
       "was received, the approval may be effective as of an earlier day prescribed by regulation, not before the "
       "later of one year before the day of receipt and the day the person attained sixty."),
      ["The person attained the age of sixty years before the day the application was received",
       "Not before the later of (a) one year before the day the application was received and (b) the day the person attained sixty years of age"],
      "the approval of the application may be effective as of such earlier day, not before the later of (a) a day one year before the day on which the application was received, and (b) the day on which the person attained the age of sixty years, as may be prescribed by regulation",
      [E("notwithstanding", "23(1)", "Notwithstanding subsection (1)", "Permits an earlier effective date than 23(1).")],
      amounts=[["age, in years", 60, 1], ["maximum retroactivity, in years", 1, 1]],
      links=[ALLOW]),
    R("OAS-23-3", "23(3)", "duty", MIN,
      ("Despite subsections 23(1) and (1.1), if the application of a person described in paragraph 19(6)(f) or "
       "21(9)(d) is approved while the person is incarcerated, payment must begin for the month of release, but "
       "only if the person has notified the Minister in writing and continues to be eligible."),
      ["The applicant is a person described in paragraph 19(6)(f) or 21(9)(d)",
       "The application is approved while the person is incarcerated",
       "(a) The person has notified the Minister in writing before or after their release",
       "(b) The person continues to be eligible for an allowance"],
      "payment of their allowance shall commence in respect of the month in which they are released but only if they (a) have notified the Minister in writing before or after their release; and (b) continue to be eligible for an allowance",
      [E("notwithstanding", "23(1)", "Despite subsections (1) and (1.1)",
         "Commencement for incarcerated applicants is the month of release."),
       E("notwithstanding", "23(1.1)", "Despite subsections (1) and (1.1)")],
      links=[ALLOW, REL]),
    R("OAS-24-1A", "24(1)", "duty", MIN,
      ("Without delay after receiving an application under subsection 19(4) or 21(4), or after waiving the "
       "requirement under subsection 19(4.1) or 21(5.1), the Minister must consider whether the applicant is "
       "entitled to be paid an allowance. Only the body s. 24 is encoded; a second s. 24 in the not-in-force "
       "amendments is a gap."),
      ["An application has been received under subsection 19(4) or 21(4), or the requirement has been waived under subsection 19(4.1) or 21(5.1)"],
      "The Minister shall, without delay after receiving an application for an allowance under subsection 19(4) or 21(4) or after waiving the requirement for an application for an allowance under subsection 19(4.1) or 21(5.1), as the case may be, consider whether the applicant is entitled to be paid an allowance",
      links=[ALLOW, APPL]),
    R("OAS-24-1B", "24(1)", "power", MIN,
      "The Minister may approve payment of an allowance and fix the amount of benefits that may be paid, or may determine that no allowance may be paid.",
      [], "may approve payment of an allowance and fix the amount of benefits that may be paid, or may determine that no allowance may be paid",
      links=[ALLOW]),
    R("OAS-24-2", "24(2)", "duty", MIN,
      ("Where an applicant requests the particulars of the basis on which the amount was fixed, or the Minister "
       "determines that no allowance may be paid, the Minister must forthwith notify the applicants or applicant "
       "in writing of the basis, or of the decision and the reasons for it."),
      ["The applicant requests particulars of the basis on which the amount was fixed, or the Minister determines that no allowance may be paid"],
      "the Minister shall forthwith in writing notify the applicants or applicant of the basis on which that amount was fixed or of the decision that no allowance may be paid in respect of the application and the Minister’s reasons therefor, as the case may be",
      links=[ALLOW, APPL]),
    R("OAS-25", "25", "duty", MIN,
      ("Payment of an allowance for any month must be made in arrears at the end of the month; where payment for "
       "a payment period is approved after the end of the first month for which it may be paid, payments for the "
       "month of approval and earlier months may be made at the end of that month or of the next month."),
      ["Carve-out: where payment is approved after the end of the first month for which it may be made, payments for the month of approval and earlier months may be made at the end of that month or of the following month"],
      "Payment of an allowance for any month shall be made in arrears at the end of the month, except that where payment of an allowance in respect of any payment period is approved after the end of the month for which the first payment of the allowance may be made, payments thereof for the month in which payment of the allowance is approved and for months preceding that month may be made at the end of that month or at the end of the month next following that month.",
      links=[ALLOW, PP]),
    R("OAS-26-1", "26(1)", "applicationGate", ACT,
      ("Sections 6, 14, 15 and 18 apply, with the modifications the circumstances require, to an allowance under "
       "Part III and to any application, or waiver of the requirement for an application, for an allowance. "
       "Carried as a gate importing Part I and Part II provisions, which are outside the block."),
      [], "Sections 6, 14, 15 and 18 apply, with such modifications as the circumstances require, in respect of an allowance under this Part and in respect of any application or any waiver of the requirement for an application for an allowance.",
      [E("subjectTo", "sections 6, 14, 15 and 18", "Sections 6, 14, 15 and 18 apply, with such modifications as the circumstances require",
         "Gate edge: imports Part I and Part II provisions into Part III; targets outside the block.")],
      links=[ALLOW]),
    R("OAS-26-1.1", "26(1.1)", "power", MIN,
      ("For greater certainty, the Minister may waive the requirements of subsections 14(1) and 15(1) and (2) for "
       "an application for an allowance if the information has already been submitted or filed for a Part II "
       "supplement application. Those subsections are outside the block."),
      ["The information required under subsections 14(1) and 15(1) and (2) has already been submitted to or filed with the Minister for an application for a supplement under Part II"],
      "the Minister may waive the requirements of subsections 14(1) and 15(1) and (2) in respect of an application for an allowance under this Part if the information required under those subsections has already been submitted to or filed with the Minister in respect of an application for a supplement under Part II",
      [E("forGreaterCertainty", "subsections 14(1) and 15(1) and (2)",
         "For greater certainty, the Minister may waive the requirements of subsections 14(1) and 15(1) and (2)",
         "Clarifies the reach of the requirements imported by 26(1); the targets are outside the block.")],
      links=[ALLOW, SUPP]),
    R("OAS-26-2", "26(2)", "applicationGate", ACT,
      ("Subsection 11(2) and sections 16 to 18 apply, with the modifications the circumstances require, to the "
       "supplement payable to the pensioner under subsection 22(2). Carried as a gate importing Part II "
       "provisions, which are outside the block."),
      [], "The provisions of subsection 11(2) and sections 16 to 18 apply, with such modifications as the circumstances require, in respect of the supplement payable to the pensioner pursuant to subsection 22(2).",
      [E("subjectTo", "subsection 11(2) and sections 16 to 18", "The provisions of subsection 11(2) and sections 16 to 18 apply, with such modifications as the circumstances require",
         "Gate edge: imports Part II provisions for the supplement payable under 22(2); targets outside the block.")],
      links=[SUPP, PENS]),
]

DATA = S2 + S19 + S20 + S21 + S21_1 + S22_1 + S22 + S22_1x + S23_26

KINDS = {"duty", "prohibition", "permission", "power", "definition",
         "penalty", "exemption", "applicationGate", "saving"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty",
          "exception", "deeming"}

# Edge-existence combination theorems (rule id, target, kind).
COMBOS = [
    ("OAS-21.1-1", "21(1)", "notwithstanding"),
    ("OAS-19-4", "19(4.1)", "subjectTo"),
    ("OAS-19-6.1", "19(6)(b)", "exception"),
    ("OAS-21-9.1", "21(9)(c)", "exception"),
    ("OAS-21-7", "23(2)", "notwithstanding"),
    ("OAS-22-4.3", "22(4.2)", "notwithstanding"),
    ("OAS-22.1-5", "22.1(4)", "notwithstanding"),
    ("OAS-22-6", "22(2)", "notwithstanding"),
    ("OAS-19-8", "22(1)", "exception"),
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





# Gaps and notes of record for this block (also in the scratchpad
# closure-and-goldens.md). Not rendered; kept with the data so the
# record travels with the tool.
GAPS = [
    "Terms used but not encoded as rules: benefit, application, pension and Minister (s. 2 terms the Part III "
    "rules use; their definitions point at other Parts or are formal, and are left to a later block).",
    "Spouse and former common-law partner: used, not defined in the Act as it stands.",
    "Not in force, excluded: ss. 26.01, 26.02 and the second s. 24.",
    "Outside the slice, carried as inputs or prose: the Income Tax Act computation of income, the Part II "
    "supplement, the Consumer Price Index, the regulations, s. 5(3), the Prisons and Reformatories Act and the "
    "Department of Employment and Social Development Act.",
]
NOTES = [
    "Base calendar year in s. 22.1 is read in the s. 10 sense: s. 22(1) defines it only for the purposes of s. 22.",
    "Sections 19(4), 19(6) and 19(7) name only the spouse or common-law partner, never the former common-law "
    "partner (recorded once here; the rules follow the text).",
    "The 22.1 boundary points and golden cases test only the July to September 2011 A (the printed $35/$35/$50); "
    "A after that quarter is set by 22.1(3.1) and (4) and is not composed into the formulas.",
    "Kinds tension: docs/rule-shape.md says applicationGate and saving 'do not exist yet', but the core, error "
    "pattern 13 and the CWB and GST blocks use them; this block uses them and does not change the kinds.",
    "Rejected in the fix cycle: replacement edges from 22.1(3.1) and 22.1(4) to 22.1(1) to (3); the text has no "
    "override words for them, so none is invented. Recorded in the rule statements.",
    # French divergences, one line each, from the second reading's frNote fields.
    "FR OAS-2-APPL: 'demandeur' is a person whose application is deemed received, EN one deemed to have applied; same effect.",
    "FR OAS-2-CLP: 'depuis au moins un an' has no word for 'continuous'; read as uninterrupted, no change.",
    "FR OAS-2-FAQ: omits 'in a payment period'; no change.",
    "FR OAS-2-SAQ: omits 'in a payment period'; no change.",
    "FR OAS-2-PQ: omits 'in a payment period'; no change.",
    "FR OAS-2-REL: 'libération' omits 'from custody' and the incarceration words; no change.",
    "FR OAS-22-1-INC: matters. FR term is 'revenu de l'année civile' while the FR monthly-income definitions use "
    "plain 'revenu'; in FR the pre-July-1999 meaning does not attach by its term to the 22(1) formulas.",
    "FR OAS-22-1-MJI-SP: edge cases. EN (a) excludes 'the month of release' (s. 2 term), FR the last month of "
    "incarceration whatever ends it; the OAS-2-REL link rests on the EN only.",
    "FR OAS-22-1-RIS: rounding wording lacks 'where that product is not a multiple of four dollars'; same result.",
    "FR OAS-22-1-RJI: same rounding wording difference; same result.",
    "FR OAS-22-1-SE: does not repeat that the spouse is also a pensioner but requires both to get the full pension; same.",
    "FR OAS-19-1: matters. Para. (c) drops EN's end point 'prior to the day on which their application is "
    "approved' for the ten-year residence (FR s. 21(1)(b) keeps it).",
    "FR OAS-19-1.2: deems expressly ('est réputé'), supporting the deeming edge; no change.",
    "FR OAS-19-4.1: names who is excused; EN waives 'the requirement'; no change.",
    "FR OAS-19-4.2: omits 'in writing'; the writing requirement exists only in EN.",
    "FR OAS-19-4.3A: has no 'notwithstanding' words; the edge rests on the EN words only.",
    "FR OAS-19-4.3B: omits 'in writing'; the writing requirement exists only in EN.",
    "FR OAS-19-6 chapeau (rules 19-6-a to 19-6-f): matters. 'L'allocation prévue au présent article n'est pas "
    "versée' lacks EN's 'to the spouse or common-law partner of a pensioner': read literally, FR reaches former "
    "common-law partners too.",
    "FR OAS-19-6.1: applies to 'un demandeur' (an applicant), EN to a spouse or common-law partner; FR class wider on its face.",
    "FR OAS-19-9A: does not deem (the direction 'continue de s'appliquer'); same effect, deeming edge rests on EN.",
    "FR OAS-20: frames resumption as a restriction (resumes only after compliance), EN as a permission.",
    "FR OAS-21-3: 'gouverneur général en conseil' for 'Governor in Council'; no change.",
    "FR OAS-21-5.2: omits 'in writing'; the writing requirement exists only in EN.",
    "FR OAS-21-5.3B: omits 'in writing'; the writing requirement exists only in EN.",
    "FR OAS-21-6: feminine 'la demanderesse'; Interpretation Act s. 33, no change.",
    "FR OAS-21.1-1: 'n'y a pas droit' (not entitled) where EN says 'is not payable'; matters for 21.1(2).",
    "FR OAS-21.1-2A: 'dans le délai prescrit' may read as prescribed by regulation; no change to the encoding.",
    "FR OAS-21.1-4A: the debt bears on the amounts paid; EN hangs it on 'allowance'; same effect.",
    "FR OAS-22-2: drops the EN qualifier 'in respect of the spouse or common-law partner of a pensioner'.",
    "FR OAS-22-4.3: an exception ('ne s'applique pas') where EN says 'Despite subsection (4.2)'; same result, edge kind differs.",
    "FR OAS-22.1-5: an exception where EN says 'Despite subsection (4)'; same result.",
    "FR OAS-23-2: opens 'Toutefois', no 'malgré le paragraphe (1)'; the notwithstanding words exist only in EN.",
    "FR OAS-23-3: fixes the notice's content (the release) and pays 'au cours du mois' of release; EN pays in respect of that month.",
    "FR OAS-24-2: has neither 'forthwith' nor 'in writing'; the duty is narrower in FR.",
]


EVALUATOR = r'''
/-- Whole dollars as an amount, for the golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- s. 2 income, para. (b.1): the deduction from the combined amount. -/
def incB1 (empRed seRed : Amount) : Amount :=
  evalExpr [("empRed", empRed), ("seRed", seRed)] (ruleFormula rule_OAS_2_INC_B1)

/-- s. 22(1) monthly joint income, from the encoded rule's own formula. -/
def mji (incP incS : Amount) : Amount :=
  evalExpr [("incP", incP), ("incS", incS)] (ruleFormula rule_OAS_22_1_MJI)

/-- s. 22(1) monthly income of a survivor. -/
def mis (incV : Amount) : Amount :=
  evalExpr [("incV", incV)] (ruleFormula rule_OAS_22_1_MIS)

/-- s. 22(1) residual joint income; thrS4up is the already-rounded B. -/
def rji (mji thrS4up : Amount) : Amount :=
  evalExpr [("mji", mji), ("thrS4up", thrS4up)] (ruleFormula rule_OAS_22_1_RJI)

/-- s. 22(1) residual income of the survivor; thrV4up is the already-rounded B. -/
def ris (mis thrV4up : Amount) : Amount :=
  evalExpr [("mis", mis), ("thrV4up", thrV4up)] (ruleFormula rule_OAS_22_1_RIS)

/-- s. 22(3)(a): no monthly joint income. -/
def allow3a (pe se sqfS : Amount) : Amount :=
  evalExpr [("pe", pe), ("se", se), ("sqfS", sqfS)] (ruleFormula rule_OAS_22_3_a)

/-- s. 22(3)(b): MJI at or under the threshold; mjiR4down is E. -/
def allow3b (se sqfS pe mjiR4down : Amount) : Amount :=
  evalExpr [("se", se), ("sqfS", sqfS), ("pe", pe), ("mjiR4down", mjiR4down)]
    (ruleFormula rule_OAS_22_3_b)

/-- s. 22(3)(c): MJI above the threshold; rjiR4down is C. -/
def allow3c (se sqfS rjiR4down : Amount) : Amount :=
  evalExpr [("se", se), ("sqfS", sqfS), ("rjiR4down", rjiR4down)] (ruleFormula rule_OAS_22_3_c)

/-- s. 22(4)(a): no monthly income of the survivor. -/
def allow4a (pe ses sqfV : Amount) : Amount :=
  evalExpr [("pe", pe), ("ses", ses), ("sqfV", sqfV)] (ruleFormula rule_OAS_22_4_a)

/-- s. 22(4)(b): MIS at or under the threshold; misR4down is E. -/
def allow4b (ses sqfV pe misR4down : Amount) : Amount :=
  evalExpr [("ses", ses), ("sqfV", sqfV), ("pe", pe), ("misR4down", misR4down)]
    (ruleFormula rule_OAS_22_4_b)

/-- s. 22(4)(c): MIS above the threshold; risR2down is C. -/
def allow4c (ses sqfV risR2down : Amount) : Amount :=
  evalExpr [("ses", ses), ("sqfV", sqfV), ("risR2down", risR2down)] (ruleFormula rule_OAS_22_4_c)

/-- s. 22(2): the pensioner's supplement where the spouse's allowance applies. -/
def sup22_2 (se fmp mp sqfP rjiR4down : Amount) : Amount :=
  evalExpr [("se", se), ("fmp", fmp), ("mp", mp), ("sqfP", sqfP), ("rjiR4down", rjiR4down)]
    (ruleFormula rule_OAS_22_2)

/-- s. 22(6): the Part II supplement net of the allowance. -/
def reinstate6 (supPartII allowS : Amount) : Amount :=
  evalExpr [("supPartII", supPartII), ("allowS", allowS)] (ruleFormula rule_OAS_22_6)

/-- s. 22(4.3): no decrease of the supplement equivalent for the survivor. -/
def sesFloor (sesPrevQ cpiRatio : Amount) : Amount :=
  evalExpr [("sesPrevQ", sesPrevQ), ("cpiRatio", cpiRatio)] (ruleFormula rule_OAS_22_4_3)

/-- s. 22.1(1) top-up to the pensioner's supplement; cR4down is the rounded C. -/
def topUp1 (sqfP cR4down : Amount) : Amount :=
  evalExpr [("sqfP", sqfP), ("cR4down", cR4down)] (ruleFormula rule_OAS_22_1_1)

/-- s. 22.1(1) C before rounding. -/
def topUp1C (incP incS : Amount) : Amount :=
  evalExpr [("incP", incP), ("incS", incS)] (ruleFormula rule_OAS_22_1_1_C)

/-- s. 22.1(3) top-up to the survivor's allowance; cR4down is the rounded C. -/
def topUp3 (sqfV cR4down : Amount) : Amount :=
  evalExpr [("sqfV", sqfV), ("cR4down", cR4down)] (ruleFormula rule_OAS_22_1_3)

/-- s. 22.1(3) C before rounding. -/
def topUp3C (incV : Amount) : Amount :=
  evalExpr [("incV", incV)] (ruleFormula rule_OAS_22_1_3_C)
'''

# Fact patterns computed by hand before drafting (scratchpad
# closure-and-goldens.md): PE 700, RPE 702, SE 500, SES 800,
# threshold 936 at SQF 1. Rounded inputs are rounded by hand.
GOLDEN = [
    ("golden_fp1_22_3_b",
     "amountEq (allow3b (d 500) (d 1) (d 700) (d 748)) (d 639) = true"),
    ("golden_fp2_22_3_c",
     "amountEq (allow3c (d 500) (d 1) (d 564)) (d 359) = true"),
    ("golden_fp3_22_4_c",
     "amountEq (allow4c (d 800) (d 1) (d 314)) (d 643) = true"),
    ("golden_fp4_22_4_a_partial_factor",
     "amountEq (allow4a (d 700) (d 800) ⟨7, 10⟩) (d 1050) = true"),
    ("golden_fp5_22_1_3_C",
     "amountEq (topUp3C (d 3800)) (d 150) = true"),
    ("golden_fp5_22_1_3",
     "amountEq (topUp3 (d 1) (d 148)) (d 13) = true"),
    ("golden_fp6_22_1_1_C",
     "amountEq (topUp1C (d 4000) (d 2000)) ⟨250, 3⟩ = true"),
    ("golden_fp6_22_1_1",
     "amountEq (topUp1 (d 1) (d 80)) (d 15) = true"),
    ("golden_fp7_22_2",
     "amountEq (sup22_2 (d 500) (d 700) (d 700) (d 1) (d 564)) (d 359) = true"),
    ("golden_fp8_22_6",
     "amountEq (reinstate6 (d 600) (d 359)) (d 241) = true"),
    # s. 2 income (b.1): employment 12,000, self-employment loss 1,000 (not
    # greater than zero, so left out): combined 12,000; deduction 5,000 +
    # min(5,000, 7,000 / 2) = 8,500.
    ("golden_inc_b1",
     "amountEq (incB1 (d 12000) (d (-1000))) (d 8500) = true"),
    ("golden_mji",
     "amountEq (mji (d 6000) (d 3000)) (d 750) = true"),
    ("golden_mis",
     "amountEq (mis (d 15000)) (d 1250) = true"),
    ("golden_rji",
     "amountEq (rji (d 1500) (d 936)) (d 564) = true"),
    ("golden_ris",
     "amountEq (ris (d 1250) (d 936)) (d 314) = true"),
]

INTERACTIONS = [
    # Branches (b) and (c) of 22(3) meet at the threshold (936 at SQF 1).
    ("combo_22_3_b_c_meet_at_threshold",
     "amountEq (allow3b (d 500) (d 1) (d 700) (d 936)) (allow3c (d 500) (d 1) (rji (d 936) (d 936))) = true"),
    ("combo_22_4_b_c_meet_at_threshold",
     "amountEq (allow4b (d 800) (d 1) (d 700) (d 936)) (allow4c (d 800) (d 1) (ris (d 936) (d 936))) = true"),
    # Branch (a) is branch (b) at zero income.
    ("combo_22_3_a_equals_b_at_zero_income",
     "amountEq (allow3a (d 700) (d 500) (d 1)) (allow3b (d 500) (d 1) (d 700) (d 0)) = true"),
    # The 22.1(3) top-up reaches zero where A x B = C/4: C = 200 at income 4,400.
    ("combo_22_1_3_zero_at_4400",
     "(amountEq (topUp3C (d 4400)) (d 200) && amountEq (topUp3 (d 1) (d 200)) (d 0)) = true"),
    # As printed, with no floor, the 22.1(3) formula goes negative above that point.
    ("combo_22_1_3_negative_as_printed",
     "(amountLe (topUp3 (d 1) (d 204)) (d 0) && !amountEq (topUp3 (d 1) (d 204)) (d 0)) = true"),
    # 22(4.3): a falling index leaves the supplement equivalent for the survivor unchanged.
    ("combo_22_4_3_no_decrease",
     "amountEq (sesFloor (d 800) ⟨99, 100⟩) (d 800) = true"),
]


def rule_name(rid):
    return "rule_" + rid.replace("-", "_").replace(".", "_")


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_oas-allowance.py from its "
                 "encoded rule data. Do not edit by hand.")
    lines.append("-- Old Age Security Act (O-9): rules block oas-allowance, "
                 "the Allowance")
    lines.append("-- (Part III, ss. 19 to 26, and the s. 2 and s. 22(1) "
                 "definitions it uses).")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("namespace CaLaw.Rules.OasAllowance")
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
        name = rule_name(r["id"])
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
    lines.append("end CaLaw.Rules.OasAllowance")
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return len(lines)


def main():
    cache = json.load(open(CACHE))
    acts = {inst["chapter"]: inst for inst in cache["en-acts"]}
    inst = acts[CHAPTER]
    labels = [s["label"] for s in inst["sections"] if s["ctx"] == "body"]
    texts = section_texts(os.path.join(XML_DIR, inst["file"]))
    rules = DATA
    failures = []
    ids = [r["id"] for r in rules]
    if len(ids) != len(set(ids)):
        failures.append("duplicate rule ids")
    names = [rule_name(i) for i in ids]
    if len(names) != len(set(names)):
        failures.append("two rule ids render to the same Lean name")
    definition_ids = [r["id"] for r in rules if r["kind"] == "definition"]
    provisions = {r["provision"] for r in rules}
    for r in rules:
        if r["kind"] not in KINDS:
            failures.append(f"{r['id']}: bad kind {r['kind']}")
        if r["section"] not in labels:  # structural layer
            failures.append(
                f"{r['id']}: section {r['section']} not in the "
                f"structural layer for {CHAPTER}")
        if not (r["provision"] == r["section"]
                or r["provision"].startswith(r["section"] + "(")):
            failures.append(f"{r['id']}: provision does not match section")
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
            # deeming edges aim at a subject matter, never encoded
            o["targetEncoded"] = (o["kind"] != "deeming"
                                  and o["target"] in provisions)
        for link in r["defLinks"]:
            if link not in definition_ids:
                failures.append(
                    f"{r['id']}: defLink {link} is not an encoded "
                    f"definition rule")
            if link == r["id"]:
                failures.append(f"{r['id']}: links itself")
        if len(set(r["defLinks"])) != len(r["defLinks"]):
            failures.append(f"{r['id']}: duplicate defLinks")
        if r["formula"] is not None:
            check_expr(r["formula"], r["id"], failures)
        for a in r["amounts"]:
            if len(a) != 3 or not isinstance(a[1], int) \
                    or not isinstance(a[2], int) or a[2] <= 0:
                failures.append(f"{r['id']}: bad amounts entry {a!r}")
    path = os.path.join(ROOT, "CaLaw", "Rules", "OasAllowance.lean")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    render(rules, labels, definition_ids, path)
    with open(os.path.join(ROOT, "results", "oas-allowance-rules.json"),
              "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=1, ensure_ascii=False)
    edges = [o for r in rules for o in r["overrides"]]
    enc = sum(1 for o in edges if o["targetEncoded"])
    print(f"{CHAPTER} Allowance block: {len(rules)} rules, "
          f"{len(edges)} override edges ({enc} encoded, "
          f"{len(edges) - enc} not), "
          f"{sum(len(r['defLinks']) for r in rules)} definition links, "
          f"{sum(1 for r in rules if r['formula'] is not None)} formula "
          f"rules, rendered OasAllowance.lean")
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words, section, defLink and formula "
          "checks pass")


if __name__ == "__main__":
    main()
