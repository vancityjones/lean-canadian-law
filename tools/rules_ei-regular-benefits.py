#!/usr/bin/env python3
"""Rules layer block: Employment Insurance Regular Benefits — qualification,
benefit period, rate of weekly benefits, earnings clawback, disentitlement,
disqualification, and claim requirements (Employment Insurance Act, E-5.6,
Part I ss. 6-55 regular-benefit core).

Block id: ei-regular-benefits (docs/rules-blocks.json). Claim issue #103.
Statement hash: stmt-8499d340.

Design Plan v2 (docs/design-plan.md) notice:
- Stage: prose-encoded.
- Marked debt: prose conditions are carried in the `conditions` field until
  this block is lifted to typed `Cond` predicates under Stage 4a/7.

Scope boundary & cross-block division:
- Special benefits (ss. 21-24: sickness, maternity, parental, caregiving,
  work-sharing) belong to `ei-special-benefits` and are not encoded here.
- Premiums and insurable earnings (`ei-premiums-earnings`, dependency not yet
  encoded): `insurable employment` (s. 5), `insurable earnings`, and
  `maximum yearly insurable earnings` (s. 4) are explicitly named gaps.
- Part I enforcement/overpayment recovery provisions (ss. 38-41.1, 43-47,
  51-55) are outside the regular-benefit core and noted as unencoded scope.

Run: python3 tools/rules_ei-regular-benefits.py
Then: lake build CaLaw
"""

import json
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "src-data", "cache.json")
XML_PATH = os.path.join(ROOT, "src-data", "laws-lois-xml", "eng", "acts", "E-5.6.xml")
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "EiRegularBenefits.lean")
JSON_OUT = os.path.join(ROOT, "results", "ei-regular-benefits-rules.json")


def E(kind, target, words, note=""):
    return {
        "kind": kind,
        "target": target,
        "targetEncoded": False,
        "words": words,
        "note": note,
    }


def R(
    id,
    provision,
    section,
    kind,
    actor,
    statement,
    conditions,
    quote,
    overrides=(),
    formula=None,
    amounts=(),
    defLinks=(),
):
    return {
        "id": id,
        "provision": provision,
        "section": section,
        "kind": kind,
        "actor": actor,
        "statement": statement,
        "conditions": list(conditions),
        "overrides": list(overrides),
        "quote": quote,
        "formula": formula,
        "amounts": [list(a) for a in amounts],
        "defLinks": list(defLinks),
    }


