#!/usr/bin/env python3
"""Rules layer block: Capital Cost Allowance (Income Tax Act, I-3.3:
s. 20(1)(a), s. 20(16)-(16.1), s. 13 recapture, replacement property,
change of use, assistance reduction, UCC/depreciable property/proceeds
definitions, available-for-use, and goodwill; Income Tax Regulations,
C.R.C., c. 945: Reg 1100 rates and major Schedule II classes, half-year /
AIIP adjustment Reg 1100(2), short taxation year Reg 1100(3), rental and
leasing restrictions Reg 1100(11)/(15), separate classes Reg 1101(1), and
excluded property / land Reg 1102(1)-(2)).

Block id: ita-cca (docs/rules-blocks.json). Claim issue #82.
Statement hash: stmt-264e53ef.

Depends on: pilot-ita (which encoded the s. 20(1) chapeau and s. 18(1)(b)
capital prohibition). This block encodes the CCA regime under s. 20(1)(a),
s. 13, s. 20(16)-(16.1), and Part XI / Schedule II of the Income Tax
Regulations.

Named gaps (definitions and provisions outside this slice):
- External ITA definitions: s. 248(1) (taxpayer, person, property, capital
  cost, prescribed, passenger vehicle, former business property, fair market
  value); s. 70(13) (change-of-use on death); s. 80 (debt forgiveness);
  ss. 127(5)-(6), 127.44-127.491 (ITCs); s. 37 (SR&ED, in ita-sred);
  s. 12(1)(u), 56(1)(s), 65, 79; s. 251 (arm's length); s. 257 (negative
  formula amounts deemed nil).
- Detailed specialized CCA sub-regimes not individually expanded: specialized
  Schedule II classes beyond the 8 core declining-balance classes encoded as
  typed rules (Classes 1, 8, 10, 12, 14.1, 50, 53, 54); straight-line classes
  (Classes 13, 14); detailed AIIP/DIEP phase-out tables in Reg 1100(2)
  paragraphs (b)-(d) and Reg 1104(3.1)/(4); Reg 1100(1.1) specified leasing
  property; Reg 1101(1ac)-(4h) specialized separate classes; ITA s. 13(4.1)-(4.3),
  (5)-(6), (7.4)-(20), (21.1)-(21.2), (30)-(33), (35)-(43).

Run: python3 tools/rules_ita-cca.py
Then: lake build CaLaw
"""

import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "src-data", "cache.json")
ITA_XML = os.path.join(ROOT, "src-data", "laws-lois-xml", "eng", "acts", "I-3.3.xml")
ITR_XML = os.path.join(
    ROOT, "src-data", "laws-lois-xml", "eng", "regulations", "C.R.C.,_c._945.xml"
)
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "CapitalCostAllowance.lean")
JSON_OUT = os.path.join(ROOT, "results", "ita-cca-rules.json")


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
    instrument="I-3.3",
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
        "_instrument": instrument,
    }


