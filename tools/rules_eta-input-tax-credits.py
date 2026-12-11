#!/usr/bin/env python3
"""Rules layer: Excise Tax Act (E-15), block eta-input-tax-credits:
Part IX, Division II input tax credits (ss. 169-180.01 area), commercial
activity thresholds and apportionment (ss. 141, 141.01), pointed-to capital
personal property and passenger vehicle / aircraft ITC limits (ss. 199, 201,
202), charities net tax & restricted ITCs (s. 225.1), and selected listed
financial institutions SAM adjustment (s. 225.2), closed over the live
s. 123(1) definitions they use (including basic tax content).

Depends on: eta-charging-place-of-supply (merged).
Statement hash: stmt-bfae3358, from claim issue #77.

Run: python3 tools/rules_eta-input-tax-credits.py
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
CHAPTER = "E-15"
BLOCK = "eta-input-tax-credits"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "EtaInputTaxCredits.lean")
NAMESPACE = "CaLaw.Rules.EtaInputTaxCredits"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

VARS = {
    "taxPayableOrPaid",
    "commercialUsePct",
    "totalTaxPayable",
    "acbInclusionPct",
    "importationTax",
    "btcTaxTotalA",
    "btcRecoverableB",
    "fmvToCostRatio",
    "btcProvTotalJ",
    "btcProvRecoverableK",
    "fmvToValueRatio",
    "slfiBaseTaxD",
    "slfiProvPctE",
    "slfiProvRateF",
    "benefitAmount",
    "reimbursements",
    "allowanceAmount",
    "workerTaxPaid",
    "reimbursedPct",
    "personActivitiesPct",
    "containerConsideration",
    "considerationPaid",
    "fairMarketValue",
    "totalConsideration",
    "levyServiceConsideration",
    "baseConsideration",
    "additionalConsideration",
    "actualVehicleTax",
    "ceilingTaxA",
    "netRebateFactorB",
    "priorVehicleItcsC",
    "newVehicleCost",
    "capitalCostCeiling",
    "ccaDeducted",
    "charitySpecSupplyTax",
    "charityFullTaxB",
    "charityMistakenTaxB1",
    "charityRecaptureC",
    "charityAdd238_1D",
    "charityCapitalRealItcsA",
    "charitySpecDedB",
    "charitySpecDedB1",
    "charityFull232_1DedB2",
    "charityCapitalRealDedC",
    "charityPriorNon225_1ItcsD",
    "slfiFedTaxA",
    "slfiFedItcsB",
    "slfiProvPctC",
    "slfiProvRateD",
    "slfiProvTaxF",
    "slfiPrescribedG",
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
    # Part A: Core s. 123(1) definition closure (69 rules, incl. basic tax content)
    # =====================================================================
    rule(
        "ITC-123-AMOUNT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “amount” means money, property, or a service, expressed in terms of the amount of money or the value in terms of money of the property or service.",
        quote="amount means money, property or a service, expressed in terms of the amount of money or the value in terms of money of the property or service;",
        def_links=["ITC-123-PROPERTY", "ITC-123-SERVICE"],
    ),
    rule(
        "ITC-123-ASSESSMENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “assessment” means an assessment under Part IX and includes a reassessment under Part IX.",
        quote="assessment means an assessment under this Part and includes a reassessment under this Part;",
    ),
    rule(
        "ITC-123-BTC-A", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “basic tax content” at a particular time of property of a person means, under paragraph (a) (except where paragraph (b) applies for property brought into a participating province), (A - B) × C, where A is the total of (i) tax payable on last acquisition/importation, (ii) tax payable on subsequent improvements, (iii) notional s. 165 tax absent s. 153(4)/167/167.11/exclusive commercial use, (iv) notional ss. 218/218.1/Div. IV.1 tax absent exclusive commercial use, and (v) SLFI D × E × F / G adjustments; B is the total of exempt tax, SLFI provincial tax under s. 165(2)/212.1, and non-ITC rebates/refunds/remissions recoverable (or that would have been recoverable if acquired exclusively for non-commercial activities); and C is the lesser of 1 and the ratio H/I (FMV at the particular time divided by total original consideration/s. 215 value plus subsequent improvement consideration/value). Note: the ratio H/I is passed as variable fmvToCostRatio because Expr does not divide by a variable.",
        conditions=[
            "except where paragraph (b) applies (property brought into a participating province under s. 220.05)",
            "A = sum of (i)-(v): actual tax on last acquisition/importation and improvements, notional s. 165 and ss. 218/218.1/Div. IV.1 tax, plus SLFI D × E × F / G amounts",
            "B = sum of (i)-(iv): exempt tax under other Acts, SLFI s. 165(2)/212.1 tax, and non-ITC rebates/refunds/remissions recoverable",
            "C = lesser(1, H/I) where H = FMV at particular time and I = original consideration/s. 215 value plus subsequent improvements",
        ],
        overrides=[
            edge("exception", "123(1)", "except where paragraph (b) applies", "Paragraph (a) yields to paragraph (b) when property was brought into a participating province under s. 220.05."),
        ],
        quote="basic tax content , at a particular time, of property of a person means (a) except where paragraph (b) applies, the amount determined by the formula (A - B) × C",
        formula=mul(sub(var("btcTaxTotalA"), var("btcRecoverableB")), lesser(lit(1), var("fmvToCostRatio"))),
        amounts=[("depreciation factor cap", 1, 1)],
        def_links=["ITC-123-PROPERTY", "ITC-123-PERSON", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-IMPORT", "ITC-123-IMPROVEMENT", "ITC-123-PARTICIPATING-PROV", "ITC-123-CAPITAL-PROPERTY", "ITC-123-SUPPLIER", "ITC-123-EXCLUSIVE", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-SLFI", "ITC-123-TAXATION-YEAR", "ITC-123-TAX-RATE", "ITC-123-REPORTING-PERIOD", "ITC-123-FMV", "ITC-123-CONSIDERATION", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-123-BTC-SLFI-5", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, for subparagraph (a)(v) of “basic tax content” (branch (C): in any other case, i.e., where neither pre-July 1, 2006 branch (A) nor June 30, 2006–January 1, 2008 branch (B) applies), each SLFI component is D × E × F / G where D is an amount of tax under s. 165(1), s. 212, or s. 218 referred to in A(i)-(iii) (other than tax that the person was exempt from paying under any other Act or law) that became or would have become payable while an SLFI; E is the person's provincial percentage under s. 225.2(2) for the taxation year that includes when that tax became or would have become payable; F is that province's tax rate; and G is 5% (5/100, so dividing by 5% equals multiplying by 20: 20 × D × E × F). Subparagraph (b)(vi) applies the parallel formula M × N × O / P (branch (C): P = 5%) to post-entry s. 165(1)/212/218 tax in J(iii)-(iv) (excluding tax exempt under any other Act or law) payable after the property was brought into the participating province while an SLFI. Note: summation across multiple tax amounts and participating provinces is prose debt.",
        conditions=[
            "D (and M in para. (b)(vi)) excludes tax that the person was exempt from paying under any other Act or law; M further applies only to tax in J(iii)-(iv) after the property was brought into the participating province",
            "E (and N) is the SLFI provincial percentage under s. 225.2(2) for the taxation year that includes the time the tax became (or would have become) payable",
            "branch (C): 'in any other case' (neither branch (A) nor branch (B) applies), G (and P) = 5%, encoded as 20 × D × E × F",
        ],
        quote="all amounts determined by the formula D × E × F/G where D is an amount of tax (other than tax that the person was exempt from paying under any other Act or law) under subsection 165(1) or section 212 or 218",
        formula=rate("20/1", mul(var("slfiBaseTaxD"), mul(var("slfiProvPctE"), var("slfiProvRateF")))),
        amounts=[("branch (C) G/P rate", 5, 100)],
        def_links=["ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-PERSON", "ITC-123-SLFI", "ITC-123-PARTICIPATING-PROV", "ITC-123-TAXATION-YEAR", "ITC-123-TAX-RATE", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-123-BTC-SLFI-6", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, for subparagraph (a)(v) (and parallel subparagraph (b)(vi)) of “basic tax content” under branch (B) (reporting period of the SLFI ending after June 30, 2006, but before January 1, 2008), each SLFI component is D × E × F / G (or M × N × O / P) with G = P = 6% (6/100, so dividing by 6% equals multiplying by 100/6: (100/6) × D × E × F).",
        conditions=[
            "D (and M in para. (b)(vi)) excludes tax exempt under any other Act or law; M applies only to post-entry J(iii)-(iv) tax",
            "E (and N) is the SLFI provincial percentage under s. 225.2(2) for the taxation year that includes when the tax became (or would have become) payable",
            "branch (B): amount is included (or would be included if tax became payable) in s. 225.2(2) A for a reporting period of the SLFI ending after June 30, 2006, but before January 1, 2008 -> G = P = 6%",
        ],
        quote="(B) 6%, if the amount determined for D is included, or would be included if the tax became payable, in the description of A in subsection 225.2(2) for a reporting period of the selected listed financial institution that ends after June 30, 2006, but before January 1, 2008, and",
        formula=rate("100/6", mul(var("slfiBaseTaxD"), mul(var("slfiProvPctE"), var("slfiProvRateF")))),
        amounts=[("branch (B) G/P rate", 6, 100)],
        def_links=["ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-PERSON", "ITC-123-SLFI", "ITC-123-PARTICIPATING-PROV", "ITC-123-TAXATION-YEAR", "ITC-123-TAX-RATE", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-123-BTC-SLFI-7", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, for subparagraph (a)(v) (and parallel subparagraph (b)(vi)) of “basic tax content” under branch (A) (reporting period of the SLFI ending before July 1, 2006), each SLFI component is D × E × F / G (or M × N × O / P) with G = P = 7% (7/100, so dividing by 7% equals multiplying by 100/7: (100/7) × D × E × F).",
        conditions=[
            "D (and M in para. (b)(vi)) excludes tax exempt under any other Act or law; M applies only to post-entry J(iii)-(iv) tax",
            "E (and N) is the SLFI provincial percentage under s. 225.2(2) for the taxation year that includes when the tax became (or would have become) payable",
            "branch (A): amount is included (or would be included if tax became payable) in s. 225.2(2) A for a reporting period of the SLFI ending before July 1, 2006 -> G = P = 7%",
        ],
        quote="(A) 7%, if the amount determined for D is included, or would be included if the tax became payable, in the description of A in subsection 225.2(2) for a reporting period of the selected listed financial institution that ends before July 1, 2006,",
        formula=rate("100/7", mul(var("slfiBaseTaxD"), mul(var("slfiProvPctE"), var("slfiProvRateF")))),
        amounts=[("branch (A) G/P rate", 7, 100)],
        def_links=["ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-PERSON", "ITC-123-SLFI", "ITC-123-PARTICIPATING-PROV", "ITC-123-TAXATION-YEAR", "ITC-123-TAX-RATE", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-123-BTC-B", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, under paragraph (b) of “basic tax content”, if the person brought the property into a participating province from another province in circumstances where s. 220.05 tax was payable (or would have been payable absent exclusive commercial use or statutory exemption), the basic tax content is (J - K) × L, where J is the total of (i) basic tax content under paragraph (a) immediately before bringing in, (ii) s. 220.05 tax on bringing in, (iii) tax on post-bringing-in improvements, (iv)-(v) notional s. 165/220.05/218/218.1/Div. IV.1 tax on the property or improvements, and (vi) SLFI M × N × O / P amounts; K is the total of exempt tax, SLFI s. 165(2)/212.1 tax, and recoverable non-ITC rebates/refunds/remissions; and L is lesser(1, Q/R) (FMV divided by s. 220.05/220.06/220.07 value plus post-bringing-in improvements). Note: Q/R is passed as variable fmvToValueRatio because Expr does not divide by a variable.",
        conditions=[
            "applies if property was brought into a participating province from another province where s. 220.05 tax was payable (or would have been absent exclusive commercial use or statutory exemption)",
            "J includes prior paragraph (a) basic tax content plus s. 220.05 tax, post-entry improvement tax, notional tax, and SLFI M × N × O / P amounts",
            "K = exempt tax, SLFI s. 165(2)/212.1 tax, and recoverable non-ITC rebates/refunds/remissions",
            "L = lesser(1, Q/R) where Q = FMV at particular time and R = s. 220.05(1)/220.06(1)/220.07(3) value plus post-entry improvements",
        ],
        quote="if the person brought the property into a participating province from another province for consumption, use or supply in the participating province in circumstances in which the person was required to pay tax in respect of the property under section 220.05",
        formula=mul(sub(var("btcProvTotalJ"), var("btcProvRecoverableK")), lesser(lit(1), var("fmvToValueRatio"))),
        amounts=[("depreciation factor cap", 1, 1)],
        def_links=["ITC-123-PERSON", "ITC-123-PROPERTY", "ITC-123-PARTICIPATING-PROV", "ITC-123-PROVINCE", "ITC-123-SUPPLY", "ITC-123-TAX", "ITC-123-EXCLUSIVE", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-AMOUNT", "ITC-123-BTC-A", "ITC-123-IMPORT", "ITC-123-IMPROVEMENT", "ITC-123-CAPITAL-PROPERTY", "ITC-123-SUPPLIER", "ITC-123-SLFI", "ITC-123-TAXATION-YEAR", "ITC-123-TAX-RATE", "ITC-123-REPORTING-PERIOD", "ITC-123-FMV", "ITC-123-CONSIDERATION"],
    ),
    rule(
        "ITC-123-BUSINESS", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “business” includes a profession, calling, trade, manufacture, or undertaking of any kind whatever (whether or not engaged in for profit), and any regular or continuous activity involving the supply of property by way of lease, licence, or similar arrangement, but excludes an office or employment.",
        conditions=["excludes an office or employment"],
        quote="business includes a profession, calling, trade, manufacture or undertaking of any kind whatever, whether the activity or undertaking is engaged in for profit, and any activity engaged in on a regular or continuous basis that involves the supply of property by way of lease, licence or similar arrangement, but does not include an office or employment;",
        def_links=["ITC-123-SUPPLY", "ITC-123-PROPERTY", "ITC-123-OFFICE"],
    ),
    rule(
        "ITC-123-CAPITAL-PROPERTY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “capital property” of a person means property that is (or would be if the person were an Income Tax Act taxpayer) capital property under the Income Tax Act, other than property described in Class 12, 14, 14.1, or 44 of Schedule II to the Income Tax Regulations (external statute/regulations outside this block).",
        conditions=["excludes Class 12, 14, 14.1, and 44 of Schedule II to the Income Tax Regulations"],
        quote="capital property , in respect of a person, means property that is, or would be if the person were a taxpayer under the Income Tax Act , capital property of the person within the meaning of that Act, other than property described in Class 12, 14, 14.1 or 44 of Schedule II to the Income Tax Regulations ;",
        def_links=["ITC-123-PERSON", "ITC-123-PROPERTY"],
    ),
    rule(
        "ITC-123-CARRIER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “carrier” means a person who supplies a freight transportation service within the meaning of subsection 1(1) of Part VII of Schedule VI (outside this block).",
        quote="carrier means a person who supplies a freight transportation service within the meaning assigned by subsection 1(1) of Part VII of Schedule VI;",
        def_links=["ITC-123-PERSON", "ITC-123-SUPPLY", "ITC-123-SERVICE"],
    ),
    rule(
        "ITC-123-CHARITY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “charity” means a registered charity or registered Canadian amateur athletic association within the meaning of s. 248(1) of the Income Tax Act, excluding a public institution.",
        conditions=["excludes a public institution"],
        quote="charity means a registered charity or registered Canadian amateur athletic association within the meaning assigned to those expressions by subsection 248(1) of the Income Tax Act , but does not include a public institution;",
        def_links=["ITC-123-PUBLIC-INSTITUTION"],
    ),
    rule(
        "ITC-123-COMMERCIAL-ACTIVITY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “commercial activity” of a person means (a) a business carried on by the person (other than a no-REOP business carried on by an individual, personal trust, or all-individual partnership), except to the extent to which the business involves the making of exempt supplies by the person, (b) an adventure or concern in the nature of trade (with the same no-REOP and exempt-supply exclusions), and (c) the making of a supply (other than an exempt supply) by the person of real property of the person, including anything done in the course of or in connection with making that supply. ('personal trust' in s. 123(1) is outside this block.)",
        conditions=[
            "(a) business (excluding no-REOP business by individual, personal trust, or all-individual partnership), except to the extent it involves making exempt supplies",
            "(b) adventure or concern in the nature of trade (same no-REOP and exempt-supply exclusions)",
            "(c) making of a supply (other than an exempt supply) of real property of the person, including anything done in the course of or in connection with it",
        ],
        quote="commercial activity of a person means (a) a business carried on by the person (other than a business carried on without a reasonable expectation of profit by an individual, a personal trust or a partnership, all of the members of which are individuals), except to the extent to which the business involves the making of exempt supplies by the person,",
        def_links=["ITC-123-PERSON", "ITC-123-BUSINESS", "ITC-123-INDIVIDUAL", "ITC-123-EXEMPT-SUPPLY", "ITC-123-SUPPLY", "ITC-123-REAL-PROPERTY", "ITC-123-PROPERTY"],
    ),
    rule(
        "ITC-123-COMMERCIAL-SERVICE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “commercial service” in respect of tangible personal property means any service in respect of the property other than (a) a shipping service supplied by a carrier, (b) a financial service, and (c) a service acquired for consumption, use, or supply in the course of or in connection with performing a mining activity (as defined in s. 188.2(1), outside this block) in Canada.",
        conditions=[
            "excludes (a) shipping service supplied by a carrier, (b) financial service, and (c) service in connection with a mining activity under s. 188.2(1) in Canada",
        ],
        quote="commercial service , in respect of tangible personal property, means any service in respect of the property other than (a) a service of shipping the property supplied by a carrier, (b) a financial service, and (c) a service that is acquired for consumption, use or supply in the course of, or in connection with, the performance of a mining activity (as defined in subsection 188.2(1)) in Canada;",
        def_links=["ITC-123-PERSONAL-PROPERTY", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-CARRIER", "ITC-123-FINANCIAL-SERVICE", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-123-CONSIDERATION", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “consideration” includes any amount that is payable for a supply by operation of law.",
        quote="consideration includes any amount that is payable for a supply by operation of law;",
        def_links=["ITC-123-AMOUNT", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-123-COURIER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “courier” has the meaning assigned by subsection 2(1) of the Customs Act (outside this block).",
        quote="courier has the meaning assigned by subsection 2(1) of the Customs Act ;",
    ),
    rule(
        "ITC-123-CREDIT-NOTE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “credit note” means a credit note issued under subsection 232(3) (outside this block).",
        quote="credit note means a credit note issued under subsection 232(3);",
    ),
    rule(
        "ITC-123-DEBIT-NOTE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “debit note” means a debit note issued under subsection 232(3) (outside this block).",
        quote="debit note means a debit note issued under subsection 232(3);",
    ),
    rule(
        "ITC-123-EMPLOYEE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “employee” includes an officer. EN/FR divergence (R. v. Daoust): French (« salarié ») does not mention « cadre » and instead assimilates any person receiving salary, remuneration, or other compensation (« Est assimilée à un salarié la personne qui reçoit un traitement, une rémunération ou toute autre rétribution »); the narrower English officer-inclusion text is encoded here.",
        conditions=[
            "EN/FR divergence: EN 'employee includes an officer' vs. FR 'Est assimilée à un salarié la personne qui reçoit un traitement, une rémunération ou toute autre rétribution'",
        ],
        quote="employee includes an officer;",
        def_links=["ITC-123-OFFICER"],
    ),
    rule(
        "ITC-123-EMPLOYER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “employer”, in relation to an officer, means the person from whom the officer receives remuneration. EN/FR divergence (R. v. Daoust): French (« employeur ») covers every « salarié » by assimilation (« Est considérée comme l’employeur d’un salarié la personne qui lui verse un traitement, un salaire, une rémunération ou toute autre rétribution »); the narrower English officer-only text is encoded here.",
        conditions=[
            "EN/FR divergence: EN restricts to 'in relation to an officer, means' vs. FR 'Est considérée comme l’employeur d’un salarié la personne qui lui verse un traitement, un salaire, une rémunération ou toute autre rétribution'",
        ],
        quote="employer , in relation to an officer, means the person from whom the officer receives remuneration;",
        def_links=["ITC-123-OFFICER", "ITC-123-PERSON"],
    ),
    rule(
        "ITC-123-EXCLUSIVE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “exclusive” means (a) for a person that is not a financial institution, all or substantially all of the consumption, use, or supply of the property or service, and (b) for a financial institution, all of the consumption, use, or supply of the property or service.",
        conditions=[
            "(a) non-financial institution -> all or substantially all",
            "(b) financial institution -> all",
        ],
        quote="exclusive means (a) in respect of the consumption, use or supply of property or a service by a person that is not a financial institution, all or substantially all of the consumption, use or supply of the property or service, and (b) in respect of the consumption, use or supply of property or a service by a financial institution, all of the consumption, use or supply of the property or service;",
        def_links=["ITC-123-SUPPLY", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-PERSON", "ITC-123-FI"],
    ),
    rule(
        "ITC-123-EXEMPT-SUPPLY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “exempt supply” means a supply included in Schedule V (outside this block).",
        quote="exempt supply means a supply included in Schedule V;",
        def_links=["ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-123-FMV", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “fair market value” of property or a service supplied to a person means the fair market value without reference to any tax excluded by section 154 (outside this block) from the consideration for the supply.",
        quote="fair market value of property or a service supplied to a person means the fair market value of the property or service without reference to any tax excluded by section 154 from the consideration for the supply;",
        def_links=["ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-SUPPLY", "ITC-123-PERSON", "ITC-123-TAX", "ITC-123-CONSIDERATION"],
    ),
    rule(
        "ITC-123-FI", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “financial institution”, at any time, means a person who is at that time a financial institution under section 149 (outside this block).",
        quote="financial institution , at any time, means a person who is at that time a financial institution under section 149;",
        def_links=["ITC-123-PERSON"],
    ),
    rule(
        "ITC-123-FINANCIAL-SERVICE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “financial service” means the enumerated financial transactions in paragraphs (a) to (m) — including money exchange/transfer, accounts, lending, financial instruments, insurance policies, (k) any supply deemed by s. 150(1) or s. 158 to be a supply of a financial service, and (l) agreeing to provide or arranging for a service referred to in (a)-(i) and not referred to in (n)-(t) — excluding paragraphs (n) to (t) (including debt collection, management/administrative services, (s) any service whose supply is deemed under Part IX to be a taxable supply, and (t) prescribed services). Full sub-paragraphs (a)-(t) are summarized here as marked prose debt; 'money', 'financial instrument', and 'insurer' are outside this block.",
        conditions=["includes paragraphs (a)-(m) (incl. (k) s. 150(1)/158 deemed financial services and (l) agreeing/arranging for (a)-(i) not in (n)-(t)) and excludes paragraphs (n)-(t) (incl. (s) deemed taxable supplies and (t) prescribed services)"],
        quote="financial service means (a) the exchange, payment, issue, receipt or transfer of money, whether effected by the exchange of currency, by crediting or debiting accounts or otherwise,",
        def_links=["ITC-123-SERVICE", "ITC-123-SUPPLY", "ITC-123-TAXABLE-SUPPLY", "ITC-123-PROPERTY", "ITC-123-CONSIDERATION", "ITC-123-INSURANCE-POLICY", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-123-FISCAL-QUARTER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “fiscal quarter” of a person means a period determined under section 243 (outside this block) to be the fiscal quarter of the person.",
        quote="fiscal quarter of a person means a period that is determined under section 243 to be the fiscal quarter of the person;",
        def_links=["ITC-123-PERSON"],
    ),
    rule(
        "ITC-123-FISCAL-YEAR", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “fiscal year” of a person means (a) if s. 244.1 applies to the person, the period determined under s. 244.1, (b) if s. 244.1 does not apply to the person and a s. 244 election is in effect, the elected period, and (c) in all other cases, the taxation year of the person. Sections 244 and 244.1 are outside this block.",
        quote="fiscal year of a person means (a) if section 244.1 applies to the person, the period determined under that section,",
        def_links=["ITC-123-PERSON", "ITC-123-TAXATION-YEAR"],
    ),
    rule(
        "ITC-123-GOODS", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “goods” has the same meaning as in the Customs Act (outside this block).",
        quote="goods has the same meaning as in the Customs Act ;",
    ),
    rule(
        "ITC-123-GOVERNMENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “government” means Her Majesty in right of Canada or a province.",
        quote="government means Her Majesty in right of Canada or a province;",
        def_links=["ITC-123-PROVINCE"],
    ),
    rule(
        "ITC-123-IMPORT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “import” means import into Canada.",
        quote="import means import into Canada;",
    ),
    rule(
        "ITC-123-IMPROVEMENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “improvement” in respect of property of a person means any property or service supplied to, or goods imported by, the person to improve the property, to the extent the consideration paid or payable or the value of the goods is (or would be if an Income Tax Act taxpayer) included in determining the cost or, for capital property, the adjusted cost base under the Income Tax Act (outside this block).",
        quote="improvement , in respect of property of a person, means any property or service supplied to, or goods imported by, the person for the purpose of improving the property,",
        def_links=["ITC-123-PROPERTY", "ITC-123-PERSON", "ITC-123-SERVICE", "ITC-123-SUPPLY", "ITC-123-GOODS", "ITC-123-IMPORT", "ITC-123-CONSIDERATION", "ITC-123-CAPITAL-PROPERTY"],
    ),
    rule(
        "ITC-123-INDIVIDUAL", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “individual” means a natural person (English version only).",
        quote="individual means a natural person;",
    ),
    rule(
        "ITC-123-INSURANCE-POLICY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “insurance policy” means (a) a policy or contract of insurance (excluding a warranty on quality, fitness, or performance of tangible property supplied to a non-reseller) issued by an insurer (including reinsurance and specified annuity/variable-reserve contracts), (b) a policy or contract in the nature of accident and sickness insurance, whether the policy is issued, or the contract is entered into, by an insurer, and (c) a bid, performance, maintenance, or payment bond for a construction contract ('insurer' is outside this block).",
        conditions=[
            "(a) excludes a warranty on quality, fitness, or performance of tangible property supplied to a person who acquires it otherwise than for resale",
            "(b) accident and sickness insurance qualifies whether or not issued/entered into by an insurer",
        ],
        quote="insurance policy means (a) a policy or contract of insurance (other than a warranty in respect of the quality, fitness or performance of tangible property, where the warranty is supplied to a person who acquires the property otherwise than for resale)",
        def_links=["ITC-123-PROPERTY", "ITC-123-SUPPLY", "ITC-123-PERSON"],
    ),
    rule(
        "ITC-123-LFI", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “listed financial institution” means a person referred to in paragraph 149(1)(a) (outside this block).",
        quote="listed financial institution means a person referred to in paragraph 149(1)(a);",
        def_links=["ITC-123-PERSON"],
    ),
    rule(
        "ITC-123-MEMBERSHIP", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “membership” includes a right granted by a particular person entitling another person to services or facilities not available (or not available to the same extent or for the same fee/charge) to non-holders, including a right conditional on acquiring or owning a share, bond, debenture, or other security.",
        quote="membership includes a right granted by a particular person that entitles another person to services that are provided by, or to the use of facilities that are operated by, the particular person",
        def_links=["ITC-123-PERSON", "ITC-123-SERVICE"],
    ),
    rule(
        "ITC-123-MINISTER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “Minister” means the Minister of National Revenue.",
        quote="Minister means the Minister of National Revenue;",
    ),
    rule(
        "ITC-123-MONTH", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “month” means a period beginning on a particular day in a calendar month and ending on (a) the day immediately before the same calendar number in the next calendar month, or (b) the last day of the next calendar month if it has no such day.",
        quote="month means a period beginning on a particular day in a calendar month and ending on (a) the day immediately before the day in the next calendar month that has the same calendar number as the particular day,",
    ),
    rule(
        "ITC-123-MUNICIPALITY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “municipality” means (a) an incorporated city, town, village, metropolitan authority, township, district, county, rural municipality, or other incorporated municipal body however designated, and (b) such other local authority as the Minister may determine to be a municipality for Part IX.",
        quote="municipality means (a) an incorporated city, town, village, metropolitan authority, township, district, county or rural municipality or other incorporated municipal body however designated, and (b) such other local authority as the Minister may determine to be a municipality for the purposes of this Part;",
        def_links=["ITC-123-MINISTER"],
    ),
    rule(
        "ITC-123-NPO", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “non-profit organization” means a person (other than an individual, estate, trust, charity, public institution, municipality, or government) that was organized and is operated solely for a purpose other than profit, no part of whose income is payable to or otherwise available for the personal benefit of any proprietor, member, or shareholder unless the proprietor, member, or shareholder is a club, society, or association whose primary purpose and function is the promotion of amateur athletics in Canada.",
        conditions=[
            "excludes an individual, estate, trust, charity, public institution, municipality, or government",
            "was organized and is operated solely for a purpose other than profit",
            "no income payable/available for personal benefit of any proprietor, member, or shareholder, unless the proprietor, member, or shareholder is a club, society, or association whose primary purpose and function is the promotion of amateur athletics in Canada",
        ],
        quote="non-profit organization means a person (other than an individual, an estate, a trust, a charity, a public institution, a municipality or a government) that was organized and is operated solely for a purpose other than profit,",
        def_links=["ITC-123-PERSON", "ITC-123-INDIVIDUAL", "ITC-123-CHARITY", "ITC-123-PUBLIC-INSTITUTION", "ITC-123-MUNICIPALITY", "ITC-123-GOVERNMENT"],
    ),
    rule(
        "ITC-123-NON-RESIDENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “non-resident” means not resident in Canada.",
        quote="non-resident means not resident in Canada;",
    ),
    rule(
        "ITC-123-OFFICE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “office” has the meaning in s. 248(1) of the Income Tax Act, excluding (a) trustee in bankruptcy, (b) receiver (including under s. 266(1)), or (c) trustee of a trust or personal representative of a deceased individual where entitled to an amount included in computing ITA income (or ITA business income if an individual).",
        conditions=["excludes (a) trustee in bankruptcy, (b) receiver, and (c) trustee of a trust or personal representative of a deceased individual entitled to an amount included in computing ITA income (or ITA business income if an individual)"],
        quote="office has the meaning assigned by subsection 248(1) of the Income Tax Act , but does not include (a) the position of trustee in bankruptcy,",
        def_links=["ITC-123-INDIVIDUAL", "ITC-123-PERSON", "ITC-123-AMOUNT", "ITC-123-BUSINESS"],
    ),
    rule(
        "ITC-123-OFFICER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “officer” means a person who holds an office.",
        quote="officer means a person who holds an office;",
        def_links=["ITC-123-PERSON", "ITC-123-OFFICE"],
    ),
    rule(
        "ITC-123-PARTICIPATING-PROV", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “participating province” means (a) a province or area referred to in Schedule VIII (excluding the Nova Scotia and Newfoundland offshore areas except to the extent offshore activities are carried on there), and (b) if there is a sales tax harmonization agreement with a provincial government relating to the new harmonized value-added tax system and the province is prescribed, that province. Schedule VIII is in eta-charging-place-of-supply.",
        quote="participating province means (a) a province or area referred to in Schedule VIII, but does not include the Nova Scotia offshore area or the Newfoundland offshore area except to the extent that offshore activities are carried on in that area,",
        def_links=["ITC-123-PROVINCE", "ITC-123-GOVERNMENT", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-123-PASSENGER-VEHICLE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “passenger vehicle” means a passenger vehicle or a zero-emission passenger vehicle as defined in subsection 248(1) of the Income Tax Act (outside this block).",
        quote="passenger vehicle means a passenger vehicle or a zero-emission passenger vehicle , as those terms are defined in subsection 248(1) of the Income Tax Act ;",
    ),
    rule(
        "ITC-123-PERSON", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “person” means an individual, partnership, corporation, estate of a deceased individual, trust, or a body that is a society, union, club, association, commission, or other organization of any kind.",
        quote="person means an individual, a partnership, a corporation, the estate of a deceased individual, a trust, or a body that is a society, union, club, association, commission or other organization of any kind;",
        def_links=["ITC-123-INDIVIDUAL"],
    ),
    rule(
        "ITC-123-PERSONAL-PROPERTY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “personal property” means property that is not real property.",
        quote="personal property means property that is not real property;",
        def_links=["ITC-123-PROPERTY", "ITC-123-REAL-PROPERTY"],
    ),
    rule(
        "ITC-123-PRESCRIBED", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “prescribed” means (a) for form or manner of filing a form, authorized by the Minister, (b) for information on a form, specified by the Minister, (c) for manner of making or filing an election, authorized by the Minister, and (d) in any other case, prescribed by regulation or determined under rules prescribed by regulation (English version only).",
        quote="prescribed means (a) in the case of a form or the manner of filing a form, authorized by the Minister,",
        def_links=["ITC-123-MINISTER"],
    ),
    rule(
        "ITC-123-PROPERTY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “property” means any property, real or personal, movable or immovable, tangible or intangible, corporeal or incorporeal, including any right or interest, share, and chose in action, but excluding money.",
        conditions=["excludes money"],
        quote="property means any property, whether real or personal, movable or immovable, tangible or intangible, corporeal or incorporeal, and includes a right or interest of any kind, a share and a chose in action, but does not include money;",
    ),
    rule(
        "ITC-123-PROVINCE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “province” includes a participating province.",
        quote="province includes a participating province;",
        def_links=["ITC-123-PARTICIPATING-PROV"],
    ),
    rule(
        "ITC-123-PUBLIC-INSTITUTION", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “public institution” means a registered charity (s. 248(1) ITA) that is a school authority, public college, university, hospital authority, or local authority determined under para. (b) of “municipality” to be a municipality.",
        quote="public institution means a registered charity (within the meaning assigned by subsection 248(1) of the Income Tax Act ) that is a school authority, a public college, a university, a hospital authority or a local authority determined under paragraph (b) of the definition municipality to be a municipality;",
        def_links=["ITC-123-MUNICIPALITY"],
    ),
    rule(
        "ITC-123-PUBLIC-SECTOR-BODY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “public sector body” means a government or a public service body.",
        quote="public sector body means a government or a public service body;",
        def_links=["ITC-123-GOVERNMENT", "ITC-123-PUBLIC-SERVICE-BODY"],
    ),
    rule(
        "ITC-123-PUBLIC-SERVICE-BODY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “public service body” means a non-profit organization, charity, municipality, school authority, hospital authority, public college, or university.",
        quote="public service body means a non-profit organization, a charity, a municipality, a school authority, a hospital authority, a public college or a university;",
        def_links=["ITC-123-NPO", "ITC-123-CHARITY", "ITC-123-MUNICIPALITY"],
    ),
    rule(
        "ITC-123-REAL-PROPERTY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “real property” includes (a) in Quebec, immovable property and every lease thereof, (b) in any other place in Canada (EN/FR divergence: FR reads « ailleurs qu’au Québec » without territorial limit to Canada), messuages, lands, tenements, and every legal or equitable estate or interest in real property, and (c) a mobile home, floating home, and any leasehold or proprietary interest therein ('mobile home' and 'floating home' are outside this block).",
        conditions=[
            "EN/FR divergence on para. (b): EN 'in any other place in Canada' vs. FR 'ailleurs qu’au Québec'",
        ],
        quote="real property includes (a) in respect of property in the Province of Quebec, immovable property and every lease thereof,",
        def_links=["ITC-123-PROPERTY", "ITC-123-PROVINCE"],
    ),
    rule(
        "ITC-123-RECIPIENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “recipient” of a supply means (a) the person liable under an agreement to pay consideration, (b) if (a) does not apply, the person liable to pay consideration, or (c) if no consideration is payable, the person to whom sold property is delivered/made available, non-sale property possession/use is given/made available, or a service is rendered; references to a person to whom a supply is made refer to the recipient.",
        quote="recipient of a supply of property or a service means (a) where consideration for the supply is payable under an agreement for the supply, the person who is liable under the agreement to pay that consideration,",
        def_links=["ITC-123-SUPPLY", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-CONSIDERATION", "ITC-123-PERSON", "ITC-123-SALE"],
    ),
    rule(
        "ITC-123-RECORD", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “record” includes an account, agreement, book, chart or table, diagram, form, image, invoice, letter, map, memorandum, plan, return, statement, telegram, voucher, and any other thing containing information in writing or any other form.",
        quote="record includes an account, an agreement, a book, a chart or table, a diagram, a form, an image, an invoice, a letter, a map, a memorandum, a plan, a return, a statement, a telegram, a voucher, and any other thing containing information, whether in writing or in any other form;",
    ),
    rule(
        "ITC-123-REGISTRANT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “registrant” means a person who is registered, or required to be registered, under Subdivision D of Division V (covered in eta-registration-filing).",
        quote="registrant means a person who is registered, or who is required to be registered, under Subdivision D of Division V;",
        def_links=["ITC-123-PERSON"],
    ),
    rule(
        "ITC-123-RELEASE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “release” has the same meaning as in the Customs Act (outside this block).",
        quote="release has the same meaning as in the Customs Act ;",
    ),
    rule(
        "ITC-123-REPORTING-PERIOD", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “reporting period” of a person means the reporting period determined under sections 211.18 and 245 to 251 (covered in eta-registration-filing).",
        quote="reporting period of a person means the reporting period of the person as determined under sections 211.18 and 245 to 251;",
        def_links=["ITC-123-PERSON"],
    ),
    rule(
        "ITC-123-RESIDENTIAL-COMPLEX", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “residential complex” means (a) that part of a building in which one or more residential units are located, together with reasonably necessary common areas/appurtenances/contiguous land and the proportional subjacent land, (b) that part of a building that is (i) the whole or part of a semi-detached house, rowhouse unit, residential condominium unit, or other similar premises that is or is intended to be a separately owned parcel/division of real property AND (ii) a residential unit, together with attributable reasonably necessary common areas/appurtenances/land, (c) the whole of a para. (a) building or subpara. (b)(i) premises owned by or supplied by sale to an individual and used primarily as a place of residence of the individual, a related individual, or a former spouse or common-law partner (with reasonably necessary appurtenances and land), (d) a mobile home (with appurtenances and, if affixed to land other than a residential trailer park site for residential use, attributable reasonably necessary land), and (e) a floating home; excluding a building or part of a building that is a hotel, motel, inn, boarding house, lodging house, or other similar premises (and attributable land/appurtenances) where the building is not described in paragraph (c) and all or substantially all of the leases, licences, or similar arrangements under which residential units are supplied provide, or are expected to provide, for periods of continuous possession or use of less than 60 days. ('residential unit', 'mobile home', and 'floating home' are outside this block.)",
        conditions=[
            "(a)-(e) cover multi-unit residential building parts, separately owned semi-detached/rowhouse/condo residential units, individual owner-occupied whole buildings/premises, mobile homes, and floating homes",
            "excludes hotels, motels, inns, boarding/lodging houses, or similar premises ONLY where the building is NOT described in paragraph (c) AND all or substantially all supply arrangements provide or are expected to provide periods of continuous possession or use of less than 60 days",
        ],
        quote="residential complex means (a) that part of a building in which one or more residential units are located,",
        amounts=[("short-term transient lodging threshold (days)", 60, 1)],
        def_links=["ITC-123-REAL-PROPERTY", "ITC-123-PROPERTY", "ITC-123-INDIVIDUAL", "ITC-123-SALE", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-123-SALE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “sale”, in respect of property, includes any transfer of ownership of the property and a transfer of possession under an agreement to transfer ownership.",
        quote="sale , in respect of property, includes any transfer of the ownership of the property and a transfer of the possession of the property under an agreement to transfer ownership of the property;",
        def_links=["ITC-123-PROPERTY"],
    ),
    rule(
        "ITC-123-SLFI", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “selected listed financial institution” means, at any time, a listed financial institution who is at that time a selected listed financial institution under subsection 225.2(1).",
        quote="selected listed financial institution means, at any time, a listed financial institution who is at that time a selected listed financial institution under subsection 225.2(1);",
        def_links=["ITC-123-LFI", "ITC-225.2-1"],
    ),
    rule(
        "ITC-123-SCDE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “self-contained domestic establishment” has the meaning assigned by subsection 248(1) of the Income Tax Act (outside this block).",
        quote="self-contained domestic establishment has the meaning assigned by subsection 248(1) of the Income Tax Act ;",
    ),
    rule(
        "ITC-123-SERVICE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “service” means anything other than (a) property, (b) money, and (c) anything supplied to an employer by a person who is or agrees to become an employee in the course of or in relation to the office or employment.",
        conditions=["excludes (a) property, (b) money, and (c) employee services to an employer in the course of office or employment"],
        quote="service means anything other than (a) property, (b) money, and (c) anything that is supplied to an employer by a person who is or agrees to become an employee of the employer in the course of or in relation to the office or employment of that person;",
        def_links=["ITC-123-PROPERTY", "ITC-123-SUPPLY", "ITC-123-EMPLOYER", "ITC-123-PERSON", "ITC-123-EMPLOYEE", "ITC-123-OFFICE"],
    ),
    rule(
        "ITC-123-SMALL-SUPPLIER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “small supplier”, at any time, means a person who is at that time a small supplier under section 148 or 148.1 (covered in eta-registration-filing).",
        quote="small supplier , at any time, means a person who is at that time a small supplier under section 148 or 148.1;",
        def_links=["ITC-123-PERSON"],
    ),
    rule(
        "ITC-123-SUPPLIER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “supplier”, in respect of a supply, means the person making the supply (English version only).",
        quote="supplier , in respect of a supply, means the person making the supply;",
        def_links=["ITC-123-SUPPLY", "ITC-123-PERSON"],
    ),
    rule(
        "ITC-123-SUPPLY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “supply” means, subject to sections 133 and 134 (outside this block), the provision of property or a service in any manner, including sale, transfer, barter, exchange, licence, rental, lease, gift, or disposition.",
        overrides=[
            edge("subjectTo", "133", "subject to sections 133 and 134", "Sections 133 and 134 (agreement as supply / option transfer) are outside this block."),
            edge("subjectTo", "134", "subject to sections 133 and 134", "Sections 133 and 134 are outside this block."),
        ],
        quote="supply means, subject to sections 133 and 134, the provision of property or a service in any manner, including sale, transfer, barter, exchange, licence, rental, lease, gift or disposition;",
        def_links=["ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-SALE"],
    ),
    rule(
        "ITC-123-TAX", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “tax” means tax payable under Part IX.",
        quote="tax means tax payable under this Part;",
    ),
    rule(
        "ITC-123-TAX-RATE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “tax rate” for or in relation to a participating province means (a) if there is a sales tax harmonization agreement with the provincial government relating to the new harmonized value-added tax system, the prescribed rate for the province, (b) if the participating province is a participating offshore area, the prescribed rate, and (c) in the absence of a prescribed rate, the rate set opposite the province in Schedule VIII (encoded in eta-charging-place-of-supply).",
        quote="tax rate , for or in relation to a participating province, means (a) if there is a sales tax harmonization agreement with the government of the participating province relating to the new harmonized value-added tax system, the rate that is prescribed for the participating province,",
        def_links=["ITC-123-PARTICIPATING-PROV", "ITC-123-GOVERNMENT", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-123-TAXABLE-SUPPLY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “taxable supply” means a supply made in the course of a commercial activity.",
        quote="taxable supply means a supply that is made in the course of a commercial activity;",
        def_links=["ITC-123-SUPPLY", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-123-TAXATION-YEAR", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “taxation year” of a person means (a) for an Income Tax Act taxpayer (other than an unincorporated person exempt under s. 149(1) ITA), the ITA taxation year, (b) for a partnership under s. 249.1(1)(b)(ii) ITA, its s. 249.1(1) fiscal period, and (c) in any other case, the period that would be the ITA taxation year if it were a corporation other than a professional corporation.",
        quote="taxation year of a person means (a) where the person is a taxpayer, within the meaning of that term in the Income Tax Act",
        def_links=["ITC-123-PERSON", "ITC-123-BUSINESS"],
    ),
    rule(
        "ITC-123-TAXI-BUSINESS", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “taxi business” means (a) a business carried on in Canada of transporting passengers by taxi or other similar vehicle for fares regulated under federal or provincial law, or (b) a business carried on in Canada of transporting passengers for fares by motor vehicle — being a vehicle that would be an “automobile” under ITA s. 248(1) read without “a motor vehicle acquired primarily for use as a taxi,” in its paragraph (c) and without its paragraph (e) (FR cites alinéas b) et d)) — within a particular municipality and its environs if arranged or coordinated through an electronic platform or system, other than (under paragraph (b) only): (i) the part not involving making taxable supplies, (ii) sightseeing or elementary/secondary school transport, or (iii) a prescribed business or activity.",
        conditions=[
            "(a) regulated-fare taxi/similar vehicle passenger transport business in Canada, OR",
            "(b) electronically arranged/coordinated motor-vehicle passenger transport in a municipality and its environs (excluding, under paragraph (b) only, (i) non-taxable-supply parts, (ii) sightseeing or elementary/secondary school transport, and (iii) prescribed businesses/activities)",
        ],
        quote="taxi business means (a) a business carried on in Canada of transporting passengers by taxi or other similar vehicle for fares that are regulated under the laws of Canada or a province,",
        def_links=["ITC-123-BUSINESS", "ITC-123-PROVINCE", "ITC-123-PERSON", "ITC-123-MUNICIPALITY", "ITC-123-TAXABLE-SUPPLY", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-123-USED-TPP", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “used tangible personal property” means tangible personal property that has been used in Canada.",
        quote="used tangible personal property means tangible personal property that has been used in Canada;",
        def_links=["ITC-123-PERSONAL-PROPERTY", "ITC-123-PROPERTY"],
    ),
    rule(
        "ITC-123-ZERO-RATED", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “zero-rated supply” means a supply included in Schedule VI (outside this block).",
        quote="zero-rated supply means a supply included in Schedule VI.",
        def_links=["ITC-123-SUPPLY"],
    ),

    # =====================================================================
    # Part B: Commercial activity thresholds & apportionment (ss. 141, 141.01)
    # =====================================================================
    rule(
        "ITC-141-1", "141(1)", "141", "definition", "the Act",
        "For the purposes of Part IX, where substantially all of a person's (other than a financial institution) consumption or use of property or a service is in the course of the person's commercial activities, all of the consumption or use of that property or service by the person is deemed to be in the course of those commercial activities.",
        conditions=[
            "person is not a financial institution",
            "substantially all of the consumption or use of the property or service by the person is in the course of the person's commercial activities",
        ],
        overrides=[
            edge("deeming", "141(1)", "shall be deemed to be in the course of those activities", "Deems substantially all commercial use to be 100% commercial use for Part IX."),
        ],
        quote="where substantially all of the consumption or use of property or a service by a person, other than a financial institution, is in the course of the person’s commercial activities, all of the consumption or use of the property or service by the person shall be deemed to be in the course of those activities.",
        def_links=["ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-PERSON", "ITC-123-FI", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-141-2", "141(2)", "141", "definition", "the Act",
        "For the purposes of Part IX, where substantially all of the consumption or use for which a person (other than a financial institution) acquires, imports, or brings into a participating province property or a service is in the course of the person's commercial activities, all of that intended consumption or use is deemed to be in the course of those commercial activities.",
        conditions=[
            "person is not a financial institution",
            "substantially all of the intended consumption or use on acquisition, importation, or bringing into a participating province is in the course of commercial activities",
        ],
        overrides=[
            edge("deeming", "141(2)", "is deemed to be in the course of those activities", "Deems substantially all intended commercial use to be 100% commercial."),
        ],
        quote="where substantially all of the consumption or use for which a person, other than a financial institution, acquires or imports property or a service or brings it into a participating province is in the course of the person’s commercial activities, all of the consumption or use for which the person acquired or imported the property or service or brought it into the province, as the case may be, is deemed to be in the course of those activities.",
        def_links=["ITC-123-PERSON", "ITC-123-FI", "ITC-123-IMPORT", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-PARTICIPATING-PROV", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-141-3", "141(3)", "141", "definition", "the Act",
        "For the purposes of Part IX, where substantially all of a person's (other than a financial institution) consumption or use of property or a service is in the course of particular activities that are not commercial activities, all of that consumption or use is deemed to be in the course of those non-commercial activities.",
        conditions=[
            "person is not a financial institution",
            "substantially all of the consumption or use is in the course of particular non-commercial activities",
        ],
        overrides=[
            edge("deeming", "141(3)", "shall be deemed to be in the course of those particular activities", "Deems substantially all non-commercial use to be 100% non-commercial."),
        ],
        quote="where substantially all of the consumption or use of property or a service by a person, other than a financial institution, is in the course of particular activities of the person that are not commercial activities, all of the consumption or use of the property or service by the person shall be deemed to be in the course of those particular activities.",
        def_links=["ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-PERSON", "ITC-123-FI", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-141-4", "141(4)", "141", "definition", "the Act",
        "For the purposes of Part IX, where substantially all of the intended consumption or use for which a person (other than a financial institution) acquires, imports, or brings into a participating province property or a service is in the course of particular non-commercial activities, all of that intended consumption or use is deemed to be in the course of those non-commercial activities.",
        conditions=[
            "person is not a financial institution",
            "substantially all of the intended consumption or use on acquisition, importation, or bringing into a participating province is in the course of particular non-commercial activities",
        ],
        overrides=[
            edge("deeming", "141(4)", "is deemed to be in the course of those particular activities", "Deems substantially all intended non-commercial use to be 100% non-commercial."),
        ],
        quote="where substantially all of the consumption or use for which a person, other than a financial institution, acquires or imports property or a service or brings it into a participating province is in the course of particular activities of the person that are not commercial activities, all of the consumption or use for which the person acquired or imported the property or service or brought it into the province, as the case may be, is deemed to be in the course of those particular activities.",
        def_links=["ITC-123-PERSON", "ITC-123-FI", "ITC-123-IMPORT", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-PARTICIPATING-PROV", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-141-5", "141(5)", "141", "applicationGate", "the Act",
        "For subsections 141(1) to (4), where real property includes a residential complex and another part that is not part of the residential complex, (a) the residential complex and the other part are each deemed to be a separate property, and (b) subsections 141(1) to (4) apply to property or a service acquired, imported, or brought into a participating province in relation to the real property only to the extent it relates to the non-residential part.",
        conditions=[
            "real property includes a residential complex and another part that is not part of the residential complex",
        ],
        overrides=[
            edge("deeming", "separate real-property parts under s. 141", "shall each be deemed to be a separate property", "Splits mixed residential/commercial real property into two separate properties for s. 141."),
            edge("exception", "141(1)", "apply to the property or service only to the extent", "Restricts s. 141(1) to the non-residential portion."),
            edge("exception", "141(2)", "apply to the property or service only to the extent", "Restricts s. 141(2) to the non-residential portion."),
            edge("exception", "141(3)", "apply to the property or service only to the extent", "Restricts s. 141(3) to the non-residential portion."),
            edge("exception", "141(4)", "apply to the property or service only to the extent", "Restricts s. 141(4) to the non-residential portion."),
        ],
        quote="where real property includes a residential complex and another part that is not part of the residential complex, (a) the residential complex and the other part shall each be deemed to be a separate property; and",
        def_links=["ITC-123-REAL-PROPERTY", "ITC-123-PROPERTY", "ITC-123-RESIDENTIAL-COMPLEX", "ITC-123-SERVICE", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV"],
    ),
    rule(
        "ITC-141.01-1", "141.01(1)", "141.01", "definition", "the Act",
        "In section 141.01, “endeavour” of a person means (a) a business of the person, (b) an adventure or concern in the nature of trade of the person, or (c) the making of a supply by the person of real property of the person, including anything done in the course of or in connection with making the supply.",
        quote="endeavour of a person means (a) a business of the person; (b) an adventure or concern in the nature of trade of the person; or (c) the making of a supply by the person of real property of the person, including anything done by the person in the course of or in connection with the making of the supply.",
        def_links=["ITC-123-PERSON", "ITC-123-BUSINESS", "ITC-123-SUPPLY", "ITC-123-REAL-PROPERTY", "ITC-123-PROPERTY"],
    ),
    rule(
        "ITC-141.01-1.1", "141.01(1.1)", "141.01", "definition", "the Act",
        "In subsections 141.01(1.2), (2), and (3), “consideration” does not include nominal consideration.",
        quote="In subsections (1.2), (2) and (3), consideration does not include nominal consideration.",
        def_links=["ITC-123-CONSIDERATION"],
    ),
    rule(
        "ITC-141.01-1.2", "141.01(1.2)", "141.01", "definition", "the Act",
        "For section 141.01, where a registrant receives a non-consideration grant, subsidy, forgivable loan, or other form of assistance provided by (a) a government, municipality, or Indian Act s. 2 band, (b) a corporation controlled by (a) one of the main purposes of which is to provide such assistance, or (c) a trust, board, commission, or other body established by (a) or (b) one of the main purposes of which is to provide such assistance, and the assistance can reasonably be considered provided to fund an activity of the registrant involving making taxable supplies for no consideration, the amount is deemed to be consideration for those supplies.",
        conditions=[
            "registrant receives a non-consideration grant, subsidy, forgivable loan, or other assistance from a qualifying public/controlled body under (a)-(c)",
            "assistance can reasonably be considered provided to fund an activity involving making taxable supplies for no consideration",
        ],
        overrides=[
            edge("deeming", "assistance as consideration for s. 141.01", "deemed to be consideration for those supplies", "Deems qualifying public-purpose grants funding free taxable supplies to be consideration for s. 141.01."),
        ],
        quote="the assistance can reasonably be considered to be provided for the purpose of funding an activity of the registrant that involves the making of taxable supplies for no consideration, the amount is, for the purposes of this section, deemed to be consideration for those supplies.",
        def_links=["ITC-123-REGISTRANT", "ITC-123-AMOUNT", "ITC-123-CONSIDERATION", "ITC-141.01-1.1", "ITC-123-SUPPLY", "ITC-123-PERSON", "ITC-123-GOVERNMENT", "ITC-123-MUNICIPALITY", "ITC-123-TAXABLE-SUPPLY"],
    ),
    rule(
        "ITC-141.01-2", "141.01(2)", "141.01", "definition", "the Act",
        "For Part IX, where a person acquires, imports, or brings into a participating province property or a service for consumption or use in the course of an endeavour, the person is deemed to have acquired, imported, or brought it in (a) for consumption or use in commercial activities to the extent intended for making taxable supplies for consideration in that endeavour, and (b) otherwise than in commercial activities to the extent intended for (i) making supplies in that endeavour that are not taxable supplies for consideration, or (ii) a purpose other than making supplies in that endeavour.",
        conditions=[
            "person acquires, imports, or brings into a participating province property or a service for consumption or use in the course of an endeavour",
        ],
        overrides=[
            edge("deeming", "acquisition commercial-activity extent", "be deemed to have acquired or imported the property or service or brought it into the province", "Links acquisition-time commercial-activity extent directly to the purpose of making taxable supplies for consideration."),
        ],
        quote="Where a person acquires or imports property or a service or brings it into a participating province for consumption or use in the course of an endeavour of the person, the person shall, for the purposes of this Part, be deemed to have acquired or imported the property or service or brought it into the province, as the case may be,",
        def_links=["ITC-123-PERSON", "ITC-123-IMPORT", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-PARTICIPATING-PROV", "ITC-141.01-1", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-TAXABLE-SUPPLY", "ITC-123-CONSIDERATION", "ITC-141.01-1.1", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-141.01-3", "141.01(3)", "141.01", "definition", "the Act",
        "For Part IX, where a person consumes or uses property or a service in the course of an endeavour, that consumption or use is deemed to be (a) in the course of commercial activities to the extent for making taxable supplies for consideration in that endeavour, and (b) otherwise than in commercial activities to the extent for (i) making supplies in that endeavour that are not taxable supplies for consideration, or (ii) a purpose other than making supplies in that endeavour.",
        conditions=[
            "person consumes or uses property or a service in the course of an endeavour",
        ],
        overrides=[
            edge("deeming", "actual use commercial-activity extent", "shall, for the purposes of this Part, be deemed to be", "Links actual consumption/use commercial-activity extent to making taxable supplies for consideration."),
        ],
        quote="Where a person consumes or uses property or a service in the course of an endeavour of the person, that consumption or use shall, for the purposes of this Part, be deemed to be",
        def_links=["ITC-123-PERSON", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-141.01-1", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-TAXABLE-SUPPLY", "ITC-123-CONSIDERATION", "ITC-141.01-1.1", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-141.01-4", "141.01(4)", "141.01", "definition", "the Act",
        "Where a supplier makes a taxable supply for no or nominal consideration (“free supply”) in a particular endeavour and among its reasonable purposes (“specified purposes”) is facilitating, furthering, or promoting (i) acquisition/consumption/use of other property or services by any other person or (ii) an endeavour of any person, then (c) to the extent that the supplier acquired, imported, or brought in a particular property or service for the purpose of making the free supply or for consumption or use in the course of making the free supply, the supplier is deemed for s. 141.01(2) to have acquired, imported, or brought it in for use in the particular endeavour and for the specified purposes (not for making the free supply), and (d) to the extent that the supplier consumed or used a particular property or service for the purpose of making the free supply, the supplier is deemed for s. 141.01(3) to have consumed or used it for the specified purposes (not for making the free supply).",
        conditions=[
            "(a) supplier makes a taxable supply for no consideration or nominal consideration in a particular endeavour",
            "(b) reasonably among its purposes is facilitating, furthering, or promoting (i) acquisition/consumption/use of other property/services by any other person or (ii) an endeavour of any person",
            "(c) applies only to the extent the particular property/service was acquired, imported, or brought in to make the free supply or for consumption or use in the course of making the free supply; (d) applies only to the extent consumed or used to make the free supply",
        ],
        overrides=[
            edge("deeming", "free-supply input acquisition purpose under s. 141.01(2)", "deemed, for the purposes of subsection (2), to have acquired or imported", "Look-through deeming for promotional/free supplies under s. 141.01(2)."),
            edge("deeming", "free-supply input consumption purpose under s. 141.01(3)", "deemed, for the purposes of subsection (3), to have consumed or used", "Look-through deeming for promotional/free supplies under s. 141.01(3)."),
        ],
        quote="the supplier shall be deemed, for the purposes of subsection (2), to have acquired or imported the particular property or service or brought it into the province, as the case may be,",
        def_links=["ITC-123-SUPPLIER", "ITC-123-TAXABLE-SUPPLY", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-CONSIDERATION", "ITC-141.01-1", "ITC-123-PERSON", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV"],
    ),
    rule(
        "ITC-141.01-5", "141.01(5)", "141.01", "duty", "person",
        "Subject to section 141.02 (financial institution residual ITC allocation, outside this block), the methods used by a person in a fiscal year to determine (a) the extent of acquisition/importation/bringing in for making taxable supplies for consideration vs. other purposes and (b) the extent of consumption or use for those purposes must be fair and reasonable and used consistently by the person throughout the fiscal year.",
        conditions=[
            "subject to s. 141.02 (special allocation rules for financial institutions)",
            "methods must be fair and reasonable and used consistently throughout the fiscal year",
        ],
        overrides=[
            edge("subjectTo", "141.02", "Subject to section 141.02", "Financial institution allocation rules in s. 141.02 (outside this block) govern where applicable."),
        ],
        quote="Subject to section 141.02, the methods used by a person in a fiscal year to determine",
        def_links=["ITC-123-PERSON", "ITC-123-FISCAL-YEAR", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV", "ITC-123-TAXABLE-SUPPLY", "ITC-123-CONSIDERATION"],
    ),
    rule(
        "ITC-141.01-6", "141.01(6)", "141.01", "applicationGate", "the Act",
        "Where another Part IX provision (other than ss. 141.01(2)-(4)) deems facts/circumstances based in whole or in part on the extent of consumption, use, acquisition, importation, or bringing in for commercial or other activities, that extent is first determined under s. 141.01(2) or (3), and where it is so determined that the particular circumstance exists and all other circumstances necessary for the particular provision to apply exist, the deeming by the particular provision applies notwithstanding subsections 141.01(2) and (3).",
        conditions=[
            "(a) another Part IX provision (other than ss. 141.01(2)-(4)) deems circumstances or facts",
            "(b) that deeming depends in whole or in part on the extent of commercial or non-commercial use/acquisition",
            "the particular circumstance and all other circumstances necessary for the particular provision to apply exist",
        ],
        overrides=[
            edge("notwithstanding", "141.01(2)", "notwithstanding subsections (2) and (3)", "Once triggered via s. 141.01(2)/(3), the other deeming rule prevails over s. 141.01(2)."),
            edge("notwithstanding", "141.01(3)", "notwithstanding subsections (2) and (3)", "Once triggered via s. 141.01(2)/(3), the other deeming rule prevails over s. 141.01(3)."),
        ],
        quote="the deeming by the particular provision shall apply notwithstanding subsections (2) and (3).",
        def_links=["ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-141.01-7", "141.01(7)", "141.01", "applicationGate", "the Act",
        "Where a provision of Part IX deems consideration for a supply not to be consideration, a supply to be made for no consideration, or a supply not to have been made by a person, that deeming does not apply for the purposes of any of subsections 141.01(1) to (4).",
        overrides=[
            edge("exception", "141.01(1)", "shall not apply for the purposes of any of subsections (1) to (4)", "Neutralizes other Part IX no-consideration/no-supply deemings inside s. 141.01(1)-(4)."),
            edge("exception", "141.01(2)", "shall not apply for the purposes of any of subsections (1) to (4)", "Neutralizes other Part IX no-consideration/no-supply deemings inside s. 141.01(2)."),
            edge("exception", "141.01(3)", "shall not apply for the purposes of any of subsections (1) to (4)", "Neutralizes other Part IX no-consideration/no-supply deemings inside s. 141.01(3)."),
            edge("exception", "141.01(4)", "shall not apply for the purposes of any of subsections (1) to (4)", "Neutralizes other Part IX no-consideration/no-supply deemings inside s. 141.01(4)."),
        ],
        quote="Where a provision of this Part deems the consideration for a supply not to be consideration for the supply, a supply to be made for no consideration or a supply not to have been made by a person, that deeming shall not apply for the purposes of any of subsections (1) to (4).",
        def_links=["ITC-123-CONSIDERATION", "ITC-123-SUPPLY", "ITC-123-PERSON"],
    ),

    # =====================================================================
    # Part C: Subdivision b — General ITC Rule & Restrictions (ss. 169, 170)
    # =====================================================================
    rule(
        "ITC-169-1", "169(1)", "169", "permission", "registrant",
        "Subject to Part IX, where a person acquires, imports, or brings into a participating province property or a service and, during a reporting period in which the person is a registrant, tax in respect of the supply, importation, or bringing in becomes payable or is paid without having become payable, the person's input tax credit for the period is A × B, where A is that tax becoming payable or paid during the period and B is (a) for tax deemed paid under s. 202(4) on the last day of a taxation year, the percentage of total commercial-activity and business use that was in commercial activities during that year, (b) for property/service acquired/imported/brought in to improve capital property, the commercial-activity use percentage of the capital property immediately after it (or a portion) was last acquired or imported, and (c) in any other case, the commercial-activity extent (percentage) for which the property or service was acquired, imported, or brought in.",
        conditions=[
            "subject to Part IX (including restrictions in ss. 169(3)-(4), 170, 199, 201, 202, 225.1)",
            "person is a registrant during the reporting period in which tax becomes payable or is paid without having become payable",
            "B is determined under paragraph (a) (s. 202(4) deemed tax), (b) (capital property improvement), or (c) (general commercial-use extent)",
        ],
        overrides=[
            edge("subjectTo", "Part IX", "Subject to this Part", "General catch-all: s. 169(1) yields to all Part IX limitations (both encoded and unencoded)."),
            edge("subjectTo", "170(1)", "Subject to this Part", "General ITC entitlement yields to s. 170(1) specific disallowances."),
            edge("subjectTo", "170(2)", "Subject to this Part", "General ITC entitlement yields to s. 170(2) reasonableness restriction."),
            edge("subjectTo", "169(3)", "Subject to this Part", "General ITC entitlement yields to s. 169(3) SLFI provincial tax restriction."),
            edge("subjectTo", "169(4)", "Subject to this Part", "General ITC entitlement yields to s. 169(4) documentary evidence requirement."),
            edge("subjectTo", "199(2)", "Subject to this Part", "Capital personal property yields to s. 199(2) primary-use threshold."),
            edge("subjectTo", "201", "Subject to this Part", "Passenger vehicle ITC yields to s. 201 capital-cost ceiling."),
            edge("subjectTo", "202(2)", "Subject to this Part", "Individual/partnership passenger vehicle/aircraft ITC yields to s. 202(2)-(4)."),
            edge("subjectTo", "225.1(2)", "Subject to this Part", "Charity net-tax calculation under s. 225.1 restricts claimable ITCs."),
        ],
        quote="Subject to this Part, where a person acquires or imports property or a service or brings it into a participating province and, during a reporting period of the person during which the person is a registrant, tax in respect of the supply, importation or bringing in becomes payable by the person or is paid by the person without having become payable, the amount determined by the following formula is an input tax credit of the person in respect of the property or service for the period: A × B",
        formula=mul(var("taxPayableOrPaid"), var("commercialUsePct")),
        def_links=["ITC-123-PERSON", "ITC-123-IMPORT", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-PARTICIPATING-PROV", "ITC-123-REPORTING-PERIOD", "ITC-123-REGISTRANT", "ITC-123-TAX", "ITC-123-SUPPLY", "ITC-123-AMOUNT", "ITC-123-TAXATION-YEAR", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-BUSINESS", "ITC-123-CAPITAL-PROPERTY"],
    ),
    rule(
        "ITC-169-1.1A", "169(1.1)", "169", "definition", "the Act",
        "Where a person acquires, imports, or brings into a participating province property or a service partly for use in improving capital property and partly for another purpose, then for determining an input tax credit, under paragraph (a) and notwithstanding section 138 (incidental supplies, outside this block), the improvement part and the remaining part are each deemed to be a separate property or service that does not form part of the other.",
        conditions=[
            "property or service acquired, imported, or brought into a participating province partly to improve capital property and partly for another purpose",
        ],
        overrides=[
            edge("notwithstanding", "138", "notwithstanding section 138", "Prevails over incidental-supply aggregation in s. 138 (outside this block)."),
            edge("deeming", "169(1.1)", "are each deemed to be a separate property or service", "Splits mixed improvement/other acquisition into two separate properties or services."),
        ],
        quote="notwithstanding section 138, that part of the property or service that is for use in improving the capital property and the remaining part of the property or service are each deemed to be a separate property or service that does not form part of the other;",
        def_links=["ITC-123-PERSON", "ITC-123-IMPORT", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-PARTICIPATING-PROV", "ITC-123-CAPITAL-PROPERTY"],
    ),
    rule(
        "ITC-169-1.1B", "169(1.1)", "169", "definition", "the Act",
        "Under paragraph 169(1.1)(b), for a mixed acquisition partly to improve capital property and partly for another purpose, the tax payable in respect of the improvement part is deemed equal to A × B, where A is the total tax payable on the supply, importation, or bringing in (determined without reference to s. 169) and B is the percentage of total consideration (or value of imported/brought-in goods) that is or would be, if the person were a taxpayer under the Income Tax Act, included in determining the capital property's adjusted cost base under that Act.",
        conditions=[
            "property or service acquired, imported, or brought into a participating province partly to improve capital property and partly for another purpose",
            "B = ACB-inclusion percentage under the Income Tax Act (if the person were a taxpayer under that Act)",
        ],
        overrides=[
            edge("deeming", "improvement-part tax payable under s. 169(1.1)(b)", "is deemed to be equal to the amount determined by the formula A × B", "Deems the tax attributable to the capital-improvement part."),
        ],
        quote="the tax payable in respect of the supply, importation or bringing in, as the case may be, of that part of the property or service that is for use in improving the capital property is deemed to be equal to the amount determined by the formula A × B",
        formula=mul(var("totalTaxPayable"), var("acbInclusionPct")),
        def_links=["ITC-123-TAX", "ITC-123-SUPPLY", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-CAPITAL-PROPERTY", "ITC-123-AMOUNT", "ITC-123-PERSON", "ITC-123-CONSIDERATION", "ITC-123-GOODS"],
    ),
    rule(
        "ITC-169-1.1C", "169(1.1)", "169", "definition", "the Act",
        "Under paragraph 169(1.1)(c), for a mixed acquisition partly to improve capital property and partly for another purpose, the tax payable in respect of the non-improvement part is deemed equal to the difference between the total tax payable and the amount determined under paragraph 169(1.1)(b) (i.e., totalTaxPayable - totalTaxPayable × acbInclusionPct).",
        conditions=[
            "property or service acquired, imported, or brought into a participating province partly to improve capital property and partly for another purpose",
        ],
        overrides=[
            edge("deeming", "non-improvement-part tax payable under s. 169(1.1)(c)", "is deemed to be equal to the difference between the total tax payable and the amount determined under paragraph (b)", "Deems the residual tax attributable to the non-improvement part."),
        ],
        quote="the tax payable in respect of that part of the property or service that is not for use in improving the capital property is deemed to be equal to the difference between the total tax payable and the amount determined under paragraph (b).",
        formula=sub(var("totalTaxPayable"), mul(var("totalTaxPayable"), var("acbInclusionPct"))),
        def_links=["ITC-123-TAX", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-CAPITAL-PROPERTY", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-169-2", "169(2)", "169", "permission", "registrant",
        "Subject to Part IX, where a registrant imports goods of an unregistered non-resident person (not registered under Subdivision D of Division V) for the purpose of making a taxable supply to that non-resident of a commercial service in respect of the goods, and tax on the importation becomes payable or is paid without having become payable during a reporting period, the registrant's input tax credit for the goods for that period equals 100% of that importation tax.",
        conditions=[
            "subject to Part IX",
            "registrant imports goods of a non-resident person who is not registered under Subdivision D of Division V",
            "imported for the purpose of making a taxable supply to that non-resident of a commercial service in respect of the goods",
            "tax in respect of the importation becomes payable or is paid without having become payable during the reporting period",
        ],
        overrides=[
            edge("subjectTo", "Part IX", "Subject to this Part", "General catch-all: s. 169(2) yields to all Part IX limitations."),
            edge("subjectTo", "169(4)", "Subject to this Part", "Requires documentary evidence under s. 169(4)."),
            edge("subjectTo", "170(1)", "Subject to this Part", "Subject to s. 170(1) specific restrictions."),
            edge("subjectTo", "170(2)", "Subject to this Part", "Subject to reasonableness restriction under s. 170(2)."),
        ],
        quote="Subject to this Part, where a registrant imports goods of a non-resident person who is not registered under Subdivision D of Division V for the purpose of making a taxable supply to the non-resident person of a commercial service in respect of the goods",
        formula=var("importationTax"),
        def_links=["ITC-123-REGISTRANT", "ITC-123-IMPORT", "ITC-123-GOODS", "ITC-123-NON-RESIDENT", "ITC-123-PERSON", "ITC-123-TAXABLE-SUPPLY", "ITC-123-COMMERCIAL-SERVICE", "ITC-123-REPORTING-PERIOD", "ITC-123-TAX", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-169-3", "169(3)", "169", "prohibition", "selected listed financial institution",
        "No amount may be included in determining an input tax credit of a person in respect of provincial-component tax becoming payable under s. 165(2) or s. 212.1 while the person is a selected listed financial institution, unless (a) the ITC is in respect of (i) tax deemed paid under s. 171(1), 171.1(2), 206(2)/(3), or 208(2)/(3), or (ii) a prescribed tax for para. (a) of F in s. 225.2(2), (b) the person is permitted to claim the ITC under s. 193(1) or (2) (sale of real property, outside this block), or (c) the amount is a prescribed amount.",
        conditions=[
            "tax becomes payable under s. 165(2) or s. 212.1 while the person is a selected listed financial institution",
            "exceptions: (a)(i) tax deemed paid under ss. 171(1), 171.1(2), 206(2)/(3), 208(2)/(3); (a)(ii) tax prescribed for s. 225.2(2) F(a); (b) ITC permitted under s. 193(1)/(2); or (c) prescribed amount",
        ],
        overrides=[
            edge("exception", "169(1)", "No amount shall be included in determining an input tax credit of a person in respect of tax that becomes payable by the person under subsection 165(2) or section 212.1 while the person is a selected listed financial institution", "Bars SLFIs from claiming direct ITCs on provincial HST under s. 169(1) (recovered via s. 225.2 SAM instead)."),
        ],
        quote="No amount shall be included in determining an input tax credit of a person in respect of tax that becomes payable by the person under subsection 165(2) or section 212.1 while the person is a selected listed financial institution unless",
        def_links=["ITC-123-AMOUNT", "ITC-123-PERSON", "ITC-123-TAX", "ITC-123-SLFI", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-169-4", "169(4)", "169", "prohibition", "registrant",
        "A registrant may not claim an input tax credit for a reporting period unless, before filing the return in which the credit is claimed, (a) the registrant has obtained sufficient evidence in such form containing such information (including prescribed information) as will enable the ITC amount to be determined, and (b) where the credit is for a supply in respect of which the registrant is required to self-assess/report tax payable in a Part IX return, the registrant has so reported the tax.",
        conditions=[
            "(a) obtained sufficient evidence containing required and prescribed information before filing the return",
            "(b) if required to report tax payable on the supply in a Part IX return (e.g., s. 228(4) real property), has so reported the tax",
        ],
        overrides=[
            edge("exception", "169(1)", "A registrant may not claim an input tax credit for a reporting period unless", "Documentary and self-assessment reporting bar on claiming s. 169(1) ITCs."),
        ],
        quote="A registrant may not claim an input tax credit for a reporting period unless, before filing the return in which the credit is claimed,",
        def_links=["ITC-123-REGISTRANT", "ITC-123-REPORTING-PERIOD", "ITC-123-AMOUNT", "ITC-123-PRESCRIBED", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-SUPPLY", "ITC-123-TAX", "ITC-123-MINISTER"],
    ),
    rule(
        "ITC-169-5", "169(5)", "169", "power", "Minister",
        "Where satisfied that sufficient records are or will be available to establish particulars of a supply or importation (or specified class) and the tax paid or payable under Part IX, the Minister may (a) exempt a specified registrant, class of registrants, or registrants generally from any s. 169(4) requirements in respect of that supply/importation or class, and (b) specify terms and conditions of the exemption.",
        conditions=[
            "Minister is satisfied sufficient records are or will be available to establish the particulars and tax paid or payable",
        ],
        overrides=[
            edge("exception", "169(4)", "exempt a specified registrant, a specified class of registrants or registrants generally from any of the requirements of subsection (4)", "Ministerial waiver power over s. 169(4) documentary requirements."),
        ],
        quote="Where the Minister is satisfied that there are or will be sufficient records available to establish the particulars of any supply or importation or of any supply or importation of a specified class and the tax in respect of the supply or importation paid or payable under this Part, the Minister may",
        def_links=["ITC-123-MINISTER", "ITC-123-RECORD", "ITC-123-SUPPLY", "ITC-123-TAX", "ITC-123-REGISTRANT"],
    ),
    rule(
        "ITC-170-1A", "170(1)", "170", "prohibition", "registrant",
        "Under paragraph 170(1)(a), in determining a registrant's input tax credit, no amount may be included for tax payable on a supply of a membership (or right to acquire a membership) in a club whose main purpose is providing dining, recreational, or sporting facilities, except where the registrant acquires the membership or right exclusively for supply in the ordinary course of a business of supplying such memberships or rights.",
        conditions=[
            "membership or right to acquire a membership in a club whose main purpose is dining, recreational, or sporting facilities",
            "exception: acquired exclusively for supply in the ordinary course of a business of supplying such memberships or rights",
        ],
        overrides=[
            edge("exception", "169(1)", "In determining an input tax credit of a registrant, no amount shall be included in respect of the tax payable by the registrant in respect of (a) a supply of a membership", "Disallows ITCs on dining/recreational/sporting club memberships."),
        ],
        quote="In determining an input tax credit of a registrant, no amount shall be included in respect of the tax payable by the registrant in respect of (a) a supply of a membership, or a right to acquire a membership, in a club the main purpose of which is to provide dining, recreational or sporting facilities,",
        def_links=["ITC-123-REGISTRANT", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-SUPPLY", "ITC-123-MEMBERSHIP", "ITC-123-EXCLUSIVE", "ITC-123-BUSINESS"],
    ),
    rule(
        "ITC-170-1A1", "170(1)", "170", "prohibition", "registrant",
        "Under paragraph 170(1)(a.1), no amount may be included in a registrant's input tax credit for tax on property or a service acquired, imported, or brought into a participating province for consumption or use by the registrant (or, for a partnership, an individual partner) in relation to a work space in a self-contained domestic establishment where that person resides, unless the work space (i) is the registrant's principal place of business, or (ii) is used exclusively to earn income from a business and used regularly and continuously to meet clients, customers, or patients.",
        conditions=[
            "property or service acquired, imported, or brought into a participating province for consumption/use in a work space of a self-contained domestic establishment where the registrant or partner resides",
            "disallowed unless (i) principal place of business, OR (ii) used exclusively to earn business income AND used on a regular and continuous basis for meeting clients, customers, or patients",
        ],
        overrides=[
            edge("exception", "169(1)", "In determining an input tax credit of a registrant, no amount shall be included", "Disallows home-office ITCs unless principal place of business or exclusive regular client-meeting space."),
        ],
        quote="(a.1) a supply, importation or bringing into a participating province of property or a service that is acquired, imported or brought in by the registrant for consumption or use by the registrant (or, where the registrant is a partnership, an individual who is a member of the partnership) in relation to any part (in this paragraph referred to as the “work space”) of a self-contained domestic establishment",
        def_links=["ITC-123-REGISTRANT", "ITC-123-SUPPLY", "ITC-123-PARTICIPATING-PROV", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-IMPORT", "ITC-123-INDIVIDUAL", "ITC-123-SCDE", "ITC-123-BUSINESS", "ITC-123-EXCLUSIVE"],
    ),
    rule(
        "ITC-170-1B", "170(1)", "170", "prohibition", "registrant",
        "Under paragraph 170(1)(b), no amount may be included in a registrant's input tax credit for tax on property or a service acquired, imported, or brought into a participating province in or before a reporting period exclusively for the personal consumption, use, or enjoyment (“benefit”) in that period of a past, present, or prospective officer or employee (or related individual), except where (i) the registrant makes a taxable supply of it to that individual for FMV consideration becoming due in that period, or (ii) if nothing were payable by the individual, no amount would be included under s. 6 of the Income Tax Act in computing the individual's income.",
        conditions=[
            "acquired, imported, or brought in exclusively for the personal consumption, use, or enjoyment of a past/present/prospective officer or employee or related individual",
            "exceptions: (i) FMV taxable supply with consideration due in that period, or (ii) non-taxable benefit under s. 6 of the Income Tax Act even if no amount were payable",
        ],
        overrides=[
            edge("exception", "169(1)", "In determining an input tax credit of a registrant, no amount shall be included", "Disallows ITCs on exclusive personal-benefit inputs for officers/employees unless FMV-billed or non-taxable under ITA s. 6."),
        ],
        quote="(b) a supply, importation or bringing into a participating province of property or a service that is acquired, imported or brought in by the registrant at any time in or before a reporting period of the registrant exclusively for the personal consumption, use or enjoyment",
        def_links=["ITC-123-REGISTRANT", "ITC-123-SUPPLY", "ITC-123-PARTICIPATING-PROV", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-IMPORT", "ITC-123-REPORTING-PERIOD", "ITC-123-EXCLUSIVE", "ITC-123-INDIVIDUAL", "ITC-123-OFFICER", "ITC-123-EMPLOYEE", "ITC-123-TAXABLE-SUPPLY", "ITC-123-CONSIDERATION", "ITC-123-FMV", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-170-1C", "170(1)", "170", "prohibition", "registrant",
        "Under paragraph 170(1)(c), no amount may be included in a registrant's input tax credit for tax on a supply of property by way of lease, licence, or similar arrangement made in or before a reporting period primarily for the personal consumption, use, or enjoyment in that period of (i) an individual registrant or related individual, (ii) a partnership member or employee/officer/shareholder/related individual of a member, (iii) a corporate shareholder or related individual, or (iv) a trust beneficiary or related individual, except where the registrant makes a taxable supply of the property in that period to such individual for FMV consideration becoming due in that period.",
        conditions=[
            "supply of property by lease, licence, or similar arrangement primarily for personal consumption, use, or enjoyment of specified insiders/related individuals under (i)-(iv)",
            "exception: registrant makes a taxable supply of the property in that period to such individual for FMV consideration becoming due in that period",
        ],
        overrides=[
            edge("exception", "169(1)", "In determining an input tax credit of a registrant, no amount shall be included", "Disallows ITCs on leased/licensed property primarily for personal enjoyment of owners/insiders unless FMV-billed."),
        ],
        quote="(c) a supply made in or before a reporting period of the registrant of property, by way of lease, licence or similar arrangement, primarily for the personal consumption, use or enjoyment in that period of",
        def_links=["ITC-123-REGISTRANT", "ITC-123-SUPPLY", "ITC-123-REPORTING-PERIOD", "ITC-123-PROPERTY", "ITC-123-INDIVIDUAL", "ITC-123-EMPLOYEE", "ITC-123-OFFICER", "ITC-123-TAXABLE-SUPPLY", "ITC-123-CONSIDERATION", "ITC-123-FMV"],
    ),
    rule(
        "ITC-170-2", "170(2)", "170", "prohibition", "registrant",
        "In determining a registrant's input tax credit, no amount may be included for tax payable on property or a service acquired, imported, or brought into a participating province except to the extent that (a) consumption or use of property or services of such quality, nature, or cost is reasonable in the circumstances having regard to the registrant's commercial activities, and (b) the amount is calculated on consideration or a value of the property that is reasonable in the circumstances.",
        conditions=[
            "(a) consumption or use of property or services of such quality, nature, or cost is reasonable given the registrant's commercial activities",
            "(b) calculated on reasonable consideration or reasonable property value",
        ],
        overrides=[
            edge("exception", "169(1)", "In determining an input tax credit of a registrant, no amount shall be included in respect of the tax payable by the registrant", "General reasonableness ceiling on all ITCs."),
        ],
        quote="In determining an input tax credit of a registrant, no amount shall be included in respect of the tax payable by the registrant in respect of property or a service acquired, imported or brought into a participating province by the registrant, except to the extent that",
        def_links=["ITC-123-REGISTRANT", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-CONSIDERATION"],
    ),

    # =====================================================================
    # Part D: Subdivision c — Special Cases (ss. 171-180.01)
    # =====================================================================
    rule(
        "ITC-171-1", "171(1)", "171", "definition", "the Act",
        "Where a person who was immediately beforehand a small supplier becomes a registrant at any time, for determining an input tax credit, the person is deemed (a) to have received at that time a supply by way of sale of each property held immediately before that time for consumption, use, or supply in commercial activities, and (b) to have paid at that time tax equal to the property's basic tax content at that time.",
        conditions=[
            "person becomes a registrant and immediately before that time was a small supplier",
            "property held immediately before that time for consumption, use, or supply in commercial activities",
            "disapplied where s. 171.1 applies (s. 171(5))",
        ],
        overrides=[
            edge("deeming", "opening-property deemed acquisition on becoming registrant", "the person shall be deemed (a) to have received, at that time, a supply by way of sale", "Deems receipt of supply by sale of held commercial-activity property."),
            edge("deeming", "opening-property deemed tax paid equal to basic tax content", "(b) to have paid, at that time, tax in respect of the supply equal to the basic tax content of the property at that time.", "Deems tax paid equal to basic tax content."),
        ],
        quote="Where at any time a person becomes a registrant and immediately before that time the person was a small supplier, for the purpose of determining an input tax credit of the person, the person shall be deemed",
        def_links=["ITC-123-PERSON", "ITC-123-REGISTRANT", "ITC-123-SMALL-SUPPLIER", "ITC-123-SUPPLY", "ITC-123-SALE", "ITC-123-PROPERTY", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-TAX", "ITC-123-BTC-A"],
    ),
    rule(
        "ITC-171-2A", "171(2)", "171", "permission", "registrant",
        "Subject to Division II, under paragraph 171(2)(a), where a person becomes a registrant at any time, in determining ITCs for the first reporting period ending after that time, the person may include pre-registration tax payable for services to be supplied after that time in commercial activities or calculated on rent, royalty, or similar consideration attributable to a post-registration period for property used in commercial activities.",
        conditions=[
            "subject to Division II",
            "tax became payable before becoming a registrant",
            "relates to services to be supplied after becoming a registrant in commercial activities, or rent/royalty/similar payment attributable to a post-registration commercial-use period",
            "disapplied where s. 171.1 applies (s. 171(5))",
        ],
        overrides=[
            edge("subjectTo", "Division II", "Subject to this Division", "General catch-all: yields to all Division II ITC limitations."),
            edge("subjectTo", "169(4)", "Subject to this Division", "Subject to documentary evidence requirements under s. 169(4)."),
            edge("subjectTo", "170(1)", "Subject to this Division", "Subject to Division II s. 170(1) restrictions."),
            edge("subjectTo", "170(2)", "Subject to this Division", "Subject to Division II s. 170(2) reasonableness limit."),
            edge("subjectTo", "171(5)", "Subject to this Division", "Disapplied when s. 171.1 taxi-business rules apply."),
        ],
        quote="Subject to this Division, where at any time a person becomes a registrant, in determining the input tax credits of the person for the first reporting period of the person ending after that time, (a) there may be included the total of any tax that became payable by the person before that time,",
        def_links=["ITC-123-PERSON", "ITC-123-REGISTRANT", "ITC-123-REPORTING-PERIOD", "ITC-123-TAX", "ITC-123-SERVICE", "ITC-123-SUPPLY", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-CONSIDERATION", "ITC-123-PROPERTY"],
    ),
    rule(
        "ITC-171-2B", "171(2)", "171", "prohibition", "registrant",
        "Subject to Division II, under paragraph 171(2)(b), where a person becomes a registrant at any time, in determining ITCs for the first reporting period ending after that time, the person must not include tax becoming payable after that time to the extent it is payable for services supplied before that time or calculated on rent, royalty, or similar consideration attributable to a pre-registration period.",
        conditions=[
            "subject to Division II; person becomes a registrant",
            "tax becomes payable after becoming a registrant",
            "attributable to services supplied before registration or rent/royalty/similar period before registration",
            "disapplied where s. 171.1 applies (s. 171(5))",
        ],
        overrides=[
            edge("subjectTo", "Division II", "Subject to this Division", "General catch-all for shared s. 171(2) chapeau."),
            edge("subjectTo", "171(5)", "Subject to this Division", "Disapplied when s. 171.1 taxi-business rules apply."),
            edge("exception", "169(1)", "there shall not be included any tax that becomes payable by the person after that time", "Bars ITCs for post-registration tax billed for pre-registration services or rental periods."),
        ],
        quote="(b) there shall not be included any tax that becomes payable by the person after that time, to the extent that the tax is payable in respect of services supplied to the person before that time or is calculated on the value of consideration that is a rent, royalty or similar payment attributable to a period before that time.",
        def_links=["ITC-123-TAX", "ITC-123-PERSON", "ITC-123-REGISTRANT", "ITC-123-REPORTING-PERIOD", "ITC-123-SERVICE", "ITC-123-SUPPLY", "ITC-123-CONSIDERATION"],
    ),
    rule(
        "ITC-171-3", "171(3)", "171", "definition", "the Act",
        "For Part IX, where a person ceases to be a registrant at any time, (a) for each non-capital property held immediately beforehand for commercial activities, the person is deemed (i) to have made a supply immediately beforehand and collected tax calculated on FMV at that time, and (ii) to have received a supply by sale at that time and paid equal tax; and (b) for capital property used immediately beforehand in commercial activities, the person is deemed to have ceased using it in commercial activities immediately before that time.",
        conditions=[
            "person ceases at any time to be a registrant",
            "(a) non-capital property held immediately beforehand for consumption, use, or supply in commercial activities; (b) capital property used immediately beforehand in commercial activities",
            "disapplied where s. 171.1 or prior ss. 178.3(1)/178.4(1)/178.5(1)-(2) applies (s. 171(5))",
        ],
        overrides=[
            edge("deeming", "deregistration deemed supply and tax collected on non-capital property", "the person shall be deemed (i) to have made, immediately before that time, a supply of each property", "Deems FMV supply and tax collection on non-capital commercial property."),
            edge("deeming", "deregistration deemed reacquisition and tax paid on non-capital property", "(ii) to have received, at that time, a supply of the property by way of sale and to have paid, at that time, tax in respect of the supply equal to the amount determined under subparagraph (i);", "Deems reacquisition and equal tax paid at deregistration."),
            edge("deeming", "deregistration deemed cessation of capital-property commercial use", "the person shall be deemed to have, immediately before that time, ceased using the property in commercial activities.", "Deems cessation of commercial use of capital property immediately before deregistration."),
        ],
        quote="For the purposes of this Part, where a person ceases at any time to be a registrant, (a) the person shall be deemed (i) to have made, immediately before that time, a supply of each property of the person (other than capital property)",
        def_links=["ITC-123-PERSON", "ITC-123-REGISTRANT", "ITC-123-SUPPLY", "ITC-123-PROPERTY", "ITC-123-CAPITAL-PROPERTY", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-TAX", "ITC-123-FMV", "ITC-123-SALE", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-171-4A", "171(4)", "171", "permission", "registrant",
        "Under paragraph 171(4)(a), where a person engaging in commercial activities ceases to be a registrant, in determining ITCs for the last reporting period beginning before cessation, the person may include tax becoming payable after cessation to the extent payable for services supplied before cessation for commercial activities or on rent/royalty/similar payments attributable to a pre-cessation commercial-use period.",
        conditions=[
            "person engaging in commercial activities ceases to be a registrant",
            "tax becomes payable after cessation for pre-cessation commercial services or pre-cessation commercial rental/royalty periods",
            "disapplied where s. 171.1 applies (s. 171(5))",
        ],
        quote="Where a person who engages in commercial activities ceases at any time to be a registrant, (a) in determining the input tax credits of the person for the last reporting period of the person beginning before that time, there may be included the total of any tax that becomes payable by the person after that time,",
        def_links=["ITC-123-PERSON", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-REGISTRANT", "ITC-123-REPORTING-PERIOD", "ITC-123-TAX", "ITC-123-SERVICE", "ITC-123-SUPPLY", "ITC-123-CONSIDERATION", "ITC-123-PROPERTY"],
    ),
    rule(
        "ITC-171-4B", "171(4)", "171", "duty", "registrant",
        "Under paragraph 171(4)(b), where a person engaging in commercial activities ceases to be a registrant, in determining net tax for the last reporting period beginning before cessation (EN/FR note: FR reads « commençant avec ce moment », an apparent typo against FR para. (a) « avant ce moment »; shared meaning is 'beginning before'), the person must add to total A in s. 225(1) any ITC previously claimed to the extent it relates to services to be supplied after cessation or rent/royalty/similar payments attributable to a post-cessation period.",
        conditions=[
            "person engaging in commercial activities ceases to be a registrant",
            "prior ITC relates to post-cessation services or post-cessation rental/royalty periods",
            "disapplied where s. 171.1 applies (s. 171(5))",
            "EN/FR note: EN 'beginning before that time' vs. FR 'commençant avec ce moment' (FR para. (a) says 'avant')",
        ],
        quote="(b) in determining the net tax of the person for the last reporting period of the person beginning before that time, there shall be added to the total for A in the formula set out in subsection 225(1) any input tax credit claimed by the person before that time,",
        def_links=["ITC-123-PERSON", "ITC-123-REGISTRANT", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-REPORTING-PERIOD", "ITC-123-SERVICE", "ITC-123-SUPPLY", "ITC-123-CONSIDERATION"],
    ),
    rule(
        "ITC-171-5", "171(5)", "171", "applicationGate", "the Act",
        "Subsections 171(1) to (4) do not apply where section 171.1 (taxi business small supplier) applies, and subsection 171(3) does not apply to property held immediately before ceasing to be a registrant where subsection 178.3(1), 178.4(1), or 178.5(1) or (2) (direct sellers, outside this block) applied to that property at an earlier time (EN/FR divergence: EN 'applied to that property' vs. FR « se sont déjà appliqués à la personne »; narrower property-specific EN text carried).",
        conditions=[
            "limb 1: section 171.1 applies -> disapplies ss. 171(1)-(4)",
            "limb 2: s. 178.3(1), 178.4(1), or 178.5(1)/(2) applied earlier to property held immediately before ceasing to be a registrant -> disapplies s. 171(3) for that property",
            "EN/FR divergence: EN 'applied to that property' vs. FR 'se sont déjà appliqués à la personne'",
        ],
        overrides=[
            edge("exception", "171(1)", "Subsections (1) to (4) do not apply where section 171.1 applies", "Yields to s. 171.1 for taxi-business small suppliers."),
            edge("exception", "171(2)", "Subsections (1) to (4) do not apply where section 171.1 applies", "Yields to s. 171.1 for taxi-business small suppliers."),
            edge("exception", "171(3)", "Subsections (1) to (4) do not apply where section 171.1 applies", "Yields to s. 171.1 for taxi-business small suppliers."),
            edge("exception", "171(4)", "Subsections (1) to (4) do not apply where section 171.1 applies", "Yields to s. 171.1 for taxi-business small suppliers."),
            edge("exception", "171(3)", "subsection (3) does not apply to property held by a person immediately before the person ceases to be a registrant", "Disapplies s. 171(3) where direct-seller ss. 178.3(1), 178.4(1), or 178.5(1)-(2) previously applied to the property."),
        ],
        quote="Subsections (1) to (4) do not apply where section 171.1 applies and subsection (3) does not apply to property held by a person immediately before the person ceases to be a registrant where subsection 178.3(1), 178.4(1) or 178.5(1) or (2) applied to that property at an earlier time.",
        def_links=["ITC-123-PROPERTY", "ITC-123-PERSON", "ITC-123-REGISTRANT"],
    ),
    rule(
        "ITC-171.1-1", "171.1(1)", "171.1", "definition", "the Act",
        "Where a small supplier is engaged in a taxi business and other commercial activities in Canada (other than sale of real property) and registration does not apply to those other activities, (a) the person is deemed for Part IX not to be a registrant except in respect of the taxi business and anything done in connection with it, and (b) for s. 169 and Subdivision D, those other activities are deemed not to be commercial activities at that time.",
        conditions=[
            "person is a small supplier engaged in a taxi business and other commercial activities in Canada (other than sale of real property)",
            "registration under Part IX does not apply to those other activities",
        ],
        overrides=[
            edge("deeming", "taxi-business-only registrant status", "deemed, for the purposes of this Part, not to be a registrant at that time except in respect of that business", "Quarantines small-supplier taxi registration to the taxi business alone."),
            edge("deeming", "non-taxi activities excluded from commercial activities", "for the purposes of section 169 and Subdivision D, those other activities shall be deemed not to be commercial activities", "Excludes non-taxi small-supplier activities from ITC entitlement under s. 169."),
        ],
        quote="Where at any time a person who is a small supplier is engaged in a taxi business and other commercial activities in Canada, other than the supply by way of sale of real property, and the registration of the person under this Part does not apply to those other activities,",
        def_links=["ITC-123-PERSON", "ITC-123-SMALL-SUPPLIER", "ITC-123-TAXI-BUSINESS", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-SUPPLY", "ITC-123-SALE", "ITC-123-REAL-PROPERTY", "ITC-123-REGISTRANT", "ITC-123-BUSINESS"],
    ),
    rule(
        "ITC-171.1-2A", "171.1(2)", "171.1", "definition", "the Act",
        "Under paragraph 171.1(2)(a), where a person engaged in a taxi business and other commercial activities in Canada (other than sale of real property) has registration begin to apply to those other activities, for determining an ITC, the person is deemed to have received at that time a supply by sale of each non-capital property held immediately beforehand for those other activities and to have paid tax equal to its basic tax content at that time.",
        conditions=[
            "person engaged in taxi business and other commercial activities (excluding real property sale)",
            "registration begins to apply to those other activities",
            "property is non-capital property held immediately beforehand for those other activities",
        ],
        overrides=[
            edge("deeming", "taxi-operator opening non-capital property acquisition", "deemed to have received, at that time, a supply by way of sale of each property of the person, other than capital property", "Deems supply by sale of held non-capital property."),
            edge("deeming", "taxi-operator opening non-capital property basic-tax-content tax paid", "and to have paid, at that time, tax in respect of the supply equal to the basic tax content of the property at that time;", "Deems tax paid equal to basic tax content."),
        ],
        quote="the person is deemed to have received, at that time, a supply by way of sale of each property of the person, other than capital property, that was held immediately before that time for consumption, use or supply in the course of those other activities and to have paid, at that time, tax in respect of the supply equal to the basic tax content of the property at that time;",
        def_links=["ITC-123-PERSON", "ITC-123-TAXI-BUSINESS", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-SUPPLY", "ITC-123-SALE", "ITC-123-REAL-PROPERTY", "ITC-123-PROPERTY", "ITC-123-CAPITAL-PROPERTY", "ITC-123-TAX", "ITC-123-BTC-A"],
    ),
    rule(
        "ITC-171.1-2B", "171.1(2)", "171.1", "permission", "registrant",
        "Under paragraph 171.1(2)(b), when a taxi operator's registration begins to apply to other commercial activities, in determining ITCs for the reporting period that includes that time, the person may include tax payable beforehand to the extent calculated on consideration reasonably attributable to (i) a service to be rendered afterwards for those other activities, or (ii) rent/royalty/similar payment for a subsequent period of use in those other activities.",
        conditions=[
            "person engaged in a taxi business and other commercial activities (other than sale of real property) whose registration begins to apply to those other activities",
            "pre-expansion tax attributable to post-expansion services or rental/royalty periods in those other activities",
        ],
        quote="(b) for the purpose of determining the input tax credits of the person for the reporting period that includes that time, there may be included the total of any tax that became payable by the person before that time,",
        def_links=["ITC-123-PERSON", "ITC-123-TAXI-BUSINESS", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-REPORTING-PERIOD", "ITC-123-TAX", "ITC-123-CONSIDERATION", "ITC-123-SERVICE", "ITC-123-PROPERTY", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-171.1-3A", "171.1(3)", "171.1", "definition", "the Act",
        "Under paragraph 171.1(3)(a), where a taxi operator's registration ceases to apply to other commercial activities, the person is deemed for Part IX (i) to have supplied immediately beforehand each non-capital property held for those other activities and collected tax on its FMV, and (ii) to have received a supply by sale at that time and paid equal tax.",
        conditions=[
            "person engaged in a taxi business and other commercial activities (other than sale of real property) whose registration ceases to apply to those other activities",
            "non-capital property held immediately beforehand for those other activities",
        ],
        overrides=[
            edge("deeming", "taxi-operator cessation deemed supply and tax collected", "the person shall be deemed (i) to have made, immediately before that time, a supply of each property of the person, other than capital property", "Deems FMV supply and tax collection on non-capital property."),
            edge("deeming", "taxi-operator cessation deemed reacquisition and tax paid", "(ii) to have received, at that time, a supply of the property by way of sale and to have paid, at that time, tax in respect of the supply equal to the amount determined under subparagraph (i);", "Deems reacquisition and equal tax paid."),
        ],
        quote="(a) for the purposes of this Part, the person shall be deemed (i) to have made, immediately before that time, a supply of each property of the person, other than capital property, that was held immediately before that time for consumption, use or supply in the course of those other activities,",
        def_links=["ITC-123-PERSON", "ITC-123-TAXI-BUSINESS", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-SUPPLY", "ITC-123-PROPERTY", "ITC-123-CAPITAL-PROPERTY", "ITC-123-TAX", "ITC-123-FMV", "ITC-123-SALE", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-171.1-3B", "171.1(3)", "171.1", "permission", "registrant",
        "Under paragraph 171.1(3)(b), when a taxi operator's registration ceases to apply to other commercial activities, in determining ITCs for the reporting period that includes that time, the person may include tax becoming payable afterwards to the extent attributable to (i) services rendered beforehand for those other activities or (ii) rent/royalty/similar payment for a prior period of use in those other activities.",
        conditions=[
            "person engaged in a taxi business and other commercial activities (other than sale of real property) whose registration ceases to apply to those other activities",
            "post-cessation tax attributable to (i) services rendered before cessation for those other activities or (ii) rent/royalty/similar payment for a pre-cessation period of use in those other activities",
        ],
        quote="(b) in determining the input tax credits of the person for the reporting period that includes that time, there may be included tax that becomes payable by the person after that time,",
        def_links=["ITC-123-PERSON", "ITC-123-TAXI-BUSINESS", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-REPORTING-PERIOD", "ITC-123-TAX", "ITC-123-CONSIDERATION", "ITC-123-SERVICE", "ITC-123-PROPERTY", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-171.1-3C", "171.1(3)", "171.1", "duty", "registrant",
        "Under paragraph 171.1(3)(c), when a taxi operator's registration ceases to apply to other commercial activities, any prior ITC claimed under s. 238 for an earlier reporting period on consideration reasonably attributable to (i) services to be rendered afterwards or (ii) rent/royalty/similar payment for a subsequent lease period must be added in determining net tax for the reporting period that includes cessation, to the extent used/acquired for those other activities.",
        conditions=[
            "person engaged in a taxi business and other commercial activities (other than sale of real property) whose registration ceases to apply to those other activities",
            "prior ITC claimed under s. 238 for a prior reporting period included tax on consideration attributable to post-cessation services or post-cessation lease period for those other activities",
        ],
        quote="(c) where, in determining an input tax credit claimed by the person in a return under section 238 for a reporting period of the person ending before that time, there was included an amount in respect of tax calculated on consideration,",
        def_links=["ITC-123-PERSON", "ITC-123-TAXI-BUSINESS", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-REPORTING-PERIOD", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-CONSIDERATION", "ITC-123-SERVICE", "ITC-123-PROPERTY", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-172-1", "172(1)", "172", "definition", "the Act",
        "For Part IX, where an individual registrant who acquired, manufactured, or produced non-capital property (or acquired/performed a service) in commercial activities appropriates it for the personal use, consumption, or enjoyment of the individual or a related individual, the registrant is deemed (a) to have made a supply for consideration paid at that time equal to FMV, and (b) except where exempt, to have collected tax calculated on that FMV consideration.",
        conditions=[
            "individual registrant appropriates non-capital commercial property or service for personal use/consumption/enjoyment of self or related individual",
            "disapplied if s. 170 barred ITC on last acquisition/importation or if s. 173 applies (s. 172(3))",
        ],
        overrides=[
            edge("deeming", "individual appropriation deemed FMV supply", "the registrant shall be deemed (a) to have made a supply of the property or service for consideration paid at that time equal to the fair market value", "Deems supply for FMV consideration on individual personal appropriation."),
            edge("deeming", "individual appropriation deemed tax collected", "(b) except where the supply is an exempt supply, to have collected, at that time, tax in respect of the supply, calculated on that consideration.", "Deems tax collected on non-exempt appropriated property/service."),
        ],
        quote="where a registrant who is an individual and who has, in the course of commercial activities of the registrant, acquired, manufactured or produced any property (other than capital property of the registrant) or acquired or performed any service appropriates the property or service,",
        def_links=["ITC-123-REGISTRANT", "ITC-123-INDIVIDUAL", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-PROPERTY", "ITC-123-CAPITAL-PROPERTY", "ITC-123-SERVICE", "ITC-123-SUPPLY", "ITC-123-CONSIDERATION", "ITC-123-FMV", "ITC-123-EXEMPT-SUPPLY", "ITC-123-TAX"],
    ),
    rule(
        "ITC-172-2", "172(2)", "172", "definition", "the Act",
        "For Part IX, where a registrant that is a corporation, partnership, trust, charity, public institution, or non-profit organization appropriates non-capital commercial property or a commercial service to or for the benefit of a shareholder, partner, beneficiary, or member (or related individual) in any manner whatever (otherwise than by a supply for FMV consideration), the registrant is deemed (a) to have made a supply for consideration paid at that time equal to FMV, and (b) except where exempt, to have collected tax calculated on that FMV consideration.",
        conditions=[
            "registrant is a corporation, partnership, trust, charity, public institution, or non-profit organization",
            "appropriates non-capital commercial property or service for benefit of shareholder/partner/beneficiary/member or related individual in any manner whatever (otherwise than for FMV consideration)",
            "disapplied if s. 170 barred ITC on last acquisition/importation or if s. 173 applies (s. 172(3))",
        ],
        overrides=[
            edge("deeming", "entity appropriation deemed FMV supply", "the registrant is deemed (a) to have made a supply of the property or service for consideration paid at that time equal to the fair market value", "Deems supply for FMV consideration on corporate/entity appropriation."),
            edge("deeming", "entity appropriation deemed tax collected", "(b) except where the supply is an exempt supply, to have collected, at that time, tax in respect of the supply, calculated on that consideration.", "Deems tax collected on non-exempt entity-appropriated property/service."),
        ],
        quote="where at any time a registrant that is a corporation, partnership, trust, charity, public institution or non-profit organization appropriates any property (other than capital property of the registrant) that was acquired, manufactured or produced, or any service acquired or performed, in the course of commercial activities of the registrant,",
        def_links=["ITC-123-REGISTRANT", "ITC-123-CHARITY", "ITC-123-PUBLIC-INSTITUTION", "ITC-123-NPO", "ITC-123-PROPERTY", "ITC-123-CAPITAL-PROPERTY", "ITC-123-SERVICE", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-INDIVIDUAL", "ITC-123-SUPPLY", "ITC-123-CONSIDERATION", "ITC-123-FMV", "ITC-123-EXEMPT-SUPPLY", "ITC-123-TAX"],
    ),
    rule(
        "ITC-172-3", "172(3)", "172", "applicationGate", "the Act",
        "Section 172 does not apply to property or a service appropriated by a registrant to or for the benefit of a person where (a) the registrant was, because of section 170, not entitled to claim an ITC on the last acquisition or importation, or (b) section 173 applies to the property or service so appropriated for the purpose of making it available to the person.",
        conditions=[
            "(a) registrant was barred by s. 170 from claiming an ITC on the last acquisition or importation of the property/service, OR",
            "(b) s. 173 applies to the property or service so appropriated for the purpose of making it available to the person",
        ],
        overrides=[
            edge("exception", "172(1)", "This section does not apply to property or a service appropriated by a registrant", "Prevents double taxation where ITC was already barred by s. 170 or tax is remitted under s. 173."),
            edge("exception", "172(2)", "This section does not apply to property or a service appropriated by a registrant", "Prevents double taxation under s. 172(2) where s. 170 or s. 173 applies."),
        ],
        quote="This section does not apply to property or a service appropriated by a registrant to or for the benefit of a person where (a) the registrant was, because of section 170, not entitled to claim an input tax credit",
        def_links=["ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-REGISTRANT", "ITC-123-PERSON"],
    ),
    rule(
        "ITC-173-1C", "173(1)", "173", "definition", "the Act",
        "Under paragraph 173(1)(c), where a registrant makes a non-exempt, non-zero-rated supply of property otherwise than by sale to an individual (or related person) giving rise to an ITA s. 6(1)(a)/(e)/(k)/(l) or s. 15(1) taxable benefit (or an automobile benefit-reducing reimbursement), the registrant's use in providing the property is deemed for Part IX to be use in commercial activities, and to the extent the registrant acquired, imported, or brought the property into a participating province for making that supply, the registrant is deemed to have so acquired, imported, or brought it in for use in commercial activities.",
        conditions=[
            "non-exempt, non-zero-rated supply of property otherwise than by sale to an individual or related person",
            "(a) benefit amount required under ITA s. 6(1)(a), (e), (k), (l), or s. 15(1), OR (b) automobile reimbursement reducing s. 6(1)(e)/(k)/(l) or s. 15(1) benefit",
            "second deeming applies to the extent the registrant acquired, imported, or brought the property into a participating province for the purpose of making that supply",
            "yields to s. 173(3)(a) if a s. 173(2) election is in effect",
        ],
        overrides=[
            edge("deeming", "non-sale taxable-benefit provision deemed commercial use", "is deemed, for the purposes of this Part, to be use in commercial activities of the registrant", "Treats provision of non-sale taxable-benefit property as commercial use."),
            edge("deeming", "acquisition for non-sale taxable-benefit provision deemed commercial", "the registrant is deemed, for the purposes of this Part, to have so acquired or imported the property or brought it into the province, as the case may be, for use in commercial activities of the registrant,", "Treats acquisition/importation/bringing-in for making that supply as for commercial activities."),
        ],
        quote="(c) in the case of a supply of property otherwise than by way of sale, the use made by the registrant in so providing the property to the individual or person related to the individual is deemed, for the purposes of this Part, to be use in commercial activities of the registrant",
        def_links=["ITC-123-REGISTRANT", "ITC-123-SUPPLY", "ITC-123-EXEMPT-SUPPLY", "ITC-123-ZERO-RATED", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-INDIVIDUAL", "ITC-123-PERSON", "ITC-123-AMOUNT", "ITC-123-TAXATION-YEAR", "ITC-123-SALE", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV"],
    ),
    rule(
        "ITC-173-1D-CONS", "173(1)", "173", "definition", "the Act",
        "Under subparagraph 173(1)(d)(v) (FR: subpara. (1)(d)(i)), for determining net tax of a registrant making a taxable-benefit supply under s. 173(1) (unless excluded by s. 173(1)(d)(i)-(iv): ITC barred by s. 170, s. 173(2) election in effect at start of year, individual/partnership non-exclusive vehicle/aircraft, or non-FI non-primary vehicle/aircraft), the total of the benefit amount and all reimbursements is deemed to be the total consideration payable for the year.",
        conditions=[
            "none of exclusions (d)(i)-(iv) apply (s. 170 ITC bar; s. 173(2) election in effect at start of year; individual/partnership non-exclusive passenger vehicle/aircraft; other non-FI non-primary passenger vehicle/aircraft)",
            "EN/FR numbering note: EN (d)(v)-(vii) correspond to FR (d)(i)-(iii) while EN exclusions (d)(i)-(iv) are FR (d)(iv)-(vii)",
        ],
        overrides=[
            edge("deeming", "taxable-benefit total consideration base", "the total of the benefit amount and all reimbursements is deemed to be the total consideration payable", "Sets the tax-inclusive base for deemed GST/HST on employee/shareholder benefits."),
            edge("exception", "173(1)", "except where (i) the registrant was, because of section 170, not entitled to claim an input tax credit", "Excludes s. 173(1)(d) remittance when (d)(i)-(iv) apply."),
        ],
        quote="(v) the total of the benefit amount and all reimbursements is deemed to be the total consideration payable in respect of the provision during the year of the property or service to the individual or person related to the individual,",
        formula=add(var("benefitAmount"), var("reimbursements")),
        def_links=["ITC-123-AMOUNT", "ITC-123-CONSIDERATION", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-INDIVIDUAL", "ITC-123-PERSON", "ITC-123-REGISTRANT", "ITC-123-TAXATION-YEAR", "ITC-123-PASSENGER-VEHICLE", "ITC-123-EXCLUSIVE", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-FI"],
    ),
    rule(
        "ITC-173-1D-AUTO", "173(1)", "173", "definition", "the Act",
        "Under clause 173(1)(d)(vi)(A) (FR: (1)(d)(ii)(A)), where the benefit amount is or would (if the individual were an employee of the registrant and no reimbursements were paid) be required under paragraph 6(1)(k) or (l) of the Income Tax Act to be included in computing the individual's income, the deemed tax calculated on total consideration (benefitAmount + reimbursements) is the prescribed percentage (set by regulations, outside this block) of total consideration.",
        conditions=[
            "benefit amount is or would be under ITA s. 6(1)(k) or (l) if employee and no reimbursements",
            "none of exclusions (d)(i)-(iv) apply",
            "prose-only formula: prescribed percentage lives in the Automobile Operating Expense Benefit (GST/HST) Regulations (outside this block)",
        ],
        overrides=[
            edge("deeming", "deemed GST/HST on ITA s. 6(1)(k)/(l) benefit", "the tax calculated on the total consideration is deemed to be equal to (A) where the benefit amount is an amount", "Deems GST/HST on ITA s. 6(1)(k)/(l) benefits at the prescribed percentage."),
        ],
        quote="(A) where the benefit amount is an amount that is or would, if the individual were an employee of the registrant and no reimbursements were paid, be required under paragraph 6(1)(k) or (l) of the Income Tax Act to be included in computing the individual’s income, the prescribed percentage of the total consideration,",
        def_links=["ITC-123-TAX", "ITC-123-CONSIDERATION", "ITC-123-AMOUNT", "ITC-123-INDIVIDUAL", "ITC-123-EMPLOYEE", "ITC-123-REGISTRANT", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-173-1D-NONPART", "173(1)", "173", "definition", "the Act",
        "Under clause 173(1)(d)(vi)(B)(II), for non-s. 6(1)(k)/(l) taxable benefits outside participating-province cases (i.e., where subclause (I) does not apply), the deemed tax calculated on total consideration (benefitAmount + reimbursements) is (A / B) × C with A = 4% and B = 100% + 4% = 104%, yielding (4/104) × (benefitAmount + reimbursements).",
        conditions=[
            "clause (A) (ITA s. 6(1)(k)/(l) benefit) does not apply",
            "subclause (B)(I) (participating-province employment establishment for s. 6(1)(a)/(e) or participating-province year-end residence for s. 15(1)) does not apply",
            "none of exclusions (d)(i)-(iv) apply",
        ],
        overrides=[
            edge("deeming", "deemed 4/104 GST on non-participating taxable benefit", "the tax calculated on the total consideration is deemed to be equal to", "Deems 4/104 GST fraction on non-participating taxable benefits."),
        ],
        quote="(B) in any other case, the amount determined by the formula (A/B) × C where A is",
        formula=rate("4/104", add(var("benefitAmount"), var("reimbursements"))),
        amounts=[("non-participating numerator A", 4, 100), ("base percentage", 100, 100)],
        def_links=["ITC-123-TAX", "ITC-123-CONSIDERATION", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-173-1D-PART", "173(1)", "173", "definition", "the Act",
        "Under clause 173(1)(d)(vi)(B)(I), for non-s. 6(1)(k)/(l) taxable benefits where either (1) s. 6(1)(a)/(e) employment benefit with the individual's last ordinary work/reporting establishment in a participating province, or (2) s. 15(1) shareholder benefit with year-end residence in a participating province, the deemed tax is (A / B) × C where A = 4% + prescribed participating-province percentage (or 4% + provincial tax rate absent a prescribed percentage), B = 100% + A, and C = total consideration. Note: prose-only formula because B = 100% + A puts a province-dependent rate in the denominator.",
        conditions=[
            "clause (A) does not apply and none of exclusions (d)(i)-(iv) apply",
            "either (1) ITA s. 6(1)(a)/(e) with last ordinary establishment in a participating province, OR (2) ITA s. 15(1) with year-end residence in a participating province",
            "A = 4% + prescribed percentage (or 4% + participating province tax rate); B = 100% + A",
        ],
        overrides=[
            edge("deeming", "deemed HST on participating-province taxable benefit", "the tax calculated on the total consideration is deemed to be equal to", "Deems (A/(100%+A)) × C HST fraction on participating-province taxable benefits."),
        ],
        quote="the total of 4% and the percentage determined in prescribed manner in respect of the participating province or, in the absence of a percentage determined in prescribed manner in respect of the participating province, the total of 4% and the tax rate for the participating province,",
        amounts=[("federal benefit component", 4, 100), ("base percentage", 100, 100)],
        def_links=["ITC-123-AMOUNT", "ITC-123-OFFICE", "ITC-123-EMPLOYER", "ITC-123-INDIVIDUAL", "ITC-123-PARTICIPATING-PROV", "ITC-123-PRESCRIBED", "ITC-123-TAX-RATE", "ITC-123-CONSIDERATION"],
    ),
    rule(
        "ITC-173-1D-TIME", "173(1)", "173", "definition", "the Act",
        "Under subparagraph 173(1)(d)(vii) (FR: (1)(d)(iii)), where none of the exclusions in s. 173(1)(d)(i)-(iv) apply, the deemed tax on an employee or shareholder taxable benefit is deemed to have become collectible and been collected by the registrant (A) except where (B) applies, on the last day of February of the year following the individual's taxation year, and (B) where the benefit is or would, if no reimbursements were paid, be an ITA s. 15(1) shareholder benefit relating to the provision of the property or service in a taxation year of the registrant, on the last day of that taxation year of the registrant.",
        conditions=[
            "s. 173(1) taxable-benefit supply applies and none of exclusions (d)(i)-(iv) apply",
            "(B) applies where the benefit is or would, if no reimbursements were paid, be required under ITA s. 15(1) and relates to a taxation year of the registrant; (A) applies otherwise",
        ],
        overrides=[
            edge("deeming", "taxable-benefit deemed tax collection timing", "that tax is deemed to have become collectible, and to have been collected, by the registrant", "Fixes the remittance timing of s. 173(1)(d) benefit tax."),
        ],
        quote="(vii) that tax is deemed to have become collectible, and to have been collected, by the registrant (A) except where clause (B) applies, on the last day of February of the year following the taxation year,",
        def_links=["ITC-123-TAX", "ITC-123-REGISTRANT", "ITC-123-TAXATION-YEAR", "ITC-123-AMOUNT", "ITC-123-INDIVIDUAL", "ITC-123-PROPERTY", "ITC-123-SERVICE"],
    ),
    rule(
        "ITC-173-2", "173(2)", "173", "permission", "registrant",
        "A registrant may elect (effective on the first day of the reporting period) in respect of a passenger vehicle or aircraft where (a) for a non-financial institution, it acquires by lease or uses a leased vehicle/aircraft otherwise than primarily in commercial activities, or (b) for a financial institution, it acquires by purchase or lease or uses a purchased/leased vehicle or aircraft.",
        conditions=[
            "(a) non-FI acquiring by lease or using a leased passenger vehicle or aircraft otherwise than primarily in commercial activities, OR",
            "(b) financial institution acquiring by purchase or lease or using a purchased/leased passenger vehicle or aircraft",
        ],
        quote="the registrant may make an election under this subsection in respect of the vehicle or aircraft to take effect on the first day of that reporting period of the registrant.",
        def_links=["ITC-123-REPORTING-PERIOD", "ITC-123-REGISTRANT", "ITC-123-FI", "ITC-123-PASSENGER-VEHICLE", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-173-3A", "173(3)", "173", "definition", "the Act",
        "Under paragraph 173(3)(a), when a registrant's s. 173(2) election takes effect on a day in a reporting period, notwithstanding paragraph 173(1)(c), the registrant is deemed to have begun on that day to use the vehicle or aircraft exclusively in non-commercial activities and to continue so using it until disposition or lease cessation.",
        conditions=[
            "election made by the registrant under s. 173(2) in respect of the property becomes effective on a day in a particular reporting period",
        ],
        overrides=[
            edge("notwithstanding", "173(1)", "notwithstanding paragraph (1)(c)", "Overrides s. 173(1)(c) commercial-use deeming when election is active."),
            edge("deeming", "elected vehicle/aircraft beginning exclusive non-commercial use", "the registrant is deemed to have begun, on that day, to use the property exclusively in activities of the registrant that are not commercial activities", "Deems beginning of exclusive non-commercial use on the effective day."),
            edge("deeming", "elected vehicle/aircraft continuing exclusive non-commercial use until disposition or lease end", "the registrant is deemed to use the property exclusively in activities of the registrant that are not commercial activities", "Deems continuing exclusive non-commercial use until disposition or lease end."),
        ],
        quote="(a) notwithstanding paragraph (1)(c), the registrant is deemed to have begun, on that day, to use the property exclusively in activities of the registrant that are not commercial activities",
        def_links=["ITC-123-REGISTRANT", "ITC-123-PROPERTY", "ITC-123-EXCLUSIVE", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-173-3B1", "173(3)", "173", "prohibition", "registrant",
        "Under subparagraph 173(3)(b)(i), for a leased vehicle/aircraft under an effective s. 173(2) election, no ITC may be claimed in the particular or any subsequent reporting period's s. 238 return for tax on lease consideration reasonably attributable to a period after the effective day.",
        conditions=["property was last supplied to the registrant by way of lease", "s. 173(2) election becomes effective on a day in the particular reporting period"],
        overrides=[
            edge("exception", "169(1)", "there shall not be included, in determining an input tax credit claimed by the registrant", "Bars post-election lease ITCs after s. 173(2) election."),
        ],
        quote="(b) where the property was last supplied to the registrant by way of lease, (i) there shall not be included, in determining an input tax credit claimed by the registrant in the return under section 238",
        def_links=["ITC-123-PROPERTY", "ITC-123-REGISTRANT", "ITC-123-SUPPLY", "ITC-123-REPORTING-PERIOD", "ITC-123-TAX", "ITC-123-CONSIDERATION"],
    ),
    rule(
        "ITC-173-3B2", "173(3)", "173", "duty", "registrant",
        "Under subparagraph 173(3)(b)(ii), for a leased vehicle/aircraft under an effective s. 173(2) election, where any post-effective-day lease tax referred to in subparagraph (i) was already included in an ITC claimed in a s. 238 return for a reporting period ending before the particular reporting period, that amount must be added in determining the registrant's net tax for the particular reporting period.",
        conditions=[
            "property was last supplied to the registrant by way of lease and s. 173(2) election becomes effective",
            "post-effective-day lease tax was previously claimed as an ITC in an earlier reporting period",
        ],
        quote="(ii) where an amount in respect of any tax referred to in subparagraph (i) was included in determining an input tax credit claimed by the registrant in a return under section 238 for a reporting period ending before the particular reporting period, that amount shall be added in determining the net tax of the registrant for the particular reporting period;",
        def_links=["ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-REGISTRANT", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-173-3C1", "173(3)", "173", "prohibition", "financial institution",
        "Under subparagraph 173(3)(c)(i), where a financial institution makes an effective s. 173(2) election for a vehicle/aircraft last supplied by way of sale whose cost did not exceed $50,000, no ITC may be claimed in the particular or any subsequent reporting period's s. 238 return for tax on its acquisition or subsequent improvements.",
        conditions=[
            "s. 173(2) election becomes effective on a day in the particular reporting period",
            "property last supplied by way of sale to a financial institution",
            "cost of the property to the financial institution did not exceed $50,000",
        ],
        overrides=[
            edge("exception", "169(1)", "there shall not be included, in determining an input tax credit claimed by the registrant", "Bars acquisition/improvement ITCs for FI vehicle/aircraft costing <= $50,000."),
        ],
        quote="(c) where the property was last supplied to the registrant by way of sale, the registrant is a financial institution and the cost of the property to the registrant did not exceed $50,000,",
        amounts=[("FI purchased vehicle/aircraft cost ceiling", 50000, 1)],
        def_links=["ITC-123-PROPERTY", "ITC-123-REGISTRANT", "ITC-123-SUPPLY", "ITC-123-SALE", "ITC-123-FI", "ITC-123-REPORTING-PERIOD", "ITC-123-TAX", "ITC-123-CONSIDERATION", "ITC-123-IMPROVEMENT", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV"],
    ),
    rule(
        "ITC-173-3C2", "173(3)", "173", "duty", "financial institution",
        "Under subparagraph 173(3)(c)(ii), where a financial institution makes an effective s. 173(2) election for a vehicle/aircraft last supplied by sale costing <= $50,000 and any tax referred to in subparagraph (i) was already included in an ITC claimed for a reporting period ending before the particular reporting period, that amount must be added in determining net tax for the particular reporting period.",
        conditions=[
            "s. 173(2) election effective; property last supplied by sale to FI at cost <= $50,000",
            "tax referred to in s. 173(3)(c)(i) was previously claimed as an ITC in an earlier reporting period",
        ],
        quote="(ii) where an amount in respect of any tax referred to in subparagraph (i) was included in determining an input tax credit claimed by the registrant in a return under section 238 for a reporting period of the registrant ending before the particular reporting period, that amount shall be added in determining the net tax of the registrant for the particular reporting period; and",
        amounts=[("FI purchased vehicle/aircraft cost ceiling", 50000, 1)],
        def_links=["ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-REGISTRANT", "ITC-123-FI", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-173-3D", "173(3)", "173", "prohibition", "registrant",
        "Under paragraph 173(3)(d), when a s. 173(2) election takes effect, no ITC may be claimed in the particular or any subsequent reporting period for tax on consideration or s. 215/220.05-220.07 value reasonably attributable to (i) operating property used/consumed after the effective day, or (ii) the post-effective-day portion of operating services for that vehicle or aircraft.",
        conditions=[
            "s. 173(2) election becomes effective on a day in the particular reporting period",
            "tax relates to operating property used/consumed after that day or post-effective-day operating services for the vehicle/aircraft",
        ],
        overrides=[
            edge("exception", "169(1)", "there shall not be included, in determining an input tax credit claimed by the registrant", "Bars post-election operating-expense ITCs."),
        ],
        quote="(d) there shall not be included, in determining an input tax credit claimed by the registrant in the return under section 238 for the particular or any subsequent reporting period, tax calculated on an amount of consideration, or a value determined under section 215 or subsection 220.05(1), 220.06(1) or 220.07(1),",
        def_links=["ITC-123-REGISTRANT", "ITC-123-REPORTING-PERIOD", "ITC-123-TAX", "ITC-123-AMOUNT", "ITC-123-CONSIDERATION", "ITC-123-PROPERTY", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV", "ITC-123-SERVICE"],
    ),
    rule(
        "ITC-173-3E", "173(3)", "173", "duty", "registrant",
        "Under paragraph 173(3)(e), where any operating-expense tax referred to in paragraph 173(3)(d) was already included in an ITC claimed for a reporting period ending before the particular reporting period in which the s. 173(2) election takes effect, that amount must be added in determining the registrant's net tax for the particular reporting period.",
        conditions=[
            "s. 173(2) election becomes effective on a day in the particular reporting period",
            "tax referred to in s. 173(3)(d) was previously claimed as an ITC in a prior reporting period",
        ],
        quote="(e) where an amount in respect of any tax referred to in paragraph (d) was included in determining an input tax credit claimed by the registrant in a return under section 238 for a reporting period ending before the particular reporting period, that amount shall be added in determining the net tax of the registrant for the particular reporting period.",
        def_links=["ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-REGISTRANT", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-173-4", "173(4)", "173", "duty", "registrant",
        "An election made under subsection 173(2) must be made in prescribed form containing prescribed information.",
        quote="An election made under subsection (2) shall be made in prescribed form containing prescribed information.",
        def_links=["ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-174-NONPART", "174", "174", "definition", "the Act",
        "For Part IX, where a person pays an allowance to (i) an employee, (ii) a partnership member, or (iii) a volunteer of a charity/public institution for supplies all or substantially all of which are non-zero-rated taxable supplies acquired in Canada in relation to the person's activities or for motor-vehicle use in Canada, and (b) an amount is (or would be if ITA taxpayer in business) deductible under the Income Tax Act, and (c) for an allowance to which ITA s. 6(1)(b)(v), (vi), (vii), or (vii.1) would apply if it were reasonable (and, for partners or volunteers, if the recipient were an employee), the payer considered at payment time that it would be reasonable AND it is reasonable for the payer to have so considered, then (d) the person is deemed to have received a supply, (e) consumption/use by the worker is deemed the person's, and (f) in any non-prescribed-participating-province case (B(ii)), the person is deemed to have paid tax equal to A × (B / C) where B is the s. 165(1) rate (5%) and C = 100% + B = 105% (yielding 5/105 × A; EN/FR numbering note: EN (d)-(f) = FR chapeau, d), e)).",
        conditions=[
            "(a) allowance paid to employee, partner, or charity/public-institution volunteer for all-or-substantially-all non-zero-rated taxable supplies acquired in Canada or motor vehicle use in Canada",
            "(b) deductible (or would be deductible if ITA taxpayer carrying on business) under the Income Tax Act",
            "(c) for ITA s. 6(1)(b)(v)-(vii.1) allowances (treating partners and volunteers hypothetically as employees under (c)(ii)), BOTH: payer considered at payment time it would be reasonable AND it is reasonable for the payer to have so considered",
            "B(ii) non-participating-province case (5% rate sourced from s. 165(1))",
        ],
        overrides=[
            edge("deeming", "allowance deemed supply received", "(d) the person is deemed to have received a supply of the property or service,", "Deems the payer to have received a supply."),
            edge("deeming", "allowance worker consumption/use attributed to payer", "(e) any consumption or use of the property or service by the employee, member or volunteer is deemed to be consumption or use by the person and not by the employee, member or volunteer, and", "Attributes worker consumption/use to the payer."),
            edge("deeming", "allowance deemed tax paid under B(ii)", "the person is deemed to have paid, at the time the allowance is paid, tax in respect of the supply equal to the amount determined by the formula A × (B/C)", "Grants deemed 5/105 GST paid on qualifying non-participating allowances."),
        ],
        quote="the person is deemed to have paid, at the time the allowance is paid, tax in respect of the supply equal to the amount determined by the formula A × (B/C)",
        formula=rate("5/105", var("allowanceAmount")),
        amounts=[("base percentage", 100, 100)],
        def_links=["ITC-123-PERSON", "ITC-123-EMPLOYEE", "ITC-123-CHARITY", "ITC-123-PUBLIC-INSTITUTION", "ITC-123-SUPPLY", "ITC-123-TAXABLE-SUPPLY", "ITC-123-ZERO-RATED", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-AMOUNT", "ITC-123-TAXATION-YEAR", "ITC-123-BUSINESS", "ITC-123-TAX", "ITC-123-PRESCRIBED", "ITC-123-PARTICIPATING-PROV"],
    ),
    rule(
        "ITC-174-PART", "174", "174", "definition", "the Act",
        "Under subparagraph 174(f) B(i), where a qualifying s. 174 allowance (meeting paragraphs (a), (b), and (c) including the two-limb reasonableness test and hypothetical-employee test for partners/volunteers) is paid in prescribed circumstances relating to a participating province, the payer is deemed to have received a supply, to have made the worker's consumption/use, and to have paid tax equal to A × (B / (100% + B)) where B is the percentage determined in prescribed manner. Note: prose-only formula because B is set by regulations outside this block and enters the denominator.",
        conditions=[
            "s. 174(a), (b), and (c) conditions met",
            "B(i): prescribed circumstances relating to a participating province (prescribed percentage B in regulations outside this block)",
        ],
        overrides=[
            edge("deeming", "participating-province allowance deemed supply received", "(d) the person is deemed to have received a supply of the property or service,", "Deems supply received by payer."),
            edge("deeming", "participating-province allowance worker use attributed to payer", "(e) any consumption or use of the property or service by the employee, member or volunteer is deemed to be consumption or use by the person and not by the employee, member or volunteer, and", "Attributes worker use to payer."),
            edge("deeming", "participating-province allowance deemed tax paid under B(i)", "the person is deemed to have paid, at the time the allowance is paid, tax in respect of the supply equal to the amount determined by the formula A × (B/C)", "Grants deemed tax paid at prescribed participating-province fraction."),
        ],
        quote="(i) in prescribed circumstances relating to a participating province, the percentage determined in prescribed manner, and",
        amounts=[("base percentage", 100, 100)],
        def_links=["ITC-123-PERSON", "ITC-123-EMPLOYEE", "ITC-123-CHARITY", "ITC-123-PUBLIC-INSTITUTION", "ITC-123-SUPPLY", "ITC-123-TAXABLE-SUPPLY", "ITC-123-ZERO-RATED", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-PRESCRIBED", "ITC-123-PARTICIPATING-PROV"],
    ),
    rule(
        "ITC-175-1", "175(1)", "175", "definition", "the Act",
        "Where an employee, partnership member, or charity/public-institution volunteer acquires, imports, or brings into a participating province property or a service in relation to activities of the employer/partnership/charity/public institution (“person”), paid the tax payable, and is reimbursed by the person, then for Part IX: (a) the person is deemed to have received a supply, (b) the worker's consumption/use in relation to the person's activities is deemed the person's, and (c) the person is deemed to have paid tax at the time of reimbursement equal to A × B, where A is the tax paid by the worker (EN/FR note: EN element A says 'bringing into a particular province' whereas FR says « province participante ») and B is the lesser of (i) the percentage of cost reimbursed and (ii) the extent (percentage) acquired/imported/brought in for consumption or use in relation to activities of the person.",
        conditions=[
            "employee, partner, or charity/public-institution volunteer paid the tax on property/service acquired, imported, or brought in for the person's activities and receives reimbursement",
            "B = lesser(reimbursedPct, personActivitiesPct) (commercial-activity apportionment then enters through s. 169(1))",
            "subject to s. 175(2) partnership-member return-filing exclusion",
            "EN/FR note: EN element A says 'particular province' vs. FR 'province participante'",
        ],
        overrides=[
            edge("deeming", "reimbursement deemed supply received", "(a) the person is deemed to have received a supply of the property or service;", "Deems payer to have received a supply."),
            edge("deeming", "reimbursement worker consumption/use attributed to payer", "(b) any consumption or use of the property or service by the employee, member or volunteer in relation to activities of the person is deemed to be consumption or use by the person and not by the employee, member or volunteer; and", "Attributes worker consumption/use to payer."),
            edge("deeming", "reimbursement deemed tax paid", "the person is deemed to have paid, at the time the reimbursement is paid, tax in respect of the supply equal to the amount determined by the formula A × B", "Grants deemed tax paid for ITCs on qualifying employee/partner/volunteer reimbursements."),
        ],
        quote="the person is deemed to have paid, at the time the reimbursement is paid, tax in respect of the supply equal to the amount determined by the formula A × B",
        formula=mul(var("workerTaxPaid"), lesser(var("reimbursedPct"), var("personActivitiesPct"))),
        def_links=["ITC-123-EMPLOYEE", "ITC-123-EMPLOYER", "ITC-123-CHARITY", "ITC-123-PUBLIC-INSTITUTION", "ITC-123-IMPORT", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-PARTICIPATING-PROV", "ITC-123-PERSON", "ITC-123-TAX", "ITC-123-AMOUNT", "ITC-123-SUPPLY", "ITC-123-PROVINCE"],
    ),
    rule(
        "ITC-175-2", "175(2)", "175", "applicationGate", "the Act",
        "Subsection 175(1) does not apply to a reimbursement for property or a service acquired, imported, or brought into a participating province by a partnership member where paragraph 272.1(2)(b) (partner ITCs, outside this block) applies and the reimbursement is paid after the member files a s. 238 return claiming an ITC for it.",
        conditions=[
            "reimbursement for property or service acquired, imported, or brought into a participating province by a partnership member",
            "paragraph 272.1(2)(b) applies to the acquisition, importation, or bringing in",
            "reimbursement is paid to the member after the member files a s. 238 return claiming an ITC in respect of the property or service",
        ],
        overrides=[
            edge("exception", "175(1)", "Subsection (1) does not apply to a reimbursement in respect of property or a service", "Prevents double ITC claims by both partner and partnership."),
        ],
        quote="Subsection (1) does not apply to a reimbursement in respect of property or a service acquired, imported or brought into a participating province by a member of a partnership where paragraph 272.1(2)(b) applies",
        def_links=["ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV", "ITC-123-MINISTER"],
    ),
    rule(
        "ITC-175.1-C", "175.1", "175.1", "permission", "registrant",
        "Under paragraph 175.1(c) (FR: para. (a)), where the beneficiary of a warranty (other than an insurance policy) in respect of the quality, fitness, or performance of tangible property acquires, imports, or brings into a participating province property or a service and tax is payable by the beneficiary, and a registrant pays an amount to the beneficiary under the terms of the warranty as a reimbursement with written indication that a portion is on account of tax, the registrant may claim an ITC for the reporting period of reimbursement equal to A × B / C (“tax reimbursed”), where A is tax payable by the beneficiary, B is the reimbursement, and C is the beneficiary's cost. Note: prose-only formula because Expr does not divide by variable C.",
        conditions=[
            "(a) beneficiary of a non-insurance warranty on quality, fitness, or performance of tangible property acquires, imports, or brings into a participating province property/service with tax payable",
            "(b) registrant pays reimbursement under the terms of the warranty with written indication that a portion is on account of tax",
            "prose-only formula: A × B / C has variable divisor C",
        ],
        quote="(c) the registrant may claim an input tax credit, for the reporting period of the registrant in which the reimbursement is paid, equal to the amount (referred to in this section as the “tax reimbursed”) determined by the formula A × B/C",
        def_links=["ITC-123-INSURANCE-POLICY", "ITC-123-PROPERTY", "ITC-123-IMPORT", "ITC-123-SERVICE", "ITC-123-PARTICIPATING-PROV", "ITC-123-TAX", "ITC-123-REGISTRANT", "ITC-123-AMOUNT", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-175.1-D", "175.1", "175.1", "definition", "the Act",
        "Under paragraph 175.1(d) (FR: para. (b)), where the warranty beneficiary reimbursed under s. 175.1 is a registrant who was entitled to claim an ITC or Division VI rebate on the property or service, the beneficiary is deemed for Part IX to have made a taxable supply and collected tax at the reimbursement time equal to A × B / C, where A is the tax reimbursed under (c), B is the total ITCs and Division VI rebates the beneficiary was entitled to claim, and C is the tax payable by the beneficiary. Note: prose-only formula because Expr does not divide by variable C.",
        conditions=[
            "beneficiary is a registrant entitled to claim an ITC or Division VI rebate on the property/service",
            "prose-only formula: A × B / C has variable divisor C",
        ],
        overrides=[
            edge("deeming", "warranty beneficiary deemed taxable supply and tax collected", "the beneficiary is deemed, for the purposes of this Part, to have made a taxable supply and to have collected, at the time the reimbursement is paid, tax in respect of the supply equal to the amount determined by the formula A × B/C", "Recaptures beneficiary's prior ITC/rebate proportional to warranty tax reimbursed."),
        ],
        quote="(d) where the beneficiary is a registrant who was entitled to claim an input tax credit, or a rebate under Division VI, in respect of the property or service, the beneficiary is deemed, for the purposes of this Part, to have made a taxable supply and to have collected, at the time the reimbursement is paid, tax in respect of the supply equal to the amount determined by the formula A × B/C",
        def_links=["ITC-123-REGISTRANT", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-TAXABLE-SUPPLY", "ITC-123-TAX", "ITC-123-SUPPLY", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-176-1-NONPART", "176(1)", "176", "definition", "the Act",
        "Subject to Division II, under s. 176(1) element A(b) (supply made outside a participating province), if a registrant buys in Canada used tangible personal property (other than a s. 226(1) returnable container) that is a usual covering/container for non-zero-rated property, no tax is payable, it is acquired for commercial activities, and consideration paid is at least the consideration plus tax the registrant charges for supplies of such used containers, then (except where s. 167 applies) the registrant is deemed to have paid tax when consideration is paid equal to (A / B) × C where A is the s. 165(1) rate (5%) and B = 100% + A = 105%, yielding (5/105) × C.",
        conditions=[
            "subject to Division II; except where s. 167 (business-asset election) applies",
            "(a)-(d): used TPP usual covering/container (not s. 226(1) returnable container) for non-zero-rated goods; no tax payable; acquired for commercial activities; consideration >= registrant's own charge plus tax",
            "element A(b): supply is NOT made in a participating province (5% rate sourced from s. 165(1))",
            "subject to s. 176(2) non-arm's-length FMV cap",
        ],
        overrides=[
            edge("subjectTo", "Division II", "Subject to this Division", "General catch-all for Division II ITC limits."),
            edge("subjectTo", "169(4)", "Subject to this Division", "Subject to s. 169(4) documentary requirements."),
            edge("subjectTo", "170(1)", "Subject to this Division", "Subject to s. 170(1) ITC restrictions."),
            edge("subjectTo", "170(2)", "Subject to this Division", "Subject to s. 170(2) reasonableness limit."),
            edge("exception", "167", "except where section 167 applies to the supply", "No notional ITC where s. 167 business-asset election applies (encoded in eta-charging-place-of-supply)."),
            edge("deeming", "used-container notional GST paid (non-participating)", "the registrant is deemed (except where section 167 applies to the supply) to have paid", "Grants notional 5/105 tax-fraction ITC on used coverings/containers bought tax-free outside participating provinces."),
        ],
        quote="Subject to this Division, if (a) a registrant is the recipient of a supply made in Canada by way of sale of used tangible personal property (other than a returnable container as defined in subsection 226(1))",
        formula=rate("5/105", var("containerConsideration")),
        amounts=[("base percentage", 100, 100)],
        def_links=["ITC-123-REGISTRANT", "ITC-123-RECIPIENT", "ITC-123-SUPPLY", "ITC-123-SALE", "ITC-123-USED-TPP", "ITC-123-PROPERTY", "ITC-123-ZERO-RATED", "ITC-123-TAX", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-CONSIDERATION", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-176-1-PART", "176(1)", "176", "definition", "the Act",
        "Subject to Division II, under s. 176(1) element A(a), where a qualifying s. 176(1) supply of a used covering or container is made in a participating province (and s. 167 does not apply), the registrant is deemed to have paid tax equal to (A / B) × C where A is the total of the s. 165(1) rate and the participating province's tax rate, B = 100% + A, and C is consideration paid. Note: prose-only formula because B = 100% + A puts the province-dependent tax rate in the denominator.",
        conditions=[
            "subject to Division II; except where s. 167 applies; s. 176(1)(a)-(d) met",
            "element A(a): supply is made in a participating province; A = s. 165(1) rate + participating province tax rate, B = 100% + A",
            "subject to s. 176(2) non-arm's-length FMV cap",
        ],
        overrides=[
            edge("subjectTo", "Division II", "Subject to this Division", "General catch-all for Division II ITC limits."),
            edge("subjectTo", "169(4)", "Subject to this Division", "Subject to s. 169(4) documentary requirements."),
            edge("subjectTo", "170(1)", "Subject to this Division", "Subject to s. 170(1) ITC restrictions."),
            edge("subjectTo", "170(2)", "Subject to this Division", "Subject to s. 170(2) reasonableness limit."),
            edge("exception", "167", "except where section 167 applies to the supply", "No notional ITC where s. 167 applies."),
            edge("deeming", "used-container notional HST paid (participating)", "the registrant is deemed (except where section 167 applies to the supply) to have paid", "Grants notional HST tax-fraction ITC on used coverings/containers bought tax-free in participating provinces."),
        ],
        quote="(a) if the supply is made in a participating province, the total of the rate set out in subsection 165(1) and the tax rate for that province, and",
        amounts=[("base percentage", 100, 100)],
        def_links=["ITC-123-REGISTRANT", "ITC-123-RECIPIENT", "ITC-123-SUPPLY", "ITC-123-SALE", "ITC-123-USED-TPP", "ITC-123-PROPERTY", "ITC-123-ZERO-RATED", "ITC-123-TAX", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-CONSIDERATION", "ITC-123-AMOUNT", "ITC-123-PARTICIPATING-PROV", "ITC-123-TAX-RATE"],
    ),
    rule(
        "ITC-176-2", "176(2)", "176", "definition", "the Act",
        "For subsection 176(1), where a non-arm's-length person supplies used tangible personal property to a registrant for consideration exceeding FMV at transfer of ownership, the consideration value is deemed equal to FMV (i.e., capped at lesser(considerationPaid, fairMarketValue)).",
        conditions=[
            "supplier and registrant do not deal at arm's length",
            "consideration exceeds FMV at time ownership transfers",
        ],
        overrides=[
            edge("deeming", "non-arm's-length used-TPP consideration capped at FMV", "the value of the consideration for the supply shall be deemed to be equal to the fair market value of the property at that time", "Caps non-arm's-length s. 176(1) consideration at FMV."),
        ],
        quote="For the purposes of subsection (1), where a person makes a supply of used tangible personal property to a registrant with whom the person is not dealing at arm’s length for consideration that exceeds the fair market value of the property at the time ownership of the property is transferred to the registrant, the value of the consideration for the supply shall be deemed to be equal to the fair market value of the property at that time.",
        formula=lesser(var("considerationPaid"), var("fairMarketValue")),
        def_links=["ITC-123-PERSON", "ITC-123-SUPPLY", "ITC-123-USED-TPP", "ITC-123-REGISTRANT", "ITC-123-CONSIDERATION", "ITC-123-FMV", "ITC-123-PROPERTY"],
    ),
    rule(
        "ITC-177-1D", "177(1)", "177", "definition", "the Act",
        "Under paragraph 177(1)(d) (FR: para. (1)(a)), where a principal makes a non-exempt, non-zero-rated non-auction supply of tangible personal property, is not otherwise required to collect tax, and a registrant agent acts in a commercial activity, if the principal is a registrant who last used/acquired the property in a s. 141.01(1) endeavour and principal and agent jointly elect in writing, the supply to the recipient is deemed a taxable supply for (i) all Part IX purposes except determining principal's ITCs on inputs to make that supply, and (ii) determining principal's ITC on the agent's services relating to the supply.",
        conditions=[
            "(a)-(c): non-exempt, non-zero-rated non-auction supply of TPP; principal not otherwise required to collect tax; registrant agent acting in commercial activity",
            "principal is a registrant, property last used/acquired in s. 141.01(1) endeavour, and principal and agent jointly elect in writing",
        ],
        overrides=[
            edge("deeming", "principal-agent elected taxable supply", "the supply of the property to the recipient is deemed to be a taxable supply", "Election keeps supply with principal while allowing ITC on agent's commission."),
        ],
        quote="(d) where the principal is a registrant and the property was last used, or acquired for consumption or use, by the principal in an endeavour of the principal, within the meaning of subsection 141.01(1), and the principal and agent jointly elect in writing, the supply of the property to the recipient is deemed to be a taxable supply",
        def_links=["ITC-123-PERSON", "ITC-123-SUPPLY", "ITC-123-EXEMPT-SUPPLY", "ITC-123-ZERO-RATED", "ITC-123-PERSONAL-PROPERTY", "ITC-123-PROPERTY", "ITC-123-RECIPIENT", "ITC-123-TAX", "ITC-123-REGISTRANT", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-141.01-1", "ITC-123-TAXABLE-SUPPLY", "ITC-123-SERVICE", "ITC-123-IMPORT"],
    ),
    rule(
        "ITC-177-1E", "177(1)", "177", "definition", "the Act",
        "Under paragraph 177(1)(e) (FR: para. (1)(b)), in any case under s. 177(1)(a)-(c) where paragraph (d) does not apply (including non-registrant principal, property not last used/acquired in a s. 141.01(1) endeavour, or no joint written election), the supply of the tangible personal property to the recipient is deemed for Part IX to be a taxable supply made by the agent (not the principal), and the agent is deemed (for Part IX other than s. 180) not to have supplied agency services to the principal in relation to that supply.",
        conditions=[
            "s. 177(1)(a)-(c) met and paragraph (d) does not apply (e.g., non-registrant principal, property not last used/acquired in a s. 141.01(1) endeavour, or no joint written election)",
        ],
        overrides=[
            edge("deeming", "agent deemed taxable supply of TPP", "is deemed, for the purposes of this Part, to be a taxable supply made by the agent and not by the principal", "Shifts tax-collection liability to the registrant agent."),
            edge("deeming", "agent deemed not to supply agency services to principal", "the agent is deemed, for the purposes of this Part other than section 180, not to have made a supply to the principal of services", "Eliminates separate agency-service supply between agent and principal (except for s. 180)."),
            edge("exception", "180", "for the purposes of this Part other than section 180", "Preserves s. 180 operation despite the no-service deeming."),
        ],
        quote="(e) in any other case, the supply of the property to the recipient is deemed, for the purposes of this Part, to be a taxable supply made by the agent and not by the principal",
        def_links=["ITC-123-SUPPLY", "ITC-123-PROPERTY", "ITC-123-RECIPIENT", "ITC-123-TAXABLE-SUPPLY", "ITC-123-SERVICE"],
    ),
    rule(
        "ITC-177-1.1A", "177(1.1)", "177", "permission", "registrant",
        "Under paragraphs 177(1.1)(a) and (c), where a registrant agent acts (non-auction) on behalf of a supplier required to collect tax (otherwise than as a consequence of s. 177(1)(d)) and both jointly elect in prescribed form containing prescribed information, (a) tax collectible/charged/collected is deemed collectible/charged/collected by the registrant (not the supplier) for determining net tax and applying ss. 222 and 232, and (c) s. 249(1)-(2) threshold amounts are determined as if any consideration due or paid to the supplier had become due or been paid to the registrant.",
        conditions=[
            "registrant acts in commercial activity as non-auction agent for a person required to collect tax otherwise than via s. 177(1)(d)",
            "joint election in prescribed form containing prescribed information",
        ],
        overrides=[
            edge("deeming", "agent deemed tax accounting under s. 177(1.1)(a)", "is deemed to be collectible, charged or collected, as the case may be, by the registrant, and not by the person", "Transfers tax accounting to the electing agent for net tax and ss. 222/232."),
            edge("deeming", "agent threshold-amount shift under s. 177(1.1)(c)", "as if any consideration that became due to the person, or was paid to the person without having become due, in respect of the supply had become due to the registrant", "Attributes supplier's consideration to agent for s. 249(1)-(2) reporting-period thresholds."),
        ],
        quote="Where a registrant, in the course of a commercial activity of the registrant, acts as agent in making a supply (otherwise than by auction) on behalf of a person who is required to collect tax in respect of the supply otherwise than as a consequence of the application of paragraph (1)(d) and the registrant and the person jointly elect in prescribed form containing prescribed information,",
        def_links=["ITC-123-REGISTRANT", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-SUPPLY", "ITC-123-PERSON", "ITC-123-TAX", "ITC-123-PRESCRIBED", "ITC-123-AMOUNT", "ITC-123-CONSIDERATION"],
    ),
    rule(
        "ITC-177-1.1B", "177(1.1)", "177", "duty", "registrant and supplier",
        "Under paragraph 177(1.1)(b), where a registrant and supplier have made a joint election under s. 177(1.1), both are jointly and severally (or solidarily) liable for all Part IX obligations arising upon or as a consequence of (i) tax becoming collectible, (ii) failure to account for or pay net tax or s. 230.1 amounts reasonably attributable to the supply, (iii) improper/excess s. 231 or s. 232 deductions claimed in respect of the supply, (iv) failure to pay net tax underpayment or s. 230.1 amounts reasonably attributable to (iii), (v) bad-debt recovery where s. 231(1) deduction was claimed, or (vi) failure to account for or pay net tax or s. 230.1 amounts reasonably attributable to s. 231(3) bad-debt add-back.",
        conditions=[
            "joint election under s. 177(1.1) in prescribed form containing prescribed information is in effect",
            "underpayment/accounting-failure heads (ii), (iv), and (vi) are limited to amounts reasonably attributable to the supply, improper deduction, or bad-debt add-back",
        ],
        quote="(b) the registrant and the person are jointly and severally, or solidarily, liable for all obligations under this Part that arise upon or as a consequence of",
        def_links=["ITC-123-REGISTRANT", "ITC-123-PERSON", "ITC-123-TAX", "ITC-123-AMOUNT", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-177-1.11", "177(1.11)", "177", "definition", "the Act",
        "If a registrant acts as a billing agent of a supplier in charging and collecting consideration and tax payable without acting as agent in making the supply, the registrant is deemed to have acted as agent in making the supply for (a) s. 177(1.1) and (b) if a s. 177(1.1) election is made, any other provision referring to such an elected supply.",
        conditions=[
            "registrant acts as agent of a supplier in charging and collecting consideration and tax payable on a supply without acting as agent in making the supply",
        ],
        overrides=[
            edge("deeming", "billing agent deemed making-supply agent for s. 177(1.1)", "is deemed to have acted as agent of the supplier in making the supply for the purposes of (a) subsection (1.1);", "Extends s. 177(1.1) accounting election to billing agents."),
        ],
        quote="If a registrant acts as agent of a supplier in charging and collecting consideration and tax payable in respect of a supply made by the supplier but the registrant does not act as agent in making the supply, the registrant is deemed to have acted as agent of the supplier in making the supply",
        def_links=["ITC-123-REGISTRANT", "ITC-123-SUPPLIER", "ITC-123-CONSIDERATION", "ITC-123-TAX", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-177-1.12", "177(1.12)", "177", "permission", "registrant",
        "A registrant and a supplier who jointly made a s. 177(1.1) election may jointly revoke it in prescribed form containing prescribed information with respect to any supply made on or after the effective date specified in the revocation, deeming the election not to have been made for that supply.",
        conditions=[
            "registrant and supplier previously made a joint election under s. 177(1.1)",
            "joint revocation made in prescribed form containing prescribed information specifying an effective date",
        ],
        overrides=[
            edge("deeming", "revoked s. 177(1.1) election deemed not made", "is thereby deemed, for the purposes of this Part, not to have been made with respect to that supply", "Cancels s. 177(1.1) election prospectively from the revocation effective date."),
        ],
        quote="A registrant and a supplier who have jointly made an election under subsection (1.1) may, in prescribed form containing prescribed information, jointly revoke the election with respect to any supply made on or after the effective date specified in the revocation,",
        def_links=["ITC-123-REGISTRANT", "ITC-123-SUPPLIER", "ITC-123-PRESCRIBED", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-177-1.2", "177(1.2)", "177", "definition", "the Act",
        "Where a registrant auctioneer acting as auctioneer and agent for a principal in a commercial activity makes a supply by auction of tangible personal property on behalf of the principal, the supply is deemed for Part IX to be a taxable supply made by the auctioneer (not the principal), and the auctioneer is deemed (for Part IX other than s. 180) not to have supplied auction services to the principal in relation to that supply.",
        conditions=["registrant acts as auctioneer and agent in a commercial activity in making a supply by auction of TPP", "subject to s. 177(1.3) prescribed-property election exception"],
        overrides=[
            edge("deeming", "auctioneer deemed taxable supply of TPP", "is deemed, for the purposes of this Part, to be a taxable supply made by the auctioneer and not by the principal", "Makes auctioneer responsible for GST/HST on auctioned tangible personal property."),
            edge("deeming", "auctioneer deemed not to supply auction services to principal", "the auctioneer is deemed, for the purposes of this Part other than section 180, not to have made a supply to the principal of services", "Eliminates separate auction-service supply between auctioneer and principal (except for s. 180)."),
            edge("exception", "180", "for the purposes of this Part other than section 180", "Preserves s. 180 operation despite the no-service deeming."),
        ],
        quote="Where a registrant (in this subsection referred to as the “auctioneer”), acting as auctioneer and agent for another person (in this subsection referred to as the “principal”) in the course of a commercial activity of the auctioneer, makes on behalf of the principal a supply by auction of tangible personal property to a recipient,",
        def_links=["ITC-123-REGISTRANT", "ITC-123-PERSON", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-SUPPLY", "ITC-123-PERSONAL-PROPERTY", "ITC-123-PROPERTY", "ITC-123-RECIPIENT", "ITC-123-TAXABLE-SUPPLY", "ITC-123-SERVICE"],
    ),
    rule(
        "ITC-177-1.3", "177(1.3)", "177", "applicationGate", "the Act",
        "Subsection 177(1.2) does not apply to a particular auction supply of prescribed property (or related auctioneer services) where (a) the auctioneer makes it for another registrant and it would otherwise be a taxable supply by the principal, (b) auctioneer and principal jointly elect in prescribed form containing prescribed information, and (c) all or substantially all of the consideration for auction supplies on that day by the auctioneer for the principal is attributable to elected prescribed-property supplies.",
        conditions=[
            "(a) supply by auction of prescribed property for another registrant that would otherwise be a taxable supply by the principal",
            "(b) joint election in prescribed form containing prescribed information",
            "(c) all or substantially all consideration for the principal's auction supplies that day is from elected prescribed property",
        ],
        overrides=[
            edge("exception", "177(1.2)", "subsection (1.2) does not apply to the particular supply", "Opt-out from auctioneer deemed-supply rule for prescribed property."),
        ],
        quote="subsection (1.2) does not apply to the particular supply or to any supply made by the auctioneer to the principal of services relating to the particular supply.",
        def_links=["ITC-123-REGISTRANT", "ITC-123-SUPPLY", "ITC-123-PRESCRIBED", "ITC-123-PROPERTY", "ITC-123-TAXABLE-SUPPLY", "ITC-123-CONSIDERATION", "ITC-123-SERVICE"],
    ),
    rule(
        "ITC-177-2", "177(2)", "177", "definition", "the Act",
        "For Part IX other than ss. 148 and 249, where a prescribed registrant acting in a commercial activity supplies intangible personal property in respect of a product of an author, performing artist, painter, sculptor, or other artist on behalf of another person (EN/FR note: FR « à titre de mandataire » requires agency), (a) the other person is deemed not to have made the supply, (b) the registrant is deemed to have made it, and (c) the registrant is deemed not to have supplied a service to the other person in relation to it.",
        conditions=[
            "prescribed registrant acting in a commercial activity supplies intangible personal property of an artist on behalf of another person (FR: 'à titre de mandataire')",
        ],
        overrides=[
            edge("exception", "148", "For the purposes of this Part other than sections 148 and 249", "Does not alter small-supplier (s. 148) threshold (in eta-registration-filing)."),
            edge("exception", "249", "For the purposes of this Part other than sections 148 and 249", "Does not alter s. 249 reporting-period threshold."),
            edge("deeming", "artist deemed not to have made IP supply", "(a) the other person shall be deemed not to have made the supply to the recipient;", "Removes artist as supplier for Part IX (except ss. 148, 249)."),
            edge("deeming", "prescribed registrant deemed supplier of artist IP", "(b) the registrant shall be deemed to have made the supply to the recipient; and", "Shifts GST/HST collection on artist IP to prescribed collecting registrants."),
            edge("deeming", "prescribed registrant deemed not to supply service to artist", "(c) the registrant shall be deemed not to have made a supply to the other person of a service in relation to the supply to the recipient.", "Eliminates separate collection-service supply to artist."),
        ],
        quote="For the purposes of this Part other than sections 148 and 249, where a prescribed registrant, acting in the course of a commercial activity, makes a supply on behalf of another person of intangible personal property in respect of a product of an author, performing artist, painter, sculptor or other artist,",
        def_links=["ITC-123-PRESCRIBED", "ITC-123-REGISTRANT", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-SUPPLY", "ITC-123-PERSON", "ITC-123-PERSONAL-PROPERTY", "ITC-123-PROPERTY", "ITC-123-RECIPIENT", "ITC-123-SERVICE"],
    ),
    rule(
        "ITC-177.1-SOC", "177.1(1)", "177.1", "definition", "the Act",
        "In section 177.1, “collective society” means a collective society as defined in section 2 of the Copyright Act (outside this block) that is a registrant.",
        quote="In this section, collective society means a collective society, as defined in section 2 of the Copyright Act , that is a registrant.",
        def_links=["ITC-123-REGISTRANT"],
    ),
    rule(
        "ITC-177.1-COPY", "177.1(2)", "177.1", "definition", "the Act",
        "In section 177.1, the expressions “collecting body”, “eligible author”, “eligible maker”, and “eligible performer” have the same meanings as in section 79 of the Copyright Act (outside this block).",
        quote="In this section, the expressions collecting body , eligible author , eligible maker and eligible performer have the same meanings as in section 79 of the Copyright Act .",
    ),
    rule(
        "ITC-177.1-LEVY", "177.1(3)", "177.1", "definition", "the Act",
        "If a collecting body or collective society makes a taxable supply to an eligible author, eligible maker, eligible performer, or collective society that includes collecting or distributing the Copyright Act s. 82 private-copying levy, the consideration value for determining tax payable is deemed equal to A - B, where A is the consideration otherwise determined and B is the part exclusively attributable to the levy collection/distribution service.",
        conditions=[
            "supplier is a collecting body or collective society making a taxable supply to an eligible author/maker/performer or collective society",
            "supply includes collecting or distributing the Copyright Act s. 82 levy",
        ],
        overrides=[
            edge("deeming", "collective-society consideration reduced by levy service", "deemed to be equal to the amount determined by the formula: A – B", "Excludes the s. 82 Copyright Act levy collection/distribution fee from taxable consideration."),
        ],
        quote="the value of the consideration for the supply is, for the purpose of determining tax payable in respect of the supply, deemed to be equal to the amount determined by the formula: A – B",
        formula=sub(var("totalConsideration"), var("levyServiceConsideration")),
        def_links=["ITC-177.1-SOC", "ITC-177.1-COPY", "ITC-123-TAXABLE-SUPPLY", "ITC-123-PERSON", "ITC-123-SUPPLY", "ITC-123-SERVICE", "ITC-123-CONSIDERATION", "ITC-123-TAX", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-178.7-1", "178.7(1)", "178.7", "definition", "the Act",
        "For section 178.7, “specified service” means any service other than a service that (a) is (i) care, employment, or employment training of individuals with disabilities, (ii) employment placement for such individuals, or (iii) instruction to assist them in securing employment, AND (b) has a public sector body or government/municipality-established board, commission, or body as its recipient.",
        conditions=["excludes services meeting both (a)(i)-(iii) and (b) public-sector-body recipient"],
        quote="For the purposes of this section, specified service means any service, other than a service (a) that is (i) the care, employment or training for employment of individuals with disabilities,",
        def_links=["ITC-123-SERVICE", "ITC-123-INDIVIDUAL", "ITC-123-RECIPIENT", "ITC-123-PUBLIC-SECTOR-BODY", "ITC-123-GOVERNMENT", "ITC-123-MUNICIPALITY"],
    ),
    rule(
        "ITC-178.7-2", "178.7(2)", "178.7", "permission", "charity",
        "A charity may apply to the Minister in prescribed form containing prescribed information to be designated for the purposes of paragraph 1(d.1) of Part V.1 of Schedule V (outside this block) if (a) one of its main purposes is providing employment, employment training, employment placement services, or instructional services to assist individuals with disabilities in securing employment, and (b) it regularly supplies specified services performed in whole or in part by individuals with disabilities.",
        conditions=[
            "(a) one of the charity's main purposes is employment/training/placement/instruction for individuals with disabilities",
            "(b) regularly supplies specified services performed in whole or in part by individuals with disabilities",
        ],
        quote="A charity may apply to the Minister, in prescribed form containing prescribed information, to be designated for the purposes of paragraph 1(d.1) of Part V.1 of Schedule V if",
        def_links=["ITC-123-CHARITY", "ITC-123-MINISTER", "ITC-123-PRESCRIBED", "ITC-123-INDIVIDUAL", "ITC-123-SUPPLY", "ITC-178.7-1"],
    ),
    rule(
        "ITC-178.7-3", "178.7(3)", "178.7", "power", "Minister",
        "On application under s. 178.7(2), the Minister may by written notice designate the charity for para. 1(d.1) of Part V.1 of Schedule V (effective on the first day of a specified reporting period) if (a) satisfied conditions (2)(a) and (b) are met, and (b) no revocation under s. 178.7(4) pursuant to a charity request became effective in the 365-day period ending immediately before that effective day.",
        conditions=[
            "(a) Minister is satisfied conditions 178.7(2)(a) and (b) are met",
            "(b) no voluntary revocation under s. 178.7(4) became effective in the 365-day period ending immediately before the effective day",
        ],
        quote="On application by a charity under subsection (2), the Minister may, by notice in writing, designate the charity for the purposes of paragraph 1(d.1) of Part V.1 of Schedule V, effective on the first day of a reporting period specified in the notice, if",
        amounts=[("revocation cooldown period (days)", 365, 1)],
        def_links=["ITC-123-CHARITY", "ITC-123-MINISTER", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-178.7-4", "178.7(4)", "178.7", "power", "Minister",
        "The Minister may by written notice revoke a charity's s. 178.7 designation (effective on the first day of a specified reporting period) if (a) satisfied conditions (2)(a) and (b) are no longer met, or (b) the charity requests revocation in writing and the designation had not become effective in the 365-day period ending immediately before that effective day of revocation.",
        conditions=[
            "(a) Minister is satisfied conditions (2)(a)-(b) are no longer met, OR",
            "(b) charity requests revocation in writing AND the designation had not become effective in the 365-day period ending immediately before the effective day of revocation",
        ],
        quote="The Minister may, by notice in writing, revoke a designation of a charity, effective on the first day of a reporting period specified in the notice, if",
        amounts=[("minimum designation period before charity revocation (days)", 365, 1)],
        def_links=["ITC-123-MINISTER", "ITC-123-CHARITY", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-178.8-1", "178.8(1)", "178.8", "definition", "the Act",
        "In section 178.8, “specified supply” means a supply of goods that (a) are imported at any time after the supply is made, or (b) have been imported in circumstances where section 144 (outside this block) deems the supply made outside Canada.",
        quote="In this section, specified supply means a supply of goods that (a) are, at any time after the supply is made, imported; or (b) have been imported in circumstances in which section 144 deems the supply to have been made outside Canada.",
        def_links=["ITC-123-SUPPLY", "ITC-123-GOODS", "ITC-123-IMPORT"],
    ),
    rule(
        "ITC-178.8-2", "178.8(2)", "178.8", "definition", "the Act",
        "Subject to subsections 178.8(4) and (7), if a recipient of a specified supply of goods made outside Canada does not supply the goods outside Canada before release and the recipient or another person imported them for consumption, use, or supply by the recipient (“constructive importer”), the constructive importer is deemed to have imported the goods and any Division III tax paid or payable is deemed paid or payable by or on behalf of the constructive importer (not any other person).",
        conditions=[
            "subject to ss. 178.8(4) and (7), and scope exclusions in ss. 178.8(8) and (9)",
            "recipient of specified supply made outside Canada does not supply the goods outside Canada before release",
            "goods imported for consumption, use, or supply by the recipient",
        ],
        overrides=[
            edge("subjectTo", "178.8(4)", "Subject to subsections (4) and (7)", "Yields when registrant supplier and constructive importer make a s. 178.8(3) agreement."),
            edge("subjectTo", "178.8(7)", "Subject to subsections (4) and (7)", "Yields for rebate/abatement/refund purposes when constructive and specified importers make a s. 178.8(5) agreement."),
            edge("deeming", "constructive importer deemed importer of goods", "the constructive importer is deemed to have so imported the goods", "Deems the constructive importer to have imported the goods."),
            edge("deeming", "constructive importer deemed Division III tax payer", "any amount paid or payable as or on account of tax on the goods under Division III in respect of the importation is deemed to have been paid or payable, as the case may be, by or on behalf of the constructive importer and not by or on behalf of any other person.", "Allocates Division III import tax ITC entitlement to the constructive importer by default."),
        ],
        quote="Subject to subsections (4) and (7), if a recipient of a specified supply of goods made outside Canada does not, at any time before the release of the goods, supply the goods outside Canada",
        def_links=["ITC-123-RECIPIENT", "ITC-178.8-1", "ITC-123-GOODS", "ITC-123-RELEASE", "ITC-123-SUPPLY", "ITC-123-PERSON", "ITC-123-IMPORT", "ITC-123-AMOUNT", "ITC-123-TAX"],
    ),
    rule(
        "ITC-178.8-3", "178.8(3)", "178.8", "permission", "registrant",
        "If a registrant makes a taxable specified supply of goods outside Canada to a constructive importer and Division III tax is (absent s. 178.8(2)) paid or payable by or on behalf of the registrant, the registrant and recipient may at any time agree in prescribed form containing prescribed information to have subsection 178.8(4) apply.",
        conditions=[
            "registrant makes taxable specified supply of goods outside Canada to constructive importer",
            "absent s. 178.8(2), Division III tax is paid or payable by or on behalf of the registrant",
            "agreement in prescribed form containing prescribed information",
        ],
        quote="the registrant and the recipient may at any time agree, in prescribed form containing prescribed information, to have subsection (4) apply in respect of the supply and importation.",
        def_links=["ITC-123-REGISTRANT", "ITC-178.8-1", "ITC-178.8-2", "ITC-123-GOODS", "ITC-123-TAXABLE-SUPPLY", "ITC-123-RECIPIENT", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-PRESCRIBED", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-178.8-4A", "178.8(4)", "178.8", "definition", "the Act",
        "Under paragraph 178.8(4)(a), when a s. 178.8(3) agreement is entered into (and the constructive importer has not made a s. 178.8(5) agreement), the supply is deemed made in Canada: (i) for an individual constructive importer to whom goods are shipped to a Canadian destination, at the mail/courier address or specified carriage/common-carrier destination, and (ii) in any other case, at the place of release.",
        conditions=[
            "s. 178.8(3) agreement in place and no conflicting s. 178.8(5) agreement",
        ],
        overrides=[
            edge("deeming", "elected cross-border supply deemed made in Canada", "the supply is deemed to have been made in Canada", "Deems the cross-border goods supply made in Canada so the registrant charges GST/HST and claims the Division III ITC."),
        ],
        quote="(a) the supply is deemed to have been made in Canada (i) in the case of a constructive importer who is an individual to whom the goods are shipped to a destination in Canada",
        def_links=["ITC-123-REGISTRANT", "ITC-178.8-2", "ITC-123-GOODS", "ITC-123-SUPPLY", "ITC-123-INDIVIDUAL", "ITC-123-PERSON", "ITC-123-COURIER", "ITC-123-RELEASE", "ITC-123-AMOUNT", "ITC-123-TAX"],
    ),
    rule(
        "ITC-178.8-4B", "178.8(4)", "178.8", "definition", "the Act",
        "Under paragraph 178.8(4)(b), when a s. 178.8(3) agreement applies (with no s. 178.8(5) agreement and except if s. 155(1) non-arm's-length FMV rule applies), consideration for the supply is deemed equal to base consideration otherwise determined for Part IX plus any additional consideration (not otherwise included in that consideration) paid or required to be paid by the constructive importer to the registrant at a particular time for non-Part-IX duties/taxes (Customs Tariff, Excise Act 2001, SIMA, etc.), and despite section 168, tax on the additional consideration becomes payable at that particular time.",
        conditions=[
            "s. 178.8(3) agreement in place and no conflicting s. 178.8(5) agreement",
            "except if s. 155(1) applies",
            "additional consideration includes only amounts not otherwise included in the base consideration",
        ],
        overrides=[
            edge("exception", "155(1)", "except if subsection 155(1) applies", "Yields to s. 155(1) non-arm's-length FMV rule (outside this block)."),
            edge("notwithstanding", "168", "despite section 168", "Overrides s. 168 timing (in eta-charging-place-of-supply) for tax on additional customs/duty consideration."),
            edge("deeming", "elected cross-border supply consideration with duties/taxes", "the consideration for the supply is deemed to be equal to the amount otherwise determined for the purposes of this Part plus any amount", "Includes billed customs duties/taxes not already included in taxable consideration."),
        ],
        quote="(b) except if subsection 155(1) applies, the consideration for the supply is deemed to be equal to the amount otherwise determined for the purposes of this Part plus any amount (in this paragraph referred to as “additional consideration”)",
        formula=add(var("baseConsideration"), var("additionalConsideration")),
        def_links=["ITC-178.8-2", "ITC-123-CONSIDERATION", "ITC-123-SUPPLY", "ITC-123-AMOUNT", "ITC-123-REGISTRANT", "ITC-123-TAX", "ITC-123-GOODS"],
    ),
    rule(
        "ITC-178.8-4CD", "178.8(4)", "178.8", "definition", "the Act",
        "Under paragraphs 178.8(4)(c) and (d), when a s. 178.8(3) agreement applies (with no s. 178.8(5) agreement), (c) the registrant supplier is deemed to have imported the goods for supply in commercial activities, and (d) Division III tax paid or payable on the importation is deemed paid or payable by or on behalf of the registrant (not any other person), enabling the registrant's ITC.",
        conditions=[
            "registrant and constructive importer entered into a s. 178.8(3) agreement",
            "constructive importer has not entered into a s. 178.8(5) agreement for Division III tax on the importation",
        ],
        overrides=[
            edge("deeming", "registrant deemed commercial importer under s. 178.8(4)(c)", "the registrant is deemed to have imported the goods for the purpose of supply in the course of commercial activities of the registrant;", "Deems registrant to have imported the goods for commercial supply."),
            edge("deeming", "registrant deemed Division III tax payer under s. 178.8(4)(d)", "is deemed to have been paid or payable, as the case may be, by or on behalf of the registrant and not by or on behalf of any other person.", "Shifts Division III import tax ITC entitlement to the registrant supplier."),
        ],
        quote="(c) the registrant is deemed to have imported the goods for the purpose of supply in the course of commercial activities of the registrant; and (d) any amount paid or payable as or on account of tax on the goods under Division III",
        def_links=["ITC-178.8-2", "ITC-123-REGISTRANT", "ITC-123-IMPORT", "ITC-123-GOODS", "ITC-123-SUPPLY", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-PERSON"],
    ),
    rule(
        "ITC-178.8-5", "178.8(5)", "178.8", "permission", "person",
        "If a constructive importer is deemed importer under s. 178.8(2) while another person (“specified importer”) was identified as Customs Act s. 32 importer and (absent s. 178.8(2)) paid Division III tax, the constructive importer and specified importer may agree in writing to have subsection 178.8(7) apply to that amount (subject to s. 178.8(6)).",
        conditions=[
            "constructive importer deemed importer under s. 178.8(2)",
            "specified importer identified under Customs Act s. 32 and paid Division III tax (absent s. 178.8(2))",
            "not barred by s. 178.8(6) (s. 263.01 rebate exclusion)",
        ],
        quote="the constructive importer and the specified importer may agree in writing to have subsection (7) apply in respect of that amount.",
        def_links=["ITC-178.8-2", "ITC-123-GOODS", "ITC-123-PERSON", "ITC-123-IMPORT", "ITC-123-AMOUNT", "ITC-123-TAX"],
    ),
    rule(
        "ITC-178.8-6", "178.8(6)", "178.8", "applicationGate", "the Act",
        "Subsection 178.8(5) does not apply to any amount for which, because of section 263.01 (outside this block), the constructive importer would not be entitled to a rebate if the constructive importer had paid the Division III tax.",
        conditions=[
            "s. 263.01 would bar a rebate to the constructive importer had the constructive importer paid the Division III tax",
        ],
        overrides=[
            edge("exception", "178.8(5)", "Subsection (5) does not apply to any amount", "Bars s. 178.8(5) rebate-transfer agreement where s. 263.01 bars rebate."),
        ],
        quote="Subsection (5) does not apply to any amount in respect of which, because of section 263.01, the constructive importer of goods would not be entitled to a rebate referred to in that section",
        def_links=["ITC-178.8-2", "ITC-123-AMOUNT", "ITC-123-GOODS", "ITC-123-TAX"],
    ),
    rule(
        "ITC-178.8-7AB", "178.8(7)", "178.8", "definition", "the Act",
        "Under paragraphs 178.8(7)(a) and (b), when a s. 178.8(5) agreement is in effect (and no s. 178.8(3) agreement exists), (a) ss. 215.1(2)-(3) and 216(6)-(7) apply as if the specified importer had imported the goods and paid the tax, provided the specified importer issues a prescribed “tax adjustment note” (in prescribed form containing prescribed information, indicating the amount of the rebate, abatement, or refund) within a reasonable time after any rebate, abatement, or refund is granted, and (b) ss. 215.1(2)-(3) are read without subparagraphs (a)(i)-(ii) and paragraph (c).",
        conditions=[
            "constructive importer and specified importer entered into a s. 178.8(5) agreement",
            "constructive importer has not entered into a s. 178.8(3) agreement with the supplier",
            "specified importer issues a prescribed tax adjustment note indicating the rebate, abatement, or refund amount within a reasonable time",
        ],
        overrides=[
            edge("deeming", "specified importer treated as importer for Division III rebate/abatement/refund", "apply as if the specified importer and not the constructive importer were the person by whom the goods were imported", "Allows specified importer of record to claim Division III rebate/abatement/refund upon issuing a tax adjustment note."),
        ],
        quote="(a) subsections 215.1(2) and (3) and 216(6) and (7) apply as if the specified importer and not the constructive importer were the person by whom the goods were imported",
        def_links=["ITC-178.8-2", "ITC-123-GOODS", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-SUPPLIER", "ITC-123-PERSON", "ITC-123-IMPORT", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-178.8-7C", "178.8(7)", "178.8", "duty", "constructive importer",
        "Under paragraph 178.8(7)(c), on receiving a tax adjustment note indicating a rebate, abatement, or refund, (i) the amount is deemed recovered tax and (except for s. 232) the note is deemed a s. 232 credit note, (ii) the constructive importer must add the amount to net tax for the period of receipt to the extent previously included in an ITC (or to the extent the constructive importer is or was entitled to be compensated under a warranty for loss from those circumstances by receiving a supply of replacement parts or replacement property included in s. 5 of Schedule VII), and (iii) any excess Division VI rebate previously paid/applied must be repaid under s. 264 by the return due date (if registrant) or end of the following calendar month (otherwise).",
        conditions=[
            "s. 178.8(5) agreement in effect (no s. 178.8(3) agreement)",
            "constructive importer receives a tax adjustment note indicating a rebate, abatement, or refund amount",
            "(ii) recaptured to the extent previously included in an ITC or covered by entitlement to Schedule VII s. 5 warranty replacement goods; (iii) excess Division VI rebate repaid under s. 264",
        ],
        overrides=[
            edge("deeming", "rebated/abated/refunded amount deemed recovered tax", "the amount that is rebated, abated or refunded is deemed to have been payable as tax and to have been recovered by the constructive importer", "Deems rebated/abated/refunded amount to be recovered tax."),
            edge("deeming", "tax adjustment note deemed credit note", "the tax adjustment note is deemed to be a credit note referred to in that section received by the constructive importer", "Deems tax adjustment note to be a s. 232 credit note (except for s. 232 itself)."),
            edge("exception", "232", "except for the purposes of section 232", "Treats tax adjustment note as a credit note except for s. 232 itself."),
        ],
        quote="(c) if the constructive importer receives a tax adjustment note indicating the amount of a rebate, abatement or refund,",
        def_links=["ITC-178.8-2", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-CREDIT-NOTE", "ITC-123-REPORTING-PERIOD", "ITC-123-SUPPLY", "ITC-123-PROPERTY", "ITC-123-GOODS", "ITC-123-REGISTRANT"],
    ),
    rule(
        "ITC-178.8-8", "178.8(8)", "178.8", "applicationGate", "the Act",
        "Subject to subsection 178.8(9), subsections 178.8(2) to (7) apply for Part IX other than (a) Division III except ss. 215.1(2)-(3) and 216(6)-(7), (b) ss. 220.07, 236.3, and 273.1, (c) Schedule VII, and (d) the Non-Taxable Imported Goods (GST/HST) Regulations and Value of Imported Goods (GST/HST) Regulations.",
        overrides=[
            edge("subjectTo", "178.8(9)", "Subject to subsection (9)", "Further disapplied where s. 169(2), s. 180, or s. 211.23(1)(c)(i) applies."),
            edge("exception", "Division III", "other than (a) Division III except subsections 215.1(2) and (3) and 216(6) and (7);", "Carves out Division III (except ss. 215.1(2)-(3) and 216(6)-(7))."),
            edge("exception", "220.07", "(b) sections 220.07, 236.3 and 273.1;", "Carves out s. 220.07 (outside this block)."),
            edge("exception", "236.3", "(b) sections 220.07, 236.3 and 273.1;", "Carves out s. 236.3 (outside this block)."),
            edge("exception", "273.1", "(b) sections 220.07, 236.3 and 273.1;", "Carves out s. 273.1 (outside this block)."),
            edge("exception", "Schedule VII", "(c) Schedule VII;", "Carves out Schedule VII (outside this block)."),
        ],
        quote="Subject to subsection (9), subsections (2) to (7) apply for the purposes of this Part other than",
    ),
    rule(
        "ITC-178.8-9", "178.8(9)", "178.8", "applicationGate", "the Act",
        "Subsections 178.8(2) to (7) do not apply to goods imported in circumstances where subsection 169(2) applies or where section 180 or subparagraph 211.23(1)(c)(i) deems a person to have paid tax equal to Division III import tax.",
        conditions=[
            "goods imported in circumstances where s. 169(2) applies, or where s. 180 or s. 211.23(1)(c)(i) deems tax paid equal to Division III tax",
        ],
        overrides=[
            edge("exception", "178.8(2)", "Subsections (2) to (7) do not apply in respect of goods imported in circumstances in which subsection 169(2) applies", "Disapplies s. 178.8(2)."),
            edge("exception", "178.8(3)", "Subsections (2) to (7) do not apply in respect of goods imported in circumstances in which subsection 169(2) applies", "Disapplies s. 178.8(3)."),
            edge("exception", "178.8(4)", "Subsections (2) to (7) do not apply in respect of goods imported in circumstances in which subsection 169(2) applies", "Disapplies s. 178.8(4)."),
            edge("exception", "178.8(5)", "Subsections (2) to (7) do not apply in respect of goods imported in circumstances in which subsection 169(2) applies", "Disapplies s. 178.8(5)."),
            edge("exception", "178.8(6)", "Subsections (2) to (7) do not apply in respect of goods imported in circumstances in which subsection 169(2) applies", "Disapplies s. 178.8(6)."),
            edge("exception", "178.8(7)", "Subsections (2) to (7) do not apply in respect of goods imported in circumstances in which subsection 169(2) applies", "Disapplies s. 178.8(7)."),
        ],
        quote="Subsections (2) to (7) do not apply in respect of goods imported in circumstances in which subsection 169(2) applies or in which section 180 or subparagraph 211.23(1)(c)(i) deems a person to have paid tax",
        def_links=["ITC-180", "ITC-123-GOODS", "ITC-123-IMPORT", "ITC-123-PERSON", "ITC-123-TAX", "ITC-123-SUPPLY", "ITC-123-PROPERTY"],
    ),
    rule(
        "ITC-178.8-10", "178.8(10)", "178.8", "power", "Minister",
        "If a registrant and constructive importer enter into a s. 178.8(3) agreement for a previous importation, the Minister has, despite section 298 (normal assessment limitation period, outside this block), until four years after the agreement date to make any assessment, reassessment, or additional assessment to account for amounts payable or remittable under s. 178.8(4).",
        conditions=[
            "registrant and constructive importer enter into a s. 178.8(3) agreement in respect of a previous importation of goods",
        ],
        overrides=[
            edge("notwithstanding", "298", "despite section 298", "Extends assessment limitation to 4 years after a retroactive s. 178.8(3) agreement."),
        ],
        quote="the Minister has, despite section 298, until the day that is four years after the day on which the agreement under subsection (3) is entered into to make any assessment, reassessment or additional assessment",
        amounts=[("retroactive agreement assessment window (years)", 4, 1)],
        def_links=["ITC-178.8-2", "ITC-123-REGISTRANT", "ITC-123-GOODS", "ITC-123-MINISTER", "ITC-123-ASSESSMENT", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-180", "180", "180", "definition", "the Act",
        "For determining an ITC or s. 259/260 rebate of a particular person, where an unregistered non-resident (a)(i) supplies tangible personal property and delivers/makes it available in Canada before using it in Canada, or (a)(ii) transfers physical possession in Canada of non-resident-owned TPP to a registrant to supply a taxable commercial service in Canada to the non-resident, (b) paid Division III import tax or s. 179(1) drop-shipment tax, and (c) provides to the particular person evidence, satisfactory to the Minister, that the tax has been paid (EN/FR divergence: FR reads « remet à l’inscrit des documents », narrowing recipient to a registrant even though para. (a)(i) covers non-registrant s. 259/260 rebate claimants; broader EN text carried), then (d) the particular person is deemed to have paid equal tax at the time the non-resident paid it, and (e) in case (a)(ii), is deemed to have acquired the property exclusively for commercial activities.",
        conditions=[
            "non-resident is not registered under Subdivision D of Division V",
            "(a)(i) delivery/availability in Canada before non-resident use in Canada, OR (a)(ii) transfer of possession of non-resident TPP to registrant for taxable commercial service",
            "(b) non-resident paid Division III or s. 179(1) tax",
            "(c) non-resident provides to the particular person evidence, satisfactory to the Minister, that the tax has been paid (EN/FR divergence: FR says 'remet à l’inscrit des documents')",
        ],
        overrides=[
            edge("deeming", "recipient deemed tax paid on non-resident import/drop-shipment", "the particular person shall be deemed (d) to have paid, at the time the non-resident person paid that tax, tax in respect of a supply of the property to the particular person equal to that tax", "Flows through Division III or drop-shipment tax paid by an unregistered non-resident to the Canadian recipient/service-provider."),
            edge("deeming", "commercial-service registrant deemed exclusive commercial acquisition", "(e) in a case described in subparagraph (a)(ii), to have acquired the property for use exclusively in commercial activities of the particular person.", "Deems registrant receiving TPP for commercial service to have acquired it exclusively for commercial activities."),
        ],
        quote="For the purposes of determining an input tax credit of, or the amount of a rebate payable under section 259 or 260 to, a particular person, where a non-resident person who is not registered under Subdivision D of Division V",
        def_links=["ITC-123-AMOUNT", "ITC-123-PERSON", "ITC-123-NON-RESIDENT", "ITC-123-SUPPLY", "ITC-123-PERSONAL-PROPERTY", "ITC-123-PROPERTY", "ITC-123-REGISTRANT", "ITC-123-TAXABLE-SUPPLY", "ITC-123-COMMERCIAL-SERVICE", "ITC-123-TAX", "ITC-123-MINISTER", "ITC-123-EXCLUSIVE", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-180.01", "180.01", "180.01", "prohibition", "non-resident person",
        "If a particular person is deemed under paragraph 180(d) to have paid tax equal to tax paid by a non-resident person, then (a) subsection 232(3) (tax adjustment/credit notes, outside this block) does not apply to the tax paid by the non-resident, and (b) no portion of that tax may be rebated, refunded, remitted, or otherwise recovered by the non-resident under the ETA or any other Act of Parliament.",
        conditions=[
            "a particular person is deemed under paragraph 180(d) to have paid tax equal to tax paid by a non-resident person",
        ],
        overrides=[
            edge("exception", "232(3)", "subsection 232(3) does not apply in respect of the tax paid by the non-resident person", "Prevents double recovery by the non-resident once s. 180(d) flows the tax through."),
        ],
        quote="If, under paragraph 180(d), a particular person is deemed to have paid tax equal to the tax paid by a non-resident person, the following rules apply: (a) subsection 232(3) does not apply",
        def_links=["ITC-180", "ITC-123-PERSON", "ITC-123-TAX", "ITC-123-NON-RESIDENT"],
    ),

    # =====================================================================
    # Part E: Pointed-to Capital Personal Property & Passenger Vehicle / Aircraft ITCs (ss. 199, 201, 202)
    # =====================================================================
    rule(
        "ITC-199-1", "199(1)", "199", "applicationGate", "the Act",
        "Section 199 (capital personal property primary-use rule) does not apply in respect of (a) property of a registrant that is a financial institution or a prescribed registrant, or (b) a passenger vehicle or aircraft of an individual or partnership registrant (governed by s. 202).",
        conditions=[
            "(a) property of a financial institution or prescribed registrant, OR (b) passenger vehicle or aircraft of an individual or partnership registrant",
        ],
        overrides=[
            edge("exception", "199(2)", "This section does not apply in respect of", "Excludes financial institutions, prescribed registrants, and individual/partnership passenger vehicles & aircraft from s. 199(2)."),
            edge("exception", "199(3)", "This section does not apply in respect of", "Excludes FI/prescribed registrants and individual/partnership vehicles/aircraft from s. 199(3)."),
            edge("exception", "199(4)", "This section does not apply in respect of", "Excludes FI/prescribed registrants and individual/partnership vehicles/aircraft from s. 199(4)."),
        ],
        quote="This section does not apply in respect of (a) property of a registrant that is a financial institution or a prescribed registrant; or (b) a passenger vehicle or an aircraft of a registrant who is an individual or a partnership.",
        def_links=["ITC-123-PROPERTY", "ITC-123-REGISTRANT", "ITC-123-FI", "ITC-123-PRESCRIBED", "ITC-123-PASSENGER-VEHICLE", "ITC-123-INDIVIDUAL"],
    ),
    rule(
        "ITC-199-2A", "199(2)", "199", "prohibition", "registrant",
        "Under paragraph 199(2)(a), where a registrant (to whom s. 199 applies) acquires, imports, or brings into a participating province personal property for use as capital property, no tax payable on that acquisition, importation, or bringing in may be included in determining an ITC for any reporting period unless the property was acquired, imported, or brought in for use primarily in commercial activities.",
        conditions=[
            "s. 199 applies (not FI, prescribed registrant, or individual/partnership passenger vehicle or aircraft)",
            "capital personal property was not acquired, imported, or brought in for use primarily in commercial activities",
        ],
        overrides=[
            edge("exception", "169(1)", "the tax payable by the registrant in respect of the acquisition, importation or bringing in of the property shall not be included in determining an input tax credit", "All-or-nothing primary-use bar on capital personal property ITCs."),
        ],
        quote="(a) the tax payable by the registrant in respect of the acquisition, importation or bringing in of the property shall not be included in determining an input tax credit of the registrant for any reporting period unless the property was acquired, imported or brought in, as the case may be, for use primarily in commercial activities of the registrant; and",
        def_links=["ITC-123-REGISTRANT", "ITC-123-IMPORT", "ITC-123-PERSONAL-PROPERTY", "ITC-123-PARTICIPATING-PROV", "ITC-123-CAPITAL-PROPERTY", "ITC-123-TAX", "ITC-123-PROPERTY", "ITC-123-REPORTING-PERIOD", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-199-2B", "199(2)", "199", "definition", "the Act",
        "Under paragraph 199(2)(b), where a registrant (to whom s. 199 applies) acquires, imports, or brings into a participating province personal property for use as capital property primarily in commercial activities, the registrant is deemed for Part IX to have acquired, imported, or brought it in for use exclusively in commercial activities.",
        conditions=[
            "s. 199 applies and capital personal property acquired, imported, or brought in for use primarily in commercial activities",
        ],
        overrides=[
            edge("deeming", "primary-use capital personal property deemed exclusive commercial use", "the registrant is deemed, for the purposes of this Part, to have acquired, imported or brought in the property, as the case may be, for use exclusively in commercial activities of the registrant.", "Deems capital personal property meeting the primary-use test to be for exclusive commercial use."),
        ],
        quote="(b) where the registrant acquires, imports or brings in the property for use primarily in commercial activities of the registrant, the registrant is deemed, for the purposes of this Part, to have acquired, imported or brought in the property, as the case may be, for use exclusively in commercial activities of the registrant.",
        def_links=["ITC-123-REGISTRANT", "ITC-123-IMPORT", "ITC-123-PROPERTY", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-EXCLUSIVE"],
    ),
    rule(
        "ITC-199-3", "199(3)", "199", "definition", "the Act",
        "For Part IX, where a registrant who last acquired or imported personal property for use as capital property, but not for use primarily in commercial activities, begins at a particular time to use it as capital property primarily in commercial activities (except where the registrant becomes a registrant at the particular time), the registrant is deemed (a) to have received a supply by sale at that time and (b) except where exempt, to have paid tax equal to the property's basic tax content at that time.",
        conditions=[
            "s. 199 applies; personal property last acquired or imported for use as capital property but not for use primarily in commercial activities",
            "registrant begins at a particular time to use the property as capital property primarily in commercial activities",
            "except where the registrant becomes a registrant at the particular time",
        ],
        overrides=[
            edge("deeming", "beginning primary commercial use deemed acquisition by sale", "the registrant shall be deemed (a) to have received, at the particular time, a supply of the property by way of sale", "Deems receipt of supply by sale upon commencing primary commercial use."),
            edge("deeming", "beginning primary commercial use deemed tax paid equal to basic tax content", "(b) except where the supply is an exempt supply, to have paid, at the particular time, tax in respect of the supply equal to the basic tax content of the property at the particular time.", "Grants basic-tax-content ITC base upon commencing primary commercial use of capital personal property."),
        ],
        quote="where a registrant last acquired or imported personal property for use as capital property of the registrant but not for use primarily in commercial activities of the registrant and the registrant begins, at a particular time, to use the property as capital property primarily in commercial activities",
        def_links=["ITC-123-REGISTRANT", "ITC-123-IMPORT", "ITC-123-PERSONAL-PROPERTY", "ITC-123-CAPITAL-PROPERTY", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-SUPPLY", "ITC-123-PROPERTY", "ITC-123-SALE", "ITC-123-EXEMPT-SUPPLY", "ITC-123-TAX", "ITC-123-BTC-A"],
    ),
    rule(
        "ITC-199-4", "199(4)", "199", "prohibition", "registrant",
        "Where a registrant (to whom s. 199 applies) acquires, imports, or brings into a participating province an improvement to capital personal property, no tax payable on that improvement may be included in an ITC unless, when that tax becomes payable or is paid without having become payable, the capital property is used primarily in commercial activities (EN/FR note: FR uses affirmative structure « est incluse ... si », silent on failing case; shared meaning supports prohibition).",
        conditions=[
            "s. 199 applies; registrant acquires, imports, or brings into a participating province an improvement to capital personal property",
            "capital property is not used primarily in commercial activities when the improvement tax becomes payable or is paid without having become payable",
        ],
        overrides=[
            edge("exception", "169(1)", "tax payable by the registrant in respect of the acquisition, importation or bringing in shall not be included in determining an input tax credit", "Applies the primary-use gate to capital personal property improvements."),
        ],
        quote="Where a registrant acquires, imports or brings into a participating province an improvement to personal property that is capital property of the registrant, tax payable by the registrant in respect of the acquisition, importation or bringing in shall not be included in determining an input tax credit of the registrant unless,",
        def_links=["ITC-123-REGISTRANT", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV", "ITC-123-IMPROVEMENT", "ITC-123-PERSONAL-PROPERTY", "ITC-123-CAPITAL-PROPERTY", "ITC-123-TAX", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-199-5", "199(5)", "199", "definition", "the Act",
        "For subsections 199(2) and (3) and 200(2) and (3), where an individual registrant uses a musical instrument that is capital property in employment or in a business carried on by a partnership of which the individual is a member, that use is deemed to be use in commercial activities of the individual.",
        conditions=[
            "individual registrant uses a capital-property musical instrument in employment or in a business carried on by a partnership of which the individual is a member",
        ],
        overrides=[
            edge("deeming", "musical instrument employment/partnership use deemed commercial", "that use is deemed to be use in commercial activities of the individual.", "Allows employed/partner musicians to qualify capital musical instruments under ss. 199(2)-(3) and 200(2)-(3)."),
        ],
        quote="where an individual who is a registrant uses a musical instrument that is capital property of the individual in an employment of the individual or in a business carried on by a partnership of which the individual is a member, that use is deemed to be use in commercial activities of the individual.",
        def_links=["ITC-123-INDIVIDUAL", "ITC-123-REGISTRANT", "ITC-123-CAPITAL-PROPERTY", "ITC-123-BUSINESS", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-201", "201", "201", "definition", "the Act",
        "For determining a registrant's ITC on a passenger vehicle acquired, imported, or brought into a participating province as capital property in commercial activities, the tax payable is deemed to be the lesser of (a) actual tax payable and (b) (A × B) - C, where A is the tax that would be payable if the registrant acquired the vehicle at that time — (i) in that participating province (where bringing the vehicle into a participating province) or (ii) in Canada (in any other case) — for consideration equal to the applicable ITA s. 13(7)(g)-(i) capital cost ceiling (Reg. 7307(1)(b)/(1.1) read without description of B); B is (i) 100% minus the s. 259 specified percentage if deemed acquired under s. 199(3)/206(2)/(3) or brought into a participating province and the registrant was previously entitled to claim a s. 259 rebate in respect of the vehicle or any improvement to it, or (ii) 100% otherwise; and C is (i) prior vehicle/improvement ITCs when bringing into a participating province, or (ii) zero otherwise.",
        conditions=[
            "passenger vehicle acquired, imported, or brought into a participating province as capital property in commercial activities",
            "A is hypothetical tax on the ITA s. 13(7)(g)-(i) ceiling acquired (i) in that participating province (if bringing in) or (ii) in Canada (otherwise)",
            "B = 100% - s. 259 specified percentage when s. 199(3)/206(2)-(3) or bringing-in AND registrant was previously entitled to claim a s. 259 rebate on the vehicle or any improvement; otherwise 100%",
            "C = prior vehicle/improvement ITCs when bringing into a participating province; otherwise 0",
        ],
        overrides=[
            edge("deeming", "passenger-vehicle ITC tax capped at capital-cost ceiling", "the tax payable by the registrant in respect of the acquisition, importation or bringing in, as the case may be, of the vehicle is deemed to be the lesser of", "Caps ITC-eligible tax on passenger vehicles at the ITA s. 13(7)(g)-(i) capital cost ceiling."),
        ],
        quote="the tax payable by the registrant in respect of the acquisition, importation or bringing in, as the case may be, of the vehicle is deemed to be the lesser of (a) the tax that was payable by the registrant in respect of the acquisition, importation or bringing in, as the case may be, of the vehicle; and (b) the amount determined by the formula (A × B) - C",
        formula=lesser(var("actualVehicleTax"), sub(mul(var("ceilingTaxA"), var("netRebateFactorB")), var("priorVehicleItcsC"))),
        amounts=[("default B factor", 100, 100)],
        def_links=["ITC-199-3", "ITC-123-REGISTRANT", "ITC-123-PASSENGER-VEHICLE", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV", "ITC-123-CAPITAL-PROPERTY", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-TAX", "ITC-123-AMOUNT", "ITC-123-PROVINCE", "ITC-123-CONSIDERATION", "ITC-123-IMPROVEMENT"],
    ),
    rule(
        "ITC-202-1", "202(1)", "202", "prohibition", "registrant",
        "If consideration paid or payable by a registrant for an improvement to a passenger vehicle increases the vehicle's cost above the applicable ITA s. 13(7)(g)-(i) passenger-vehicle capital cost ceiling (Reg. 7307(1)(b)/(1.1) read without description of B), no tax calculated on that excess (excess(newVehicleCost, capitalCostCeiling)) may be included in determining an ITC for any reporting period.",
        conditions=[
            "consideration for passenger vehicle improvement pushes vehicle cost above the ITA s. 13(7)(g)-(i) capital cost ceiling",
            "typed formula models the disallowed excess cost base excess(newVehicleCost, capitalCostCeiling) on which tax is barred",
        ],
        overrides=[
            edge("exception", "169(1)", "the tax calculated on that excess shall not be included in determining an input tax credit of the registrant for any reporting period of the registrant.", "Bars ITCs on passenger-vehicle improvement costs exceeding the vehicle capital cost ceiling."),
        ],
        quote="If the consideration paid or payable by a registrant for an improvement to a passenger vehicle of the registrant increases the cost to the registrant of the vehicle to an amount that exceeds",
        formula=excess(var("newVehicleCost"), var("capitalCostCeiling")),
        def_links=["ITC-123-CONSIDERATION", "ITC-123-REGISTRANT", "ITC-123-IMPROVEMENT", "ITC-123-PASSENGER-VEHICLE", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-202-2", "202(2)", "202", "prohibition", "registrant",
        "Where an individual or partnership registrant acquires, imports, or brings into a participating province a passenger vehicle or aircraft as capital property, no tax payable (other than tax deemed payable under s. 202(4)) may be included in determining an ITC unless the vehicle or aircraft was acquired, imported, or brought in for use exclusively in commercial activities.",
        conditions=[
            "registrant is an individual or partnership; capital passenger vehicle or aircraft",
            "excludes tax deemed payable under s. 202(4)",
            "not acquired, imported, or brought in for use exclusively in commercial activities",
        ],
        overrides=[
            edge("exception", "169(1)", "shall not be included in determining an input tax credit of the registrant unless the vehicle or aircraft was acquired or imported, or brought in, as the case may be, by the registrant for use exclusively in commercial activities", "Requires exclusive commercial use for upfront ITC on individual/partnership vehicle or aircraft."),
        ],
        quote="Where a registrant who is an individual or a partnership acquires or imports a passenger vehicle or aircraft or brings it into a participating province for use as capital property of the registrant, the tax payable (other than tax deemed to be payable under subsection (4))",
        def_links=["ITC-123-REGISTRANT", "ITC-123-INDIVIDUAL", "ITC-123-IMPORT", "ITC-123-PASSENGER-VEHICLE", "ITC-123-PARTICIPATING-PROV", "ITC-123-CAPITAL-PROPERTY", "ITC-123-TAX", "ITC-123-EXCLUSIVE", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-202-3", "202(3)", "202", "prohibition", "registrant",
        "Where an individual or partnership registrant acquires, imports, or brings into a participating province an improvement to a capital passenger vehicle or aircraft, no tax payable on the improvement may be included in an ITC unless throughout the period from the later of original acquisition/importation and registration until the improvement tax becomes payable or is paid, the vehicle or aircraft was used exclusively in commercial activities.",
        conditions=[
            "individual or partnership registrant acquires, imports, or brings into a participating province an improvement to a capital passenger vehicle or aircraft",
            "vehicle or aircraft was not used exclusively in commercial activities throughout the period from the later of original acquisition/importation and becoming a registrant until improvement tax becomes payable or is paid",
        ],
        overrides=[
            edge("exception", "169(1)", "the tax payable by the registrant in respect of the improvement shall not be included in determining an input tax credit of the registrant unless", "Bars improvement ITCs on individual/partnership vehicle/aircraft unless continuously used exclusively in commercial activities."),
        ],
        quote="Where a registrant who is an individual or a partnership acquires, imports or brings into a participating province an improvement to a passenger vehicle or aircraft that is capital property of the registrant, the tax payable by the registrant in respect of the improvement shall not be included in determining an input tax credit",
        def_links=["ITC-123-REGISTRANT", "ITC-123-INDIVIDUAL", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV", "ITC-123-IMPROVEMENT", "ITC-123-PASSENGER-VEHICLE", "ITC-123-CAPITAL-PROPERTY", "ITC-123-TAX", "ITC-123-EXCLUSIVE", "ITC-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ITC-202-4A", "202(4)", "202", "definition", "the Act",
        "Notwithstanding subsections 202(2) and (3), where an individual or partnership registrant acquires or imports a capital passenger vehicle or aircraft not for exclusive commercial use and GST-only tax applies (s. 165(1), s. 212, s. 218, or s. 202(5) without s. 165(2) tax — subpara. A(i)), and no ITA s. 6(1)(e) or s. 15(1) benefit applies (subpara. B(ii)), the registrant is deemed (a) to have acquired the vehicle/aircraft on the last day of each taxation year ending after that time and (b) to have paid tax equal to (5/105) × CCA deducted for commercial activities under the Income Tax Act (EN/FR divergence: EN 'that was deducted' requires actual deduction vs. FR « applicable »; narrower EN reading carried).",
        conditions=[
            "individual or partnership registrant; capital passenger vehicle or aircraft acquired/imported (or s. 202(5) deemed) not for exclusive commercial use",
            "subpara. A(i): GST-only tax (5% sourced from s. 165(1), so C/D = 5/105)",
            "subpara. B(ii): no ITA s. 6(1)(e) or s. 15(1) benefit included in an individual's income for a year ending in the registrant's taxation year",
            "applies on the last day of each taxation year of the registrant ending after the acquisition/importation time",
            "EN/FR note: EN 'that was deducted' vs. FR 'applicable'",
        ],
        overrides=[
            edge("notwithstanding", "202(2)", "Notwithstanding subsections (2) and (3)", "Allows annual CCA-based ITC recovery despite s. 202(2) upfront bar."),
            edge("notwithstanding", "202(3)", "Notwithstanding subsections (2) and (3)", "Overrides s. 202(3) improvement bar."),
            edge("deeming", "annual deemed acquisition of non-exclusive vehicle/aircraft", "the registrant is deemed (a) to have acquired the vehicle or aircraft on the last day of each taxation year", "Deems acquisition on the last day of each taxation year ending after original acquisition."),
            edge("deeming", "annual CCA-based GST deemed paid under s. 202(4)(b)", "(b) to have paid, on that day, tax in respect of the acquisition of the vehicle or aircraft equal to the amount determined by the formula A × B", "Grants annual CCA-based 5/105 tax-fraction ITC on non-exclusive individual/partnership vehicle/aircraft."),
        ],
        quote="Notwithstanding subsections (2) and (3), where a registrant who is an individual or a partnership at any time acquires or imports a passenger vehicle or aircraft, or brings it into a participating province, for use as capital property of the registrant but not for use exclusively in commercial activities",
        formula=rate("5/105", var("ccaDeducted")),
        amounts=[("base percentage", 100, 100)],
        def_links=["ITC-123-REGISTRANT", "ITC-123-INDIVIDUAL", "ITC-123-IMPORT", "ITC-123-PASSENGER-VEHICLE", "ITC-123-PARTICIPATING-PROV", "ITC-123-CAPITAL-PROPERTY", "ITC-123-EXCLUSIVE", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-TAX", "ITC-123-TAXATION-YEAR", "ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-202-4B", "202(4)", "202", "definition", "the Act",
        "Under subparagraphs 202(4)(b) A(ii) to (iv), notwithstanding ss. 202(2)-(3), for non-exclusive individual/partnership capital passenger vehicles or aircraft where participating-province or prescribed tax applies (bringing in from non-participating province / s. 220.06 -> E/(100%+E); HST under s. 165(2)/212.1/218.1(1) -> (s. 165(1)+provRate)/(100%+s. 165(1)+provRate); any other case -> prescribed rate I/(100%+I)), the registrant is deemed to have acquired the vehicle/aircraft on the last day of each taxation year ending after that time and to have paid tax A × B (CCA deducted under B(ii), or nil under B(i)). Note: prose-only formula because the provincial or prescribed rate enters the denominator.",
        conditions=[
            "individual or partnership registrant; capital passenger vehicle or aircraft not for exclusive commercial use; applies on last day of each taxation year ending after that time",
            "subpara. A(ii): provincial-only tax E/(100%+E); A(iii): combined HST G/(100%+G); A(iv): prescribed rate I/(100%+I)",
            "prose-only formula: variable province/prescribed rate in denominator",
        ],
        overrides=[
            edge("notwithstanding", "202(2)", "Notwithstanding subsections (2) and (3)", "Participating-province/prescribed limbs of s. 202(4)."),
            edge("notwithstanding", "202(3)", "Notwithstanding subsections (2) and (3)", "Overrides s. 202(3)."),
            edge("deeming", "annual deemed acquisition (participating/prescribed vehicle/aircraft)", "the registrant is deemed (a) to have acquired the vehicle or aircraft on the last day of each taxation year", "Deems acquisition on the last day of each taxation year ending after that time."),
            edge("deeming", "annual CCA-based HST/prescribed tax deemed paid", "(b) to have paid, on that day, tax in respect of the acquisition of the vehicle or aircraft equal to the amount determined by the formula A × B", "Deems annual CCA-based HST or prescribed tax paid."),
        ],
        quote="(ii) in the case of the bringing into a participating province of the vehicle or aircraft from a non-participating prov­ince and in the case of an acquisition in respect of which tax under section 220.06 is payable, the amount determined by the formula E/F",
        amounts=[("base percentage", 100, 100)],
        def_links=["ITC-123-REGISTRANT", "ITC-123-INDIVIDUAL", "ITC-123-PASSENGER-VEHICLE", "ITC-123-CAPITAL-PROPERTY", "ITC-123-EXCLUSIVE", "ITC-123-COMMERCIAL-ACTIVITY", "ITC-123-TAXATION-YEAR", "ITC-123-PARTICIPATING-PROV", "ITC-123-PROVINCE", "ITC-123-TAX", "ITC-123-AMOUNT", "ITC-123-TAX-RATE", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-202-4-NIL", "202(4)", "202", "definition", "the Act",
        "Under subparagraph 202(4)(b) B(i), where an amount in respect of the passenger vehicle or aircraft is required by paragraph 6(1)(e) (automobile standby charge) or subsection 15(1) (shareholder benefit) of the Income Tax Act to be included in computing an individual's income for a taxation year ending in the registrant's taxation year, B is nil and the deemed tax paid under s. 202(4) is 0.",
        conditions=[
            "ITA s. 6(1)(e) or s. 15(1) amount included in an individual's income for a taxation year ending in the registrant's taxation year",
        ],
        overrides=[
            edge("notwithstanding", "202(2)", "Notwithstanding subsections (2) and (3)", "Shares s. 202(4) opening override over s. 202(2)."),
            edge("notwithstanding", "202(3)", "Notwithstanding subsections (2) and (3)", "Shares s. 202(4) opening override over s. 202(3)."),
        ],
        quote="(i) where an amount in respect of the vehicle or aircraft is required by paragraph 6(1)(e) or subsection 15(1) of the Income Tax Act to be included in computing the income of an individual for a taxation year of the individual ending in that taxation year of the registrant, nil, and",
        formula=lit(0),
        amounts=[("deemed tax when standby/shareholder benefit applies", 0, 1)],
        def_links=["ITC-123-AMOUNT", "ITC-123-INDIVIDUAL", "ITC-123-TAXATION-YEAR", "ITC-123-REGISTRANT"],
    ),
    rule(
        "ITC-202-5", "202(5)", "202", "definition", "the Act",
        "For subsection 202(4), where a registrant is deemed under section 203 (sale/change-in-use of passenger vehicle, outside this block) to have made a taxable supply of a passenger vehicle or aircraft, (a) the registrant is deemed to have acquired it at that time, and (b) tax is deemed payable at that time by the registrant.",
        conditions=[
            "registrant is deemed under s. 203 to have made a taxable supply of a passenger vehicle or aircraft",
        ],
        overrides=[
            edge("deeming", "s. 203 deemed acquisition for s. 202(4)", "(a) the registrant shall be deemed to have acquired the vehicle or aircraft at that time; and", "Deems acquisition of the vehicle/aircraft at that time for s. 202(4)."),
            edge("deeming", "s. 203 deemed tax payable for s. 202(4)", "(b) tax shall be deemed to be payable at that time by the registrant in respect of the vehicle or aircraft.", "Deems tax payable at that time for s. 202(4)."),
        ],
        quote="For the purpose of subsection (4), where at any time a registrant is deemed under section 203 to have made a taxable supply of a passenger vehicle or aircraft,",
        def_links=["ITC-123-REGISTRANT", "ITC-123-TAXABLE-SUPPLY", "ITC-123-PASSENGER-VEHICLE", "ITC-123-TAX"],
    ),

    # =====================================================================
    # Part F: Charities Net Tax & Restricted ITCs (s. 225.1) and SLFI SAM (s. 225.2)
    # =====================================================================
    rule(
        "ITC-225.1-1", "225.1(1)", "225.1", "definition", "the Act",
        "In section 225.1, “specified supply” means a taxable supply other than (a) a supply by way of sale of real property or capital property, (b) a supply deemed under s. 175.1, s. 181.1, or s. 183(5)/(6), (c) a supply to which s. 172(2) or s. 173(1) applies, and (d) a supply deemed under s. 177(1) or (1.2) to have been made by an agent.",
        conditions=[
            "excludes (a) sale of real/capital property, (b) ss. 175.1/181.1/183(5)-(6) deemed supplies, (c) ss. 172(2)/173(1) benefits/appropriations, and (d) ss. 177(1)/(1.2) agent supplies",
        ],
        quote="In this section, specified supply means a taxable supply other than (a) a supply by way of sale of real property or capital property;",
        def_links=["ITC-177-1E", "ITC-177-1.2", "ITC-123-TAXABLE-SUPPLY", "ITC-123-SUPPLY", "ITC-123-SALE", "ITC-123-REAL-PROPERTY", "ITC-123-CAPITAL-PROPERTY"],
    ),
    rule(
        "ITC-225.1-2", "225.1(2)", "225.1", "definition", "the Act",
        "Subject to subsection 225.1(7) (and unless elected out under s. 225.1(6) or designated under s. 178.7 per s. 225.1(11)), a registrant charity's net tax for a particular reporting period equals the positive or negative amount A - B, where A = 60% of tax collectible/collected on specified supplies + 100% of tax on real/capital property sales, s. 172(2)/173(1) supplies, and s. 177(1)/(1.1)/(1.2) agency supplies + 100% of mistaken tax collected (b.1) + s. 231(3)/232(3) real/capital property additions (c) + s. 238.1(4) additions (d); and B (each element claimed in the return under Division V filed for the particular reporting period) = 100% of restricted ITCs for the particular and preceding reporting periods (real property purchases, capital personal property, improvements, agent-sold TPP under s. 177(1.1)/(1.2), s. 180(e)/177 TPP) (a) + 60% of specified-supply s. 232(2)/234(2)-(3) deductions (b) + 60% of s. 232.01(5)(a)/232.02(4)(a) deductions (b.1) + 100% of s. 232(1) specified-supply mistaken-tax adjustments (b.2) + 100% of real/capital property s. 231(1)/232(3)/234 deductions (c) + 100% of unclaimed ITCs from prior reporting periods to which s. 225.1(2) did not apply (d).",
        conditions=[
            "registrant is a charity (not designated under s. 178.7 per s. 225.1(11) and no active s. 225.1(6) opt-out election)",
            "each deduction or ITC element in B(a), (b), (b.1), (b.2), (c), and (d) must be claimed in the return under Division V filed for the particular reporting period",
            "subject to double-counting and recovery restrictions in ss. 225.1(3), (4), (4.1)",
        ],
        overrides=[
            edge("subjectTo", "225.1(7)", "Subject to subsection (7)", "Subject to election filing rules in s. 225.1(7) (and opt-out in s. 225.1(6))."),
        ],
        quote="Subject to subsection (7), the net tax for a particular reporting period of a charity that is a registrant is equal to the positive or negative amount determined by the formula A - B",
        formula=sub(
            add(
                add(
                    add(rate("60/100", var("charitySpecSupplyTax")), var("charityFullTaxB")),
                    add(var("charityMistakenTaxB1"), var("charityRecaptureC")),
                ),
                var("charityAdd238_1D"),
            ),
            add(
                add(
                    add(var("charityCapitalRealItcsA"), rate("60/100", var("charitySpecDedB"))),
                    add(rate("60/100", var("charitySpecDedB1")), var("charityFull232_1DedB2")),
                ),
                add(var("charityCapitalRealDedC"), var("charityPriorNon225_1ItcsD")),
            ),
        ),
        amounts=[("charity specified-supply remittance rate", 60, 100)],
        def_links=["ITC-177-1E", "ITC-177-1.2", "ITC-180", "ITC-123-REPORTING-PERIOD", "ITC-123-CHARITY", "ITC-123-REGISTRANT", "ITC-123-AMOUNT", "ITC-123-TAX", "ITC-225.1-1", "ITC-123-SUPPLY", "ITC-123-SALE", "ITC-123-CAPITAL-PROPERTY", "ITC-123-REAL-PROPERTY", "ITC-123-PERSON", "ITC-123-PERSONAL-PROPERTY", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV", "ITC-123-IMPROVEMENT", "ITC-123-PROPERTY"],
    ),
    rule(
        "ITC-225.1-3", "225.1(3)", "225.1", "prohibition", "charity",
        "An amount must not be included in determining total A under subsection 225.1(2) for a charity's reporting period to the extent it was included in total A for a preceding reporting period.",
        conditions=["amount was already included in total A of s. 225.1(2) for a preceding reporting period of the charity"],
        overrides=[
            edge("exception", "225.1(2)", "An amount shall not be included in determining a total under the description of A in subsection (2)", "Prevents double-counting tax in charity net-tax total A."),
        ],
        quote="An amount shall not be included in determining a total under the description of A in subsection (2) for a reporting period of a charity to the extent that that amount was included in that total for a preceding reporting period of the charity.",
        def_links=["ITC-123-AMOUNT", "ITC-123-REPORTING-PERIOD", "ITC-123-CHARITY"],
    ),
    rule(
        "ITC-225.1-4", "225.1(4)", "225.1", "prohibition", "charity",
        "An amount must not be included in total B under subsection 225.1(2) for a charity's reporting period to the extent it was already claimed/included as an ITC or deduction in a preceding reporting period, unless (a) the charity was disentitled earlier solely for failing s. 169(4) documentary requirements before filing, and (b) if not disallowed by assessment, the charity reports the error in writing to the Minister at or before filing, and if reported less than three months before the s. 298(1) assessment limitation expires, pays the amount and interest to the Receiver General at or before filing.",
        conditions=[
            "exception requires both (a) prior disentitlement solely under s. 169(4), and (b) written error report (plus payment with interest if within 3 months of s. 298(1) limitation expiry)",
        ],
        overrides=[
            edge("exception", "225.1(2)", "An amount shall not be included in the total for B in the formula set out in subsection (2)", "Prevents double-claiming ITCs/deductions in charity net-tax total B."),
        ],
        quote="An amount shall not be included in the total for B in the formula set out in subsection (2) for a particular reporting period of a charity to the extent that the amount was claimed or included as an input tax credit or deduction",
        amounts=[("pre-limitation error-report threshold (months)", 3, 1)],
        def_links=["ITC-123-AMOUNT", "ITC-123-REPORTING-PERIOD", "ITC-123-CHARITY", "ITC-123-MINISTER", "ITC-123-MONTH"],
    ),
    rule(
        "ITC-225.1-4.1", "225.1(4.1)", "225.1", "prohibition", "charity",
        "An amount must not be included in total B under subsection 225.1(2) for a charity's reporting period to the extent that before period-end it (a) was included in an adjustment/refund/credit with a s. 232(3) credit note received or debit note issued, or (b) was otherwise rebated, refunded, remitted, or recovered under the ETA or any other Act of Parliament.",
        conditions=[
            "before period-end, amount was (a) included in a s. 232(3) credit/debit note adjustment, OR (b) otherwise rebated, refunded, remitted, or recovered under any Act of Parliament",
        ],
        overrides=[
            edge("exception", "225.1(2)", "An amount is not to be included in the total for B in the formula set out in subsection (2)", "Prevents claiming charity ITCs on tax already credited, rebated, or refunded."),
        ],
        quote="An amount is not to be included in the total for B in the formula set out in subsection (2) for a reporting period of a charity to the extent that, before the end of the period, the amount",
        def_links=["ITC-123-AMOUNT", "ITC-123-REPORTING-PERIOD", "ITC-123-CHARITY", "ITC-123-CREDIT-NOTE", "ITC-123-DEBIT-NOTE"],
    ),
    rule(
        "ITC-225.1-5", "225.1(5)", "225.1", "applicationGate", "the Act",
        "Sections 231 to 236 (bad debts, tax adjustments/credit notes, patronage dividends, net-tax deductions, and meals/entertainment recapture rules, outside this block) do not apply in determining a charity's net tax under subsection 225.1(2) except as otherwise provided in section 225.1.",
        overrides=[
            edge("exception", "231-236", "Sections 231 to 236 do not apply for the purpose of determining the net tax of a charity in accordance with subsection (2)", "Disapplies general net-tax adjustment sections 231-236 for charities on the s. 225.1(2) method."),
        ],
        quote="Sections 231 to 236 do not apply for the purpose of determining the net tax of a charity in accordance with subsection (2) except as otherwise provided in this section.",
        def_links=["ITC-123-CHARITY"],
    ),
    rule(
        "ITC-225.1-6", "225.1(6)", "225.1", "permission", "charity",
        "A charity that makes supplies outside Canada or zero-rated supplies in the ordinary course of a business, or all or substantially all of whose supplies are taxable supplies, may elect not to determine its net tax under subsection 225.1(2), in which case s. 225.1(2) does not apply for any reporting period during which the election is in effect.",
        conditions=[
            "charity makes supplies outside Canada or zero-rated supplies in ordinary course of business, OR all or substantially all of its supplies are taxable supplies",
        ],
        overrides=[
            edge("exception", "225.1(2)", "that subsection does not apply in respect of any reporting period of the charity during which the election is in effect.", "Allows qualifying charities to opt out of the 60% method and claim full regular ITCs."),
        ],
        quote="Where a charity that makes supplies outside Canada, or zero-rated supplies, in the ordinary course of a business or all or substantially all of whose supplies are taxable supplies elects not to determine its net tax in accordance with subsection (2),",
        def_links=["ITC-123-CHARITY", "ITC-123-SUPPLY", "ITC-123-ZERO-RATED", "ITC-123-BUSINESS", "ITC-123-TAXABLE-SUPPLY", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-225.1-7", "225.1(7)", "225.1", "duty", "charity",
        "A charity's opt-out election under s. 225.1(6) must (a) be filed in prescribed manner and form with prescribed information, (b) specify an effective day that is the first day of a reporting period, (c) remain in effect until a revocation takes effect, and (d) be filed (i) if the first effective period is a fiscal year, by the first day of the second fiscal quarter (or later day allowed by the Minister), or (ii) otherwise, by the return due date for that first reporting period (or later day allowed by the Minister).",
        conditions=["charity makes an election under s. 225.1(6)"],
        quote="An election under subsection (6) by a charity shall (a) be filed in prescribed manner with the Minister in prescribed form containing prescribed information;",
        def_links=["ITC-123-CHARITY", "ITC-123-PRESCRIBED", "ITC-123-MINISTER", "ITC-123-REPORTING-PERIOD", "ITC-123-FISCAL-YEAR", "ITC-123-FISCAL-QUARTER"],
    ),
    rule(
        "ITC-225.1-8", "225.1(8)", "225.1", "permission", "charity",
        "A charity may revoke a s. 225.1(6) opt-out election effective on the first day of a reporting period not earlier than one year after the election became effective, by filing a prescribed revocation notice with the Minister on or before the return due date for the last reporting period in which the election is in effect.",
        conditions=[
            "effective day is first day of a reporting period at least one year after election took effect",
            "prescribed notice filed with Minister by return due date for the last effective reporting period",
        ],
        quote="An election under subsection (6) by a charity may be revoked, effective on the first day of a reporting period of the charity, provided that that day is not earlier than one year after the election became effective",
        amounts=[("minimum opt-out election duration (years)", 1, 1)],
        def_links=["ITC-123-CHARITY", "ITC-123-REPORTING-PERIOD", "ITC-123-PRESCRIBED", "ITC-123-MINISTER"],
    ),
    rule(
        "ITC-225.1-9", "225.1(9)", "225.1", "prohibition", "charity",
        "Where a charity's s. 225.1(6) opt-out election takes effect on a day, any unclaimed ITC (or s. 232(3)/234(2) specified-supply deduction) from a reporting period ending before that day may not be claimed in a later reporting period except to the extent the charity was entitled to include it in total B of s. 225.1(2) for a pre-election period.",
        conditions=[
            "charity's s. 225.1(6) opt-out election becomes effective on a day",
            "ITC or s. 232(3)/234(2) specified-supply deduction arose in a reporting period ending before that day and was not claimed in any pre-election return",
            "exception: allowed to the extent includible in total B of s. 225.1(2) for a reporting period ending before that day",
        ],
        overrides=[
            edge("exception", "169(1)", "shall not be claimed by the charity in a return for a reporting period ending after that day", "Prevents retroactively claiming barred pre-election ITCs after opting out of s. 225.1(2)."),
        ],
        quote="Where an election under subsection (6) by a charity becomes effective on a day, an amount (a) that is an input tax credit of the charity,",
        def_links=["ITC-123-CHARITY", "ITC-123-AMOUNT", "ITC-225.1-1", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-225.1-10", "225.1(10)", "225.1", "permission", "charity",
        "Where a charity is a prescribed person for s. 259(12) during a reporting period, any ITC it is entitled to claim in a return for that period may be determined under Part V.1 of the Streamlined Accounting (GST/HST) Regulations as if it had made a valid s. 227 election in effect at all times while the charity is a prescribed person.",
        conditions=[
            "charity is a prescribed person for s. 259(12) during the reporting period",
        ],
        overrides=[
            edge("deeming", "prescribed charity treated as holding valid s. 227 streamlined election", "as if the charity had made a valid election under section 227 that is in effect at all times while the charity is a prescribed person.", "Allows Part V.1 streamlined ITC calculation without a separate s. 227 election."),
        ],
        quote="any input tax credit that the charity is entitled to claim in a return for that reporting period may be determined in accordance with Part V.1 of the Streamlined Accounting (GST/HST) Regulations",
        def_links=["ITC-123-CHARITY", "ITC-123-PRESCRIBED", "ITC-123-REPORTING-PERIOD"],
    ),
    rule(
        "ITC-225.1-11", "225.1(11)", "225.1", "applicationGate", "the Act",
        "Section 225.1 does not apply to a charity that is designated under section 178.7.",
        conditions=["charity is designated under section 178.7"],
        overrides=[
            edge("exception", "225.1(2)", "This section does not apply to a charity that is designated under section 178.7.", "Disapplies s. 225.1(2) for s. 178.7 designated charities."),
            edge("exception", "225.1(3)", "This section does not apply to a charity that is designated under section 178.7.", "Disapplies s. 225.1(3)."),
            edge("exception", "225.1(4)", "This section does not apply to a charity that is designated under section 178.7.", "Disapplies s. 225.1(4)."),
            edge("exception", "225.1(4.1)", "This section does not apply to a charity that is designated under section 178.7.", "Disapplies s. 225.1(4.1)."),
            edge("exception", "225.1(5)", "This section does not apply to a charity that is designated under section 178.7.", "Disapplies s. 225.1(5)."),
            edge("exception", "225.1(6)", "This section does not apply to a charity that is designated under section 178.7.", "Disapplies s. 225.1(6)."),
            edge("exception", "225.1(9)", "This section does not apply to a charity that is designated under section 178.7.", "Disapplies s. 225.1(9)."),
            edge("exception", "225.1(10)", "This section does not apply to a charity that is designated under section 178.7.", "Disapplies s. 225.1(10)."),
        ],
        quote="This section does not apply to a charity that is designated under section 178.7.",
        def_links=["ITC-123-CHARITY"],
    ),
    rule(
        "ITC-225.2-1", "225.2(1)", "225.2", "definition", "the Act",
        "For Part IX, a financial institution is a “selected listed financial institution” throughout a reporting period in a fiscal year ending in its taxation year if it is (a) a listed financial institution described in s. 149(1)(a)(i)-(x) during the taxation year, AND (b) a prescribed financial institution throughout the reporting period.",
        conditions=[
            "(a) listed financial institution under s. 149(1)(a)(i)-(x) during the taxation year",
            "(b) prescribed financial institution throughout the reporting period",
        ],
        quote="For the purposes of this Part, a financial institution is a selected listed financial institution throughout a reporting period in a fiscal year that ends in a taxation year of the financial institution if",
        def_links=["ITC-123-FI", "ITC-123-REPORTING-PERIOD", "ITC-123-FISCAL-YEAR", "ITC-123-TAXATION-YEAR", "ITC-123-LFI", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-225.2-2", "225.2(2)", "225.2", "duty", "selected listed financial institution",
        "In determining net tax for a reporting period in a fiscal year ending in a taxation year of a prescribed-class selected listed financial institution, the SLFI must add all positive amounts and may deduct all negative amounts determined for each participating province by the special attribution method (SAM) formula [(A - B) × C × (D / E)] - F + G, where A is total federal GST (other than a prescribed amount of tax) payable under s. 165(1)/212/218/218.01, notional s. 150-exempt tax, or s. 225.2(4) elected cost tax; B is federal ITCs claimed/notional (excluding ITCs on prescribed A(a) tax); C is the SLFI's prescribed provincial percentage for the taxation year; D is the participating province's tax rate; E is the s. 165(1) 5% rate (so D / E = 20 × D); F is the total of (a) provincial HST (other than a prescribed amount of tax) under s. 165(2) in respect of supplies made in the participating province to the FI or under s. 212.1 calculated at the tax rate for the participating province that (i) became payable/paid during the particular period or a preceding period (within 2 years after the fiscal year containing the other period AND while the FI was an SLFI throughout that other period), (ii) were not included in determining any s. 225.2(2) adjustment for any other reporting period, and (iii) are claimed in the return under Division V filed for the particular period, plus (b) s. 225.2(4) elected provincial cost tax; and G is prescribed positive/negative adjustments.",
        conditions=[
            "selected listed financial institution of a prescribed class",
            "A(a) and F(a) exclude prescribed amounts of tax; F(a) covers only s. 165(2) tax on supplies made in the participating province to the FI and s. 212.1 tax calculated at the participating province's tax rate",
            "F(a)(i)(B) prior-period amounts qualify ONLY if BOTH (I) the particular period ends within 2 years after the end of the fiscal year including the other period AND (II) the FI was an SLFI throughout that other period",
            "F(a)(ii) amounts were not included in determining s. 225.2(2) amounts for any other reporting period",
            "F(a)(iii) amounts are claimed in the return under Division V filed for the particular reporting period",
            "E = s. 165(1) 5% rate (5/100), so D / E equals 20 × D in the typed formula",
            "subject to exclusions in s. 225.2(3) and documentary rules in s. 225.2(7)",
        ],
        quote="the financial institution shall add all positive amounts, and may deduct all negative amounts, each of which is determined, for a participating province, by the formula [(A - B) × C × (D/E)] - F + G",
        formula=add(
            sub(
                mul(
                    mul(sub(var("slfiFedTaxA"), var("slfiFedItcsB")), var("slfiProvPctC")),
                    rate("20/1", var("slfiProvRateD")),
                ),
                var("slfiProvTaxF"),
            ),
            var("slfiPrescribedG"),
        ),
        amounts=[("F prior-period lookback window (years)", 2, 1)],
        def_links=["ITC-123-REPORTING-PERIOD", "ITC-123-FISCAL-YEAR", "ITC-123-TAXATION-YEAR", "ITC-123-SLFI", "ITC-123-PRESCRIBED", "ITC-123-FI", "ITC-123-AMOUNT", "ITC-123-PARTICIPATING-PROV", "ITC-123-TAX", "ITC-123-SUPPLY", "ITC-123-PERSON", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-EMPLOYEE", "ITC-123-FINANCIAL-SERVICE", "ITC-123-TAX-RATE"],
    ),
    rule(
        "ITC-225.2-3", "225.2(3)", "225.2", "prohibition", "selected listed financial institution",
        "In determining a s. 225.2(2) SAM adjustment, (a) tax deemed paid under ss. 171(1), 171.1(2), 206(2)-(3), or 208(2)-(3) must be excluded from A and F, (b) ITCs on those taxes and s. 193(1)-(2) ITCs must be excluded from B, and (c) no tax on inputs acquired, imported, or brought in otherwise than in the course of a s. 141.01(1) endeavour may be included.",
        conditions=["determining a s. 225.2(2) adjustment of an SLFI"],
        overrides=[
            edge("exception", "225.2(2)", "shall be excluded from the totals for A and F in the formula in subsection (2)", "Removes non-SAM deemed taxes, s. 193 ITCs, and non-endeavour inputs from s. 225.2(2)."),
        ],
        quote="In determining an amount that a selected listed financial institution is required to add or may deduct under subsection (2) in determining its net tax,",
        def_links=["ITC-123-AMOUNT", "ITC-123-SLFI", "ITC-123-TAX", "ITC-123-FI", "ITC-123-PROPERTY", "ITC-123-SERVICE", "ITC-123-IMPORT", "ITC-123-PARTICIPATING-PROV", "ITC-123-SUPPLY", "ITC-141.01-1"],
    ),
    rule(
        "ITC-225.2-4", "225.2(4)", "225.2", "permission", "selected listed financial institution",
        "If a non-prescribed person (and not of a prescribed class) and an SLFI have jointly made a s. 150 closely-related-group election, the SLFI may elect in prescribed form containing prescribed information to have paragraph A(c) of s. 225.2(2) apply to every s. 150(1) supply from that person while the election is in effect.",
        conditions=[
            "other person is not a prescribed person or a person of a prescribed class",
            "other person and SLFI have jointly made a s. 150 election",
            "election made in prescribed form containing prescribed information",
        ],
        quote="the financial institution may make an election, in prescribed form containing prescribed information, to have paragraph (c) of the description of A in subsection (2) apply",
        def_links=["ITC-123-PERSON", "ITC-123-PRESCRIBED", "ITC-123-SLFI", "ITC-123-FI", "ITC-123-SUPPLY"],
    ),
    rule(
        "ITC-225.2-6", "225.2(6)", "225.2", "definition", "the Act",
        "An SLFI's election under s. 225.2(4) is effective from the day specified in the election until the earliest of (a) cessation of the joint s. 150 election, (b) the effective date of revocation under s. 225.2(6.1), (c) the day the supplier becomes a prescribed person/class for s. 225.2(4), and (d) the day the financial institution ceases to be an SLFI.",
        conditions=["SLFI has made an election under s. 225.2(4)"],
        quote="An election made under subsection (4) by a selected listed financial institution in respect of supplies made by a person to the financial institution shall be effective for the period beginning on the day specified in the election and ending on the earliest of",
        def_links=["ITC-123-SLFI", "ITC-123-SUPPLY", "ITC-123-PERSON", "ITC-123-FI", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-225.2-6.1", "225.2(6.1)", "225.2", "permission", "selected listed financial institution",
        "An SLFI that made a s. 225.2(4) election may revoke it in prescribed form containing prescribed information effective on a specified day that is at least 365 days after the election became effective.",
        conditions=["SLFI has made a s. 225.2(4) election", "revocation in prescribed form containing prescribed information specifying a day at least 365 days after the election's effective day"],
        quote="A selected listed financial institution that has made an election under subsection (4) may revoke the election, in prescribed form containing prescribed information, effective on the day specified in the revocation, which day is at least 365 days after the day on which the election becomes effective.",
        amounts=[("minimum s. 225.2(4) election duration (days)", 365, 1)],
        def_links=["ITC-123-SLFI", "ITC-123-PRESCRIBED"],
    ),
    rule(
        "ITC-225.2-6.2", "225.2(6.2)", "225.2", "duty", "selected listed financial institution",
        "If an SLFI makes a s. 225.2(4) election in respect of supplies from another SLFI, it must notify the other SLFI in a manner satisfactory to the Minister (a) of the election and its effective day on or before that day (or later day allowed by the Minister), and (b) of the cessation day if the election ceases to be effective, on or before that day (or later day allowed by the Minister).",
        conditions=["particular SLFI made a s. 225.2(4) election in respect of supplies made by another SLFI"],
        quote="the particular financial institution shall, in a manner satisfactory to the Minister, (a) notify the other financial institution of the election and of the day it becomes effective",
        def_links=["ITC-123-SLFI", "ITC-123-SUPPLY", "ITC-123-FI", "ITC-123-MINISTER"],
    ),
    rule(
        "ITC-225.2-7", "225.2(7)", "225.2", "applicationGate", "the Act",
        "For section 225.2, subsections 169(4) and (5) (ITC documentary evidence and Minister's waiver) and 223(2) (supplier disclosure on request, outside this block) apply to any amount included in description F of s. 225.2(2) as if that amount were an input tax credit.",
        overrides=[
            edge("deeming", "s. 225.2(2) element F treated as ITC for ss. 169(4)-(5) and 223(2)", "apply with respect to any amount that is included in the description of F in subsection (2) as if that amount were an input tax credit.", "Extends s. 169(4)-(5) documentary requirements to provincial HST claimed in F of the SLFI SAM formula."),
        ],
        quote="For the purposes of this section, subsections 169(4) and (5) and 223(2) apply with respect to any amount that is included in the description of F in subsection (2) as if that amount were an input tax credit.",
        def_links=["ITC-123-AMOUNT"],
    ),
    rule(
        "ITC-225.2-9", "225.2(9)", "225.2", "power", "Governor in Council",
        "The Governor in Council may make regulations (a) requiring any person or class to provide information required for an SLFI to determine an element of a formula in s. 225.2(2), s. 237(5), or any other provision of Part IX or a regulation made under Part IX, with compliance measures and joint/several (solidary) liability or penalties, (b) allowing return-filing elections and revocations with compliance measures and joint/several liability or penalties, or (c) requiring an SLFI to register under Subdivision D or deeming an SLFI to be a registrant.",
        quote="The Governor in Council may make regulations (a) requiring any person or any class of persons to provide to a person any information that is required to allow a selected listed financial institution to determine the value of an element of a formula",
        def_links=["ITC-123-PERSON", "ITC-123-SLFI", "ITC-123-REGISTRANT"],
    ),
]


COMBOS = [
    ("ITC-141-5", "141(1)", "exception"),
    ("ITC-141.01-6", "141.01(2)", "notwithstanding"),
    ("ITC-141.01-7", "141.01(2)", "exception"),
    ("ITC-169-1", "170(1)", "subjectTo"),
    ("ITC-169-1", "170(2)", "subjectTo"),
    ("ITC-169-1", "169(3)", "subjectTo"),
    ("ITC-169-1", "169(4)", "subjectTo"),
    ("ITC-169-1", "199(2)", "subjectTo"),
    ("ITC-169-1", "201", "subjectTo"),
    ("ITC-169-1", "202(2)", "subjectTo"),
    ("ITC-169-1", "225.1(2)", "subjectTo"),
    ("ITC-169-3", "169(1)", "exception"),
    ("ITC-169-4", "169(1)", "exception"),
    ("ITC-169-5", "169(4)", "exception"),
    ("ITC-170-1A", "169(1)", "exception"),
    ("ITC-170-1A1", "169(1)", "exception"),
    ("ITC-170-1B", "169(1)", "exception"),
    ("ITC-170-1C", "169(1)", "exception"),
    ("ITC-170-2", "169(1)", "exception"),
    ("ITC-171-5", "171(1)", "exception"),
    ("ITC-171-5", "171(3)", "exception"),
    ("ITC-172-3", "172(1)", "exception"),
    ("ITC-172-3", "172(2)", "exception"),
    ("ITC-173-3A", "173(1)", "notwithstanding"),
    ("ITC-175-2", "175(1)", "exception"),
    ("ITC-177-1.3", "177(1.2)", "exception"),
    ("ITC-178.8-2", "178.8(4)", "subjectTo"),
    ("ITC-178.8-2", "178.8(7)", "subjectTo"),
    ("ITC-178.8-6", "178.8(5)", "exception"),
    ("ITC-178.8-8", "178.8(9)", "subjectTo"),
    ("ITC-178.8-9", "178.8(2)", "exception"),
    ("ITC-178.8-9", "178.8(7)", "exception"),
    ("ITC-199-1", "199(2)", "exception"),
    ("ITC-199-2A", "169(1)", "exception"),
    ("ITC-202-1", "169(1)", "exception"),
    ("ITC-202-2", "169(1)", "exception"),
    ("ITC-202-4A", "202(2)", "notwithstanding"),
    ("ITC-202-4A", "202(3)", "notwithstanding"),
    ("ITC-225.1-3", "225.1(2)", "exception"),
    ("ITC-225.1-4", "225.1(2)", "exception"),
    ("ITC-225.1-6", "225.1(2)", "exception"),
    ("ITC-225.1-11", "225.1(2)", "exception"),
    ("ITC-225.2-3", "225.2(2)", "exception"),
]


EVALUATOR = """
-- Worked evaluation helpers and golden fact patterns (Layer 2)
def d (n : Int) : Amount := Amount.ofInt n
def pct (n : Int) : Amount := ⟨n, 100⟩
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

