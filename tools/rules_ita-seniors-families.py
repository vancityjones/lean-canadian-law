#!/usr/bin/env python3
"""Rules layer: Income Tax Act (I-3.3), block ita-seniors-families:
Seniors and families — pension income splitting (s. 60.03, s. 56(1)(a.2),
s. 60(c)), pension income credit (s. 118(3), (7), (8), (8.1)), Canada caregiver
amounts and family limitations (s. 118(1)(b.1), (d), (e), infirm caregiver
supplements in (a)(ii)/(b)(iv), s. 118(4)-(6), (9.1)), EI/QPIP/CPP credit
(s. 118.7), adoption expense tax credit (s. 118.01), home accessibility tax
credit (s. 118.041), and unused credit transfers to spouse/common-law partner
or parent/grandparent (ss. 118.8, 118.81, 118.9), closed over the live
s. 248(1), s. 252, and s. 257 definitions they use.

Statement hash: stmt-6dae7186 (claim issue #60).

Schema note: CaLaw.Rules.RuleKind has no separate `deeming` or `reading` kind,
so statutory deeming and interpretive reading rules (s. 257, s. 60.03(2),
s. 118(4)(a.2), s. 118(8.1), s. 118(9.1), s. 118.041(6), s. 118.041(7)) are
encoded as `kind = definition` with explicit `.deeming` / `.forGreaterCertainty`
override edges.

Run: python3 tools/rules_ita-seniors-families.py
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
BLOCK = "ita-seniors-families"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "SeniorsFamilies.lean")
NAMESPACE = "CaLaw.Rules.SeniorsFamilies"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

VARS = {
    "adoptionExpenses",
    "algebraicResult",
    "appropriatePct",
    "bpa",
    "caregiverDAmount",
    "cppEmpMax",
    "cppEmployee",
    "cppSelfEmp",
    "cppSelfMax",
    "dbLimit",
    "deathBenefitReceived",
    "dependantIncome",
    "designatedAmount",
    "eiMaxPremiums",
    "eiPremiums",
    "electedAmount",
    "eligibleSpouseCredits",
    "infirmSupplementC",
    "infirmSupplementD",
    "monthFraction",
    "personIncome",
    "priorDeathBenefitsReceived",
    "qpipEmpMax",
    "qpipEmployee",
    "qpipSelfEmp",
    "qpipSelfMax",
    "qualifyingChildCount",
    "qualifyingExpenditures",
    "rcaLifeAnnuityIfAttained65",
    "reimbursements",
    "s118Epi",
    "s6003Epi",
    "s60eDeduct",
    "s60gDeduct",
    "splitPensionAmount",
    "spousalOrDepAmount",
    "spouseIncome",
    "spouseTaxBase",
    "spouseTuition",
    "taxAfterSpecifiedCredits",
    "tuitionCredit",
    "tuitionTransferred",
    "vetBenefits",
    "vetIrb",
    "vetRisb",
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


# Reusable sub-expressions for s. 60.03(1)(b) RCA cap (age 65+) and (c) Veterans cap
_RCA_CAP = lesser(
    var("rcaLifeAnnuityIfAttained65"),
    excess(mul(lit(35), var("dbLimit")), var("s118Epi")),
)
_VET_CAP = lesser(
    var("vetBenefits"),
    excess(mul(lit(35), var("dbLimit")), add(var("s118Epi"), _RCA_CAP)),
)

DATA = [
    # =====================================================================
    # Part A: Core s. 248(1), s. 252, and s. 257 definition closure (23 rules)
    # =====================================================================
    rule(
        "SF-248-AMOUNT", "248(1)", "248", "definition", "the Act",
        "In this Act, “amount” means money, rights, or things expressed in terms of the amount of money or the value in terms of money of the right or thing, except for specialized stock-dividend valuation rules in paras. (a)–(c) (ss. 112(2.1)/(2.2)/(2.4), 187.2, 187.3, 258(3)/(5), outside this block).",
        overrides=[
            edge("exception", "stock dividend valuation rules in s. 248(1) 'amount' paras. (a)-(c)",
                 "except that",
                 "specialized stock-dividend valuation rules in paras. (a)-(c) are outside this block"),
        ],
        quote="amount means money, rights or things expressed in terms of the amount of money or the value in terms of money of the right or thing,",
    ),
    rule(
        "SF-248-APPROPRIATE-PCT", "248(1)", "248", "definition", "the Act",
        "In this Act, “appropriate percentage” for a taxation year means the lowest percentage referred to in subsection 117(2) for the taxation year (s. 117(2) rate brackets are outside this block).",
        quote="appropriate percentage , for a taxation year, means the lowest percentage referred to in subsection 117(2) for the taxation year;",
    ),
    rule(
        "SF-248-CLP", "248(1)", "248", "definition", "the Act",
        "In this Act, “common-law partner” of a taxpayer at any time means a person who cohabits at that time in a conjugal relationship with the taxpayer and (a) has so cohabited throughout the 12-month period that ends at that time, or (b) would be the parent of a child of whom the taxpayer is a parent if this Act were read without reference to paragraphs 252(1)(c) and (e) and subparagraph 252(2)(a)(iii); once cohabiting in a conjugal relationship, they are deemed to continue cohabiting at any particular time after that time unless living separate and apart at the particular time for a period of at least 90 days that includes the particular time because of a breakdown of their conjugal relationship.",
        conditions=[
            "cohabits at that time in a conjugal relationship with the taxpayer AND either (a) throughout the 12-month period ending at that time or (b) would be the parent of a child of whom the taxpayer is a parent read without reference to s. 252(1)(c) and (e) and s. 252(2)(a)(iii)",
            "deemed to continue cohabiting at any particular time thereafter unless living separate and apart at the particular time for a period of at least 90 days that includes the particular time because of a breakdown of their conjugal relationship",
        ],
        overrides=[
            edge("exception", "252(1)",
                 "if this Act were read without reference to paragraphs 252(1)(c) and (e) and subparagraph 252(2)(a)(iii)",
                 "disapplies s. 252(1)(c) and (e) extended child meanings when testing common-child parenthood"),
            edge("exception", "252(2)",
                 "if this Act were read without reference to paragraphs 252(1)(c) and (e) and subparagraph 252(2)(a)(iii)",
                 "disapplies s. 252(2)(a)(iii) parent-in-law meaning when testing common-child parenthood"),
            edge("deeming", "continued conjugal cohabitation unless separated for at least 90 days including the particular time due to breakdown",
                 "deemed to be cohabiting in a conjugal relationship unless they were living separate and apart at the particular time for a period of at least 90 days that includes the particular time because of a breakdown of their conjugal relationship",
                 "preserves common-law partner status across brief separations under 90 days"),
        ],
        quote="common-law partner , with respect to a taxpayer at any time, means a person who cohabits at that time in a conjugal relationship with the taxpayer and",
        amounts=[("clp_cohabitation_months", 12, 1), ("clp_separation_min_days", 90, 1)],
        def_links=["SF-248-TAXPAYER", "SF-248-PERSON", "SF-252-1", "SF-252-2A"],
    ),
    rule(
        "SF-248-CLSHIP", "248(1)", "248", "definition", "the Act",
        "In this Act, “common-law partnership” means the relationship between two persons who are common-law partners of each other.",
        quote="common-law partnership means the relationship between two persons who are common-law partners of each other;",
        def_links=["SF-248-PERSON", "SF-248-CLP"],
    ),
    rule(
        "SF-248-DEATH-BENEFIT", "248(1)", "248", "definition", "the Act",
        "In this Act, “death benefit” means the total of all amounts received by a taxpayer in a taxation year on or after the death of an employee in recognition of the employee's service in an office or employment, minus: (a) where the taxpayer is the only person who has received such an amount and who is a surviving spouse or common-law partner of the employee, the lesser of (i) the total so received by the taxpayer in the year and (ii) the excess, if any, of $10,000 over the total of all such amounts received by the taxpayer in preceding taxation years on or after the employee's death; or (b) where the taxpayer is not the surviving spouse or common-law partner, the lesser of (i) the total so received by the taxpayer in the year and (ii) the proportion (B/C) of the excess of $10,000 over total amounts ever received by the surviving spouse or common-law partner that (i) bears to total amounts ever received by all taxpayers other than the surviving spouse or common-law partner. The typed formula encodes branch (a) (`excess(deathBenefitReceived, lesser(deathBenefitReceived, excess(10000, priorDeathBenefitsReceived)))`); branch (b) requires variable-by-variable proration B/C. Bilingual parity note: FR (a)(ii) reads 'au cours des années d’imposition antérieures au décès de l’employé ou postérieurement', which could be misread as years before death; EN ('in preceding taxation years on or after the death') is clear and followed.",
        conditions=[
            "total amounts received by a taxpayer in a taxation year on or after an employee's death in recognition of service in an office or employment",
            "(a) sole surviving spouse/common-law partner recipient: minus lesser(yearReceived, excess($10,000, priorYearsReceivedOnOrAfterDeath))",
            "(b) non-surviving-spouse recipient: minus lesser(yearReceived, excess($10,000, spouseReceivedEver) × (yearReceived / allOthersReceivedEver))",
        ],
        quote="death benefit means the total of all amounts received by a taxpayer in a taxation year on or after the death of an employee in recognition of the employee’s service in an office or employment",
        formula=excess(
            var("deathBenefitReceived"),
            lesser(var("deathBenefitReceived"), excess(lit(10000), var("priorDeathBenefitsReceived"))),
        ),
        amounts=[("death_benefit_exemption_cap_dollars", 10000, 1)],
        def_links=["SF-248-AMOUNT", "SF-248-TAXPAYER", "SF-248-CLP", "SF-248-PERSON"],
    ),
    rule(
        "SF-248-FILING-DUE-DATE", "248(1)", "248", "definition", "the Act",
        "In this Act, “filing-due date” for a taxation year of a taxpayer means the day on or before which the taxpayer's Part I return of income for the year is required to be filed (or would be required if tax under Part I were payable by the taxpayer for the year). Return filing deadlines live in s. 150 (outside this block).",
        quote="filing-due date for a taxation year of a taxpayer means the day on or before which the taxpayer’s return of income under Part I for the year is required to be filed or would be required to be filed if tax under that Part were payable by the taxpayer for the year;",
        def_links=["SF-248-TAXPAYER"],
    ),
    rule(
        "SF-248-INDIVIDUAL", "248(1)", "248", "definition", "the Act",
        "In this Act, “individual” means a person other than a corporation.",
        quote="individual means a person other than a corporation;",
        def_links=["SF-248-PERSON"],
    ),
    rule(
        "SF-248-MINISTER", "248(1)", "248", "definition", "the Act",
        "In this Act, “Minister” means the Minister of National Revenue.",
        quote="Minister means the Minister of National Revenue;",
    ),
    rule(
        "SF-248-PERSON", "248(1)", "248", "definition", "the Act",
        "In this Act, “person”, or any word or expression descriptive of a person (FR adds separate sentence: 'La notion est visée dans des formulations générales, impersonnelles ou comportant des pronoms ou adjectifs indéfinis'), includes any corporation, any entity exempt because of subsection 149(1) from tax under Part I on all or part of the entity's taxable income, and the heirs, executors, liquidators of a succession, administrators, or other legal representatives of such a person according to the law of that part of Canada to which the context extends (s. 149(1) is outside this block).",
        quote="person , or any word or expression descriptive of a person, includes any corporation, and any entity exempt, because of subsection 149(1), from tax under Part I",
    ),
    rule(
        "SF-248-PRESCRIBED", "248(1)", "248", "definition", "the Act",
        "In this Act, “prescribed” means (a) in the case of a form, the information to be given on a form or the manner of filing a form, authorized by the Minister, (a.1) in the case of the manner of making or filing an election, authorized by the Minister, and (b) in any other case, prescribed by regulation (FR: 'par règlement du gouverneur en conseil') or determined in accordance with rules prescribed by regulation. Income Tax Regulations and Ministerial forms are outside this block.",
        quote="prescribed means (a) in the case of a form, the information to be given on a form or the manner of filing a form, authorized by the Minister,",
        def_links=["SF-248-MINISTER"],
    ),
    rule(
        "SF-248-RPP", "248(1)", "248", "definition", "the Act",
        "In this Act, “registered pension plan” means a pension plan (other than a pooled pension plan) registered by the Minister for the purposes of the Act whose registration has not been revoked (registration rules in s. 147.1 are outside this block).",
        quote="registered pension plan means a pension plan (other than a pooled pension plan) that has been registered by the Minister for the purposes of this Act and whose registration has not been revoked;",
        def_links=["SF-248-MINISTER"],
    ),
    rule(
        "SF-248-RCA", "248(1)", "248", "definition", "the Act",
        "In this Act, “retirement compensation arrangement” means a plan or arrangement under which contributions (other than payments made to acquire an interest in a life insurance policy) are made by an employer or former employer of a taxpayer, or a non-arm's-length person, to another person or partnership (the 'custodian') in connection with benefits that are to be or may be received or enjoyed by any person on, after, or in contemplation of any substantial change in services rendered by the taxpayer, retirement, or loss of office or employment, excluding paras. (a)–(n); and where a particular person holds property in trust under an arrangement that would be an RCA if held by another person, it is deemed to be an RCA of which the particular person is the custodian.",
        conditions=[
            "excludes: (a) RPP, (a.1) PRPP, (b) disability or income maintenance insurance plan with an insurance corporation, (c) DPSP, (d) employees profit sharing plan, (e) RRSP, (f) employee trust, (f.1) employee life and health trust, (g) group sickness or accident insurance plan, (h) supplementary unemployment benefit plan, (i) s. 149(1)(y) vacation pay trust, (j) qualifying professional athlete's salary-deferral plan, (k) salary deferral arrangement, (l) non-athlete plan maintained primarily for non-residents for services outside Canada, (m) insurance policy, (n) prescribed plan or arrangement (external definitions outside this block)",
            "closing deeming: if a particular person holds property in trust under an arrangement that would be an RCA if held by another person, the arrangement is deemed an RCA with that particular person as custodian",
        ],
        overrides=[
            edge("deeming", "property held in trust deemed a retirement compensation arrangement with holder as custodian",
                 "the arrangement shall be deemed to be a retirement compensation arrangement of which the particular person is the custodian",
                 "treats self-trusteed arrangements as RCAs for s. 248(1) and Part XI.3"),
        ],
        quote="retirement compensation arrangement means a plan or arrangement under which contributions (other than payments made to acquire an interest in a life insurance policy) are made by an employer or former employer of a taxpayer,",
        def_links=["SF-248-TAXPAYER", "SF-248-PERSON", "SF-248-AMOUNT", "SF-248-PRESCRIBED", "SF-248-RPP"],
    ),
    rule(
        "SF-248-SCDE", "248(1)", "248", "definition", "the Act",
        "In this Act, “self-contained domestic establishment” means a dwelling-house, apartment, or other similar place of residence in which place a person as a general rule sleeps and eats.",
        quote="self-contained domestic establishment means a dwelling-house, apartment or other similar place of residence in which place a person as a general rule sleeps and eats;",
        def_links=["SF-248-PERSON"],
    ),
    rule(
        "SF-248-TAXPAYER", "248(1)", "248", "definition", "the Act",
        "In this Act, “taxpayer” includes any person whether or not liable to pay tax.",
        quote="taxpayer includes any person whether or not liable to pay tax;",
        def_links=["SF-248-PERSON"],
    ),
    rule(
        "SF-252-1", "252(1)", "252", "definition", "the Act",
        "In this Act, words referring to a “child” of a taxpayer include (a) a person of whom the taxpayer is the legal parent, (b) a person wholly dependent on the taxpayer for support (FR omits 'for support': 'entièrement à la charge du contribuable') of whom the taxpayer has (or immediately before the person attained age 19 had), in law or in fact, custody and control, (c) a child of the taxpayer's spouse or common-law partner, and (e) a spouse or common-law partner of a child of the taxpayer (bilingual divergence: FR (e) reads only 'le conjoint d’un enfant', unlike 'époux ou conjoint de fait' in (c); para. (d) repealed).",
        conditions=[
            "includes (a) legal child, (b) wholly dependent person under custody and control (or immediately before age 19), (c) child of spouse/common-law partner, (e) spouse/common-law partner of a child (FR: 'le conjoint d’un enfant')",
        ],
        quote="In this Act, words referring to a child of a taxpayer include (a) a person of whom the taxpayer is the legal parent; (b) a person who is wholly dependent on the taxpayer for support and of whom the taxpayer has, or immediately before the person attained the age of 19 years had, in law or in fact, the custody and control;",
        amounts=[("child_custody_age_limit", 19, 1)],
        def_links=["SF-248-TAXPAYER", "SF-248-PERSON", "SF-248-CLP"],
    ),
    rule(
        "SF-252-2A", "252(2)", "252", "definition", "the Act",
        "In this Act, words referring to a “parent” of a taxpayer include a person (i) whose child the taxpayer is, (ii) whose child the taxpayer had previously been within s. 252(1)(b), or (iii) who is a parent of the taxpayer's spouse or common-law partner.",
        quote="(a) a parent of a taxpayer include a person (i) whose child the taxpayer is, (ii) whose child the taxpayer had previously been within the meaning of paragraph 252(1)(b), or (iii) who is a parent of the taxpayer’s spouse or common-law partner;",
        def_links=["SF-248-TAXPAYER", "SF-248-PERSON", "SF-252-1", "SF-248-CLP"],
    ),
    rule(
        "SF-252-2B", "252(2)", "252", "definition", "the Act",
        "In this Act, words referring to a “brother” of a taxpayer include (i) the brother of the taxpayer's spouse or common-law partner, or (ii) the spouse or common-law partner of the taxpayer's sister.",
        quote="(b) a brother of a taxpayer include a person who is (i) the brother of the taxpayer’s spouse or common-law partner, or (ii) the spouse or common-law partner of the taxpayer’s sister;",
        def_links=["SF-248-TAXPAYER", "SF-248-PERSON", "SF-248-CLP", "SF-252-2C"],
    ),
    rule(
        "SF-252-2C", "252(2)", "252", "definition", "the Act",
        "In this Act, words referring to a “sister” of a taxpayer include (i) the sister of the taxpayer's spouse or common-law partner, or (ii) the spouse or common-law partner of the taxpayer's brother.",
        quote="(c) a sister of a taxpayer include a person who is (i) the sister of the taxpayer’s spouse or common-law partner, or (ii) the spouse or common-law partner of the taxpayer’s brother;",
        def_links=["SF-248-TAXPAYER", "SF-248-PERSON", "SF-248-CLP", "SF-252-2B"],
    ),
    rule(
        "SF-252-2D", "252(2)", "252", "definition", "the Act",
        "In this Act, words referring to a “grandparent” of a taxpayer include (i) the grandfather or grandmother of the taxpayer's spouse or common-law partner, or (ii) the spouse or common-law partner of the taxpayer's grandfather or grandmother.",
        quote="(d) a grandparent of a taxpayer include a person who is (i) the grandfather or grandmother of the taxpayer’s spouse or common-law partner, or (ii) the spouse or common-law partner of the taxpayer’s grandfather or grandmother;",
        def_links=["SF-248-TAXPAYER", "SF-248-PERSON", "SF-248-CLP"],
    ),
    rule(
        "SF-252-2E", "252(2)", "252", "definition", "the Act",
        "In this Act, words referring to an “aunt” or “uncle” of a taxpayer include the spouse or common-law partner of the taxpayer's aunt or uncle, as the case may be.",
        quote="(e) an aunt or uncle of a taxpayer include the spouse or common-law partner of the taxpayer’s aunt or uncle, as the case may be;",
        def_links=["SF-248-TAXPAYER", "SF-248-CLP"],
    ),
    rule(
        "SF-252-2F", "252(2)", "252", "definition", "the Act",
        "In this Act, words referring to a “great-aunt” or “great-uncle” of a taxpayer include the spouse or common-law partner of the taxpayer's great-aunt or great-uncle, as the case may be.",
        quote="(f) a great-aunt or great-uncle of a taxpayer include the spouse or common-law partner of the taxpayer’s great-aunt or great-uncle, as the case may be; and",
        def_links=["SF-248-TAXPAYER", "SF-248-CLP"],
    ),
    rule(
        "SF-252-2G", "252(2)", "252", "definition", "the Act",
        "In this Act, words referring to a “niece” or “nephew” of a taxpayer include the niece or nephew, as the case may be, of the taxpayer's spouse or common-law partner.",
        quote="(g) a niece or nephew of a taxpayer include the niece or nephew, as the case may be, of the taxpayer’s spouse or common-law partner.",
        def_links=["SF-248-TAXPAYER", "SF-248-CLP"],
    ),
    rule(
        "SF-257", "257", "257", "definition", "the Act",
        "Negative algebraic formula results deemed nil: except as specifically otherwise provided (FR: 'Sauf disposition contraire', omitting 'specifically'), where an amount or number required under the Act to be determined or calculated by or in accordance with an algebraic formula would otherwise be negative, it is deemed to be nil (0; FR: 'doit être considéré comme égal à zéro'). Typed formula computes the floor `greater(0, algebraicResult)`.",
        overrides=[
            edge("subjectTo", "provisions that specifically provide otherwise",
                 "Except as specifically otherwise provided",
                 "yields where a specific provision expressly allows a negative algebraic formula result"),
            edge("deeming", "negative algebraic formula amount or number deemed nil under the Act",
                 "if the amount or number when so determined or calculated would, but for this section, be a negative amount or number, it shall be deemed to be nil",
                 "floors Act-wide algebraic subtraction formulas at 0"),
        ],
        quote="Except as specifically otherwise provided, where an amount or a number is required under this Act to be determined or calculated by or in accordance with an algebraic formula, if the amount or number when so determined or calculated would, but for this section, be a negative amount or number, it shall be deemed to be nil.",
        formula=greater(lit(0), var("algebraicResult")),
        def_links=["SF-248-AMOUNT"],
    ),

    # =====================================================================
    # Part B: Pension Income Splitting (s. 60.03, s. 56(1)(a.2), s. 60(c)) — 12 rules
    # =====================================================================
    rule(
        "SF-60.03-1-EPI", "60.03(1)", "60.03", "definition", "the Act",
        "In s. 60.03, “eligible pension income” of an individual for a taxation year means the total of (a) the individual's s. 118(7) eligible pension income (`s118Epi`), (b) if the individual has attained age 65 before the end of the year, the lesser of (i) total payments made in the year to the individual out of or under an RCA that provides benefits that supplement benefits provided under an RPP (where that RPP is not an individual pension plan for Part LXXXIII of the Income Tax Regulations) in respect of a life annuity attributable to employment periods also covered under that RPP (`rcaLifeAnnuityIfAttained65`, which is 0 if under 65) and (ii) the excess, if any, of 35 × the Income Tax Regulations s. 8500(1) defined benefit limit (`dbLimit`) over para. (a), and (c) the lesser of (i) total amounts received in the year on account of a Veterans Well-being Act Part 2 retirement income security benefit or income replacement benefit determined under s. 19.1(1), s. 23(1)(b), or s. 26.1(1) of that Act (as modified, where applicable, under Part 5 of that Act) (`vetBenefits`) and (ii) the excess, if any, of 35 × `dbLimit` over (a) + (b). Veterans Well-being Act and Income Tax Regulations s. 8500(1) / Part LXXXIII are outside this block.",
        conditions=[
            "(a) s. 118(7) eligible pension income of the individual for the year (`s118Epi`)",
            "(b) `rcaLifeAnnuityIfAttained65` = 0 unless the individual attained age 65 before the end of the year; when age 65+, payments made in the year out of an RCA that supplements an RPP (where that RPP is not a Part LXXXIII individual pension plan), capped at excess(35 × defined benefit limit, (a))",
            "(c) no age gate: amounts received in the year on account of Veterans Well-being Act Part 2 RISB or IRB determined under s. 19.1(1), s. 23(1)(b), or s. 26.1(1) of that Act (as modified under Part 5), capped at excess(35 × defined benefit limit, (a) + (b))",
        ],
        quote="eligible pension income , of an individual for a taxation year, means the total of (a) the eligible pension income (as defined in subsection 118(7)) of the individual for the year,",
        formula=add(add(var("s118Epi"), _RCA_CAP), _VET_CAP),
        amounts=[("rca_split_age_threshold", 65, 1), ("db_limit_multiplier", 35, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-248-RCA", "SF-248-RPP", "SF-118-7-EPI"],
    ),
    rule(
        "SF-60.03-1-JE", "60.03(1)", "60.03", "definition", "the Act",
        "In s. 60.03, “joint election” in respect of a pensioner and a pension transferee for a taxation year means an election made jointly in prescribed form by the pensioner and pension transferee and filed with the Minister with both their returns of income for the taxation year on or before their respective filing-due dates for that year.",
        conditions=[
            "made jointly in prescribed form by the pensioner and pension transferee",
            "filed with the Minister with both returns of income for the taxation year on or before their respective filing-due dates",
        ],
        quote="joint election in respect of a pensioner and a pension transferee for a taxation year means an election made jointly in prescribed form by the pensioner and the pension transferee and filed with the Minister with both the pensioner’s and the pension transferee’s returns of income for the taxation year in respect of which the election is made, on or before their respective filing-due dates for the taxation year.",
        def_links=["SF-60.03-1-PENSIONER", "SF-60.03-1-PT", "SF-248-PRESCRIBED", "SF-248-MINISTER", "SF-248-FILING-DUE-DATE"],
    ),
    rule(
        "SF-60.03-1-PENSIONER", "60.03(1)", "60.03", "definition", "the Act",
        "In s. 60.03, “pensioner” for a taxation year means an individual who (a) receives eligible pension income in the taxation year, and (b) is resident in Canada (i) if the individual dies in the taxation year, immediately before death, or (ii) in any other case, at the end of the calendar year in which the taxation year ends.",
        conditions=[
            "(a) receives eligible pension income in the taxation year",
            "(b) resident in Canada immediately before death (if deceased in the year) or at the end of the calendar year in which the taxation year ends",
        ],
        quote="pensioner for a taxation year means an individual who (a) receives eligible pension income in the taxation year; and (b) is resident in Canada,",
        def_links=["SF-248-INDIVIDUAL", "SF-60.03-1-EPI"],
    ),
    rule(
        "SF-60.03-1-PI", "60.03(1)", "60.03", "definition", "the Act",
        "In s. 60.03, “pension income” has the meaning assigned by section 118.",
        quote="pension income has the meaning assigned by section 118.",
        def_links=["SF-118-7-PI"],
    ),
    rule(
        "SF-60.03-1-PT", "60.03(1)", "60.03", "definition", "the Act",
        "In s. 60.03, “pension transferee” for a taxation year means an individual who (a) is resident in Canada immediately before death (if deceased in the year) or at the end of the calendar year in which the taxation year ends, and (b) at any time in the taxation year is married to, or in a common-law partnership with, a pensioner (FR: 'est l’époux ou le conjoint de fait d’un pensionné') and is not, by reason of breakdown of their marriage or common-law partnership, living separate and apart from the pensioner at the end of the taxation year and for a period of at least 90 days commencing in the taxation year.",
        conditions=[
            "(a) resident in Canada immediately before death (if deceased in the year) or at the end of the calendar year in which the taxation year ends",
            "(b) married to or in a common-law partnership with a pensioner at any time in the year",
            "(b) carve-out: NOT living separate and apart at year-end and for a period of >= 90 days commencing in the taxation year due to breakdown of marriage or common-law partnership",
        ],
        quote="pension transferee for a taxation year means an individual who (a) is resident in Canada,",
        amounts=[("split_separation_min_days", 90, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-248-CLSHIP", "SF-248-CLP", "SF-60.03-1-PENSIONER"],
    ),
    rule(
        "SF-60.03-1-QPI", "60.03(1)", "60.03", "definition", "the Act",
        "In s. 60.03, “qualified pension income” has the meaning assigned by section 118.",
        quote="qualified pension income has the meaning assigned by section 118.",
        def_links=["SF-118-7-QPI"],
    ),
    rule(
        "SF-60.03-1-SPA", "60.03(1)", "60.03", "definition", "the Act",
        "In s. 60.03, “split-pension amount” for a taxation year is the amount elected (`electedAmount`) by a pensioner and pension transferee in a joint election for the year, not exceeding `0.5 × A × (B / C)`, where `A` is the pensioner's s. 60.03(1) eligible pension income (`s6003Epi`), `B` is the number of months in the pensioner's taxation year at any time during which the pensioner was married to or in a common-law partnership with the pension transferee, and `C` is the number of months in the pensioner's taxation year. The typed formula computes `lesser(electedAmount, 0.5 × s6003Epi × monthFraction)` where `monthFraction = B / C` with `0 <= B <= C` (variable-by-variable division has no Expr operator).",
        conditions=[
            "amount elected (`electedAmount`) by pensioner and pension transferee in a joint election for the taxation year, capped at 0.5 × s6003Epi × (B / C)",
            "monthFraction = B / C with 0 <= B <= C, where B counts every month in the pensioner's taxation year at any time during which the pensioner was married to or in a common-law partnership with the pension transferee and C is the number of months in that taxation year",
        ],
        quote="split-pension amount for a taxation year is the amount elected by a pensioner and a pension transferee in a joint election for the taxation year not exceeding the amount determined by the formula 0.5A × B/C",
        formula=lesser(var("electedAmount"), rate("1/2", mul(var("s6003Epi"), var("monthFraction")))),
        amounts=[("split_pension_max_rate", 1, 2)],
        def_links=["SF-248-AMOUNT", "SF-60.03-1-PENSIONER", "SF-60.03-1-PT", "SF-60.03-1-JE", "SF-60.03-1-EPI", "SF-248-CLSHIP", "SF-248-CLP"],
    ),
    rule(
        "SF-60.03-2", "60.03(2)", "60.03", "definition", "the Act",
        "Effect of pension income split for s. 118(3): where a pensioner and pension transferee have made a joint election for a taxation year (bilingual parity: EN reads 'made a joint election in a taxation year' while FR reads 'pour une année d’imposition'; FR reflects actual filing timing), (a) the pensioner is deemed not to have received the split-pension amount portion of their pension income, qualified pension income, or s. 60.03(1)(c)(i) Veterans benefits, and (b) the pension transferee is deemed to have received the split-pension amount (i) as pension income to the extent it was pension income to the pensioner, (ii) as qualified pension income to the extent it was qualified pension income to the pensioner, and (iii) as s. 60.03(1)(c)(i) Veterans benefits to that extent if the pension transferee has attained age 65 before the end of the taxation year.",
        conditions=[
            "pensioner and pension transferee have made a joint election for the taxation year (EN: 'in'; FR: 'pour')",
            "applies for the purpose of s. 118(3) pension income credit",
            "(b)(iii) Veterans benefits character transfers to pension transferee ONLY if the pension transferee has attained age 65 before the end of the taxation year",
        ],
        overrides=[
            edge("deeming", "118(3)",
                 "the pensioner is deemed not to have received the portion of the pensioner’s pension income, qualified pension income or an amount described in subparagraph (c)(i) of the definition eligible pension income in subsection (1), as the case may be, for the taxation year that is equal to the amount of the pensioner’s split-pension amount for that taxation year",
                 "(a) reduces pensioner's s. 118(3) credit base by the split-pension amount"),
            edge("deeming", "118(3)",
                 "(i) as pension income, to the extent that the split-pension amount was pension income to the pensioner,",
                 "(b)(i) deems transferee to receive pension income portion for s. 118(3)"),
            edge("deeming", "118(3)",
                 "(ii) as qualified pension income, to the extent that the split-pension amount was qualified pension income to the pensioner, and",
                 "(b)(ii) deems transferee to receive qualified pension income portion for s. 118(3)"),
            edge("deeming", "118(3)",
                 "(iii) as an amount described in subparagraph (c)(i) of the definition eligible pension income in subsection (1) to the extent that the split-pension amount was received by the pensioner as an amount described in subparagraph (c)(i) of that definition, if the pension transferee has attained the age of 65 years before the end of the taxation year.",
                 "(b)(iii) deems transferee age 65+ to receive s. 60.03(1)(c)(i) Veterans benefits portion for s. 118(3)"),
        ],
        quote="For the purpose of subsection 118(3), if a pensioner and a pension transferee have made a joint election in a taxation year,",
        amounts=[("transferee_veterans_split_age", 65, 1)],
        def_links=["SF-60.03-1-PENSIONER", "SF-60.03-1-PT", "SF-60.03-1-JE", "SF-60.03-1-PI", "SF-60.03-1-QPI", "SF-60.03-1-EPI", "SF-60.03-1-SPA", "SF-248-AMOUNT"],
    ),
    rule(
        "SF-60.03-3", "60.03(3)", "60.03", "prohibition", "a pensioner",
        "One joint election per year: a pensioner may file only one joint election under s. 60.03 for a particular taxation year.",
        quote="A pensioner may file only one joint election for a particular taxation year.",
        amounts=[("max_joint_elections_per_year", 1, 1)],
        def_links=["SF-60.03-1-PENSIONER", "SF-60.03-1-JE"],
    ),
    rule(
        "SF-60.03-4", "60.03(4)", "60.03", "applicationGate", "the Act",
        "False declaration invalidity: a s. 60.03 joint election is invalid if the Minister establishes that a pensioner or a pension transferee has knowingly or under circumstances amounting to gross negligence made a false declaration in the joint election.",
        conditions=[
            "Minister establishes that either the pensioner or pension transferee made a false declaration in the joint election",
            "false declaration was made knowingly or under circumstances amounting to gross negligence",
        ],
        overrides=[
            edge("exception", "60.03(1)",
                 "A joint election is invalid if the Minister establishes that a pensioner or a pension transferee has knowingly or under circumstances amounting to gross negligence made a false declaration in the joint election.",
                 "invalidates the s. 60.03(1) joint election and split-pension amount"),
            edge("exception", "60.03(2)",
                 "A joint election is invalid if the Minister establishes that a pensioner or a pension transferee has knowingly or under circumstances amounting to gross negligence made a false declaration in the joint election.",
                 "nullifies the s. 60.03(2) pension-credit reallocation"),
            edge("exception", "56(1)(a.2)",
                 "A joint election is invalid if the Minister establishes that a pensioner or a pension transferee has knowingly or under circumstances amounting to gross negligence made a false declaration in the joint election.",
                 "removes the transferee's s. 56(1)(a.2) split-pension income inclusion"),
            edge("exception", "60(c)",
                 "A joint election is invalid if the Minister establishes that a pensioner or a pension transferee has knowingly or under circumstances amounting to gross negligence made a false declaration in the joint election.",
                 "removes the pensioner's s. 60(c) split-pension deduction"),
        ],
        quote="A joint election is invalid if the Minister establishes that a pensioner or a pension transferee has knowingly or under circumstances amounting to gross negligence made a false declaration in the joint election.",
        def_links=["SF-60.03-1-JE", "SF-248-MINISTER", "SF-60.03-1-PENSIONER", "SF-60.03-1-PT"],
    ),
    rule(
        "SF-56-1-A2", "56(1)(a.2)", "56", "duty", "a taxpayer who is a pension transferee",
        "Pension income reallocation inclusion: without restricting the generality of section 3, in computing income for a taxation year, a taxpayer who is a pension transferee (as defined in s. 60.03(1)) must include any amount that is a split-pension amount (as defined in s. 60.03(1)) in respect of the pension transferee for the taxation year (`splitPensionAmount`).",
        conditions=[
            "taxpayer is a pension transferee as defined in s. 60.03(1)",
            "split-pension amount exists in respect of the pension transferee for the taxation year",
        ],
        quote="(a.2) where the taxpayer is a pension transferee (as defined in subsection 60.03(1)), any amount that is a split-pension amount (as defined in that subsection) in respect of the pension transferee for the taxation year;",
        formula=var("splitPensionAmount"),
        def_links=["SF-248-TAXPAYER", "SF-60.03-1-PT", "SF-248-AMOUNT", "SF-60.03-1-SPA"],
    ),
    rule(
        "SF-60-C", "60(c)", "60", "permission", "a taxpayer who is a pensioner",
        "Pension income reallocation deduction: there may be deducted in computing a taxpayer's income for a taxation year, such of the listed amounts as are applicable, where the taxpayer is a pensioner (as defined in s. 60.03(1)), any amount that is a split-pension amount (as defined in s. 60.03(1)) in respect of the pensioner for the taxation year (`splitPensionAmount`).",
        conditions=[
            "taxpayer is a pensioner as defined in s. 60.03(1)",
            "split-pension amount exists in respect of the pensioner for the taxation year",
        ],
        quote="(c) where the taxpayer is a pensioner (as defined in subsection 60.03(1)), any amount that is a split-pension amount (as defined in that subsection) in respect of the pensioner for the taxation year;",
        formula=var("splitPensionAmount"),
        def_links=["SF-248-TAXPAYER", "SF-60.03-1-PENSIONER", "SF-248-AMOUNT", "SF-60.03-1-SPA"],
    ),

    # =====================================================================
    # Part C: Pension Income Credit & Definitions (s. 118(3), (7), (8), (8.1)) — 6 rules
    # =====================================================================
    rule(
        "SF-118-3", "118(3)", "118", "permission", "an individual",
        "Pension credit: in computing Part I tax payable for a taxation year, an individual may deduct `A × B`, where `A` is the appropriate percentage for the year and `B` is the lesser of `$2,000` and the total of (i) the individual's s. 118(7) eligible pension income for the year (`s118Epi`), (ii) Veterans Well-being Act Part 2 retirement income security benefits received in the year (FR adds 'qui lui est à verser' — payable to the individual, matching s. 60.03(1)(c)(i)(A)) (`vetRisb`), and (iii) Veterans Well-being Act Part 2 income replacement benefits received in the year whose amount is determined under s. 19.1(1), s. 23(1)(b), or s. 26.1(1) of that Act (as modified, where applicable, under Part 5 of that Act) (`vetIrb`). Veterans Well-being Act is outside this block.",
        conditions=[
            "individual computing Part I tax payable for a taxation year",
            "credit base B capped at $2,000",
            "(b)(ii) Veterans Well-being Act Part 2 retirement income security benefit (FR: 'qui lui est à verser'); (b)(iii) Veterans Well-being Act Part 2 income replacement benefit determined under s. 19.1(1), s. 23(1)(b), or s. 26.1(1) (as modified under Part 5)",
        ],
        quote="For the purpose of computing the tax payable under this Part by an individual for a taxation year, there may be deducted an amount determined by the formula A × B where A is the appropriate percentage for the year; and B is the lesser of (a) $2,000, and (b) the total of",
        formula=mul(
            var("appropriatePct"),
            lesser(lit(2000), add(add(var("s118Epi"), var("vetRisb")), var("vetIrb"))),
        ),
        amounts=[("pension_credit_cap_dollars", 2000, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-248-APPROPRIATE-PCT", "SF-118-7-EPI"],
    ),
    rule(
        "SF-118-7-EPI", "118(7)", "118", "definition", "the Act",
        "For the purposes of s. 118(7) and s. 118(3), subject to ss. 118(8) and (8.1), “eligible pension income” of an individual for a taxation year means (a) if the individual has attained age 65 before the end of the taxation year, the pension income received by the individual in the year, and (b) if the individual has not attained age 65 before the end of the year, the qualified pension income received by the individual in the year.",
        conditions=[
            "subject to s. 118(8) exclusions and s. 118(8.1) bridging benefits deeming",
            "(a) attained age 65 before year-end -> pension income",
            "(b) under age 65 at year-end -> qualified pension income",
        ],
        overrides=[
            edge("subjectTo", "118(8)", "Subject to subsections (8) and (8.1)",
                 "yields to s. 118(8) exclusions (OAS, CPP/provincial plan, death benefits, deducted amounts, SDA/RCA/EBP/unfunded plans)"),
            edge("subjectTo", "118(8.1)", "Subject to subsections (8) and (8.1)",
                 "incorporates s. 118(8.1) bridging benefits deemed life annuity payments"),
        ],
        quote="Subject to subsections (8) and (8.1), for the purposes of this subsection and subsection (3), eligible pension income of an individual for a taxation year means",
        amounts=[("eligible_pension_age_threshold", 65, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-118-7-PI", "SF-118-7-QPI"],
    ),
    rule(
        "SF-118-7-PI", "118(7)", "118", "definition", "the Act",
        "For the purposes of s. 118(7) and s. 118(3), subject to ss. 118(8) and (8.1), “pension income” received by an individual in a taxation year means the total of (a) income-included amounts from (i) a life annuity out of a superannuation or pension plan (other than a PRPP) or specified pension plan, (ii) RRSP / amended-plan / s. 56(1)(d.2) annuity payments, (iii) RRIF / amended-fund payments, (iii.1) a payment (FR divergence: 'à titre de paiement périodique', periodic payment), other than a payment described in (a)(i), under a money purchase provision (s. 147.1(1)) of a registered pension plan or under a specified pension plan, (iii.2) s. 147.5 PRPP inclusions, (iii.3) an amount included under s. 146.5(2) (advanced life deferred annuity), (iv) DPSP / revoked-plan annuity payments, (v) s. 147(2)(k)(v) payments, and (vi) excess of s. 56(1)(d) annuity payments over s. 60(a) capital element, plus (b) s. 12.2 or 1952 Act s. 56(1)(d.1) accrued annuity income. Underlying plan sections and PRPP/SPP definitions are outside this block.",
        conditions=[
            "subject to s. 118(8) exclusions and s. 118(8.1) bridging benefits deeming",
            "(a) included in income for the year under any of (i) life annuity from superannuation/pension plan (excl. PRPP) or SPP, (ii) RRSP annuity, (iii) RRIF payment, (iii.1) non-(i) payment (FR: periodic payment) under RPP money purchase provision or SPP, (iii.2) s. 147.5 PRPP, (iii.3) s. 146.5(2) ALDA, (iv) DPSP annuity, (v) s. 147(2)(k)(v), (vi) s. 56(1)(d) annuity excess over s. 60(a)",
            "(b) included in income under s. 12.2 or 1952 Act s. 56(1)(d.1) accrued annuity income",
        ],
        overrides=[
            edge("subjectTo", "118(8)", "Subject to subsections (8) and (8.1)",
                 "yields to s. 118(8) pension income exclusions"),
            edge("subjectTo", "118(8.1)", "Subject to subsections (8) and (8.1)",
                 "incorporates s. 118(8.1) bridging benefits deeming"),
        ],
        quote="pension income received by an individual in a taxation year means the total of (a) the total of all amounts each of which is an amount included in computing the individual’s income for the year that is",
        def_links=["SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-248-RPP"],
    ),
    rule(
        "SF-118-7-QPI", "118(7)", "118", "definition", "the Act",
        "For the purposes of s. 118(7) and s. 118(3), subject to ss. 118(8) and (8.1), “qualified pension income” received by an individual in a taxation year means the total of income-included amounts described in (a) para. (a)(i) of 'pension income' (life annuity out of a superannuation/pension plan or specified pension plan), or (b) any of paras. (a)(ii)–(vi) or para. (b) of 'pension income' received by the individual as a consequence of the death of a spouse or common-law partner.",
        conditions=[
            "(a) life annuity out of superannuation/pension plan (excluding PRPP) or specified pension plan, OR",
            "(b) other pension income items (a)(ii)–(vi) or (b) received as a consequence of the death of a spouse or common-law partner",
        ],
        overrides=[
            edge("subjectTo", "118(8)", "Subject to subsections (8) and (8.1)",
                 "yields to s. 118(8) exclusions"),
            edge("subjectTo", "118(8.1)", "Subject to subsections (8) and (8.1)",
                 "incorporates s. 118(8.1) bridging benefits deeming"),
        ],
        quote="qualified pension income received by an individual in a taxation year means the total of all amounts each of which is an amount included in computing the individual’s income for the year and described in",
        def_links=["SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-118-7-PI", "SF-248-CLP"],
    ),
    rule(
        "SF-118-8-EXCL", "118(8)", "118", "definition", "the Act",
        "Exclusions from pension income and qualified pension income: for s. 118(7), neither 'pension income' nor 'qualified pension income' includes (a) OAS pension/supplement or similar provincial payment, (b) a benefit under the Canada Pension Plan or a provincial pension plan as defined in section 3 of that Act, (c) a death benefit, (d) the amount by which an included amount X exceeds the excess of X over total deductions (other than under s. 60(c)) in respect of that amount D (i.e., `lesser(X, D)`), (e) a payment out of or under an SDA, RCA, EBP, or employee trust, or (f) a payment (other than under the Judges Act or Lieutenant Governors Superannuation Act) where BOTH (i) the payment was in respect of services rendered to an employer by the individual, or the individual's spouse, common-law partner, or former spouse/common-law partner, as an employee, AND (ii) it was made under an unfunded supplemental plan/arrangement that would have been an RCA or EBP if funded through a trust. External Acts and SDA/EBP/employee trust definitions are outside this block.",
        conditions=[
            "excludes (a) OAS or similar provincial payment, (b) CPP or provincial pension plan (s. 3 CPP) benefit, (c) death benefit, (d) `excess(X, excess(X, D))` = `lesser(X, D)` where D is total deductions (other than s. 60(c)) in respect of the amount X, (e) SDA/RCA/EBP/employee trust payments",
            "excludes (f) non-Judges Act / non-Lieutenant Governors Superannuation Act payments where BOTH (i) in respect of services rendered to an employer by the individual or spouse/CLP/former spouse/CLP as an employee AND (ii) out of an unfunded supplemental plan that would have been an RCA or EBP if funded through a trust",
        ],
        overrides=[
            edge("exception", "118(7)",
                 "For the purposes of subsection (7), pension income and qualified pension income received by an individual in a taxation year do not include any amount that is",
                 "carves excluded government, death, deducted, and non-registered plan payments out of s. 118(7)"),
        ],
        quote="For the purposes of subsection (7), pension income and qualified pension income received by an individual in a taxation year do not include any amount that is",
        def_links=["SF-118-7-PI", "SF-118-7-QPI", "SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-248-DEATH-BENEFIT", "SF-248-RCA", "SF-248-CLP"],
    ),
    rule(
        "SF-118-8.1", "118(8.1)", "118", "definition", "the Act",
        "Bridging benefits: for s. 118(7), a payment in respect of a life annuity under a superannuation or pension plan is deemed to include periodic (at least annual) RPP bridging benefits where (a) the individual or their spouse/common-law partner/former spouse/common-law partner was a member under s. 147.1(1), (b) payable for a period ending no later than the end of the month following the month the member attains (or would have attained) age 65, and (c) the annualized amount does not exceed the sum of maximum OAS Part I benefits plus maximum CPP or provincial pension plan benefits (other than disability, death, or survivor benefits) for that calendar year. External OAS/CPP Acts and s. 147.1(1) are outside this block.",
        conditions=[
            "periodic RPP benefits payable not less frequently than annually",
            "(a) individual or spouse/CLP/former spouse/CLP was a s. 147.1(1) member of the RPP",
            "(b) payable period ends <= end of the month following the month member attains (or would have attained) age 65",
            "(c) annualized bridging benefit <= maximum calendar-year OAS Part I benefit + maximum CPP/provincial pension plan benefit (other than disability, death, or survivor benefits)",
        ],
        overrides=[
            edge("deeming", "118(7)",
                 "a payment in respect of a life annuity under a superannuation or pension plan is deemed to include a payment in respect of bridging benefits",
                 "brings qualifying early-retirement RPP bridging benefits into s. 118(7) pension income and qualified pension income"),
        ],
        quote="For the purposes of subsection (7), a payment in respect of a life annuity under a superannuation or pension plan is deemed to include a payment in respect of bridging benefits, being benefits payable under a registered pension plan on a periodic basis and not less frequently than annually to an individual where",
        amounts=[("bridging_benefit_age_limit", 65, 1)],
        def_links=["SF-248-RPP", "SF-248-INDIVIDUAL", "SF-248-CLP", "SF-248-AMOUNT", "SF-118-7-PI", "SF-118-7-QPI"],
    ),

    # =====================================================================
    # Part D: Caregiver Amounts & Family Limitations (s. 118(1), (4)-(6), (9.1)) — 17 rules
    # =====================================================================
    rule(
        "SF-118-1-A-CARE", "118(1)(a)", "118", "permission", "an individual supporting a spouse or common-law partner",
        "Spousal credit element C + C.01 − C.1 with infirm caregiver supplement (s. 118(1)(a) element C(A); FR: élément C(i)): where an individual is married or in a common-law partnership, supports the spouse/CLP, and does not live separate and apart due to breakdown, the pre-rate spousal credit component (ii) is `C + C.01 − C.1` (floored at 0 by s. 257), where `C` (`infirmSupplementC`) is `$2,150` (indexed under s. 117.1, outside this block) if the spouse or common-law partner is dependent on the individual by reason of mental or physical infirmity, and nil (`0`) in any other case; `C.01` is the s. 118(1.1) basic personal amount (`bpa`); and `C.1` is the spouse/CLP's income for the year (`spouseIncome`, read without s. 20(1)(ww) per s. 118(4)(a.2)). The typed formula computes the pre-rate component `excess(infirmSupplementC + bpa, spouseIncome)` (base BPA element (i) and outer `A × B` multiplication live in ita-non-refundable-credits so BPA is never double-counted and s. 118(1)(e) binds cleanly to pre-rate B amounts).",
        conditions=[
            "married or in a common-law partnership at any time in the year, supports the spouse/CLP, and is not living separate and apart due to breakdown",
            "infirmSupplementC = $2,150 if the spouse or common-law partner is dependent on the individual by reason of mental or physical infirmity; else 0",
            "if living separate and apart at year-end due to breakdown, C.1 is spouse/CLP income while married/in CLP and not so separated",
            "subject to s. 118(4)(a), (a.2) and s. 118(5)",
        ],
        quote="(ii) the amount determined by the formula C + C.01 − C.1 where C is (A) $2,150 if the spouse or common-law partner is dependent on the individual by reason of mental or physical infirmity, and (B) in any other case, nil,",
        formula=excess(add(var("infirmSupplementC"), var("bpa")), var("spouseIncome")),
        amounts=[("caregiver_infirm_spouse_supplement_dollars", 2150, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-248-APPROPRIATE-PCT", "SF-248-PERSON", "SF-248-CLP", "SF-248-CLSHIP", "SF-118-4-A2", "SF-257"],
    ),
    rule(
        "SF-118-1-B-CARE", "118(1)(b)", "118", "permission", "an individual described in s. 118(1)(b)(i)",
        "Wholly dependent person credit element D + D.01 − D.1 with infirm caregiver supplement (s. 118(1)(b) element D(A)(I)–(II); FR: élément D(i)(A)–(B)): where an individual not claiming s. 118(1)(a) meets s. 118(1)(b)(i) (not married/in CLP, or if married/in CLP neither supported nor lived with and not supported by spouse/CLP) and (ii) (at that time maintains, whether alone or jointly, a self-contained domestic establishment in which the individual lives and actually supports a related person wholly dependent on the individual, resident in Canada unless a child, under 18 or infirm or parent/grandparent), the pre-rate component (iv) is `D + D.01 − D.1` (floored at 0 by s. 257), where `D` (`infirmSupplementD`) is `$2,150` (indexed under s. 117.1) if (I) the dependent person is 18+ at year-end and is at any time in the year dependent on the individual by reason of mental or physical infirmity, OR (II) the dependent person is under 18 at year-end, not a child of the individual to whom para. (b.1) applies, who by reason of mental or physical infirmity is likely to be for a long and continuous period of indefinite duration dependent on others for significantly more assistance (FR divergence: 'dans une mesure plus importante', omitting 'significantly') in attending to personal needs and care than age peers AND is so dependent on the individual at any time in the year, and nil (`0`) otherwise. The typed formula computes the pre-rate component `excess(infirmSupplementD + bpa, dependantIncome)` (income read without s. 20(1)(ww) per s. 118(4)(a.2); base BPA element (iii) and outer `A × B` multiplication live in ita-non-refundable-credits).",
        conditions=[
            "individual does not claim s. 118(1)(a) and satisfies s. 118(1)(b)(i) (unmarried/not in CLP, or married/in CLP and neither supported nor lived with nor supported by spouse/CLP)",
            "satisfies s. 118(1)(b)(ii): at that time maintains (alone or jointly) a self-contained domestic establishment in which the individual lives and supports a related person wholly dependent on the individual",
            "infirmSupplementD = $2,150 if (I) dependent person >= 18 at year-end and dependent on the individual at any time in the year by reason of mental/physical infirmity, OR (II) dependent person < 18 at year-end (not a child covered by (b.1)) who by reason of mental/physical infirmity is likely for a long and continuous period of indefinite duration to depend on others for significantly more assistance (FR: 'dans une mesure plus importante') than age peers AND is so dependent on the individual at any time in the year; else 0",
            "subject to s. 118(4)(a), (a.1), (a.2), (b) and s. 118(5)–(5.1)",
        ],
        quote="(iv) the amount determined by the formula D + D.01 − D.1 where D is (A) $2,150 if (I) the dependent person is, at the end of the taxation year, 18 years of age or older and is, at any time in the year, dependent on the individual by reason of mental or physical infirmity,",
        formula=excess(add(var("infirmSupplementD"), var("bpa")), var("dependantIncome")),
        amounts=[("caregiver_infirm_dependant_supplement_dollars", 2150, 1), ("dependant_adult_age", 18, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-248-APPROPRIATE-PCT", "SF-248-PERSON", "SF-248-CLP", "SF-248-CLSHIP", "SF-248-SCDE", "SF-252-1", "SF-252-2A", "SF-252-2D", "SF-118-4-A2", "SF-257"],
    ),
    rule(
        "SF-118-1-B1", "118(1)(b.1)", "118", "permission", "a parent of an infirm child under 18",
        "Caregiver amount for infirm child under 18 (s. 118(1)(b.1)): in computing Part I tax payable, an individual may deduct `A × ($2,150 × qualifyingChildCount)` (indexed under s. 117.1, outside this block) for each child of the individual under age 18 at year-end who, by reason of mental or physical infirmity, is likely for a long and continuous period of indefinite duration to be dependent on others for significantly more assistance (FR divergence: 'dans une mesure plus importante', omitting 'significantly') in attending to personal needs and care compared to children of the same age, if (i) the child ordinarily resides throughout the year with the individual and another parent (as modified by s. 118(9.1) on birth/adoption/death), or (ii) otherwise, the individual may deduct — or could deduct if s. 118(4)(a), the 'or the same domestic establishment' limit in s. 118(4)(b), did not apply and the child had no income — under s. 118(1)(b) for the child.",
        conditions=[
            "for each qualifying child (`qualifyingChildCount`) of the individual under age 18 at the end of the taxation year",
            "by reason of mental or physical infirmity, likely for a long and continuous period of indefinite duration to depend on others for significantly more personal-care assistance (FR: 'dans une mesure plus importante') than age peers",
            "(i) child ordinarily resides throughout the year (s. 118(9.1) applies for birth/adoption/death) with the individual together with another parent, OR (ii) except if (i) applies, individual may (or hypothetically could, ignoring s. 118(4)(a), the 'same domestic establishment' limb of s. 118(4)(b), and the child's income) deduct under s. 118(1)(b) for the child",
            "subject to s. 118(4)(b.1) single-claimant rule and s. 118(5)–(5.1)",
        ],
        overrides=[
            edge("exception", "118(4)(a)",
                 "paragraph (4)(a) and the reference in paragraph (4)(b) to “or the same domestic establishment” did not apply to the individual for the taxation year",
                 "counterfactual disapplication of s. 118(4)(a) when testing hypothetical s. 118(1)(b) eligibility under (b.1)(ii)(B)"),
            edge("exception", "118(4)(b)",
                 "paragraph (4)(a) and the reference in paragraph (4)(b) to “or the same domestic establishment” did not apply to the individual for the taxation year",
                 "counterfactual disapplication of the 'same domestic establishment' limb of s. 118(4)(b) under (b.1)(ii)(B)"),
        ],
        quote="(b.1) $2,150 for each child, who is under the age of 18 years at the end of the taxation year, of the individual and who, by reason of mental or physical infirmity, is likely to be, for a long and continuous period of indefinite duration, dependent on others for significantly more assistance in attending to the child’s personal needs and care, when compared to children of the same age if",
        formula=mul(var("appropriatePct"), mul(lit(2150), var("qualifyingChildCount"))),
        amounts=[("caregiver_infirm_child_dollars", 2150, 1), ("infirm_child_age_limit", 18, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-248-APPROPRIATE-PCT", "SF-252-1", "SF-252-2A", "SF-118-9.1"],
    ),
    rule(
        "SF-118-1-D", "118(1)(d)", "118", "permission", "an individual supporting an infirm spouse, common-law partner, or adult dependant",
        "Canada caregiver credit (s. 118(1)(d)): per qualifying person (summed across all qualifying persons for the year, since E varies per person), in computing Part I tax payable an individual may deduct `A × ($6,883 − E)` (floored at 0 by s. 257; indexed under s. 117.1, outside this block) for each person who at any time in the year (i) is dependent on the individual because of mental or physical infirmity, and (ii) is either (A) the individual's spouse or common-law partner or (B) a s. 118(6) dependant who has attained age 18, where `E` is the amount, if any, by which the person's income for the year (`personIncome`, read without s. 20(1)(ww) per s. 118(4)(a.2); EN says 'dependant’s income', resolved to 'revenu de la personne' in FR) exceeds `$16,163`.",
        conditions=[
            "per qualifying person (summed over all qualifying persons for the year)",
            "person is dependent on the individual at any time in the year because of mental or physical infirmity",
            "person is (A) spouse or common-law partner of the individual, OR (B) has attained age 18 and is a s. 118(6) dependant of the individual",
            "subject to s. 118(4)(a.2), (c), (d) and s. 118(5)",
        ],
        quote="(d) for each person who, at any time in the year, (i) is dependent on the individual because of mental or physical infirmity, and (ii) either (A) is a spouse or common-law partner of the individual, or (B) has attained the age of 18 years and is a dependant of the individual, the amount determined by the formula $6,883 − E where E is the amount, if any, by which the dependant’s income for the year exceeds $16,163,",
        formula=mul(var("appropriatePct"), excess(lit(6883), excess(var("personIncome"), lit(16163)))),
        amounts=[("canada_caregiver_base_dollars", 6883, 1), ("canada_caregiver_threshold_dollars", 16163, 1), ("caregiver_dependant_min_age", 18, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-248-PERSON", "SF-248-AMOUNT", "SF-248-APPROPRIATE-PCT", "SF-248-CLP", "SF-118-6", "SF-118-4-A2", "SF-257"],
    ),
    rule(
        "SF-118-1-E", "118(1)(e)", "118", "permission", "an individual entitled to s. 118(1)(a) or (b) whose amount is less than s. 118(1)(d)",
        "Additional caregiver amount (s. 118(1)(e)): where an individual is entitled to a deduction in respect of a person under s. 118(1)(a) or (b) and would also be entitled, but for s. 118(4)(c), to a deduction under s. 118(1)(d) for that person, the individual may deduct `A` times the amount by which the pre-rate paragraph (d) amount (`caregiverDAmount`, i.e., `$6,883 − E` before multiplying by `A`) exceeds the pre-rate paragraph (a) or (b) amount (`spousalOrDepAmount`, before multiplying by `A`) in respect of the person (non-negative on its own terms via 'exceeds').",
        conditions=[
            "individual is entitled to a deduction for the person under s. 118(1)(a) or (b)",
            "individual would also be entitled, but for s. 118(4)(c), to a deduction under s. 118(1)(d) for that person",
            "both `caregiverDAmount` and `spousalOrDepAmount` are pre-rate paragraph B components (before multiplying by appropriatePct A)",
        ],
        overrides=[
            edge("exception", "118(4)(c)",
                 "but for paragraph (4)(c)",
                 "counterfactual disapplication of s. 118(4)(c) bar when determining hypothetical s. 118(1)(d) entitlement"),
        ],
        quote="(e) in the case of an individual entitled to a deduction in respect of a person because of paragraph (a) or (b) and who would also be entitled, but for paragraph (4)(c), to a deduction because of paragraph (d) in respect of the person, the amount by which the amount that would be determined under paragraph (d) exceeds the amount determined under paragraph (a) or (b), as the case may be, in respect of the person.",
        formula=mul(var("appropriatePct"), excess(var("caregiverDAmount"), var("spousalOrDepAmount"))),
        def_links=["SF-248-INDIVIDUAL", "SF-248-PERSON", "SF-248-AMOUNT", "SF-248-APPROPRIATE-PCT", "SF-118-4-A2"],
    ),
    rule(
        "SF-118-4-A", "118(4)(a)", "118", "prohibition", "an individual claiming s. 118(1)(a) or (b)",
        "Single-person limit under s. 118(1)(a) and (b): no amount may be deducted under s. 118(1) because of paras. (a) and (b) (FR resolves EN 'and' as 'en application de l’alinéa (1)a) ou b)', confirming the combined one-person cap) by an individual in a taxation year for more than one other person.",
        overrides=[
            edge("exception", "118(1)(a)", "no amount may be deducted under subsection 118(1) because of paragraphs (a) and (b) of the description of B in subsection 118(1) by an individual in a taxation year for more than one other person;",
                 "caps combined s. 118(1)(a)/(b) claims at one person per taxpayer per year"),
            edge("exception", "118(1)(b)", "no amount may be deducted under subsection 118(1) because of paragraphs (a) and (b) of the description of B in subsection 118(1) by an individual in a taxation year for more than one other person;",
                 "caps combined s. 118(1)(a)/(b) claims at one person per taxpayer per year"),
        ],
        quote="(a) no amount may be deducted under subsection 118(1) because of paragraphs (a) and (b) of the description of B in subsection 118(1) by an individual in a taxation year for more than one other person;",
        amounts=[("max_persons_118_1_ab", 1, 1)],
        def_links=["SF-248-AMOUNT", "SF-248-INDIVIDUAL", "SF-248-PERSON"],
    ),
    rule(
        "SF-118-4-A1", "118(4)(a.1)", "118", "prohibition", "an individual claiming s. 118(1)(b)",
        "No s. 118(1)(b) claim for a spouse claimed under s. 118(1)(a): no amount may be deducted under s. 118(1)(b) by an individual for a taxation year for a person in respect of whom another individual deducts an amount under s. 118(1)(a) for the year, if throughout the year the person and that other individual are married to or in a common-law partnership with each other and not living separate and apart because of breakdown.",
        conditions=[
            "another individual deducts under s. 118(1)(a) for the person for the year",
            "throughout the year, the person and that other individual are married or in a common-law partnership and not living separate and apart due to breakdown",
        ],
        overrides=[
            edge("exception", "118(1)(b)", "no amount may be deducted under subsection (1) because of paragraph (b) of the description of B in subsection (1) by an individual for a taxation year for a person in respect of whom an amount is deducted because of paragraph (a) of that description by another individual for the year",
                 "prevents claiming s. 118(1)(b) for a person whose spouse claims s. 118(1)(a)"),
        ],
        quote="(a.1) no amount may be deducted under subsection (1) because of paragraph (b) of the description of B in subsection (1) by an individual for a taxation year for a person in respect of whom an amount is deducted because of paragraph (a) of that description by another individual for the year if, throughout the year, the person and that other individual are married to each other or in a common-law partnership with each other and are not living separate and apart because of a breakdown of their marriage or the common-law partnership, as the case may be;",
        def_links=["SF-248-AMOUNT", "SF-248-INDIVIDUAL", "SF-248-PERSON", "SF-248-CLSHIP"],
    ),
    rule(
        "SF-118-4-A2", "118(4)(a.2)", "118", "definition", "the Act",
        "Income read without s. 20(1)(ww) for s. 118(1): for s. 118(1), a reference to income for a year is to be read as income determined as if no amount were deductible under s. 20(1)(ww) (split-income deduction, outside this block).",
        overrides=[
            edge("deeming", "118(1)(a)",
                 "a reference to income for a year is to be read as a reference to that income determined as if, in computing that income, no amount were deductible under paragraph 20(1)(ww);",
                 "reads spouseIncome in s. 118(1)(a) without s. 20(1)(ww) deduction"),
            edge("deeming", "118(1)(b)",
                 "a reference to income for a year is to be read as a reference to that income determined as if, in computing that income, no amount were deductible under paragraph 20(1)(ww);",
                 "reads dependantIncome in s. 118(1)(b) without s. 20(1)(ww) deduction"),
            edge("deeming", "118(1)(d)",
                 "a reference to income for a year is to be read as a reference to that income determined as if, in computing that income, no amount were deductible under paragraph 20(1)(ww);",
                 "reads personIncome in s. 118(1)(d) without s. 20(1)(ww) deduction"),
        ],
        quote="(a.2) a reference to income for a year is to be read as a reference to that income determined as if, in computing that income, no amount were deductible under paragraph 20(1)(ww);",
        def_links=["SF-248-AMOUNT"],
    ),
    rule(
        "SF-118-4-B", "118(4)(b)", "118", "prohibition", "individuals claiming s. 118(1)(b)",
        "One claimant per dependant or domestic establishment under s. 118(1)(b): not more than one individual is entitled to a deduction under s. 118(1)(b) for a taxation year in respect of the same person or the same domestic establishment; if two or more otherwise-entitled individuals fail to agree who claims, no deduction is allowed to any of them.",
        conditions=["two or more individuals would otherwise qualify under s. 118(1)(b) for the same person or same domestic establishment"],
        overrides=[
            edge("exception", "118(1)(b)", "not more than one individual is entitled to a deduction under subsection (1) because of paragraph (b) of the description of B in that subsection for a taxation year in respect of the same person or the same domestic establishment",
                 "bars duplicate s. 118(1)(b) claims and denies all claimants on disagreement"),
        ],
        quote="(b) not more than one individual is entitled to a deduction under subsection (1) because of paragraph (b) of the description of B in that subsection for a taxation year in respect of the same person or the same domestic establishment and where two or more individuals otherwise entitled to such a deduction fail to agree as to the individual by whom the deduction may be made, no such deduction for the year shall be allowed to either or any of them;",
        amounts=[("max_claimants_118_1_b", 1, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-248-PERSON", "SF-248-SCDE"],
    ),
    rule(
        "SF-118-4-B1", "118(4)(b.1)", "118", "prohibition", "individuals claiming s. 118(1)(b.1)",
        "One claimant per infirm child under s. 118(1)(b.1): not more than one individual is entitled to a deduction under s. 118(1)(b.1) for a taxation year in respect of the same child; if two or more otherwise-entitled individuals fail to agree who claims, no deduction is allowed to any of them.",
        conditions=["two or more individuals would otherwise qualify under s. 118(1)(b.1) for the same child"],
        overrides=[
            edge("exception", "118(1)(b.1)", "not more than one individual is entitled to a deduction under subsection (1) because of paragraph (b.1) of the description of B in that subsection for a taxation year in respect of the same child",
                 "bars duplicate s. 118(1)(b.1) claims and denies all claimants on disagreement"),
        ],
        quote="(b.1) not more than one individual is entitled to a deduction under subsection (1) because of paragraph (b.1) of the description of B in that subsection for a taxation year in respect of the same child and where two or more individuals otherwise entitled to such a deduction fail to agree as to the individual by whom the deduction may be made, no such deduction for the year shall be allowed to either or any of them;",
        amounts=[("max_claimants_118_1_b1", 1, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-252-1"],
    ),
    rule(
        "SF-118-4-C", "118(4)(c)", "118", "prohibition", "any individual claiming s. 118(1)(d)",
        "No s. 118(1)(d) claim where s. 118(1)(a) or (b) applies: if an individual is entitled to a deduction under s. 118(1)(a) or (b) for a taxation year in respect of any person, no amount may be deducted under s. 118(1)(d) by any individual for the year in respect of that person.",
        conditions=["an individual is entitled to a deduction under s. 118(1)(a) or (b) for the year in respect of the person"],
        overrides=[
            edge("exception", "118(1)(d)", "no amount may be deducted because of paragraph (d) of that description by any individual for the year in respect of the person;",
                 "prevents stacking s. 118(1)(d) on top of s. 118(1)(a) or (b) for the same person (s. 118(1)(e) separately provides any top-up)"),
        ],
        quote="(c) if an individual is entitled to a deduction under subsection (1) because of paragraph (a) or (b) of the description of B in subsection (1) for a taxation year in respect of any person, no amount may be deducted because of paragraph (d) of that description by any individual for the year in respect of the person;",
        def_links=["SF-248-INDIVIDUAL", "SF-248-PERSON", "SF-248-AMOUNT"],
    ),
    rule(
        "SF-118-4-D-i", "118(4)(d)(i)", "118", "prohibition", "individuals entitled under s. 118(1)(d) for the same person",
        "Shared s. 118(1)(d) caregiver credit cap: where more than one individual is entitled to a deduction under s. 118(1)(d) for a taxation year in respect of the same person, the total of all amounts so deductible for the year shall not exceed the maximum amount that would be so deductible for the year by any one of those individuals if that individual were the only claimant.",
        conditions=["more than one individual is entitled to deduct under s. 118(1)(d) for the same person for the year"],
        overrides=[
            edge("exception", "118(1)(d)", "the total of all amounts so deductible for the year shall not exceed the maximum amount that would be so deductible for the year by any one of those individuals for that person",
                 "caps combined s. 118(1)(d) claims for one person at the single-claimant maximum"),
        ],
        quote="(d) if more than one individual is entitled to a deduction under subsection (1) because of paragraph (d) of the description of B in subsection (1) for a taxation year in respect of the same person, (i) the total of all amounts so deductible for the year shall not exceed the maximum amount that would be so deductible for the year by any one of those individuals for that person if that individual were the only individual entitled to deduct an amount for the year because of that paragraph for that person, and",
        def_links=["SF-248-INDIVIDUAL", "SF-248-PERSON", "SF-248-AMOUNT"],
    ),
    rule(
        "SF-118-4-D-ii", "118(4)(d)(ii)", "118", "power", "the Minister",
        "Ministerial apportionment of shared s. 118(1)(d) caregiver credit: where more than one individual is entitled to a deduction under s. 118(1)(d) for a taxation year in respect of the same person and the individuals cannot agree as to what portion of the amount each can so deduct, the Minister may fix the portions.",
        conditions=[
            "more than one individual is entitled to deduct under s. 118(1)(d) for the same person for the year",
            "the individuals cannot agree as to what portion of the amount each can deduct",
        ],
        quote="(ii) if the individuals cannot agree as to what portion of the amount each can so deduct, the Minister may fix the portions.",
        def_links=["SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-248-MINISTER"],
    ),
    rule(
        "SF-118-5", "118(5)", "118", "prohibition", "an individual required to pay a support amount",
        "Support-payer bar on s. 118(1) credits: no amount may be deducted under s. 118(1) in respect of a person where the individual is required to pay a s. 56.1(4) support amount to a spouse, common-law partner, or former spouse or former common-law partner (FR confirms 'ex-époux ou ancien conjoint de fait') in respect of that person and the individual either (a) lives separate and apart from them throughout the year due to marriage/common-law breakdown, or (b) claims a s. 60 deduction for a support amount paid to them. Section 56.1(4) and s. 60 support deduction are outside this block.",
        conditions=[
            "individual is required to pay a s. 56.1(4) support amount to spouse/CLP/former spouse/former CLP in respect of the person",
            "(a) lives separate and apart throughout the year due to breakdown, OR (b) claims a s. 60 deduction for a support amount paid to them",
        ],
        overrides=[
            edge("exception", "118(1)(a)", "No amount may be deducted under subsection (1) in computing an individual’s tax payable under this Part for a taxation year in respect of a person where the individual is required to pay a support amount",
                 "bars support payers from claiming s. 118(1)(a) for the supported person"),
            edge("exception", "118(1)(b)", "No amount may be deducted under subsection (1) in computing an individual’s tax payable under this Part for a taxation year in respect of a person where the individual is required to pay a support amount",
                 "bars support payers from claiming s. 118(1)(b) for the supported person (subject to s. 118(5.1))"),
            edge("exception", "118(1)(b.1)", "No amount may be deducted under subsection (1) in computing an individual’s tax payable under this Part for a taxation year in respect of a person where the individual is required to pay a support amount",
                 "bars support payers from claiming s. 118(1)(b.1) for the supported person (subject to s. 118(5.1))"),
            edge("exception", "118(1)(d)", "No amount may be deducted under subsection (1) in computing an individual’s tax payable under this Part for a taxation year in respect of a person where the individual is required to pay a support amount",
                 "bars support payers from claiming s. 118(1)(d) for the supported person"),
            edge("exception", "118(1)(e)", "No amount may be deducted under subsection (1) in computing an individual’s tax payable under this Part for a taxation year in respect of a person where the individual is required to pay a support amount",
                 "bars support payers from claiming s. 118(1)(e) for the supported person"),
        ],
        quote="No amount may be deducted under subsection (1) in computing an individual’s tax payable under this Part for a taxation year in respect of a person where the individual is required to pay a support amount (within the meaning assigned by subsection 56.1(4)) to the individual’s spouse or common-law partner or former spouse or common-law partner in respect of the person and the individual",
        def_links=["SF-248-AMOUNT", "SF-248-INDIVIDUAL", "SF-248-PERSON", "SF-248-CLP", "SF-248-CLSHIP"],
    ),
    rule(
        "SF-118-5.1", "118(5.1)", "118", "applicationGate", "the Act",
        "Non-application of s. 118(5) where no individual could otherwise claim for a child: where, if this Act were read without reference to s. 118(5.1), solely because of the application of s. 118(5), no individual is entitled to a deduction under s. 118(1)(b) or (b.1) for a taxation year in respect of a child, s. 118(5) shall not apply in respect of that child for that taxation year.",
        conditions=["if this Act were read without s. 118(5.1), solely because of s. 118(5), no individual would be entitled to a deduction under s. 118(1)(b) or (b.1) for the year in respect of the child"],
        overrides=[
            edge("exception", "118(5)", "subsection (5) shall not apply in respect of that child for that taxation year.",
                 "disapplies the s. 118(5) support-payer bar so at least one parent can claim s. 118(1)(b) or (b.1) for the child (e.g., mutual support orders)"),
        ],
        quote="Where, if this Act were read without reference to this subsection, solely because of the application of subsection (5), no individual is entitled to a deduction under paragraph (b) or (b.1) of the description of B in subsection (1) for a taxation year in respect of a child, subsection (5) shall not apply in respect of that child for that taxation year.",
        def_links=["SF-248-INDIVIDUAL", "SF-252-1"],
    ),
    rule(
        "SF-118-6", "118(6)", "118", "definition", "the Act",
        "For the purposes of s. 118(1)(d), “dependant” of an individual for a taxation year means a person who at any time in the year is dependent on the individual for support (FR: 'aux besoins de laquelle le particulier subvient', emphasizing actual support) and is (a) a child or grandchild of the individual or of the individual's spouse or common-law partner, or (b) a parent, grandparent, brother, sister, uncle, aunt, niece, or nephew — if resident in Canada at any time in the year — of the individual or of the individual's spouse or common-law partner.",
        conditions=[
            "dependent on the individual for support at any time in the year (FR: 'aux besoins de laquelle le particulier subvient')",
            "(a) child or grandchild of the individual or spouse/CLP (no Canadian-residence requirement), OR",
            "(b) parent, grandparent, brother, sister, uncle, aunt, niece, or nephew of the individual or spouse/CLP, if resident in Canada at any time in the year",
        ],
        quote="For the purposes of paragraph (d) of the description of B in subsection (1), dependant , of an individual for a taxation year, means a person who at any time in the year is dependent on the individual for support and is",
        def_links=["SF-248-INDIVIDUAL", "SF-248-PERSON", "SF-252-1", "SF-248-CLP", "SF-252-2A", "SF-252-2D", "SF-252-2B", "SF-252-2C", "SF-252-2E", "SF-252-2G"],
    ),
    rule(
        "SF-118-9.1", "118(9.1)", "118", "definition", "the Act",
        "For greater certainty, in the case of a child who in a taxation year is born, adopted, or dies, the reference to 'throughout the taxation year' in s. 118(1)(b.1)(i) is read as a reference to 'throughout the portion of the taxation year that is after the child's birth or adoption or before the child's death'.",
        conditions=["child is born, adopted, or dies in the taxation year"],
        overrides=[
            edge("forGreaterCertainty", "118(1)(b.1)", "For greater certainty, in the case of a child who in a taxation year is born, adopted or dies, the reference to “throughout the taxation year” in subparagraph 118(1)(b.1)(i) is to be read as a reference to “throughout the portion of the taxation year that is after the child’s birth or adoption or before the child’s death”.",
                 "clarifies partial-year residence requirement under s. 118(1)(b.1)(i) on birth, adoption, or death"),
        ],
        quote="For greater certainty, in the case of a child who in a taxation year is born, adopted or dies, the reference to “throughout the taxation year” in subparagraph 118(1)(b.1)(i) is to be read as a reference to “throughout the portion of the taxation year that is after the child’s birth or adoption or before the child’s death”.",
        def_links=["SF-252-1"],
    ),

    # =====================================================================
    # Part E: EI, QPIP & CPP/QPP Credit (s. 118.7) — 1 rule
    # =====================================================================
    rule(
        "SF-118.7", "118.7", "118.7", "permission", "an individual",
        "Credit for EI and QPIP premiums and CPP/provincial pension plan contributions: in computing Part I tax payable for a taxation year, an individual may deduct `A × B`, where `A` is the appropriate percentage and `B` is the total of (a) employee or self-employment EI premiums payable, not exceeding the EI Act maximum (`lesser(eiPremiums, eiMaxPremiums)`), (a.1) employee QPIP premiums payable, not exceeding the Quebec Act respecting parental insurance maximum (`lesser(qpipEmployee, qpipEmpMax)`), (a.2) the amount, if any (FR: plain 'l’excédent'), by which self-employed QPIP premiums payable (not exceeding the Act maximum) exceed the amount deductible under s. 60(g) (`excess(lesser(qpipSelfEmp, qpipSelfMax), s60gDeduct)`), (b) employee contributions payable under s. 8(1) of the Canada Pension Plan or like contributions under a provincial pension plan (s. 3 CPP), not exceeding the plan maximum (`lesser(cppEmployee, cppEmpMax)`), and (c) the amount by which self-employed CPP or provincial pension plan contributions payable (not exceeding the plan maximum) exceed the amount deductible under s. 60(e) (`excess(lesser(cppSelfEmp, cppSelfMax), s60eDeduct)`). All five statutory caps are encoded directly in Expr; the non-negative excesses in (a.2) and (c) flow from 'exceeds' on its own terms. External statutory maximums and ss. 60(e)/(g) live outside this block.",
        conditions=[
            "individual computing Part I tax payable for a taxation year",
            "each of the five statutory premium/contribution amounts payable is capped in Expr at its respective Employment Insurance Act, Quebec Act respecting parental insurance, or CPP / provincial pension plan maximum",
            "self-employed QPIP and CPP/provincial plan credits are reduced by amounts deductible under s. 60(g) and s. 60(e), respectively",
        ],
        quote="For the purpose of computing the tax payable under this Part by an individual for a taxation year, there may be deducted the amount determined by the formula A × B where A is the appropriate percentage for the year; and B is the total of",
        formula=mul(
            var("appropriatePct"),
            add(
                add(
                    add(
                        lesser(var("eiPremiums"), var("eiMaxPremiums")),
                        lesser(var("qpipEmployee"), var("qpipEmpMax")),
                    ),
                    excess(lesser(var("qpipSelfEmp"), var("qpipSelfMax")), var("s60gDeduct")),
                ),
                add(
                    lesser(var("cppEmployee"), var("cppEmpMax")),
                    excess(lesser(var("cppSelfEmp"), var("cppSelfMax")), var("s60eDeduct")),
                ),
            ),
        ),
        def_links=["SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-248-APPROPRIATE-PCT"],
    ),

    # =====================================================================
    # Part F: Adoption Expense Tax Credit (s. 118.01) — 6 rules
    # =====================================================================
    rule(
        "SF-118.01-1-AP", "118.01(1)", "118.01", "definition", "the Act",
        "In s. 118.01, “adoption period” for an eligible child of an individual means the period that (a) begins at the earlier of application for registration with a provincial adoption ministry/licensed agency and the time, if any, that an application related to the adoption is made to a Canadian court (bilingual divergence: FR reads narrower 'un tribunal canadien est saisi de la requête en adoption', without 'if any' or 'related to'), and (b) ends at the later of an adoption order issued or recognized by a government in Canada and the time the child first begins to reside permanently with the individual.",
        conditions=[
            "(a) begins at earlier of provincial ministry/licensed-agency registration application and the time, if any, an application related to the adoption is made to a Canadian court (FR: 'requête en adoption')",
            "(b) ends at later of adoption order issued/recognized by a Canadian government and child's start of permanent residence with the individual",
        ],
        quote="adoption period , in respect of an eligible child of an individual, means the period that (a) begins at the earlier of the time that an application is made for registration with a provincial ministry responsible for adoption (or with an adoption agency licensed by a provincial government) and the time, if any, that an application related to the adoption is made to a Canadian court;",
        def_links=["SF-118.01-1-EC", "SF-248-INDIVIDUAL"],
    ),
    rule(
        "SF-118.01-1-EAE", "118.01(1)", "118.01", "definition", "the Act",
        "In s. 118.01, “eligible adoption expense” for an eligible child means an amount paid for expenses incurred during the adoption period for the adoption of that child, including (a) licensed provincial adoption agency fees, (b) court, legal, and administrative expenses related to an adoption order, (c) reasonable and necessary travel and living expenses of the child and adoptive parents, (d) document translation fees, (e) mandatory foreign institution fees, (f) mandatory child immigration expenses, and (g) any other reasonable adoption expenses required by a provincial government or licensed provincial adoption agency.",
        quote="eligible adoption expense , in respect of an eligible child of an individual, means an amount paid for expenses incurred during the adoption period in respect of the adoption of that child, including",
        def_links=["SF-118.01-1-EC", "SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-118.01-1-AP", "SF-252-1", "SF-252-2A"],
    ),
    rule(
        "SF-118.01-1-EC", "118.01(1)", "118.01", "definition", "the Act",
        "In s. 118.01, “eligible child” of an individual means a child who has not attained age 18 at the time an adoption order is issued or recognized by a government in Canada in respect of the adoption of that child by that individual.",
        conditions=["child has not attained age 18 when adoption order is issued or recognized by a government in Canada"],
        quote="eligible child , of an individual, means a child who has not attained the age of 18 years at the time that an adoption order is issued or recognized by a government in Canada in respect of the adoption of that child by that individual.",
        amounts=[("adoption_eligible_child_age_limit", 18, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-252-1"],
    ),
    rule(
        "SF-118.01-2", "118.01(2)", "118.01", "permission", "an individual adopting an eligible child",
        "Adoption expense tax credit: in computing Part I tax payable for the taxation year that includes the end of the adoption period for an eligible child, an individual may deduct `A × B`, where `A` is the appropriate percentage and `B` is the lesser of `$15,000` (indexed under s. 117.1, outside this block) and `C − D` (floored at 0 by s. 257), where `C` is total eligible adoption expenses in respect of the eligible child and `D` is total reimbursements or any other form of assistance that any individual is or was entitled to receive (FR divergence: 'a reçu ou pouvait recevoir') in respect of an amount included in computing the value of `C` (excluding amounts included in computing income and not deductible in computing taxable income).",
        conditions=[
            "claimed for the taxation year that includes the end of the adoption period for an eligible child",
            "credit base B capped at $15,000 and reduced by non-taxable reimbursements/assistance any individual is or was entitled to receive (FR: 'a reçu ou pouvait recevoir') in respect of an amount included in C",
        ],
        quote="For the purpose of computing the tax payable under this Part by an individual for the taxation year that includes the end of the adoption period in respect of an eligible child of the individual, there may be deducted the amount determined by the formula A × B where A is the appropriate percentage for the taxation year; and B is the lesser of (a) $15,000, and (b) the amount determined by the formula C - D",
        formula=mul(var("appropriatePct"), lesser(lit(15000), excess(var("adoptionExpenses"), var("reimbursements")))),
        amounts=[("adoption_credit_cap_dollars", 15000, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-118.01-1-AP", "SF-118.01-1-EC", "SF-248-AMOUNT", "SF-248-APPROPRIATE-PCT", "SF-118.01-1-EAE", "SF-257"],
    ),
    rule(
        "SF-118.01-3-CAP", "118.01(3)", "118.01", "prohibition", "individuals entitled to deduct under s. 118.01 for the same eligible child",
        "Shared adoption expense tax credit cap: where more than one individual is entitled to a deduction under s. 118.01 for a taxation year in respect of the adoption of an eligible child, the total of all amounts so deductible shall not exceed the maximum amount that would be so deductible for the year by any one of those individuals for that child if that individual were the only claimant.",
        conditions=["more than one individual is entitled to deduct under s. 118.01 for the same eligible child in the taxation year"],
        overrides=[
            edge("exception", "118.01(2)", "the total of all amounts so deductible shall not exceed the maximum amount that would be so deductible for the year by any one of those individuals for that child",
                 "caps combined s. 118.01 claims for one adopted child at the single-claimant maximum"),
        ],
        quote="Where more than one individual is entitled to a deduction under this section for a taxation year in respect of the adoption of an eligible child, the total of all amounts so deductible shall not exceed the maximum amount that would be so deductible for the year by any one of those individuals for that child if that individual were the only individual entitled to deduct an amount for the year under this section,",
        def_links=["SF-248-INDIVIDUAL", "SF-118.01-1-EC", "SF-248-AMOUNT"],
    ),
    rule(
        "SF-118.01-3-FIX", "118.01(3)", "118.01", "power", "the Minister",
        "Ministerial apportionment of adoption expense tax credit: where more than one individual is entitled to a deduction under s. 118.01 for a taxation year in respect of the adoption of an eligible child and the individuals cannot agree as to what portion of the amount each can so deduct, the Minister may fix the portions.",
        conditions=[
            "more than one individual is entitled to deduct under s. 118.01 for the same eligible child in the taxation year",
            "the individuals cannot agree as to what portion of the amount each can deduct",
        ],
        quote="if the individuals cannot agree as to what portion of the amount each can so deduct, the Minister may fix the portions.",
        def_links=["SF-248-INDIVIDUAL", "SF-118.01-1-EC", "SF-248-AMOUNT", "SF-248-MINISTER"],
    ),

    # =====================================================================
    # Part G: Home Accessibility Tax Credit (s. 118.041) — 14 rules
    # =====================================================================
    rule(
        "SF-118.041-1-ED", "118.041(1)", "118.041", "definition", "the Act",
        "In s. 118.041, “eligible dwelling” of an individual at any time in a taxation year means a housing unit located in Canada (including subjacent and immediately contiguous land, excluding any portion exceeding the greater of 1/2 hectare and the portion that the individual establishes is necessary for the use and enjoyment of the housing unit as a residence) if (a) the individual (or a trust under which the individual is a beneficiary) owns — whether jointly with another person or otherwise — at that time the housing unit or a share of the capital stock of a cooperative housing corporation acquired for the sole purpose of acquiring the right to inhabit the housing unit owned by the corporation, and (b) it is ordinarily inhabited (or reasonably expected to be ordinarily inhabited) at any time in the taxation year (i) by the individual (if a qualifying individual), or (ii) by the individual and a qualifying individual (if an eligible individual in respect of that qualifying individual, and the qualifying individual does not throughout the year own and ordinarily inhabit another housing unit in Canada).",
        conditions=[
            "housing unit located in Canada (land capped at greater of 1/2 hectare and the portion the individual establishes is necessary for residential use and enjoyment)",
            "(a) owned (jointly or otherwise) at that time by the individual or a trust where the individual is a beneficiary, OR a share of the capital stock of a cooperative housing corporation acquired for the sole purpose of acquiring the right to inhabit the housing unit owned by the corporation",
            "(b) ordinarily inhabited (or reasonably expected to be) at any time in the taxation year by the qualifying individual, or by both the eligible individual and the qualifying individual (where the qualifying individual does not throughout the year own and ordinarily inhabit another housing unit in Canada)",
        ],
        quote="eligible dwelling of an individual, at any time in a taxation year, means a housing unit (including the land subjacent to the housing unit and the immediately contiguous land, but not including the portion of that land that exceeds the greater of ½ hectare and the portion of that land that the individual establishes is necessary for the use and enjoyment of the housing unit as a residence) located in Canada if",
        amounts=[("eligible_dwelling_default_land_hectares", 1, 2)],
        def_links=["SF-118.041-1-IND", "SF-248-PERSON", "SF-118.041-1-QI", "SF-118.041-1-EI"],
    ),
    rule(
        "SF-118.041-1-EI", "118.041(1)", "118.041", "definition", "the Act",
        "In s. 118.041, “eligible individual” in respect of a qualifying individual for a taxation year means (a) the qualifying individual's spouse or common-law partner in the year, (b) except if (c) applies, an individual entitled to deduct under s. 118.3(2) for the year in respect of the qualifying individual (or who would be if no amount were claimed for the year by the qualifying individual under s. 118.3(1) or by the qualifying individual's spouse or common-law partner under s. 118.8), or (c) if the qualifying individual has attained age 65 before year-end, an individual who (i) claimed under s. 118(1)(b), or claimed under s. 118(1)(d) where the qualifying individual is a listed relative (parent, grandparent, child, grandchild, brother, sister, aunt, uncle, nephew, or niece of the individual or of the individual's spouse or common-law partner — bilingual anomaly: FR (c)(i)(B) literally prints 'du particulier déterminé ou de son époux ou conjoint de fait', which would refer to the qualifying individual's own relatives; encoding follows EN), or (ii) could have claimed under (i) under the cumulative assumptions that (A) the qualifying individual had no income, AND (B) for (b), the individual were not married and not in a common-law partnership, AND (C) for (d) in respect of a s. 118(6) dependant, the qualifying individual was dependent because of mental or physical infirmity. Section 118.3 is outside this block.",
        conditions=[
            "(a) spouse or common-law partner of the qualifying individual in the year, OR",
            "(b) except if (c) applies, entitled under s. 118.3(2) for the qualifying individual (or would be if no amount were claimed by the qualifying individual under s. 118.3(1) or by their spouse/CLP under s. 118.8), OR",
            "(c) for a qualifying individual age 65+ before year-end, claimed s. 118(1)(b) or s. 118(1)(d) for a listed relative (EN followed over FR 'particulier déterminé' anomaly), OR could have claimed under cumulative assumptions (A) zero income AND (B) unmarried/not in CLP for (b) AND (C) infirm for s. 118(6) dependant under (d)",
        ],
        overrides=[
            edge("exception", "118(1)(b)",
                 "could have claimed for the year a deduction referred to in subparagraph (i) in respect of the qualifying individual if",
                 "counterfactual modification of s. 118(1)(b) income and marital-status conditions under (c)(ii)(A)-(B)"),
            edge("exception", "118(1)(d)",
                 "could have claimed for the year a deduction referred to in subparagraph (i) in respect of the qualifying individual if",
                 "counterfactual modification of s. 118(1)(d) income and infirmity conditions under (c)(ii)(A) and (C)"),
        ],
        quote="eligible individual , in respect of a qualifying individual for a taxation year, means (a) an individual who is the qualifying individual’s spouse or common-law partner in the year;",
        amounts=[("hatc_senior_age_threshold", 65, 1)],
        def_links=["SF-118.041-1-IND", "SF-118.041-1-QI", "SF-248-CLP", "SF-248-CLSHIP", "SF-248-AMOUNT", "SF-118-6", "SF-252-1", "SF-252-2A", "SF-252-2D", "SF-252-2B", "SF-252-2C", "SF-252-2E", "SF-252-2G"],
    ),
    rule(
        "SF-118.041-1-IND", "118.041(1)", "118.041", "definition", "the Act",
        "In s. 118.041, “individual” does not include a trust (narrowing the s. 248(1) definition SF-248-INDIVIDUAL for the Home Accessibility Tax Credit).",
        overrides=[
            edge("exception", "248(1)", "individual does not include a trust.",
                 "narrows SF-248-INDIVIDUAL ('individual' in s. 248(1)) to exclude trusts for s. 118.041"),
        ],
        quote="individual does not include a trust.",
        def_links=["SF-248-INDIVIDUAL"],
    ),
    rule(
        "SF-118.041-1-QE", "118.041(1)", "118.041", "definition", "the Act",
        "In s. 118.041, “qualifying expenditure” of an individual means an outlay or expense made or incurred during a taxation year directly attributable to a qualifying renovation — of an eligible dwelling of a qualifying individual or an eligible individual in respect of a qualifying individual — (cost of goods acquired or services received during the year, including permits and equipment rental), EXCLUDING (a) property usable independently of the renovation, (b) annual/recurring/routine repair or maintenance, (c) household appliances, (d) electronic home-entertainment devices, (e) housekeeping/security monitoring/gardening/outdoor maintenance or similar services, (f) financing costs, (g) outlays primarily to increase/maintain dwelling value, (h) outlays to earn business/property income, (i) goods/services from a non-arm's-length person unless registered under ETA Part IX, (j) to the extent that the outlay is reasonably reimbursed (other than federal/provincial government assistance), and (k) amounts included under s. 118.2 medical expenses for any taxpayer for any taxation year (s. 118.2 is outside this block).",
        conditions=[
            "outlay or expense made or incurred during the year directly attributable to a qualifying renovation of an eligible dwelling of a qualifying individual or an eligible individual in respect of a qualifying individual (including permits and equipment rental)",
            "excludes all 11 categories (a)–(k): independent property, routine repair/maintenance, appliances, entertainment electronics, housekeeping/outdoor services, financing, value-increase primary purpose, business/property income purpose, unregistered non-arm's-length provider, (j) to the extent reasonably reimbursed (non-government), and (k) amounts included under s. 118.2 for any taxpayer for any taxation year",
        ],
        quote="qualifying expenditure of an individual means an outlay or expense that is made or incurred, during a taxation year, that is directly attributable to a qualifying renovation — of an eligible dwelling of a qualifying individual or an eligible individual in respect of a qualifying individual —",
        def_links=["SF-118.041-1-IND", "SF-118.041-1-QR", "SF-118.041-1-ED", "SF-118.041-1-QI", "SF-118.041-1-EI", "SF-248-PERSON", "SF-248-TAXPAYER"],
    ),
    rule(
        "SF-118.041-1-QI", "118.041(1)", "118.041", "definition", "the Act",
        "In s. 118.041, “qualifying individual” for a taxation year means an individual (a) who has attained age 65 before the end of the taxation year, or (b) in respect of whom an amount is deductible, or would be deductible if this Act were read without reference to paragraph 118.3(1)(c), under s. 118.3 disability tax credit (outside this block; modified on death/bankruptcy by s. 118.041(7)).",
        conditions=[
            "(a) attained age 65 before the end of the taxation year (modified on year-of-death by s. 118.041(7)(a)), OR",
            "(b) eligible for s. 118.3 disability tax credit reading the Act without reference to s. 118.3(1)(c) (modified on bankruptcy by s. 118.041(7)(b)-(c))",
        ],
        overrides=[
            edge("exception", "118.3(1)(c)",
                 "if this Act were read without reference to paragraph 118.3(1)(c)",
                 "counterfactual disapplication of s. 118.3(1)(c) (outside this block) when testing disability-credit eligibility"),
        ],
        quote="qualifying individual , in respect of a taxation year, means an individual (a) who has attained the age of 65 years before the end of the taxation year; or (b) in respect of whom an amount is deductible, or would be deductible if this Act were read without reference to paragraph 118.3(1)(c), under section 118.3 in computing a taxpayer’s tax payable under this Part for the taxation year.",
        amounts=[("hatc_senior_age_threshold", 65, 1)],
        def_links=["SF-118.041-1-IND", "SF-248-AMOUNT", "SF-248-TAXPAYER", "SF-118.041-7"],
    ),
    rule(
        "SF-118.041-1-QR", "118.041(1)", "118.041", "definition", "the Act",
        "In s. 118.041, “qualifying renovation” means a renovation or alteration of an eligible dwelling of a qualifying individual or eligible individual that (a) is of an enduring nature and integral to the eligible dwelling, and (b) is undertaken to (i) enable the qualifying individual to gain access to, or be mobile or functional within, the dwelling, or (ii) reduce the risk of harm to the qualifying individual within or in gaining access to the dwelling.",
        conditions=[
            "(a) enduring nature and integral to the eligible dwelling",
            "(b) undertaken to (i) enable access, mobility, or functionality within the dwelling, OR (ii) reduce risk of harm within or in accessing the dwelling",
        ],
        quote="qualifying renovation means a renovation or alteration of an eligible dwelling of a qualifying individual or an eligible individual in respect of a qualifying individual that (a) is of an enduring nature and integral to the eligible dwelling;",
        def_links=["SF-118.041-1-ED", "SF-118.041-1-QI", "SF-118.041-1-EI", "SF-118.041-1-IND"],
    ),
    rule(
        "SF-118.041-2A", "118.041(2)(a)", "118.041", "definition", "the Act",
        "Cooperative/condominium qualifying expenditure inclusion: for s. 118.041, a qualifying expenditure in respect of an eligible dwelling of a particular qualifying or eligible individual includes the particular individual's share of an outlay or expense made or incurred by a cooperative housing corporation, a condominium corporation (or, for civil law, a syndicate of co-owners), or a similar entity in respect of property owned, administered, or managed by that corporation or entity that includes the eligible dwelling, to the extent that (i) it would be a qualifying expenditure if the corporation/entity were an individual and the property were an eligible dwelling of that individual, and (ii) the corporation/entity notifies the particular individual in writing of the share.",
        conditions=[
            "outlay or expense made or incurred by a cooperative housing corporation, condominium corporation (civil law: syndicate of co-owners), or similar entity in respect of property owned, administered, or managed by it that includes the eligible dwelling",
            "(i) would be a qualifying expenditure if the corporation/entity were an individual and the property were an eligible dwelling of that individual",
            "(ii) corporation/entity notifies the particular individual in writing of the share of the outlay/expense",
        ],
        quote="For the purpose of this section, (a) a qualifying expenditure in respect of an eligible dwelling of a particular individual — who is a qualifying individual or an eligible individual in respect of a qualifying individual — includes an outlay or expense made or incurred by a cooperative housing corporation, a condominium corporation (or, for civil law, a syndicate of co-owners) or a similar entity",
        def_links=["SF-118.041-1-QE", "SF-118.041-1-ED", "SF-118.041-1-IND", "SF-118.041-1-QI", "SF-118.041-1-EI", "SF-248-AMOUNT"],
    ),
    rule(
        "SF-118.041-2B", "118.041(2)(b)", "118.041", "definition", "the Act",
        "Trust qualifying expenditure inclusion: for s. 118.041, a qualifying expenditure in respect of an eligible dwelling of a particular qualifying or eligible individual includes the share reasonably attributable to the eligible dwelling (having regard to the amount of the outlay or expense that is for the purpose of gaining access to, or being mobile or functional within, common areas or reducing risk of harm in common areas) of an outlay or expense made or incurred by a trust in respect of property owned by the trust that includes the eligible dwelling, to the extent that (i) it would be a qualifying expenditure if the trust were an individual (FR: 'personne physique', whereas (a)(i) uses 'particulier') and the property were an eligible dwelling of that individual, and (ii) the trust notifies the particular individual in writing of the share.",
        conditions=[
            "outlay or expense made or incurred by a trust in respect of property owned by the trust that includes the eligible dwelling",
            "reasonably attributable share having regard to outlays for access/mobility/functionality/harm-reduction in common areas",
            "(i) would be a qualifying expenditure if the trust were an individual (FR: 'personne physique') and the property were an eligible dwelling of that individual",
            "(ii) trust notifies the particular individual in writing of the share",
        ],
        quote="(b) a qualifying expenditure in respect of an eligible dwelling of a particular individual — who is a qualifying individual or an eligible individual in respect of a qualifying individual — includes an outlay or expense made or incurred by a trust, in respect of a property owned by the trust that includes the eligible dwelling",
        def_links=["SF-118.041-1-QE", "SF-118.041-1-ED", "SF-118.041-1-IND", "SF-118.041-1-QI", "SF-118.041-1-EI", "SF-248-AMOUNT"],
    ),
    rule(
        "SF-118.041-3", "118.041(3)", "118.041", "permission", "a qualifying individual or an eligible individual",
        "Home accessibility tax credit: in computing Part I tax payable for a taxation year in respect of an eligible dwelling, a qualifying individual or eligible individual may deduct `A × B`, where `A` is the appropriate percentage and `B` is the lesser of `$20,000` and the individual's total qualifying expenditures for the eligible dwelling for the year (including co-op/condo and trust shares under s. 118.041(2)(a)-(b); s. 118.041(4) repealed, 2026, c. 3, s. 42).",
        conditions=[
            "qualifying individual or eligible individual in respect of an eligible dwelling for the taxation year",
            "credit base B capped at $20,000 (subject to s. 118.041(5)(a) and (b) shared caps)",
        ],
        quote="For the purpose of computing the tax payable under this Part by a qualifying individual or an eligible individual, in respect of an eligible dwelling for a taxation year, there may be deducted the amount determined by the formula A × B where A is the appropriate percentage for the taxation year; and B is the lesser of (a) $20,000, and (b) the total of all amounts, each of which is a qualifying expenditure of the individual in respect of the eligible dwelling for the taxation year.",
        formula=mul(var("appropriatePct"), lesser(lit(20000), var("qualifyingExpenditures"))),
        amounts=[("hatc_expenditure_cap_dollars", 20000, 1)],
        def_links=["SF-118.041-1-QI", "SF-118.041-1-EI", "SF-118.041-1-ED", "SF-248-AMOUNT", "SF-248-APPROPRIATE-PCT", "SF-118.041-1-QE", "SF-118.041-1-IND", "SF-118.041-2A", "SF-118.041-2B"],
    ),
    rule(
        "SF-118.041-5A", "118.041(5)(a)", "118.041", "prohibition", "a qualifying individual and all eligible individuals in respect of that qualifying individual",
        "Per-qualifying-individual $20,000 cap: for s. 118.041, a maximum of $20,000 of qualifying expenditures for a taxation year in respect of a qualifying individual can be claimed under s. 118.041(3) by the qualifying individual and all eligible individuals in respect of that qualifying individual.",
        conditions=["applies across the qualifying individual and all eligible individuals in respect of that qualifying individual for the taxation year"],
        overrides=[
            edge("exception", "118.041(3)", "a maximum of $20,000 of qualifying expenditures for a taxation year in respect of a qualifying individual can be claimed under subsection (3) by the qualifying individual and all eligible individuals in respect of the qualifying individual;",
                 "imposes shared $20,000 per-qualifying-individual cap on s. 118.041(3)"),
        ],
        quote="For the purpose of this section, (a) a maximum of $20,000 of qualifying expenditures for a taxation year in respect of a qualifying individual can be claimed under subsection (3) by the qualifying individual and all eligible individuals in respect of the qualifying individual;",
        amounts=[("hatc_per_individual_cap_dollars", 20000, 1)],
        def_links=["SF-118.041-1-QE", "SF-118.041-1-QI", "SF-118.041-1-EI", "SF-118.041-1-IND"],
    ),
    rule(
        "SF-118.041-5B", "118.041(5)(b)", "118.041", "prohibition", "qualifying individuals and all eligible individuals in respect of an eligible dwelling",
        "Per-dwelling $20,000 cap: for s. 118.041, if there is more than one qualifying individual in respect of an eligible dwelling, a maximum of $20,000 of qualifying expenditures for a taxation year in respect of the eligible dwelling can be claimed under s. 118.041(3) by the qualifying individuals and all eligible individuals in respect of the qualifying individuals.",
        conditions=["if there is more than one qualifying individual in respect of an eligible dwelling"],
        overrides=[
            edge("exception", "118.041(3)", "if there is more than one qualifying individual in respect of an eligible dwelling, a maximum of $20,000 of qualifying expenditures for a taxation year in respect of the eligible dwelling can be claimed under subsection (3)",
                 "imposes shared $20,000 per-dwelling cap on s. 118.041(3)"),
        ],
        quote="(b) if there is more than one qualifying individual in respect of an eligible dwelling, a maximum of $20,000 of qualifying expenditures for a taxation year in respect of the eligible dwelling can be claimed under subsection (3) by the qualifying individuals and all eligible individuals in respect of the qualifying individuals; and",
        amounts=[("hatc_per_dwelling_cap_dollars", 20000, 1)],
        def_links=["SF-118.041-1-QE", "SF-118.041-1-QI", "SF-118.041-1-EI", "SF-118.041-1-ED", "SF-118.041-1-IND"],
    ),
    rule(
        "SF-118.041-5C", "118.041(5)(c)", "118.041", "power", "the Minister",
        "Ministerial apportionment of home accessibility tax credit: for s. 118.041, if more than one individual is entitled to a deduction under s. 118.041(3) for a taxation year in respect of the same qualifying individual or the same eligible dwelling and the individuals cannot agree as to what portion of the amount each can so deduct, the Minister may fix the portions.",
        conditions=[
            "more than one individual is entitled to deduct under s. 118.041(3) for the same qualifying individual or same eligible dwelling",
            "the individuals cannot agree as to what portion of the amount each can deduct",
        ],
        quote="(c) if more than one individual is entitled to a deduction under subsection (3) for a taxation year in respect of the same qualifying individual or the same eligible dwelling and the individuals cannot agree as to what portion of the amount each can so deduct, the Minister may fix the portions.",
        def_links=["SF-118.041-1-IND", "SF-118.041-1-QI", "SF-118.041-1-ED", "SF-248-AMOUNT", "SF-248-MINISTER"],
    ),
    rule(
        "SF-118.041-6", "118.041(6)", "118.041", "definition", "the Act",
        "Bankruptcy calendar-year consolidation for s. 118.041(5): despite s. 128(2) (which splits a bankrupt's calendar year into pre- and post-bankruptcy taxation years, outside this block), for s. 118.041(5) any reference to the bankrupt individual's taxation year is deemed a reference to the particular calendar year.",
        conditions=["individual becomes bankrupt in a particular calendar year"],
        overrides=[
            edge("notwithstanding", "subsection 128(2)", "despite subsection 128(2)",
                 "overrides s. 128(2) split bankruptcy taxation years (outside this block) for the $20,000 HATC annual caps"),
            edge("deeming", "118.041(5)(a)",
                 "any reference to the taxation year of the individual is deemed to be a reference to the particular calendar year",
                 "consolidates pre- and post-bankruptcy stub years under the $20,000 per-qualifying-individual cap"),
            edge("deeming", "118.041(5)(b)",
                 "any reference to the taxation year of the individual is deemed to be a reference to the particular calendar year",
                 "consolidates pre- and post-bankruptcy stub years under the $20,000 per-dwelling cap"),
            edge("deeming", "118.041(5)(c)",
                 "any reference to the taxation year of the individual is deemed to be a reference to the particular calendar year",
                 "consolidates pre- and post-bankruptcy stub years for Ministerial apportionment under s. 118.041(5)(c)"),
        ],
        quote="For the purpose of subsection (5), if an individual becomes bankrupt in a particular calendar year, despite subsection 128(2), any reference to the taxation year of the individual is deemed to be a reference to the particular calendar year.",
        def_links=["SF-118.041-1-IND"],
    ),
    rule(
        "SF-118.041-7", "118.041(7)", "118.041", "definition", "the Act",
        "Death and bankruptcy qualifying-status deeming for s. 118.041: (a) an individual who dies during a calendar year and would have attained age 65 if alive at year-end is deemed to have attained age 65 at the beginning of the year; (b) an individual who becomes a qualifying individual and becomes bankrupt in that calendar year is deemed a qualifying individual at the beginning of the year; and (c) an individual who becomes a qualifying individual in a calendar year in which an eligible individual in respect of them becomes bankrupt is deemed a qualifying individual at the beginning of the year.",
        conditions=[
            "(a) individual dies in calendar year and would have attained age 65 by year-end",
            "(b) individual becomes a qualifying individual and becomes bankrupt in that calendar year",
            "(c) individual becomes a qualifying individual in a calendar year in which an eligible individual in respect of them becomes bankrupt",
        ],
        overrides=[
            edge("deeming", "118.041(1)",
                 "the individual is deemed to have attained 65 years of age at the beginning of the year;",
                 "(a) modifies SF-118.041-1-QI age-65 test in year of death"),
            edge("deeming", "118.041(1)",
                 "if an individual becomes a qualifying individual during a calendar year and becomes bankrupt in that year, the individual is deemed to be a qualifying individual at the beginning of that year;",
                 "(b) modifies SF-118.041-1-QI status across pre-bankruptcy stub year"),
            edge("deeming", "118.041(1)",
                 "if an individual becomes a qualifying individual during a calendar year and an eligible individual in respect of the qualifying individual becomes bankrupt in that year, the individual is deemed to be a qualifying individual at the beginning of the year.",
                 "(c) modifies SF-118.041-1-QI status when eligible individual becomes bankrupt"),
        ],
        quote="For the purpose of this section, (a) if an individual dies during a calendar year and would have attained 65 years of age if the individual were alive at the end of the year, the individual is deemed to have attained 65 years of age at the beginning of the year;",
        amounts=[("hatc_death_deemed_age", 65, 1)],
        def_links=["SF-118.041-1-IND", "SF-118.041-1-QI", "SF-118.041-1-EI"],
    ),

    # =====================================================================
    # Part H: Spousal & Parent/Grandparent Unused Credit Transfers (ss. 118.8, 118.81, 118.9) — 3 rules
    # =====================================================================
    rule(
        "SF-118.8", "118.8", "118.8", "permission", "a married individual or common-law partner",
        "Transfer of unused credits to spouse or common-law partner: an individual who is married or in a common-law partnership at any time in the year (excluding an individual living separate and apart at year-end and for a period of 90 days commencing in the year due to breakdown) may deduct `A + B − C` (floored at 0 by s. 257), where `A` is the s. 118.81 tuition tax credit transferred by the spouse/common-law partner (`tuitionTransferred`), `B` is the spouse/common-law partner's credits deductible under s. 118(1)(b.1) (infirm child caregiver), s. 118(2) (age), s. 118(3) (pension), and s. 118.3(1) (disability) (`eligibleSpouseCredits`), and `C` is the excess, if any, of (a) the spouse/CLP's Part I tax payable claiming only s. 118(1)(c) BPA, s. 118(10) employment, ss. 118.01–118.07, 118.3, 118.61, and 118.7 (`spouseTaxBase`) over (b) the lesser of (i) the spouse/CLP's s. 118.5 tuition credit (`spouseTuition`) and (ii) the spouse/CLP's Part I tax payable after ss. 118–118.07, 118.3, 118.61, and 118.7 (`taxAfterSpecifiedCredits`, the same statutory quantity as B in s. 118.81). Sections 118(2), 118(10), 118.02–118.07 (other than 118.041), 118.3, 118.5, and 118.61 are outside this block.",
        conditions=[
            "individual is married or in a common-law partnership at any time in the taxation year",
            "carve-out: does not apply if living separate and apart from spouse/CLP at year-end and for a period of 90 days commencing in the year due to breakdown of marriage or common-law partnership",
        ],
        quote="For the purpose of computing the tax payable under this Part for a taxation year by an individual who, at any time in the year, is a married person or a person who is in a common-law partnership (other than an individual who, by reason of a breakdown of their marriage or common-law partnership, is living separate and apart from the individual’s spouse or common-law partner at the end of the year and for a period of 90 days commencing in the year), there may be deducted an amount determined by the formula A + B - C",
        formula=excess(
            add(var("tuitionTransferred"), var("eligibleSpouseCredits")),
            excess(var("spouseTaxBase"), lesser(var("spouseTuition"), var("taxAfterSpecifiedCredits"))),
        ),
        amounts=[("spousal_transfer_separation_days", 90, 1)],
        def_links=["SF-248-INDIVIDUAL", "SF-248-PERSON", "SF-248-CLSHIP", "SF-248-CLP", "SF-248-AMOUNT", "SF-118.81", "SF-257"],
    ),
    rule(
        "SF-118.81", "118.81", "118.81", "definition", "the Act",
        "In this Subdivision (FR: 'la présente sous-section'), “tuition tax credit transferred” for a taxation year by a person to an individual is the lesser of (a) `A − B` (floored at 0 by s. 257), where `A` is the lesser of (i) the person's s. 118.5 tuition tax credit (`tuitionCredit`) and (ii) `appropriatePct × $5,000`, and `B` is the person's Part I tax payable if no amount were deductible under this Division other than under ss. 118 to 118.07, 118.3, 118.61, and 118.7 (`taxAfterSpecifiedCredits`), and (b) the amount designated in writing by the person for s. 118.8 or s. 118.9 (`designatedAmount`). Section 118.5 is outside this block.",
        conditions=[
            "person designates an amount in writing for the purpose of s. 118.8 or s. 118.9",
            "capped at lesser of (a) unused tuition credit up to appropriatePct × $5,000 minus taxAfterSpecifiedCredits and (b) written designated amount",
        ],
        quote="In this Subdivision, the tuition tax credit transferred for a taxation year by a person to an individual is the lesser of (a) the amount determined by the formula A - B",
        formula=lesser(
            excess(lesser(var("tuitionCredit"), mul(var("appropriatePct"), lit(5000))), var("taxAfterSpecifiedCredits")),
            var("designatedAmount"),
        ),
        amounts=[("tuition_transfer_base_cap_dollars", 5000, 1)],
        def_links=["SF-248-PERSON", "SF-248-INDIVIDUAL", "SF-248-AMOUNT", "SF-248-APPROPRIATE-PCT", "SF-257"],
    ),
    rule(
        "SF-118.9", "118.9", "118.9", "permission", "the sole designated parent or grandparent of an individual",
        "Transfer of unused tuition tax credit to parent or grandparent: if for a taxation year a parent or grandparent of an individual (other than an individual in respect of whom the individual's spouse or common-law partner deducts an amount under s. 118 or s. 118.8 for the year) is the only person designated in writing by the individual for s. 118.9, the parent or grandparent may deduct the s. 118.81 tuition tax credit transferred by the individual (`tuitionTransferred`).",
        conditions=[
            "parent or grandparent of the individual is the ONLY person designated in writing by the individual for s. 118.9 for the year",
            "carve-out: does not apply if the individual's spouse or common-law partner deducts an amount under s. 118 or s. 118.8 in respect of the individual for the year",
        ],
        quote="If for a taxation year a parent or grandparent of an individual (other than an individual in respect of whom the individual’s spouse or common-law partner deducts an amount under section 118 or 118.8 for the year) is the only person designated in writing by the individual for the year for the purpose of this section, there may be deducted in computing the tax payable under this Part for the year by the parent or grandparent, as the case may be, the tuition tax credit transferred for the year by the individual to the parent or grandparent, as the case may be.",
        formula=var("tuitionTransferred"),
        def_links=["SF-248-PERSON", "SF-252-2A", "SF-252-2D", "SF-248-INDIVIDUAL", "SF-248-CLP", "SF-248-AMOUNT", "SF-118.81"],
    ),
]

COMBOS = [
    ("SF-248-CLP", "252(1)", "exception"),
    ("SF-248-CLP", "252(2)", "exception"),
    ("SF-60.03-2", "118(3)", "deeming"),
    ("SF-60.03-4", "60.03(1)", "exception"),
    ("SF-60.03-4", "60.03(2)", "exception"),
    ("SF-60.03-4", "56(1)(a.2)", "exception"),
    ("SF-60.03-4", "60(c)", "exception"),
    ("SF-118-7-EPI", "118(8)", "subjectTo"),
    ("SF-118-7-EPI", "118(8.1)", "subjectTo"),
    ("SF-118-7-PI", "118(8)", "subjectTo"),
    ("SF-118-7-PI", "118(8.1)", "subjectTo"),
    ("SF-118-7-QPI", "118(8)", "subjectTo"),
    ("SF-118-7-QPI", "118(8.1)", "subjectTo"),
    ("SF-118-8-EXCL", "118(7)", "exception"),
    ("SF-118-8.1", "118(7)", "deeming"),
    ("SF-118-1-B1", "118(4)(a)", "exception"),
    ("SF-118-1-B1", "118(4)(b)", "exception"),
    ("SF-118-1-E", "118(4)(c)", "exception"),
    ("SF-118-4-A", "118(1)(a)", "exception"),
    ("SF-118-4-A", "118(1)(b)", "exception"),
    ("SF-118-4-A1", "118(1)(b)", "exception"),
    ("SF-118-4-A2", "118(1)(a)", "deeming"),
    ("SF-118-4-A2", "118(1)(b)", "deeming"),
    ("SF-118-4-A2", "118(1)(d)", "deeming"),
    ("SF-118-4-B", "118(1)(b)", "exception"),
    ("SF-118-4-B1", "118(1)(b.1)", "exception"),
    ("SF-118-4-C", "118(1)(d)", "exception"),
    ("SF-118-4-D-i", "118(1)(d)", "exception"),
    ("SF-118-5", "118(1)(a)", "exception"),
    ("SF-118-5", "118(1)(b)", "exception"),
    ("SF-118-5", "118(1)(b.1)", "exception"),
    ("SF-118-5", "118(1)(d)", "exception"),
    ("SF-118-5", "118(1)(e)", "exception"),
    ("SF-118-5.1", "118(5)", "exception"),
    ("SF-118-9.1", "118(1)(b.1)", "forGreaterCertainty"),
    ("SF-118.01-3-CAP", "118.01(2)", "exception"),
    ("SF-118.041-1-IND", "248(1)", "exception"),
    ("SF-118.041-1-EI", "118(1)(b)", "exception"),
    ("SF-118.041-1-EI", "118(1)(d)", "exception"),
    ("SF-118.041-5A", "118.041(3)", "exception"),
    ("SF-118.041-5B", "118.041(3)", "exception"),
    ("SF-118.041-6", "118.041(5)(a)", "deeming"),
    ("SF-118.041-6", "118.041(5)(b)", "deeming"),
    ("SF-118.041-6", "118.041(5)(c)", "deeming"),
    ("SF-118.041-7", "118.041(1)", "deeming"),
]

EVALUATOR = r'''
/-- Whole dollars as an amount, for golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- s. 248(1) death benefit (branch (a) sole surviving spouse/CLP). -/
def deathBenefitSpouse (deathBenefitReceived priorDeathBenefitsReceived : Amount) : Amount :=
  evalExpr [
    ("deathBenefitReceived", deathBenefitReceived),
    ("priorDeathBenefitsReceived", priorDeathBenefitsReceived)
  ] (ruleFormula rule_SF_248_DEATH_BENEFIT)

/-- s. 257 negative algebraic formula floor `max(0, x)`. -/
def algebraicFloor (algebraicResult : Amount) : Amount :=
  evalExpr [("algebraicResult", algebraicResult)] (ruleFormula rule_SF_257)

/-- s. 60.03(1) age 65+ eligible pension income total (with RCA & Veterans caps). -/
def splitEligiblePension65 (s118Epi rcaLifeAnnuityIfAttained65 vetBenefits dbLimit : Amount) : Amount :=
  evalExpr [
    ("s118Epi", s118Epi),
    ("rcaLifeAnnuityIfAttained65", rcaLifeAnnuityIfAttained65),
    ("vetBenefits", vetBenefits),
    ("dbLimit", dbLimit)
  ] (ruleFormula rule_SF_60_03_1_EPI)

/-- s. 60.03(1) split-pension amount `min(electedAmount, 0.5 × s6003Epi × monthFraction)`. -/
def splitPensionAmount (electedAmount s6003Epi monthFraction : Amount) : Amount :=
  evalExpr [
    ("electedAmount", electedAmount),
    ("s6003Epi", s6003Epi),
    ("monthFraction", monthFraction)
  ] (ruleFormula rule_SF_60_03_1_SPA)

/-- s. 118(3) pension income tax credit `A × min($2,000, s118Epi + vetRisb + vetIrb)`. -/
def pensionCredit (appropriatePct s118Epi vetRisb vetIrb : Amount) : Amount :=
  evalExpr [
    ("appropriatePct", appropriatePct),
    ("s118Epi", s118Epi),
    ("vetRisb", vetRisb),
    ("vetIrb", vetIrb)
  ] (ruleFormula rule_SF_118_3)

/-- s. 118(1)(a)(ii) pre-rate spousal component `excess(infirmSupplementC + bpa, spouseIncome)`. -/
def spousalComponent (infirmSupplementC bpa spouseIncome : Amount) : Amount :=
  evalExpr [
    ("infirmSupplementC", infirmSupplementC),
    ("bpa", bpa),
    ("spouseIncome", spouseIncome)
  ] (ruleFormula rule_SF_118_1_A_CARE)

/-- s. 118(1)(b)(iv) pre-rate wholly dependent component `excess(infirmSupplementD + bpa, dependantIncome)`. -/
def whollyDepComponent (infirmSupplementD bpa dependantIncome : Amount) : Amount :=
  evalExpr [
    ("infirmSupplementD", infirmSupplementD),
    ("bpa", bpa),
    ("dependantIncome", dependantIncome)
  ] (ruleFormula rule_SF_118_1_B_CARE)

/-- s. 118(1)(b.1) infirm child under 18 caregiver credit `A × ($2,150 × qualifyingChildCount)`. -/
def infirmChildCredit (appropriatePct qualifyingChildCount : Amount) : Amount :=
  evalExpr [
    ("appropriatePct", appropriatePct),
    ("qualifyingChildCount", qualifyingChildCount)
  ] (ruleFormula rule_SF_118_1_B1)

/-- s. 118(1)(d) Canada caregiver credit per qualifying person `A × excess($6,883, excess(personIncome, $16,163))`. -/
def canadaCaregiverCredit (appropriatePct personIncome : Amount) : Amount :=
  evalExpr [
    ("appropriatePct", appropriatePct),
    ("personIncome", personIncome)
  ] (ruleFormula rule_SF_118_1_D)

/-- s. 118(1)(e) additional caregiver top-up `A × excess(caregiverDAmount, spousalOrDepAmount)`. -/
def caregiverTopUp (appropriatePct caregiverDAmount spousalOrDepAmount : Amount) : Amount :=
  evalExpr [
    ("appropriatePct", appropriatePct),
    ("caregiverDAmount", caregiverDAmount),
    ("spousalOrDepAmount", spousalOrDepAmount)
  ] (ruleFormula rule_SF_118_1_E)

/-- s. 118.7 EI, QPIP, and CPP/provincial plan tax credit with all 5 statutory caps in Expr. -/
def eiCppCredit (appropriatePct eiPremiums eiMaxPremiums qpipEmployee qpipEmpMax
    qpipSelfEmp qpipSelfMax s60gDeduct cppEmployee cppEmpMax cppSelfEmp cppSelfMax s60eDeduct : Amount) : Amount :=
  evalExpr [
    ("appropriatePct", appropriatePct),
    ("eiPremiums", eiPremiums),
    ("eiMaxPremiums", eiMaxPremiums),
    ("qpipEmployee", qpipEmployee),
    ("qpipEmpMax", qpipEmpMax),
    ("qpipSelfEmp", qpipSelfEmp),
    ("qpipSelfMax", qpipSelfMax),
    ("s60gDeduct", s60gDeduct),
    ("cppEmployee", cppEmployee),
    ("cppEmpMax", cppEmpMax),
    ("cppSelfEmp", cppSelfEmp),
    ("cppSelfMax", cppSelfMax),
    ("s60eDeduct", s60eDeduct)
  ] (ruleFormula rule_SF_118_7)

/-- s. 118.01(2) adoption expense tax credit `A × min($15,000, excess(expenses, reimbursements))`. -/
def adoptionCredit (appropriatePct adoptionExpenses reimbursements : Amount) : Amount :=
  evalExpr [
    ("appropriatePct", appropriatePct),
    ("adoptionExpenses", adoptionExpenses),
    ("reimbursements", reimbursements)
  ] (ruleFormula rule_SF_118_01_2)

/-- s. 118.041(3) home accessibility tax credit `A × min($20,000, qualifyingExpenditures)`. -/
def homeAccessibilityCredit (appropriatePct qualifyingExpenditures : Amount) : Amount :=
  evalExpr [
    ("appropriatePct", appropriatePct),
    ("qualifyingExpenditures", qualifyingExpenditures)
  ] (ruleFormula rule_SF_118_041_3)

/-- s. 118.8 unused credits transferred to spouse or common-law partner. -/
def spousalTransferCredit (tuitionTransferred eligibleSpouseCredits spouseTaxBase spouseTuition taxAfterSpecifiedCredits : Amount) : Amount :=
  evalExpr [
    ("tuitionTransferred", tuitionTransferred),
    ("eligibleSpouseCredits", eligibleSpouseCredits),
    ("spouseTaxBase", spouseTaxBase),
    ("spouseTuition", spouseTuition),
    ("taxAfterSpecifiedCredits", taxAfterSpecifiedCredits)
  ] (ruleFormula rule_SF_118_8)

/-- s. 118.81 tuition tax credit transferred. -/
def tuitionTransferredAmount (appropriatePct tuitionCredit taxAfterSpecifiedCredits designatedAmount : Amount) : Amount :=
  evalExpr [
    ("appropriatePct", appropriatePct),
    ("tuitionCredit", tuitionCredit),
    ("taxAfterSpecifiedCredits", taxAfterSpecifiedCredits),
    ("designatedAmount", designatedAmount)
  ] (ruleFormula rule_SF_118_81)
'''

GOLDEN = [
    ("golden_fp1_split_pension_full_year_elected_capped_at_30k",
     "amountEq (splitPensionAmount (d 40000) (d 60000) (d 1)) (d 30000) = true"),
    ("golden_fp2_split_pension_elected_below_cap_12k",
     "amountEq (splitPensionAmount (d 12000) (d 60000) ⟨6, 12⟩) (d 12000) = true"),
    ("golden_fp3_split_epi_rca_capped_at_35x_dblimit",
     "amountEq (splitEligiblePension65 (d 80000) (d 50000) (d 0) (d 3500)) (d 122500) = true"),
    ("golden_fp4_pension_credit_15pct_at_cap_2000",
     "amountEq (pensionCredit ⟨15, 100⟩ (d 12000) (d 0) (d 0)) (d 300) = true"),
    ("golden_fp5_pension_credit_15pct_below_cap_1200",
     "amountEq (pensionCredit ⟨15, 100⟩ (d 1200) (d 0) (d 0)) (d 180) = true"),
    ("golden_fp6_infirm_child_credit_two_children_15pct",
     "amountEq (infirmChildCredit ⟨15, 100⟩ (d 2)) (d 645) = true"),
    ("golden_fp7_caregiver_full_below_16163",
     "amountEq (canadaCaregiverCredit ⟨15, 100⟩ (d 10000)) ⟨20649, 20⟩ = true"),
    ("golden_fp8_caregiver_phaseout_at_20000",
     "amountEq (canadaCaregiverCredit ⟨15, 100⟩ (d 20000)) ⟨9138, 20⟩ = true"),
    ("golden_fp9_caregiver_zero_at_23046",
     "amountEq (canadaCaregiverCredit ⟨15, 100⟩ (d 23046)) (d 0) = true"),
    ("golden_fp10_caregiver_topup_when_d_exceeds_a",
     "amountEq (caregiverTopUp ⟨15, 100⟩ (d 6883) (d 4000)) ⟨8649, 20⟩ = true"),
    ("golden_fp11_ei_cpp_credit_employee_capped",
     "amountEq (eiCppCredit ⟨15, 100⟩ (d 1200) (d 1000) (d 0) (d 0) (d 0) (d 0) (d 0) (d 4200) (d 3800) (d 0) (d 0) (d 0)) (d 720) = true"),
    ("golden_fp12_adoption_credit_capped_at_15000",
     "amountEq (adoptionCredit ⟨15, 100⟩ (d 22000) (d 2000)) (d 2250) = true"),
    ("golden_fp13_hatc_senior_capped_at_20000",
     "amountEq (homeAccessibilityCredit ⟨15, 100⟩ (d 28000)) (d 3000) = true"),
    ("golden_fp14_spousal_transfer_full_unused_credits",
     "amountEq (spousalTransferCredit (d 750) (d 1200) (d 400) (d 0) (d 400)) (d 1550) = true"),
    ("golden_fp15_tuition_transfer_capped_at_5000_times_15pct",
     "amountEq (tuitionTransferredAmount ⟨15, 100⟩ (d 1200) (d 200) (d 1000)) (d 550) = true"),
    ("golden_fp16_death_benefit_spouse_10k_exemption",
     "amountEq (deathBenefitSpouse (d 15000) (d 0)) (d 5000) = true"),
    ("golden_fp17_spousal_component_with_2150_supplement",
     "amountEq (spousalComponent (d 2150) (d 15000) (d 5000)) (d 12150) = true"),
    ("golden_fp18_s257_floor_negative_to_zero",
     "amountEq (algebraicFloor (d (-500))) (d 0) = true"),
]

INTERACTIONS = [
    ("combo_pension_split_doubles_household_credit_cap",
     "amountEq (amountAdd (pensionCredit ⟨15, 100⟩ (d 20000) (d 0) (d 0)) (pensionCredit ⟨15, 100⟩ (d 20000) (d 0) (d 0))) (d 600) = true"),
    ("combo_caregiver_zero_equals_zero_above_phaseout",
     "amountEq (canadaCaregiverCredit ⟨15, 100⟩ (d 25000)) (d 0) = true"),
    ("combo_hatc_le_3000_at_15pct",
     "amountEq (homeAccessibilityCredit ⟨15, 100⟩ (d 50000)) (d 3000) = true"),
    ("combo_adoption_zero_when_fully_reimbursed",
     "amountEq (adoptionCredit ⟨15, 100⟩ (d 10000) (d 10000)) (d 0) = true"),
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
        "-- Income Tax Act (I-3.3): rules block ita-seniors-families,",
        "-- pension income splitting, pension credit, caregiver amounts, EI/QPIP/CPP credit, adoption, HATC, and transfers.",
        "import CaLaw.Rules",
        "",
        "set_option maxRecDepth 16384",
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
    total_links = sum(len(r["defLinks"]) for r in rules)
    print(
        f"{CHAPTER} {BLOCK}: {len(rules)} rules ({len(definition_ids)} definitions), "
        f"{len(edges)} override edges ({resolved} resolved inside the block, "
        f"{len(edges) - resolved} marked unencoded), {total_links} defLinks, {len(COMBOS)} combination theorems"
    )
    print("all quote, override-words and section checks pass")


if __name__ == "__main__":
    main()