DATA = [
    # =========================================================================
    # INCOME TAX ACT (I-3.3): SECTION 20 (CCA PERMISSION & TERMINAL LOSS)
    # =========================================================================
    R(
        "ITA-20-1A",
        "20(1)(a)",
        "20",
        "permission",
        "a taxpayer computing income from a business or property",
        "Under the section 20(1) chapeau (encoded in pilot-ita, overriding "
        "paragraphs 18(1)(a), (b), and (h)), a taxpayer may deduct such part "
        "of the capital cost of property, or such amount in respect of the "
        "capital cost of property, if any, as is allowed by regulation "
        "(Part XI and Schedule II of the Income Tax Regulations).",
        [
            "The amount is allowed by regulation under Part XI of the Income "
            "Tax Regulations",
            "The property is wholly applicable (or the deducted part is "
            "reasonably regarded as applicable) to the business or property "
            "source (s. 20(1) chapeau, pilot-ita)",
        ],
        "such part of the capital cost to the taxpayer of property, or such "
        "amount in respect of the capital cost to the taxpayer of property, "
        "if any, as is allowed by regulation;",
    ),
    R(
        "ITA-20-16",
        "20(16)",
        "20",
        "duty",
        "a taxpayer who no longer owns any property of a prescribed class "
        "with a positive UCC balance",
        "Notwithstanding paragraphs 18(1)(a), 18(1)(b) and 18(1)(h) (encoded "
        "in pilot-ita), where at the end of a taxation year (a) the total of "
        "A to D.1 in the subsection 13(21) undepreciated capital cost "
        "definition exceeds the total of E to K for a prescribed class, and "
        "(b) the taxpayer no longer owns any property of that class, then in "
        "computing income for the year (c) the excess shall be deducted as a "
        "terminal loss, and (d) no amount shall be deducted for the year "
        "under paragraph 20(1)(a) for that class. Subject to the exceptions "
        "in subsection 20(16.1). The typed formula computes excess(totalAD1, "
        "totalEK).",
        [
            "At year-end, the total of A to D.1 exceeds the total of E to K "
            "in the subsection 13(21) UCC definition for the class",
            "At year-end, the taxpayer no longer owns any property of that "
            "class",
            "None of the subsection 20(16.1) exclusions applies",
        ],
        "Notwithstanding paragraphs 18(1)(a), 18(1)(b) and 18(1)(h), where at "
        "the end of a taxation year,",
        overrides=[
            E(
                "notwithstanding",
                "18(1)(a)",
                "Notwithstanding paragraphs 18(1)(a), 18(1)(b) and 18(1)(h)",
                "Terminal loss deduction overrides the general deduction "
                "prohibitions in paragraphs 18(1)(a), (b), and (h) (encoded "
                "in pilot-ita).",
            ),
            E(
                "notwithstanding",
                "18(1)(b)",
                "Notwithstanding paragraphs 18(1)(a), 18(1)(b) and 18(1)(h)",
            ),
            E(
                "notwithstanding",
                "18(1)(h)",
                "Notwithstanding paragraphs 18(1)(a), 18(1)(b) and 18(1)(h)",
            ),
            E(
                "exception",
                "20(1)(a)",
                "no amount shall be deducted for the year under paragraph "
                "20(1)(a) in respect of property of that class",
                "Paragraph 20(16)(d) bars claiming regular CCA in the year a "
                "terminal loss is deducted for the class.",
            ),
        ],
        formula={"excess": [{"var": "totalAD1"}, {"var": "totalEK"}]},
        defLinks=["ITA-13-21-DP", "ITA-13-21-UCC"],
    ),
    R(
        "ITA-20-16-1",
        "20(16.1)",
        "20",
        "applicationGate",
        "the Act",
        "Subsection 20(16) (terminal loss) does not apply (a) to a passenger "
        "vehicle with cost exceeding $20,000 (or prescribed amount, i.e., "
        "Class 10.1), (b) to a former property deemed owned under paragraph "
        "13(4.3)(a) or (b) (named gap) if within 24 months the taxpayer or a "
        "non-arm's length person acquires and holds at year-end a similar "
        "property for the same fixed place, or (c) to Class 14.1 property "
        "unless the taxpayer has ceased to carry on the business to which the "
        "class relates.",
        [
            "Applies to any of the three excluded situations in paragraphs "
            "(a), (b), or (c)"
        ],
        "Subsection (16) does not apply (a) in respect of a passenger vehicle "
        "of a taxpayer that has a cost to the taxpayer in excess of $20,000 "
        "or any other amount that is prescribed;",
        overrides=[
            E(
                "exception",
                "20(16)",
                "Subsection (16) does not apply",
                "Bars terminal loss deduction for Class 10.1 passenger "
                "vehicles, 24-month replacement fixed-place property, and "
                "Class 14.1 while the business continues.",
            )
        ],
        amounts=[
            ["$20,000 statutory passenger vehicle cost threshold", 20000, 1],
            ["24 months replacement window in paragraph (b)", 24, 1],
        ],
    ),
    # =========================================================================
    # INCOME TAX ACT (I-3.3): SECTION 13 (RECAPTURE, UCC, AVAILABLE FOR USE)
    # =========================================================================
    R(
        "ITA-13-1",
        "13(1)",
        "13",
        "duty",
        "a taxpayer whose prescribed class has a negative UCC balance at "
        "year-end",
        "If at the end of a taxation year the total of amounts E to K in the "
        "subsection 13(21) undepreciated capital cost definition for a "
        "prescribed class exceeds the total of amounts A to D.1, the excess "
        "shall be included in computing the taxpayer's income for the year "
        "(recapture of CCA). Subject to subsection 13(2) for Class 10.1 "
        "passenger vehicles. The typed formula computes excess(totalEK, "
        "totalAD1).",
        [
            "At year-end, the total of E to K exceeds the total of A to D.1 "
            "in the subsection 13(21) UCC definition for the prescribed class"
        ],
        "If, at the end of a taxation year, the total of the amounts "
        "determined for E to K in the definition undepreciated capital cost "
        "in subsection (21) in respect of a taxpayer’s depreciable property "
        "of a particular prescribed class exceeds the total of the amounts "
        "determined for A to D.1 in that definition in respect of that "
        "property, the excess shall be included in computing the taxpayer’s "
        "income of the year.",
        formula={"excess": [{"var": "totalEK"}, {"var": "totalAD1"}]},
        defLinks=["ITA-13-21-DP", "ITA-13-21-UCC"],
    ),
    R(
        "ITA-13-2",
        "13(2)",
        "13",
        "applicationGate",
        "a taxpayer disposing of a Class 10.1 passenger vehicle",
        "Notwithstanding subsection 13(1), where an excess is determined "
        "under subsection 13(1) at year-end for a passenger vehicle costing "
        "over $20,000 (or prescribed amount), unless it was designated "
        "immediate expensing property under Reg 1104(3.1) (named gap), that "
        "excess shall not be included in income for the year, but is deemed "
        "for component B of the subsection 13(21) UCC definition to have been "
        "included in income under section 13 (zeroing out the class).",
        [
            "The property is a passenger vehicle costing over $20,000 (or "
            "prescribed amount)",
            "The vehicle was not designated immediate expensing property "
            "under Reg 1104(3.1)",
        ],
        "Notwithstanding subsection 13(1), where an excess amount is "
        "determined under that subsection at the end of a taxation year in "
        "respect of a passenger vehicle having a cost to a taxpayer in excess "
        "of $20,000 or such other amount as may be prescribed",
        overrides=[
            E(
                "notwithstanding",
                "13(1)",
                "Notwithstanding subsection 13(1)",
                "Displaces recapture income inclusion for Class 10.1 "
                "passenger vehicles.",
            ),
            E(
                "exception",
                "13(1)",
                "that excess amount shall not be included in computing the "
                "taxpayer’s income for the year",
                "Bars including the Class 10.1 excess in income.",
            ),
            E(
                "deeming",
                "excess on Class 10.1 passenger vehicle, as included in "
                "income for component B of UCC in s. 13(21)",
                "shall be deemed, for the purposes of B in the definition "
                "undepreciated capital cost in subsection 13(21), to be an "
                "amount included in the taxpayer’s income for the year by "
                "reason of this section",
                "Resets the Class 10.1 UCC to nil without taxing recapture.",
            ),
        ],
        amounts=[
            ["$20,000 statutory passenger vehicle cost threshold", 20000, 1]
        ],
        defLinks=["ITA-13-21-UCC"],
    ),
    R(
        "ITA-13-4",
        "13(4)",
        "13",
        "permission",
        "a taxpayer electing to defer recapture on replacement property",
        "Where a taxpayer disposes of depreciable property that is either "
        "(a) involuntarily disposed of (proceeds in paragraph (b), (c), or "
        "(d) of the s. 13(21) proceeds of disposition definition) or (b) a "
        "former business property (s. 248(1), named gap), and elects in the "
        "return for the year a replacement property is acquired (within the "
        "later of 2nd taxation year / 24 months for involuntary dispositions, "
        "or 1st taxation year / 12 months for former business property under "
        "clause (4)(c)(ii)): (c) the amount otherwise determined for F or G in "
        "the s. 13(21) UCC definition is reduced by the lesser of (i) the "
        "excess of F or G over pre-disposition UCC and (ii) the amount used "
        "to acquire the replacement property; and (d) that reduction is "
        "deemed to be proceeds of disposition of a separate depreciable "
        "property of the same class as the replacement property with equal "
        "capital cost (reducing the replacement class's UCC via component F). "
        "Subsections 13(4.1) (replacement property definition) and "
        "13(4.2)-(4.3) (fixed-place franchises/licences) are named gaps; the "
        "lesser-of reduction in (4)(c) is carried in prose.",
        [
            "Former property is either involuntarily disposed of (s. 13(21) "
            "proceeds paras (b)-(d)) or a former business property",
            "Taxpayer acquires a replacement property within the statutory "
            "window (24 months / 12 months) and elects in the acquisition-year "
            "return",
        ],
        "Where an amount in respect of the disposition in a taxation year (in "
        "this subsection referred to as the “initial year”) of depreciable "
        "property (in this section referred to as the “former property”) of a "
        "prescribed class of a taxpayer would, but for this subsection, be "
        "the amount determined for F or G in the definition undepreciated "
        "capital cost in subsection 13(21)",
        overrides=[
            E(
                "exception",
                "13(21)",
                "would, but for this subsection, be the amount determined for "
                "F or G in the definition undepreciated capital cost in "
                "subsection 13(21)",
                "Paragraph 13(4)(c) reduces component F or G of the s. 13(21) "
                "UCC definition for the former property's class.",
            ),
            E(
                "deeming",
                "the paragraph 13(4)(c) reduction, as proceeds of disposition "
                "of a separate property of the replacement class with equal "
                "capital cost",
                "the amount of the reduction determined under paragraph "
                "13(4)(c) shall be deemed to be proceeds of disposition of a "
                "depreciable property of the taxpayer that had a capital cost "
                "equal to that amount and that was property of the same class "
                "as the replacement property",
                "Paragraph 13(4)(d) defers recapture by reducing the "
                "replacement class's UCC via component F.",
            ),
        ],
        amounts=[
            [
                "24 months involuntary replacement deadline in clause "
                "(4)(c)(ii)(A)",
                24,
                1,
            ],
            [
                "12 months former business property replacement deadline in "
                "clause (4)(c)(ii)(B)",
                12,
                1,
            ],
        ],
        defLinks=["ITA-13-21-DP", "ITA-13-21-PD", "ITA-13-21-UCC"],
    ),
    R(
        "ITA-13-7",
        "13(7)",
        "13",
        "definition",
        "a taxpayer changing the use of property between income-earning and "
        "other purposes",
        "Subject to subsection 70(13) (named gap), for paragraphs 8(1)(j) and "
        "(p), section 13, section 20, and CCA regulations: (a) on a change "
        "from income-earning to another purpose, the taxpayer is deemed to "
        "dispose of the property at FMV and reacquire it at FMV; (b) on a "
        "change from another purpose to income-earning, the taxpayer is "
        "deemed to acquire it at a capital cost equal to the lesser of FMV "
        "and cost plus 1/2 of the excess of FMV over cost less twice any "
        "s. 110.6 deduction; (c) for property regularly used partly for "
        "income-earning since acquisition, the taxpayer is deemed to acquire "
        "(and on disposition dispose of) the income-earning proportion of "
        "cost and proceeds; and (d)-(i) govern partial changes of use and "
        "non-arm's length transfers (para (d)(i) deeming carried below; "
        "detailed sub-rules in (d)(ii)-(i) are named gaps). Fair market value "
        "is a case-law judgment call (named gap).",
        [
            "Subject to subsection 70(13)",
            "Taxpayer changes use of property between income-earning and "
            "non-income-earning purposes or uses property partly for "
            "income-earning",
        ],
        "Subject to subsection 70(13), for the purposes of paragraphs 8(1)(j) "
        "and 8(1)(p), this section, section 20 and any regulations made for "
        "the purpose of paragraph 20(1)(a),",
        overrides=[
            E(
                "subjectTo",
                "70(13)",
                "Subject to subsection 70(13)",
                "Yields to subsection 70(13) (outside this block).",
            ),
            E(
                "deeming",
                "property changed from income-earning to other use, as "
                "disposed of at FMV and reacquired at FMV",
                "the taxpayer shall be deemed to have disposed of it at that "
                "later time for proceeds of disposition equal to its fair "
                "market value at that time and to have reacquired it "
                "immediately thereafter at a cost equal to that fair market "
                "value",
                "Paragraph 13(7)(a) deemed FMV disposition and reacquisition.",
            ),
            E(
                "deeming",
                "property changed from other use to income-earning, as "
                "acquired at lesser of FMV and cost plus 1/2 adjusted gain",
                "the taxpayer shall be deemed to have acquired it at that "
                "later time at a capital cost to the taxpayer equal to the "
                "lesser of",
                "Paragraph 13(7)(b) deemed capital cost on conversion to "
                "income-earning use.",
            ),
            E(
                "deeming",
                "mixed-use property since acquisition, as acquired at the "
                "income-earning proportion of capital cost",
                "the taxpayer shall be deemed to have acquired, for the "
                "purpose of gaining or producing income, the proportion of "
                "the property that the use regularly made of the property "
                "for gaining or producing income is of the whole use "
                "regularly made of the property at a capital cost to the "
                "taxpayer equal to the same proportion of the capital cost "
                "to the taxpayer of the whole property",
                "Paragraph 13(7)(c) first deeming: proportional capital cost.",
            ),
            E(
                "deeming",
                "proceeds of disposition of mixed-use property, as the "
                "income-earning proportion of total proceeds",
                "the proceeds of disposition of the proportion of the "
                "property deemed to have been acquired for gaining or "
                "producing income shall be deemed to be the same proportion "
                "of the proceeds of disposition of the whole property",
                "Paragraph 13(7)(c) second deeming: proportional proceeds.",
            ),
            E(
                "deeming",
                "increase in income-earning use of mixed-use property, as "
                "acquisition of depreciable property",
                "the taxpayer shall be deemed to have acquired at that time "
                "depreciable property of that class at a capital cost equal "
                "to the total of",
                "Paragraph 13(7)(d)(i) deemed acquisition on increased "
                "income-earning use.",
            ),
        ],
        amounts=[
            ["1/2 inclusion of accrued gain in paragraph (b)", 1, 2],
            ["twice (2x) s. 110.6 deduction in clause (b)(ii)(B)(III)", 2, 1],
        ],
        defLinks=["ITA-13-21-DP", "ITA-13-21-PD"],
    ),
    R(
        "ITA-13-7-1",
        "13(7.1)",
        "13",
        "definition",
        "a taxpayer receiving government assistance or claiming investment "
        "tax credits for depreciable property",
        "Where section 80 applied to reduce capital cost, or the taxpayer "
        "deducted an ITC under subsections 127(5)/(6) or 127.44–127.491, or "
        "received or is entitled to receive government assistance (other than "
        "excluded items in paragraphs (a)-(b.2)) for depreciable property, "
        "the property's capital cost at any time is deemed to be the amount, "
        "if any, by which (c) original capital cost plus (d) repaid "
        "assistance before disposition exceeds (e)-(g) the total of prior "
        "ITCs, assistance received/receivable, and section 80 reductions. "
        "The typed formula computes excess(cost + repaidAssist, "
        "totalReductions).",
        [
            "Section 80 applied, an eligible ITC was deducted, or government "
            "assistance (other than paras (a)-(b.2)) was received or became "
            "receivable for the depreciable property"
        ],
        "the capital cost of the property to the taxpayer at any particular "
        "time shall be deemed to be the amount, if any, by which the total of",
        overrides=[
            E(
                "deeming",
                "capital cost of depreciable property receiving government "
                "assistance or ITCs, as net excess over reductions",
                "the capital cost of the property to the taxpayer at any "
                "particular time shall be deemed to be the amount, if any, by "
                "which the total of",
                "Reduces capital cost by government assistance, ITCs, and "
                "s. 80 debt forgiveness, floored at zero.",
            )
        ],
        formula={
            "excess": [
                {"add": [{"var": "cost"}, {"var": "repaidAssist"}]},
                {"var": "totalReductions"},
            ]
        },
        defLinks=["ITA-13-21-DP"],
    ),
    R(
        "ITA-13-7-2",
        "13(7.2)",
        "13",
        "definition",
        "a beneficiary of a trust or member of a partnership receiving public "
        "assistance for trust/partnership depreciable property",
        "For subsection 13(7.1), where a beneficiary of a trust or member of "
        "a partnership receives or is entitled to receive public assistance "
        "reasonably considered to be for depreciable property of the trust or "
        "partnership, that assistance is deemed received at that time by the "
        "trust or partnership.",
        [
            "A trust beneficiary or partnership member receives or is "
            "entitled to receive public assistance reasonably relating to "
            "depreciable property of the trust or partnership"
        ],
        "the amount of the assistance that may reasonably be considered to be "
        "in respect of, or for the acquisition of, depreciable property of "
        "the trust or partnership shall be deemed to have been received at "
        "that time by the trust or partnership",
        overrides=[
            E(
                "deeming",
                "public assistance received by a beneficiary or partner, as "
                "received by the trust or partnership for s. 13(7.1)",
                "shall be deemed to have been received at that time by the "
                "trust or partnership, as the case may be, as assistance from "
                "the government, municipality or other public authority for "
                "the acquisition of depreciable property",
                "Prevents avoiding s. 13(7.1) by routing assistance to a "
                "beneficiary or partner.",
            )
        ],
        defLinks=["ITA-13-21-DP"],
    ),
    R(
        "ITA-13-21-DP",
        "13(21)",
        "13",
        "definition",
        "the Act",
        "In section 13, 'depreciable property' of a taxpayer as of any time "
        "in a taxation year means property acquired by the taxpayer in "
        "respect of which the taxpayer has been allowed, or would (if owned "
        "at year-end and reading the Act without subsection 13(26)) be "
        "entitled to, a deduction under paragraph 20(1)(a) in computing "
        "income for that year or a preceding taxation year.",
        [],
        "depreciable property of a taxpayer as of any time in a taxation year "
        "means property acquired by the taxpayer in respect of which the "
        "taxpayer has been allowed, or would, if the taxpayer owned the "
        "property at the end of the year and this Act were read without "
        "reference to subsection 13(26), be entitled to, a deduction under "
        "paragraph 20(1)(a) in computing income for that year or a preceding "
        "taxation year;",
    ),
    R(
        "ITA-13-21-PD",
        "13(21)",
        "13",
        "definition",
        "the Act",
        "In section 13, 'proceeds of disposition' of property includes (a) "
        "sale price, (b) compensation for property unlawfully taken, (c) "
        "compensation or insurance for loss or destruction, (d) compensation "
        "or sale price on expropriation/statutory taking, (e) compensation "
        "for injurious affection, (f) compensation or insurance for damage "
        "(except to the extent expended on repairs within a reasonable time), "
        "(g) mortgage/hypothec debt reduction plus cash on foreclosure sale, "
        "and (h) section 79 inclusions (named gap).",
        [],
        "proceeds of disposition of property includes (a) the sale price of "
        "property that has been sold,",
    ),
    R(
        "ITA-13-21-UCC",
        "13(21)",
        "13",
        "definition",
        "the Act",
        "In section 13, 'undepreciated capital cost' to a taxpayer of "
        "depreciable property of a prescribed class as of any time means the "
        "amount determined by the formula (A + B + C + D + D.1) − (E + E.1 + "
        "E.2 + F + G + H + I + J + K), where A is capital cost of class "
        "property acquired before that time, B is prior recapture under s. "
        "13, C–D.1 are post-disposition repaid assistance/inducements and "
        "countervailing duties, E is prior depreciation allowed, E.1–E.2 are "
        "terminal losses and Class 14.1 adjustments, F is lesser of proceeds "
        "of disposition and capital cost on each disposition before that "
        "time, and G–K are replacement-property, ITC, assistance, and "
        "countervailing-duty refunds. The typed formula computes totalAD1 − "
        "totalEK directly as written; negative balances trigger recapture "
        "under s. 13(1).",
        [],
        "undepreciated capital cost to a taxpayer of depreciable property of "
        "a prescribed class as of any time means the amount determined by the "
        "formula (A + B + C + D + D.1) − (E + E.1 + E.2 + F + G + H + I + J "
        "+ K)",
        formula={"sub": [{"var": "totalAD1"}, {"var": "totalEK"}]},
        defLinks=["ITA-13-21-DP", "ITA-13-21-PD"],
    ),
    R(
        "ITA-13-26",
        "13(26)",
        "13",
        "prohibition",
        "a taxpayer calculating UCC for paragraph 20(1)(a) CCA",
        "In applying the subsection 13(21) UCC definition for paragraph "
        "20(1)(a) and CCA regulations, no amount shall be included in UCC in "
        "respect of the capital cost of a property (other than a certified "
        "production defined by regulation, named gap) before the time the "
        "property is considered to have become available for use by the "
        "taxpayer (under subsections 13(27)-(29)).",
        [
            "The property is not a certified production defined by regulation",
            "The property has not yet become available for use under "
            "subsections 13(27)-(29)",
        ],
        "no amount shall be included in calculating the undepreciated capital "
        "cost to the taxpayer of depreciable property of a prescribed class "
        "in respect of the capital cost to the taxpayer of a property of that "
        "class (other than property that is a certified production, as "
        "defined by regulations made for the purpose of paragraph 20(1)(a)) "
        "before the time the property is considered to have become available "
        "for use by the taxpayer.",
        overrides=[
            E(
                "exception",
                "13(21)",
                "no amount shall be included in calculating the undepreciated "
                "capital cost to the taxpayer of depreciable property of a "
                "prescribed class in respect of the capital cost to the "
                "taxpayer of a property of that class",
                "Defers adding capital cost to component A of UCC until the "
                "property becomes available for use.",
            )
        ],
        defLinks=["ITA-13-21-DP", "ITA-13-21-UCC", "ITA-13-27", "ITA-13-28"],
    ),
    R(
        "ITA-13-27",
        "13(27)",
        "13",
        "definition",
        "the Act",
        "For subsection 13(26) and subject to subsection 13(29), property "
        "other than a building becomes available for use at the earliest of: "
        "(a) first use for earning income, (b) immediately after the start of "
        "the first taxation year beginning more than 357 days after the end "
        "of the acquisition year (two-year rolling rule), (c) immediately "
        "before disposition, (d) when delivered/made available and capable of "
        "producing a commercially saleable product or service, (e) air or "
        "water pollution prevention/reduction property, (f) public "
        "corporation GAAP depreciation timing, (g) farming or fishing "
        "property, and (h)+ motor vehicles/trailers and further specialized "
        "rules (summarized/named gaps).",
        ["Property is depreciable property other than a building"],
        "For the purposes of subsection 13(26) and subject to subsection "
        "13(29), property (other than a building or part thereof) acquired by "
        "a taxpayer shall be considered to have become available for use by "
        "the taxpayer at the earliest of",
        overrides=[
            E(
                "subjectTo",
                "13(29)",
                "subject to subsection 13(29)",
                "Long-term project election in subsection 13(29) can override "
                "the general available-for-use timing.",
            )
        ],
        amounts=[
            ["357 days after end of acquisition year (2-year rule)", 357, 1]
        ],
    ),
    R(
        "ITA-13-28",
        "13(28)",
        "13",
        "definition",
        "the Act",
        "For subsection 13(26) and subject to subsection 13(29), a building "
        "(or part thereof) becomes available for use at the earliest of: (a) "
        "when all or substantially all of the building is first used for its "
        "acquired purpose, (b) when construction is complete, (c) immediately "
        "after the start of the first taxation year beginning more than 357 "
        "days after the end of the acquisition year, (d) immediately before "
        "disposition, and (e) acquisition time for qualifying replacement "
        "buildings; a renovation, alteration, or addition is treated as a "
        "separate building.",
        ["Property is a building or part thereof"],
        "For the purposes of subsection 13(26) and subject to subsection "
        "13(29), property that is a building or part thereof of a taxpayer "
        "shall be considered to have become available for use by the taxpayer "
        "at the earliest of",
        overrides=[
            E(
                "subjectTo",
                "13(29)",
                "subject to subsection 13(29)",
                "Long-term project election in subsection 13(29) can override "
                "building available-for-use timing.",
            )
        ],
        amounts=[
            ["357 days after end of acquisition year (2-year rule)", 357, 1]
        ],
    ),
    R(
        "ITA-13-29",
        "13(29)",
        "13",
        "permission",
        "a taxpayer electing on long-term project depreciable property",
        "Where depreciable property is acquired as part of a long-term "
        "project and has not otherwise become available for use at the end of "
        "an inclusion year, the taxpayer may elect in prescribed form to "
        "treat a portion of the property's capital cost (up to the excess of "
        "eligible pre-357-day project costs over prior elected amounts, "
        "excluding rental buildings) as available for use in the inclusion "
        "year.",
        [
            "The property can reasonably be considered part of the project "
            "and has not otherwise become available for use",
            "Taxpayer files an election in prescribed form with the return "
            "for the particular year",
        ],
        "if the taxpayer so elects in prescribed form filed with the "
        "taxpayer’s return of income under this Part for the particular year, "
        "that particular portion of the property the capital cost of which "
        "does not exceed the amount, if any, by which",
        amounts=[
            ["357 days before beginning of inclusion year", 357, 1]
        ],
        defLinks=["ITA-13-21-DP"],
    ),
    R(
        "ITA-13-34",
        "13(34)",
        "13",
        "definition",
        "a taxpayer carrying on a business with goodwill (Class 14.1)",
        "Where a taxpayer carries on a business: (a) there is deemed to be a "
        "single goodwill property for the business; (b) acquired goodwill is "
        "added to that single goodwill property's cost; (c) on a partial "
        "disposition of business goodwill while continuing the business, the "
        "taxpayer is deemed to dispose of a portion of the goodwill property "
        "having a cost equal to the lesser of the goodwill property's cost "
        "and the goodwill proceeds, reducing the goodwill property's cost "
        "accordingly; and (d) simultaneous dispositions are ordered as "
        "designated by the taxpayer or the Minister.",
        ["Taxpayer carries on a particular business"],
        "Where a taxpayer carries on a particular business, (a) there is "
        "deemed to be a single goodwill property in respect of the particular "
        "business;",
        overrides=[
            E(
                "deeming",
                "goodwill of a business, as a single goodwill property",
                "there is deemed to be a single goodwill property in respect "
                "of the particular business",
                "Paragraph 13(34)(a) consolidates business goodwill into one "
                "Class 14.1 asset.",
            ),
            E(
                "deeming",
                "partial disposition of business goodwill, as disposition of "
                "a portion with cost equal to lesser of cost and proceeds",
                "the taxpayer is deemed to dispose at that time of a portion "
                "of the goodwill property in respect of the particular "
                "business having a cost equal to the lesser of the cost of "
                "the goodwill property in respect of the particular business "
                "otherwise determined and the portion of the proceeds "
                "attributable to goodwill",
                "Paragraph 13(34)(c)(i) fixes deemed cost on partial goodwill "
                "disposition.",
            ),
        ],
        defLinks=["ITA-13-21-PD"],
    ),
    # =========================================================================
    # INCOME TAX REGULATIONS (C.R.C., c. 945): PART XI (REG 1100, 1101, 1102)
    # =========================================================================
    R(
        "ITR-1100-1-A",
        "1100(1)(a)",
        "1100",
        "permission",
        "a taxpayer claiming declining-balance CCA on Schedule II classes",
        "For paragraphs 8(1)(j) and (p) and 20(1)(a) of the Act, subject to "
        "subsection 1100(2) (half-year / AIIP adjustment), a taxpayer may "
        "claim such amount in respect of property of each declining-balance "
        "class listed in paragraph 1100(1)(a) not exceeding the prescribed "
        "percentage of the class's undepreciated capital cost at year-end. "
        "Eight core Schedule II classes are encoded as typed formula rules "
        "below (Classes 1, 8, 10, 12, 14.1, 50, 53, 54); remaining "
        "specialized Schedule II classes in paragraph (1)(a) and straight-line "
        "paragraphs (1)(b)-(zf) are named gaps.",
        ["Subject to subsection 1100(2) half-year / AIIP adjustment"],
        "subject to subsection (2), such amount as the taxpayer may claim in "
        "respect of property of each of the following classes in Schedule II "
        "not exceeding in respect of property",
        overrides=[
            E(
                "subjectTo",
                "1100(2)",
                "subject to subsection (2)",
                "Declining-balance CCA under paragraph 1100(1)(a) is subject "
                "to the subsection 1100(2) half-year / AIIP UCC adjustment.",
            )
        ],
        defLinks=["ITA-13-21-UCC", "ITR-1100-2"],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-1-A-I",
        "1100(1)(a)(i)",
        "1100",
        "permission",
        "a taxpayer claiming CCA on Class 1 property (buildings)",
        "Under subparagraph 1100(1)(a)(i), a taxpayer may claim up to 4 per "
        "cent of the adjusted undepreciated capital cost of Class 1 property "
        "(most buildings acquired after 1987). The typed formula computes "
        "lesser(claim, 4% x ucc).",
        ["Property belongs to Class 1 of Schedule II"],
        "(i) of Class 1, 4 per cent,",
        formula={"lesser": [{"var": "claim"}, {"rate": ["4/100", {"var": "ucc"}]}]},
        amounts=[["Class 1 CCA rate (4 per cent)", 4, 100]],
        defLinks=["ITA-13-21-UCC", "ITR-1100-2"],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-1-A-VIII",
        "1100(1)(a)(viii)",
        "1100",
        "permission",
        "a taxpayer claiming CCA on Class 8 property (general equipment)",
        "Under subparagraph 1100(1)(a)(viii), a taxpayer may claim up to 20 "
        "per cent of the adjusted undepreciated capital cost of Class 8 "
        "property (tangible capital property not included in another class). "
        "The typed formula computes lesser(claim, 20% x ucc).",
        ["Property belongs to Class 8 of Schedule II"],
        "(viii) of Class 8, 20 per cent,",
        formula={
            "lesser": [{"var": "claim"}, {"rate": ["20/100", {"var": "ucc"}]}]
        },
        amounts=[["Class 8 CCA rate (20 per cent)", 20, 100]],
        defLinks=["ITA-13-21-UCC", "ITR-1100-2"],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-1-A-X",
        "1100(1)(a)(x)",
        "1100",
        "permission",
        "a taxpayer claiming CCA on Class 10 property (general motor "
        "vehicles)",
        "Under subparagraph 1100(1)(a)(x), a taxpayer may claim up to 30 per "
        "cent of the adjusted undepreciated capital cost of Class 10 property "
        "(automotive equipment and general motor vehicles). The typed formula "
        "computes lesser(claim, 30% x ucc).",
        ["Property belongs to Class 10 of Schedule II"],
        "(x) of Class 10, 30 per cent,",
        formula={
            "lesser": [{"var": "claim"}, {"rate": ["30/100", {"var": "ucc"}]}]
        },
        amounts=[["Class 10 CCA rate (30 per cent)", 30, 100]],
        defLinks=["ITA-13-21-UCC", "ITR-1100-2"],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-1-A-XII",
        "1100(1)(a)(xii)",
        "1100",
        "permission",
        "a taxpayer claiming CCA on Class 12 property (tools, software)",
        "Under subparagraph 1100(1)(a)(xii), a taxpayer may claim up to 100 "
        "per cent of the adjusted undepreciated capital cost of Class 12 "
        "property (small tools under $500, application software, chinaware, "
        "etc.). The typed formula computes lesser(claim, 100% x ucc).",
        ["Property belongs to Class 12 of Schedule II"],
        "(xii) of Class 12, 100 per cent,",
        formula={
            "lesser": [{"var": "claim"}, {"rate": ["100/100", {"var": "ucc"}]}]
        },
        amounts=[["Class 12 CCA rate (100 per cent)", 100, 100]],
        defLinks=["ITA-13-21-UCC", "ITR-1100-2"],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-1-A-XII-1",
        "1100(1)(a)(xii.1)",
        "1100",
        "permission",
        "a taxpayer claiming CCA on Class 14.1 property (goodwill and "
        "eligible capital)",
        "Under subparagraph 1100(1)(a)(xii.1), a taxpayer may claim up to 5 "
        "per cent of the adjusted undepreciated capital cost of Class 14.1 "
        "property (goodwill and unlimited-life intangibles). The typed "
        "formula computes lesser(claim, 5% x ucc).",
        ["Property belongs to Class 14.1 of Schedule II"],
        "(xii.1) of Class 14.1, 5 per cent,",
        formula={"lesser": [{"var": "claim"}, {"rate": ["5/100", {"var": "ucc"}]}]},
        amounts=[["Class 14.1 CCA rate (5 per cent)", 5, 100]],
        defLinks=["ITA-13-21-UCC", "ITR-1100-2"],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-1-A-XXXVI",
        "1100(1)(a)(xxxvi)",
        "1100",
        "permission",
        "a taxpayer claiming CCA on Class 50 property (computer hardware)",
        "Under subparagraph 1100(1)(a)(xxxvi), a taxpayer may claim up to 55 "
        "per cent of the adjusted undepreciated capital cost of Class 50 "
        "property (general-purpose electronic data-processing equipment and "
        "systems software). The typed formula computes lesser(claim, 55% x "
        "ucc).",
        ["Property belongs to Class 50 of Schedule II"],
        "(xxxvi) of Class 50, 55 per cent,",
        formula={
            "lesser": [{"var": "claim"}, {"rate": ["55/100", {"var": "ucc"}]}]
        },
        amounts=[["Class 50 CCA rate (55 per cent)", 55, 100]],
        defLinks=["ITA-13-21-UCC", "ITR-1100-2"],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-1-A-XXXIX",
        "1100(1)(a)(xxxix)",
        "1100",
        "permission",
        "a taxpayer claiming CCA on Class 53 property (manufacturing and "
        "processing equipment)",
        "Under subparagraph 1100(1)(a)(xxxix), a taxpayer may claim up to 50 "
        "per cent of the adjusted undepreciated capital cost of Class 53 "
        "property (manufacturing and processing machinery and equipment "
        "acquired after 2015 and before 2026). The typed formula computes "
        "lesser(claim, 50% x ucc).",
        ["Property belongs to Class 53 of Schedule II"],
        "(xxxix) of Class 53, 50 per cent,",
        formula={
            "lesser": [{"var": "claim"}, {"rate": ["50/100", {"var": "ucc"}]}]
        },
        amounts=[["Class 53 CCA rate (50 per cent)", 50, 100]],
        defLinks=["ITA-13-21-UCC", "ITR-1100-2"],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-1-A-XL",
        "1100(1)(a)(xl)",
        "1100",
        "permission",
        "a taxpayer claiming CCA on Class 54 property (zero-emission "
        "vehicles)",
        "Under subparagraph 1100(1)(a)(xl), a taxpayer may claim up to 30 per "
        "cent of the adjusted undepreciated capital cost of Class 54 property "
        "(zero-emission passenger vehicles). The typed formula computes "
        "lesser(claim, 30% x ucc).",
        ["Property belongs to Class 54 of Schedule II"],
        "(xl) of Class 54, 30 per cent,",
        formula={
            "lesser": [{"var": "claim"}, {"rate": ["30/100", {"var": "ucc"}]}]
        },
        amounts=[["Class 54 CCA rate (30 per cent)", 30, 100]],
        defLinks=["ITA-13-21-UCC", "ITR-1100-2"],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-2",
        "1100(2)",
        "1100",
        "definition",
        "the Act",
        "Half-year rule and Accelerated Investment Incentive (AIIP) "
        "adjustment: the CCA deductible under subsection 1100(1) is "
        "determined as if year-end UCC (before current-year CCA) were "
        "adjusted by adding the positive or negative amount A(B) + A.1(B.1) "
        "− 0.5(C), where A and A.1 are class/year multipliers for AIIP / "
        "clean-tech / ZEV additions B and B.1 (detailed phase-out tables in "
        "paragraphs (a)-(g) for A and corresponding paragraphs for A.1 are "
        "named gaps), and C is net non-AIIP additions for the year (so when "
        "A = A.1 = 0, the adjustment is −0.5(C), the classic half-year rule). "
        "The typed formula computes A*B + A1*B1 − 0.5*C directly as written.",
        [],
        "The amount that a taxpayer may deduct for a taxation year under "
        "subsection (1) in respect of property of a class in Schedule II is "
        "to be determined as if the undepreciated capital cost to the "
        "taxpayer at the end of the taxation year (before making any "
        "deduction under subsection (1) for the taxation year) of property of "
        "the class were adjusted by adding the positive or negative amount "
        "determined by the formula A(B) + A.1(B.1) − 0.5(C)",
        formula={
            "sub": [
                {
                    "add": [
                        {"mul": [{"var": "A"}, {"var": "B"}]},
                        {"mul": [{"var": "A1"}, {"var": "B1"}]},
                    ]
                },
                {"rate": ["1/2", {"var": "C"}]},
            ]
        },
        amounts=[["0.5 half-year reduction factor on net additions C", 1, 2]],
        defLinks=["ITA-13-21-UCC"],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-3",
        "1100(3)",
        "1100",
        "prohibition",
        "a taxpayer with a taxation year shorter than 12 months",
        "Where a taxation year is less than 12 months, the CCA allowed under "
        "section 1100 (other than subsection (0.1) and listed straight-line / "
        "unit-of-production paragraphs) shall not exceed the proportion of "
        "the maximum otherwise allowable that the number of days in the "
        "taxation year is of 365. The typed formula computes maxCca x "
        "(days / 365).",
        [
            "The taxation year is less than 12 months",
            "Excludes subsection (0.1) and paragraphs (1)(c), (e), (f), (g), "
            "(m), (w), (x), (y), (ya) and (ze)",
        ],
        "Where a taxation year is less than 12 months, the amount allowed as "
        "a deduction under this section, other than under subsection (0.1) "
        "and any of paragraphs (1)(c), (e), (f), (g), (m), (w), (x), (y), "
        "(ya) and (ze), shall not exceed that proportion of the maximum amount "
        "otherwise allowable that the number of days in the taxation year is "
        "of 365.",
        overrides=[
            E(
                "exception",
                "1100(1)(a)",
                "the amount allowed as a deduction under this section, other "
                "than under subsection (0.1) and any of paragraphs (1)(c), "
                "(e), (f), (g), (m), (w), (x), (y), (ya) and (ze), shall not "
                "exceed that proportion of the maximum amount otherwise "
                "allowable",
                "Prorates maximum CCA under paragraph 1100(1)(a) for short "
                "taxation years.",
            )
        ],
        formula={"mul": [{"var": "maxCca"}, {"rate": ["1/365", {"var": "days"}]}]},
        amounts=[
            ["12 months short taxation year threshold", 12, 1],
            ["365 days proration denominator", 365, 1],
        ],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-11",
        "1100(11)",
        "1100",
        "prohibition",
        "a taxpayer claiming CCA on rental property",
        "Despite subsections 1100(0.1) and (1), the aggregate CCA deductions "
        "for prescribed classes including rental property owned by the "
        "taxpayer shall not exceed the amount, if any, by which (a) the "
        "taxpayer's aggregate rental income (including partnership share) "
        "before paragraph 20(1)(a) CCA exceeds (b) the taxpayer's aggregate "
        "rental losses (including partnership share) before paragraph "
        "20(1)(a) CCA (CCA cannot create or increase a rental loss). The "
        "typed formula computes excess(rentalIncome, rentalLoss).",
        ["The prescribed class includes rental property owned by the taxpayer"],
        "Despite subsections (0.1) and (1), in no case shall the aggregate of "
        "deductions, each of which is a deduction in respect of property of a "
        "prescribed class owned by a taxpayer that includes rental property "
        "owned by him, otherwise allowed to the taxpayer by virtue of "
        "subsection (0.1) or (1) in computing his income for a taxation year, "
        "exceed the amount, if any, by which",
        overrides=[
            E(
                "notwithstanding",
                "1100(1)(a)",
                "Despite subsections (0.1) and (1)",
                "Caps rental-property CCA under subsection 1100(1) (and "
                "unencoded subsection 1100(0.1)) at net rental income before "
                "CCA.",
            ),
            E(
                "notwithstanding",
                "1100(0.1)",
                "Despite subsections (0.1) and (1)",
            ),
        ],
        formula={"excess": [{"var": "rentalIncome"}, {"var": "rentalLoss"}]},
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1100-15",
        "1100(15)",
        "1100",
        "prohibition",
        "a taxpayer claiming CCA on leasing property",
        "Despite subsections 1100(0.1) and (1), the aggregate CCA deductions "
        "for prescribed classes of leasing property owned by the taxpayer "
        "shall not exceed the amount, if any, by which (a) aggregate leasing "
        "income (including royalties and partnership share) before paragraph "
        "20(1)(a) CCA exceeds (b) aggregate leasing losses (including "
        "partnership share) before paragraph 20(1)(a) CCA (CCA cannot create "
        "or increase a leasing loss). The typed formula computes "
        "excess(leasingIncome, leasingLoss).",
        ["The prescribed class is leasing property owned by the taxpayer"],
        "Despite subsections (0.1) and (1), in no case shall the aggregate of "
        "deductions, each of which is a deduction in respect of property of a "
        "prescribed class that is leasing property owned by a taxpayer, "
        "otherwise allowed to the taxpayer under subsection (0.1) or (1) in "
        "computing his income for a taxation year, exceed the amount, if any, "
        "by which",
        overrides=[
            E(
                "notwithstanding",
                "1100(1)(a)",
                "Despite subsections (0.1) and (1)",
                "Caps leasing-property CCA under subsection 1100(1) (and "
                "unencoded subsection 1100(0.1)) at net leasing income before "
                "CCA.",
            ),
            E(
                "notwithstanding",
                "1100(0.1)",
                "Despite subsections (0.1) and (1)",
            ),
        ],
        formula={"excess": [{"var": "leasingIncome"}, {"var": "leasingLoss"}]},
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1101-1",
        "1101(1)",
        "1101",
        "definition",
        "the Act",
        "Where more than one property of a taxpayer is in the same Schedule "
        "II class and one property was acquired to earn income from one "
        "business while another was acquired to earn income from a different "
        "business or from property, a separate class is prescribed for the "
        "properties acquired for each business.",
        [
            "More than one property is described in the same Schedule II class",
            "Properties were acquired for different businesses or for "
            "business versus property income",
        ],
        "a separate class is hereby prescribed for the properties that (c) "
        "were acquired for the purpose of gaining or producing income from "
        "each business; and (d) would otherwise be included in the class.",
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1102-1",
        "1102(1)",
        "1102",
        "definition",
        "the Act",
        "The classes of property in Part XI and Schedule II are deemed not to "
        "include property: (a) whose cost is currently deductible (reading "
        "the Act without ss. 66–66.4), (a.1) Canadian renewable and "
        "conservation expense (Reg 1219), (b) inventory, (c) property not "
        "acquired for gaining or producing income, (d) SR&ED expenditure "
        "property under s. 37, (e) non-Canadian art/tapestries/antiques "
        "meeting cost/age thresholds ($200 art, $215/sq m tapestry, pre-1900 "
        "engraving, >100-year antique costing >= $1,000), and remaining "
        "specialized exclusions in paragraphs (f)-(l) (summarized in prose).",
        [],
        "The classes of property described in this Part and in Schedule II "
        "shall be deemed not to include property",
        overrides=[
            E(
                "deeming",
                "excluded property categories in Reg 1102(1), as not included "
                "in Part XI / Schedule II CCA classes",
                "The classes of property described in this Part and in "
                "Schedule II shall be deemed not to include property",
                "Excludes inventory, current outlays, personal-use property, "
                "SR&ED property, and specified art/antiques from CCA.",
            )
        ],
        amounts=[
            ["$200 artwork threshold in subparagraph (e)(i)", 200, 1],
            ["$215 per sq m tapestry threshold in subparagraph (e)(ii)", 215, 1],
            ["100 years antique age threshold in subparagraph (e)(iv)", 100, 1],
            ["$1,000 antique cost threshold in subparagraph (e)(iv)", 1000, 1],
            [
                "$5,000 historical passenger automobile cost threshold in "
                "paragraph (h)",
                5000,
                1,
            ],
        ],
        instrument="C.R.C., c. 945",
    ),
    R(
        "ITR-1102-2",
        "1102(2)",
        "1102",
        "definition",
        "the Act",
        "The classes of property described in Schedule II are deemed not to "
        "include the land upon which a property described therein was "
        "constructed or is situated (land is non-depreciable).",
        [],
        "The classes of property described in Schedule II shall be deemed not "
        "to include the land upon which a property described therein was "
        "constructed or is situated.",
        overrides=[
            E(
                "deeming",
                "land underlying depreciable property, as not included in "
                "Schedule II classes",
                "shall be deemed not to include the land upon which a "
                "property described therein was constructed or is situated",
                "Excludes land from all CCA classes.",
            )
        ],
        instrument="C.R.C., c. 945",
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
OKINDS = {
    "subjectTo",
    "notwithstanding",
    "forGreaterCertainty",
    "exception",
    "deeming",
}
VARS = {
    "totalAD1",
    "totalEK",
    "cost",
    "repaidAssist",
    "totalReductions",
    "claim",
    "ucc",
    "A",
    "B",
    "A1",
    "B1",
    "C",
    "maxCca",
    "days",
    "rentalIncome",
    "rentalLoss",
    "leasingIncome",
    "leasingLoss",
}

COMBOS = [
    ("ITA-20-16", "20(1)(a)", "exception"),
    ("ITA-20-16-1", "20(16)", "exception"),
    ("ITA-13-2", "13(1)", "notwithstanding"),
    ("ITA-13-2", "13(1)", "exception"),
    ("ITA-13-26", "13(21)", "exception"),
    ("ITA-13-27", "13(29)", "subjectTo"),
    ("ITA-13-28", "13(29)", "subjectTo"),
    ("ITR-1100-1-A", "1100(2)", "subjectTo"),
    ("ITR-1100-11", "1100(1)(a)", "notwithstanding"),
    ("ITR-1100-15", "1100(1)(a)", "notwithstanding"),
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
    ((k, v),) = e.items()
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
    ((k, v),) = e.items()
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

/-- s. 13(21) undepreciated capital cost: totalAD1 - totalEK. -/
def uccBalance (totalAD1 totalEK : Amount) : Amount :=
  evalExpr [("totalAD1", totalAD1), ("totalEK", totalEK)]
    (ruleFormula rule_ITA_13_21_UCC)

/-- s. 13(1) recapture: excess of E..K over A..D.1. -/
def recapture (totalAD1 totalEK : Amount) : Amount :=
  evalExpr [("totalAD1", totalAD1), ("totalEK", totalEK)]
    (ruleFormula rule_ITA_13_1)

/-- s. 20(16) terminal loss: excess of A..D.1 over E..K. -/
def terminalLoss (totalAD1 totalEK : Amount) : Amount :=
  evalExpr [("totalAD1", totalAD1), ("totalEK", totalEK)]
    (ruleFormula rule_ITA_20_16)

/-- s. 13(7.1) net capital cost after government assistance and ITCs. -/
def capCost71 (cost repaidAssist totalReductions : Amount) : Amount :=
  evalExpr [("cost", cost), ("repaidAssist", repaidAssist),
            ("totalReductions", totalReductions)]
    (ruleFormula rule_ITA_13_7_1)

/-- Reg 1100(1)(a)(i) Class 1 CCA (4%). -/
def ccaClass1 (claim ucc : Amount) : Amount :=
  evalExpr [("claim", claim), ("ucc", ucc)]
    (ruleFormula rule_ITR_1100_1_A_I)

/-- Reg 1100(1)(a)(viii) Class 8 CCA (20%). -/
def ccaClass8 (claim ucc : Amount) : Amount :=
  evalExpr [("claim", claim), ("ucc", ucc)]
    (ruleFormula rule_ITR_1100_1_A_VIII)

/-- Reg 1100(1)(a)(x) Class 10 CCA (30%). -/
def ccaClass10 (claim ucc : Amount) : Amount :=
  evalExpr [("claim", claim), ("ucc", ucc)]
    (ruleFormula rule_ITR_1100_1_A_X)

/-- Reg 1100(1)(a)(xii) Class 12 CCA (100%). -/
def ccaClass12 (claim ucc : Amount) : Amount :=
  evalExpr [("claim", claim), ("ucc", ucc)]
    (ruleFormula rule_ITR_1100_1_A_XII)

/-- Reg 1100(1)(a)(xii.1) Class 14.1 CCA (5%). -/
def ccaClass14_1 (claim ucc : Amount) : Amount :=
  evalExpr [("claim", claim), ("ucc", ucc)]
    (ruleFormula rule_ITR_1100_1_A_XII_1)

/-- Reg 1100(1)(a)(xxxvi) Class 50 CCA (55%). -/
def ccaClass50 (claim ucc : Amount) : Amount :=
  evalExpr [("claim", claim), ("ucc", ucc)]
    (ruleFormula rule_ITR_1100_1_A_XXXVI)

/-- Reg 1100(1)(a)(xxxix) Class 53 CCA (50%). -/
def ccaClass53 (claim ucc : Amount) : Amount :=
  evalExpr [("claim", claim), ("ucc", ucc)]
    (ruleFormula rule_ITR_1100_1_A_XXXIX)

/-- Reg 1100(1)(a)(xl) Class 54 CCA (30%). -/
def ccaClass54 (claim ucc : Amount) : Amount :=
  evalExpr [("claim", claim), ("ucc", ucc)]
    (ruleFormula rule_ITR_1100_1_A_XL)

/-- Reg 1100(2) half-year / AIIP adjustment: A(B) + A.1(B.1) - 0.5(C). -/
def halfYearAdj (A B A1 B1 C : Amount) : Amount :=
  evalExpr [("A", A), ("B", B), ("A1", A1), ("B1", B1), ("C", C)]
    (ruleFormula rule_ITR_1100_2)

/-- Reg 1100(3) short taxation year proration: maxCca x (days / 365). -/
def shortYearCca (maxCca days : Amount) : Amount :=
  evalExpr [("maxCca", maxCca), ("days", days)]
    (ruleFormula rule_ITR_1100_3)

/-- Reg 1100(11) rental property CCA cap: excess(rentalIncome, rentalLoss). -/
def rentalCcaCap (rentalIncome rentalLoss : Amount) : Amount :=
  evalExpr [("rentalIncome", rentalIncome), ("rentalLoss", rentalLoss)]
    (ruleFormula rule_ITR_1100_11)

/-- Reg 1100(15) leasing property CCA cap: excess(leasingIncome, leasingLoss). -/
def leasingCcaCap (leasingIncome leasingLoss : Amount) : Amount :=
  evalExpr [("leasingIncome", leasingIncome), ("leasingLoss", leasingLoss)]
    (ruleFormula rule_ITR_1100_15)
'''

GOLDEN = [
    ("golden_recapture_positive",
     "amountEq (recapture (d 100000) (d 105000)) (d 5000) = true"),
    ("golden_recapture_zero_when_ucc_positive",
     "amountEq (recapture (d 100000) (d 80000)) (d 0) = true"),
    ("golden_terminal_loss_positive",
     "amountEq (terminalLoss (d 20000) (d 14000)) (d 6000) = true"),
    ("golden_terminal_loss_zero_when_recapture",
     "amountEq (terminalLoss (d 100000) (d 105000)) (d 0) = true"),
    ("golden_cap_cost_71_net",
     "amountEq (capCost71 (d 100000) (d 5000) (d 25000)) (d 80000) = true"),
    ("golden_cap_cost_71_floored",
     "amountEq (capCost71 (d 10000) (d 0) (d 15000)) (d 0) = true"),
    ("golden_class8_capped",
     "amountEq (ccaClass8 (d 25000) (d 50000)) (d 10000) = true"),
    ("golden_class8_partial_claim",
     "amountEq (ccaClass8 (d 6000) (d 50000)) (d 6000) = true"),
    ("golden_class50_capped",
     "amountEq (ccaClass50 (d 20000) (d 20000)) (d 11000) = true"),
    ("golden_half_year_classic",
     "amountEq (halfYearAdj (d 0) (d 0) (d 0) (d 0) (d 100000)) (d (-50000)) = true"),
    ("golden_half_year_aiip_boost",
     "amountEq (halfYearAdj ⟨1, 2⟩ (d 100000) (d 0) (d 0) (d 0)) (d 50000) = true"),
    ("golden_short_year_exact",
     "amountEq (shortYearCca (d 11000) (d 182)) ⟨2002000, 365⟩ = true"),
    ("golden_rental_cap_positive",
     "amountEq (rentalCcaCap (d 30000) (d 12000)) (d 18000) = true"),
    ("golden_rental_cap_floored",
     "amountEq (rentalCcaCap (d 10000) (d 15000)) (d 0) = true"),
    ("golden_leasing_cap_floored",
     "amountEq (leasingCcaCap (d 5000) (d 9000)) (d 0) = true"),
]

INTERACTIONS = [
    # Worked Fact Pattern 1: Class 8 $100k purchase, half-year rule, Year 1 CCA, Year 2 recapture
    ("fp1_half_year_adj",
     "amountEq (halfYearAdj (d 0) (d 0) (d 0) (d 0) (d 100000)) (d (-50000)) = true"),
    ("fp1_year1_cca_class8",
     "amountEq (ccaClass8 (d 50000) (amountAdd (d 100000) (halfYearAdj (d 0) (d 0) (d 0) (d 0) (d 100000)))) (d 10000) = true"),
    ("fp1_year1_closing_ucc",
     "amountEq (uccBalance (d 100000) (d 10000)) (d 90000) = true"),
    ("fp1_year2_recapture",
     "amountEq (recapture (d 100000) (d 105000)) (d 5000) = true"),
    # Worked Fact Pattern 2: Class 50 $20k, 182-day short year, Year 2 terminal loss
    ("fp2_class50_full_year",
     "amountEq (ccaClass50 (d 20000) (d 20000)) (d 11000) = true"),
    ("fp2_class50_short_year",
     "amountEq (shortYearCca (ccaClass50 (d 20000) (d 20000)) (d 182)) ⟨2002000, 365⟩ = true"),
    ("fp2_year2_terminal_loss",
     "amountEq (terminalLoss (d 20000) (d 14000)) (d 6000) = true"),
]


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_ita-cca.py from its encoded "
                 "rule data. Do not edit by hand.")
    lines.append("-- Income Tax Act (I-3.3) ss. 13, 20(1)(a), 20(16)-(16.1) and")
    lines.append("-- Income Tax Regulations (C.R.C., c. 945) Part XI ss. 1100-1102 / Schedule II.")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("open CaLaw.Rules")
    lines.append("")
    lines.append("namespace CaLaw.Rules.CapitalCostAllowance")
    lines.append("")
    lines.append(
        f"def sectionLabels : List String := "
        f"[{', '.join(lean_str(x) for x in labels)}]"
    )
    lines.append("")
    lines.append(
        f"def definitionIds : List String := "
        f"[{', '.join(lean_str(x) for x in definition_ids)}]"
    )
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
                    f"note := {lean_str(o['note'])} }},"
                )
            lines.append("    ],")
        else:
            lines.append("    overrides := [],")
        lines.append(f"    quote := {lean_str(r['quote'])},")
        if r["formula"] is not None:
            lines.append(f"    formula := some ({render_expr(r['formula'])}),")
        else:
            lines.append("    formula := none,")
        amts = ", ".join(
            f"({lean_str(a[0])}, ⟨{a[1]}, {a[2]}⟩)" for a in r["amounts"]
        )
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
    lines.append("theorem quotes_present : quotesPresent rules = true := by decide")
    lines.append("theorem overrides_resolve : overridesResolve rules = true := by decide")
    lines.append("theorem def_links_resolve : defLinksResolve definitionIds "
                 "rules = true := by decide")
    for i, (rid, target, kind) in enumerate(COMBOS):
        lines.append(
            f"theorem combo_edge_{i + 1} : edgeExists rules "
            f"{lean_str(rid)} {lean_str(target)} .{kind} = true := by decide"
        )
    lines.append(EVALUATOR)
    for name, stmt in GOLDEN:
        lines.append(f"theorem {name} : {stmt} := by decide")
    lines.append("")
    for name, stmt in INTERACTIONS:
        lines.append(f"theorem {name} : {stmt} := by decide")
    lines.append("")
    lines.append("end CaLaw.Rules.CapitalCostAllowance")
    lines.append("")
    lines.append("namespace CaLaw.Rules")
    lines.append(f"export CaLaw.Rules.CapitalCostAllowance ({' '.join(names)})")
    lines.append("end CaLaw.Rules")
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return len(lines)


def main():
    cache = json.load(open(CACHE, encoding="utf-8"))
    ita_inst = {inst["chapter"]: inst for inst in cache["en-acts"]}["I-3.3"]
    itr_inst = {inst["chapter"]: inst for inst in cache["en-regs"]}["C.R.C., c. 945"]
    ita_labels = [s["label"] for s in ita_inst["sections"] if s["ctx"] == "body"]
    itr_labels = [s["label"] for s in itr_inst["sections"] if s["ctx"] == "body"]
    all_labels = sorted(set(ita_labels) | set(itr_labels))

    ita_texts = section_texts(ITA_XML)
    itr_texts = section_texts(ITR_XML)

    rules = DATA
    failures = []
    ids = [r["id"] for r in rules]
    if len(ids) != len(set(ids)):
        failures.append("duplicate rule ids")
    definition_ids = [r["id"] for r in rules if r["kind"] == "definition"]
    provisions = {r["provision"] for r in rules}

    out_json_rules = []
    for r in rules:
        inst = r["_instrument"]
        labels = ita_labels if inst == "I-3.3" else itr_labels
        texts = ita_texts if inst == "I-3.3" else itr_texts
        if r["kind"] not in KINDS:
            failures.append(f"{r['id']}: bad kind {r['kind']}")
        if r["section"] not in labels:
            failures.append(f"{r['id']}: section {r['section']} not in {inst}")
        text = texts.get(r["section"])
        if text is None:
            failures.append(f"{r['id']}: no XML text for {inst} s. {r['section']}")
            continue
        if r["quote"] not in text:
            failures.append(
                f"{r['id']}: quote not verbatim substring of {inst} s. {r['section']}"
            )
        for o in r["overrides"]:
            if o["kind"] not in OKINDS:
                failures.append(f"{r['id']}: bad override kind {o['kind']}")
            if o["words"] not in text:
                failures.append(
                    f"{r['id']}: override words for {o['target']} not verbatim "
                    f"substring of {inst} s. {r['section']}"
                )
            o["targetEncoded"] = o["target"] in provisions
        for link in r["defLinks"]:
            if link not in definition_ids:
                failures.append(f"{r['id']}: defLink {link} not an encoded definition")
        if r["formula"] is not None:
            check_expr(r["formula"], r["id"], failures)
        for a in r["amounts"]:
            if len(a) != 3 or not isinstance(a[1], int) or not isinstance(a[2], int) or a[2] <= 0:
                failures.append(f"{r['id']}: bad amounts entry {a!r}")
        clean_r = {k: v for k, v in r.items() if k != "_instrument"}
        out_json_rules.append(clean_r)

    os.makedirs(os.path.dirname(SLICE), exist_ok=True)
    render(out_json_rules, all_labels, definition_ids, SLICE)
    with open(JSON_OUT, "w", encoding="utf-8") as f:
        json.dump(out_json_rules, f, indent=1, ensure_ascii=False)

    total_edges = sum(len(r["overrides"]) for r in out_json_rules)
    encoded_edges = sum(1 for r in out_json_rules for o in r["overrides"] if o["targetEncoded"])
    unencoded_edges = total_edges - encoded_edges
    print(
        f"I-3.3 + C.R.C. c. 945 CCA regime: {len(out_json_rules)} rules, "
        f"{total_edges} override edges ({encoded_edges} encoded, {unencoded_edges} unencoded), "
        f"{sum(len(r['defLinks']) for r in out_json_rules)} definition links, "
        f"rendered CapitalCostAllowance.lean"
    )
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words, section, defLink and formula checks pass")


if __name__ == "__main__":
    main()