def generalItc (taxPayable commercialPct : Amount) : Amount :=
  evalExpr [("taxPayableOrPaid", taxPayable), ("commercialUsePct", commercialPct)] (ruleFormula rule_ITC_169_1)

def improvementTaxPart (totalTax acbPct : Amount) : Amount :=
  evalExpr [("totalTaxPayable", totalTax), ("acbInclusionPct", acbPct)] (ruleFormula rule_ITC_169_1_1B)

def nonImprovementTaxPart (totalTax acbPct : Amount) : Amount :=
  evalExpr [("totalTaxPayable", totalTax), ("acbInclusionPct", acbPct)] (ruleFormula rule_ITC_169_1_1C)

def basicTaxContentA (taxTotalA recoverableB fmvRatio : Amount) : Amount :=
  evalExpr [("btcTaxTotalA", taxTotalA), ("btcRecoverableB", recoverableB), ("fmvToCostRatio", fmvRatio)] (ruleFormula rule_ITC_123_BTC_A)

def benefitTaxNonPart (benefit reimb : Amount) : Amount :=
  evalExpr [("benefitAmount", benefit), ("reimbursements", reimb)] (ruleFormula rule_ITC_173_1D_NONPART)

def allowanceTaxGst (allowance : Amount) : Amount :=
  evalExpr [("allowanceAmount", allowance)] (ruleFormula rule_ITC_174_NONPART)