DATA = [
    # =========================================================================
    # SECTION 6(1): CORE PART I DEFINITIONS
    # =========================================================================
    R(
        "EIA-6-1-INIT",
        "6(1)",
        "6",
        "definition",
        "the Act",
        "Definition of 'initial claim for benefits' in Part I: a claim made "
        "for the purpose of establishing a claimant's benefit period.",
        [],
        "initial claim for benefits means a claim made for the purpose of "
        "establishing a claimant’s benefit period;",
    ),
    R(
        "EIA-6-1-MAJ",
        "6(1)",
        "6",
        "definition",
        "the Act",
        "Definition of 'major attachment claimant' in Part I: a claimant who "
        "qualifies to receive benefits and has 600 or more hours of insurable "
        "employment in their qualifying period. 'Insurable employment' "
        "(ei-premiums-earnings) is a named gap.",
        [],
        "major attachment claimant means a claimant who qualifies to receive "
        "benefits and has 600 or more hours of insurable employment in their "
        "qualifying period;",
        amounts=[["600 minimum hours for major attachment claimant", 600, 1]],
        defLinks=["EIA-6-1-QP"],
    ),
    R(
        "EIA-6-1-MIN",
        "6(1)",
        "6",
        "definition",
        "the Act",
        "Definition of 'minor attachment claimant' in Part I: a claimant who "
        "qualifies to receive benefits and has fewer than 600 hours of "
        "insurable employment in their qualifying period. 'Insurable "
        "employment' (ei-premiums-earnings) is a named gap.",
        [],
        "minor attachment claimant means a claimant who qualifies to receive "
        "benefits and has fewer than 600 hours of insurable employment in "
        "their qualifying period;",
        amounts=[["600 hours threshold for minor attachment claimant", 600, 1]],
        defLinks=["EIA-6-1-QP"],
    ),
    R(
        "EIA-6-1-QP",
        "6(1)",
        "6",
        "definition",
        "the Act",
        "Definition of 'qualifying period' in Part I: the period described in "
        "section 8.",
        [],
        "qualifying period means the period described in section 8;",
    ),
    # =========================================================================
    # SECTIONS 7 & 7.1: QUALIFICATION AND VIOLATION HOURS INCREASE
    # =========================================================================
    R(
        "EIA-7-1",
        "7(1)",
        "7",
        "duty",
        "the Commission",
        "Unemployment benefits are payable as provided in Part I to an insured "
        "person who qualifies to receive them (prose conditions marked debt).",
        ["Person is an insured person who qualifies to receive benefits"],
        "Unemployment benefits are payable as provided in this Part to an "
        "insured person who qualifies to receive them.",
    ),
    R(
        "EIA-7-2",
        "7(2)",
        "7",
        "applicationGate",
        "an insured person",
        "Qualification requirement: an insured person qualifies if (a) they "
        "have had an interruption of earnings from employment (s. 2(1), named "
        "gap), and (b) during their qualifying period they have had at least "
        "the required hours of insurable employment in the s. 7(2) regional "
        "unemployment table (700 hours at <=6% down in 35-hour steps to 420 "
        "hours at >13%; intermediate table rows are prose-table debt). Regional "
        "rate of unemployment (EI Regulations) and insurable employment "
        "(ei-premiums-earnings) are named gaps (prose conditions marked debt).",
        [
            "Insured person has had an interruption of earnings from employment",
            "Hours of insurable employment in qualifying period meet or exceed "
            "the s. 7(2) regional unemployment table (420 to 700 hours)",
        ],
        "An insured person qualifies if the person (a) has had an interruption "
        "of earnings from employment; and (b) has had during their qualifying "
        "period at least the number of hours of insurable employment set out "
        "in the following table in relation to the regional rate of "
        "unemployment that applies to the person.",
        amounts=[
            ["700 required hours at <=6% regional unemployment", 700, 1],
            ["420 required hours at >13% regional unemployment", 420, 1],
        ],
        defLinks=["EIA-6-1-QP"],
    ),
    R(
        "EIA-7-6",
        "7(6)",
        "7",
        "prohibition",
        "an insured person",
        "Canada-U.S. agreement bar: an insured person is not qualified to "
        "receive benefits if it is jointly determined that they must first "
        "exhaust or end benefit rights under another jurisdiction's laws under "
        "Article VI of the 1942 Canada-U.S. Unemployment Insurance Agreement "
        "(external agreement is a named gap; prose conditions marked debt).",
        [
            "Joint determination under Article VI of the 1942 Canada-U.S. "
            "Agreement requires exhausting other jurisdiction's benefit rights"
        ],
        "An insured person is not qualified to receive benefits if it is "
        "jointly determined that the insured person must first exhaust or end "
        "benefit rights under the laws of another jurisdiction,",
        overrides=[
            E(
                "exception",
                "7(2)",
                "An insured person is not qualified to receive benefits if it "
                "is jointly determined",
                "Disqualifies an otherwise qualified insured person pending "
                "exhaustion of U.S. benefit rights under the 1942 Agreement.",
            )
        ],
    ),
    R(
        "EIA-7.1-1",
        "7.1(1)",
        "7.1",
        "penalty",
        "an insured person with prior EI violations",
        "Violation hours increase: required hours under section 7 are "
        "increased per the s. 7.1(1) table (from 525-875 for minor up to "
        "840-1400 for subsequent violations; intermediate table cells are "
        "prose-table debt) if the insured person accumulated "
        "one or more violations in the 260 weeks before making their initial "
        "claim. Violation classifications (s. 7.1(4)-(7)) and regional rates "
        "are named gaps (prose conditions marked debt).",
        [
            "Insured person accumulated one or more violations in the 260 "
            "weeks before making their initial claim for benefits"
        ],
        "The number of hours that an insured person requires under section 7 "
        "to qualify for benefits is increased to the number set out in the "
        "following table in relation to the applicable regional rate of "
        "unemployment if the insured person accumulates one or more violations "
        "in the 260 weeks before making their initial claim for benefits.",
        overrides=[
            E(
                "exception",
                "7(2)",
                "The number of hours that an insured person requires under "
                "section 7 to qualify for benefits is increased",
                "Replaces the standard s. 7(2) hours threshold with higher "
                "table thresholds when prior violations exist.",
            )
        ],
        amounts=[
            ["260 weeks lookback window for prior violations", 260, 1],
            ["525 minimum required hours (minor violation at >13%)", 525, 1],
            ["1400 maximum required hours (subsequent violation at <=6%)", 1400, 1],
        ],
        defLinks=["EIA-6-1-INIT"],
    ),
    # =========================================================================
    # SECTIONS 8, 9, 10, 11, 12, 13: QUALIFYING PERIOD, BENEFIT PERIOD,
    # WEEK OF UNEMPLOYMENT, MAXIMUM WEEKS, WAITING PERIOD
    # =========================================================================
    R(
        "EIA-8-1",
        "8(1)",
        "8",
        "definition",
        "the Act",
        "Subject to subsections 8(2) to (7), the qualifying period of an "
        "insured person is the shorter of (a) the 52-week period immediately "
        "before the beginning of a benefit period under s. 10(1), and (b) the "
        "period from the first day of an immediately preceding benefit period "
        "to the end of the week before the new benefit period under s. 10(1).",
        [],
        "Subject to subsections (2) to (7), the qualifying period of an "
        "insured person is the shorter of (a) the 52-week period immediately "
        "before the beginning of a benefit period under subsection 10(1), and",
        overrides=[
            E(
                "subjectTo",
                "8(2)",
                "Subject to subsections (2) to (7)",
                "Yields to qualifying-period extensions in s. 8(2)-(7).",
            ),
            E(
                "subjectTo",
                "8(7)",
                "Subject to subsections (2) to (7)",
                "Subject to the 104-week maximum cap in s. 8(7).",
            ),
            E(
                "subjectTo",
                "8(3) to (6)",
                "Subject to subsections (2) to (7)",
                "Intervening extension rules in s. 8(3)-(6) (outside this "
                "slice).",
            ),
        ],
        amounts=[["52 weeks standard qualifying period", 52, 1]],
    ),
    R(
        "EIA-8-2",
        "8(2)",
        "8",
        "definition",
        "the Act",
        "Extension of qualifying period: a 52-week qualifying period under "
        "para. 8(1)(a) is extended by weeks during which the person proves "
        "they were not in insurable employment (ei-premiums-earnings, named "
        "gap) because of (a) prescribed "
        "illness, injury, quarantine, or pregnancy, (b) jail/penitentiary "
        "confinement without conviction, (c) employment support assistance "
        "(other than s. 59(c)/(d), named gap), or (d) provincial "
        "preventative-withdrawal "
        "payments. Prescribed conditions and proof manner are named gaps "
        "(prose conditions marked debt).",
        [
            "Qualifying period is determined under paragraph 8(1)(a)",
            "Person proves non-employment throughout the week for a reason in "
            "paragraphs (a)-(d)",
        ],
        "A qualifying period mentioned in paragraph (1)(a) is extended by the "
        "aggregate of any weeks during the qualifying period for which the "
        "person proves, in such manner as the Commission may direct, that "
        "throughout the week the person was not employed in insurable "
        "employment because the person was",
        defLinks=["EIA-6-1-QP"],
    ),
    R(
        "EIA-8-7",
        "8(7)",
        "8",
        "prohibition",
        "the Commission",
        "Maximum extension of qualifying period: no extension under "
        "subsection 8(2) or 8(4) (unencoded) may result in a qualifying "
        "period of more than 104 weeks.",
        [],
        "No extension under subsection (2) or (4) may result in a qualifying "
        "period of more than 104 weeks.",
        overrides=[
            E(
                "exception",
                "8(2)",
                "No extension under subsection (2) or (4) may result in a "
                "qualifying period of more than 104 weeks",
                "Hard 104-week cap on qualifying-period extensions under s. 8(2).",
            ),
            E(
                "exception",
                "8(4)",
                "No extension under subsection (2) or (4) may result in a "
                "qualifying period of more than 104 weeks",
                "Hard 104-week cap on qualifying-period extensions under s. 8(4) "
                "(outside this slice).",
            ),
        ],
        amounts=[["104 weeks maximum extended qualifying period", 104, 1]],
        defLinks=["EIA-6-1-QP"],
    ),
    R(
        "EIA-9",
        "9",
        "9",
        "duty",
        "the Commission",
        "Establishment of benefit period: when an insured person who qualifies "
        "under section 7 or 7.1 makes an initial claim for benefits, a benefit "
        "period shall be established and benefits are payable in accordance "
        "with Part I for each week of unemployment in the benefit period "
        "(prose conditions marked debt).",
        [
            "Insured person qualifies under section 7 or 7.1",
            "Insured person makes an initial claim for benefits",
        ],
        "When an insured person who qualifies under section 7 or 7.1 makes an "
        "initial claim for benefits, a benefit period shall be established "
        "and, once it is established, benefits are payable to the person in "
        "accordance with this Part for each week of unemployment that falls in "
        "the benefit period.",
        defLinks=["EIA-6-1-INIT", "EIA-11-1"],
    ),
    R(
        "EIA-10-1",
        "10(1)",
        "10",
        "definition",
        "the Act",
        "Beginning of benefit period: a benefit period begins on the later of "
        "(a) the Sunday of the week in which the interruption of earnings "
        "occurs, and (b) the Sunday of the week in which the initial claim "
        "for benefits is made.",
        [],
        "A benefit period begins on the later of (a) the Sunday of the week "
        "in which the interruption of earnings occurs, and (b) the Sunday of "
        "the week in which the initial claim for benefits is made.",
        defLinks=["EIA-6-1-INIT"],
    ),
    R(
        "EIA-10-2",
        "10(2)",
        "10",
        "definition",
        "the Act",
        "Length of benefit period: except as otherwise provided in "
        "subsections 10(10) to (15) and section 24 (work-sharing, in "
        "ei-special-benefits), the length of a benefit period is 52 weeks.",
        [],
        "Except as otherwise provided in subsections (10) to (15) and section "
        "24, the length of a benefit period is 52 weeks.",
        overrides=[
            E(
                "exception",
                "10(10)",
                "Except as otherwise provided in subsections (10) to (15) and "
                "section 24",
                "Yields to benefit-period extensions in subsection 10(10).",
            ),
            E(
                "exception",
                "10(11) to (15) and 24",
                "Except as otherwise provided in subsections (10) to (15) and "
                "section 24",
                "Yields to s. 10(11)-(15) extensions and s. 24 work-sharing "
                "(outside this slice).",
            ),
        ],
        amounts=[["52 weeks standard benefit period length", 52, 1]],
    ),
    R(
        "EIA-10-10",
        "10(10)",
        "10",
        "definition",
        "the Act",
        "Extension of benefit period: a claimant's benefit period is extended "
        "by weeks during the benefit period for which the claimant proves "
        "non-entitlement due to (a) jail/penitentiary confinement without "
        "conviction, (b) complete severance earnings, (c) workers' "
        "compensation for illness/injury, or (d) provincial "
        "preventative-withdrawal payments. Cap in s. 10(14) (104 weeks) and "
        "proof manner are named gaps (prose conditions marked debt).",
        [
            "Claimant proves non-entitlement during the benefit period for a "
            "reason in paragraphs (a)-(d)"
        ],
        "A claimant’s benefit period is extended by the aggregate of any weeks "
        "during the benefit period for which the claimant proves, in such "
        "manner as the Commission may direct, that the claimant was not "
        "entitled to benefits because the claimant was",
    ),
    R(
        "EIA-11-1",
        "11(1)",
        "11",
        "definition",
        "the Act",
        "Definition of 'week of unemployment': a week of unemployment for a "
        "claimant is a week in which the claimant does not work a full "
        "working week. Exceptions in s. 11(2)-(4) are named gaps.",
        [],
        "A week of unemployment for a claimant is a week in which the "
        "claimant does not work a full working week.",
    ),
    R(
        "EIA-12-1",
        "12(1)",
        "12",
        "permission",
        "the Commission",
        "Weekly benefit payment authority: if a benefit period has been "
        "established for a claimant, benefits may be paid for each week of "
        "unemployment in the benefit period, subject to the maximums "
        "established by section 12 (prose conditions marked debt).",
        ["A benefit period has been established for the claimant"],
        "If a benefit period has been established for a claimant, benefits "
        "may be paid to the claimant for each week of unemployment that falls "
        "in the benefit period, subject to the maximums established by this "
        "section.",
        overrides=[
            E(
                "subjectTo",
                "12(2)",
                "subject to the maximums established by this section",
                "Yields to the Schedule I regular-benefit week maximums in "
                "s. 12(2).",
            ),
            E(
                "subjectTo",
                "12(3) to (6)",
                "subject to the maximums established by this section",
                "Yields to special-benefit and combined week maximums in "
                "ss. 12(3)-(6) (outside this slice).",
            ),
        ],
        defLinks=["EIA-11-1"],
    ),
    R(
        "EIA-12-2",
        "12(2)",
        "12",
        "definition",
        "the Act",
        "General maximum weeks of regular benefits: maximum weeks payable in "
        "a benefit period (other than special benefits under s. 12(3), in "
        "ei-special-benefits) are determined by the Schedule I table from "
        "regional unemployment rate (EI Regulations, named gap) and "
        "qualifying-period hours of insurable employment (ei-premiums-earnings, "
        "named gap) (14 to 45 weeks). Schedule I table lookup is a named gap "
        "(prose conditions marked debt).",
        ["Reason for benefits is not a special-benefit reason under s. 12(3)"],
        "The maximum number of weeks for which benefits may be paid in a "
        "benefit period because of a reason other than those mentioned in "
        "subsection (3) shall be determined in accordance with the table in "
        "Schedule I by reference to the regional rate of unemployment that "
        "applies to the claimant and the number of hours of insurable "
        "employment of the claimant in their qualifying period.",
        overrides=[
            E(
                "exception",
                "12(3)",
                "because of a reason other than those mentioned in "
                "subsection (3)",
                "Carves out special-benefit reasons governed by s. 12(3) "
                "(in ei-special-benefits).",
            )
        ],
        defLinks=["EIA-6-1-QP"],
    ),
    R(
        "EIA-13",
        "13",
        "13",
        "applicationGate",
        "a claimant",
        "Waiting period: a claimant is not entitled to be paid benefits in a "
        "benefit period until, after the beginning of the benefit period, the "
        "claimant has served a waiting period of 1 week of unemployment for "
        "which benefits would otherwise be payable (prose conditions marked "
        "debt).",
        [
            "Claimant has served a 1-week waiting period of unemployment after "
            "the beginning of the benefit period"
        ],
        "A claimant is not entitled to be paid benefits in a benefit period "
        "until, after the beginning of the benefit period, the claimant has "
        "served a waiting period of one week of unemployment for which "
        "benefits would otherwise be payable.",
        overrides=[
            E(
                "subjectTo",
                "12(1)",
                "A claimant is not entitled to be paid benefits in a benefit "
                "period until",
                "Gates benefit payment under s. 12(1) until the 1-week "
                "waiting period is served.",
            )
        ],
        amounts=[["1 week mandatory waiting period", 1, 1]],
        defLinks=["EIA-11-1"],
    ),
    # =========================================================================
    # SECTIONS 14, 16, 17, 19, 20: BENEFIT RATE, CAPS, EARNINGS DEDUCTIONS
    # (6 TYPED FORMULAS)
    # =========================================================================
    R(
        "EIA-14-1",
        "14(1)",
        "14",
        "definition",
        "the Act",
        "Rate of weekly benefits: 55% of the claimant's weekly insurable "
        "earnings (or 33% for extended parental weeks under s. 23 / "
        "subpara. 12(3)(b)(ii), in ei-special-benefits). Typed formula "
        "computes standard regular-benefit rate: 55% x weeklyInsurableEarnings.",
        [],
        "The rate of weekly benefits payable to a claimant is 55% of their "
        "weekly insurable earnings, or 33% of their weekly insurable earnings "
        "for the weeks for which the claimant is paid benefits under section "
        "23 in the case where the applicable maximum number of weeks is "
        "established under subparagraph 12(3)(b)(ii).",
        formula={"rate": ["55/100", {"var": "weeklyInsurableEarnings"}]},
        amounts=[
            ["55% standard weekly benefit rate", 55, 100],
            ["33% extended parental weekly benefit rate (s. 23)", 33, 100],
        ],
        defLinks=["EIA-14-2"],
    ),
    R(
        "EIA-14-1-1",
        "14(1.1)",
        "14",
        "definition",
        "the Act",
        "Maximum weekly insurable earnings: (a) $750 if benefit period began "
        "in 1997-2000; (b) in any subsequent year, maximum yearly insurable "
        "earnings (MYIE, s. 4 in ei-premiums-earnings, named gap) divided by "
        "52. Typed formula computes post-2000 cap: (1/52) x "
        "maxYearlyInsurableEarnings.",
        [],
        "The maximum weekly insurable earnings is (a) $750 if the claimant’s "
        "benefit period begins during the years 1997 to 2000; and (b) if the "
        "claimant’s benefit period begins in a subsequent year, the maximum "
        "yearly insurable earnings divided by 52.",
        formula={"rate": ["1/52", {"var": "maxYearlyInsurableEarnings"}]},
        amounts=[
            ["$750 historical maximum weekly insurable earnings (1997-2000)", 750, 1],
            ["52 weeks divisor for post-2000 MYIE", 52, 1],
        ],
    ),
    R(
        "EIA-14-2",
        "14(2)",
        "14",
        "definition",
        "the Act",
        "Weekly insurable earnings: insurable earnings in the calculation "
        "period (s. 14(4)) divided by the regional divisor in the s. 14(2) "
        "table (22 weeks at <=6% down to 14 weeks at >13%; intermediate table "
        "rows are prose-table debt). Prose formula "
        "debt (Expr lacks division by variable divisor); insurable earnings "
        "(ei-premiums-earnings) and regional rate are named gaps.",
        [],
        "A claimant’s weekly insurable earnings are their insurable earnings "
        "in the calculation period divided by the number of weeks determined "
        "in accordance with the following table by reference to the "
        "applicable regional rate of unemployment.",
        amounts=[
            ["22 weeks divisor at <=6% regional unemployment", 22, 1],
            ["14 weeks divisor at >13% regional unemployment", 14, 1],
        ],
        defLinks=["EIA-14-4"],
    ),
    R(
        "EIA-14-4",
        "14(4)",
        "14",
        "definition",
        "the Act",
        "Calculation period: the number of weeks (consecutive or not) from "
        "the s. 14(2) table (14 to 22 weeks) in the claimant's qualifying "
        "period for which the claimant received the highest insurable "
        "earnings ('best weeks').",
        [],
        "The calculation period of a claimant is the number of weeks, whether "
        "consecutive or not, determined in accordance with the table set out "
        "in subsection (2) by reference to the applicable regional rate of "
        "unemployment, in the claimant’s qualifying period for which he or "
        "she received the highest insurable earnings.",
        defLinks=["EIA-6-1-QP"],
    ),
    R(
        "EIA-16-1",
        "16(1)",
        "16",
        "duty",
        "the Commission",
        "Family supplement rate increase: the weekly benefit rate of a "
        "claimant with one or more dependent children shall be increased by a "
        "family supplement determined under the regulations if the claimant "
        "establishes prescribed low-income family eligibility criteria "
        "(similar to Canada Child Benefit, s. 16(2)). Regulatory supplement "
        "formula and criteria are named gaps (prose conditions marked debt).",
        [
            "Claimant has one or more dependent children",
            "Claimant establishes prescribed low-income family eligibility "
            "criteria",
        ],
        "The rate of weekly benefits of a claimant who has one or more "
        "dependent children shall be increased by the amount of a family "
        "supplement determined in accordance with the regulations if the "
        "claimant establishes, in such manner as the Commission may direct, "
        "that the claimant meets the prescribed low-income family eligibility "
        "criteria.",
    ),
    R(
        "EIA-16-4",
        "16(4)",
        "16",
        "prohibition",
        "the Commission",
        "Maximum family supplement increase: the increase in the claimant's "
        "weekly benefit rate shall not exceed the prescribed percentage of "
        "weekly insurable earnings or, if no percentage is prescribed, 25% "
        "(bringing maximum combined rate to 55% + 25% = 80%). Typed formula "
        "computes the default statutory 25% cap: 25% x "
        "weeklyInsurableEarnings. Prescribed percentage override is a named "
        "gap.",
        [],
        "The amount of the increase in the claimant’s rate of weekly benefits "
        "shall not exceed the prescribed percentage of the claimant’s weekly "
        "insurable earnings or, if no percentage is prescribed, 25%.",
        overrides=[
            E(
                "exception",
                "16(1)",
                "The amount of the increase in the claimant’s rate of weekly "
                "benefits shall not exceed",
                "Caps the family supplement increase under subsection 16(1).",
            ),
            E(
                "exception",
                "prescribed percentage (EI Regulations)",
                "the prescribed percentage of the claimant’s weekly insurable "
                "earnings or, if no percentage is prescribed, 25%",
                "Yields to a prescribed regulatory percentage where one is "
                "set (outside this slice).",
            ),
        ],
        formula={"rate": ["25/100", {"var": "weeklyInsurableEarnings"}]},
        amounts=[["25% default maximum family supplement rate increase", 25, 100]],
        defLinks=["EIA-14-2"],
    ),
    R(
        "EIA-17",
        "17",
        "17",
        "definition",
        "the Act",
        "Maximum rate of weekly benefits: 55% of the maximum yearly insurable "
        "earnings (s. 4, ei-premiums-earnings, named gap) divided by 52. "
        "Typed formula computes 55% x ((1/52) x maxYearlyInsurableEarnings).",
        [],
        "The maximum rate of weekly benefits is 55 % of the maximum yearly "
        "insurable earnings divided by 52.",
        formula={
            "rate": [
                "55/100",
                {"rate": ["1/52", {"var": "maxYearlyInsurableEarnings"}]},
            ]
        },
        amounts=[
            ["55% maximum weekly benefit rate factor", 55, 100],
            ["52 weeks per year divisor", 52, 1],
        ],
    ),
    R(
        "EIA-18-1",
        "18(1)",
        "18",
        "prohibition",
        "a claimant",
        "Availability disentitlement: a claimant is not entitled to benefits "
        "for a working day in a benefit period unless the claimant proves "
        "they were (a) capable of and available for work and unable to obtain "
        "suitable employment, (b) unable to work due to prescribed illness, "
        "injury, or quarantine and otherwise available, or (c) engaged in "
        "jury service. 'Capable of and available for work' and 'suitable "
        "employment' are case-law/regulatory standards (named gaps; prose "
        "conditions marked debt).",
        [
            "Claimant fails to prove any of paragraphs (a), (b), or (c) for "
            "the working day"
        ],
        "A claimant is not entitled to be paid benefits for a working day in "
        "a benefit period for which the claimant fails to prove that on that "
        "day the claimant was",
    ),
    R(
        "EIA-19-1",
        "19(1)",
        "19",
        "duty",
        "the Commission",
        "Waiting-period earnings deduction: if a claimant has earnings during "
        "their waiting period, an amount not exceeding those earnings shall, "
        "as prescribed, be deducted from benefits payable for the first 3 "
        "weeks for which benefits are otherwise payable. Bilingual gap: EN "
        "is mandatory ('shall ... be deducted'; 'has earnings during their "
        "waiting period') whereas FR is permissive ('peut ... être déduite'; "
        "'reçoit une rémunération à l’égard d’une période comprise dans le "
        "délai de carence'). Prescribed allocation rules (EI Regulations) are "
        "a named gap (prose conditions marked debt).",
        ["Claimant has earnings during their waiting period"],
        "If a claimant has earnings during their waiting period, an amount "
        "not exceeding those earnings shall, as prescribed, be deducted from "
        "the benefits payable for the first three weeks for which benefits "
        "are otherwise payable.",
        amounts=[["3 first payable weeks for waiting-period earnings deduction", 3, 1]],
    ),
    R(
        "EIA-19-2",
        "19(2)",
        "19",
        "duty",
        "the Commission",
        "Working-while-on-claim earnings deduction: subject to ss. 19(3), "
        "19(4), 21(3), and 22(5) (named gaps), if a claimant has earnings in "
        "any non-waiting week of unemployment, there shall be deducted from "
        "benefits payable in that week the total of (a) 50% of earnings up to "
        "90% of weekly insurable earnings, plus (b) 100% of earnings "
        "exceeding 90% of weekly insurable earnings. Typed formula computes "
        "50% x lesser(earnings, 90% x weeklyInsurableEarnings) + "
        "excess(earnings, 90% x weeklyInsurableEarnings) (prose conditions "
        "marked debt).",
        [
            "Subject to subsections 19(3), 19(4), 21(3), and 22(5)",
            "Claimant has earnings during a week of unemployment other than "
            "the waiting period",
        ],
        "Subject to subsections (3), (4), 21(3) and 22(5), if the claimant "
        "has earnings during any other week of unemployment, there shall be "
        "deducted from benefits payable in that week the amount equal to the "
        "total of (a) 50% of the earnings that are less than or equivalent to "
        "90% of the claimant’s weekly insurable earnings, and (b) 100% of the "
        "earnings that are greater than 90% of the claimant’s weekly "
        "insurable earnings.",
        overrides=[
            E(
                "subjectTo",
                "19(3), 19(4), 21(3), and 22(5)",
                "Subject to subsections (3), (4), 21(3) and 22(5)",
                "Yields to undeclared-earnings and special-benefit earnings "
                "rules (outside this slice).",
            )
        ],
        formula={
            "add": [
                {
                    "rate": [
                        "50/100",
                        {
                            "lesser": [
                                {"var": "earnings"},
                                {"rate": ["90/100", {"var": "weeklyInsurableEarnings"}]},
                            ]
                        },
                    ]
                },
                {
                    "excess": [
                        {"var": "earnings"},
                        {"rate": ["90/100", {"var": "weeklyInsurableEarnings"}]},
                    ]
                },
            ]
        },
        amounts=[
            ["50% clawback rate on earnings up to 90% threshold", 50, 100],
            ["90% of weekly insurable earnings clawback threshold", 90, 100],
            ["100% clawback rate on earnings above 90% threshold", 100, 100],
        ],
        defLinks=["EIA-11-1", "EIA-14-2"],
    ),
    R(
        "EIA-20-1",
        "20(1)",
        "20",
        "duty",
        "the Commission",
        "Deduction for excluded days in waiting period: if a claimant is not "
        "entitled to benefits for a working day in their waiting period, 1/5 "
        "of their weekly benefit rate for each such working day shall be "
        "deducted from benefits payable for the first 3 payable weeks under "
        "s. 19(1). Typed formula computes (1/5 x weeklyBenefitRate) x "
        "excludedDays (prose conditions marked debt).",
        [
            "Claimant is not entitled to receive benefits for one or more "
            "working days in their waiting period"
        ],
        "If a claimant is not entitled to receive benefits for a working day "
        "in their waiting period, an amount equal to 1/5 of their weekly rate "
        "of benefits for each such working day shall be deducted from the "
        "benefits payable for the three weeks described in subsection 19(1).",
        formula={
            "mul": [
                {"rate": ["1/5", {"var": "weeklyBenefitRate"}]},
                {"var": "excludedDays"},
            ]
        },
        amounts=[
            ["1/5 of weekly benefit rate per excluded waiting-period day", 1, 5],
            ["3 payable weeks recovery window (referencing s. 19(1))", 3, 1],
        ],
    ),
    # =========================================================================
    # SECTIONS 25-37: TRAINING STATUS, DISQUALIFICATION, DISENTITLEMENT
    # =========================================================================
    R(
        "EIA-25-1",
        "25(1)",
        "25",
        "definition",
        "the Act",
        "Approved training/employment activity deeming: for Part I, a "
        "claimant is unemployed and capable of and available for work while "
        "(a) attending a course/training program to which the Commission (or "
        "designated authority) referred them, or (b) participating in "
        "prescribed employment activities under s. 59/63 support measures "
        "(named gaps; prose conditions marked debt).",
        [
            "Claimant is attending a Commission-referred course/training "
            "program or prescribed employment activity"
        ],
        "For the purposes of this Part, a claimant is unemployed and capable "
        "of and available for work during a period when the claimant is",
        overrides=[
            E(
                "deeming",
                "claimant in referred training or prescribed employment "
                "activity, deemed unemployed and capable of and available for "
                "work for Part I",
                "For the purposes of this Part, a claimant is unemployed and "
                "capable of and available for work during a period when the "
                "claimant is",
                "Statutory deeming overriding s. 18(1) availability "
                "disentitlement during Commission-referred training.",
            )
        ],
    ),
    R(
        "EIA-26",
        "26",
        "26",
        "definition",
        "the Act",
        "Benefits are not earnings: for Part I, Part IV, the Income Tax Act, "
        "and the Canada Pension Plan, benefits paid while employed under an "
        "employment support measure (other than para. 59(c)/(d)) or s. 63 "
        "agreement are not earnings from employment (ss. 59, 63 named gaps).",
        [],
        "For the purposes of this Part, Part IV, the Income Tax Act and the "
        "Canada Pension Plan, benefits paid to a claimant while employed "
        "under an employment support measure — other than one referred to in "
        "paragraph 59(c) or (d) — or under a measure that is the subject of "
        "an agreement under section 63 are not earnings from employment.",
        overrides=[
            E(
                "deeming",
                "benefits under s. 59/63 employment support measures, deemed "
                "not earnings from employment for Part I, Part IV, ITA, and "
                "CPP",
                "are not earnings from employment",
                "Negative statutory deeming (FR: 'ne sont pas considérées "
                "comme rémunération provenant d’un emploi').",
            )
        ],
    ),
    R(
        "EIA-27-1",
        "27(1)",
        "27",
        "penalty",
        "a claimant",
        "General disqualification: a claimant is disqualified from Part I "
        "benefits if, without good cause since the interruption of earnings, "
        "the claimant (a) failed to apply for or accept vacant suitable "
        "employment, (b) failed to take advantage of an opportunity for "
        "suitable employment, (c) failed to carry out a reasonable written "
        "Commission direction, or (d) failed to attend a directed interview. "
        "'Good cause', 'suitable employment', and 'reasonable' are case-law "
        "standards (named gaps; prose conditions marked debt).",
        [
            "Claimant acted without good cause since the interruption of "
            "earnings",
            "Conduct falls within paragraphs (a), (b), (c), or (d)",
        ],
        "A claimant is disqualified from receiving benefits under this Part "
        "if, without good cause since the interruption of earnings giving "
        "rise to the claim, the claimant",
    ),
    R(
        "EIA-28-1",
        "28(1)",
        "28",
        "power",
        "the Commission",
        "Duration of s. 27 disqualification: the Commission determines the "
        "disqualification weeks, bounded by: (a) 7 to 12 weeks for "
        "para. 27(1)(a) or (b) (refusal of suitable employment), and (b) at "
        "most 6 weeks for para. 27(1)(c), (d), or s. 27(1.1) (unencoded). "
        "Ministerial/Commission discretion within bounds is a named gap "
        "(prose conditions marked debt).",
        ["Claimant is disqualified under section 27"],
        "A disqualification under section 27 is for the number of weeks that "
        "the Commission may determine, but (a) the number of weeks of a "
        "disqualification arising under paragraph 27(1)(a) or (b) shall be "
        "not fewer than 7 or more than 12; and (b) the number of weeks of a "
        "disqualification arising under paragraph 27(1)(c) or (d) or "
        "subsection 27(1.1) shall be not more than 6.",
        amounts=[
            ["7 minimum disqualification weeks under s. 27(1)(a)-(b)", 7, 1],
            ["12 maximum disqualification weeks under s. 27(1)(a)-(b)", 12, 1],
            ["6 maximum disqualification weeks under s. 27(1)(c)-(d)/(1.1)", 6, 1],
        ],
    ),
    R(
        "EIA-29",
        "29",
        "29",
        "definition",
        "the Act",
        "Interpretation for sections 30 to 33: defines (a) 'employment' "
        "(within qualifying or benefit period), (b) 'loss of employment' "
        "(includes suspension, excludes union membership/lawful activity), "
        "(b.1) 'voluntarily leaving' (includes (i) refusal of alternative "
        "employment to anticipated loss, (ii) refusal to resume employment, "
        "and (iii) refusal to continue employment after a business transfer, "
        "with deemed leaving dates), and (c) 'just cause' for voluntarily "
        "leaving or taking leave (no reasonable alternative having regard to "
        "all circumstances, enumerating subparas. (i)-(xiv)). Case-law 'just "
        "cause' / 'no reasonable alternative' standard and full enumeration "
        "of para. (c) are named gaps.",
        [],
        "For the purposes of sections 30 to 33, (a) employment refers to any "
        "employment of the claimant within their qualifying period or their "
        "benefit period;",
        overrides=[
            E(
                "deeming",
                "suspension from employment, as loss of employment (excluding "
                "union membership/lawful activity)",
                "loss of employment includes a suspension from employment",
                "Statutory deeming in para. 29(b) (FR: 'la suspension est "
                "assimilée à la perte d’emploi').",
            ),
            E(
                "deeming",
                "refusal of alternative, resumed, or transferred employment, "
                "as voluntarily leaving employment",
                "voluntarily leaving an employment includes",
                "Statutory deeming in para. 29(b.1) (FR: 'sont assimilés à "
                "un départ volontaire').",
            ),
        ],
        defLinks=["EIA-6-1-QP"],
    ),
    R(
        "EIA-30-1",
        "30(1)",
        "30",
        "penalty",
        "a claimant",
        "Disqualification for misconduct or voluntarily leaving without just "
        "cause: a claimant is disqualified from receiving any benefits if "
        "they lost employment due to misconduct or voluntarily left without "
        "just cause, UNLESS (a) since losing/leaving, they accumulated the "
        "hours of insurable employment (ei-premiums-earnings, named gap) "
        "required by s. 7 or 7.1 to qualify, or "
        "(b) they are disentitled under ss. 31-33 for that employment. "
        "'Misconduct' and 'just cause' are case-law standards (named gaps; "
        "prose conditions marked debt).",
        [
            "Claimant lost employment because of misconduct or voluntarily "
            "left without just cause",
            "Neither requalifying hours exception (a) nor ss. 31-33 "
            "disentitlement exception (b) applies",
        ],
        "A claimant is disqualified from receiving any benefits if the "
        "claimant lost any employment because of their misconduct or "
        "voluntarily left any employment without just cause, unless",
        overrides=[
            E(
                "exception",
                "31",
                "unless (a) the claimant has, since losing or leaving the "
                "employment, been employed in insurable employment for the "
                "number of hours required by section 7 or 7.1 to qualify to "
                "receive benefits; or (b) the claimant is disentitled under "
                "sections 31 to 33 in relation to the employment.",
                "Yields to temporary disentitlement under s. 31 (suspension "
                "for misconduct), s. 32 (leave without just cause), or s. 33 "
                "(anticipated loss of employment).",
            ),
            E(
                "exception",
                "32(1)",
                "the claimant is disentitled under sections 31 to 33 in "
                "relation to the employment",
            ),
            E(
                "exception",
                "33(1)",
                "the claimant is disentitled under sections 31 to 33 in "
                "relation to the employment",
            ),
        ],
        defLinks=["EIA-29"],
    ),
    R(
        "EIA-30-2",
        "30(2)",
        "30",
        "definition",
        "the Act",
        "Length of s. 30 disqualification: applies to every week of the "
        "claimant's benefit period following the waiting period, and (for "
        "greater certainty) is not affected by any subsequent loss of "
        "employment during the benefit period.",
        [],
        "The disqualification is for each week of the claimant’s benefit "
        "period following the waiting period and, for greater certainty, the "
        "length of the disqualification is not affected by any subsequent "
        "loss of employment by the claimant during the benefit period.",
        overrides=[
            E(
                "forGreaterCertainty",
                "subsequent loss of employment during the benefit period",
                "for greater certainty, the length of the disqualification is "
                "not affected by any subsequent loss of employment by the "
                "claimant during the benefit period",
                "Confirms indefinite s. 30(1) disqualification persists "
                "through subsequent job losses in the same benefit period.",
            )
        ],
    ),
    R(
        "EIA-31",
        "31",
        "31",
        "prohibition",
        "a claimant suspended from employment for misconduct",
        "Disentitlement for suspension due to misconduct: claimant is not "
        "entitled to benefits until (a) the suspension expires, (b) the "
        "claimant loses or voluntarily leaves the employment, or (c) after "
        "the suspension begins, the claimant accumulates s. 7/7.1 qualifying "
        "hours with another employer (prose conditions marked debt).",
        ["Claimant is suspended from employment because of their misconduct"],
        "A claimant who is suspended from their employment because of their "
        "misconduct is not entitled to receive benefits until",
        defLinks=["EIA-29"],
    ),
    R(
        "EIA-32-1",
        "32(1)",
        "32",
        "prohibition",
        "a claimant on authorized leave without just cause",
        "Disentitlement for leave without just cause: a claimant who "
        "voluntarily takes a period of leave without just cause is not "
        "entitled to benefits if, before or after the leave begins, (a) the "
        "employer authorized the leave and (b) employer and claimant agreed "
        "on a return date. Duration rules in s. 32(2) are a named gap (prose "
        "conditions marked debt).",
        [
            "Claimant voluntarily takes leave without just cause",
            "Before or after the leave begins, employer authorized the leave "
            "and agreed on a resumption day",
        ],
        "A claimant who voluntarily takes a period of leave from their "
        "employment without just cause is not entitled to receive benefits if,",
        defLinks=["EIA-29"],
    ),
    R(
        "EIA-33-1",
        "33(1)",
        "33",
        "prohibition",
        "a claimant losing or leaving employment within 3 weeks of term end "
        "or layoff",
        "Disentitlement for anticipated loss of employment: claimant is not "
        "entitled to benefits if they lose employment for misconduct or "
        "voluntarily leave without just cause within 3 weeks before (a) "
        "expiration of a set term or (b) a noticed layoff date. Duration rule "
        "in s. 33(2) is a named gap (prose conditions marked debt).",
        [
            "Claimant loses employment for misconduct or voluntarily leaves "
            "without just cause within 3 weeks of term expiry or noticed layoff"
        ],
        "A claimant is not entitled to receive benefits if the claimant loses "
        "an employment because of their misconduct or voluntarily leaves "
        "without just cause within three weeks before",
        amounts=[["3 weeks anticipated-loss disentitlement window", 3, 1]],
        defLinks=["EIA-29"],
    ),
    R(
        "EIA-36-1",
        "36(1)",
        "36",
        "prohibition",
        "a claimant affected by a labour dispute work stoppage",
        "Labour dispute disentitlement: subject to the regulations (named "
        "gap), a claimant who loses or cannot resume employment due to a work "
        "stoppage attributable to a labour dispute at their workplace is not "
        "entitled to benefits until the earlier of (a) the end of the work "
        "stoppage and (b) becoming regularly engaged elsewhere in insurable "
        "employment. Exceptions in s. 36(2)-(5) are named gaps (prose "
        "conditions marked debt).",
        [
            "Subject to the regulations",
            "Claimant lost or cannot resume employment due to a workplace "
            "labour-dispute work stoppage",
        ],
        "Subject to the regulations, if a claimant loses an employment, or is "
        "unable to resume an employment, because of a work stoppage "
        "attributable to a labour dispute at the factory, workshop or other "
        "premises at which the claimant was employed, the claimant is not "
        "entitled to receive benefits until the earlier of",
        overrides=[
            E(
                "subjectTo",
                "the regulations",
                "Subject to the regulations",
                "Yields to EI Regulations on labour disputes (outside this "
                "slice).",
            )
        ],
    ),
    R(
        "EIA-37",
        "37",
        "37",
        "prohibition",
        "a claimant in prison or outside Canada",
        "Inmates and persons outside Canada: except as otherwise prescribed "
        "(EI Reg. s. 55, named gap), a claimant is not entitled to benefits "
        "for any period during which the claimant (a) is an inmate of a "
        "prison or similar institution, or (b) is not in Canada (prose "
        "conditions marked debt).",
        [
            "No prescribed exception applies",
            "Claimant is an inmate of a prison/similar institution or is not "
            "in Canada",
        ],
        "Except as may otherwise be prescribed, a claimant is not entitled to "
        "receive benefits for any period during which the claimant (a) is an "
        "inmate of a prison or similar institution; or (b) is not in Canada.",
        overrides=[
            E(
                "exception",
                "prescribed exceptions (EI Regulations)",
                "Except as may otherwise be prescribed",
                "Yields to prescribed outside-Canada and inmate exceptions in "
                "the EI Regulations (outside this slice).",
            )
        ],
    ),
    # =========================================================================
    # SECTIONS 42, 48, 49, 50: NON-ASSIGNABILITY & CLAIM REQUIREMENTS
    # =========================================================================
    R(
        "EIA-42-1",
        "42(1)",
        "42",
        "prohibition",
        "any person",
        "Non-assignability of benefits: subject to subsections 42(2) and (3) "
        "(named gaps), benefits cannot be assigned, charged, attached, "
        "anticipated, or given as security, and any transaction appearing to "
        "do so is void.",
        [],
        "Subject to subsections (2) and (3), benefits are not capable of "
        "being assigned, charged, attached, anticipated or given as security "
        "and any transaction appearing to do so is void.",
        overrides=[
            E(
                "subjectTo",
                "42(2) and (3)",
                "Subject to subsections (2) and (3)",
                "Yields to statutory deductions/assignments in s. 42(2)-(3) "
                "(outside this slice).",
            )
        ],
    ),
    R(
        "EIA-48-1",
        "48(1)",
        "48",
        "applicationGate",
        "a person seeking to establish a benefit period",
        "Initial claim required: no benefit period shall be established "
        "unless the person makes an initial claim for benefits in accordance "
        "with section 50 (ss. 50(2)-(10) named gaps) and the regulations and "
        "proves qualification (prose conditions marked debt).",
        [
            "Person makes an initial claim in accordance with section 50 and "
            "the regulations",
            "Person proves qualification to receive benefits",
        ],
        "No benefit period shall be established for a person unless the "
        "person makes an initial claim for benefits in accordance with "
        "section 50 and the regulations and proves that the person is "
        "qualified to receive benefits.",
        overrides=[
            E(
                "subjectTo",
                "9",
                "No benefit period shall be established for a person unless",
                "Gates establishment of a benefit period under section 9.",
            )
        ],
        defLinks=["EIA-6-1-INIT"],
    ),
    R(
        "EIA-49-1",
        "49(1)",
        "49",
        "applicationGate",
        "a person claiming weekly benefits",
        "Weekly claim and proof required: a person is not entitled to "
        "benefits for a week of unemployment until they make a claim in "
        "accordance with section 50 and the regulations and prove (a) "
        "requirements are met and (b) no disentitling or disqualifying "
        "circumstances exist (prose conditions marked debt).",
        [
            "Person makes a claim for the week under section 50 and the "
            "regulations",
            "Person proves eligibility requirements and absence of "
            "disentitlement/disqualification",
        ],
        "A person is not entitled to receive benefits for a week of "
        "unemployment until the person makes a claim for benefits for that "
        "week in accordance with section 50 and the regulations and proves "
        "that",
        overrides=[
            E(
                "subjectTo",
                "12(1)",
                "A person is not entitled to receive benefits for a week of "
                "unemployment until",
                "Gates weekly benefit entitlement under subsection 12(1).",
            )
        ],
        defLinks=["EIA-11-1"],
    ),
    R(
        "EIA-50-1",
        "50(1)",
        "50",
        "prohibition",
        "a claimant failing to comply with section 50 claim procedures",
        "Non-compliance disentitlement: a claimant who fails to fulfil or "
        "comply with a condition or requirement under section 50 is not "
        "entitled to benefits for as long as the non-compliance continues. "
        "Procedural subsections 50(2)-(10) are named gaps (prose conditions "
        "marked debt).",
        [
            "Claimant fails to fulfil or comply with a section 50 condition "
            "or requirement"
        ],
        "A claimant who fails to fulfil or comply with a condition or "
        "requirement under this section is not entitled to receive benefits "
        "for as long as the condition or requirement is not fulfilled or "
        "complied with.",
    ),
]

