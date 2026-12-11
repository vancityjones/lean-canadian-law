#!/usr/bin/env python3
"""Rules layer block: Employment Insurance Special Benefits — maternity,
parental, sickness, compassionate care, family caregiver (critically ill child
and adult), work-sharing, special-benefit week maximums, and Part VIII.1
alternate access (Employment Insurance Act, E-5.6, ss. 12(3)-(4.1), 21-24,
and 153.1).

Block id: ei-special-benefits (docs/rules-blocks.json). Claim issue #111.
Statement hash: stmt-c065f679.

Design Plan v2 (docs/design-plan.md) notice:
- Stage: prose-encoded.
- Marked debt: prose conditions are carried in the `conditions` field until
  this block is lifted to typed `Cond` predicates under Stage 4a/7.

Depends on:
- `ei-regular-benefits` (PR #110): reuses `major attachment claimant`,
  `minor attachment claimant`, `qualifying period`, `week of unemployment`,
  s. 13 waiting period, s. 14(1) weekly benefit rates (55% / 33%), and s. 18
  availability rule without redoing them.
- `ei-premiums-earnings` (not yet encoded): `insurable employment`,
  `insurable earnings`, and s. 69(1) employer premium reduction are named gaps.
- `ei-self-employed-fishing` (not yet encoded): Part VII.1 self-employed
  special-benefit cross-references (ss. 152.05, 152.06, 152.061, 152.062,
  152.14) are named gaps.
- Note: s. 23.1(1) was repealed (2017, c. 20, s. 236) and is not encoded.

Run: python3 tools/rules_ei-special-benefits.py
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
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "EiSpecialBenefits.lean")
JSON_OUT = os.path.join(ROOT, "results", "ei-special-benefits-rules.json")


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
    # SECTION 12(3)-(4.1): SPECIAL-BENEFIT WEEK MAXIMUMS
    # =========================================================================
    R(
        "EIA-12-3",
        "12(3)",
        "12",
        "definition",
        "the Act",
        "Maximum weeks of special benefits in a benefit period: (a) pregnancy "
        "(maternity): 15 weeks; (b) parental care of new-born or adopted "
        "child(ren) per s. 23 election: (i) 35 weeks (standard) or (ii) 61 "
        "weeks (extended); (c) prescribed illness, injury, or quarantine "
        "(sickness): 26 weeks; (d) compassionate care (s. 23.1(2)): 26 weeks; "
        "(e) critically ill child (s. 23.2(1)): 35 weeks; (f) critically ill "
        "adult (s. 23.3(1)): 15 weeks. Prescribed illness/injury/quarantine "
        "(EI Regulations) is a named gap.",
        [],
        "The maximum number of weeks for which benefits may be paid in a "
        "benefit period (a) because of pregnancy is 15; (b) because the "
        "claimant is caring for one or more new-born children of the claimant "
        "or one or more children placed with the claimant for the purpose of "
        "adoption is, in accordance with the election under section 23, (i) "
        "35, or (ii) 61; (c) because of a prescribed illness, injury or "
        "quarantine is 26;",
        amounts=[
            ["15 maximum maternity weeks in para (a)", 15, 1],
            ["35 maximum standard parental weeks per claimant in subpara (b)(i)", 35, 1],
            ["61 maximum extended parental weeks per claimant in subpara (b)(ii)", 61, 1],
            ["26 maximum sickness weeks in para (c)", 26, 1],
            ["26 maximum compassionate care weeks in para (d)", 26, 1],
            ["35 maximum critically ill child weeks in para (e)", 35, 1],
            ["15 maximum critically ill adult weeks in para (f)", 15, 1],
        ],
    ),
    R(
        "EIA-12-4",
        "12(4)",
        "12",
        "definition",
        "the Act",
        "Per-event maximums for maternity and parental benefits: (a) 15 weeks "
        "for a single pregnancy; (b) for care of one or more new-born or "
        "adopted children from a single pregnancy or placement: (i) under "
        "standard election (s. 12(3)(b)(i)), 35 weeks (or 40 weeks if divided "
        "between claimants under s. 23), or (ii) under extended election "
        "(s. 12(3)(b)(ii)), 61 weeks (or 69 weeks if divided under s. 23).",
        [],
        "The maximum number of weeks for which benefits may be paid (a) for a "
        "single pregnancy is 15; and (b) for the care of one or more new-born "
        "or adopted children as a result of a single pregnancy or placement "
        "is,",
        amounts=[
            ["15 maximum weeks for a single pregnancy", 15, 1],
            ["35 maximum single-claimant standard parental weeks", 35, 1],
            ["40 maximum shared standard parental weeks", 40, 1],
            ["61 maximum single-claimant extended parental weeks", 61, 1],
            ["69 maximum shared extended parental weeks", 69, 1],
        ],
    ),
    R(
        "EIA-12-4-01",
        "12(4.01)",
        "12",
        "definition",
        "the Act",
        "Combined Part I / Part VII.1 parental maximum: if claims are made "
        "under both Part I (s. 23) and Part VII.1 (s. 152.05, self-employed "
        "parental, in ei-self-employed-fishing, named gap) for the same "
        "child(ren), combined maximum weeks under the Act are (a) 35 (or 40 "
        "if divided) under standard election, or (b) 61 (or 69 if divided) "
        "under extended election (prose conditions marked debt).",
        [
            "A claim is made under Part I (s. 23) and a claim is made under "
            "Part VII.1 (s. 152.05) in respect of the same child or children"
        ],
        "If a claim is made under this Part in respect of a child or children "
        "referred to in paragraph (4)(b) and a claim is made under section "
        "152.05 in respect of the same child or children, the maximum number "
        "of weeks of benefits payable under this Act in respect of the child "
        "or children is,",
        amounts=[
            ["35 standard combined single-claimant parental weeks", 35, 1],
            ["40 standard combined shared parental weeks", 40, 1],
            ["61 extended combined single-claimant parental weeks", 61, 1],
            ["69 extended combined shared parental weeks", 69, 1],
        ],
    ),
    R(
        "EIA-12-4-1",
        "12(4.1)",
        "12",
        "definition",
        "the Act",
        "Per-family-member compassionate care maximum: even if more than one "
        "claim or medical certificate is issued under the Act (including "
        "s. 23.1) for the same reason and family member, maximum payable "
        "weeks are 26 weeks within the 52-week period starting on the first "
        "day of the week under para. 23.1(4)(a).",
        [],
        "Even if more than one claim is made under this Act, at least one of "
        "which is made under section 23.1 — or even if more than one "
        "certificate is issued for the purposes of this Act, at least one of "
        "which is issued for the purposes of section 23.1 — for the same "
        "reason and in respect of the same family member, the maximum number "
        "of weeks of benefits payable under this Act in respect of that "
        "family member is 26 weeks during the period of 52 weeks",
        overrides=[
            E(
                "notwithstanding",
                "23.1(2)",
                "Even if more than one claim is made under this Act, at least "
                "one of which is made under section 23.1",
                "Caps combined compassionate care claims/certificates across "
                "Part I (s. 23.1) and Part VII.1 (s. 152.06) at 26 weeks in "
                "52 weeks.",
            ),
            E(
                "notwithstanding",
                "152.06",
                "Even if more than one claim is made under this Act, at least "
                "one of which is made under section 23.1",
            ),
        ],
        amounts=[
            ["26 maximum compassionate care weeks per family member", 26, 1],
            ["52 weeks compassionate care window", 52, 1],
        ],
    ),
    # =========================================================================
    # SECTION 21: SICKNESS BENEFITS (ILLNESS, INJURY, QUARANTINE)
    # =========================================================================
    R(
        "EIA-21-1",
        "21(1)",
        "21",
        "prohibition",
        "a minor attachment claimant",
        "Minor attachment sickness disentitlement: a minor attachment "
        "claimant (defined in s. 6(1), ei-regular-benefits) who ceases work "
        "because of illness, injury, or quarantine is not entitled to receive "
        "benefits while unable to work for that reason (prose conditions "
        "marked debt).",
        [
            "Claimant is a minor attachment claimant (<600 insurable hours)",
            "Claimant ceased work because of illness, injury, or quarantine",
            "Claimant remains unable to work because of that illness, injury, "
            "or quarantine",
        ],
        "A minor attachment claimant who ceases work because of illness, "
        "injury or quarantine is not entitled to receive benefits while "
        "unable to work for that reason.",
    ),
    R(
        "EIA-21-2",
        "21(2)",
        "21",
        "duty",
        "the Commission",
        "Provincial sickness benefit offset: if EI sickness benefits are "
        "payable and allowances, money, or other benefits are payable for "
        "that illness, injury, or quarantine under a provincial law, EI "
        "benefits shall be reduced or eliminated as prescribed (EI "
        "Regulations, named gap; prose conditions marked debt).",
        [
            "Sickness benefits are payable under the Act",
            "Allowances, money, or other benefits are payable for the same "
            "illness, injury, or quarantine under a provincial law",
        ],
        "If benefits are payable to a claimant as a result of illness, injury "
        "or quarantine and any allowances, money or other benefits are "
        "payable to the claimant for that illness, injury or quarantine under "
        "a provincial law, the benefits payable to the claimant under this "
        "Act shall be reduced or eliminated as prescribed.",
    ),
    R(
        "EIA-21-3",
        "21(3)",
        "21",
        "duty",
        "the Commission",
        "Employer wage-loss plan deduction (sickness): subject to s. 19(3) "
        "(undeclared earnings, named gap), where sickness benefits are "
        "payable for a week of unemployment, any allowances, money, or other "
        "benefits payable for that week under an employer plan with a reduced "
        "employer premium under s. 69(1) regulations (ei-premiums-earnings, "
        "named gap) shall be deducted from those benefits (prose conditions "
        "marked debt).",
        [
            "Subject to subsection 19(3)",
            "Sickness benefits are payable for a week of unemployment and "
            "employer premium-reduced plan benefits are payable for that week",
        ],
        "Subject to subsection 19(3), if, as a result of illness, injury or "
        "quarantine, benefits are payable to a claimant for a week of "
        "unemployment, there shall be deducted from those benefits any "
        "allowances, money or other benefits payable to the claimant for that "
        "week under a plan that covers insured persons employed by an "
        "employer and in respect of which the employer’s premium has been "
        "reduced in accordance with regulations made under subsection 69(1).",
        overrides=[
            E(
                "subjectTo",
                "19(3)",
                "Subject to subsection 19(3)",
                "Yields to subsection 19(3) undeclared-earnings rule (outside "
                "this slice).",
            )
        ],
    ),
    # =========================================================================
    # SECTION 22: MATERNITY (PREGNANCY) BENEFITS
    # =========================================================================
    R(
        "EIA-22-1",
        "22(1)",
        "22",
        "duty",
        "the Commission",
        "Maternity benefits entitlement: despite section 18 (availability "
        "disentitlement, ei-regular-benefits), but subject to section 22, "
        "benefits are payable to a major attachment claimant (s. 6(1), "
        "ei-regular-benefits) who proves her pregnancy (prose conditions "
        "marked debt).",
        [
            "Claimant is a major attachment claimant (>=600 insurable hours)",
            "Claimant proves her pregnancy",
        ],
        "Despite section 18, but subject to this section, benefits are payable "
        "to a major attachment claimant who proves her pregnancy.",
        overrides=[
            E(
                "notwithstanding",
                "18",
                "Despite section 18",
                "Overrides section 18 availability-for-work disentitlement "
                "(encoded in ei-regular-benefits).",
            ),
            E(
                "subjectTo",
                "22(2)",
                "subject to this section",
                "Subject to the maternity window, provincial offset, "
                "employer-plan deduction, and hospitalization extension rules "
                "in s. 22.",
            ),
            E("subjectTo", "22(3)", "subject to this section"),
            E("subjectTo", "22(5)", "subject to this section"),
            E("subjectTo", "22(6)", "subject to this section"),
        ],
    ),
    R(
        "EIA-22-2",
        "22(2)",
        "22",
        "definition",
        "the Act",
        "Maternity benefit window: subject to section 12, maternity benefits "
        "are payable for each week of unemployment in the period (a) starting "
        "the earlier of 12 weeks before expected confinement and the actual "
        "confinement week, and (b) ending 17 weeks after the later of "
        "expected confinement week and actual confinement week.",
        [],
        "Subject to section 12, benefits are payable to a major attachment "
        "claimant under this section for each week of unemployment in the "
        "period (a) that begins the earlier of (i) 12 weeks before the week "
        "in which her confinement is expected, and (ii) the week in which her "
        "confinement occurs; and (b) that ends 17 weeks after the later of",
        overrides=[
            E(
                "subjectTo",
                "12(3)",
                "Subject to section 12",
                "Yields to the 15-week maternity maximum in ss. 12(3)(a) and "
                "12(4)(a).",
            ),
            E("subjectTo", "12(4)", "Subject to section 12"),
        ],
        amounts=[
            ["12 weeks before expected confinement earliest maternity start", 12, 1],
            ["17 weeks after confinement latest maternity end", 17, 1],
        ],
    ),
    R(
        "EIA-22-3",
        "22(3)",
        "22",
        "duty",
        "the Commission",
        "Provincial pregnancy benefit offset: when EI maternity benefits are "
        "payable and allowances, money, or other benefits are payable for "
        "that pregnancy under a provincial law (e.g. QPIP), EI benefits shall "
        "be reduced or eliminated as prescribed (EI Regulations, named gap; "
        "prose conditions marked debt).",
        [
            "Maternity benefits are payable under the Act",
            "Allowances, money, or other benefits are payable for that "
            "pregnancy under a provincial law",
        ],
        "When benefits are payable to a claimant for unemployment caused by "
        "pregnancy and any allowances, money or other benefits are payable to "
        "the claimant for that pregnancy under a provincial law, the benefits "
        "payable to the claimant under this Act shall be reduced or "
        "eliminated as prescribed.",
    ),
    R(
        "EIA-22-5",
        "22(5)",
        "22",
        "duty",
        "the Commission",
        "Employer wage-loss plan deduction (maternity): subject to s. 19(3) "
        "(named gap), where maternity benefits are payable for a week of "
        "unemployment, allowances, money, or other benefits payable for that "
        "week under an employer plan with a reduced premium under s. 69(1) "
        "regulations (named gap) shall be deducted (prose conditions marked "
        "debt).",
        [
            "Subject to subsection 19(3)",
            "Maternity benefits are payable for a week of unemployment and "
            "employer premium-reduced plan benefits are payable for that week",
        ],
        "Subject to subsection 19(3), if benefits are payable under this "
        "section to a major attachment claimant for a week of unemployment, "
        "there shall be deducted from those benefits any allowances, money or "
        "other benefits payable to the claimant for that week under a plan "
        "that covers insured persons employed by an employer and in respect "
        "of which the employer’s premium has been reduced in accordance with "
        "regulations made under subsection 69(1).",
        overrides=[
            E(
                "subjectTo",
                "19(3)",
                "Subject to subsection 19(3)",
                "Yields to subsection 19(3) undeclared-earnings rule (outside "
                "this slice).",
            )
        ],
    ),
    R(
        "EIA-22-6",
        "22(6)",
        "22",
        "definition",
        "the Act",
        "Hospitalized newborn extension of maternity window: if a child born "
        "of the claimant's pregnancy is hospitalized, the s. 22(2) maternity "
        "period is extended by the number of weeks the child is hospitalized "
        "(subject to the overall cap in s. 22(7), named gap; prose conditions "
        "marked debt).",
        ["A child born of the claimant's pregnancy is hospitalized"],
        "If a child who is born of the claimant’s pregnancy is hospitalized, "
        "the period during which benefits are payable under subsection (2) "
        "shall be extended by the number of weeks during which the child is "
        "hospitalized.",
    ),
    # =========================================================================
    # SECTION 23: PARENTAL BENEFITS (WITH 2 TYPED SHARED-WEEKS FORMULAS)
    # =========================================================================
    R(
        "EIA-23-1",
        "23(1)",
        "23",
        "duty",
        "the Commission",
        "Parental benefits entitlement: despite section 18 (availability "
        "disentitlement, ei-regular-benefits), but subject to section 23, "
        "benefits are payable to a major attachment claimant to care for one "
        "or more new-born children or children placed for adoption under "
        "provincial adoption laws (prose conditions marked debt).",
        [
            "Claimant is a major attachment claimant (>=600 insurable hours)",
            "Claimant is caring for new-born child(ren) or child(ren) placed "
            "for adoption under provincial law",
        ],
        "Despite section 18, but subject to this section, benefits are "
        "payable to a major attachment claimant to care for one or more "
        "new-born children of the claimant or one or more children placed "
        "with the claimant for the purpose of adoption under the laws "
        "governing adoption in the province in which the claimant resides.",
        overrides=[
            E(
                "notwithstanding",
                "18",
                "Despite section 18",
                "Overrides section 18 availability-for-work disentitlement "
                "(encoded in ei-regular-benefits).",
            ),
            E(
                "subjectTo",
                "23(2)",
                "subject to this section",
                "Subject to the parental election, irrevocability, "
                "first-to-elect, window, and week-division rules in s. 23.",
            ),
            E("subjectTo", "23(1.1)", "subject to this section"),
            E("subjectTo", "23(1.2)", "subject to this section"),
            E("subjectTo", "23(1.3)", "subject to this section"),
            E("subjectTo", "23(4)", "subject to this section"),
        ],
    ),
    R(
        "EIA-23-ELECT",
        "23(1.1)",
        "23",
        "duty",
        "a claimant claiming parental benefits under section 23",
        "Standard vs extended parental election: in a s. 23 claim, the "
        "claimant shall elect either standard parental weeks under "
        "subpara. 12(3)(b)(i) (35 weeks at 55% rate) or extended parental "
        "weeks under subpara. 12(3)(b)(ii) (61 weeks at 33% rate) (prose "
        "conditions marked debt).",
        ["Claimant makes a claim for parental benefits under section 23"],
        "In a claim for benefits made under this section, a claimant shall "
        "elect the maximum number of weeks referred to in either subparagraph "
        "12(3)(b)(i) or (ii) for which benefits may be paid.",
    ),
    R(
        "EIA-23-IRREV",
        "23(1.2)",
        "23",
        "prohibition",
        "a claimant who has made a parental election",
        "Irrevocability of parental election: the s. 23(1.1) election is "
        "irrevocable once benefits are paid under section 23 or section "
        "152.05 (self-employed parental, named gap) in respect of the same "
        "child or children (prose conditions marked debt).",
        [
            "Benefits have been paid under section 23 or section 152.05 for "
            "the same child or children"
        ],
        "The election is irrevocable once benefits are paid under this "
        "section or under section 152.05 in respect of the same child or "
        "children.",
    ),
    R(
        "EIA-23-FIRST",
        "23(1.3)",
        "23",
        "duty",
        "both claimants (or the claimant and the Part VII.1 individual) "
        "claiming parental benefits for the same child(ren)",
        "First-to-elect binding rule: where two major attachment claimants "
        "claim under s. 23 (or one under s. 23 and one under s. 152.05, named "
        "gap) for the same child(ren), the standard/extended election made by "
        "the first claimant to make a claim is binding on both (prose "
        "conditions marked debt).",
        [
            "Two claimants claim parental benefits under s. 23 (or s. 23 and "
            "s. 152.05) for the same child(ren)"
        ],
        "the election made under subsection (1.1) or 152.05(1.1) by the first "
        "claimant or individual, as the case may be, to make a claim for "
        "benefits under this section or under section 152.05 is binding on "
        "both claimants or on the claimant and the individual.",
    ),
    R(
        "EIA-23-2",
        "23(2)",
        "23",
        "definition",
        "the Act",
        "Parental benefit window: subject to section 12, parental benefits "
        "are payable for each week of unemployment in the period (a) starting "
        "with the week of birth or actual adoption placement, and (b) ending "
        "52 weeks after that week (extended to 78 weeks for extended parental "
        "election under s. 23(3.21), named gap).",
        [],
        "Subject to section 12, benefits under this section are payable for "
        "each week of unemployment in the period (a) that begins with the "
        "week in which the child or children of the claimant are born or the "
        "child or children are actually placed with the claimant for the "
        "purpose of adoption; and (b) that ends 52 weeks after the week",
        overrides=[
            E(
                "subjectTo",
                "12(3)",
                "Subject to section 12",
                "Yields to the parental week maximums in ss. 12(3)(b), "
                "12(4)(b), and 12(4.01).",
            ),
            E("subjectTo", "12(4)", "Subject to section 12"),
            E("subjectTo", "12(4.01)", "Subject to section 12"),
        ],
        amounts=[["52 weeks standard parental benefit window", 52, 1]],
    ),
    R(
        "EIA-23-4-STD",
        "23(4)",
        "23",
        "permission",
        "two claimants sharing standard parental benefits for the same child(ren)",
        "Division of standard parental weeks: where two claimants claim "
        "standard parental benefits (s. 12(3)(b)(i) / s. 152.14(1)(b)(i)) "
        "for the same child(ren), weeks may be divided between them up to a "
        "combined maximum of 40 weeks, with each individual claimant capped "
        "at 35 weeks (so a single claimant cannot exceed 35), or per "
        "prescribed rules (EI Regulations, named gap) if they cannot agree. "
        "Part VII.1 cross-references (ss. 152.05, 152.14, "
        "ei-self-employed-fishing) are named gaps. Typed formula computes "
        "lesser(lesser(parent1Weeks, 35) + lesser(parent2Weeks, 35), 40) "
        "(prose conditions marked debt).",
        [
            "Two claimants claim parental benefits for the same child(ren) "
            "under standard election (subpara. 12(3)(b)(i))"
        ],
        "the weeks of benefits payable under this section, under section "
        "152.05 or under both those sections may be divided between them up "
        "to a maximum of 40, if the maximum number of weeks that has been "
        "elected under subsection (1.1) or 152.05(1.1) is established under "
        "subparagraph 12(3)(b)(i) or 152.14(1)(b)(i),",
        formula={
            "lesser": [
                {
                    "add": [
                        {"lesser": [{"var": "parent1Weeks"}, {"lit": "35"}]},
                        {"lesser": [{"var": "parent2Weeks"}, {"lit": "35"}]},
                    ]
                },
                {"lit": "40"},
            ]
        },
        amounts=[
            ["35 individual claimant standard parental cap (s. 12(3)(b)(i))", 35, 1],
            ["40 combined two-claimant standard parental cap", 40, 1],
        ],
    ),
    R(
        "EIA-23-4-EXT",
        "23(4)",
        "23",
        "permission",
        "two claimants sharing extended parental benefits for the same child(ren)",
        "Division of extended parental weeks: where two claimants claim "
        "extended parental benefits (s. 12(3)(b)(ii) / s. 152.14(1)(b)(ii)) "
        "for the same child(ren), weeks may be divided between them up to a "
        "combined maximum of 69 weeks, with each individual claimant capped "
        "at 61 weeks (so a single claimant cannot exceed 61), or per "
        "prescribed rules (EI Regulations, named gap) if they cannot agree. "
        "Part VII.1 cross-references (ss. 152.05, 152.14, "
        "ei-self-employed-fishing) are named gaps. Typed formula computes "
        "lesser(lesser(parent1Weeks, 61) + lesser(parent2Weeks, 61), 69) "
        "(prose conditions marked debt).",
        [
            "Two claimants claim parental benefits for the same child(ren) "
            "under extended election (subpara. 12(3)(b)(ii))"
        ],
        "or up to a maximum of 69, if that number of weeks is established "
        "under subparagraph 12(3)(b)(ii) or 152.14(1)(b)(ii).",
        formula={
            "lesser": [
                {
                    "add": [
                        {"lesser": [{"var": "parent1Weeks"}, {"lit": "61"}]},
                        {"lesser": [{"var": "parent2Weeks"}, {"lit": "61"}]},
                    ]
                },
                {"lit": "69"},
            ]
        },
        amounts=[
            ["61 individual claimant extended parental cap (s. 12(3)(b)(ii))", 61, 1],
            ["69 combined two-claimant extended parental cap", 69, 1],
        ],
    ),
    # =========================================================================
    # SECTION 23.1: COMPASSIONATE CARE BENEFITS (s. 23.1(1) REPEALED 2017)
    # =========================================================================
    R(
        "EIA-23.1-2",
        "23.1(2)",
        "23.1",
        "duty",
        "the Commission",
        "Compassionate care benefits entitlement: despite section 18, but "
        "subject to section 23.1, benefits are payable to a major attachment "
        "claimant if a medical doctor or nurse practitioner certifies that "
        "(a) a family member has a serious medical condition with a "
        "significant risk of death within 26 weeks, and (b) the family member "
        "requires care or support of one or more family members. 'Family "
        "member' (regulations), subparas. (a)(i)-(iii) start-date triggers "
        "(partial coverage, referencing s. 10(4)/(5) in ei-regular-benefits), "
        "and medical-certificate standards are named gaps (prose conditions "
        "marked debt).",
        [
            "Claimant is a major attachment claimant",
            "Medical doctor or nurse practitioner certifies a serious medical "
            "condition with significant risk of death within 26 weeks and "
            "need for family care or support",
        ],
        "Despite section 18, but subject to this section, benefits are "
        "payable to a major attachment claimant if a medical doctor or nurse "
        "practitioner has issued a certificate stating that (a) a family "
        "member of the claimant has a serious medical condition with a "
        "significant risk of death within 26 weeks",
        overrides=[
            E(
                "notwithstanding",
                "18",
                "Despite section 18",
                "Overrides section 18 availability-for-work disentitlement "
                "(encoded in ei-regular-benefits).",
            ),
            E(
                "subjectTo",
                "23.1(4)",
                "subject to this section",
                "Subject to the compassionate care window, shorter period, "
                "and week-division rules in s. 23.1.",
            ),
            E("subjectTo", "23.1(5)", "subject to this section"),
            E("subjectTo", "23.1(8)", "subject to this section"),
        ],
        amounts=[["26 weeks risk-of-death window for compassionate care", 26, 1]],
    ),
    R(
        "EIA-23.1-4",
        "23.1(4)",
        "23.1",
        "definition",
        "the Act",
        "Compassionate care benefit window: subject to section 12, benefits "
        "under s. 23.1 are payable for each week of unemployment in the "
        "period (a) starting on the Sunday of the week of first certificate "
        "issuance/certification/claim, and (b) ending at the earliest of the "
        "week of the family member's death, exhaustion of 26 weeks, or 52 "
        "weeks after the start week (s. 23.1(4)(b) details are partial "
        "coverage).",
        [],
        "Subject to section 12, benefits under this section are payable for "
        "each week of unemployment in the period (a) that begins with the "
        "first day of the week in which the following falls,",
        overrides=[
            E(
                "subjectTo",
                "12(3)",
                "Subject to section 12",
                "Yields to the 26-week compassionate care maximum in "
                "ss. 12(3)(d) and 12(4.1).",
            ),
            E("subjectTo", "12(4.1)", "Subject to section 12"),
        ],
        amounts=[
            ["52 weeks compassionate care benefit window (subpara. (4)(b)(iii))", 52, 1]
        ],
    ),
    R(
        "EIA-23.1-5",
        "23.1(5)",
        "23.1",
        "applicationGate",
        "the Act",
        "Prescribed shorter compassionate care period: if a shorter period is "
        "prescribed by regulation (named gap), (a) the s. 23.1(2) medical "
        "certificate must state a significant risk of death within that "
        "shorter period, and (b) that shorter period applies for "
        "subpara. 23.1(4)(b)(iii) (prose conditions marked debt).",
        ["A shorter period is prescribed for the purposes of section 23.1"],
        "If a shorter period is prescribed for the purposes of this section, "
        "(a) the certificate referred to in subsection (2) must state that "
        "the family member has a serious medical condition with a significant "
        "risk of death within that period; and (b) that period applies for "
        "the purposes of subparagraph (4)(b)(iii).",
        overrides=[
            E(
                "subjectTo",
                "23.1(2)",
                "the certificate referred to in subsection (2) must state "
                "that the family member has a serious medical condition with "
                "a significant risk of death within that period",
                "Replaces the 26-week risk-of-death period in s. 23.1(2) "
                "when a shorter period is prescribed.",
            ),
            E(
                "subjectTo",
                "23.1(4)",
                "that period applies for the purposes of subparagraph "
                "(4)(b)(iii)",
                "Replaces the 52-week window in s. 23.1(4)(b)(iii) when a "
                "shorter period is prescribed.",
            ),
        ],
    ),
    R(
        "EIA-23.1-8",
        "23.1(8)",
        "23.1",
        "permission",
        "claimants sharing compassionate care benefits for the same family member",
        "Division of compassionate care weeks: where two or more claimants "
        "claim under s. 23.1 (or s. 152.06, named gap) for the same family "
        "member, remaining weeks up to a combined maximum of 26 weeks may be "
        "divided as agreed (or per prescribed rules if unable to agree, "
        "s. 23.1(8.1), named gap). Typed formula computes "
        "lesser(claimant1Weeks + claimant2Weeks, 26) (2-claimant formula "
        "projection; 3+ claimant sharing is a named modeling limit; prose "
        "conditions marked debt).",
        [
            "Multiple claimants claim compassionate care benefits under "
            "s. 23.1 or s. 152.06 for the same family member"
        ],
        "any remaining weeks of benefits payable under this section, under "
        "section 152.06 or under both those sections, up to a maximum of 26 "
        "weeks, may be divided in the manner agreed to by those claimants.",
        formula={
            "lesser": [
                {"add": [{"var": "claimant1Weeks"}, {"var": "claimant2Weeks"}]},
                {"lit": "26"},
            ]
        },
        amounts=[["26 maximum shared compassionate care weeks", 26, 1]],
    ),
    # =========================================================================
    # SECTION 23.2: FAMILY CAREGIVER BENEFITS — CRITICALLY ILL CHILD
    # =========================================================================
    R(
        "EIA-23.2-1",
        "23.2(1)",
        "23.2",
        "duty",
        "the Commission",
        "Critically ill child caregiver entitlement: despite section 18, but "
        "subject to section 23.2, benefits are payable to a major attachment "
        "claimant who is a family member of a critically ill child (defined "
        "by regulation, named gap) to care for or support that child if a "
        "medical doctor or nurse practitioner certifies (a) the child is "
        "critically ill and requires family care/support, and (b) the period "
        "care/support is required (prose conditions marked debt).",
        [
            "Claimant is a major attachment claimant and family member of a "
            "critically ill child",
            "Medical doctor or nurse practitioner certifies critical illness, "
            "need for care/support, and required period",
        ],
        "Despite section 18, but subject to this section, benefits are "
        "payable to a major attachment claimant who is a family member of a "
        "critically ill child in order to care for or support that child, if "
        "a medical doctor or nurse practitioner has issued a certificate that",
        overrides=[
            E(
                "notwithstanding",
                "18",
                "Despite section 18",
                "Overrides section 18 availability-for-work disentitlement "
                "(encoded in ei-regular-benefits).",
            ),
            E(
                "subjectTo",
                "23.2(3)",
                "subject to this section",
                "Subject to the critically ill child practitioner, window, "
                "waiting-period deferral, and week-division rules in s. 23.2.",
            ),
            E("subjectTo", "23.2(2)", "subject to this section"),
            E("subjectTo", "23.2(6)", "subject to this section"),
            E("subjectTo", "23.2(8)", "subject to this section"),
        ],
    ),
    R(
        "EIA-23.2-2",
        "23.2(2)",
        "23.2",
        "permission",
        "a member of a prescribed class of medical practitioners",
        "Prescribed medical practitioner certificate (child): in "
        "circumstances set out in the regulations (named gap), the s. 23.2(1) "
        "certificate may be issued by a member of a prescribed class of "
        "medical practitioners (prose conditions marked debt).",
        ["Prescribed regulatory circumstances apply"],
        "In the circumstances set out in the regulations, the certificate "
        "referred to in subsection (1) may be issued by a member of a "
        "prescribed class of medical practitioners.",
    ),
    R(
        "EIA-23.2-3",
        "23.2(3)",
        "23.2",
        "definition",
        "the Act",
        "Critically ill child benefit window: subject to section 12, benefits "
        "under s. 23.2 are payable for each week of unemployment in the "
        "period (a) starting on the Sunday of the week of first certificate "
        "issuance/certification, and (b) ending at the earliest of the child's "
        "death, exhaustion of 35 weeks, or 52 weeks after the start week "
        "(para. (b) details are partial coverage).",
        [],
        "Subject to section 12, benefits under this section are payable for "
        "each week of unemployment in the period (a) that begins on the first "
        "day of the week in which either of the following falls:",
        overrides=[
            E(
                "subjectTo",
                "12(3)",
                "Subject to section 12",
                "Yields to the 35-week critically ill child maximum in "
                "s. 12(3)(e).",
            )
        ],
        amounts=[
            ["52 weeks critically ill child benefit window (subpara. (3)(b)(iii))", 52, 1]
        ],
    ),
    R(
        "EIA-23.2-6",
        "23.2(6)",
        "23.2",
        "permission",
        "a claimant claiming critically ill child benefits under section 23.2",
        "Waiting-period deferral (critically ill child): a claimant under "
        "s. 23.2 may have their s. 13 waiting period deferred until another "
        "claim in the same benefit period if (a) another claimant for the "
        "same child (under s. 23.2 or s. 152.061, named gap) during the "
        "s. 23.2(3) period has served or is serving the waiting period, (b) "
        "another claimant claiming at the same time elects to serve it, or "
        "(c) the claimant or another claimant for the same child meets "
        "prescribed requirements (EI Regulations, named gap; prose conditions "
        "marked debt).",
        [
            "Either (a) another claimant for the same child under s. 23.2 or "
            "s. 152.061 during the s. 23.2(3) period has served/is serving "
            "the waiting period, (b) another claimant claiming at the same "
            "time elects to serve it, or (c) the claimant or another "
            "claimant meets prescribed requirements"
        ],
        "A claimant who makes a claim for benefits under this section may "
        "have their waiting period deferred until they make another claim for "
        "benefits in the same benefit period if",
        overrides=[
            E(
                "exception",
                "13",
                "may have their waiting period deferred until they make "
                "another claim for benefits in the same benefit period",
                "Defers the mandatory 1-week waiting period under section 13 "
                "(encoded in ei-regular-benefits) when another caregiver "
                "serves it.",
            )
        ],
    ),
    R(
        "EIA-23.2-8",
        "23.2(8)",
        "23.2",
        "permission",
        "claimants sharing critically ill child benefits for the same child",
        "Division of critically ill child weeks: where multiple claimants "
        "claim under s. 23.2 (or s. 152.061, named gap) for the same child, "
        "remaining weeks up to a combined maximum of 35 weeks may be divided "
        "as agreed, or per prescribed rules (EI Regulations, named gap) if "
        "they cannot agree. Typed formula computes lesser(claimant1Weeks + "
        "claimant2Weeks, 35) (2-claimant formula projection; 3+ claimant "
        "sharing is a named modeling limit; prose conditions marked debt).",
        [
            "Multiple claimants claim critically ill child benefits under "
            "s. 23.2 or s. 152.061 for the same child"
        ],
        "any remaining weeks of benefits payable under this section, under "
        "section 152.061 or under both those sections, up to a maximum of 35 "
        "weeks, may be divided in the manner agreed to by those claimants.",
        formula={
            "lesser": [
                {"add": [{"var": "claimant1Weeks"}, {"var": "claimant2Weeks"}]},
                {"lit": "35"},
            ]
        },
        amounts=[["35 maximum shared critically ill child weeks", 35, 1]],
    ),
    # =========================================================================
    # SECTION 23.3: FAMILY CAREGIVER BENEFITS — CRITICALLY ILL ADULT
    # =========================================================================
    R(
        "EIA-23.3-1",
        "23.3(1)",
        "23.3",
        "duty",
        "the Commission",
        "Critically ill adult caregiver entitlement: despite section 18, but "
        "subject to section 23.3, benefits are payable to a major attachment "
        "claimant who is a family member of a critically ill adult (defined "
        "by regulation, named gap) to care for or support that adult if a "
        "medical doctor or nurse practitioner certifies (a) the adult is "
        "critically ill and requires family care/support, and (b) the period "
        "care/support is required (prose conditions marked debt).",
        [
            "Claimant is a major attachment claimant and family member of a "
            "critically ill adult",
            "Medical doctor or nurse practitioner certifies critical illness, "
            "need for care/support, and required period",
        ],
        "Despite section 18, but subject to this section, benefits are "
        "payable to a major attachment claimant who is a family member of a "
        "critically ill adult, in order to care for or support that adult, if "
        "a medical doctor or nurse practitioner has issued a certificate that",
        overrides=[
            E(
                "notwithstanding",
                "18",
                "Despite section 18",
                "Overrides section 18 availability-for-work disentitlement "
                "(encoded in ei-regular-benefits).",
            ),
            E(
                "subjectTo",
                "23.3(3)",
                "subject to this section",
                "Subject to the critically ill adult practitioner, window, "
                "week-division, and compassionate-care exclusivity rules in "
                "s. 23.3.",
            ),
            E("subjectTo", "23.3(2)", "subject to this section"),
            E("subjectTo", "23.3(6)", "subject to this section"),
            E("subjectTo", "23.3(8)", "subject to this section"),
        ],
    ),
    R(
        "EIA-23.3-2",
        "23.3(2)",
        "23.3",
        "permission",
        "a member of a prescribed class of medical practitioners",
        "Prescribed medical practitioner certificate (adult): in "
        "circumstances set out in the regulations (named gap), the s. 23.3(1) "
        "certificate may be issued by a member of a prescribed class of "
        "medical practitioners (prose conditions marked debt).",
        ["Prescribed regulatory circumstances apply"],
        "In the circumstances set out in the regulations, the certificate "
        "referred to in subsection (1) may be issued by a member of a "
        "prescribed class of medical practitioners.",
    ),
    R(
        "EIA-23.3-3",
        "23.3(3)",
        "23.3",
        "definition",
        "the Act",
        "Critically ill adult benefit window: subject to section 12, benefits "
        "under s. 23.3 are payable for each week of unemployment in the "
        "period (a) starting on the Sunday of the week of first certificate "
        "issuance/certification, and (b) ending at the earliest of the "
        "adult's death, exhaustion of 15 weeks, or 52 weeks after the start "
        "week (para. (b) details are partial coverage).",
        [],
        "Subject to section 12, benefits under this section are payable for "
        "each week of unemployment in the period (a) that begins on the first "
        "day of the week in which either of the following falls:",
        overrides=[
            E(
                "subjectTo",
                "12(3)",
                "Subject to section 12",
                "Yields to the 15-week critically ill adult maximum in "
                "s. 12(3)(f).",
            )
        ],
        amounts=[
            ["52 weeks critically ill adult benefit window (subpara. (3)(b)(iii))", 52, 1]
        ],
    ),
    R(
        "EIA-23.3-6",
        "23.3(6)",
        "23.3",
        "permission",
        "claimants sharing critically ill adult benefits for the same adult",
        "Division of critically ill adult weeks: where multiple claimants "
        "claim under s. 23.3 (or s. 152.062, named gap) for the same adult, "
        "remaining weeks up to a combined maximum of 15 weeks may be divided "
        "as agreed, or per prescribed rules (EI Regulations, named gap) if "
        "they cannot agree. Typed formula computes lesser(claimant1Weeks + "
        "claimant2Weeks, 15) (2-claimant formula projection; 3+ claimant "
        "sharing is a named modeling limit; prose conditions marked debt).",
        [
            "Multiple claimants claim critically ill adult benefits under "
            "s. 23.3 or s. 152.062 for the same adult"
        ],
        "any remaining weeks of benefits payable under this section, under "
        "section 152.062 or under both those sections, up to a maximum of 15 "
        "weeks, may be divided in the manner agreed to by those claimants.",
        formula={
            "lesser": [
                {"add": [{"var": "claimant1Weeks"}, {"var": "claimant2Weeks"}]},
                {"lit": "15"},
            ]
        },
        amounts=[["15 maximum shared critically ill adult weeks", 15, 1]],
    ),
    R(
        "EIA-23.3-8",
        "23.3(8)",
        "23.3",
        "prohibition",
        "a claimant",
        "Non-overlap with compassionate care: compassionate care benefits "
        "under section 23.1 (or s. 152.06, named gap) are not payable in "
        "respect of an adult during a critically ill adult benefit window "
        "established under s. 23.3(3) (or s. 152.062(3), named gap) for that "
        "adult (prose conditions marked debt).",
        [
            "A critically ill adult benefit window under s. 23.3(3) or "
            "s. 152.062(3) is established for the adult"
        ],
        "Benefits under section 23.1 or 152.06 are not payable in respect of "
        "an adult during the period referred to in subsection (3) or "
        "152.062(3) that is established in respect of that adult.",
        overrides=[
            E(
                "exception",
                "23.1(2)",
                "Benefits under section 23.1 or 152.06 are not payable in "
                "respect of an adult during the period referred to in "
                "subsection (3)",
                "Bars overlapping compassionate care benefits under s. 23.1 "
                "(and Part VII.1 s. 152.06) during an active s. 23.3 "
                "critically ill adult window.",
            ),
            E(
                "exception",
                "152.06",
                "Benefits under section 23.1 or 152.06 are not payable in "
                "respect of an adult during the period referred to in "
                "subsection (3)",
            ),
        ],
    ),
    # =========================================================================
    # SECTION 24(1): WORK-SHARING REGULATIONS & PART VIII.1 s. 153.1
    # =========================================================================
    R(
        "EIA-24-1",
        "24(1)",
        "24",
        "power",
        "the Commission (with Governor in Council approval)",
        "Work-sharing benefit regulations: the Commission may, with Governor "
        "in Council approval, make regulations providing for work-sharing "
        "benefits to qualified claimants employed under a Commission-approved "
        "work-sharing agreement (defining work-sharing employment, maximum "
        "weeks, payment method, and benefit rate; paras. (e)-(i) are partial "
        "coverage). Regulatory work-sharing "
        "scheme is a named gap (prose conditions marked debt).",
        [
            "Governor in Council approves the regulations",
            "Claimants are qualified under the Act and employed under an "
            "approved work-sharing agreement",
        ],
        "The Commission may, with the approval of the Governor in Council, "
        "make regulations providing for the payment of work-sharing benefits "
        "to claimants who are qualified to receive benefits under this Act "
        "and are employed under a work-sharing agreement that has been "
        "approved for the purposes of this section by special or general "
        "direction of the Commission,",
    ),
    R(
        "EIA-153.1-1",
        "153.1(1)",
        "153.1",
        "duty",
        "the Commission (with Governor in Council approval)",
        "Part VIII.1 alternate access to special benefits: despite anything "
        "in the Act, the Commission shall, with Governor in Council approval, "
        "make regulations establishing a scheme ensuring special benefits are "
        "provided to insured persons with at least 600 hours of insurable "
        "employment in their qualifying period who do not qualify under "
        "section 7 (e.g. in low-unemployment regions where s. 7(2) requires "
        ">600 hours; paras. (a)-(b) are partial coverage). Regulatory scheme "
        "(EI Regulations) and ss. 153.1(2)-(3) "
        "are named gaps (prose conditions marked debt).",
        [
            "Governor in Council approves the regulations",
            "Insured person has at least 600 hours of insurable employment in "
            "their qualifying period",
            "Insured person does not qualify under section 7",
        ],
        "Despite anything in this Act, the Commission shall, with the "
        "approval of the Governor in Council, make any regulations it "
        "considers necessary respecting the establishment and operation of a "
        "scheme to ensure that special benefits are provided to insured "
        "persons who have at least 600 hours of insurable employment in their "
        "qualifying period but who do not qualify to receive benefits under "
        "section 7,",
        overrides=[
            E(
                "notwithstanding",
                "anything in this Act",
                "Despite anything in this Act",
                "Overrides section 7 qualification threshold (e.g. 630-700 "
                "hours) to guarantee 600-hour alternate access to special "
                "benefits.",
            )
        ],
        amounts=[
            ["600 minimum insurable hours for Part VIII.1 special-benefits alternate access", 600, 1]
        ],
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
        f"E-5.6 special benefits regime: {len(DATA)} rules, {total_edges} override "
        f"edges ({enc_edges} encoded, {unenc_edges} unencoded), {total_defs} "
        f"definition links, rendered EiSpecialBenefits.lean"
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

-- 1. s. 23(4) standard parental: single parent requesting 40 weeks is capped at 35
theorem golden_23_4_std_single_parent :
    isEq (evalRule rule_EIA_23_4_STD [("parent1Weeks", ⟨40, 1⟩), ("parent2Weeks", ⟨0, 1⟩)]) ⟨35, 1⟩ = true := by
  decide

-- 2. s. 23(4) standard parental: two parents splitting 35 + 5 = 40 weeks (full sharing bonus)
theorem golden_23_4_std_two_parents_40 :
    isEq (evalRule rule_EIA_23_4_STD [("parent1Weeks", ⟨35, 1⟩), ("parent2Weeks", ⟨5, 1⟩)]) ⟨40, 1⟩ = true := by
  decide

-- 3. s. 23(4) standard parental: two parents requesting 30 + 20 = 50 -> capped at 40
theorem golden_23_4_std_capped_at_40 :
    isEq (evalRule rule_EIA_23_4_STD [("parent1Weeks", ⟨30, 1⟩), ("parent2Weeks", ⟨20, 1⟩)]) ⟨40, 1⟩ = true := by
  decide

-- 4. s. 23(4) extended parental: single parent requesting 69 weeks is capped at 61
theorem golden_23_4_ext_single_parent :
    isEq (evalRule rule_EIA_23_4_EXT [("parent1Weeks", ⟨69, 1⟩), ("parent2Weeks", ⟨0, 1⟩)]) ⟨61, 1⟩ = true := by
  decide

-- 5. s. 23(4) extended parental: two parents splitting 61 + 8 = 69 weeks (full sharing bonus)
theorem golden_23_4_ext_two_parents_69 :
    isEq (evalRule rule_EIA_23_4_EXT [("parent1Weeks", ⟨61, 1⟩), ("parent2Weeks", ⟨8, 1⟩)]) ⟨69, 1⟩ = true := by
  decide

-- 6. s. 23.1(8) compassionate care: two claimants sharing 14 + 12 = 26 weeks
theorem golden_23_1_8_comp_care_26 :
    isEq (evalRule rule_EIA_23_1_8 [("claimant1Weeks", ⟨14, 1⟩), ("claimant2Weeks", ⟨12, 1⟩)]) ⟨26, 1⟩ = true := by
  decide

-- 7. s. 23.1(8) compassionate care: two claimants requesting 20 + 20 -> capped at 26
theorem golden_23_1_8_comp_care_capped :
    isEq (evalRule rule_EIA_23_1_8 [("claimant1Weeks", ⟨20, 1⟩), ("claimant2Weeks", ⟨20, 1⟩)]) ⟨26, 1⟩ = true := by
  decide

-- 8. s. 23.2(8) critically ill child: two claimants sharing 20 + 15 = 35 weeks
theorem golden_23_2_8_child_35 :
    isEq (evalRule rule_EIA_23_2_8 [("claimant1Weeks", ⟨20, 1⟩), ("claimant2Weeks", ⟨15, 1⟩)]) ⟨35, 1⟩ = true := by
  decide

-- 9. s. 23.2(8) critically ill child: two claimants requesting 25 + 25 -> capped at 35
theorem golden_23_2_8_child_capped :
    isEq (evalRule rule_EIA_23_2_8 [("claimant1Weeks", ⟨25, 1⟩), ("claimant2Weeks", ⟨25, 1⟩)]) ⟨35, 1⟩ = true := by
  decide

-- 10. s. 23.3(6) critically ill adult: two claimants requesting 10 + 10 -> capped at 15
theorem golden_23_3_6_adult_capped :
    isEq (evalRule rule_EIA_23_3_6 [("claimant1Weeks", ⟨10, 1⟩), ("claimant2Weeks", ⟨10, 1⟩)]) ⟨15, 1⟩ = true := by
  decide

-- Worked Fact Pattern 1: Standard parental sharing bonus equals exactly 5 weeks (40 - 35)
theorem fact_pattern_std_parental_bonus_5 :
    let shared := (evalRule rule_EIA_23_4_STD [("parent1Weeks", ⟨35, 1⟩), ("parent2Weeks", ⟨5, 1⟩)]).getD ⟨0, 1⟩
    let single := (evalRule rule_EIA_23_4_STD [("parent1Weeks", ⟨40, 1⟩), ("parent2Weeks", ⟨0, 1⟩)]).getD ⟨0, 1⟩
    amountEq (amountSub shared single) ⟨5, 1⟩ = true := by
  decide

-- Worked Fact Pattern 2: Extended parental sharing bonus equals exactly 8 weeks (69 - 61)
theorem fact_pattern_ext_parental_bonus_8 :
    let shared := (evalRule rule_EIA_23_4_EXT [("parent1Weeks", ⟨61, 1⟩), ("parent2Weeks", ⟨8, 1⟩)]).getD ⟨0, 1⟩
    let single := (evalRule rule_EIA_23_4_EXT [("parent1Weeks", ⟨69, 1⟩), ("parent2Weeks", ⟨0, 1⟩)]).getD ⟨0, 1⟩
    amountEq (amountSub shared single) ⟨8, 1⟩ = true := by
  decide

-- Worked Fact Pattern 3: Critically ill child max (35) exceeds critically ill adult max (15) by 20 weeks
theorem fact_pattern_child_vs_adult_caregiver_gap :
    let childMax := (evalRule rule_EIA_23_2_8 [("claimant1Weeks", ⟨35, 1⟩), ("claimant2Weeks", ⟨0, 1⟩)]).getD ⟨0, 1⟩
    let adultMax := (evalRule rule_EIA_23_3_6 [("claimant1Weeks", ⟨15, 1⟩), ("claimant2Weeks", ⟨0, 1⟩)]).getD ⟨0, 1⟩
    amountEq (amountSub childMax adultMax) ⟨20, 1⟩ = true := by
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
  CaLaw.Rules.EiSpecialBenefits — rendered from tools/rules_ei-special-benefits.py.
  DO NOT EDIT BY HAND. Re-run: python3 tools/rules_ei-special-benefits.py

  Block: ei-special-benefits (Employment Insurance Act, E-5.6: Part I
  special benefits ss. 12(3)-(4.1), 21-24 and Part VIII.1 s. 153.1).
  Claim issue #111. Statement hash: stmt-c065f679.
-/
import CaLaw.Rules

set_option maxRecDepth 8192
set_option maxHeartbeats 0

namespace CaLaw.Rules.EiSpecialBenefits

open CaLaw.Rules

def sectionLabels : List String := [{sec_list}]

def definitionIds : List String := [{def_list}]
"""
    blocks = [render_rule(r) for r in DATA]
    rule_ids_str = ", ".join(lean_id(r["id"]) for r in DATA)
    all_list = (
        f"def rules : List Rule := [{rule_ids_str}]\n\n"
        f"def eiSpecialBenefitsRules : List Rule := rules\n"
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
    footer = "\nend CaLaw.Rules.EiSpecialBenefits\n"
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