def reimbursementTax (workerTax reimbPct actPct : Amount) : Amount :=
  evalExpr [("workerTaxPaid", workerTax), ("reimbursedPct", reimbPct), ("personActivitiesPct", actPct)] (ruleFormula rule_ITC_175_1)

def containerTaxGst (consid : Amount) : Amount :=
  evalExpr [("containerConsideration", consid)] (ruleFormula rule_ITC_176_1_NONPART)

def nonArmsLengthCap (consid fmv : Amount) : Amount :=
  evalExpr [("considerationPaid", consid), ("fairMarketValue", fmv)] (ruleFormula rule_ITC_176_2)

def collectiveSocietyConsideration (total levySvc : Amount) : Amount :=
  evalExpr [("totalConsideration", total), ("levyServiceConsideration", levySvc)] (ruleFormula rule_ITC_177_1_LEVY)

def importAgreementConsideration (base addl : Amount) : Amount :=
  evalExpr [("baseConsideration", base), ("additionalConsideration", addl)] (ruleFormula rule_ITC_178_8_4B)

def passengerVehicleTaxCap (actual ceilingA factorB priorC : Amount) : Amount :=
  evalExpr [("actualVehicleTax", actual), ("ceilingTaxA", ceilingA), ("netRebateFactorB", factorB), ("priorVehicleItcsC", priorC)] (ruleFormula rule_ITC_201)