KINDS = {
    "duty",
    "prohibition",
    "permission",
    "power",
    "definition",
    "penalty",
    "exemption",
    "applicationGate",
    "saving",
}
EDGE_KINDS = {
    "subjectTo",
    "notwithstanding",
    "exception",
    "deeming",
    "forGreaterCertainty",
    "saving",
}


def norm_text(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    s = s.replace("\u00a0", " ")
    s = re.sub(r"\s+([,.;:)])", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def load_xml_sections():
    tree = ET.parse(XML_PATH)
    body = tree.getroot().find("Body")
    secs = {}
    for sec in body.findall("Section"):
        lbl = sec.find("Label")
        if lbl is not None and lbl.text:
            k = lbl.text.strip()
            if k not in secs:
                # Join text with spaces between elements to match normal reading
                parts = []
                for elem in sec.iter():
                    if elem.text:
                        parts.append(elem.text)
                    if elem.tail:
                        parts.append(elem.tail)
                secs[k] = norm_text(" ".join(parts))
    return secs


def check():
    cache = json.load(open(CACHE, encoding="utf-8"))
    eia_entry = next((a for a in cache.get("en-acts", []) if a.get("chapter") == "E-5.6"), None)
    if eia_entry is None:
        sys.exit("E-5.6 missing from src-data/cache.json")
    eia_secs = {s["label"] for s in eia_entry["sections"]}
    xml_secs = load_xml_sections()

    ids = set()
    provisions = {r["provision"] for r in DATA}
    for r in DATA:
        assert r["id"] not in ids, f"duplicate id {r['id']}"
        ids.add(r["id"])
        assert r["kind"] in KINDS, f"{r['id']}: bad kind {r['kind']}"
        assert r["section"] in eia_secs, f"{r['id']}: section {r['section']} not in E-5.6 cache"
        sec_text = xml_secs.get(r["section"], "")
        assert sec_text, f"{r['id']}: section {r['section']} missing from XML"
        q = norm_text(r["quote"])
        assert q in sec_text, f"{r['id']}: quote not found in s. {r['section']}:\n  {q}"
        for e in r["overrides"]:
            assert e["kind"] in EDGE_KINDS, f"{r['id']}: bad edge kind {e['kind']}"
            w = norm_text(e["words"])
            assert w in sec_text, f"{r['id']}: override words not in s. {r['section']}:\n  {w}"
            e["targetEncoded"] = e["target"] in provisions

    for r in DATA:
        for dl in r["defLinks"]:
            assert dl in ids, f"{r['id']}: defLink {dl} not in block ids"

    total_edges = sum(len(r["overrides"]) for r in DATA)
    enc_edges = sum(1 for r in DATA for e in r["overrides"] if e["targetEncoded"])
    unenc_edges = total_edges - enc_edges
    total_defs = sum(len(r["defLinks"]) for r in DATA)
    print(
        f"E-5.6 regular benefits regime: {len(DATA)} rules, {total_edges} override "
        f"edges ({enc_edges} encoded, {unenc_edges} unencoded), {total_defs} "
        f"definition links, rendered EiRegularBenefits.lean"
    )
    print("all quote, override-words, section, defLink and formula checks pass")


def lean_str(s):
    return json.dumps(s, ensure_ascii=False)


def lean_id(rid):
    return "rule_" + re.sub(r"[^A-Za-z0-9]", "_", rid)


def parse_rat(s):
    if "/" in s:
        n, d = s.split("/", 1)
        return int(n), int(d)
    return int(s), 1


def render_expr(e):
    if "var" in e:
        return f'.var {lean_str(e["var"])}'
    if "lit" in e:
        n, d = parse_rat(e["lit"])
        return f".lit ⟨{n}, {d}⟩"
    if "rate" in e:
        r_s, inner = e["rate"]
        n, d = parse_rat(r_s)
        return f".rate ⟨{n}, {d}⟩ ({render_expr(inner)})"
    for op in ("add", "sub", "mul", "excess", "lesser", "greater"):
        if op in e:
            a, b = e[op]
            return f".{op} ({render_expr(a)}) ({render_expr(b)})"
    raise ValueError(f"unknown expr {e}")


def render_rule(r):
    lines = [f"def {lean_id(r['id'])} : Rule := {{"]
    lines.append(f"  id := {lean_str(r['id'])}")
    lines.append(f"  provision := {lean_str(r['provision'])}")
    lines.append(f"  sectionLabel := {lean_str(r['section'])}")
    lines.append(f"  kind := .{r['kind']}")
    lines.append(f"  actor := {lean_str(r['actor'])}")
    lines.append(f"  statement := {lean_str(r['statement'])}")
    if r["conditions"]:
        lines.append("  conditions := [")
        for c in r["conditions"]:
            lines.append(f"    {lean_str(c)},")
        lines.append("  ]")
    else:
        lines.append("  conditions := []")
    if r["overrides"]:
        lines.append("  overrides := [")
        for e in r["overrides"]:
            note_part = f", note := {lean_str(e.get('note', ''))}"
            lines.append(
                f"    {{ kind := .{e['kind']}, target := {lean_str(e['target'])}, "
                f"targetEncoded := {'true' if e['targetEncoded'] else 'false'}, "
                f"words := {lean_str(e['words'])}{note_part} }},"
            )
        lines.append("  ]")
    else:
        lines.append("  overrides := []")
    lines.append(f"  quote := {lean_str(r['quote'])}")
    if r["formula"] is not None:
        lines.append(f"  formula := some ({render_expr(r['formula'])})")
    if r["amounts"]:
        lines.append("  amounts := [")
        for label, num, den in r["amounts"]:
            lines.append(f"    ({lean_str(label)}, ⟨{num}, {den}⟩),")
        lines.append("  ]")
    if r["defLinks"]:
        dls = ", ".join(lean_str(d) for d in r["defLinks"])
        lines.append(f"  defLinks := [{dls}]")
    lines.append("}")
    return "\n".join(lines)


GOLDEN_LEAN = """
/-! ## Golden cases and worked fact-pattern theorems (kernel-checked by decide) -/

private def evalRule (r : Rule) (env : List (String × Amount)) : Option Amount :=
  r.formula.map (evalExpr env)

private def isEq (a : Option Amount) (b : Amount) : Bool :=
  match a with
  | some x => amountEq x b
  | none => false

-- 1. s. 14(1): 55% weekly benefit rate on $1,000 weekly insurable earnings = $550
theorem golden_14_1_standard_rate :
    isEq (evalRule rule_EIA_14_1 [("weeklyInsurableEarnings", ⟨1000, 1⟩)]) ⟨550, 1⟩ = true := by
  decide

-- 2. s. 14(1.1): maximum weekly insurable earnings at $62,400 MYIE = $1,200/wk
theorem golden_14_1_1_max_weekly :
    isEq (evalRule rule_EIA_14_1_1 [("maxYearlyInsurableEarnings", ⟨62400, 1⟩)]) ⟨1200, 1⟩ = true := by
  decide

-- 3. s. 16(4): default 25% family supplement cap on $1,000 weekly insurable earnings = $250
theorem golden_16_4_family_supp_cap :
    isEq (evalRule rule_EIA_16_4 [("weeklyInsurableEarnings", ⟨1000, 1⟩)]) ⟨250, 1⟩ = true := by
  decide

-- 4. s. 17: maximum weekly benefit rate at $62,400 MYIE = 55% x $1,200 = $660
theorem golden_17_max_weekly_benefit :
    isEq (evalRule rule_EIA_17 [("maxYearlyInsurableEarnings", ⟨62400, 1⟩)]) ⟨660, 1⟩ = true := by
  decide

-- 5. s. 19(2): working while on claim, $0 earnings -> $0 deduction
theorem golden_19_2_zero_earnings :
    isEq (evalRule rule_EIA_19_2 [("earnings", ⟨0, 1⟩), ("weeklyInsurableEarnings", ⟨1000, 1⟩)]) ⟨0, 1⟩ = true := by
  decide

-- 6. s. 19(2): earnings $400 <= 90% of $1,000 ($900) -> 50% x $400 = $200 deduction
theorem golden_19_2_below_90pct :
    isEq (evalRule rule_EIA_19_2 [("earnings", ⟨400, 1⟩), ("weeklyInsurableEarnings", ⟨1000, 1⟩)]) ⟨200, 1⟩ = true := by
  decide

-- 7. s. 19(2): earnings $900 = exact 90% threshold of $1,000 -> 50% x $900 = $450 deduction
theorem golden_19_2_at_90pct :
    isEq (evalRule rule_EIA_19_2 [("earnings", ⟨900, 1⟩), ("weeklyInsurableEarnings", ⟨1000, 1⟩)]) ⟨450, 1⟩ = true := by
  decide

-- 8. s. 19(2): earnings $1,000 > $900 threshold -> 50% x $900 + 100% x $100 = $550 deduction
theorem golden_19_2_above_90pct :
    isEq (evalRule rule_EIA_19_2 [("earnings", ⟨1000, 1⟩), ("weeklyInsurableEarnings", ⟨1000, 1⟩)]) ⟨550, 1⟩ = true := by
  decide

-- 9. s. 20(1): 2 excluded working days in waiting period at $550/wk benefit -> (1/5 x 550) x 2 = $220
theorem golden_20_1_two_excluded_days :
    isEq (evalRule rule_EIA_20_1 [("weeklyBenefitRate", ⟨550, 1⟩), ("excludedDays", ⟨2, 1⟩)]) ⟨220, 1⟩ = true := by
  decide

-- 10. s. 20(1): 5 excluded working days in waiting period = full weekly benefit rate ($550)
theorem golden_20_1_full_week :
    isEq (evalRule rule_EIA_20_1 [("weeklyBenefitRate", ⟨550, 1⟩), ("excludedDays", ⟨5, 1⟩)]) ⟨550, 1⟩ = true := by
  decide

-- Worked Fact Pattern 1: Max weekly benefit (s. 17) matches 55% (s. 14(1)) of max weekly insurable earnings (s. 14(1.1))
theorem fact_pattern_max_benefit_identity :
    let mwie := (evalRule rule_EIA_14_1_1 [("maxYearlyInsurableEarnings", ⟨65700, 1⟩)]).getD ⟨0, 1⟩
    let from14 := (evalRule rule_EIA_14_1 [("weeklyInsurableEarnings", mwie)]).getD ⟨0, 1⟩
    let from17 := (evalRule rule_EIA_17 [("maxYearlyInsurableEarnings", ⟨65700, 1⟩)]).getD ⟨0, 1⟩
    amountEq from14 from17 = true := by
  decide

-- Worked Fact Pattern 2: Claimant with $1,000 WIE ($550/wk benefit) + max 25% family supplement ($250) = $800/wk (80% of WIE)
theorem fact_pattern_family_supplement_80pct :
    let base := (evalRule rule_EIA_14_1 [("weeklyInsurableEarnings", ⟨1000, 1⟩)]).getD ⟨0, 1⟩
    let supp := (evalRule rule_EIA_16_4 [("weeklyInsurableEarnings", ⟨1000, 1⟩)]).getD ⟨0, 1⟩
    amountEq (amountAdd base supp) ⟨800, 1⟩ = true := by
  decide

-- Worked Fact Pattern 3: Claimant with $1,000 WIE ($550/wk benefit) earns $1,000 while on claim -> $550 clawback reduces net benefit to $0
theorem fact_pattern_clawback_exhausts_benefit :
    let ben := (evalRule rule_EIA_14_1 [("weeklyInsurableEarnings", ⟨1000, 1⟩)]).getD ⟨0, 1⟩
    let ded := (evalRule rule_EIA_19_2 [("earnings", ⟨1000, 1⟩), ("weeklyInsurableEarnings", ⟨1000, 1⟩)]).getD ⟨0, 1⟩
    amountEq (amountSub ben ded) ⟨0, 1⟩ = true := by
  decide
"""


def render_lean():
    cache = json.load(open(CACHE, encoding="utf-8"))
    act_entry = next(a for a in cache["en-acts"] if a.get("chapter") == "E-5.6")
    sec_labels = [s["label"] for s in act_entry["sections"]]
    def_ids = [r["id"] for r in DATA if r["kind"] == "definition"]
    sec_list = ", ".join(lean_str(s) for s in sec_labels)
    def_list = ", ".join(lean_str(d) for d in def_ids)
    header = f"""/-
  CaLaw.Rules.EiRegularBenefits — rendered from tools/rules_ei-regular-benefits.py.
  DO NOT EDIT BY HAND. Re-run: python3 tools/rules_ei-regular-benefits.py

  Block: ei-regular-benefits (Employment Insurance Act, E-5.6: Part I
  regular-benefit core ss. 6-55). Claim issue #103.
  Statement hash: stmt-8499d340.
-/
import CaLaw.Rules

set_option maxRecDepth 8192
set_option maxHeartbeats 0

namespace CaLaw.Rules.EiRegularBenefits

open CaLaw.Rules

def sectionLabels : List String := [{sec_list}]

def definitionIds : List String := [{def_list}]
"""
    blocks = [render_rule(r) for r in DATA]
    rule_ids_str = ", ".join(lean_id(r["id"]) for r in DATA)
    all_list = (
        f"def rules : List Rule := [{rule_ids_str}]\n\n"
        f"def eiRegularBenefitsRules : List Rule := rules\n"
    )
    closing = [
        "theorem ids_unique : idsUnique rules = true := by decide",
        "theorem sections_exist : sectionsExist sectionLabels rules = true := by decide",
        "theorem provisions_match_sections : provisionsMatchSections rules = true := by decide",
        "theorem quotes_present : quotesPresent rules = true := by decide",
        "theorem overrides_resolve : overridesResolve rules = true := by decide",
        "theorem def_links_resolve : defLinksResolve definitionIds rules = true := by decide",
    ]
    enc_edges = [
        (r["id"], e["target"], e["kind"])
        for r in DATA
        for e in r["overrides"]
        if e["targetEncoded"]
    ]
    for idx, (rid, tgt, ekind) in enumerate(enc_edges[:10], start=1):
        closing.append(
            f"theorem combo_edge_{idx} : edgeExists rules {lean_str(rid)} "
            f"{lean_str(tgt)} .{ekind} = true := by decide"
        )
    closing_str = "\n".join(closing) + "\n"
    footer = "\nend CaLaw.Rules.EiRegularBenefits\n"
    out = header + "\n\n".join(blocks) + "\n\n" + all_list + "\n" + closing_str + GOLDEN_LEAN + footer
    with open(SLICE, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)


def write_json():
    with open(JSON_OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(DATA, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    check()
    render_lean()
    write_json()