def vehicleImprovementExcess (newCost ceiling : Amount) : Amount :=
  evalExpr [("newVehicleCost", newCost), ("capitalCostCeiling", ceiling)] (ruleFormula rule_ITC_202_1)

def nonExclusiveVehicleTaxGst (cca : Amount) : Amount :=
  evalExpr [("ccaDeducted", cca)] (ruleFormula rule_ITC_202_4A)

def charityNetTax (specTax fullTaxB mistB1 recapC addD capItcA specDedB specDedB1 fullDedB2 capDedC priorItcD : Amount) : Amount :=
  evalExpr [
    ("charitySpecSupplyTax", specTax),
    ("charityFullTaxB", fullTaxB),
    ("charityMistakenTaxB1", mistB1),
    ("charityRecaptureC", recapC),
    ("charityAdd238_1D", addD),
    ("charityCapitalRealItcsA", capItcA),
    ("charitySpecDedB", specDedB),
    ("charitySpecDedB1", specDedB1),
    ("charityFull232_1DedB2", fullDedB2),
    ("charityCapitalRealDedC", capDedC),
    ("charityPriorNon225_1ItcsD", priorItcD)
  ] (ruleFormula rule_ITC_225_1_2)

def slfiSamAdjustment (fedTaxA fedItcsB provPctC provRateD provTaxF prescG : Amount) : Amount :=
  evalExpr [
    ("slfiFedTaxA", fedTaxA),
    ("slfiFedItcsB", fedItcsB),
    ("slfiProvPctC", provPctC),
    ("slfiProvRateD", provRateD),
    ("slfiProvTaxF", provTaxF),
    ("slfiPrescribedG", prescG)
  ] (ruleFormula rule_ITC_225_2_2)

"""

GOLDEN = [
    # FP1: s. 169(1) general ITC — $1,000 tax at 75% commercial use = $750
    ("golden_s169_1_mixed_75pct",
     "amountEq (generalItc (d 1000) (pct 75)) (d 750) = true"),
    # FP2: s. 169(1) full commercial use — $1,300 tax at 100% = $1,300
    ("golden_s169_1_full_100pct",
     "amountEq (generalItc (d 1300) (pct 100)) (d 1300) = true"),
    # FP3: s. 169(1.1)(b)+(c) mixed improvement split — $2,000 tax, 40% ACB -> $800 improvement + $1,200 other
    ("golden_s169_1_1_improvement_part",
     "amountEq (improvementTaxPart (d 2000) (pct 40)) (d 800) = true"),
    ("golden_s169_1_1_non_improvement_part",
     "amountEq (nonImprovementTaxPart (d 2000) (pct 40)) (d 1200) = true"),
    # FP4: s. 123(1) basic tax content (a) — depreciated property (FMV/Cost = 60%): ($1,300 - $300) * 60% = $600
    ("golden_btc_a_depreciated",
     "amountEq (basicTaxContentA (d 1300) (d 300) (pct 60)) (d 600) = true"),
    # FP5: s. 123(1) basic tax content (a) — appreciated property (FMV/Cost = 140%, capped at 1): ($1,300 - $300) * 1 = $1,000
    ("golden_btc_a_appreciated_capped",
     "amountEq (basicTaxContentA (d 1300) (d 300) (pct 140)) (d 1000) = true"),
    # FP6: s. 173(1)(d)(vi)(B)(II) non-participating taxable benefit — $2,000 benefit + $600 reimb = $2,600; 4/104 * $2,600 = $100
    ("golden_s173_nonpart_benefit_tax",
     "amountEq (benefitTaxNonPart (d 2000) (d 600)) (d 100) = true"),
    # FP7: s. 174(f) non-participating allowance — $2,100 allowance * 5/105 = $100
    ("golden_s174_allowance_gst",
     "amountEq (allowanceTaxGst (d 2100)) (d 100) = true"),
    # FP8: s. 175(1)(c) reimbursement — $500 tax, 80% reimbursed, 60% commercial -> lesser(80%, 60%) = 60% -> $300
    ("golden_s175_reimbursement_commercial_binds",
     "amountEq (reimbursementTax (d 500) (pct 80) (pct 60)) (d 300) = true"),
    # FP9: s. 175(1)(c) reimbursement — $500 tax, 50% reimbursed, 90% commercial -> lesser(50%, 90%) = 50% -> $250
    ("golden_s175_reimbursement_reimb_binds",
     "amountEq (reimbursementTax (d 500) (pct 50) (pct 90)) (d 250) = true"),
    # FP10: s. 176(1) used container GST — $1,050 * 5/105 = $50
    ("golden_s176_used_container_gst",
     "amountEq (containerTaxGst (d 1050)) (d 50) = true"),
    # FP11: s. 176(2) non-arm's-length cap — $1,200 paid vs $900 FMV -> $900
    ("golden_s176_2_nal_cap",
     "amountEq (nonArmsLengthCap (d 1200) (d 900)) (d 900) = true"),
    # FP12: s. 177.1(3) collective society — $1,000 total - $250 levy service = $750
    ("golden_s177_1_3_levy_exclusion",
     "amountEq (collectiveSocietyConsideration (d 1000) (d 250)) (d 750) = true"),
    # FP13: s. 178.8(4)(b) import arrangement — $10,000 base + $800 customs duty = $10,800
    ("golden_s178_8_4b_additional_consid",
     "amountEq (importAgreementConsideration (d 10000) (d 800)) (d 10800) = true"),
    # FP14: s. 201 passenger vehicle cap — actual $6,500 HST on $50,000 vs ceiling $4,810 HST on $37,000 (B=100%, C=0) -> $4,810
    ("golden_s201_vehicle_cap_binds",
     "amountEq (passengerVehicleTaxCap (d 6500) (d 4810) (pct 100) (d 0)) (d 4810) = true"),
    # FP15: s. 201 passenger vehicle below ceiling — actual $3,250 vs ceiling $4,810 -> $3,250
    ("golden_s201_vehicle_below_cap",
     "amountEq (passengerVehicleTaxCap (d 3250) (d 4810) (pct 100) (d 0)) (d 3250) = true"),
    # FP16: s. 202(1) improvement excess — $42,000 total cost vs $37,000 ceiling -> $5,000 excess disallowed
    ("golden_s202_1_improvement_excess",
     "amountEq (vehicleImprovementExcess (d 42000) (d 37000)) (d 5000) = true"),
    # FP17: s. 202(4)(b) GST-only CCA ITC — $4,200 CCA * 5/105 = $200
    ("golden_s202_4_cca_gst",
     "amountEq (nonExclusiveVehicleTaxGst (d 4200)) (d 200) = true"),
    # FP18: s. 225.1(2) charity net tax — $10,000 specified supply GST -> 60% = $6,000; minus $1,500 capital ITC = $4,500
    ("golden_s225_1_2_charity_net_tax",
     "amountEq (charityNetTax (d 10000) (d 0) (d 0) (d 0) (d 0) (d 1500) (d 0) (d 0) (d 0) (d 0) (d 0)) (d 4500) = true"),
    # FP19: s. 225.2(2) SLFI SAM — Ontario (8% prov, 5% fed): A=$5,000 fed tax (on $100k), B=$1,000 ITC -> net $4,000; C=50% Ontario; D=8%, E=5% (D/E=8/5) -> $3,200; F=$2,000 prov paid, G=0 -> +$1,200
    ("golden_s225_2_2_slfi_sam_ontario",
     "amountEq (slfiSamAdjustment (d 5000) (d 1000) (pct 50) (pct 8) (d 2000) (d 0)) (d 1200) = true"),
    # FP20: s. 225.2(2) SLFI SAM refund (negative adjustment) — F=$4,000 > $3,200 -> -$800
    ("golden_s225_2_2_slfi_sam_refund",
     "amountEq (slfiSamAdjustment (d 5000) (d 1000) (pct 50) (pct 8) (d 4000) (d 0)) (d (-800)) = true"),
]

INTERACTIONS = [
    # s. 169(1.1) improvement + non-improvement parts sum exactly back to total tax
    ("combo_s169_1_1_conservation_2000",
     "amountEq (amountAdd (improvementTaxPart (d 2000) (pct 40)) (nonImprovementTaxPart (d 2000) (pct 40))) (d 2000) = true"),
    # s. 201 vehicle cap never exceeds actual tax
    ("combo_s201_le_actual",
     "amountLe (passengerVehicleTaxCap (d 6500) (d 4810) (pct 100) (d 0)) (d 6500) = true"),
    # s. 175(1) reimbursement tax never exceeds tax * commercialPct
    ("combo_s175_le_general_itc",
     "amountLe (reimbursementTax (d 500) (pct 50) (pct 90)) (generalItc (d 500) (pct 90)) = true"),
    # s. 174 allowance tax on $1,050 tax-inclusive = exact 5% GST on $1,000 pre-tax ($50)
    ("combo_s174_recovers_exact_gst",
     "amountEq (allowanceTaxGst (d 1050)) (d 50) = true"),
    # s. 225.1(2) charity with $10,000 specified tax retains 40% ($4,000) compared to $10,000 regular remittance
    ("combo_s225_1_2_charity_retains_40pct",
     "amountEq (amountAdd (charityNetTax (d 10000) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0)) (d 4000)) (d 10000) = true"),
    # s. 225.2(2) SLFI SAM with 100% Ontario (C=100%), zero ITC (B=0), $5,000 GST on $100,000 reproduces exact $8,000 Ontario 8% HST
    ("combo_s225_2_2_reproduces_prov_hst",
     "amountEq (slfiSamAdjustment (d 5000) (d 0) (pct 100) (pct 8) (d 0) (d 0)) (d 8000) = true"),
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
        "-- Excise Tax Act (E-15): rules block eta-input-tax-credits,",
        "-- Part IX Division II input tax credits, restrictions, special cases, capital property limits, charities net tax, and SLFI SAM.",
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
    formulas = sum(1 for r in rules if r["formula"] is not None)
    print(
        f"{CHAPTER} {BLOCK}: {len(rules)} rules ({len(definition_ids)} definitions, {formulas} formulas), "
        f"{len(edges)} override edges ({resolved} resolved inside the block, "
        f"{len(edges) - resolved} marked unencoded), {len(COMBOS)} combination theorems"
    )
    print("all quote, override-words and section checks pass")


if __name__ == "__main__":
    main()
