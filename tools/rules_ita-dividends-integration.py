#!/usr/bin/env python3
"""Rules layer: Income Tax Act (I-3.3), block ita-dividends-integration:
Dividends and corporate-shareholder integration — taxable dividend
inclusion and gross-up (s. 82), capital dividends and late elections
(s. 83), Subdivision h corporate/dividend definitions including CDA,
GRIP, LRIP, eligible dividend, EEDD, and designations (s. 89),
inter-corporate dividend deduction, anti-avoidance denials, and
dividend stop-loss rules (s. 112), dividend tax credit (s. 121),
dividend refund and ERDTOH/NERDTOH (s. 129), Part III excessive capital
dividend election tax (s. 184), Part III.1 excessive eligible dividend
designation tax (s. 185.1), and Part IV refundable tax on assessable
dividends (ss. 186, 186.1, 186.2, 187), closed over the live s. 248(1)
definitions they use.

Depends on: ita-corp-basics (merged).
Statement hash: stmt-fd3633c8, from claim issue #70.

Run: python3 tools/rules_ita-dividends-integration.py
Then: lake build CaLaw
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
BLOCK = "ita-dividends-integration"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "DividendsIntegration.lean")
NAMESPACE = "CaLaw.Rules.DividendsIntegration"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

KINDS = {
    "duty", "prohibition", "permission", "power", "definition",
    "penalty", "exemption", "applicationGate", "saving",
}
OKINDS = {
    "subjectTo", "notwithstanding", "forGreaterCertainty",
    "exception", "deeming",
}

VARS = {
    # s. 82
    "nonEligDivsReceived",
    "nonEligSlaDeemedPaid",
    "eligDivsReceived",
    "eligSlaDeemedPaid",
    "nonEligNetDivs",
    "eligNetDivs",
    # s. 83(4)
    "dividendAmount",
    "monthsLate",
    # s. 89(1) adjusted taxable income
    "atiBaseA",
    "sbdGrossedUpB",
    "ccpcAiiCapC",
    # s. 89(1) capital dividend account
    "cdaNetCapitalGainsA",
    "cdaCapitalDivsReceivedB",
    "cdaPre2000EceC",
    "cdaEce2000C1",
    "cdaEcePost2000C2",
    "cdaLifeInsuranceD",
    "cdaLicdaE",
    "cdaTrustCapGainsF",
    "cdaTrustCapDivsG",
    "cdaForeignAffiliateH",
    "cdaPriorCapitalDivsPayable",
    # s. 89(1) GRIP
    "prevGrip",
    "generalRateFactor",
    "adjustedTaxableIncome",
    "gripEligDivsAndFaE",
    "gripAdditions4to6F",
    "prevEligDivsPaid",
    "prevEedd",
    "frtiPreSftcI",
    "frtiPostSftcJ",
    # s. 89(1) LRIP
    "prevLrip",
    "lripNonEligS112DivsB",
    "lripAdditions8to10C",
    "lripAiiBaseD",
    "lripSbdBaseE",
    "lripInvCorpDedBaseF",
    "lripNonEligDivsPayableG",
    "lripPriorEeddH",
    # s. 89(1) excessive eligible dividend designation
    "totalEligDivsPaidYear",
    "gripYearEnd",
    "eligDivYearShare",
    "totalEligDivsAtTime",
    "lripAtTime",
    "eligDivTimeShare",
    # s. 89(4)-(10) GRIP/LRIP status-change, amalgamation, winding-up additions
    "costAmountPropA",
    "moneyOnHandB",
    "unlimitedS111LossesC1",
    "deductedS111LossesC2",
    "debtsObligationsD",
    "paidUpCapitalE",
    "reservesDeductedF",
    "cdaPriorG",
    "lripPriorH",
    "prevCcpcGripI",
    "prevCcpcEligPaidJ1",
    "prevCcpcEeddJ2",
    # s. 112
    "nonResDividend",
    "canadianIncomeRatio",
    "rawShareLoss",
    "capitalDivsOnShare",
    "taxableDivsOnShare",
    "deductibleTaxableDivsOnShare",
    "lifeInsCapitalDivsOnShare",
    "mtmRawProceedsA",
    "mtmDividendAdjB",
    "mtmPriorIncreasesC",
    "mtmPriorDecreasesD",
    # s. 121
    "nonEligGrossUp",
    "eligGrossUp",
    # s. 129(1)(a) dividend refund
    "eligDivsPaid",
    "nonEligDivsPaid",
    "erdtohEnd",
    "nerdtohEnd",
    # s. 129(4) AII, ERDTOH, NERDTOH
    "eligTaxableCapGains",
    "eligAllowableCapLosses",
    "netCapLossDeducted111_1b",
    "propertyIncomeNetExcl",
    "propertyLosses",
    "partIvErtdohTaxes",
    "prevErtdoh",
    "prevErtdohDivRefund",
    "aii",
    "s126_1_ftc",
    "fii",
    "taxableIncome",
    "s125_1_least",
    "s126_2_grossed",
    "partITaxPayable",
    "totalPartIvTax",
    "prevNerdtoh",
    "prevNerdtohDivRefund",
    # s. 129(4.2) Part IV loss allocation
    "partIvEligNonConn",
    "partIvEligConn",
    "lossClaimedC",
    "lossClaimedD",
    "partIvNonEligNonConn",
    "partIvNonEligConn",
    # s. 129(5)(a)(i) 2019 transitional ERDTOH
    "prevRdtoh2018",
    "prevDivRefund2018",
    "prevGrip2018",
    "prevEligDivs2018",
    "prevEedd2018",
    # s. 184(2) & s. 185.1(1)
    "originalDividend",
    "deemedCapitalDividend",
    "eeddAmount",
    "eeddAntiAvoidanceParaC",
    # s. 186(1) & (1.1)
    "nonConnAssessableDivs",
    "connectedDivShare",
    "payerDividendRefund",
    "currentYearLossesClaimed",
    "carryoverLossesClaimed",
    "partIv1ParaADiv",
    "partIv1ParaBAmount",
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


def rule(rid, section, provision, kind, actor, statement, quote,
         conditions=None, overrides=None, formula=None, amounts=None,
         defLinks=None):
    return {
        "id": rid,
        "section": section,
        "provision": provision,
        "kind": kind,
        "actor": actor,
        "statement": statement,
        "conditions": conditions or [],
        "overrides": overrides or [],
        "quote": quote,
        "formula": formula,
        "amounts": amounts or [],
        "defLinks": defLinks or [],
    }


def ov(kind, target, words, note):
    return {"kind": kind, "target": target, "words": words, "note": note}


# =====================================================================
# PART A — DEFINITIONS: s. 248(1) LIVE TERMS, s. 89(1), ss. 89(1.01)-(15)
# =====================================================================

DATA = [
    # --- s. 248(1) live definitions referenced across the block ---
    rule(
        "DIV-248-ACTIVE-BUS", "248", "248(1)", "definition", "the Act",
        "In this Act, 'active business', in relation to any business carried on by a taxpayer resident in Canada, means any business carried on by the taxpayer other than a specified investment business or a personal services business.",
        "active business , in relation to any business carried on by a taxpayer resident in Canada, means any business carried on by the taxpayer other than a specified investment business or a personal services business;",
        defLinks=["DIV-248-BUSINESS", "DIV-248-TAXPAYER"],
    ),
    rule(
        "DIV-248-ACB", "248", "248(1)", "definition", "the Act",
        "In this Act, 'adjusted cost base' has the meaning assigned by section 54 (outside this block).",
        "adjusted cost base has the meaning assigned by section 54;",
    ),
    rule(
        "DIV-248-AII", "248", "248(1)", "definition", "the Act",
        "In this Act, 'aggregate investment income' has the meaning assigned by subsection 129(4).",
        "aggregate investment income has the meaning assigned by subsection 129(4);",
        defLinks=["DIV-129-4-AII"],
    ),
    rule(
        "DIV-248-ACL", "248", "248(1)", "definition", "the Act",
        "In this Act, 'allowable capital loss' has the meaning assigned by section 38 (outside this block).",
        "allowable capital loss has the meaning assigned by section 38;",
    ),
    rule(
        "DIV-248-AMOUNT", "248", "248(1)", "definition", "the Act",
        "In this Act, 'amount' means money, rights or things expressed in terms of the amount of money or the value in terms of money of the right or thing, except that for stock dividends: (a) notwithstanding paragraph (b), where subsection 112(2.1), 112(2.2) or 112(2.4), section 187.2 or 187.3, or subsection 258(3) or 258(5) applies, the amount is the greater of the paid-up capital increase and the fair market value at payment; (b) where section 191.1 applies, the amount is that greater-of for Part VI.1 and the paid-up capital increase for any other purpose; and (c) in any other case, the amount is the paid-up capital increase.",
        "amount means money, rights or things expressed in terms of the amount of money or the value in terms of money of the right or thing, except that,",
        overrides=[
            ov("notwithstanding", "248(1)", "notwithstanding paragraph (b), in any case where subsection 112(2.1), 112(2.2) or 112(2.4),", "uses greater of PUC increase and FMV where s. 112(2.1), (2.2), (2.4), 187.2, 187.3, 258(3) or 258(5) applies"),
        ],
        defLinks=["DIV-89-1-PUC", "DIV-248-CORPORATION", "DIV-248-DIVIDEND", "DIV-248-SHARE"],
    ),
    rule(
        "DIV-248-ASSESSMENT", "248", "248(1)", "definition", "the Act",
        "In this Act, 'assessment' includes a reassessment.",
        "assessment includes a reassessment;",
    ),
    rule(
        "DIV-248-BAL-DUE", "248", "248(1)", "definition", "the Act",
        "In this Act, 'balance-due day' of a taxpayer for a taxation year means: (a) for a trust, 90 days after year-end (subject to special s. 249(4)(a) / s. 132.11(1)(a) rules in subpara (a)(i)(A)-(C)); (b) for an individual who died after October in the year and before May in the following year, 6 months after the day of death; (c) for any other individual, April 30 in the following year; and (d) for a corporation, (i) 3 months after year-end if (A) a s. 125 amount was deducted for the current or preceding year, (B) it was a CCPC throughout the current year, and (C) prior-year taxable income (before SFTC; combined with associated corporations if associated) did not exceed the business limit(s), or (ii) 2 months after year-end in any other case.",
        "balance-due day of a taxpayer for a taxation year means,",
        amounts=[("trustBalanceDueDays", 90, 1), ("deceasedIndivBalanceDueMonths", 6, 1), ("ccpcBalanceDueMonths", 3, 1), ("generalCorpBalanceDueMonths", 2, 1)],
        defLinks=["DIV-248-CORPORATION", "DIV-248-TAXPAYER", "DIV-248-CCPC", "DIV-248-TRUST", "DIV-248-INDIVIDUAL", "DIV-248-TAXABLE-INC", "DIV-248-SFTC"],
    ),
    rule(
        "DIV-248-BANKRUPT", "248", "248(1)", "definition", "the Act",
        "In this Act, 'bankrupt' has the meaning assigned by the Bankruptcy and Insolvency Act.",
        "bankrupt has the meaning assigned by the Bankruptcy and Insolvency Act ;",
    ),
    rule(
        "DIV-248-BUSINESS", "248", "248(1)", "definition", "the Act",
        "In this Act, 'business' includes a profession, calling, trade, manufacture or undertaking of any kind whatever and, except for the purposes of paragraph 18(2)(c), section 54.2, subsection 95(1) and paragraph 110.6(14)(f), an adventure or concern in the nature of trade, but does not include an office or employment.",
        "business includes a profession, calling, trade, manufacture or undertaking of any kind whatever and, except for the purposes of paragraph 18(2)(c), section 54.2, subsection 95(1) and paragraph 110.6(14)(f), an adventure or concern in the nature of trade but does not include an office or employment;",
    ),
    rule(
        "DIV-248-CCPC", "248", "248(1)", "definition", "the Act",
        "In this Act, 'Canadian-controlled private corporation' has the meaning assigned by subsection 125(7) (encoded in ita-corp-basics).",
        "Canadian-controlled private corporation has the meaning assigned by subsection 125(7);",
    ),
    rule(
        "DIV-248-CAP-DIV", "248", "248(1)", "definition", "the Act",
        "In this Act, 'capital dividend' has the meaning assigned by section 83.",
        "capital dividend has the meaning assigned by section 83;",
        defLinks=["DIV-83-2A"],
    ),
    rule(
        "DIV-248-CAP-GAIN", "248", "248(1)", "definition", "the Act",
        "In this Act, 'capital gain' for a taxation year from the disposition of any property has the meaning assigned by section 39 (outside this block).",
        "capital gain for a taxation year from the disposition of any property has the meaning assigned by section 39;",
        defLinks=["DIV-248-PROPERTY"],
    ),
    rule(
        "DIV-248-CAP-LOSS", "248", "248(1)", "definition", "the Act",
        "In this Act, 'capital loss' for a taxation year from the disposition of any property has the meaning assigned by section 39 (outside this block).",
        "capital loss for a taxation year from the disposition of any property has the meaning assigned by section 39;",
        defLinks=["DIV-248-PROPERTY"],
    ),
    rule(
        "DIV-248-CAP-PROP", "248", "248(1)", "definition", "the Act",
        "In this Act, 'capital property' has the meaning assigned by section 54 (outside this block).",
        "capital property has the meaning assigned by section 54;",
    ),
    rule(
        "DIV-248-CLP", "248", "248(1)", "definition", "the Act",
        "In this Act, 'common-law partner', with respect to a taxpayer at any time, means a person who cohabits at that time in a conjugal relationship with the taxpayer and has so cohabited throughout the 12-month period that ends at that time, or would be the parent of a child of whom the taxpayer is a parent (with a 90-day breakdown cessation rule).",
        "common-law partner , with respect to a taxpayer at any time, means a person who cohabits at that time in a conjugal relationship with the taxpayer and",
        overrides=[
            ov("deeming", "248(1)", "deemed to be cohabiting in a conjugal relationship unless they were living separate and apart", "deems continued conjugal cohabitation until 90-day separation due to breakdown"),
        ],
        amounts=[("cohabitationMonths", 12, 1), ("breakdownDays", 90, 1)],
        defLinks=["DIV-248-PERSON", "DIV-248-TAXPAYER"],
    ),
    rule(
        "DIV-248-CORPORATION", "248", "248(1)", "definition", "the Act",
        "In this Act, 'corporation' includes an incorporated company.",
        "corporation includes an incorporated company;",
    ),
    rule(
        "DIV-248-DSE", "248", "248(1)", "definition", "the Act",
        "In this Act, 'designated stock exchange' means a stock exchange, or that part of a stock exchange, for which a designation by the Minister of Finance under section 262 is in effect.",
        "designated stock exchange means a stock exchange, or that part of a stock exchange, for which a designation by the Minister of Finance under section 262 is in effect;",
    ),
    rule(
        "DIV-248-DIVIDEND", "248", "248(1)", "definition", "the Act",
        "In this Act, 'dividend' includes a stock dividend (other than a stock dividend that is paid to a corporation or to a mutual fund trust by a non-resident corporation).",
        "dividend includes a stock dividend (other than a stock dividend that is paid to a corporation or to a mutual fund trust by a non-resident corporation);",
        defLinks=["DIV-248-CORPORATION", "DIV-248-MFT", "DIV-248-NONRES"],
    ),
    rule(
        "DIV-248-DRA", "248", "248(1)", "definition", "the Act",
        "In this Act, 'dividend rental arrangement', of a person or partnership, means: (a) any arrangement where it can reasonably be considered that (i) the main reason was to enable the person to receive a dividend on a share (other than a prescribed share, a paragraph (e) term preferred share, or a s. 15(3) deemed dividend) and (ii) someone other than that person bears the risk of loss or enjoys the opportunity for gain or profit with respect to the share in any material respect; (b) for greater certainty, any arrangement under which a corporation receives a taxable dividend that would be deductible if this Act were read without reference to subsection 112(2.3) and the corporation (or a partnership of which it is a member) is obligated to pay a s. 260(5.1) dividend-compensation amount; (b.1) any specified hedging transaction in respect of a DRA share; and (c) any synthetic equity arrangement (other than a specified hedging transaction) in respect of a DRA share. (Paragraph (d) was repealed by 2026, c. 3, s. 94.)",
        "dividend rental arrangement , of a person or a partnership (each of which is referred to in this definition as the person ), means",
        overrides=[
            ov("forGreaterCertainty", "248(1)", "for greater certainty, any arrangement under which", "confirms s. 260(5.1) securities-lending dividend-compensation arrangements are dividend rental arrangements"),
            ov("exception", "112(2.3)", "if this Act were read without reference to subsection 112(2.3)", "counterfactual deductibility test disregarding s. 112(2.3) in paragraph (b)(i)"),
        ],
        defLinks=["DIV-248-PERSON", "DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-248-PRESCRIBED", "DIV-89-1-TAXABLE-DIV", "DIV-248-TAXABLE-INC", "DIV-248-TIEC"],
    ),
    rule(
        "DIV-248-FARM-LOSS", "248", "248(1)", "definition", "the Act",
        "In this Act, 'farm loss' has the meaning assigned by subsection 111(8) (outside this block).",
        "farm loss has the meaning assigned by subsection 111(8);",
    ),
    rule(
        "DIV-248-FILING-DUE", "248", "248(1)", "definition", "the Act",
        "In this Act, 'filing-due date' for a taxation year of a taxpayer means the day on or before which the taxpayer's return of income under Part I for the year is required to be filed or would be required to be filed if tax under that Part were payable by the taxpayer for the year.",
        "filing-due date for a taxation year of a taxpayer means the day on or before which the taxpayer’s return of income under Part I for the year is required to be filed or would be required to be filed if tax under that Part were payable by the taxpayer for the year;",
        defLinks=["DIV-248-TAXPAYER"],
    ),
    rule(
        "DIV-248-FA", "248", "248(1)", "definition", "the Act",
        "In this Act, 'foreign affiliate' has the meaning assigned by subsection 95(1) (outside this block).",
        "foreign affiliate has the meaning assigned by subsection 95(1);",
    ),
    rule(
        "DIV-248-INDIVIDUAL", "248", "248(1)", "definition", "the Act",
        "In this Act, 'individual' means a person other than a corporation.",
        "individual means a person other than a corporation;",
        defLinks=["DIV-248-PERSON", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-248-INS-CORP", "248", "248(1)", "definition", "the Act",
        "In this Act, 'insurance corporation' means a corporation that carries on an insurance business.",
        "insurance corporation means a corporation that carries on an insurance business;",
        defLinks=["DIV-248-CORPORATION", "DIV-248-BUSINESS"],
    ),
    rule(
        "DIV-248-INV-CORP", "248", "248(1)", "definition", "the Act",
        "In this Act, 'investment corporation' has the meaning assigned by subsection 130(3) (outside this block).",
        "investment corporation has the meaning assigned by subsection 130(3);",
    ),
    rule(
        "DIV-248-LICD", "248", "248(1)", "definition", "the Act",
        "In this Act, 'life insurance capital dividend' has the meaning assigned by subsection 83(2.1).",
        "life insurance capital dividend has the meaning assigned by subsection 83(2.1);",
    ),
    rule(
        "DIV-248-LIP", "248", "248(1)", "definition", "the Act",
        "In this Act, 'life insurance policy' has the meaning assigned by subsection 138(12) (outside this block).",
        "life insurance policy has the meaning assigned by subsection 138(12);",
    ),
    rule(
        "DIV-248-MINISTER", "248", "248(1)", "definition", "the Act",
        "In this Act, 'Minister' means the Minister of National Revenue.",
        "Minister means the Minister of National Revenue;",
    ),
    rule(
        "DIV-248-MIC", "248", "248(1)", "definition", "the Act",
        "In this Act, 'mortgage investment corporation' has the meaning assigned by subsection 130.1(6) (outside this block).",
        "mortgage investment corporation has the meaning assigned by subsection 130.1(6);",
    ),
    rule(
        "DIV-248-MFC", "248", "248(1)", "definition", "the Act",
        "In this Act, 'mutual fund corporation' has the meaning assigned by subsection 131(8) (outside this block).",
        "mutual fund corporation has the meaning assigned by subsection 131(8);",
    ),
    rule(
        "DIV-248-MFT", "248", "248(1)", "definition", "the Act",
        "In this Act, 'mutual fund trust' has the meaning assigned by subsection 132(6) (outside this block).",
        "mutual fund trust has the meaning assigned by subsection 132(6);",
    ),
    rule(
        "DIV-248-NCL", "248", "248(1)", "definition", "the Act",
        "In this Act, 'non-capital loss' has the meaning assigned by subsection 111(8) (outside this block).",
        "non-capital loss has the meaning assigned by subsection 111(8);",
    ),
    rule(
        "DIV-248-NONRES", "248", "248(1)", "definition", "the Act",
        "In this Act, 'non-resident' means not resident in Canada.",
        "non-resident means not resident in Canada;",
    ),
    rule(
        "DIV-248-NRO", "248", "248(1)", "definition", "the Act",
        "In this Act, 'non-resident-owned investment corporation' has the meaning assigned by subsection 133(8) (outside this block).",
        "non-resident-owned investment corporation has the meaning assigned by subsection 133(8);",
    ),
    rule(
        "DIV-248-PERSON", "248", "248(1)", "definition", "the Act",
        "In this Act, 'person', or any word or expression descriptive of a person, includes any corporation, and any entity exempt because of subsection 149(1) from tax under Part I on all or part of its taxable income, and the heirs, executors, liquidators of a succession, administrators or other legal representatives of such a person, according to the law of that part of Canada to which the context extends.",
        "person , or any word or expression descriptive of a person, includes any corporation, and any entity exempt, because of subsection 149(1), from tax under Part I on all or part of the entity’s taxable income and the heirs, executors, liquidators of a succession, administrators or other legal representatives of such a person",
        defLinks=["DIV-248-CORPORATION", "DIV-248-TAXABLE-INC"],
    ),
    rule(
        "DIV-248-PREF-SHARE", "248", "248(1)", "definition", "the Act",
        "In this Act, 'preferred share' means a share other than a common share.",
        "preferred share means a share other than a common share;",
        defLinks=["DIV-248-SHARE"],
    ),
    rule(
        "DIV-248-PRESCRIBED", "248", "248(1)", "definition", "the Act",
        "In this Act, 'prescribed' means (a) for a form, information on a form, or manner of filing a form, authorized by the Minister, (a.1) for making or filing an election, authorized by the Minister, and (b) in any other case, prescribed by regulation or determined in accordance with rules prescribed by regulation.",
        "prescribed means (a) in the case of a form, the information to be given on a form or the manner of filing a form, authorized by the Minister,",
        defLinks=["DIV-248-MINISTER", "DIV-248-REGULATION"],
    ),
    rule(
        "DIV-248-PROPERTY", "248", "248(1)", "definition", "the Act",
        "In this Act, 'property' means property of any kind whatever whether real or personal, immovable or movable, tangible or intangible, or corporeal or incorporeal and, without restricting the generality of the foregoing, includes (a) a right of any kind whatever, a share or a chose in action, (b) unless a contrary intention is evident, money, (c) a timber resource property, (d) the work in progress of a business that is a profession, and (e) the goodwill of a business, as referred to in subsection 13(34).",
        "property means property of any kind whatever whether real or personal, immovable or movable, tangible or intangible, or corporeal or incorporeal",
        defLinks=["DIV-248-SHARE", "DIV-248-BUSINESS"],
    ),
    rule(
        "DIV-248-REGULATION", "248", "248(1)", "definition", "the Act",
        "In this Act, 'regulation' means a regulation made by the Governor in Council under this Act.",
        "regulation means a regulation made by the Governor in Council under this Act;",
    ),
    rule(
        "DIV-248-RFI", "248", "248(1)", "definition", "the Act",
        "In this Act, 'restricted financial institution' means (a) a bank, (b) a corporation licensed or otherwise authorized under Canadian or provincial law to carry on in Canada the business of offering trustee services to the public, (c) a credit union, (d) an insurance corporation, (e) a corporation whose principal business is lending money to arm's-length persons or purchasing debt obligations issued by such persons (or a combination thereof), (e.1) a corporation described in paragraph (g) of 'financial institution' in subsection 181(1), or (f) a corporation controlled by one or more corporations described in any of paragraphs (a) to (e.1).",
        "restricted financial institution means (a) a bank,",
        defLinks=["DIV-248-CORPORATION", "DIV-248-INS-CORP", "DIV-248-BUSINESS", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-248-SHARE", "248", "248(1)", "definition", "the Act",
        "In this Act, 'share', except as the context otherwise requires, means a share or a fraction of a share of the capital stock of a corporation and, for greater certainty, includes a share of the capital of a cooperative corporation (s. 136(2)), a share of the capital of an agricultural cooperative corporation (s. 135.1(1)), and a share of the capital of a credit union.",
        "share , except as the context otherwise requires, means a share or a fraction of a share of the capital stock of a corporation",
        overrides=[
            ov("forGreaterCertainty", "248(1)", "for greater certainty, a share of the capital stock of a corporation includes", "confirms cooperative, agricultural cooperative (s. 135.1(1)), and credit union shares are included"),
        ],
        defLinks=["DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-248-SHAREHOLDER", "248", "248(1)", "definition", "the Act",
        "In this Act, 'shareholder' includes a member or other person entitled to receive payment of a dividend.",
        "shareholder includes a member or other person entitled to receive payment of a dividend;",
        defLinks=["DIV-248-PERSON", "DIV-248-DIVIDEND"],
    ),
    rule(
        "DIV-248-SFI", "248", "248(1)", "definition", "the Act",
        "In this Act, 'specified financial institution', at any time, means (a) a bank, (b) a Canadian/provincial licensed trustee services corporation, (c) a credit union, (d) an insurance corporation, (e) a corporation whose principal business is lending money to arm's-length persons or purchasing their debt obligations (or both), (e.1) a corporation described in paragraph (g) of 'financial institution' in s. 181(1), (f) a corporation controlled (>50% fully voting issued share capital) by one or more corporations in paras (a) to (e.1), or (g) a corporation related to a corporation in paras (a) to (f), other than a para (e) or (e.1) corporation whose principal business is factoring trade accounts receivable that (i) were acquired from a related person, (ii) arose in an active business of a related business entity, and (iii) were never held by an unrelated person.",
        "specified financial institution , at any time, means (a) a bank,",
        amounts=[("sfiControlVotingShareThresholdPct", 50, 100)],
        defLinks=["DIV-248-CORPORATION", "DIV-248-INS-CORP", "DIV-248-BUSINESS", "DIV-248-ACTIVE-BUS", "DIV-248-PERSON", "DIV-248-SHARE"],
    ),
    rule(
        "DIV-248-SFTC", "248", "248(1)", "definition", "the Act",
        "In this Act, 'specified future tax consequence' for a taxation year means: (a) the consequence of the deduction or exclusion of an amount referred to in paragraph 161(7)(a); (b) the consequence of a s. 66(12.73) reduction of an amount purported to be renounced under s. 66(12.6) or (12.601) because of s. 66(12.66), determined as if the purported renunciation would (but for s. 66(12.73)) have been effective only where all six conditions (i)-(vi) (Jan-Mar renunciation, effective Dec 31 of preceding year, flow-through share agreement in preceding year, amount within net consideration, paras 66(12.66)(c)-(d) met, prescribed form filed before May) are met; and (c) the consequence of an adjustment or reduction described in subsection 161(6.1).",
        "specified future tax consequence for a taxation year means",
        defLinks=["DIV-248-AMOUNT", "DIV-248-CORPORATION", "DIV-248-PERSON", "DIV-248-SHARE", "DIV-248-PRESCRIBED", "DIV-248-MINISTER"],
    ),
    rule(
        "DIV-248-SCCPC", "248", "248(1)", "definition", "the Act",
        "In this Act, 'substantive CCPC' means a private corporation (other than a Canadian-controlled private corporation) that (a) is controlled, directly or indirectly in any manner whatever, by one or more individuals resident in Canada, or (b) would, if each share of the capital stock of a corporation owned by a Canadian resident individual were owned by a particular individual, be controlled by the particular individual.",
        "substantive CCPC means a private corporation (other than a Canadian-controlled private corporation) that",
        overrides=[
            ov("exception", "248(1)", "would, if each share of the capital stock of a corporation that is owned by a Canadian resident individual were owned by a particular individual, be controlled by the particular individual", "counterfactual single-individual aggregation test in paragraph (b)"),
        ],
        defLinks=["DIV-89-1-PRIV-CORP", "DIV-248-CCPC", "DIV-248-INDIVIDUAL", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-248-SDA", "248", "248(1)", "definition", "the Act",
        "In this Act, 'synthetic disposition arrangement', in respect of a property owned by a taxpayer, means one or more agreements or other arrangements that (a) are entered into by the taxpayer or by a non-arm's-length person or partnership, (b) have the effect, or would have the effect if entered into by the taxpayer instead of the person or partnership, of eliminating all or substantially all the taxpayer's risk of loss and opportunity for gain or profit in respect of the property for a definite or indefinite period, and (c) for any agreement or arrangement entered into by a non-arm's-length person or partnership, can reasonably be considered to have been entered into, in whole or in part, with the purpose of obtaining the effect in paragraph (b).",
        "synthetic disposition arrangement , in respect of a property owned by a taxpayer, means one or more agreements or other arrangements that",
        overrides=[
            ov("exception", "248(1)", "would have the effect if entered into by the taxpayer instead of the person or partnership", "counterfactual taxpayer-substitution test in paragraph (b)"),
        ],
        defLinks=["DIV-248-PROPERTY", "DIV-248-TAXPAYER", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-248-SDP", "248", "248(1)", "definition", "the Act",
        "In this Act, 'synthetic disposition period', of a synthetic disposition arrangement, means the definite or indefinite period of time during which the synthetic disposition arrangement has the effect, or would have the effect, of eliminating all or substantially all of the taxpayer's risk of loss and opportunity for gain or profit.",
        "synthetic disposition period , of a synthetic disposition arrangement, means the definite or indefinite period of time during which",
        defLinks=["DIV-248-SDA", "DIV-248-TAXPAYER"],
    ),
    rule(
        "DIV-248-TCG", "248", "248(1)", "definition", "the Act",
        "In this Act, 'taxable capital gain' has the meaning assigned by section 38 (outside this block).",
        "taxable capital gain has the meaning assigned by section 38;",
    ),
    rule(
        "DIV-248-TAXABLE-INC", "248", "248(1)", "definition", "the Act",
        "In this Act, 'taxable income' has the meaning assigned by subsection 2(2), except that in no case may a taxpayer's taxable income be less than nil.",
        "taxable income has the meaning assigned by subsection 2(2), except that in no case may a taxpayer’s taxable income be less than nil;",
        defLinks=["DIV-248-TAXPAYER"],
    ),
    rule(
        "DIV-248-TIEC", "248", "248(1)", "definition", "the Act",
        "In this Act, 'taxable income earned in Canada' means a taxpayer's taxable income earned in Canada determined in accordance with Division D of Part I, except that in no case may a taxpayer's taxable income earned in Canada be less than nil.",
        "taxable income earned in Canada means a taxpayer’s taxable income earned in Canada determined in accordance with Division D of Part I, except that in no case may a taxpayer’s taxable income earned in Canada be less than nil;",
        defLinks=["DIV-248-TAXPAYER"],
    ),
    rule(
        "DIV-248-TAXPAYER", "248", "248(1)", "definition", "the Act",
        "In this Act, 'taxpayer' includes any person whether or not liable to pay tax.",
        "taxpayer includes any person whether or not liable to pay tax;",
        defLinks=["DIV-248-PERSON"],
    ),
    rule(
        "DIV-248-TRUST", "248", "248(1)", "definition", "the Act",
        "In this Act, 'trust' has the meaning assigned by subsection 104(1) and, unless the context otherwise requires, includes an estate.",
        "trust has the meaning assigned by subsection 104(1) and, unless the context otherwise requires, includes an estate;",
    ),
    # --- s. 89(1) ALL 14 definitions (Subdivision h; extended Act-wide via s. 248(1)) ---
    rule(
        "DIV-89-1-ATI", "89", "89(1)", "definition", "the Act",
        "In this Subdivision, 'adjusted taxable income' of a corporation for a taxation year is the amount determined by the formula A - B - C (floored at nil by s. 257), where A is taxable income (or nil for a deposit insurance corporation), B is the s. 125(1) deduction multiplied by (100 / s. 125(1) deduction rate), and C is, for a CCPC, the lesser of its aggregate investment income and taxable income (otherwise nil).",
        "adjusted taxable income of a corporation for a taxation year is the amount determined by the formula",
        conditions=[
            "atiBaseA = taxable income for the year (or 0 if deposit insurance corporation)",
            "sbdGrossedUpB = s. 125(1) deduction × (100 / s. 125(1) rate)",
            "ccpcAiiCapC = min(aggregate investment income, taxable income) if CCPC, else 0",
            "floored at nil via s. 257 (no 'positive or negative' clause, unlike GRIP)",
        ],
        formula=excess(var("atiBaseA"), add(var("sbdGrossedUpB"), var("ccpcAiiCapC"))),
        defLinks=["DIV-248-CORPORATION", "DIV-248-TAXABLE-INC", "DIV-248-CCPC", "DIV-129-4-AII"],
    ),
    rule(
        "DIV-89-1-CAN-CORP", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'Canadian corporation' at any time means a corporation resident in Canada at that time that was (a) incorporated in Canada or (b) resident in Canada throughout the period beginning June 18, 1971 and ending at that time; for greater certainty, a corporation formed by amalgamation, merger, plan of arrangement or reorganization (otherwise than by acquisition of property pursuant to a purchase or distribution on winding-up) qualifies under (a) only if the reorganization took place under Canadian or provincial law and each predecessor was a Canadian corporation immediately before.",
        "Canadian corporation at any time means a corporation that is resident in Canada at that time and was",
        overrides=[
            ov("forGreaterCertainty", "89(1)", "for greater certainty,", "clarifies Canadian corporation status after amalgamation, merger, plan of arrangement or reorganization"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-PROPERTY"],
    ),
    rule(
        "DIV-89-1-CDA", "89", "89(1)", "definition", "the Act",
        "In this Subdivision, 'capital dividend account' of a corporation at any particular time means the amount, if any, by which the total of: (a) net non-taxable portion of capital gains (computed without reference to subclause 52(3)(a)(ii)(A)(II) and subparagraph 53(1)(b)(ii)) plus (i.1) post-September 15, 2016 trust capital gain distributions over (ii) non-allowable capital losses; (b) s. 83(2) capital dividends received; (c)-(c.2) pre-2000, 2000, and post-Oct 17, 2000 eligible capital property / s. 14(1)(b) (as it read before 2017) & s. 13(38)(d)(iii) amounts; (d) net life insurance proceeds on death; (e) pre-May 24, 1985 life insurance CDA; (f) pre-September 16, 2016 trust capital gain distributions (excluding s. 104(21.4) as it read for last year beginning before Nov 2011); (g) trust capital dividend distributions; and (h) if a CCPC throughout the year or a substantive CCPC at any time in the year, (i) s. 113(1)(a.1) deductions less sub-subclause 113(1)(a.1)(ii)(A)(II)1 and (ii) ss. 113(1)(b)-(c) 'low RTF amount' deductions (absent s. 93.4(3) election, or under s. 93.4(3)(c)) less clause 113(1)(c)(i)(A) exceeds all capital dividends that became payable after the commencement of the period and before the particular time.",
        "capital dividend account of a corporation at any particular time means the amount, if any, by which the total of",
        conditions=[
            "period starts at the beginning of its first taxation year that BEGAN after the corporation last became a private corporation and that ENDED after 1971, and ends immediately before the particular time",
            "each component (a) through (h) carries its own non-negativity floor where stated in s. 89(1)",
            "Bilingual discrepancy (EN vs FR): FR paragraph (e) carries a stray subtraction clause ('sur le total des dividendes en capital devenus payables...') before paragraphs (f)-(h) and repeats it after (h); encoding follows EN (single subtraction after (h))",
            "Drafting note (EN & FR, para (h)): 'the year' and 'the particular taxation year' have no explicit antecedent in a 'particular time' definition and para (h) carries no 'in the period' limit",
        ],
        overrides=[
            ov("exception", "257", "in the absence of section 257,", "computes negative life-insurance policy adjusted cost basis without s. 257 nil floor in CDA paragraph (d)(vi)"),
            ov("exception", "52(3)", "computed without reference to subclause 52(3)(a)(ii)(A)(II) and subparagraph 53(1)(b)(ii)", "disregards specified stock-dividend cost adjustments in computing CDA paragraph (a) gains and losses"),
        ],
        formula=excess(
            add(
                add(
                    add(
                        add(var("cdaNetCapitalGainsA"), var("cdaCapitalDivsReceivedB")),
                        add(var("cdaPre2000EceC"), add(var("cdaEce2000C1"), var("cdaEcePost2000C2"))),
                    ),
                    add(var("cdaLifeInsuranceD"), var("cdaLicdaE")),
                ),
                add(var("cdaTrustCapGainsF"), add(var("cdaTrustCapDivsG"), var("cdaForeignAffiliateH"))),
            ),
            var("cdaPriorCapitalDivsPayable"),
        ),
        defLinks=[
            "DIV-248-CORPORATION", "DIV-248-CAP-GAIN", "DIV-248-DIVIDEND",
            "DIV-248-SHARE", "DIV-248-LIP", "DIV-248-TRUST", "DIV-248-CCPC",
            "DIV-248-SCCPC", "DIV-248-FA", "DIV-248-CAP-DIV",
        ],
    ),
    rule(
        "DIV-89-1-DESIG-PROP", "89", "89(1)", "definition", "the Act",
        "In this Subdivision, 'designated property' means (a) property of a private corporation that last became a private corporation before November 13, 1981 acquired before that date (or after Nov 12, 1981 under a written agreement entered on or before Nov 12, 1981), (b) property acquired by a private corporation from another private corporation with which it was not dealing at arm's length (otherwise than by virtue of a right referred to in paragraph 251(5)(b)) at the time the property was acquired, where it was designated property of the other private corporation, (c) a share acquired on a s. 51, 85(1), 85.1, 86 or 87 rollover in exchange for another share that was designated property, or (d) a s. 44 replacement property for designated property disposed of by virtue of an event in paragraph (b), (c) or (d) of 'proceeds of disposition' in s. 54.",
        "designated property means (a) any property of a private corporation that last became a private corporation before November 13, 1981",
        defLinks=["DIV-248-PROPERTY", "DIV-89-1-PRIV-CORP", "DIV-248-SHARE"],
    ),
    rule(
        "DIV-89-1-ELIG-DIV", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'eligible dividend' means (a) the portion of a taxable dividend received by a person resident in Canada, paid by a corporation resident in Canada, and designated under subsection 89(14) to be an eligible dividend, and (b) in respect of a person resident in Canada, an amount deemed by subsection 96(1.11) or 104(16) to be a taxable dividend received by the person.",
        "eligible dividend means (a) an amount that is equal to the portion of a taxable dividend that is received by a person resident in Canada, paid by a corporation resident in Canada and designated under subsection (14) to be an eligible dividend",
        defLinks=["DIV-89-1-TAXABLE-DIV", "DIV-248-PERSON", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-89-1-EEDD-A", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'excessive eligible dividend designation' (paragraph (a), CCPC or deposit insurance corporation): unless paragraph (c) applies, the amount, if any, determined by the formula (A - B) × C/A, where A is total eligible dividends paid in the year, B is max(0, GRIP at year-end), and C is the eligible dividend.",
        "unless paragraph (c) applies to the dividend, if the corporation is in the taxation year a Canadian-controlled private corporation or a deposit insurance corporation, the amount, if any, determined by the formula",
        conditions=[
            "paragraph (c) anti-avoidance does not apply",
            "corporation is a CCPC or deposit insurance corporation in the year",
            "eligDivYearShare = C / A (proportion of this eligible dividend to total eligible dividends paid in the year; 0 when A = 0)",
        ],
        overrides=[
            ov("exception", "89(1)", "unless paragraph (c) applies to the dividend,", "yields to paragraph (c) anti-avoidance rule when main purpose is artificial GRIP/LRIP manipulation"),
        ],
        formula=mul(
            excess(var("totalEligDivsPaidYear"), greater(lit(0), var("gripYearEnd"))),
            var("eligDivYearShare"),
        ),
        defLinks=["DIV-248-CORPORATION", "DIV-248-CCPC", "DIV-89-1-ELIG-DIV", "DIV-89-1-GRIP", "DIV-89-15"],
    ),
    rule(
        "DIV-89-1-EEDD-B", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'excessive eligible dividend designation' (paragraph (b), non-CCPC / non-DIC): unless paragraph (c) applies, the amount, if any, determined by the formula A × B/C, where A is the lesser of total eligible dividends paid at that time and LRIP at that time, B is the eligible dividend, and C is total eligible dividends paid at that time.",
        "unless paragraph (c) applies to the dividend, if the corporation is not a corporation described in paragraph (a), the amount, if any, determined by the formula",
        conditions=[
            "paragraph (c) anti-avoidance does not apply",
            "corporation is neither a CCPC nor a deposit insurance corporation in the year",
            "eligDivTimeShare = B / C (proportion of this eligible dividend to total eligible dividends paid at that time; 0 when C = 0)",
        ],
        overrides=[
            ov("exception", "89(1)", "unless paragraph (c) applies to the dividend,", "yields to paragraph (c) anti-avoidance rule when main purpose is artificial GRIP/LRIP manipulation"),
        ],
        formula=mul(
            lesser(var("totalEligDivsAtTime"), var("lripAtTime")),
            var("eligDivTimeShare"),
        ),
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-ELIG-DIV", "DIV-89-1-LRIP"],
    ),
    rule(
        "DIV-89-1-EEDD-C", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'excessive eligible dividend designation' (paragraph (c), anti-avoidance): an amount equal to the entire eligible dividend if it is reasonable to consider that the eligible dividend was paid in a transaction or series of transactions one of the main purposes of which was to artificially maintain or increase GRIP or artificially maintain or decrease LRIP.",
        "an amount equal to the amount of the eligible dividend, if it is reasonable to consider that the eligible dividend was paid in a transaction, or as part of a series of transactions, one of the main purposes of which was to artificially maintain or increase the corporation’s general rate income pool, or to artificially maintain or decrease the corporation’s low rate income pool;",
        defLinks=["DIV-89-1-ELIG-DIV", "DIV-248-CORPORATION", "DIV-89-1-GRIP", "DIV-89-1-LRIP"],
    ),
    rule(
        "DIV-89-1-GRF", "89", "89(1)", "definition", "the Act",
        "In this Subdivision, 'general rate factor' of a corporation for a taxation year is the day-weighted sum of 0.68 (days before 2010), 0.69 (days in 2010), 0.70 (days in 2011), and 0.72 (days after 2011).",
        "general rate factor of a corporation for a taxation year is the total of",
        amounts=[
            ("pre2010Factor", 68, 100),
            ("factor2010", 69, 100),
            ("factor2011", 70, 100),
            ("post2011Factor", 72, 100),
        ],
        defLinks=["DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-89-1-GRIP", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'general rate income pool' at the end of a particular taxation year of a taxable Canadian corporation that is a CCPC or deposit insurance corporation is the positive or negative amount A - B (explicitly permitting negative values, displacing s. 257), where A (determined before taking into consideration specified future tax consequences for the particular year) is the positive or negative amount C + D + E + F - G (preceding GRIP + general rate factor × adjusted taxable income + E [eligible dividends received plus foreign affiliate s. 113(1)(a)/(a.1)/(b)/(c) net additions split across CCPC vs deposit insurance corporation sub-limbs] + ss. 89(4)-(6) additions - G [net prior-year eligible dividends paid, or nil if s. 89(4) applies]) and B = H × (I - J) (general rate factor × reduction in preceding 3 years' full rate taxable income, read without s. 123.4(1)(a)(i)-(iii), caused by specified future tax consequences).",
        "general rate income pool at the end of a particular taxation year, of a taxable Canadian corporation that is a Canadian-controlled private corporation or a deposit insurance corporation in the particular taxation year, is the positive or negative amount determined by the formula",
        conditions=[
            "corporation is a taxable Canadian corporation that is a CCPC or deposit insurance corporation in the year",
            "explicitly 'positive or negative amount' in both EN and FR ('somme positive ou négative'), so bare sub is used (not floored at nil by s. 257)",
            "D = generalRateFactor × adjustedTaxableIncome (0.72 for taxation years after 2011); G(b) sets G = 0 when s. 89(4) applies (set prevEligDivsPaid = 0 in that case)",
            "E aggregates para (a) eligible dividends received and para (b) foreign affiliate net deductions (subpara (i)(A)-(B) for CCPCs; subpara (ii)(A)-(C) for deposit insurance corporations)",
        ],
        overrides=[
            ov("exception", "248(1)", "before taking into consideration the specified future tax consequences for the particular taxation year", "counterfactual in element A excluding specified future tax consequences"),
            ov("exception", "123.4(1)", "if that definition were read without reference to its subparagraphs (a)(i) to (iii)", "counterfactual in elements I and J modifying s. 123.4(1) full rate taxable income"),
        ],
        formula=sub(
            sub(
                add(
                    add(
                        add(var("prevGrip"), mul(var("generalRateFactor"), var("adjustedTaxableIncome"))),
                        var("gripEligDivsAndFaE"),
                    ),
                    var("gripAdditions4to6F"),
                ),
                excess(var("prevEligDivsPaid"), var("prevEedd")),
            ),
            mul(var("generalRateFactor"), excess(var("frtiPreSftcI"), var("frtiPostSftcJ"))),
        ),
        defLinks=[
            "DIV-89-1-TCC", "DIV-248-CCPC", "DIV-89-15", "DIV-89-1-GRF",
            "DIV-89-1-ATI", "DIV-89-1-ELIG-DIV", "DIV-248-FA", "DIV-248-SFTC",
            "DIV-89-1-EEDD-A",
        ],
    ),
    rule(
        "DIV-89-1-LRIP", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'low rate income pool' at any particular time in a particular taxation year of a corporation resident in Canada that is neither a CCPC nor a deposit insurance corporation is the amount determined by (A + B + C + D + E + F) - (G + H) (floored at nil by s. 257): prior-year LRIP (A) + s. 112 non-eligible dividends that became payable in the year before the particular time (B) + ss. 89(8)-(10) additions (C) + 80% of prior-year AII if substantive CCPC at any time in or (but for s. 125(7)(d)) CCPC in preceding year (D) + 80% of prior-year grossed-up SBD if not CCPC in preceding year (E) + 4× prior-year s. 130(1) deduction if investment corporation (F), less (G) non-eligible taxable dividends (excluding ss. 130.1(4)/131(1) capital gains dividends and s. 130.1(1) deductible dividends) that became payable (a) in the year before the particular time or (b) in the preceding year up to min(D, portion that did not reduce prior-year LRIP) and (H) prior EEDDs in the year before the particular time.",
        "low rate income pool , at any particular time in a particular taxation year, of a corporation (in this definition referred to as the “non-CCPC”) that is resident in Canada and is in the particular taxation year neither a Canadian-controlled private corporation nor a deposit insurance corporation, is the amount determined by the formula",
        conditions=[
            "corporation is resident in Canada and is neither a CCPC nor a deposit insurance corporation in the year",
            "floored at nil by s. 257 (no 'positive or negative' wording in EN or FR)",
            "lripAiiBaseD = prior-year AII if substantive CCPC at any time in preceding year or would (but for para (d) of CCPC in s. 125(7)) be CCPC in preceding year, else 0",
            "lripSbdBaseE = prior-year grossed-up s. 125(1) SBD if not CCPC in preceding year, else 0",
            "lripInvCorpDedBaseF = prior-year s. 130(1) deduction if investment corporation in preceding year, else 0",
        ],
        overrides=[
            ov("exception", "125(7)", "but for paragraph (d) of the definition Canadian-controlled private corporation in subsection 125(7)", "counterfactual in element D(a) capturing s. 89(11) non-CCPC electors"),
        ],
        formula=excess(
            add(
                add(
                    add(var("prevLrip"), var("lripNonEligS112DivsB")),
                    add(var("lripAdditions8to10C"), rate("80/100", var("lripAiiBaseD"))),
                ),
                add(rate("80/100", var("lripSbdBaseE")), rate("4/1", var("lripInvCorpDedBaseF"))),
            ),
            add(var("lripNonEligDivsPayableG"), var("lripPriorEeddH")),
        ),
        amounts=[("lripAiiRate", 80, 100), ("lripSbdRate", 80, 100), ("lripInvCorpMultiple", 4, 1)],
        defLinks=[
            "DIV-248-CORPORATION", "DIV-248-CCPC", "DIV-89-15", "DIV-89-1-TAXABLE-DIV",
            "DIV-89-1-ELIG-DIV", "DIV-248-SCCPC", "DIV-129-4-AII", "DIV-248-INV-CORP",
            "DIV-89-1-EEDD-B",
        ],
    ),
    rule(
        "DIV-89-1-PUC", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'paid-up capital' at any particular time means: (a) per share, class PUC divided by issued and outstanding shares of the class; (b) per class, (i) before May 7, 1974 corporate-law PUC without reference to the Act, (ii) May 7, 1974 to March 31, 1977 computed under the 1952 Act as of March 31, 1977, and (iii) after March 31, 1977 corporate-law PUC without reference to the Act except ss. 51(3), 66.3(2), 66.3(4), 84.1, 84.2, 85(2.1), 85.1(2.1), 85.1(8), 86(2.1), 87(3), 87(9), 128.1(1)(c.3), 128.1(2), 128.1(3), 135.2, 138(11.7), 139.1(6), 139.1(7), 148(7), 192(4.1), 194(4.1), 212.1 and 212.3 (with a deeming rule for cooperatives under s. 136(2) and credit unions lacking statutory PUC equal to the amount, if any, by which amounts received exceed repayments); and (c) for all shares, the sum of all class PUCs.",
        "paid-up capital at any particular time means,",
        overrides=[
            ov("exception", "89(1)", "computed without reference to the provisions of this Act except", "closed statutory list of ITA adjustments to corporate-law paid-up capital in para (b)(iii)"),
            ov("deeming", "89(1)", "shall be deemed to be the amount, if any, by which", "deems paid-up capital for cooperatives and credit unions whose incorporating statute lacks statutory PUC"),
        ],
        defLinks=["DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-89-1-PRIV-CORP", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'private corporation' at any particular time means a corporation resident in Canada that is not a public corporation and is not controlled by one or more public corporations (other than prescribed venture capital corporations) or prescribed federal Crown corporations or any combination thereof; with deeming rules (a)-(b) fixing when a corporation continuously private since 1972 or incorporation last became a private corporation.",
        "private corporation at any particular time means a corporation that, at the particular time, is resident in Canada, is not a public corporation and is not controlled by one or more public corporations",
        overrides=[
            ov("forGreaterCertainty", "89(1)", "for greater certainty,", "fixes when a continuously private corporation last became a private corporation"),
            ov("deeming", "89(1)", "shall be deemed to have last become a private corporation at the end of its 1971 taxation year", "paragraph (a) deeming for pre-1972 private corporations"),
            ov("deeming", "89(1)", "shall be deemed to have last become a private corporation immediately before the time of its incorporation", "paragraph (b) deeming for post-1971 private corporations"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-PUB-CORP", "DIV-248-PRESCRIBED"],
    ),
    rule(
        "DIV-89-1-PUB-CORP", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'public corporation' at any particular time means a corporation resident in Canada: (a) with a class of shares listed on a designated stock exchange in Canada; (b) other than a prescribed labour-sponsored venture capital corporation, that after June 18, 1971 elected before the particular time or was designated in writing by the Minister before the day that is 30 days before the day including the particular time while complying with prescribed shareholder/dispersal/trading conditions (and has not ceased under (c)); or (c) other than a prescribed LSVCC, that was previously a public corporation after June 18, 1971 unless it elected before the particular time or was designated by the Minister before the day 30 days prior not to be one; with an election to deem public status from the start of the first taxation year.",
        "public corporation at any particular time means (a) a corporation that is resident in Canada at the particular time if at that time a class of shares of the capital stock of the corporation is listed on a designated stock exchange in Canada,",
        overrides=[
            ov("deeming", "89(1)", "deemed to have been a public corporation from the beginning of the year until the time when it so became a public corporation", "retroactive first-year public corporation election deeming"),
        ],
        amounts=[("ministerDesignationLeadDays", 30, 1)],
        defLinks=["DIV-248-CORPORATION", "DIV-248-SHARE", "DIV-248-DSE", "DIV-248-PRESCRIBED", "DIV-248-MINISTER", "DIV-248-FILING-DUE"],
    ),
    rule(
        "DIV-89-1-TCC", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'taxable Canadian corporation' means a corporation that, at the relevant time, (a) was a Canadian corporation, and (b) was not, by reason of a statutory provision, exempt from tax under Part I.",
        "taxable Canadian corporation means a corporation that, at the time the expression is relevant, (a) was a Canadian corporation, and (b) was not, by reason of a statutory provision, exempt from tax under this Part;",
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-CAN-CORP"],
    ),
    rule(
        "DIV-89-1-TAXABLE-DIV", "89", "89(1)", "definition", "the Act",
        "In this Subdivision (and Act-wide via s. 248(1)), 'taxable dividend' means a dividend other than (a) a dividend for which the paying corporation elected under pre-1979 subsection 83(1) or under subsection 83(2), and (b) a qualifying dividend paid by a public corporation on a prescribed class of tax-deferred preferred shares within subsection 83(1).",
        "taxable dividend means a dividend other than (a) a dividend in respect of which the corporation paying the dividend has elected in accordance with subsection 83(1) as it read prior to 1979 or in accordance with subsection 83(2),",
        defLinks=["DIV-248-DIVIDEND", "DIV-248-CORPORATION", "DIV-89-1-PUB-CORP", "DIV-248-SHARE", "DIV-83-6"],
    ),
    # --- ss. 89(1.01) through 89(15) ---
    rule(
        "DIV-89-1.01", "89", "89(1.01)", "definition", "the Act",
        "The definitions in subsection 138(12) apply to section 89.",
        "The definitions in subsection 138(12) apply to this section.",
    ),
    rule(
        "DIV-89-1.1", "89", "89(1.1)", "duty", "corporation becoming a CCPC",
        "Where after March 31, 1977 a corporation that was previously a private corporation controlled directly or indirectly by non-resident persons becomes a CCPC (other than by a change in shareholder residence), its capital dividend account immediately before that time shall be deducted in computing its capital dividend account at and after that time.",
        "in computing the corporation’s capital dividend account at and after the particular time there shall be deducted the amount of the corporation’s capital dividend account immediately before the particular time.",
        overrides=[
            ov("exception", "89(1)", "there shall be deducted the amount of the corporation’s capital dividend account immediately before the particular time", "grinds pre-existing CDA to nil upon non-resident-controlled private corporation becoming a CCPC"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-PRIV-CORP", "DIV-248-NONRES", "DIV-248-CCPC", "DIV-89-1-CDA", "DIV-248-SHAREHOLDER"],
    ),
    rule(
        "DIV-89-1.2", "89", "89(1.2)", "duty", "corporation ceasing to be Part I tax-exempt",
        "Where after November 26, 1987 a corporation ceases to be exempt from tax under Part I on its taxable income, its capital dividend account (computed without reference to s. 89(1.2)) immediately after that time shall be deducted in computing its capital dividend account at and after that time.",
        "in computing the corporation’s capital dividend account at and after the particular time there shall be deducted the amount of the corporation’s capital dividend account (computed without reference to this subsection) immediately after the particular time.",
        overrides=[
            ov("exception", "89(1)", "there shall be deducted the amount of the corporation’s capital dividend account", "grinds pre-existing CDA to nil when a corporation ceases to be exempt from Part I tax"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-TAXABLE-INC", "DIV-89-1-CDA"],
    ),
    rule(
        "DIV-89-2A", "89", "89(2)(a)", "definition", "the Act",
        "For section 89, a corporation that was a beneficiary under a life insurance policy on June 28, 1982 is deemed not to have been a beneficiary on or before June 28, 1982 if after December 1, 1982 a prescribed premium was paid or there was a prescribed increase in any death benefit under the policy.",
        "it shall be deemed not to have been a beneficiary under such a policy on or before June 28, 1982 where at any time after December 1, 1982 a prescribed premium has been paid under the policy or there has been a prescribed increase in any benefit on death under the policy;",
        overrides=[
            ov("deeming", "89(1)", "shall be deemed not to have been a beneficiary under such a policy on or before June 28, 1982", "disqualifies pre-June 28, 1982 beneficiary status under CDA paragraph (d)(i)"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-LIP", "DIV-248-PRESCRIBED"],
    ),
    rule(
        "DIV-89-2B", "89", "89(2)(b)", "definition", "the Act",
        "For section 89, a corporation that becomes a beneficiary under a life insurance policy by virtue of an amalgamation or winding-up to which subsection 87(1) or 88(1) applies is deemed to have been a beneficiary throughout the period during which its predecessor or subsidiary was a beneficiary.",
        "it shall be deemed to have been a beneficiary under the policy throughout the period during which its predecessor or subsidiary, as the case may be, was a beneficiary under the policy.",
        overrides=[
            ov("deeming", "89(1)", "shall be deemed to have been a beneficiary under the policy throughout the period", "preserves predecessor/subsidiary beneficiary continuity for CDA paragraph (d)"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-LIP"],
    ),
    rule(
        "DIV-89-3", "89", "89(3)", "definition", "corporation or Minister",
        "Where a dividend becomes payable at the same time on more than one class of shares, for sections 83, 84 and 88 the dividends are deemed to become payable at different times in the order designated (a) by the corporation on or before its return filing-due date for that year, or (b) in any other case, by the Minister.",
        "the dividend on any such class of shares shall be deemed to become payable at a different time than the dividend on the other class or classes of shares and to become payable in the order designated",
        overrides=[
            ov("deeming", "83(2)", "shall be deemed to become payable at a different time", "orders simultaneous dividends across classes for CDA and s. 83/84/88 purposes"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-248-MINISTER"],
    ),
    rule(
        "DIV-89-4", "89", "89(4)", "permission", "corporation becoming a CCPC or deposit insurance corporation",
        "If a corporation is a CCPC or deposit insurance corporation in a particular taxation year after being a non-CCPC/non-DIC resident corporation in the preceding year, there may be included in computing its GRIP at the end of the particular year the formula amount A + B + C - D - E - F - G - H (floored at nil by s. 257): (A) cost amount of property, (B) money on hand, (C) excess of hypothetical unlimited-income s. 111(1) losses over actual s. 111(1) losses deducted in the preceding year, less (D) debts and obligations, (E) paid-up capital of all issued and outstanding shares, (F) reserves deducted in the preceding year, (G) capital dividend account immediately before preceding year-end, and (H) low rate income pool immediately before preceding year-end.",
        "there may be included in computing the corporation’s general rate income pool at the end of the particular taxation year, the amount determined by the formula",
        conditions=[
            "no 'positive or negative' clause, so s. 257 floors A + B + C - D - E - F - G - H at nil; C is itself floored ('the amount, if any, by which')",
        ],
        formula=excess(
            add(add(var("costAmountPropA"), var("moneyOnHandB")), excess(var("unlimitedS111LossesC1"), var("deductedS111LossesC2"))),
            add(add(add(var("debtsObligationsD"), var("paidUpCapitalE")), var("reservesDeductedF")), add(var("cdaPriorG"), var("lripPriorH"))),
        ),
        defLinks=[
            "DIV-248-CORPORATION", "DIV-248-CCPC", "DIV-89-15", "DIV-89-1-GRIP",
            "DIV-248-PROPERTY", "DIV-89-1-PUC", "DIV-89-1-CDA", "DIV-89-1-LRIP",
        ],
    ),
    rule(
        "DIV-89-5A", "89", "89(5)(a)", "duty", "new corporation after amalgamation",
        "If a CCPC or deposit insurance corporation is formed by a s. 87(1) amalgamation, there shall be included in its GRIP at the end of its first taxation year, for each predecessor that was a CCPC or DIC in its last taxation year, the positive or negative amount A - B (bare sub, displacing s. 257), where A is the predecessor's GRIP at the end of its last year and B is the excess of eligible dividends paid over EEDDs in that last year.",
        "there shall be included in computing the new corporation’s general rate income pool at the end of its first taxation year the total of all amounts each of which is",
        conditions=[
            "explicitly 'the positive or negative amount determined ... by the formula A - B' (bare sub); B is 'the amount, if any, by which' (excess)",
        ],
        formula=sub(var("prevCcpcGripI"), excess(var("prevCcpcEligPaidJ1"), var("prevCcpcEeddJ2"))),
        defLinks=["DIV-248-CCPC", "DIV-89-15", "DIV-89-1-GRIP", "DIV-89-1-ELIG-DIV", "DIV-89-1-EEDD-A"],
    ),
    rule(
        "DIV-89-5B", "89", "89(5)(b)", "duty", "new corporation after amalgamation",
        "For each non-CCPC/non-DIC predecessor in a s. 87(1) amalgamation forming a CCPC or deposit insurance corporation, there shall be included in the new corporation's first-year-end GRIP the formula amount A + B + C - D - E - F - G - H (floored at nil by s. 257: cost amount + money + excess undeducted s. 111(1) losses, less debts, PUC, reserves, CDA, and LRIP of the non-CCPC predecessor).",
        "in respect of a predecessor corporation (in this paragraph referred to as the “non-CCPC predecessor”) that was, in its taxation year that ended immediately before the amalgamation",
        conditions=[
            "no 'resident in Canada' condition on the non-CCPC predecessor in s. 89(5)(b)",
            "floored at nil by s. 257 (no 'positive or negative' clause)",
        ],
        formula=excess(
            add(add(var("costAmountPropA"), var("moneyOnHandB")), excess(var("unlimitedS111LossesC1"), var("deductedS111LossesC2"))),
            add(add(add(var("debtsObligationsD"), var("paidUpCapitalE")), var("reservesDeductedF")), add(var("cdaPriorG"), var("lripPriorH"))),
        ),
        defLinks=["DIV-248-CCPC", "DIV-89-15", "DIV-89-1-GRIP", "DIV-89-1-PUC", "DIV-89-1-CDA", "DIV-89-1-LRIP"],
    ),
    rule(
        "DIV-89-6A", "89", "89(6)(a)", "duty", "parent corporation after s. 88(1) winding-up",
        "If s. 88(1) applies to the winding-up of a CCPC or deposit insurance corporation subsidiary into a CCPC or DIC parent, there shall be included in the parent's GRIP at the end of the taxation year immediately following the year it receives the subsidiary's assets the positive or negative amount A - B (bare sub: subsidiary GRIP at end of its last year minus excess of eligible dividends paid over EEDDs in that last year).",
        "there shall be included in computing the parent’s general rate income pool at the end of its taxation year that immediately follows the taxation year during which it receives the assets of the subsidiary on the winding-up",
        conditions=[
            "explicitly 'the positive or negative amount determined by the formula A - B' (bare sub); B is floored excess",
        ],
        formula=sub(var("prevCcpcGripI"), excess(var("prevCcpcEligPaidJ1"), var("prevCcpcEeddJ2"))),
        defLinks=["DIV-248-CCPC", "DIV-89-15", "DIV-89-1-GRIP", "DIV-89-1-ELIG-DIV", "DIV-89-1-EEDD-A"],
    ),
    rule(
        "DIV-89-6B", "89", "89(6)(b)", "duty", "parent corporation after s. 88(1) winding-up",
        "If s. 88(1) applies to the winding-up of a non-CCPC/non-DIC subsidiary into a CCPC or deposit insurance corporation parent, there shall be included in the parent's GRIP at the end of the following taxation year the formula amount A + B + C - D - E - F - G - H (floored at nil by s. 257: subsidiary cost amount + money + excess undeducted s. 111(1) losses, less debts, PUC, reserves, CDA, and LRIP).",
        "in any other case, the amount determined by the formula",
        conditions=[
            "floored at nil by s. 257 (no 'positive or negative' clause)",
        ],
        formula=excess(
            add(add(var("costAmountPropA"), var("moneyOnHandB")), excess(var("unlimitedS111LossesC1"), var("deductedS111LossesC2"))),
            add(add(add(var("debtsObligationsD"), var("paidUpCapitalE")), var("reservesDeductedF")), add(var("cdaPriorG"), var("lripPriorH"))),
        ),
        defLinks=["DIV-248-CCPC", "DIV-89-15", "DIV-89-1-GRIP", "DIV-89-1-PUC", "DIV-89-1-CDA", "DIV-89-1-LRIP"],
    ),
    rule(
        "DIV-89-7", "89", "89(7)", "definition", "the Act",
        "Transitional 2006 GRIP: if a corporation was (or, but for a s. 89(11) election, would have been) a CCPC throughout its first taxation year including any part of January 1, 2006, its GRIP at the end of its immediately preceding taxation year is deemed to be max(0, A - B), where A is the total of: (a) 63% of full rate taxable income (s. 123.4(1), before SFTC) for taxation years ended after 2000 and before 2004, (b) 63% of full rate taxable income (read without subparagraphs 123.4(1)(a)(i) and (ii), before SFTC) for taxation years ended after 2003 and before 2006, and (c) amounts deductible under s. 112(1) for years ended after 2000 and before 2006 on dividends from a connected payer corporation (s. 186(4)) reasonably attributable to amounts described (or that would be described if s. 89(7) applied to the payer) in paras (a)-(c) of the payer; and B is all taxable dividends paid in those years.",
        "its general rate income pool at the end of its immediately preceding taxation year is deemed to be the greater of nil and the amount determined by the formula",
        overrides=[
            ov("deeming", "89(1)", "is deemed to be the greater of nil and the amount determined by the formula", "deems opening pre-2006 GRIP balance"),
            ov("exception", "89(11)", "but for an election under subsection (11)", "disregards a s. 89(11) non-CCPC election in testing 2006 CCPC status"),
            ov("exception", "123.4(1)", "if that definition were read without reference to its subparagraphs (a)(i) and (ii)", "counterfactual modifying s. 123.4(1) FRTI in paragraph (b)"),
            ov("exception", "89(7)", "if this subsection applied to the payer corporation would be", "counterfactual payer look-through in paragraph (c)"),
        ],
        amounts=[("transitional2006FrtiRate", 63, 100)],
        defLinks=["DIV-248-CORPORATION", "DIV-248-CCPC", "DIV-89-1-GRIP", "DIV-248-SFTC", "DIV-186-4", "DIV-89-1-TAXABLE-DIV"],
    ),
    rule(
        "DIV-89-8", "89", "89(8)", "duty", "corporation ceasing to be a CCPC or deposit insurance corporation",
        "If a corporation is neither a CCPC nor a deposit insurance corporation in a particular taxation year after being a CCPC or DIC in its preceding year, there shall be included in computing its LRIP at any time in the particular year the formula amount A + B + C - D - E - F - G - H (floored at nil by s. 257): cost amount (A) + money (B) + excess undeducted s. 111(1) losses (C), less debts/obligations (D), PUC (E), reserves deducted in preceding year (F), G = prior CDA ONLY if not a private corporation in the particular year (else nil), and H = the positive or negative amount I - J (bare sub: preceding GRIP minus excess of preceding eligible dividends paid over preceding EEDDs).",
        "there shall be included in computing the corporation’s low rate income pool at any time in the particular taxation year the amount determined by the formula",
        conditions=[
            "cdaPriorG = preceding-year-end CDA ONLY if corporation is not a private corporation in the particular year, else 0",
            "H = I - J is explicitly 'the positive or negative amount' (bare sub), while outer A+B+C-D-E-F-G-H is floored at nil by s. 257",
        ],
        formula=excess(
            add(add(var("costAmountPropA"), var("moneyOnHandB")), excess(var("unlimitedS111LossesC1"), var("deductedS111LossesC2"))),
            add(
                add(add(var("debtsObligationsD"), var("paidUpCapitalE")), var("reservesDeductedF")),
                add(var("cdaPriorG"), sub(var("prevCcpcGripI"), excess(var("prevCcpcEligPaidJ1"), var("prevCcpcEeddJ2")))),
            ),
        ),
        defLinks=[
            "DIV-248-CORPORATION", "DIV-248-CCPC", "DIV-89-15", "DIV-89-1-LRIP",
            "DIV-89-1-GRIP", "DIV-89-1-PUC", "DIV-89-1-CDA", "DIV-89-1-PRIV-CORP",
            "DIV-89-1-ELIG-DIV", "DIV-89-1-EEDD-A",
        ],
    ),
    rule(
        "DIV-89-9A", "89", "89(9)(a)", "duty", "non-CCPC new corporation after amalgamation",
        "If a resident corporation that is neither a CCPC nor a deposit insurance corporation is formed by an amalgamation or merger involving at least one taxable Canadian corporation, there shall be included in its LRIP at any time in its first taxation year, for each predecessor that was neither a CCPC nor a DIC in its last taxation year, that predecessor's LRIP at the end of that year.",
        "there shall be included in computing the new corporation’s low rate income pool at any time in its first taxation year the total of all amounts each of which is",
        defLinks=["DIV-248-CORPORATION", "DIV-248-CCPC", "DIV-89-15", "DIV-89-1-TCC", "DIV-89-1-LRIP"],
    ),
    rule(
        "DIV-89-9B", "89", "89(9)(b)", "duty", "non-CCPC new corporation after amalgamation",
        "If a resident corporation that is neither a CCPC nor a deposit insurance corporation is formed by an amalgamation or merger of two or more corporations one or more of which is a taxable Canadian corporation, for each predecessor that was a CCPC or deposit insurance corporation throughout its last taxation year before the amalgamation, there shall be included in the new corporation's LRIP at any time in its first taxation year the formula amount A + B + C - D - E - F - G - H (floored at nil by s. 257), where G is the predecessor's CDA ONLY if the new corporation is not a private corporation in its first year (else nil) and H is the positive or negative amount I - J (bare sub: predecessor GRIP minus net eligible dividends paid).",
        "in respect of a predecessor corporation (in this paragraph referred to as the “CCPC predecessor”) that was, throughout its taxation year that ended immediately before the amalgamation",
        conditions=[
            "requires CCPC predecessor to have been a CCPC or DIC THROUGHOUT ('tout au long') its last taxation year",
            "cdaPriorG = predecessor CDA ONLY if new corporation is not a private corporation in its first year, else 0",
            "H = I - J is explicitly 'the positive or negative amount' (bare sub); outer formula floored at nil by s. 257",
        ],
        formula=excess(
            add(add(var("costAmountPropA"), var("moneyOnHandB")), excess(var("unlimitedS111LossesC1"), var("deductedS111LossesC2"))),
            add(
                add(add(var("debtsObligationsD"), var("paidUpCapitalE")), var("reservesDeductedF")),
                add(var("cdaPriorG"), sub(var("prevCcpcGripI"), excess(var("prevCcpcEligPaidJ1"), var("prevCcpcEeddJ2")))),
            ),
        ),
        defLinks=["DIV-248-CORPORATION", "DIV-248-CCPC", "DIV-89-15", "DIV-89-1-TCC", "DIV-89-1-LRIP", "DIV-89-1-GRIP", "DIV-89-1-CDA", "DIV-89-1-PUC", "DIV-89-1-PRIV-CORP"],
    ),
    rule(
        "DIV-89-10A", "89", "89(10)(a)", "duty", "non-CCPC parent after winding-up",
        "If in a particular taxation year a non-CCPC/non-DIC parent receives all or substantially all of a subsidiary's assets distributed on a dissolution or winding-up in the particular taxation year, and the subsidiary was neither a CCPC nor a DIC in its last taxation year, there shall be included in the parent's LRIP at any time in the particular taxation year at or after the end of the subsidiary's last year the subsidiary's LRIP immediately before the end of that taxation year.",
        "there shall be included in computing the parent’s low rate income pool at any time in the particular taxation year that is at or after the end of the subsidiary’s taxation year",
        defLinks=["DIV-248-CORPORATION", "DIV-248-CCPC", "DIV-89-15", "DIV-89-1-LRIP"],
    ),
    rule(
        "DIV-89-10B", "89", "89(10)(b)", "duty", "non-CCPC parent after winding-up",
        "If in a particular taxation year all or substantially all of the assets of a subsidiary were distributed to a non-CCPC/non-DIC parent on a dissolution or winding-up and the subsidiary was a CCPC or DIC in its last taxation year, there shall be included in the parent's LRIP at any time in the particular taxation year at or after the end of the subsidiary's last year the formula amount A + B + C - D - E - F - G - H (floored at nil by s. 257), where G is the subsidiary's CDA ONLY if the parent is not a private corporation in the particular year (else nil) and H is the positive or negative amount I - J (bare sub: subsidiary GRIP minus net eligible dividends paid).",
        "in any other case, the amount determined by the formula",
        conditions=[
            "cdaPriorG = subsidiary CDA ONLY if parent is not a private corporation in the particular year, else 0",
            "H = I - J is explicitly 'the positive or negative amount' (bare sub); outer formula floored at nil by s. 257",
        ],
        formula=excess(
            add(add(var("costAmountPropA"), var("moneyOnHandB")), excess(var("unlimitedS111LossesC1"), var("deductedS111LossesC2"))),
            add(
                add(add(var("debtsObligationsD"), var("paidUpCapitalE")), var("reservesDeductedF")),
                add(var("cdaPriorG"), sub(var("prevCcpcGripI"), excess(var("prevCcpcEligPaidJ1"), var("prevCcpcEeddJ2")))),
            ),
        ),
        defLinks=["DIV-248-CORPORATION", "DIV-248-CCPC", "DIV-89-15", "DIV-89-1-LRIP", "DIV-89-1-GRIP", "DIV-89-1-CDA", "DIV-89-1-PUC", "DIV-89-1-PRIV-CORP"],
    ),
    rule(
        "DIV-89-11", "89", "89(11)", "permission", "corporation",
        "Subject to subsection 89(12), a corporation that files an election in prescribed form with the Minister on or before its filing-due date for a particular taxation year is deemed, for the purposes described in paragraph (d) of the definition 'Canadian-controlled private corporation' in subsection 125(7), not to be a CCPC at any time in or after that taxation year.",
        "Subject to subsection (12), a corporation that files with the Minister on or before its filing-due date for a particular taxation year an election in prescribed form to have this subsection apply is deemed for the purposes described in paragraph (d) of the definition Canadian-controlled private corporation in subsection 125(7) not to be a Canadian-controlled private corporation at any time in or after the particular taxation year.",
        overrides=[
            ov("subjectTo", "89(12)", "Subject to subsection (12),", "yields to revocation of the non-CCPC election under s. 89(12)"),
            ov("deeming", "125(7)", "is deemed for the purposes described in paragraph (d) of the definition Canadian-controlled private corporation in subsection 125(7) not to be a Canadian-controlled private corporation", "elective non-CCPC status for eligible dividend / GRIP-LRIP rules"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-MINISTER", "DIV-248-FILING-DUE", "DIV-248-PRESCRIBED", "DIV-248-CCPC"],
    ),
    rule(
        "DIV-89-12", "89", "89(12)", "permission", "corporation",
        "If a corporation files with the Minister on or before its filing-due date for a particular taxation year a notice in prescribed form revoking a s. 89(11) election as of the end of that year, the election ceases to apply at the end of that particular taxation year.",
        "If a corporation files with the Minister on or before its filing-due date for a particular taxation year a notice in prescribed form revoking, as of the end of the particular taxation year, an election described in subsection (11), the election ceases to apply to the corporation at the end of the particular taxation year.",
        overrides=[
            ov("exception", "89(11)", "the election ceases to apply to the corporation at the end of the particular taxation year.", "terminates a prior s. 89(11) non-CCPC election"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-MINISTER", "DIV-248-FILING-DUE", "DIV-248-PRESCRIBED"],
    ),
    rule(
        "DIV-89-13", "89", "89(13)", "applicationGate", "Minister and corporation",
        "If a corporation has revoked an election under subsection 89(12), any subsequent election under subsection 89(11) or subsequent revocation under subsection 89(12) is invalid unless (a) the Minister consents in writing and (b) the corporation complies with any conditions imposed by the Minister.",
        "If a corporation has, under subsection (12), revoked an election, any subsequent election under subsection (11) or subsequent revocation under subsection (12) is invalid unless",
        overrides=[
            ov("exception", "89(11)", "any subsequent election under subsection (11) or subsequent revocation under subsection (12) is invalid unless", "gates repeat non-CCPC elections behind Ministerial written consent"),
            ov("exception", "89(12)", "any subsequent election under subsection (11) or subsequent revocation under subsection (12) is invalid unless", "gates repeat revocations behind Ministerial written consent"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-MINISTER"],
    ),
    rule(
        "DIV-89-14", "89", "89(14)", "permission", "corporation",
        "A corporation designates a portion of a dividend it pays at any time to be an eligible dividend by notifying in writing at that time each person or partnership to whom the dividend is paid that the portion of the dividend is an eligible dividend.",
        "A corporation designates a portion of a dividend it pays at any time to be an eligible dividend by notifying in writing at that time each person or partnership to whom the dividend is paid that the portion of the dividend is an eligible dividend.",
        defLinks=["DIV-248-CORPORATION", "DIV-248-DIVIDEND", "DIV-89-1-ELIG-DIV", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-89-14.1", "89", "89(14.1)", "power", "Minister",
        "If in the Minister's opinion it would be just and equitable to permit a s. 89(14) eligible dividend designation to be made before the day that is three years after the day on which the designation was required to be made, the designation is deemed to have been made at the time it was required to be made.",
        "If, in the opinion of the Minister, the circumstances are such that it would be just and equitable to permit a designation under subsection (14) to be made before the day that is three years after the day on which the designation was required to be made, the designation is deemed to have been made at the time the designation was required to be made.",
        overrides=[
            ov("deeming", "89(14)", "the designation is deemed to have been made at the time the designation was required to be made.", "retroactively validates a late s. 89(14) eligible dividend designation within 3 years"),
        ],
        amounts=[("lateDesignationWindowYears", 3, 1)],
        defLinks=["DIV-248-MINISTER"],
    ),
    rule(
        "DIV-89-14.2", "89", "89(14.2)", "power", "Minister",
        "If, as a consequence of subparagraph (a)(iii) of the definition 'eligible refundable dividend tax on hand' in subsection 129(4), in the Minister's opinion it would be just and equitable to permit a s. 89(14) designation before the day that is six years after the required day, the designation is deemed to have been made at the required time.",
        "If, as a consequence of the application of subparagraph (a)(iii) of the definition eligible refundable dividend tax on hand in subsection 129(4), in the opinion of the Minister, the circumstances are such that it would be just and equitable to permit a designation under subsection (14) to be made before the day that is six years after the day on which the designation was required to be made, the designation is deemed to have been made at the time the designation was required to be made.",
        overrides=[
            ov("deeming", "89(14)", "the designation is deemed to have been made at the time the designation was required to be made.", "extended 6-year late designation window for transitional 2019 ERDTOH dividends"),
        ],
        amounts=[("transitionalLateDesignationWindowYears", 6, 1)],
        defLinks=["DIV-129-4-ERDTOH", "DIV-248-MINISTER"],
    ),
    rule(
        "DIV-89-15", "89", "89(15)", "definition", "the Act",
        "For paragraphs 87(2)(vv) and (ww) (including, for greater certainty, as provided under paragraph 88(1)(e.2)), the definitions EEDD, GRIP and LRIP in s. 89(1), and ss. 89(4)-(6) and (8)-(10), a corporation is a 'deposit insurance corporation' if it would be one under s. 137.1(5) read without reference to paragraph (b) and if this Act were read without reference to subsection 137.1(5.1).",
        "a corporation is a deposit insurance corporation if it would be a deposit insurance corporation as defined in the definition deposit insurance corporation in subsection 137.1(5) were that definition read without reference to its paragraph (b) and were this Act read without reference to subsection 137.1(5.1).",
        overrides=[
            ov("forGreaterCertainty", "88(1)(e.2)", "for greater certainty, in applying those paragraphs as provided under paragraph 88(1)(e.2)", "confirms s. 89(15) scope covers s. 88(1)(e.2) winding-up carryovers"),
            ov("exception", "137.1(5)", "were that definition read without reference to its paragraph (b)", "counterfactual omitting para (b) of s. 137.1(5) deposit insurance corporation definition"),
            ov("exception", "137.1(5.1)", "were this Act read without reference to subsection 137.1(5.1)", "counterfactual omitting s. 137.1(5.1)"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-EEDD-A", "DIV-89-1-GRIP", "DIV-89-1-LRIP"],
    ),
]


# =====================================================================
# PART B — DIVIDEND INCLUSION, GROSS-UP & TAX CREDIT (ss. 82, 121)
# =====================================================================

DATA += [
    rule(
        "DIV-82-1A", "82", "82(1)(a)", "duty", "taxpayer",
        "In computing income for a taxation year, a taxpayer shall include the amount, if any, by which (i) all taxable dividends (other than eligible dividends and amounts in paras (c), (d) or (e)) received in the year from corporations resident in Canada exceeds (ii) if an individual, amounts paid or deemed under s. 260(12)(b) paid in the year and deemed under s. 260(5.1) received by another person as a non-eligible taxable dividend.",
        "the total of all amounts, other than eligible dividends and amounts described in paragraph (c), (d) or (e), received by the taxpayer in the taxation year from corporations resident in Canada as, on account of, in lieu of payment of or in satisfaction of, taxable dividends,",
        conditions=[
            "nonEligSlaDeemedPaid = 0 unless taxpayer is an individual with s. 260(5.1) securities lending arrangement dividend compensation payments",
            "excludes eligible dividends (captured in 82(1)(a.1)) and amounts described in paras (c), (d) or (e)",
        ],
        formula=excess(var("nonEligDivsReceived"), var("nonEligSlaDeemedPaid")),
        defLinks=["DIV-248-TAXPAYER", "DIV-89-1-ELIG-DIV", "DIV-248-CORPORATION", "DIV-89-1-TAXABLE-DIV", "DIV-248-INDIVIDUAL", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-82-1A1", "82", "82(1)(a.1)", "duty", "taxpayer",
        "In computing income for a taxation year, a taxpayer shall include the amount, if any, by which (i) all eligible dividends (other than amounts included because of paras (c), (d) or (e)) received in the year from corporations resident in Canada exceeds (ii) if an individual, amounts paid or deemed under s. 260(12)(b) paid in the year and deemed under s. 260(5.1) received by another person as an eligible dividend.",
        "the total of all amounts, other than amounts included in computing the income of the taxpayer because of paragraph (c), (d) or (e), received by the taxpayer in the taxation year from corporations resident in Canada as, on account of, in lieu of payment of or in satisfaction of, eligible dividends,",
        conditions=[
            "eligSlaDeemedPaid = 0 unless taxpayer is an individual with s. 260(5.1) SLA eligible dividend payments",
            "excludes amounts included under paras (c), (d) or (e)",
        ],
        formula=excess(var("eligDivsReceived"), var("eligSlaDeemedPaid")),
        defLinks=["DIV-248-TAXPAYER", "DIV-248-CORPORATION", "DIV-89-1-ELIG-DIV", "DIV-248-INDIVIDUAL", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-82-1B-I", "82", "82(1)(b)(i)", "duty", "individual (other than a trust that is a registered charity)",
        "If the taxpayer is an individual other than a trust that is a registered charity, the taxpayer shall include the non-eligible dividend gross-up equal to the paragraph 82(1)(a) amount multiplied by 15% for taxation years after 2018 (clause (B); formula operative for post-2018 years) or 16% for the 2018 taxation year (clause (A)).",
        "if the taxpayer is an individual, other than a trust that is a registered charity, the total of (i) the product of the amount determined under paragraph (a) in respect of the taxpayer for the taxation year multiplied by",
        conditions=[
            "taxpayer is an individual other than a trust that is a registered charity",
            "formula encodes clause 82(1)(b)(i)(B) ('for taxation years after 2018', 15%); clause (A) ('for the 2018 taxation year', 16%) is recorded in amounts and applies only to the 2018 taxation year",
        ],
        formula=rate("15/100", var("nonEligNetDivs")),
        amounts=[("nonEligGrossUp2018", 16, 100), ("nonEligGrossUpPost2018", 15, 100)],
        defLinks=["DIV-248-TAXPAYER", "DIV-248-INDIVIDUAL", "DIV-248-TRUST"],
    ),
    rule(
        "DIV-82-1B-II", "82", "82(1)(b)(ii)", "duty", "individual (other than a trust that is a registered charity)",
        "If the taxpayer is an individual other than a trust that is a registered charity, the taxpayer shall include the eligible dividend gross-up equal to the paragraph 82(1)(a.1) amount multiplied by 38% for taxation years that end after 2011 (clause (D); formula operative for years ending after 2011), or 45% (years ending after 2005 and before 2010), 44% (2010), 41% (2011).",
        "the product of the amount determined under paragraph (a.1) in respect of the taxpayer for the taxation year multiplied by",
        conditions=[
            "taxpayer is an individual other than a trust that is a registered charity",
            "formula encodes clause 82(1)(b)(ii)(D) ('for taxation years that end after 2011', 38%); historical rates in clauses (A) ('end after 2005 and before 2010', 45%), (B) (2010, 44%), and (C) (2011, 41%) are recorded in amounts",
        ],
        formula=rate("38/100", var("eligNetDivs")),
        amounts=[
            ("eligGrossUp2006to2009", 45, 100),
            ("eligGrossUp2010", 44, 100),
            ("eligGrossUp2011", 41, 100),
            ("eligGrossUpPost2011", 38, 100),
        ],
        defLinks=["DIV-248-TAXPAYER", "DIV-248-INDIVIDUAL", "DIV-248-TRUST"],
    ),
    rule(
        "DIV-82-1C", "82", "82(1)(c)", "duty", "taxpayer",
        "In computing income for a taxation year, a taxpayer shall include (without gross-up) all taxable dividends received in the year from corporations resident in Canada under dividend rental arrangements of the taxpayer.",
        "all taxable dividends received by the taxpayer in the taxation year, from corporations resident in Canada, under dividend rental arrangements of the taxpayer;",
        defLinks=["DIV-89-1-TAXABLE-DIV", "DIV-248-TAXPAYER", "DIV-248-CORPORATION", "DIV-248-DRA"],
    ),
    rule(
        "DIV-82-1D", "82", "82(1)(d)", "duty", "taxpayer",
        "In computing income for a taxation year, a taxpayer shall include (without gross-up) all taxable dividends (other than those in paragraph (c)) received in the year from corporations resident in Canada that are not taxable Canadian corporations.",
        "all taxable dividends (other than taxable dividends described in paragraph (c)) received by the taxpayer in the taxation year from corporations resident in Canada that are not taxable Canadian corporations;",
        defLinks=["DIV-89-1-TAXABLE-DIV", "DIV-248-TAXPAYER", "DIV-248-CORPORATION", "DIV-89-1-TCC"],
    ),
    rule(
        "DIV-82-1E", "82", "82(1)(e)", "duty", "trust",
        "If the taxpayer is a trust, it shall include (without gross-up) all or part of any taxable dividend (other than in paras (c) or (d)) received in the year on a share of a taxable Canadian corporation that can reasonably be considered included in computing the income of a beneficiary who was non-resident at the end of the taxation year.",
        "if the taxpayer is a trust, all amounts each of which is all or part of a taxable dividend (other than a taxable dividend described in paragraph (c) or (d)) that was received by the trust in the taxation year on a share of the capital stock of a taxable Canadian corporation and that can reasonably be considered to have been included in computing the income of a beneficiary under the trust who was non-resident at the end of the taxation year.",
        defLinks=["DIV-248-TAXPAYER", "DIV-248-TRUST", "DIV-89-1-TAXABLE-DIV", "DIV-248-SHARE", "DIV-89-1-TCC", "DIV-248-NONRES"],
    ),
    rule(
        "DIV-82-1.1", "82", "82(1.1)", "applicationGate", "the Act",
        "An amount is included in paragraph 82(1)(c) in respect of a taxable dividend received as part of a dividend rental arrangement only if the dividend was received on a share acquired before that time and after April, 1989.",
        "An amount shall be included in the amounts described in paragraph (1)(c) in respect of a taxable dividend received at any time as part of a dividend rental arrangement only if that dividend was received on a share acquired before that time and after April, 1989.",
        overrides=[
            ov("exception", "82(1)(c)", "only if that dividend was received on a share acquired before that time and after April, 1989.", "gates paragraph 82(1)(c) to shares acquired after April 1989"),
        ],
        defLinks=["DIV-89-1-TAXABLE-DIV", "DIV-248-DRA", "DIV-248-SHARE"],
    ),
    rule(
        "DIV-82-2", "82", "82(2)", "definition", "the Act",
        "Where by reason of subsection 56(4) or 56(4.1) or sections 74.1 to 75 (or s. 74 of the 1952 Act) a dividend received by another person is included in computing a taxpayer's income, the dividend is deemed for the purposes of this Act to have been received by the taxpayer.",
        "for the purposes of this Act, the dividend shall be deemed to have been received by the taxpayer.",
        overrides=[
            ov("deeming", "82(1)(a)", "the dividend shall be deemed to have been received by the taxpayer.", "deems attributed non-eligible dividends received by the attributed taxpayer"),
            ov("deeming", "82(1)(a.1)", "the dividend shall be deemed to have been received by the taxpayer.", "deems attributed eligible dividends received by the attributed taxpayer"),
            ov("deeming", "82(1)(c)", "the dividend shall be deemed to have been received by the taxpayer.", "deems attributed dividend-rental-arrangement dividends received by the attributed taxpayer"),
            ov("deeming", "82(1)(d)", "the dividend shall be deemed to have been received by the taxpayer.", "deems attributed non-TCC dividends received by the attributed taxpayer"),
            ov("deeming", "82(1)(e)", "the dividend shall be deemed to have been received by the taxpayer.", "deems attributed trust dividends received by the attributed taxpayer for the purposes of this Act"),
        ],
        defLinks=["DIV-248-TAXPAYER", "DIV-248-DIVIDEND", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-82-3", "82", "82(3)", "permission", "taxpayer with spouse or common-law partner",
        "Where the taxpayer's spousal credit under paragraph 118(1)(a) would, but for this subsection, be less than if no s. 82(1) dividend were included in the spouse's or common-law partner's income, and the taxpayer so elects in the Part I return, all paragraph 82(1)(a) and (a.1) dividends received in the year from taxable Canadian corporations by the spouse or common-law partner are deemed received by the taxpayer and not by the spouse or common-law partner.",
        "all amounts described in paragraph (1)(a) or (a.1) received in the year from taxable Canadian corporations by the taxpayer’s spouse or common-law partner are deemed to have been so received by that taxpayer and not by the spouse or common-law partner.",
        conditions=[
            "Drafting note (EN vs FR): EN contains a stray 'that is less than'; FR is grammatically clean",
        ],
        overrides=[
            ov("exception", "118(1)(a)", "would, but for this subsection, be deductible under subsection 118(1)", "counterfactual s. 118(1)(a) spousal-credit comparison gating the s. 82(3) election"),
            ov("deeming", "82(1)(a)", "are deemed to have been so received by that taxpayer and not by the spouse or common-law partner.", "elective transfer of spouse/CLP TCC non-eligible dividends to increase s. 118(1)(a) credit"),
            ov("deeming", "82(1)(a.1)", "are deemed to have been so received by that taxpayer and not by the spouse or common-law partner.", "elective transfer includes eligible dividends from TCCs"),
        ],
        defLinks=["DIV-248-TAXPAYER", "DIV-89-1-TCC", "DIV-248-CLP"],
    ),
    rule(
        "DIV-121-A", "121", "121(a)", "permission", "individual",
        "An individual may deduct from Part I tax otherwise payable the non-eligible dividend tax credit equal to the subparagraph 82(1)(b)(i) gross-up multiplied by 9/13 for taxation years after 2018 (subpara (ii); formula operative for post-2018 years) or 8/11 for the 2018 taxation year (subpara (i)).",
        "There may be deducted from the tax otherwise payable under this Part by an individual for a taxation year the total of (a) the product of the amount, if any, that is required by subparagraph 82(1)(b)(i) to be included in computing the individual’s income for the year multiplied by",
        conditions=[
            "taxpayer is an individual with a subparagraph 82(1)(b)(i) non-eligible gross-up inclusion",
            "formula encodes subparagraph 121(a)(ii) ('for taxation years after 2018', 9/13); subparagraph (i) ('for the 2018 taxation year', 8/11) is recorded in amounts",
        ],
        formula=rate("9/13", var("nonEligGrossUp")),
        amounts=[("nonEligDtc2018", 8, 11), ("nonEligDtcPost2018", 9, 13)],
        defLinks=["DIV-248-INDIVIDUAL"],
    ),
    rule(
        "DIV-121-B", "121", "121(b)", "permission", "individual",
        "An individual may deduct from Part I tax otherwise payable the eligible dividend tax credit equal to the subparagraph 82(1)(b)(ii) gross-up multiplied by 6/11 for taxation years after 2011 (subpara (iv); formula operative for post-2011 years), or 11/18 (2009), 10/17 (2010), 13/23 (2011).",
        "the product of the amount, if any, that is required by subparagraph 82(1)(b)(ii) to be included in computing the individual’s income for the year multiplied by",
        conditions=[
            "taxpayer is an individual with a subparagraph 82(1)(b)(ii) eligible gross-up inclusion",
            "formula encodes subparagraph 121(b)(iv) ('for taxation years after 2011', 6/11); historical subparas (i)-(iii) (2009: 11/18, 2010: 10/17, 2011: 13/23) are recorded in amounts; note s. 121(b) has no 2006-2008 fraction in the consolidated text",
        ],
        formula=rate("6/11", var("eligGrossUp")),
        amounts=[
            ("eligDtc2009", 11, 18),
            ("eligDtc2010", 10, 17),
            ("eligDtc2011", 13, 23),
            ("eligDtcPost2011", 6, 11),
        ],
        defLinks=["DIV-248-INDIVIDUAL"],
    ),
]

# =====================================================================
# PART C — CAPITAL DIVIDENDS & EXCESSIVE ELECTION/DESIGNATION TAXES
#          (ss. 83, 184, 185.1)
# =====================================================================

DATA += [
    rule(
        "DIV-83-1", "83", "83(1)", "exemption", "shareholder of public corporation",
        "Where a public corporation pays a qualifying dividend on a series of tax-deferred preferred shares outstanding on March 31, 1977: (a) no part is included in any shareholder's income under Subdivision h, and (b) in computing the adjusted cost base of any tax-deferred preferred share owned by the shareholder, there shall be deducted an amount as provided by subparagraph 53(2)(a)(i).",
        "Where a qualifying dividend has been paid by a public corporation to shareholders of a series of tax-deferred preferred shares of a class of the capital stock of the corporation that were outstanding on March 31, 1977, the following rules apply:",
        overrides=[
            ov("exception", "82(1)(a)", "no part of the qualifying dividend shall be included in computing the income of any shareholder of the corporation by virtue of this Subdivision;", "excludes grandfathered tax-deferred preferred share qualifying dividends from Subdivision h income inclusion"),
        ],
        defLinks=["DIV-83-6", "DIV-89-1-PUB-CORP", "DIV-248-SHAREHOLDER", "DIV-248-SHARE", "DIV-248-ACB"],
    ),
    rule(
        "DIV-83-2A", "83", "83(2)(a)", "definition", "private corporation",
        "Where after 1971 a dividend becomes payable by a private corporation and the corporation elects in prescribed manner and form for the full amount at or before the earlier of the payable time or first payment day, the dividend is deemed to be a capital dividend to the extent of the corporation's capital dividend account immediately before the particular time.",
        "the dividend shall be deemed to be a capital dividend to the extent of the corporation’s capital dividend account immediately before the particular time;",
        overrides=[
            ov("deeming", "89(1)", "the dividend shall be deemed to be a capital dividend to the extent of the corporation’s capital dividend account immediately before the particular time;", "deems elected dividend to be a capital dividend up to available CDA balance"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-89-1-PRIV-CORP", "DIV-248-SHAREHOLDER", "DIV-248-SHARE", "DIV-248-PRESCRIBED", "DIV-89-1-CDA"],
    ),
    rule(
        "DIV-83-2B", "83", "83(2)(b)", "exemption", "shareholder of private corporation",
        "Where a private corporation makes a valid subsection 83(2) capital dividend election, no part of the dividend shall be included in computing the income of any shareholder of the corporation.",
        "no part of the dividend shall be included in computing the income of any shareholder of the corporation.",
        overrides=[
            ov("exception", "82(1)(a)", "no part of the dividend shall be included in computing the income of any shareholder of the corporation.", "exempts a s. 83(2) elected capital dividend from shareholder income inclusion"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-SHAREHOLDER", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-83-2.1", "83", "83(2.1)", "definition", "the Act",
        "Notwithstanding subsection 83(2), where a dividend that, but for this subsection, would be a capital dividend is paid on a share acquired (or substituted for a share acquired) in a transaction or series one of the main purposes of which was to receive the dividend, (a) the dividend is deemed (other than for Part III and computing the payer's CDA) to be received and paid as a taxable dividend and not a capital dividend, and (b) paragraph 83(2)(b) does not apply.",
        "Notwithstanding subsection 83(2), where a dividend that, but for this subsection, would be a capital dividend is paid on a share of the capital stock of a corporation and the share (or another share for which the share was substituted) was acquired by its holder in a transaction or as part of a series of transactions one of the main purposes of which was to receive the dividend,",
        overrides=[
            ov("notwithstanding", "83(2)(a)", "Notwithstanding subsection 83(2),", "overrides capital dividend status under s. 83(2)(a)"),
            ov("exception", "83(2)(a)", "but for this subsection, would be a capital dividend", "counterfactual gating s. 83(2.1) to dividends that would otherwise qualify as capital dividends"),
            ov("exception", "83(2)(b)", "paragraph 83(2)(b) does not apply in respect of the dividend.", "removes income exemption under s. 83(2)(b)"),
            ov("deeming", "89(1)", "be deemed to be received by the shareholder and paid by the corporation as a taxable dividend and not as a capital dividend;", "recharacterizes dividend as taxable dividend except for Part III (s. 184) and payer CDA"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-CAP-DIV", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-89-1-CDA", "DIV-248-SHAREHOLDER", "DIV-89-1-TAXABLE-DIV"],
    ),
    rule(
        "DIV-83-2.2", "83", "83(2.2)", "applicationGate", "the Act",
        "Subsection 83(2.1) does not apply to a s. 83(2) dividend paid to an individual where it is reasonable to consider that all or substantially all of the payer's CDA immediately before the dividend became payable consisted of amounts other than tainted amounts in paragraphs (a)-(d).",
        "Subsection 83(2.1) does not apply in respect of a particular dividend, in respect of which an election is made under subsection 83(2), paid on a share of the capital stock of a particular corporation to an individual",
        conditions=[
            "it is reasonable to consider that all or substantially all of the payer's CDA immediately before the dividend became payable consisted of amounts other than:",
            "(a) CDA para (b) amounts from purpose-acquired shares of another corporation (except dividends distributing another corporation's para (d) life-insurance CDA)",
            "(b) s. 87(2)(z.1) amalgamation or winding-up CDA additions that would not have been added had the amalgamation, winding-up or series occurred/commenced after 4:00 p.m. EDT, September 25, 1987",
            "(c) CDA added while the particular corporation was controlled directly or indirectly in any manner whatever by non-residents",
            "(d) CDA from a capital gain accrued while the property (or substituted property) belonged to a non-resident-controlled corporation",
        ],
        overrides=[
            ov("exception", "83(2.1)", "Subsection 83(2.1) does not apply", "carves out clean-CDA distributions to individuals from s. 83(2.1) anti-avoidance"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-248-INDIVIDUAL", "DIV-89-1-CDA", "DIV-248-NONRES", "DIV-248-CAP-GAIN"],
    ),
    rule(
        "DIV-83-2.3", "83", "83(2.3)", "applicationGate", "the Act",
        "Subsection 83(2.1) does not apply to a s. 83(2) dividend where it is reasonable to consider that the purpose of paying the dividend was to distribute an amount included in the corporation's CDA under paragraph (d) (life insurance proceeds).",
        "Subsection 83(2.1) does not apply in respect of a dividend, in respect of which an election is made under subsection 83(2), paid on a share of the capital stock of a corporation where it is reasonable to consider that the purpose of paying the dividend was to distribute an amount that was received by the corporation and included in computing its capital dividend account by reason of paragraph (d) of the definition capital dividend account in subsection 89(1).",
        overrides=[
            ov("exception", "83(2.1)", "Subsection 83(2.1) does not apply", "carves out life-insurance CDA distributions from s. 83(2.1)"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-89-1-CDA"],
    ),
    rule(
        "DIV-83-2.4", "83", "83(2.4)", "applicationGate", "the Act",
        "Subsection 83(2.1) does not apply to a s. 83(2) dividend paid to a related corporation (other than by reason of a s. 251(5)(b) right) where it is reasonable to consider that all or substantially all of the payer's CDA immediately before the dividend became payable consisted of amounts other than tainted amounts in paragraphs (a)-(e): (a) look-through CDA para (b) from another corporation with pre-4:00 p.m. EDT Sept 25, 1987 s. 87(2)(z.1)/para (b) additions, (b) CDA of a corporation before it became related, (c) CDA added while non-resident-controlled, (d) gains accrued while property of a non-resident-controlled corporation, and (e) gains accrued while property of a person unrelated to the related corporation.",
        "Subsection 83(2.1) does not apply in respect of a particular dividend, in respect of which an election is made under subsection 83(2), paid on a share of the capital stock of a particular corporation to a corporation (in this subsection referred to as the “related corporation”)",
        conditions=[
            "recipient corporation is related to the particular corporation (otherwise than by reason of a s. 251(5)(b) right)",
            "it is reasonable to consider that all or substantially all of the payer's CDA consisted of amounts other than (a) look-through pre-Sept 25, 1987 4:00 p.m. EDT s. 87(2)(z.1)/para (b) CDA, (b) pre-relationship CDA, (c) CDA added under non-resident control, (d) capital gains accrued under non-resident control, and (e) capital gains accrued while held by a person not related to the related corporation",
        ],
        overrides=[
            ov("exception", "83(2.1)", "Subsection 83(2.1) does not apply", "carves out clean-CDA distributions to related corporations from s. 83(2.1)"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-89-1-CDA", "DIV-248-NONRES", "DIV-248-CAP-GAIN", "DIV-248-PERSON", "DIV-248-PROPERTY"],
    ),
    rule(
        "DIV-83-3", "83", "83(3)", "permission", "corporation",
        "Where after 1974 a dividend became payable and s. 83(1) or (2) would have applied except that the election was not filed on time, the election is deemed made on time (at the earlier of the payable time or first payment day) if (a) made in prescribed manner and form, (b) an estimate of the s. 83(4) penalty is paid when making the election, and (c) the directors or legally entitled administrators authorized the election beforehand.",
        "the election shall be deemed to have been made at the particular time or on the first day on which any part of the dividend was paid, whichever is the earlier, if",
        overrides=[
            ov("exception", "83(1)", "would have applied to the dividend except that the election referred to therein was not made", "counterfactual condition referencing s. 83(1) late elections"),
            ov("exception", "83(2)(a)", "would have applied to the dividend except that the election referred to therein was not made", "counterfactual condition referencing s. 83(2) late elections"),
            ov("deeming", "83(1)", "the election shall be deemed to have been made at the particular time or on the first day on which any part of the dividend was paid, whichever is the earlier,", "retroactively validates late-filed s. 83(1) election"),
            ov("deeming", "83(2)(a)", "the election shall be deemed to have been made at the particular time or on the first day on which any part of the dividend was paid, whichever is the earlier,", "retroactively validates late-filed s. 83(2) election upon penalty payment and director authorization"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-CORPORATION", "DIV-248-SHAREHOLDER", "DIV-248-SHARE", "DIV-248-PRESCRIBED"],
    ),
    rule(
        "DIV-83-3.1A", "83", "83(3.1)", "power", "Minister",
        "The Minister may at any time, by written request served personally or by registered mail, request that a taxpayer make a late election referred to in subsection 83(3).",
        "The Minister may at any time, by written request served personally or by registered mail, request that an election referred to in subsection 83(3) be made by a taxpayer,",
        defLinks=["DIV-248-MINISTER", "DIV-248-TAXPAYER"],
    ),
    rule(
        "DIV-83-3.1B", "83", "83(3.1)", "applicationGate", "the Act",
        "Where a taxpayer served with a Ministerial request under subsection 83(3.1) does not comply within 90 days of service, subsection 83(3) does not apply to such an election made by the taxpayer.",
        "where the taxpayer on whom such a request is served does not comply therewith within 90 days of service thereof on the taxpayer, subsection 83(3) does not apply to such an election made by the taxpayer.",
        overrides=[
            ov("exception", "83(3)", "subsection 83(3) does not apply to such an election made by the taxpayer.", "bars late-filed s. 83(3) election if taxpayer fails to comply within 90 days of Ministerial request"),
        ],
        amounts=[("ministerRequestComplianceDays", 90, 1)],
        defLinks=["DIV-248-TAXPAYER"],
    ),
    rule(
        "DIV-83-4", "83", "83(4)", "penalty", "corporation filing late s. 83(3) election",
        "The penalty for a late-filed paragraph 83(3)(a) election is the lesser of (a) 1% per annum of the dividend for each month or part of a month from the earlier of the payable time or first payment day until the election day (= 1/1200 × dividend × months), and (b) $500 × (months / 12).",
        "For the purposes of this section, the penalty in respect of an election referred to in paragraph 83(3)(a) is an amount equal to the lesser of",
        conditions=[
            "monthsLate = number of months or parts of months in the late period",
            "both EN ('1% per annum ... for each month or part of a month') and FR ('1 % par année ... pour chaque mois ou partie de mois') give (1/1200) × dividend × monthsLate, intersecting the $500 × monthsLate/12 cap at exactly $50,000 dividend",
        ],
        formula=lesser(
            rate("1/1200", mul(var("dividendAmount"), var("monthsLate"))),
            rate("500/12", var("monthsLate")),
        ),
        amounts=[("monthlyRateAnnualized", 1, 1200), ("annualCapDollars", 500, 1), ("monthsPerYear", 12, 1)],
        defLinks=["DIV-248-DIVIDEND"],
    ),
    rule(
        "DIV-83-5A", "83", "83(5)", "duty", "Minister",
        "The Minister shall, with all due dispatch, examine each paragraph 83(3)(a) election, assess the penalty payable, and send a notice of assessment to the corporation.",
        "The Minister shall, with all due dispatch, examine each election referred to in paragraph 83(3)(a), assess the penalty payable and send a notice of assessment to the corporation",
        conditions=[
            "Bilingual discrepancy (EN vs FR): EN states 'assess the penalty payable', whereas FR states 'calcule le montant de la pénalité payable' (compute rather than assess) before sending an 'avis de cotisation'",
        ],
        defLinks=["DIV-248-MINISTER", "DIV-248-ASSESSMENT", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-83-5B", "83", "83(5)", "duty", "corporation",
        "The corporation shall pay forthwith to the Receiver General the amount, if any, by which the penalty so assessed exceeds the total of all amounts previously paid on account of that penalty.",
        "the corporation shall pay, forthwith to the Receiver General, the amount, if any, by which the penalty so assessed exceeds the total of all amounts previously paid on account of that penalty.",
        conditions=[
            "Bilingual discrepancy (EN vs FR): EN requires payment of the excess of 'the penalty so assessed' over prior payments; FR reads 'du montant estimatif de la pénalité' (the estimated penalty), which read literally yields nil where the estimate was paid under s. 83(3)(b); encoding follows EN",
        ],
        defLinks=["DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-83-6", "83", "83(6)", "definition", "the Act",
        "For subsection 83(1), 'qualifying dividend' means a dividend on shares of a prescribed tax-deferred preferred series of a public corporation that became payable after 1978 and not later than the applicable March 31, 1977 exchange/redemption date or October 1, 1991, except it is deemed not a qualifying dividend if the series terms changed after March 31, 1977 or additional shares were issued after March 31, 1977.",
        "For the purposes of subsection 83(1), qualifying dividend means a dividend on shares of a series of a class of the capital stock of a public corporation that is prescribed to be a tax-deferred preferred series",
        overrides=[
            ov("deeming", "83(1)", "shall be deemed not to be a qualifying dividend if", "disqualifies series whose terms changed or where additional shares were issued after March 31, 1977"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-89-1-PUB-CORP", "DIV-248-PRESCRIBED"],
    ),
    rule(
        "DIV-83-7", "83", "83(7)", "definition", "the Act",
        "For section 83, on a post-March 31, 1977 s. 87 amalgamation where a predecessor had a prescribed tax-deferred preferred series outstanding on March 31, 1977, (a) the series is deemed continued in the new shares and (b) the new corporation is deemed the same corporation as and a continuation of each such predecessor.",
        "the series of shares of the capital stock of the predecessor corporation that was prescribed to be a tax-deferred preferred series shall be deemed to have been continued in existence in the form of the new shares;",
        overrides=[
            ov("deeming", "83(1)", "shall be deemed to have been continued in existence in the form of the new shares;", "preserves grandfathered tax-deferred preferred series across s. 87 amalgamations"),
            ov("deeming", "83(1)", "shall be deemed to be the same corporation as, and a continuation of, each such predecessor corporation.", "deems amalgamated corporation to continue predecessor status"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-SHARE", "DIV-248-PRESCRIBED"],
    ),
    # --- Part III: s. 184 (60% tax on excessive s. 83(2) / 130.1(4) / 131(1) elections) ---
    rule(
        "DIV-184-2", "184", "184(2)", "duty", "corporation",
        "If a corporation elects under subsection 83(2), 130.1(4) or 131(1) on the full amount of an original dividend and the full amount exceeds the portion deemed by that subsection to be a capital dividend or capital gains dividend, the corporation shall, at the time of the election, pay Part III tax equal to 3/5 (60%) of the excess.",
        "the corporation shall, at the time of the election, pay a tax under this Part equal to 3/5 of the excess.",
        conditions=[
            "corporation elected under s. 83(2), 130.1(4) or 131(1) on the full original dividend",
            "originalDividend > deemedCapitalDividend (for s. 83(2), deemedCapitalDividend = min(originalDividend, CDA))",
        ],
        formula=rate("3/5", excess(var("originalDividend"), var("deemedCapitalDividend"))),
        amounts=[("partIIITaxRate", 3, 5)],
        defLinks=["DIV-248-CORPORATION", "DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-CAP-DIV"],
    ),
    rule(
        "DIV-184-3", "184", "184(3)", "permission", "corporation",
        "If a corporation would otherwise owe Part III tax under subsection 184(2) on an excessive election and elects in prescribed manner within 90 days after sending of the notice of assessment, (a) the valid capital dividend portion is deemed a separate dividend at the particular time, (b) any identified part of the excess is deemed a separate dividend immediately after for re-election, (c) the remaining excess is deemed a separate taxable dividend, and (d) shareholders are deemed not to have received the original dividend and instead to have received pro-rata portions of the separate dividends (with Part XIII deemed paid on the election day).",
        "If, in respect of an original dividend payable at a particular time, a corporation would, but for this subsection, be required to pay a tax under this Part in respect of an excess referred to in subsection (2), and the corporation elects in prescribed manner on or before the day that is 90 days after the day of sending of the notice of assessment in respect of the tax that would otherwise be payable under this Part, the following rules apply:",
        overrides=[
            ov("exception", "184(2)", "would, but for this subsection, be required to pay a tax under this Part", "eliminates Part III tax by recharacterizing excessive CDA election as separate taxable dividend"),
            ov("deeming", "83(2)(a)", "is deemed for the purposes of this Act to be the amount of a separate dividend that became payable at the particular time;", "splits valid capital dividend portion into separate dividend"),
            ov("deeming", "83(2)(a)", "deemed to be the amount of a separate dividend that became payable immediately after the particular time;", "paragraph (b) separate dividend deeming for re-election of identified excess"),
            ov("deeming", "89(1)", "is deemed to be a separate taxable dividend that became payable at the particular time;", "recharacterizes remaining excess as separate taxable dividend"),
            ov("deeming", "82(1)(a)", "is deemed (i) not to have received any portion of the original dividend, and (ii) to have received,", "paragraph (d) shareholder pro-rata receipt deeming"),
            ov("deeming", "212(2)", "the separate dividend is deemed to be paid on the day that the election in respect of this subsection is made.", "paragraph (d) Part XIII deemed payment day"),
        ],
        amounts=[("partIIIElectionWindowDays", 90, 1)],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-CORPORATION", "DIV-248-PRESCRIBED", "DIV-248-ASSESSMENT", "DIV-248-CAP-DIV", "DIV-89-1-TAXABLE-DIV", "DIV-248-PERSON", "DIV-248-SHARE"],
    ),
    rule(
        "DIV-184-4", "184", "184(4)", "applicationGate", "corporation and shareholders",
        "A subsection 184(3) election is valid only if (a) made with the concurrence of the corporation and all shareholders who received or were entitled to receive all or any portion of the original dividend and whose addresses were known to the corporation, and (b) either (i) made on or before 30 months after the day the original dividend became payable, or (ii) each shareholder who received or was entitled to receive any portion concurs with the election.",
        "An election under subsection (3) is valid only if",
        overrides=[
            ov("exception", "184(3)", "An election under subsection (3) is valid only if", "gates s. 184(3) election on shareholder concurrence and 30-month / full-concurrence condition"),
        ],
        amounts=[("partIIIConcurrenceMonths", 30, 1)],
        defLinks=["DIV-248-CORPORATION", "DIV-248-SHAREHOLDER", "DIV-248-DIVIDEND"],
    ),
    rule(
        "DIV-184-4B", "184", "184(4)", "duty", "Minister",
        "Where a subsection 184(3) election is made under subparagraph 184(4)(b)(ii) with the concurrence of every shareholder who received or was entitled to receive any portion of the original dividend, notwithstanding subsections 152(4) to (5), the Minister shall make any assessment of tax, interest and penalties payable by each of those shareholders for any taxation year that is necessary to take the corporation's election into account.",
        "notwithstanding subsections 152(4) to (5), any assessment of the tax, interest and penalties payable by each of those shareholders for any taxation year shall be made that is necessary",
        conditions=[
            "mandatory assessment duty ('shall be made'; FR explicitly names the Minister: 'le ministre établit ... les cotisations voulues')",
        ],
        overrides=[
            ov("notwithstanding", "152(4)", "notwithstanding subsections 152(4) to (5), any assessment of the tax, interest and penalties payable by each of those shareholders for any taxation year shall be made that is necessary", "mandates consequential shareholder assessments notwithstanding statute-barring in ss. 152(4)-(5)"),
        ],
        defLinks=["DIV-248-ASSESSMENT", "DIV-248-SHAREHOLDER", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-184-5", "184", "184(5)", "applicationGate", "the Act",
        "If every person deemed by subsection 184(3) to have received a dividend at a particular time is at that time wholly exempt from Part I tax on taxable income, (a) subsection 184(4) does not apply and (b) the election is valid only if made within 30 months after the original dividend became payable.",
        "subsection (4) does not apply to the election; and (b) the election is valid only if it is made on or before the day that is 30 months after the day on which the original dividend became payable.",
        overrides=[
            ov("exception", "184(4)", "subsection (4) does not apply to the election;", "dispenses with shareholder concurrence when all recipient shareholders are Part I tax-exempt"),
            ov("exception", "184(3)", "the election is valid only if it is made on or before the day that is 30 months after the day on which the original dividend became payable.", "retains 30-month deadline for tax-exempt-shareholder elections"),
        ],
        amounts=[("taxExemptElectionWindowMonths", 30, 1)],
        defLinks=["DIV-248-PERSON", "DIV-248-DIVIDEND", "DIV-248-TAXABLE-INC"],
    ),
    # --- Part III.1: s. 185.1 (20% / 30% tax on excessive eligible dividend designations) ---
    rule(
        "DIV-185.1-1", "185.1", "185.1(1)", "duty", "corporation",
        "A corporation that has made an excessive eligible dividend designation shall, on or before its balance-due day for the taxation year, pay Part III.1 tax equal to (a) 20% of the excessive eligible dividend designation, plus (b) an additional 10% (30% total) if the designation arises under paragraph (c) of the s. 89(1) definition (artificial GRIP/LRIP anti-avoidance).",
        "A corporation that has made an excessive eligible dividend designation in respect of an eligible dividend paid by it at any time in a taxation year shall, on or before the corporation’s balance-due day for the taxation year, pay a tax under this Part for the taxation year equal to the total of",
        conditions=[
            "eeddAntiAvoidanceParaC = eeddAmount if paragraph (c) of s. 89(1) 'excessive eligible dividend designation' applies, else 0",
        ],
        formula=add(
            rate("20/100", var("eeddAmount")),
            rate("10/100", var("eeddAntiAvoidanceParaC")),
        ),
        amounts=[("partIII1BaseRate", 20, 100), ("partIII1AntiAvoidanceSurtaxRate", 10, 100)],
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-EEDD-A", "DIV-89-1-EEDD-B", "DIV-89-1-EEDD-C", "DIV-89-1-ELIG-DIV", "DIV-248-BAL-DUE"],
    ),
    rule(
        "DIV-185.1-2", "185.1", "185.1(2)", "permission", "corporation",
        "For an excessive eligible dividend designation not described in paragraph 185.1(1)(b), if the corporation elects in prescribed manner within 90 days after sending of the Part III.1 notice of assessment: (a) notwithstanding the s. 89(1) definition 'eligible dividend', the original dividend is deemed to be the amount, if any, by which it exceeds the claimed amount (not exceeding the EEDD), (b) the claimed amount is deemed a separate non-eligible taxable dividend paid immediately before, and (c)-(d) each shareholder is deemed not to have received the original dividend and instead to have received pro-rata portions of the reduced eligible dividend and separate non-eligible taxable dividend.",
        "If, in respect of an excessive eligible dividend designation that is not described in paragraph (1)(b) and that is made by a corporation in respect of an eligible dividend (in this subsection and subsection (3) referred to as the “original dividend”) paid by it at a particular time, the corporation would, if this Act were read without reference to this subsection, be required to pay a tax under subsection (1), and it elects in prescribed manner on or before the day that is 90 days after the day of sending the notice of assessment in respect of that tax that would otherwise be payable under subsection (1), the following rules apply:",
        overrides=[
            ov("exception", "185.1(1)", "if this Act were read without reference to this subsection, be required to pay a tax under subsection (1),", "eliminates Part III.1 20% tax (not available for para (1)(b) 30% anti-avoidance designations)"),
            ov("notwithstanding", "89(1)", "notwithstanding the definition eligible dividend in subsection 89(1),", "overrides eligible dividend amount to split off excess"),
            ov("deeming", "89(1)", "is deemed to be a separate taxable dividend (other than an eligible dividend) that was paid by the corporation immediately before the particular time;", "recharacterizes claimed excess as ordinary non-eligible taxable dividend"),
            ov("deeming", "82(1)(a.1)", "is deemed (i) not to have received the original dividend, and (ii) to have received at the particular time", "paragraph (c) shareholder pro-rata receipt deeming"),
        ],
        amounts=[("partIII1ElectionWindowDays", 90, 1)],
        defLinks=["DIV-89-1-EEDD-A", "DIV-89-1-EEDD-B", "DIV-248-CORPORATION", "DIV-89-1-ELIG-DIV", "DIV-248-PRESCRIBED", "DIV-248-ASSESSMENT", "DIV-89-1-TAXABLE-DIV", "DIV-248-SHAREHOLDER", "DIV-248-SHARE"],
    ),
    rule(
        "DIV-185.1-3", "185.1", "185.1(3)", "applicationGate", "corporation and shareholders",
        "A subsection 185.1(2) election is valid only if (a) made with the concurrence of the corporation and all shareholders who received or were entitled to receive all or any portion of the original dividend and whose addresses were known to the corporation, and (b) either (i) made on or before 30 months after the day the original dividend was paid, or (ii) each shareholder who received or was entitled to receive any portion concurs with the election.",
        "An election under subsection (2) in respect of an original dividend is valid only if",
        overrides=[
            ov("exception", "185.1(2)", "An election under subsection (2) in respect of an original dividend is valid only if", "gates s. 185.1(2) election on shareholder concurrence and 30-month / full-concurrence condition"),
        ],
        amounts=[("partIII1ConcurrenceMonths", 30, 1)],
        defLinks=["DIV-248-CORPORATION", "DIV-248-SHAREHOLDER", "DIV-248-DIVIDEND"],
    ),
    rule(
        "DIV-185.1-3B", "185.1", "185.1(3)", "duty", "Minister",
        "Where a subsection 185.1(2) election is made under subparagraph 185.1(3)(b)(ii) with the concurrence of every shareholder who received or was entitled to receive any portion of the original dividend, notwithstanding subsections 152(4) to (5), any assessment of tax, interest and penalties payable by each of those shareholders for any taxation year that is necessary to take the corporation's election into account shall be made.",
        "notwithstanding subsections 152(4) to (5), any assessment of the tax, interest and penalties payable by each of those shareholders for any taxation year shall be made that is necessary",
        conditions=[
            "mandatory assessment duty ('shall be made'; FR passive 'sont établies')",
        ],
        overrides=[
            ov("notwithstanding", "152(4)", "notwithstanding subsections 152(4) to (5), any assessment of the tax, interest and penalties payable by each of those shareholders for any taxation year shall be made that is necessary", "mandates consequential shareholder assessments notwithstanding statute-barring in ss. 152(4)-(5)"),
        ],
        defLinks=["DIV-248-ASSESSMENT", "DIV-248-SHAREHOLDER", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-185.1-4", "185.1", "185.1(4)", "applicationGate", "the Act",
        "If every shareholder deemed by subsection 185.1(2) to have received a dividend at a particular time is wholly exempt from Part I tax on taxable income at that time, (a) subsection 185.1(3) does not apply and (b) the election is valid only if made within 30 months after the original dividend was paid.",
        "subsection (3) does not apply to the election; and (b) the election is valid only if it is made on or before the day that is 30 months after the day on which the original dividend was paid.",
        overrides=[
            ov("exception", "185.1(3)", "subsection (3) does not apply to the election;", "dispenses with shareholder concurrence when all recipient shareholders are Part I tax-exempt"),
            ov("exception", "185.1(2)", "the election is valid only if it is made on or before the day that is 30 months after the day on which the original dividend was paid.", "retains 30-month deadline for tax-exempt-shareholder elections"),
        ],
        amounts=[("taxExemptPartIII1WindowMonths", 30, 1)],
        defLinks=["DIV-248-SHAREHOLDER", "DIV-248-DIVIDEND", "DIV-248-PERSON", "DIV-248-TAXABLE-INC"],
    ),
]


# =====================================================================
# PART D — INTER-CORPORATE DIVIDEND DEDUCTION & STOP-LOSS RULES (s. 112)
# =====================================================================

DATA += [
    rule(
        "DIV-112-1", "112", "112(1)", "permission", "corporation receiving taxable dividend",
        "Where a corporation in a taxation year receives a taxable dividend from (a) a taxable Canadian corporation or (b) a corporation resident in Canada (other than an NRO investment corporation or Part I tax-exempt corporation) controlled by it, an amount equal to the dividend may be deducted from the receiving corporation's income in computing its taxable income.",
        "an amount equal to the dividend may be deducted from the income of the receiving corporation for the year for the purpose of computing its taxable income.",
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-TAXABLE-DIV", "DIV-89-1-TCC", "DIV-248-NRO", "DIV-248-TAXABLE-INC", "DIV-112-6B"],
    ),
    rule(
        "DIV-112-2", "112", "112(2)", "permission", "corporation receiving dividend from non-resident corporation",
        "Where a corporation receives a dividend from a non-resident corporation (other than a foreign affiliate) taxable under s. 2(3) that has carried on business in Canada through a permanent establishment continuously since June 18, 1971, it may deduct in computing taxable income the proportion of the dividend that the payer's taxable income earned in Canada for the immediately preceding year is of what its taxable income would have been had it been resident in Canada throughout that year.",
        "an amount equal to that proportion of the dividend that the paying corporation’s taxable income earned in Canada for the immediately preceding year is of the whole of the amount that its taxable income for that year would have been if it had been resident in Canada throughout that year, may be deducted from the income of the receiving corporation for the taxation year for the purpose of computing its taxable income.",
        conditions=[
            "canadianIncomeRatio = payer's taxable income earned in Canada for preceding year / payer's hypothetical resident taxable income for preceding year (0 if denominator is 0)",
        ],
        formula=mul(var("nonResDividend"), var("canadianIncomeRatio")),
        defLinks=["DIV-248-TAXPAYER", "DIV-248-CORPORATION", "DIV-248-DIVIDEND", "DIV-248-FA", "DIV-248-BUSINESS", "DIV-248-REGULATION", "DIV-248-TIEC", "DIV-248-TAXABLE-INC"],
    ),
    rule(
        "DIV-112-2.01", "112", "112(2.01)", "prohibition", "financial institution",
        "No deduction may be made under subsection 112(1) or (2) or 138(6) in computing the taxable income of a corporation for a taxation year in respect of a dividend received on a share if (a) the corporation is a financial institution at any time in the year and (b) the share is (or would if held by the corporation be) a mark-to-market property of the corporation for the year.",
        "No deduction may be made under subsection (1) or (2) or 138(6) in computing the taxable income of a corporation for a taxation year in respect of a dividend received on a share if",
        overrides=[
            ov("exception", "112(1)", "No deduction may be made under subsection (1) or (2) or 138(6)", "denies s. 112(1) deduction to financial institutions on mark-to-market shares"),
            ov("exception", "112(2)", "No deduction may be made under subsection (1) or (2) or 138(6)", "denies s. 112(2) deduction to financial institutions on mark-to-market shares"),
        ],
        defLinks=["DIV-248-TAXABLE-INC", "DIV-248-CORPORATION", "DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-112-6C"],
    ),
    rule(
        "DIV-112-2.02", "112", "112(2.02)", "definition", "the Act",
        "For paragraph 112(2.01)(b): (a) a share (other than a share of a financial institution) is deemed mark-to-market property if it is (or would be if held) a tracking property of the corporation; and (b) a taxable preferred share is deemed not to be mark-to-market property unless it would be described in paragraph (a) without the financial-institution exclusion.",
        "a share (other than a share of a financial institution) is deemed to be a mark-to-market property of the corporation for the year if the share",
        overrides=[
            ov("deeming", "112(2.01)", "is deemed to be a mark-to-market property of the corporation for the year", "extends s. 112(2.01) denial to tracking-property shares"),
            ov("deeming", "112(2.01)", "is deemed not to be a mark-to-market property of the corporation for the year unless", "carves out non-tracking taxable preferred shares from s. 112(2.01)"),
        ],
        defLinks=["DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-112-6C"],
    ),
    rule(
        "DIV-112-2.03", "112", "112(2.03)", "applicationGate", "insurance corporation",
        "Subsection 112(2.01) does not apply to a dividend received by an insurance corporation if (a) received on a non-tracking share (or designated under s. 104(19) on a mutual fund trust unit) held in connection with an insurance contract entered into, issued or acquired in the ordinary course of its insurance business, and (b) identified in its Part I return for the year.",
        "Subsection (2.01) does not apply to a dividend received by an insurance corporation in a taxation year that is",
        overrides=[
            ov("exception", "112(2.01)", "Subsection (2.01) does not apply to a dividend received by an insurance corporation", "exempts identified ordinary-course insurance-contract shares from s. 112(2.01)"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-INS-CORP", "DIV-248-SHARE", "DIV-248-MFT", "DIV-248-BUSINESS"],
    ),
    rule(
        "DIV-112-2.1", "112", "112(2.1)", "prohibition", "specified financial institution",
        "No deduction may be made under subsection 112(1) or (2) in computing the taxable income of a specified financial institution for a dividend received on a term preferred share (unless acquired outside the ordinary course of business); if a restricted financial institution receives a dividend from a mutual fund or investment corporation after it elected under s. 131(10), the share is deemed a term preferred share acquired in the ordinary course of business.",
        "No deduction may be made under subsection (1) or (2) in computing the taxable income of a specified financial institution in respect of a dividend received by it on a share that was, at the time the dividend was received, a term preferred share,",
        overrides=[
            ov("exception", "112(1)", "No deduction may be made under subsection (1) or (2)", "denies s. 112(1) deduction to SFIs on ordinary-course term preferred shares"),
            ov("exception", "112(2)", "No deduction may be made under subsection (1) or (2)", "denies s. 112(2) deduction to SFIs on ordinary-course term preferred shares"),
            ov("deeming", "112(2.1)", "the share is deemed to be a term preferred share acquired in the ordinary course of business.", "deems MFC/IC shares post-s. 131(10) election to be ordinary-course term preferred shares for RFIs"),
        ],
        defLinks=["DIV-248-TAXABLE-INC", "DIV-248-SFI", "DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-248-BUSINESS", "DIV-248-RFI", "DIV-248-MFC", "DIV-248-INV-CORP"],
    ),
    rule(
        "DIV-112-2.2", "112", "112(2.2)", "prohibition", "corporation receiving dividend on guaranteed share",
        "No deduction may be made under subsection 112(1), (2) or 138(6) in respect of a dividend received on a share issued after 8:00 p.m. EDT June 18, 1987 where (a) a guarantor (an SFI or specified person, other than the issuer or an individual other than a trust) is, at or immediately before the time the dividend was received, obligated under a guarantee agreement (including lending funds to or placing amounts on deposit with or on behalf of the particular corporation or a specified person in relation to it) given to ensure that (i) any loss the particular corporation or a specified person in relation to it may sustain on the share or any other property is limited, or (ii) it or a specified person will derive earnings on the share or any other property, and (b) the guarantee agreement was given as part of a transaction or series including the share issuance.",
        "No deduction may be made under subsection (1), (2) or 138(6) in computing the taxable income of a particular corporation in respect of a dividend received on a share of the capital stock of a corporation that was issued after 8:00 p.m. Eastern Daylight Saving Time, June 18, 1987 where",
        conditions=[
            "guarantor obligated at or immediately before the time the dividend was received (absolutely or contingently, immediately or in the future)",
            "guarantee agreement includes lending funds or placing amounts on deposit with or on behalf of the particular corporation or a specified person in relation to it",
            "covers loss limitation or earnings assurance in respect of the share or any other property",
        ],
        overrides=[
            ov("exception", "112(1)", "No deduction may be made under subsection (1), (2) or 138(6)", "denies s. 112(1) deduction on SFI-guaranteed shares"),
            ov("exception", "112(2)", "No deduction may be made under subsection (1), (2) or 138(6)", "denies s. 112(2) deduction on SFI-guaranteed shares"),
        ],
        defLinks=["DIV-248-TAXABLE-INC", "DIV-248-CORPORATION", "DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-PERSON", "DIV-248-SFI", "DIV-248-INDIVIDUAL", "DIV-248-TRUST", "DIV-248-PROPERTY"],
    ),
    rule(
        "DIV-112-2.21", "112", "112(2.21)", "applicationGate", "the Act",
        "Subsection 112(2.2) does not apply to a dividend received on (a) a financial-difficulty share in para (e) of 'term preferred share', (b) a grandfathered, pre-Dec 16, 1987 taxable preferred, or prescribed share, (c) a taxable preferred share issued after December 15, 1987 of a class listed on a designated stock exchange where all guarantee agreements were given by the issuer and/or persons related (otherwise than because of a s. 251(5)(b) right) to the issuer unless at the time the dividend is paid dividends on >10% of guaranteed shares are paid to the corporation/specified persons, or (d) a non-ordinary-course share/guarantee where at the time the dividend is paid the issuer is related (otherwise than because of a s. 251(5)(b) right) to both recipient and guarantor.",
        "Subsection (2.2) does not apply to a dividend received by a particular corporation on",
        overrides=[
            ov("exception", "112(2.2)", "Subsection (2.2) does not apply to a dividend received by a particular corporation", "safe harbours from the guaranteed-share denial in s. 112(2.2)"),
        ],
        amounts=[("listedGuaranteedShareThresholdPct", 10, 100)],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-CORPORATION", "DIV-248-SHARE", "DIV-248-PRESCRIBED", "DIV-248-DSE", "DIV-248-BUSINESS"],
    ),
    rule(
        "DIV-112-2.22", "112", "112(2.22)", "definition", "the Act",
        "For subsections 112(2.2) and (2.21): (a) a guarantee agreement given after 8:00 p.m. EDT June 18, 1987 (not under a prior written arrangement) deems the share issued at that time and the guarantee part of the issuance series; and (b) 'specified person' has the meaning in paragraph (h) of 'taxable preferred share' in s. 248(1).",
        "the share is deemed to have been issued at the particular time and the guarantee agreement is deemed to have been given as part of a series of transactions that included the issuance of the share;",
        overrides=[
            ov("deeming", "112(2.2)", "the share is deemed to have been issued at the particular time", "brings post-June 18, 1987 guarantees on existing shares within s. 112(2.2)"),
        ],
        defLinks=["DIV-248-SHARE"],
    ),
    rule(
        "DIV-112-2.3", "112", "112(2.3)", "prohibition", "corporation under dividend rental arrangement",
        "No deduction may be made under subsection 112(1) or (2) or 138(6) in computing a corporation's taxable income in respect of a dividend received on a share where there is a dividend rental arrangement of the corporation, a partnership of which it is directly or indirectly a member, or a trust under which it is a beneficiary.",
        "No deduction may be made under subsection (1) or (2) or 138(6) in computing the taxable income of a particular corporation in respect of a dividend received on a share of the capital stock of a corporation where there is, in respect of the share, a dividend rental arrangement",
        overrides=[
            ov("exception", "112(1)", "No deduction may be made under subsection (1) or (2) or 138(6)", "denies s. 112(1) deduction on dividend rental arrangement shares"),
            ov("exception", "112(2)", "No deduction may be made under subsection (1) or (2) or 138(6)", "denies s. 112(2) deduction on dividend rental arrangement shares"),
        ],
        defLinks=["DIV-248-TAXABLE-INC", "DIV-248-CORPORATION", "DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-DRA", "DIV-248-TRUST"],
    ),
    rule(
        "DIV-112-2.4", "112", "112(2.4)", "prohibition", "corporation receiving dividend on collateralized preferred share",
        "No deduction may be made under subsection 112(1), (2) or 138(6) on a dividend on a non-exempt subject share where (a) any person or partnership was obligated (absolutely or contingently) under an undertaking enabling an investor to reduce the impact of any loss on the subject share and any property is used (in whole or in part, directly or indirectly in any manner whatever) to secure the undertaking, or (b) the consideration for the subject share, or any other property received directly or indirectly by an issuer from an investor (or substituted property), is or includes (i) an investor obligation yielding income to the issuer (other than an obligation of a corporation that immediately before the subject share was issued would be related to the corporation that issued the subject share if this Act were read without reference to paragraph 251(5)(b)) or (ii) a revertible right to income payments, where that obligation or right was acquired by the issuer as part of a transaction or series including the issuance or acquisition of the subject share (or a share substituted therefor).",
        "No deduction may be made under subsection 112(1) or 112(2) or subsection 138(6) in computing the taxable income of a particular corporation in respect of a dividend received on a share (in this subsection referred to as the “subject share”), other than an exempt share, of the capital stock of another corporation where",
        conditions=[
            "para (a) covers only loss-impact reduction (not earnings assurance) and applies where ANY person or partnership is obligated",
            "Bilingual discrepancy (EN vs FR): EN para (b)(i) reads 'paragraph 251(5)(b)', whereas FR reads 'l'alinéa 251(1)b)'; encoding follows EN (consistent with s. 112(2.21))",
        ],
        overrides=[
            ov("exception", "112(1)", "No deduction may be made under subsection 112(1) or 112(2) or subsection 138(6)", "denies s. 112(1) deduction on collateralized preferred shares"),
            ov("exception", "112(2)", "No deduction may be made under subsection 112(1) or 112(2) or subsection 138(6)", "denies s. 112(2) deduction on collateralized preferred shares"),
            ov("exception", "251(5)(b)", "if this Act were read without reference to paragraph 251(5)(b)", "counterfactual in para (b)(i) excluding option-based relatedness"),
        ],
        defLinks=["DIV-248-TAXABLE-INC", "DIV-248-CORPORATION", "DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-112-2.6-EXEMPT", "DIV-112-2.6-INVESTOR", "DIV-112-2.6-ISSUER", "DIV-248-PROPERTY", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-112-2.5", "112", "112(2.5)", "applicationGate", "the Act",
        "Subsection 112(2.4) applies only where the share was issued or acquired as part of a transaction or series that enabled any corporation to earn investment income (or substituted income) at lower total tax than if that investment income were its only income across all years with no ss. 127(5)/127.2(1) deductions.",
        "Subsection 112(2.4) applies only in respect of a dividend on a share where, having regard to all the circumstances, it may reasonably be considered that the share was issued or acquired as part of a transaction or event or a series of transactions or events that enabled any corporation to earn investment income,",
        overrides=[
            ov("exception", "112(2.4)", "Subsection 112(2.4) applies only in respect of a dividend on a share where,", "gates s. 112(2.4) collateralized-share denial to after-tax financing / tax-shield transactions"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-2.6-EXEMPT", "112", "112(2.6)", "definition", "the Act",
        "For subsections 112(2.6) and 112(2.4), 'exempt share' means (a) a prescribed share, (b) a share issued before 5:00 p.m. EST November 27, 1986 (other than issuer-held or pre-committed subscription shares), or (c) a financial-difficulty share in paragraph (e) of 'term preferred share' during its applicable period.",
        "exempt share means (a) a prescribed share,",
        defLinks=["DIV-248-PRESCRIBED", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-112-2.6-ISSUER", "DIV-248-PERSON", "DIV-248-DIVIDEND"],
    ),
    rule(
        "DIV-112-2.6-INVESTOR", "112", "112(2.6)", "definition", "the Act",
        "For subsections 112(2.6) and 112(2.4), 'investor' means the particular corporation referred to in s. 112(2.4), any non-arm's-length person, and any partnership or trust of which either is a member or beneficiary, excluding the other (issuing) corporation.",
        "investor means the particular corporation referred to in subsection 112(2.4) and a person with whom that corporation does not deal at arm’s length and any partnership or trust of which that corporation, or a person with whom that corporation does not deal at arm’s length, is a member or beneficiary, but does not include the other corporation referred to in that subsection;",
        defLinks=["DIV-248-CORPORATION", "DIV-248-PERSON", "DIV-248-TRUST"],
    ),
    rule(
        "DIV-112-2.6-ISSUER", "112", "112(2.6)", "definition", "the Act",
        "For subsections 112(2.6) and 112(2.4), 'issuer' means the other corporation referred to in s. 112(2.4), any non-arm's-length person, and any partnership or trust of which either is a member or beneficiary, excluding the particular (receiving) corporation.",
        "issuer means the other corporation referred to in subsection 112(2.4) and a person with whom that corporation does not deal at arm’s length and any partnership or trust of which that corporation, or a person with whom that corporation does not deal at arm’s length, is a member or beneficiary, but does not include the particular corporation referred to in that subsection.",
        defLinks=["DIV-248-CORPORATION", "DIV-248-PERSON", "DIV-248-TRUST"],
    ),
    rule(
        "DIV-112-2.7", "112", "112(2.7)", "definition", "the Act",
        "For the definition 'exempt share' in subsection 112(2.6), where after 5:00 p.m. EST November 27, 1986 the terms or conditions of a share or any agreement in respect of the share are changed or entered into by the corporation, the share is deemed issued at that time.",
        "the share shall be deemed to have been issued at that time.",
        overrides=[
            ov("deeming", "112(2.6)", "the share shall be deemed to have been issued at that time.", "removes grandfathering from post-November 27, 1986 modified shares"),
        ],
        defLinks=["DIV-112-2.6-EXEMPT", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-2.8", "112", "112(2.8)", "definition", "the Act",
        "For paragraph 112(2.4)(a), any loss an investor may sustain on the subject share is deemed to include any loss on an obligation or share issued or acquired as part of the transaction or series including the subject share.",
        "any loss that an investor may sustain by virtue of the ownership, holding or disposition of the subject share referred to in that paragraph shall be deemed to include any loss with respect to an obligation or share that was issued or acquired as part of a transaction or event or a series of transactions or events that included the issuance or acquisition of the subject share, or a share for which the subject share was substituted.",
        overrides=[
            ov("deeming", "112(2.4)", "shall be deemed to include any loss with respect to an obligation or share", "broadens investor loss under s. 112(2.4)(a) to companion obligations/shares"),
        ],
        defLinks=["DIV-112-2.6-INVESTOR", "DIV-248-SHARE"],
    ),
    rule(
        "DIV-112-2.9", "112", "112(2.9)", "definition", "the Act",
        "For subparagraph 112(2.4)(b)(i), where a corporation became related to another corporation for the purpose of avoiding any limitation on dividend deduction under subsection 112(1), 112(2) or 138(6), it is deemed not to be related to the other corporation.",
        "the corporation shall be deemed not to be related to the other corporation.",
        overrides=[
            ov("deeming", "112(2.4)", "the corporation shall be deemed not to be related to the other corporation.", "anti-avoidance defeating the related-corporation carve-out in s. 112(2.4)(b)(i)"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-DIVIDEND"],
    ),
    # --- s. 112(3) to (13): Dividend stop-loss rules & interpretive provisions ---
    rule(
        "DIV-112-3A", "112", "112(3)(a)", "definition", "individual disposing of capital property share",
        "Subject to subsections 112(5.5) and (5.6), an individual's loss from disposing of a share that is capital property (other than partnership property) is deemed to be the loss determined without reference to s. 112(3) minus the lesser of (i) s. 83(2) capital dividends received on the share (not recharacterized under s. 83(2.1)) and (ii) the raw loss minus all taxable dividends received on the share.",
        "Subject to subsections 112(5.5) and 112(5.6), the amount of any loss of a taxpayer (other than a trust) from the disposition of a share that is capital property of the taxpayer (other than a share that is property of a partnership) is deemed to be the amount of the loss determined without reference to this subsection minus,",
        conditions=[
            "taxpayer is an individual (other than a trust); share is capital property (not partnership property)",
            "capitalDivsOnShare excludes qualified dividends exempt under s. 112(3.01) (<=5% ownership and >=365-day holding)",
        ],
        overrides=[
            ov("subjectTo", "112(5.5)", "Subject to subsections 112(5.5) and 112(5.6),", "disapplied for financial institution MTM shares or where s. 112(5.2) applies"),
            ov("subjectTo", "112(5.6)", "Subject to subsections 112(5.5) and 112(5.6),", "365-day holding exception suspended for specified 1994/MTM dispositions"),
            ov("deeming", "39(1)", "is deemed to be the amount of the loss determined without reference to this subsection minus,", "reduces individual's capital loss by non-excluded capital dividends subject to taxable-dividend cushion"),
        ],
        formula=excess(
            var("rawShareLoss"),
            lesser(var("capitalDivsOnShare"), excess(var("rawShareLoss"), var("taxableDivsOnShare"))),
        ),
        defLinks=["DIV-248-TAXPAYER", "DIV-248-TRUST", "DIV-248-SHARE", "DIV-248-CAP-PROP", "DIV-248-INDIVIDUAL", "DIV-248-DIVIDEND", "DIV-89-1-TAXABLE-DIV"],
    ),
    rule(
        "DIV-112-3B", "112", "112(3)(b)", "definition", "corporation disposing of capital property share",
        "Subject to subsections 112(5.5) and (5.6), a corporation's loss from disposing of a share that is capital property (other than partnership property) is deemed to be the raw loss minus the total of (i) taxable dividends deductible under s. 112, 115(1) or 138(6), (ii) s. 83(2) capital dividends (not deemed taxable under s. 83(2.1)), and (iii) life insurance capital dividends received on the share.",
        "where the taxpayer is a corporation, the total of all amounts received by the taxpayer on the share each of which is",
        conditions=[
            "taxpayer is a corporation; share is capital property (not partnership property)",
            "dividend totals exclude qualified dividends exempt under s. 112(3.01) (<=5% ownership and >=365-day holding)",
        ],
        overrides=[
            ov("subjectTo", "112(5.5)", "Subject to subsections 112(5.5) and 112(5.6),", "disapplied for financial institution MTM shares or where s. 112(5.2) applies"),
            ov("subjectTo", "112(5.6)", "Subject to subsections 112(5.5) and 112(5.6),", "365-day holding exception suspended for specified 1994/MTM dispositions"),
            ov("deeming", "39(1)", "is deemed to be the amount of the loss determined without reference to this subsection minus,", "reduces corporate capital loss by deductible taxable, capital, and life insurance capital dividends"),
        ],
        formula=excess(
            var("rawShareLoss"),
            add(add(var("deductibleTaxableDivsOnShare"), var("capitalDivsOnShare")), var("lifeInsCapitalDivsOnShare")),
        ),
        defLinks=["DIV-248-TAXPAYER", "DIV-248-CORPORATION", "DIV-248-SHARE", "DIV-89-1-TAXABLE-DIV", "DIV-248-TAXABLE-INC", "DIV-248-TIEC", "DIV-248-LICD"],
    ),
    rule(
        "DIV-112-3.01", "112", "112(3.01)", "exemption", "taxpayer disposing of capital property share",
        "A qualified dividend is excluded from subparagraph 112(3)(a)(i) or paragraph 112(3)(b) if the taxpayer establishes that (a) it was received when the taxpayer and non-arm's-length persons did not own in total more than 5% of any class of issued shares of the payer, and (b) the taxpayer owned the share throughout the 365-day period ending immediately before the disposition.",
        "A qualified dividend shall not be included in the total determined under subparagraph (3)(a)(i) or paragraph (3)(b) if the taxpayer establishes that",
        overrides=[
            ov("exception", "112(3)(a)", "shall not be included in the total determined under subparagraph (3)(a)(i) or paragraph (3)(b)", "5%/365-day safe harbour excluding qualified dividends from s. 112(3)(a)"),
            ov("exception", "112(3)(b)", "shall not be included in the total determined under subparagraph (3)(a)(i) or paragraph (3)(b)", "5%/365-day safe harbour excluding qualified dividends from s. 112(3)(b)"),
        ],
        amounts=[("maxOwnershipPct", 5, 100), ("holdingPeriodDays", 365, 1)],
        defLinks=["DIV-112-6.1", "DIV-248-TAXPAYER", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-3.1", "112", "112(3.1)", "definition", "member of partnership",
        "Subject to subsections 112(5.5) and (5.6), a member's (other than a partnership or mutual fund trust) share of a partnership's loss on disposing of a capital property share is reduced by (a) for an individual, min(s. 83(2) capital dividends, share of loss minus taxable dividends), (b) for a corporation, deductible taxable dividends + s. 83(2) capital dividends + LICDs, and (c) for a trust, taxable dividends or LICDs designated under s. 104(19)/(20) to a corporate, partnership or trust beneficiary.",
        "the taxpayer’s share of any loss of the partnership from the disposition of a share that is held by a particular partnership as capital property is deemed to be that share of the loss determined without reference to this subsection minus,",
        overrides=[
            ov("subjectTo", "112(5.5)", "Subject to subsections 112(5.5) and 112(5.6),", "disapplied for financial institution MTM shares or s. 112(5.2)"),
            ov("subjectTo", "112(5.6)", "Subject to subsections 112(5.5) and 112(5.6),", "365-day exception restricted by s. 112(5.6)"),
            ov("deeming", "96(1)", "is deemed to be that share of the loss determined without reference to this subsection minus,", "reduces partner's share of partnership share loss"),
        ],
        defLinks=["DIV-248-TAXPAYER", "DIV-248-MFT", "DIV-248-SHARE", "DIV-248-CAP-PROP", "DIV-248-INDIVIDUAL", "DIV-248-CORPORATION", "DIV-248-TRUST", "DIV-89-1-TAXABLE-DIV", "DIV-248-LICD"],
    ),
    rule(
        "DIV-112-3.11", "112", "112(3.11)", "exemption", "member of partnership",
        "A qualified dividend is excluded from subparagraph 112(3.1)(a)(i) or paragraph 112(3.1)(b) or (c) if the taxpayer establishes that (a) the partnership, taxpayer and non-arm's-length persons held <=5% of any class of issued shares of the payer when received, and (b) the partnership held the share throughout the 365-day period ending immediately before disposition.",
        "A qualified dividend shall not be included in the total determined under subparagraph (3.1)(a)(i) or paragraph (3.1)(b) or (c) if the taxpayer establishes that",
        overrides=[
            ov("exception", "112(3.1)", "shall not be included in the total determined under subparagraph (3.1)(a)(i) or paragraph (3.1)(b) or (c)", "5%/365-day safe harbour for partnership share stop-loss"),
        ],
        amounts=[("maxOwnershipPct", 5, 100), ("holdingPeriodDays", 365, 1)],
        defLinks=["DIV-112-6.1", "DIV-248-TAXPAYER", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-3.12", "112", "112(3.12)", "exemption", "trust member of partnership",
        "A taxable dividend received on a share and designated under s. 104(19) by a trust to a partnership or trust beneficiary is excluded from paragraph 112(3.1)(c) where the trust establishes it was received by an individual (other than a trust).",
        "A taxable dividend received on a share and designated under subsection 104(19) by a particular trust in respect of a beneficiary that was a partnership or trust shall not be included in the total determined under paragraph 112(3.1)(c) where the particular trust establishes that the dividend was received by an individual (other than a trust).",
        overrides=[
            ov("exception", "112(3.1)", "shall not be included in the total determined under paragraph 112(3.1)(c)", "excludes dividends traced through to an individual beneficiary"),
        ],
        defLinks=["DIV-89-1-TAXABLE-DIV", "DIV-248-SHARE", "DIV-248-TRUST", "DIV-248-INDIVIDUAL"],
    ),
    rule(
        "DIV-112-3.2", "112", "112(3.2)", "definition", "trust (other than a mutual fund trust)",
        "Subject to subsections 112(5.5) and (5.6), a trust's loss on disposing of a capital property share is reduced by (a) the amount, if any, by which non-excluded s. 83(2) capital dividends (capped at loss minus qualifying taxable dividends, where subclause (a)(ii)(C)(II) requires strictly less than 5% aggregate ownership) exceed, if the trust is an individual's graduated rate estate, the share was acquired as a consequence of the individual's death, and the disposition occurs during the trust's first 3 taxation years, 1/2 of the lesser of the loss and the individual's capital gain on death, plus (b) taxable dividends or LICDs designated under s. 104(19)/(20) to a corporate, partnership or trust beneficiary.",
        "the amount of any loss of a trust (other than a mutual fund trust) from the disposition of a share of the capital stock of a corporation that is capital property of the trust is deemed to be the amount of the loss determined without reference to this subsection minus the total of",
        conditions=[
            "GRE 50% cushion requires three cumulative conditions: (1) graduated rate estate, (2) share acquired as a consequence of the individual's death, and (3) disposition during the trust's first 3 taxation years",
            "subclause (a)(ii)(C)(II) ownership test is STRICT ('less than 5%' / 'moins de 5 %'), unlike 'not more than 5%' in s. 112(3.01)/(3.31)",
        ],
        overrides=[
            ov("subjectTo", "112(5.5)", "Subject to subsections 112(5.5) and 112(5.6),", "disapplied for MTM shares / s. 112(5.2)"),
            ov("subjectTo", "112(5.6)", "Subject to subsections 112(5.5) and 112(5.6),", "365-day exception restricted by s. 112(5.6)"),
            ov("deeming", "39(1)", "is deemed to be the amount of the loss determined without reference to this subsection minus the total of", "reduces trust's capital loss with 50% GRE post-mortem cushion"),
        ],
        amounts=[("greCushionFraction", 1, 2), ("greWindowYears", 3, 1), ("holdingPeriodDays", 365, 1), ("strictLessThanOwnershipPct", 5, 100)],
        defLinks=["DIV-248-TRUST", "DIV-248-MFT", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-248-CAP-PROP", "DIV-89-1-TAXABLE-DIV", "DIV-112-6.1", "DIV-248-INDIVIDUAL", "DIV-248-CAP-GAIN", "DIV-248-LICD"],
    ),
    rule(
        "DIV-112-3.3", "112", "112(3.3)", "definition", "trust after s. 104(4) deemed disposition",
        "Notwithstanding subsection 112(3.2), where a trust acquired a share under s. 104(4) (21-year or spousal/alter-ego deemed disposition), its loss on a subsequent disposition is reduced using post-s. 104(4) dividends only, by the amount, if any, by which capped capital dividends (where subclause (a)(ii)(C)(II) requires strictly less than 5% aggregate ownership) exceed 1/2 of the lesser of the loss and the trust's s. 104(4) capital gain, plus s. 104(19) taxable dividends designated to corporate, partnership or trust beneficiaries.",
        "Notwithstanding subsection 112(3.2), where a trust has at any time acquired a share of the capital stock of a corporation because of subsection 104(4), the amount of any loss of the trust from a disposition after that time is deemed to be the amount of the loss determined without reference to subsection 112(3.2) and this subsection minus the total of",
        conditions=[
            "subclause (a)(ii)(C)(II) ownership test is STRICT ('less than 5%' / 'moins de 5 %'), distinct from 'not more than 5%' in s. 112(3.31)",
        ],
        overrides=[
            ov("notwithstanding", "112(3.2)", "Notwithstanding subsection 112(3.2),", "replaces s. 112(3.2) for shares deemed reacquired under s. 104(4)"),
            ov("deeming", "39(1)", "is deemed to be the amount of the loss determined without reference to subsection 112(3.2) and this subsection minus the total of", "reduces post-s. 104(4) trust loss with 50% gain cushion"),
        ],
        amounts=[("s104_4CushionFraction", 1, 2), ("holdingPeriodDays", 365, 1), ("strictLessThanOwnershipPct", 5, 100)],
        defLinks=["DIV-248-TRUST", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-89-1-TAXABLE-DIV", "DIV-112-6.1", "DIV-248-INDIVIDUAL", "DIV-248-CAP-GAIN"],
    ),
    rule(
        "DIV-112-3.31", "112", "112(3.31)", "exemption", "trust",
        "A qualified dividend received by a trust is excluded from subparagraph 112(3.2)(a)(i), (3.2)(b)(ii) or (3.3)(a)(i) if the trust establishes continuous 365-day trust ownership ending immediately before disposition and that when received: (a)(i) for a dividend designated under s. 104(19) or (20), the trust, the beneficiary, and persons not dealing at arm's length with the beneficiary did not own >5% of any class of issued shares of the payer; or (a)(ii) in any other case, the trust and persons not dealing at arm's length with the trust did not own >5% of any class.",
        "A qualified dividend received by a trust shall not be included under subparagraph (3.2)(a)(i) or (b)(ii) or (3.3)(a)(i) if the trust establishes that the dividend",
        overrides=[
            ov("exception", "112(3.2)", "shall not be included under subparagraph (3.2)(a)(i) or (b)(ii) or (3.3)(a)(i)", "5%/365-day safe harbour for trust capital/LICD stop-loss"),
            ov("exception", "112(3.3)", "shall not be included under subparagraph (3.2)(a)(i) or (b)(ii) or (3.3)(a)(i)", "5%/365-day safe harbour for post-s. 104(4) trust stop-loss"),
        ],
        amounts=[("maxOwnershipPct", 5, 100), ("holdingPeriodDays", 365, 1)],
        defLinks=["DIV-112-6.1", "DIV-248-TRUST", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-3.32", "112", "112(3.32)", "exemption", "trust",
        "A qualified taxable dividend designated under s. 104(19) by a trust to a corporate, partnership or trust beneficiary is excluded from paragraph 112(3.2)(b) or (3.3)(b) if the trust establishes it was received by an individual (other than a trust) OR met the <=5% ownership and 365-day holding conditions.",
        "A qualified dividend that is a taxable dividend received on the share and that is designated under subsection 104(19) by the trust in respect of a beneficiary that was a corporation, partnership or trust, shall not be included under paragraph (3.2)(b) or (3.3)(b) if the trust establishes",
        overrides=[
            ov("exception", "112(3.2)", "shall not be included under paragraph (3.2)(b) or (3.3)(b)", "individual look-through and 5%/365-day safe harbour for s. 112(3.2)(b)"),
            ov("exception", "112(3.3)", "shall not be included under paragraph (3.2)(b) or (3.3)(b)", "individual look-through and 5%/365-day safe harbour for s. 112(3.3)(b)"),
        ],
        amounts=[("maxOwnershipPct", 5, 100), ("holdingPeriodDays", 365, 1)],
        defLinks=["DIV-112-6.1", "DIV-89-1-TAXABLE-DIV", "DIV-248-SHARE", "DIV-248-TRUST", "DIV-248-CORPORATION", "DIV-248-INDIVIDUAL"],
    ),
    rule(
        "DIV-112-4", "112", "112(4)", "definition", "taxpayer (other than a trust) disposing of non-capital-property share",
        "Subject to subsections 112(5.5) and (5.6), a taxpayer's (other than a trust) loss on disposing of a non-capital-property share is deemed to be the raw loss minus (a) for an individual (resident payer), all dividends received, (b) for a partnership, all dividends received, and (c) for a corporation, deductible taxable dividends (ss. 112, 113, 115(1), 138(6)) plus non-taxable dividends received on the share.",
        "Subject to subsections 112(5.5) and 112(5.6), the amount of any loss of a taxpayer (other than a trust) from the disposition of a share of the capital stock of a corporation that is property (other than capital property) of the taxpayer is deemed to be the amount of the loss determined without reference to this subsection minus,",
        conditions=[
            "Bilingual discrepancy (EN vs FR): EN para (c)(i) includes 'section 113', whereas FR omits 'l'article 113' (though FR s. 112(4.1)(a)(i) includes it); encoding follows EN",
        ],
        overrides=[
            ov("subjectTo", "112(5.5)", "Subject to subsections 112(5.5) and 112(5.6),", "disapplied for MTM shares / s. 112(5.2)"),
            ov("subjectTo", "112(5.6)", "Subject to subsections 112(5.5) and 112(5.6),", "365-day exception restricted by s. 112(5.6)"),
            ov("deeming", "9(2)", "is deemed to be the amount of the loss determined without reference to this subsection minus,", "reduces non-capital share loss by dividends received"),
        ],
        defLinks=["DIV-248-TAXPAYER", "DIV-248-TRUST", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-248-PROPERTY", "DIV-248-CAP-PROP", "DIV-248-INDIVIDUAL", "DIV-248-DIVIDEND", "DIV-89-1-TAXABLE-DIV"],
    ),
    rule(
        "DIV-112-4.01", "112", "112(4.01)", "exemption", "taxpayer disposing of non-capital-property share",
        "A qualified dividend is excluded from paragraph 112(4)(a), (b) or (c) if the taxpayer establishes <=5% aggregate ownership when received and continuous 365-day ownership ending immediately before disposition.",
        "A qualified dividend shall not be included in the total determined under paragraph (4)(a), (b) or (c) if the taxpayer establishes that",
        overrides=[
            ov("exception", "112(4)", "shall not be included in the total determined under paragraph (4)(a), (b) or (c)", "5%/365-day safe harbour for s. 112(4) non-capital share stop-loss"),
        ],
        amounts=[("maxOwnershipPct", 5, 100), ("holdingPeriodDays", 365, 1)],
        defLinks=["DIV-112-6.1", "DIV-248-TAXPAYER", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-4.1", "112", "112(4.1)", "definition", "shareholder holding shares as inventory",
        "For section 10 inventory valuation, the fair market value at any time of a share is deemed to be its FMV plus non-excluded dividends received before that time ((a) deductible taxable + non-taxable dividends for a corporation, (b) all dividends for a partnership, (c) all dividends from a resident corporation for an individual, ignoring s. 104(19) for a trust).",
        "For the purpose of section 10, the fair market value at any time of a share of the capital stock of a corporation is deemed to be equal to the fair market value of the share at that time, plus",
        overrides=[
            ov("deeming", "10(1)", "is deemed to be equal to the fair market value of the share at that time, plus", "prevents inventory write-downs generated by dividend stripping"),
        ],
        defLinks=["DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-248-SHAREHOLDER", "DIV-89-1-TAXABLE-DIV", "DIV-248-DIVIDEND", "DIV-248-INDIVIDUAL", "DIV-248-TRUST"],
    ),
    rule(
        "DIV-112-4.11", "112", "112(4.11)", "exemption", "shareholder holding shares as inventory",
        "A qualified dividend is excluded from paragraph 112(4.1)(a), (b) or (c) if the shareholder establishes <=5% aggregate ownership when received and continuous 365-day holding ending at the valuation time.",
        "A qualified dividend shall not be included in the total determined under paragraph (4.1)(a), (b) or (c) if the shareholder establishes that",
        overrides=[
            ov("exception", "112(4.1)", "shall not be included in the total determined under paragraph (4.1)(a), (b) or (c)", "5%/365-day safe harbour for inventory FMV dividend add-back"),
        ],
        amounts=[("maxOwnershipPct", 5, 100), ("holdingPeriodDays", 365, 1)],
        defLinks=["DIV-112-6.1", "DIV-248-SHAREHOLDER", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-4.2", "112", "112(4.2)", "definition", "trust disposing of non-capital-property share",
        "Subject to subsections 112(5.5) and (5.6), a trust's loss on disposing of a non-capital-property share is deemed to be its raw loss minus (a) dividends received by the trust not designated under s. 104(20) and (b) dividends received and designated under s. 104(19) or (20) to a beneficiary.",
        "Subject to subsections 112(5.5) and 112(5.6), the amount of any loss of a trust from the disposition of a share that is property (other than capital property) of the trust is deemed to be the amount of the loss determined without reference to this subsection minus",
        overrides=[
            ov("subjectTo", "112(5.5)", "Subject to subsections 112(5.5) and 112(5.6),", "disapplied for MTM shares / s. 112(5.2)"),
            ov("subjectTo", "112(5.6)", "Subject to subsections 112(5.5) and 112(5.6),", "365-day exception restricted by s. 112(5.6)"),
            ov("deeming", "9(2)", "is deemed to be the amount of the loss determined without reference to this subsection minus", "reduces trust non-capital share loss"),
        ],
        defLinks=["DIV-248-TRUST", "DIV-248-SHARE", "DIV-248-PROPERTY", "DIV-248-CAP-PROP", "DIV-248-DIVIDEND"],
    ),
    rule(
        "DIV-112-4.21", "112", "112(4.21)", "exemption", "trust",
        "A qualified dividend is excluded from paragraph 112(4.2)(a) if the taxpayer establishes <=5% trust/non-arm's-length ownership when received and continuous 365-day trust ownership ending immediately before disposition.",
        "A qualified dividend shall not be included in the total determined under paragraph (4.2)(a) if the taxpayer establishes that",
        overrides=[
            ov("exception", "112(4.2)", "shall not be included in the total determined under paragraph (4.2)(a)", "5%/365-day safe harbour for s. 112(4.2)(a)"),
        ],
        amounts=[("maxOwnershipPct", 5, 100), ("holdingPeriodDays", 365, 1)],
        defLinks=["DIV-112-6.1", "DIV-248-TAXPAYER", "DIV-248-TRUST", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-4.22", "112", "112(4.22)", "exemption", "trust",
        "A qualified dividend is excluded from paragraph 112(4.2)(b) if the taxpayer establishes <=5% trust/beneficiary/non-arm's-length ownership when received and continuous 365-day trust ownership ending immediately before disposition.",
        "A qualified dividend shall not be included in the total determined under paragraph (4.2)(b) if the taxpayer establishes that",
        overrides=[
            ov("exception", "112(4.2)", "shall not be included in the total determined under paragraph (4.2)(b)", "5%/365-day safe harbour for s. 112(4.2)(b)"),
        ],
        amounts=[("maxOwnershipPct", 5, 100), ("holdingPeriodDays", 365, 1)],
        defLinks=["DIV-112-6.1", "DIV-248-TAXPAYER", "DIV-248-TRUST", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-5", "112", "112(5)", "applicationGate", "financial institution",
        "Subsection 112(5.2) applies to a share disposition in a taxation year where (a) the taxpayer is a financial institution, (b) the share is mark-to-market property, and (c) the taxpayer received either a dividend while holding >5% (with non-arm's-length persons) of any class or a s. 84(3) deemed redemption dividend.",
        "Subsection 112(5.2) applies to the disposition of a share by a taxpayer in a taxation year where",
        amounts=[("ownershipTriggerPct", 5, 100)],
        defLinks=["DIV-248-SHARE", "DIV-248-TAXPAYER", "DIV-112-6C", "DIV-248-DIVIDEND", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-5.1", "112", "112(5.1)", "applicationGate", "financial institution",
        "Subsection 112(5.2) applies to an actual share disposition where the taxpayer did not hold the share throughout the preceding 365-day period and the share was mark-to-market property of the taxpayer in a post-October 1994 taxation year in which it was a financial institution.",
        "Subsection 112(5.2) applies to the disposition of a share by a taxpayer in a taxation year where (a) the disposition is an actual disposition;",
        amounts=[("holdingPeriodDays", 365, 1)],
        defLinks=["DIV-248-SHARE", "DIV-248-TAXPAYER", "DIV-112-6C"],
    ),
    rule(
        "DIV-112-5.2", "112", "112(5.2)", "definition", "taxpayer disposing of MTM share",
        "Subject to subsection 112(5.3), where subsection 112(5) or (5.1) applies, the taxpayer's proceeds of disposition of the share are deemed to be A + B - (C - D) (floored at nil by s. 257), where A is raw proceeds, B is (a) total qualifying dividends in subpara (b)(ii) ((A) corp deductible taxable dividends under s. 112/115(1)/138(6), (B) partnership members' deductible taxable dividends, (C) trust s. 104(19) designated taxable dividends, (D) non-taxable dividends) if a s. 84(3) dividend was received or (b) otherwise the lesser of that total and the raw loss computed with cost determined without reference to ss. 87(2)(e.2)/(e.4), 88(1)(c), 138(11.5)(e), 142.5(2)(b), 85(1) via 138(11.5)(e), and 142.6(1)(d), C is prior deemed-disposition increases under s. 112(5.2) or loss reductions under ss. 112(3), (3.1), (3.2), (4) or (4.2), and D is prior deemed-disposition decreases under s. 112(5.2).",
        "Subject to subsection 112(5.3), where subsection 112(5) or 112(5.1) provides that this subsection applies to the disposition of a share by a taxpayer at any time, the taxpayer’s proceeds of disposition shall be deemed to be the amount determined by the formula",
        conditions=[
            "inner (C - D) can be positive or negative; outer A + B - (C - D) is floored at nil via s. 257",
            "B(b)(i) counterfactual cost disregards paras 87(2)(e.2) and (e.4), 88(1)(c), 138(11.5)(e), 142.5(2)(b), s. 85(1) (where required by 138(11.5)(e)), and para 142.6(1)(d)",
        ],
        overrides=[
            ov("subjectTo", "112(5.3)", "Subject to subsection 112(5.3),", "does not alter deemed reacquisition cost under s. 112(5.3)"),
            ov("deeming", "142.5(2)", "the taxpayer’s proceeds of disposition shall be deemed to be the amount determined by the formula", "adjusts proceeds of disposition on MTM deemed or actual (s. 112(5.1)) share dispositions"),
        ],
        formula=excess(
            add(var("mtmRawProceedsA"), var("mtmDividendAdjB")),
            sub(var("mtmPriorIncreasesC"), var("mtmPriorDecreasesD")),
        ),
        defLinks=["DIV-248-SHARE", "DIV-248-TAXPAYER", "DIV-248-DIVIDEND", "DIV-248-CORPORATION", "DIV-89-1-TAXABLE-DIV", "DIV-248-TRUST"],
    ),
    rule(
        "DIV-112-5.21", "112", "112(5.21)", "exemption", "taxpayer disposing of MTM share",
        "A dividend (other than a s. 84(3) deemed dividend) is excluded from subparagraph (b)(ii) of B in subsection 112(5.2) unless (a) received while holding >5% (with non-arm's-length persons) of any class, or (b) the share was not held throughout the preceding 365-day period.",
        "A dividend, other than a dividend received under subsection 84(3), shall not be included in the total determined under subparagraph (b)(ii) of the description of B in subsection (5.2) unless",
        overrides=[
            ov("exception", "112(5.2)", "shall not be included in the total determined under subparagraph (b)(ii) of the description of B in subsection (5.2) unless", "excludes non-84(3) dividends meeting <=5% and 365-day holding from s. 112(5.2)"),
        ],
        amounts=[("ownershipTriggerPct", 5, 100), ("holdingPeriodDays", 365, 1)],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-TAXPAYER", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-5.3", "112", "112(5.3)", "applicationGate", "the Act",
        "For determining the cost of a share on a deemed reacquisition after a deemed disposition, proceeds of disposition are determined without regard to subsection 112(5.2).",
        "For the purpose of determining the cost of a share to a taxpayer on a deemed reacquisition of the share after a deemed disposition of the share, the taxpayer’s proceeds of disposition shall be determined without regard to subsection 112(5.2).",
        overrides=[
            ov("exception", "112(5.2)", "shall be determined without regard to subsection 112(5.2).", "prevents s. 112(5.2) proceeds increase from stepping up reacquisition cost"),
        ],
        defLinks=["DIV-248-SHARE", "DIV-248-TAXPAYER"],
    ),
    rule(
        "DIV-112-5.4", "112", "112(5.4)", "definition", "the Act",
        "On a share disposition: (a) subsections 112(5) and (5.1) apply without regard to prior deemed dispositions/reacquisitions, and (b) total amounts under s. 112(5.2) are determined from actual acquisition.",
        "the conditions in subsections 112(5) and 112(5.1) shall be applied without regard to a deemed disposition and reacquisition of the share before that time;",
        overrides=[
            ov("exception", "112(5)", "without regard to a deemed disposition and reacquisition of the share before that time", "counterfactual disregarding prior deemed dispositions/reacquisitions for s. 112(5)"),
            ov("exception", "112(5.1)", "without regard to a deemed disposition and reacquisition of the share before that time", "counterfactual disregarding prior deemed dispositions/reacquisitions for s. 112(5.1)"),
        ],
        defLinks=["DIV-248-TAXPAYER", "DIV-248-SHARE"],
    ),
    rule(
        "DIV-112-5.5", "112", "112(5.5)", "applicationGate", "the Act",
        "Subsections 112(3) to (4) and (4.2) do not apply to a share disposition in a post-October 1994 taxation year where (a) the share is mark-to-market property of a financial institution, or (b) subsection 112(5.2) applies.",
        "Subsections 112(3) to 112(4) and 112(4.2) do not apply to the disposition of a share by a taxpayer in a taxation year that begins after October 1994 where",
        overrides=[
            ov("exception", "112(3)(a)", "Subsections 112(3) to 112(4) and 112(4.2) do not apply", "yields general stop-loss rules to MTM regime"),
            ov("exception", "112(3)(b)", "Subsections 112(3) to 112(4) and 112(4.2) do not apply", "yields corporate stop-loss rules to MTM regime"),
            ov("exception", "112(3.1)", "Subsections 112(3) to 112(4) and 112(4.2) do not apply", "yields partnership stop-loss rules to MTM regime"),
            ov("exception", "112(3.2)", "Subsections 112(3) to 112(4) and 112(4.2) do not apply", "yields trust stop-loss rules to MTM regime"),
            ov("exception", "112(3.3)", "Subsections 112(3) to 112(4) and 112(4.2) do not apply", "yields post-s. 104(4) trust stop-loss rules to MTM regime"),
            ov("exception", "112(4)", "Subsections 112(3) to 112(4) and 112(4.2) do not apply", "yields non-capital stop-loss rules to MTM regime"),
            ov("exception", "112(4.2)", "Subsections 112(3) to 112(4) and 112(4.2) do not apply", "yields trust non-capital stop-loss rules to MTM regime"),
        ],
        defLinks=["DIV-248-SHARE", "DIV-248-TAXPAYER", "DIV-112-6C"],
    ),
    rule(
        "DIV-112-5.6", "112", "112(5.6)", "applicationGate", "the Act",
        "In applying subsections 112(3) to (4) and (4.2), the 365-day holding-period exceptions (ss. 112(3.01)(b), (3.11)(b), (3.2)(a)(ii)(C)(I), (3.3)(a)(ii)(C)(I), (3.31)(b), (3.32)(b), (4.01)(b), (4.21)(b), (4.22)(b)) are disregarded where (a) the disposition occurs under s. 142.5(2) in a taxation year including October 31, 1994 or under s. 142.6(1)(b) after October 30, 1994, or (b) the share was MTM property of a financial institution in a taxation year beginning after October 1994.",
        "In determining whether any of subsections 112(3) to 112(4) and 112(4.2) apply to reduce a loss of a taxpayer from the disposition of a share, this Act shall be read without reference to paragraphs 112(3.01)(b) and 112(3.11)(b),",
        overrides=[
            ov("exception", "112(3.01)", "paragraphs 112(3.01)(b) and 112(3.11)(b), subclauses 112(3.2)(a)(ii)(C)(I) and 112(3.3)(a)(ii)(C)(I) and paragraphs 112(3.31)(b), 112(3.32)(b), 112(4.01)(b), 112(4.21)(b) and 112(4.22)(b)", "suspends 365-day holding condition on transition/former MTM shares (s. 112(3.01)(b))"),
            ov("exception", "112(3.11)", "paragraphs 112(3.01)(b) and 112(3.11)(b), subclauses 112(3.2)(a)(ii)(C)(I) and 112(3.3)(a)(ii)(C)(I) and paragraphs 112(3.31)(b), 112(3.32)(b), 112(4.01)(b), 112(4.21)(b) and 112(4.22)(b)", "suspends 365-day holding condition for partnership shares (s. 112(3.11)(b))"),
            ov("exception", "112(3.2)", "paragraphs 112(3.01)(b) and 112(3.11)(b), subclauses 112(3.2)(a)(ii)(C)(I) and 112(3.3)(a)(ii)(C)(I) and paragraphs 112(3.31)(b), 112(3.32)(b), 112(4.01)(b), 112(4.21)(b) and 112(4.22)(b)", "suspends 365-day holding condition in s. 112(3.2)(a)(ii)(C)(I)"),
            ov("exception", "112(3.3)", "paragraphs 112(3.01)(b) and 112(3.11)(b), subclauses 112(3.2)(a)(ii)(C)(I) and 112(3.3)(a)(ii)(C)(I) and paragraphs 112(3.31)(b), 112(3.32)(b), 112(4.01)(b), 112(4.21)(b) and 112(4.22)(b)", "suspends 365-day holding condition in s. 112(3.3)(a)(ii)(C)(I)"),
            ov("exception", "112(3.31)", "paragraphs 112(3.01)(b) and 112(3.11)(b), subclauses 112(3.2)(a)(ii)(C)(I) and 112(3.3)(a)(ii)(C)(I) and paragraphs 112(3.31)(b), 112(3.32)(b), 112(4.01)(b), 112(4.21)(b) and 112(4.22)(b)", "suspends 365-day holding condition in s. 112(3.31)(b)"),
            ov("exception", "112(3.32)", "paragraphs 112(3.01)(b) and 112(3.11)(b), subclauses 112(3.2)(a)(ii)(C)(I) and 112(3.3)(a)(ii)(C)(I) and paragraphs 112(3.31)(b), 112(3.32)(b), 112(4.01)(b), 112(4.21)(b) and 112(4.22)(b)", "suspends 365-day holding condition in s. 112(3.32)(b)"),
            ov("exception", "112(4.01)", "paragraphs 112(3.01)(b) and 112(3.11)(b), subclauses 112(3.2)(a)(ii)(C)(I) and 112(3.3)(a)(ii)(C)(I) and paragraphs 112(3.31)(b), 112(3.32)(b), 112(4.01)(b), 112(4.21)(b) and 112(4.22)(b)", "suspends 365-day holding condition in s. 112(4.01)(b)"),
            ov("exception", "112(4.21)", "paragraphs 112(3.01)(b) and 112(3.11)(b), subclauses 112(3.2)(a)(ii)(C)(I) and 112(3.3)(a)(ii)(C)(I) and paragraphs 112(3.31)(b), 112(3.32)(b), 112(4.01)(b), 112(4.21)(b) and 112(4.22)(b)", "suspends 365-day holding condition in s. 112(4.21)(b)"),
            ov("exception", "112(4.22)", "paragraphs 112(3.01)(b) and 112(3.11)(b), subclauses 112(3.2)(a)(ii)(C)(I) and 112(3.3)(a)(ii)(C)(I) and paragraphs 112(3.31)(b), 112(3.32)(b), 112(4.01)(b), 112(4.21)(b) and 112(4.22)(b)", "suspends 365-day holding condition in s. 112(4.22)(b)"),
        ],
        defLinks=["DIV-248-TAXPAYER", "DIV-248-SHARE", "DIV-112-6C"],
    ),
    rule(
        "DIV-112-6A", "112", "112(6)(a)", "definition", "the Act",
        "For section 112, 'dividend' and 'taxable dividend' do not include a capital gains dividend (s. 131(1)) or a pre-April 1977 Part VII tax dividend.",
        "“dividend” and “taxable dividend” do not include a capital gains dividend (within the meaning assigned by subsection 131(1)) or any dividend received by a taxpayer on which the taxpayer was required to pay tax under Part VII",
        defLinks=["DIV-248-DIVIDEND", "DIV-89-1-TAXABLE-DIV", "DIV-248-TAXPAYER"],
    ),
    rule(
        "DIV-112-6B", "112", "112(6)(b)", "definition", "the Act",
        "For section 112, one corporation is controlled by another corporation if more than 50% of its issued share capital (having full voting rights under all circumstances) belongs to the other corporation, to persons not dealing at arm's length with it, or to both combined.",
        "one corporation is controlled by another corporation if more than 50% of its issued share capital (having full voting rights under all circumstances) belongs to the other corporation, to persons with whom the other corporation does not deal at arm’s length, or to the other corporation and persons with whom the other corporation does not deal at arm’s length;",
        amounts=[("controlVotingShareThresholdPct", 50, 100)],
        defLinks=["DIV-248-CORPORATION", "DIV-248-SHARE", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-112-6C", "112", "112(6)(c)", "definition", "the Act",
        "For section 112, 'financial institution', 'mark-to-market property' and 'tracking property' have the same meaning as in subsection 142.2(1) (outside this block).",
        "financial institution , mark-to-market property and tracking property have the same meaning as in subsection 142.2(1).",
    ),
    rule(
        "DIV-112-6.1", "112", "112(6.1)", "definition", "the Act",
        "For section 112, a dividend on a share is a 'qualified dividend' to the extent that (a) it is not a s. 84(3) deemed redemption dividend, or (b) if received under s. 84(3): (i) if held by an individual (other than a trust), received by the individual; (ii) if held by a corporation, received while a private corporation from another private corporation; (iii) if held by a trust, (A) received by the trust, (B) designated under s. 104(19) to a beneficiary who is (I) an individual other than a trust, (II) a private corporation from another private corporation, (III) another trust that does not designate under s. 104(19), or (IV) a partnership all of whose members are persons in (I)-(III), or (C) designated to another trust or partnership where the trust establishes it is received by a person in (B)(I)-(III); or (iv) if held by a partnership, (A) included in income of a member who is (I) an individual or (II) a private corporation from another private corporation, or (B) designated under s. 104(19) by a trust member to a beneficiary in (iii)(B)(I)-(IV) or described in (iii)(C).",
        "For the purposes of this section, a dividend on a share is a qualified dividend to the extent that",
        defLinks=["DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-INDIVIDUAL", "DIV-248-TRUST", "DIV-248-CORPORATION", "DIV-89-1-PRIV-CORP", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-112-7", "112", "112(7)", "definition", "the Act",
        "Where a new share is acquired in exchange for an old share under s. 51, 85.1, 86 or 87, for subsections 112(3) to (3.32) the new share is deemed the same share as the old share, except (a) dividends on the old share carry over pro-rata by post-exchange ACB and (b) the resulting loss reduction cannot exceed the same pro-rata share of the old share's pre-exchange ACB.",
        "for the purposes of the application of any of subsections 112(3) to 112(3.32) in respect of a disposition of the new share, the new share is deemed to be the same share as the old share, except that",
        overrides=[
            ov("deeming", "112(3)(a)", "the new share is deemed to be the same share as the old share,", "carries stop-loss dividend history across tax-deferred share exchanges (s. 112(3)(a))"),
            ov("deeming", "112(3)(b)", "the new share is deemed to be the same share as the old share,", "carries corporate stop-loss dividend history across share exchanges (s. 112(3)(b))"),
            ov("deeming", "112(3.1)", "the new share is deemed to be the same share as the old share,", "carries partnership stop-loss dividend history across share exchanges (s. 112(3.1))"),
            ov("deeming", "112(3.2)", "the new share is deemed to be the same share as the old share,", "carries trust stop-loss dividend history across share exchanges (s. 112(3.2))"),
            ov("deeming", "112(3.3)", "the new share is deemed to be the same share as the old share,", "carries post-s. 104(4) trust stop-loss dividend history across share exchanges (s. 112(3.3))"),
        ],
        defLinks=["DIV-248-SHARE", "DIV-248-DIVIDEND", "DIV-248-SHAREHOLDER", "DIV-248-ACB"],
    ),
    rule(
        "DIV-112-8", "112", "112(8)", "definition", "the Act",
        "If a synthetic disposition arrangement with a synthetic disposition period of 30 days or more is entered into for a taxpayer's property, for paragraphs (3.01)(b), (3.11)(b), subclauses (3.2)(a)(ii)(C)(I), (3.3)(a)(ii)(C)(I), paragraphs (3.31)(b), (3.32)(b), (4.01)(b), (4.11)(b), (4.21)(b), (4.22)(b), (5.1)(b), (5.21)(b) and subsection (9), the taxpayer is deemed not to own the property during the synthetic disposition period.",
        "If a synthetic disposition arrangement is entered into in respect of a property owned by a taxpayer and the synthetic disposition period of the arrangement is 30 days or more,",
        overrides=[
            ov("deeming", "112(3.01)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(3.01)(b)"),
            ov("deeming", "112(3.11)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(3.11)(b)"),
            ov("deeming", "112(3.2)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(3.2)(a)(ii)(C)(I)"),
            ov("deeming", "112(3.3)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(3.3)(a)(ii)(C)(I)"),
            ov("deeming", "112(3.31)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(3.31)(b)"),
            ov("deeming", "112(3.32)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(3.32)(b)"),
            ov("deeming", "112(4.01)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(4.01)(b)"),
            ov("deeming", "112(4.11)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(4.11)(b)"),
            ov("deeming", "112(4.21)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(4.21)(b)"),
            ov("deeming", "112(4.22)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(4.22)(b)"),
            ov("deeming", "112(5.1)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(5.1)(b)"),
            ov("deeming", "112(5.21)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "breaks 365-day ownership continuity in s. 112(5.21)(b)"),
            ov("deeming", "112(9)", "the taxpayer is deemed not to own the property during the synthetic disposition period.", "deems non-ownership during synthetic disposition period for s. 112(9)"),
        ],
        amounts=[("syntheticDispositionMinDays", 30, 1)],
        defLinks=["DIV-248-SDA", "DIV-248-PROPERTY", "DIV-248-TAXPAYER", "DIV-248-SDP"],
    ),
    rule(
        "DIV-112-9", "112", "112(9)", "applicationGate", "the Act",
        "Subsection 112(8) does not apply to a property under a synthetic disposition arrangement if the taxpayer owned the property throughout the 365-day period (determined without reference to s. 112(9)) ending immediately before the synthetic disposition period.",
        "Subsection (8) does not apply in respect of a property owned by a taxpayer in respect of a synthetic disposition arrangement if the taxpayer owned the property throughout the 365-day period (determined without reference to this subsection) that ended immediately before the synthetic disposition period of the arrangement.",
        overrides=[
            ov("exception", "112(8)", "Subsection (8) does not apply", "preserves 365-day holding status already achieved before entering the synthetic disposition arrangement"),
        ],
        amounts=[("priorOwnershipSafeHarbourDays", 365, 1)],
        defLinks=["DIV-248-PROPERTY", "DIV-248-TAXPAYER", "DIV-248-SDA", "DIV-248-SDP"],
    ),
    rule(
        "DIV-112-9.1", "112", "112(9.1)", "applicationGate", "the Act",
        "Subsection 112(8) does not apply for paragraph 112(5.21)(b) in respect of a dividend received on a share referred to in paragraph (a) of B in s. 112(5.2) during a synthetic disposition period.",
        "Subsection (8) does not apply for the purpose of paragraph (5.21)(b) in respect of a dividend received on a share, referred to in paragraph (a) of the description of B in subsection (5.2), during a synthetic disposition period of a synthetic disposition arrangement in respect of that share.",
        overrides=[
            ov("exception", "112(8)", "Subsection (8) does not apply for the purpose of paragraph (5.21)(b)", "narrow exception to s. 112(8) for s. 84(3) MTM dividends"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-SDP", "DIV-248-SDA"],
    ),
    rule(
        "DIV-112-10", "112", "112(10)", "definition", "the Act",
        "For subsections 112(3), (3.1), (4), (4.1) and (5.2), if a synthetic equity arrangement is in respect of a number of identical shares that is less than the total number of such identical shares owned by a person or partnership at that time and in respect of which there is no other synthetic equity arrangement, it is deemed to be in respect of those identical shares in FIFO order (the order acquired).",
        "the synthetic equity arrangement is deemed to be in respect of those identical shares in the order in which the person or partnership acquired them.",
        overrides=[
            ov("deeming", "112(3)(a)", "is deemed to be in respect of those identical shares in the order in which the person or partnership acquired them.", "FIFO ordering rule for s. 112(3)(a)"),
            ov("deeming", "112(3)(b)", "is deemed to be in respect of those identical shares in the order in which the person or partnership acquired them.", "FIFO ordering rule for s. 112(3)(b)"),
            ov("deeming", "112(3.1)", "is deemed to be in respect of those identical shares in the order in which the person or partnership acquired them.", "FIFO ordering rule for s. 112(3.1)"),
            ov("deeming", "112(4)", "is deemed to be in respect of those identical shares in the order in which the person or partnership acquired them.", "FIFO ordering rule for s. 112(4)"),
            ov("deeming", "112(4.1)", "is deemed to be in respect of those identical shares in the order in which the person or partnership acquired them.", "FIFO ordering rule for s. 112(4.1)"),
            ov("deeming", "112(5.2)", "is deemed to be in respect of those identical shares in the order in which the person or partnership acquired them.", "FIFO ordering rule for s. 112(5.2)"),
        ],
        defLinks=["DIV-248-SHARE", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-112-11", "112", "112(11)", "duty", "taxpayer holding non-capital partnership interest",
        "In computing the cost of a non-capital-property partnership interest, there is to be deducted the taxpayer's share of any partnership loss from the disposition by the partnership (or another partnership of which it is directly or indirectly a member) of a corporate share in a fiscal period including that time or a prior fiscal period, computed without reference to subsections 112(3.1), (4) and (5.2), to the extent not previously deducted under s. 112(11).",
        "In computing the cost to a taxpayer, at any time, of an interest in a partnership that is property (other than capital property) of the taxpayer, there is to be deducted an amount equal to the total of all amounts each of which is the taxpayer’s share of any loss of the partnership from the disposition by the partnership,",
        overrides=[
            ov("exception", "112(3.1)", "computed without reference to subsections (3.1), (4) and (5.2)", "counterfactual disregarding s. 112(3.1) in computing partnership share loss"),
            ov("exception", "112(4)", "computed without reference to subsections (3.1), (4) and (5.2)", "counterfactual disregarding s. 112(4) in computing partnership share loss"),
            ov("exception", "112(5.2)", "computed without reference to subsections (3.1), (4) and (5.2)", "counterfactual disregarding s. 112(5.2) in computing partnership share loss"),
        ],
        defLinks=["DIV-248-TAXPAYER", "DIV-248-PROPERTY", "DIV-248-CAP-PROP", "DIV-248-SHARE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-112-12", "112", "112(12)", "definition", "the Act",
        "For subsection 112(11), if a taxpayer disposes of a partnership interest at a particular time, the taxpayer's share of partnership share loss is computed as if (a) each partnership's fiscal period ended immediately before the time immediately before the particular time, (b) all corporate shares held at the particular time were disposed of immediately before fiscal period-end for FMV, and (c) each member were allocated its specified-proportion share of any loss computed without reference to subsections 112(3.1), (4) and (5.2).",
        "if a taxpayer disposes of an interest in a partnership at any particular time, the taxpayer’s share of a partnership loss is to be computed as if",
        overrides=[
            ov("exception", "112(3.1)", "computed without reference to subsections (3.1), (4) and (5.2)", "counterfactual disregarding s. 112(3.1) in deemed partnership disposition loss"),
            ov("exception", "112(4)", "computed without reference to subsections (3.1), (4) and (5.2)", "counterfactual disregarding s. 112(4) in deemed partnership disposition loss"),
            ov("exception", "112(5.2)", "computed without reference to subsections (3.1), (4) and (5.2)", "counterfactual disregarding s. 112(5.2) in deemed partnership disposition loss"),
        ],
        defLinks=["DIV-248-TAXPAYER", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-248-PROPERTY"],
    ),
    rule(
        "DIV-112-13", "112", "112(13)", "duty", "transferee acquiring partnership interest",
        "For subsection 112(11), if a transferee acquires a partnership interest from a transferor, there is to be added to the transferee's cost the total amounts deducted from the transferor's cost under s. 112(11) (other than amounts to which s. 112(3.1) would apply).",
        "in computing the cost of the partnership interest to the transferee there is to be added an amount equal to the total of all amounts each of which is an amount deducted from the transferor’s cost of the partnership interest because of subsection (11), other than an amount to which subsection (3.1) would apply.",
        defLinks=["DIV-248-TAXPAYER"],
    ),
]


# =====================================================================
# PART E — DIVIDEND REFUND & ERDTOH / NERDTOH (s. 129)
# =====================================================================

DATA += [
    rule(
        "DIV-129-1A", "129", "129(1)(a)", "power", "Minister",
        "Where a corporation's Part I return for a taxation year is filed within 3 years after year-end, the Minister may on sending the notice of assessment refund without application the corporation's 'dividend refund' in respect of taxable dividends paid while a private corporation, equal to: (i) for eligible dividends, min(38 1/3% × eligible dividends paid, ERDTOH at year-end), plus (ii) for non-eligible taxable dividends, min(38 1/3% × non-eligible dividends paid, NERDTOH at year-end) plus spillover from remaining ERDTOH up to any excess of 38 1/3% × non-eligible dividends over NERDTOH.",
        "Where a return of a corporation’s income under this Part for a taxation year is made within 3 years after the end of the year, the Minister (a) may, on sending the notice of assessment for the year, refund without application an amount (in this Act referred to as its “dividend refund” for the year)",
        conditions=[
            "Part I return filed within 3 years after the end of the taxation year",
            "taxable dividends paid on shares of capital stock in the year at a time when the corporation was a private corporation (or deemed private under s. 186(5))",
            "38 1/3% = 115/300; asymmetric waterfall allows non-eligible dividends to spill over into remaining ERDTOH but eligible dividends never draw from NERDTOH",
        ],
        formula=add(
            lesser(rate("115/300", var("eligDivsPaid")), var("erdtohEnd")),
            add(
                lesser(rate("115/300", var("nonEligDivsPaid")), var("nerdtohEnd")),
                lesser(
                    excess(rate("115/300", var("nonEligDivsPaid")), var("nerdtohEnd")),
                    excess(
                        var("erdtohEnd"),
                        lesser(rate("115/300", var("eligDivsPaid")), var("erdtohEnd")),
                    ),
                ),
            ),
        ),
        amounts=[("dividendRefundRate", 115, 300), ("returnFilingWindowYears", 3, 1)],
        defLinks=[
            "DIV-248-CORPORATION", "DIV-248-MINISTER", "DIV-248-ASSESSMENT",
            "DIV-89-1-TAXABLE-DIV", "DIV-248-SHARE", "DIV-89-1-PRIV-CORP",
            "DIV-89-1-ELIG-DIV", "DIV-129-4-ERDTOH", "DIV-129-4-NERDTOH",
        ],
    ),
    rule(
        "DIV-129-1B", "129", "129(1)(b)", "duty", "Minister",
        "Where a corporation's Part I return is filed within 3 years after year-end, the Minister shall with all due dispatch make the dividend refund after sending the notice of assessment if the corporation applies in writing within the period within which the Minister would be allowed (i) under subsection 152(4) (read without reference to paragraph 152(4)(a)) to assess Part I tax for the year, or (ii) under subsection 152(4.31) to assess Part IV tax for the year if the Minister has assessed the corporation's Part IV tax for the year under subsection 152(4.31).",
        "shall, with all due dispatch, make the dividend refund after sending the notice of assessment if an application for it has been made in writing by the corporation within the period within which the Minister would be allowed",
        overrides=[
            ov("exception", "152(4)", "if that subsection were read without reference to paragraph 152(4)(a)", "counterfactual reading s. 152(4) without para (a) to include all non-para-(a) assessment periods"),
        ],
        defLinks=["DIV-248-MINISTER", "DIV-248-ASSESSMENT", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-129-1.1", "129", "129(1.1)", "prohibition", "private corporation computing dividend refund",
        "In determining a corporation's dividend refund for a post-1977 taxation year, no amount may be included under clause 129(1)(a)(i)(A), subclause (1)(a)(ii)(A)(I) or sub-subclause (1)(a)(ii)(B)(I)1 for a taxable dividend paid to a shareholder that was (a) a corporation controlling the payer (within s. 186(2)) when paid and (b) bankrupt at any time during the payer's taxation year.",
        "no amount may be included under clause (1)(a)(i)(A), subclause (1)(a)(ii)(A)(I) or sub-subclause (1)(a)(ii)(B)(I)1 in respect of a taxable dividend paid to a shareholder that",
        overrides=[
            ov("exception", "129(1)(a)", "no amount may be included under clause (1)(a)(i)(A), subclause (1)(a)(ii)(A)(I) or sub-subclause (1)(a)(ii)(B)(I)1", "excludes dividends paid to a bankrupt controlling corporation from generating a dividend refund"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-TAXABLE-DIV", "DIV-248-SHAREHOLDER", "DIV-186-2", "DIV-248-BANKRUPT"],
    ),
    rule(
        "DIV-129-1.2", "129", "129(1.2)", "definition", "the Act",
        "Where a dividend is paid on a share acquired (or substituted for a share acquired) in a transaction or series one of the main purposes of which was to enable the corporation to obtain a dividend refund, the dividend is deemed for subsection 129(1) not to be a taxable dividend.",
        "the dividend shall, for the purpose of subsection 129(1), be deemed not to be a taxable dividend.",
        overrides=[
            ov("deeming", "129(1)(a)", "shall, for the purpose of subsection 129(1), be deemed not to be a taxable dividend.", "anti-avoidance blocking dividend refunds on purpose-acquired shares"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-89-1-TAXABLE-DIV"],
    ),
    rule(
        "DIV-129-2", "129", "129(2)", "power", "Minister",
        "Instead of making a subsection 129(1) dividend refund, where the corporation is liable or about to become liable to make any payment under the Act, the Minister may apply the refundable amount to that other liability and notify the corporation.",
        "Instead of making a refund that might otherwise be made under subsection 129(1), the Minister may, where the corporation is liable or about to become liable to make any payment under this Act, apply the amount that would otherwise be refundable to that other liability and notify the corporation of that action.",
        overrides=[
            ov("exception", "129(1)(a)", "Instead of making a refund that might otherwise be made under subsection 129(1),", "permits Ministerial set-off of dividend refund against other ITA liabilities"),
            ov("exception", "129(1)(b)", "Instead of making a refund that might otherwise be made under subsection 129(1),", "permits Ministerial set-off in lieu of direct refund"),
        ],
        defLinks=["DIV-248-MINISTER", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-129-2.1", "129", "129(2.1)", "duty", "Minister",
        "Where a dividend refund is paid to or applied to a liability of a corporation, the Minister shall pay or apply interest at the prescribed rate from the later of (a) 120 days after year-end and (b) 30 days after the Part I return was filed under s. 150 (unless filed on or before the filing-due date), until payment or application.",
        "the Minister shall pay or apply interest on the refund at the prescribed rate for the period beginning on the day that is the later of",
        amounts=[("postYearEndInterestStartDays", 120, 1), ("postFilingInterestStartDays", 30, 1)],
        defLinks=["DIV-248-CORPORATION", "DIV-248-MINISTER", "DIV-248-PRESCRIBED"],
    ),
    rule(
        "DIV-129-2.2A", "129", "129(2.2)", "duty", "corporation",
        "Where interest was paid or applied under s. 129(2.1) and the dividend refund is subsequently determined to be lower: (a) the excess of interest paid or applied over the interest, if any, computed on the redetermined dividend refund is deemed an amount payable under Part I at the time of payment/application, and (b) the corporation shall pay prescribed-rate interest on that amount payable from that time to the day of payment.",
        "the amount by which the interest that was so paid or applied exceeds the interest, if any, computed in respect of the amount that is determined at the subsequent time to be the dividend refund shall be deemed to be an amount (in this subsection referred to as the “amount payable”) that became payable under this Part by the corporation at the particular time;",
        conditions=[
            "Bilingual discrepancy (EN vs FR): EN para (a) subtracts 'the interest, if any, computed in respect of the amount ... determined ... to be the dividend refund', whereas FR compares interest paid against 'le montant ultérieurement établi comme étant le montant du remboursement' (the dividend refund itself rather than interest on it); encoding follows EN",
        ],
        overrides=[
            ov("deeming", "129(2.1)", "shall be deemed to be an amount (in this subsection referred to as the “amount payable”) that became payable under this Part by the corporation at the particular time;", "recovers overpaid dividend-refund interest as Part I tax payable"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-PRESCRIBED"],
    ),
    rule(
        "DIV-129-2.2B", "129", "129(2.2)", "power", "Minister",
        "Where an amount payable arises under paragraph 129(2.2)(a), the Minister may at any time assess the corporation in respect of the amount payable, and Divisions I and J apply with necessary modifications as though the assessment had been made under section 152.",
        "the Minister may at any time assess the corporation in respect of the amount payable",
        defLinks=["DIV-248-MINISTER", "DIV-248-CORPORATION", "DIV-248-ASSESSMENT"],
    ),
    rule(
        "DIV-129-3.1", "129", "129(3.1)", "applicationGate", "private corporation (non-CCPC) with pre-Nov 13, 1981 property",
        "Transitional rule for a taxation year beginning after November 12, 1981 of a non-CCPC private corporation that last became private on or before November 12, 1981 and includes income from property (a) disposed of before November 13, 1981, (b) subject to a written disposition agreement entered before November 13, 1981, or (c) deemed disposed of under s. 44(2) after November 12, 1981 because of a para (b)-(d) 'proceeds of disposition' event (s. 54) occurring before November 13, 1981: applies 'paragraph 3(a)' as if the corporation were a CCPC throughout the year, capped at the amount attributable solely to that property.",
        "paragraph 3(a) shall apply as if the corporation were a Canadian-controlled private corporation throughout the year, except that the total of the amounts determined under that paragraph in respect of the corporation for the year shall not exceed the amount that would be so determined if the only income of the corporation for the year were the amount included in respect of the disposition of such property.",
        conditions=[
            "taxation year begins after November 12, 1981; corporation last became private on or before November 12, 1981 and was private (non-CCPC) throughout the year",
            "Statutory drafting / spent-provision note (EN & FR): both EN ('paragraph 3(a)') and FR ('l'alinéa 3a)') contain a dangling cross-reference to former s. 129(3)(a), repealed by 2018, c. 12, s. 22, rendering the subsection spent",
        ],
        overrides=[
            ov("exception", "129(3)(a)", "as if the corporation were a Canadian-controlled private corporation throughout the year", "counterfactual treating pre-Nov 13, 1981 private corporation as a CCPC for former s. 129(3)(a) (repealed 2018, c. 12, s. 22)"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-PRIV-CORP", "DIV-248-CCPC", "DIV-248-PROPERTY"],
    ),
    # --- s. 129(4): ALL 6 live definitions ---
    rule(
        "DIV-129-4-AII", "129", "129(4)", "definition", "the Act",
        "In section 129 (and Act-wide via s. 248(1)), 'aggregate investment income' of a corporation for a taxation year means the amount, if any, by which the total of (a) the excess of the eligible portion of its taxable capital gains over the eligible portion of its allowable capital losses plus paragraph 111(1)(b) net capital losses deducted, and (b) its income from property (excluding exempt income, s. 12(10.2) NISA amounts, deductible dividends, and s. 108(5)(a) deemed property income) exceeds its losses from property.",
        "aggregate investment income of a corporation for a taxation year means the amount, if any, by which the total of all amounts, each of which is",
        formula=excess(
            add(
                excess(
                    var("eligTaxableCapGains"),
                    add(var("eligAllowableCapLosses"), var("netCapLossDeducted111_1b")),
                ),
                var("propertyIncomeNetExcl"),
            ),
            var("propertyLosses"),
        ),
        defLinks=[
            "DIV-248-CORPORATION", "DIV-129-4-ELIG-PORTION", "DIV-248-TCG",
            "DIV-248-ACL", "DIV-248-TAXABLE-INC", "DIV-248-PROPERTY",
            "DIV-248-DIVIDEND", "DIV-129-4-INCOME-LOSS",
        ],
    ),
    rule(
        "DIV-129-4-ELIG-PORTION", "129", "129(4)", "definition", "the Act",
        "In section 129, 'eligible portion' of a corporation's taxable capital gains or allowable capital losses is the portion from dispositions of property that (except for s. 89(1) designated property) cannot reasonably be regarded as having accrued while the property (or substituted property) belonged to a corporation other than a CCPC, substantive CCPC, investment corporation, mortgage investment corporation or mutual fund corporation.",
        "eligible portion of a corporation’s taxable capital gains or allowable capital losses for a taxation year is the total of all amounts each of which is the portion of a taxable capital gain or an allowable capital loss,",
        defLinks=[
            "DIV-248-CORPORATION", "DIV-248-TCG", "DIV-248-ACL", "DIV-248-PROPERTY",
            "DIV-89-1-DESIG-PROP", "DIV-248-CCPC", "DIV-248-SCCPC", "DIV-248-INV-CORP",
            "DIV-248-MIC", "DIV-248-MFC",
        ],
    ),
    rule(
        "DIV-129-4-ERDTOH", "129", "129(4)", "definition", "the Act",
        "In section 129, 'eligible refundable dividend tax on hand' of a corporation at the end of a taxation year means the amount, if any, by which the total of (a) Part IV taxes payable for the year on (i) eligible dividends from non-connected corporations (within s. 186(4), on the assumption that the other corporation is at that time a payer corporation), (ii) taxable dividends from connected corporations that caused a dividend refund from the payer's ERDTOH, and (iii) post-2018 eligible dividends from connected corporations that caused a dividend refund from the payer's RDTOH at the end of its first taxation year ending after 2018 and are not otherwise included in ERDTOH, plus (b) prior-year-end ERDTOH (if private at prior year-end) exceeds (c) prior-year dividend refunds from ERDTOH under s. 129(1)(a)(i) and (1)(a)(ii)(B).",
        "eligible refundable dividend tax on hand , of a particular corporation at the end of a taxation year, means the amount, if any, by which the total of",
        conditions=[
            "partIvErtdohTaxes = paragraph (a) total (subject to s. 129(4.2) loss allocation when s. 129(4.1) applies)",
            "prevErtdoh = 0 unless the corporation was a private corporation at the end of its preceding taxation year",
        ],
        overrides=[
            ov("exception", "186(4)", "on the assumption that the other corporation is at that time a payer corporation", "counterfactual assumption applying s. 186(4) connectedness test in paragraph (a)(i)"),
        ],
        formula=excess(
            add(var("partIvErtdohTaxes"), var("prevErtdoh")),
            var("prevErtdohDivRefund"),
        ),
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-ELIG-DIV", "DIV-186-4", "DIV-89-1-TAXABLE-DIV", "DIV-89-1-PRIV-CORP"],
    ),
    rule(
        "DIV-129-4-FII", "129", "129(4)", "definition", "the Act",
        "In section 129, 'foreign investment income' of a corporation for a taxation year is what its aggregate investment income would be if (a) every Canadian-source income, loss, capital gain or capital loss were nil, (b) no paragraph 111(1)(b) net capital loss were deducted, and (c) paragraph (a) of the definition 'income or loss' in s. 129(4) were disregarded.",
        "foreign investment income of a corporation for a taxation year is the amount that would be its aggregate investment income for the year if",
        conditions=[
            "Bilingual note (EN vs FR): FR para (c) refers to 'l'alinéa a) des définitions de perte et revenu' (repealed by 2026, c. 3, s. 61), whereas EN refers to paragraph (a) of 'income or loss'",
        ],
        overrides=[
            ov("exception", "129(4)", "every amount of its income, loss, capital gain or capital loss for the year that can reasonably be regarded as being from a source in Canada were nil", "counterfactual paragraph (a) zeroing Canadian-source items in AII"),
            ov("exception", "111(1)(b)", "no amount were deducted under paragraph 111(1)(b) in computing its taxable income for the year", "counterfactual paragraph (b) disregarding net capital loss carryovers"),
            ov("exception", "129(4)", "this Act were read without reference to paragraph (a) of the definition income or loss in this subsection.", "counterfactual paragraph (c) excluding Canadian specified investment business income from FII"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-129-4-AII", "DIV-248-CAP-GAIN", "DIV-248-CAP-LOSS", "DIV-248-TAXABLE-INC", "DIV-129-4-INCOME-LOSS"],
    ),
    rule(
        "DIV-129-4-INCOME-LOSS", "129", "129(4)", "definition", "the Act",
        "In section 129, 'income or loss' of a corporation from a source that is a property (a) includes income or loss from a specified investment business carried on in Canada (other than from a source outside Canada), and (b) excludes (i) income/loss from property incident or pertaining to an active business, (ii) income/loss from property used or held principally for gaining active business income, and (iii) FABI-elected s. 91(1)/(4) amounts under s. 93.4(2).",
        "income or loss of a corporation for a taxation year from a source that is a property",
        defLinks=["DIV-248-CORPORATION", "DIV-248-PROPERTY", "DIV-248-ACTIVE-BUS"],
    ),
    rule(
        "DIV-129-4-NERDTOH", "129", "129(4)", "definition", "the Act",
        "In section 129, 'non-eligible refundable dividend tax on hand' of a corporation at year-end means the amount, if any, by which the total of: (a) if a CCPC throughout the year or a substantive CCPC at any time in the year, the least of (i) 30 2/3% of AII minus excess of s. 126(1) FTC over 8% of FII, (ii) 30 2/3% of excess of taxable income over (least of s. 125(1)(a)-(c) + (100/(38 2/3))×s. 126(1) FTC + relevant factor×s. 126(2) FTC), and (iii) Part I tax payable; (b) total Part IV tax minus ERDTOH para (a); and (c) prior-year-end NERDTOH (if private corp at prior year-end) exceeds (d) prior-year NERDTOH dividend refund under clause 129(1)(a)(ii)(A).",
        "non-eligible refundable dividend tax on hand , of a corporation at the end of a taxation year, means the amount, if any, by which the total of",
        conditions=[
            "paragraph (a) component applies only if CCPC throughout the year or substantive CCPC at any time in the year (and excluded for subject corporations by s. 186(5)); set aii = taxableIncome = partITaxPayable = 0 when para (a) does not apply",
            "30 2/3% = 92/300; 8% = 8/100; 100/(38 2/3) = 300/116",
            "s126_2_grossed = s. 126(2) business FTC multiplied by the relevant factor for the year",
            "prevNerdtoh = 0 unless private corporation at the end of the preceding taxation year",
        ],
        formula=excess(
            add(
                add(
                    lesser(
                        lesser(
                            excess(
                                rate("92/300", var("aii")),
                                excess(var("s126_1_ftc"), rate("8/100", var("fii"))),
                            ),
                            rate(
                                "92/300",
                                excess(
                                    var("taxableIncome"),
                                    add(
                                        add(var("s125_1_least"), rate("300/116", var("s126_1_ftc"))),
                                        var("s126_2_grossed"),
                                    ),
                                ),
                            ),
                        ),
                        var("partITaxPayable"),
                    ),
                    excess(var("totalPartIvTax"), var("partIvErtdohTaxes")),
                ),
                var("prevNerdtoh"),
            ),
            var("prevNerdtohDivRefund"),
        ),
        amounts=[
            ("refundableInvestmentTaxRate", 92, 300),
            ("foreignInvestmentIncomeFtcOffsetRate", 8, 100),
            ("nonBusinessFtcGrossUpFactor", 300, 116),
        ],
        defLinks=[
            "DIV-248-CORPORATION", "DIV-248-CCPC", "DIV-248-SCCPC",
            "DIV-129-4-AII", "DIV-129-4-FII", "DIV-248-TAXABLE-INC",
            "DIV-129-4-ERDTOH", "DIV-89-1-PRIV-CORP",
        ],
    ),
    rule(
        "DIV-129-4.1", "129", "129(4.1)", "applicationGate", "the Act",
        "Subsection 129(4.2) applies to a corporation's taxation year if (a) it has Part IV tax payable, (b) it claimed non-capital or farm losses under paragraph 186(1)(c) or (d), and (c) absent those loss claims it would have positive additions to both ERDTOH paragraph (a) and NERDTOH paragraph (b).",
        "Subsection (4.2) applies in respect of a particular taxation year of a particular corporation if the following conditions are met:",
        overrides=[
            ov("exception", "186(1)", "in the absence of paragraphs 186(1)(c) and (d),", "counterfactual test disregarding s. 186(1)(c)-(d) loss claims to detect mixed ERDTOH/NERDTOH Part IV tax"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-129-4-ERDTOH", "DIV-129-4-NERDTOH"],
    ),
    rule(
        "DIV-129-4.2", "129", "129(4.2)", "definition", "the Act",
        "Where subsection 129(4.1) applies, for ERDTOH paragraph (a) the Part IV tax attributable to ERDTOH is deemed to be A + B - C (floored at nil by s. 257), where A and B are gross Part IV taxes on eligible non-connected and ERDTOH-refund connected dividends, and C = 38 1/3%(D + E) - (F + G) (floored at nil by s. 257) so Part IV loss claims reduce NERDTOH-generating Part IV tax (F + G) first before reducing ERDTOH.",
        "for the purpose of determining the amount under paragraph (a) of the definition eligible refundable dividend tax on hand in subsection (4), in respect of the corporation at the end of the year, the amount determined under subsection 186(1) in respect of the corporation for the year is deemed to be the amount determined by the formula",
        conditions=[
            "applies when all three conditions in s. 129(4.1) are met",
            "both C = 38 1/3%(D + E) - (F + G) and A + B - C are floored at nil by s. 257 (no 'positive or negative' wording in EN or FR)",
        ],
        overrides=[
            ov("deeming", "129(4)", "is deemed to be the amount determined by the formula", "orders Part IV loss claims to reduce NERDTOH Part IV tax before ERDTOH Part IV tax"),
        ],
        formula=excess(
            add(var("partIvEligNonConn"), var("partIvEligConn")),
            excess(
                rate("115/300", add(var("lossClaimedC"), var("lossClaimedD"))),
                add(var("partIvNonEligNonConn"), var("partIvNonEligConn")),
            ),
        ),
        amounts=[("partIvLossReductionRate", 115, 300)],
        defLinks=["DIV-248-CORPORATION", "DIV-129-4-ERDTOH", "DIV-89-1-ELIG-DIV", "DIV-129-4-NERDTOH"],
    ),
    rule(
        "DIV-129-5A-I", "129", "129(5)(a)(i)", "definition", "the Act",
        "2019 transitional RDTOH split for a corporation that was a CCPC throughout its first taxation year to which ERDTOH applies (and preceding year, without a s. 89(11) election): its preceding-year-end ERDTOH is deemed to be the lesser of (A) prior RDTOH minus prior dividend refund, and (B) 38 1/3% × (prior GRIP minus net prior eligible dividends paid).",
        "the corporation’s eligible refundable dividend tax on hand at the end of its preceding taxation year is deemed to be the amount, if any, that is the lesser of",
        overrides=[
            ov("deeming", "129(4)", "is deemed to be the amount, if any, that is the lesser of", "sets opening 2019 transitional ERDTOH balance for CCPCs"),
        ],
        formula=lesser(
            excess(var("prevRdtoh2018"), var("prevDivRefund2018")),
            rate("115/300", excess(var("prevGrip2018"), excess(var("prevEligDivs2018"), var("prevEedd2018")))),
        ),
        amounts=[("transitionalErtdohRate", 115, 300)],
        defLinks=["DIV-248-CORPORATION", "DIV-129-4-ERDTOH", "DIV-89-1-GRIP", "DIV-89-1-ELIG-DIV", "DIV-89-1-EEDD-A"],
    ),
    rule(
        "DIV-129-5A-II", "129", "129(5)(a)(ii)", "definition", "the Act",
        "2019 transitional RDTOH split for CCPCs: the corporation's preceding-year-end NERDTOH is deemed to be A - B (floored at nil by s. 257), where A is the clause (a)(i)(A) net prior RDTOH and B is the clause (a)(i)(B) GRIP-derived amount 38 1/3% × (prior GRIP minus net prior eligible dividends paid).",
        "the corporation’s non-eligible refundable dividend tax on hand at the end of its preceding taxation year is deemed to be the amount determined by the formula",
        overrides=[
            ov("deeming", "129(4)", "is deemed to be the amount determined by the formula", "sets opening 2019 transitional NERDTOH balance for CCPCs"),
        ],
        formula=excess(
            excess(var("prevRdtoh2018"), var("prevDivRefund2018")),
            rate("115/300", excess(var("prevGrip2018"), excess(var("prevEligDivs2018"), var("prevEedd2018")))),
        ),
        amounts=[("transitionalNerdtohGripRate", 115, 300)],
        defLinks=["DIV-248-CORPORATION", "DIV-129-4-NERDTOH"],
    ),
    rule(
        "DIV-129-5B", "129", "129(5)(b)", "definition", "the Act",
        "2019 transitional RDTOH split in any case where paragraph 129(5)(a) does not apply: the corporation's preceding-year-end ERDTOH is deemed to be the clause (a)(i)(A) amount (preceding RDTOH minus preceding dividend refund, floored at nil by s. 257).",
        "the corporation’s eligible refundable dividend tax on hand at the end of its preceding taxation year is deemed to be the amount that would be determined for clause (a)(i)(A) if paragraph (a) applied to the corporation in respect of the taxation year.",
        overrides=[
            ov("deeming", "129(4)", "is deemed to be the amount that would be determined for clause (a)(i)(A)", "allocates 100% of net preceding-year RDTOH to ERDTOH whenever paragraph (a) does not apply"),
        ],
        formula=excess(var("prevRdtoh2018"), var("prevDivRefund2018")),
        defLinks=["DIV-248-CORPORATION", "DIV-129-4-ERDTOH"],
    ),
    rule(
        "DIV-129-5.1", "129", "129(5.1)", "applicationGate", "the Act",
        "Subsection 129(5) applies with necessary modifications for paragraph 87(2)(aa) to a predecessor corporation with RDTOH at the end of its pre-amalgamation taxation year where the amalgamated corporation's first year is subject to the ERDTOH regime.",
        "Subsection (5) applies with such modifications as are necessary for the purpose of applying paragraph 87(2)(aa) in respect of a corporation if",
        defLinks=["DIV-248-CORPORATION", "DIV-129-4-ERDTOH"],
    ),
    rule(
        "DIV-129-6A", "129", "129(6)(a)", "prohibition", "recipient corporation associated with payer",
        "Where an amount paid or payable by an associated corporation would otherwise be Canadian-source property income of a recipient corporation, for subsection 129(4): (i) no portion deductible in computing the associated corporation's active business income in Canada shall be included in the recipient's property income, and (ii) no related outlay or expense shall be deducted from property income.",
        "there shall not be included any portion (in this subsection referred to as the “deductible portion”) of the particular amount that was or may be deductible in computing the income of the associated corporation for any taxation year from an active business carried on by it in Canada,",
        overrides=[
            ov("exception", "129(4)", "there shall not be included any portion (in this subsection referred to as the “deductible portion”)", "removes inter-associated active-business-deductible rent/interest/royalties from recipient's AII"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-PROPERTY", "DIV-248-ACTIVE-BUS"],
    ),
    rule(
        "DIV-129-6B", "129", "129(6)(b)", "definition", "the Act",
        "For subsection 129(6) and section 125, (i) the deductible portion paid or payable by the associated corporation is deemed to be income of the recipient corporation from an active business carried on by it in Canada, and (ii) any related outlay or expense is deemed incurred to gain or produce that active business income.",
        "the deductible portion shall be deemed to be income of the recipient corporation for the particular year from an active business carried on by it in Canada,",
        overrides=[
            ov("deeming", "125(1)", "shall be deemed to be income of the recipient corporation for the particular year from an active business carried on by it in Canada,", "recharacterizes associated-corporation rent/interest/royalties as active business income for SBD"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-ACTIVE-BUS"],
    ),
    rule(
        "DIV-129-7", "129", "129(7)", "definition", "the Act",
        "For section 129, 'taxable dividend' does not include a capital gains dividend within the meaning assigned by subsection 131(1).",
        "For the purposes of this section, taxable dividend does not include a capital gains dividend within the meaning assigned by subsection 131(1).",
        overrides=[
            ov("exception", "89(1)", "taxable dividend does not include a capital gains dividend within the meaning assigned by subsection 131(1).", "narrows s. 89(1) 'taxable dividend' for s. 129 purposes"),
        ],
        defLinks=["DIV-89-1-TAXABLE-DIV"],
    ),
    rule(
        "DIV-129-8", "129", "129(8)", "definition", "the Act",
        "Expressions used in section 129 and not otherwise defined for section 129 have the same meanings as in section 125 (encoded in ita-corp-basics).",
        "Expressions used in this section and not otherwise defined for the purposes of this section have the same meanings as in section 125.",
    ),
]

# =====================================================================
# PART F — PART IV TAX ON ASSESSABLE DIVIDENDS (ss. 186, 186.1, 186.2, 187)
# =====================================================================

DATA += [
    rule(
        "DIV-186-1", "186", "186(1)", "duty", "private corporation or subject corporation",
        "Every corporation that is at any time in a taxation year a private corporation or subject corporation shall, on or before its balance-due day, pay Part IV tax equal to the amount, if any, by which the total of (a) 38 1/3% of all assessable dividends received from non-connected corporations and (b) for each assessable dividend from a connected private or subject payer corporation, its pro-rata share (dividend / payer's total taxable dividends paid while private or subject) of the payer's s. 129(1)(a) dividend refund exceeds 38 1/3% of (c) current-year non-capital and farm losses claimed plus (d) 20-year carryforward / 3-year carryback non-capital and farm losses claimed, not exceeding what would have been deductible under s. 111 if subparagraph 111(3)(a)(ii) were read without 'the particular taxation year and' and if the corporation had sufficient income for the year.",
        "Every corporation (in this section referred to as the “particular corporation”) that is at any time in a taxation year a private corporation or a subject corporation shall, on or before its balance-due day for the year, pay a tax under this Part for the year equal to the amount, if any, by which the total of",
        conditions=[
            "38 1/3% = 115/300 (matches s. 129(1)(a) dividend refund rate identically)",
            "connectedDivShare = dividend received from connected payer / payer's total taxable dividends paid in that year while private or subject (single-payer instance; s. 186(1)(b) sums across all connected payers)",
            "subject to s. 186(1.1) Part IV.1 reduction, s. 186.1 exempt corporations, and s. 186.2 exempt dividends",
        ],
        overrides=[
            ov("exception", "111(3)(a)(ii)", "if subparagraph 111(3)(a)(ii) were read without reference to the words", "counterfactual read-down of s. 111(3)(a)(ii) in para (d) loss-claim cap"),
            ov("exception", "111(1)", "if the corporation had sufficient income for the year", "counterfactual sufficient-income assumption in para (d) loss-claim cap"),
        ],
        formula=excess(
            add(
                rate("115/300", var("nonConnAssessableDivs")),
                mul(var("connectedDivShare"), var("payerDividendRefund")),
            ),
            rate("115/300", add(var("currentYearLossesClaimed"), var("carryoverLossesClaimed"))),
        ),
        amounts=[
            ("partIvRate", 115, 300),
            ("lossCarryForwardYears", 20, 1),
            ("lossCarryBackYears", 3, 1),
        ],
        defLinks=[
            "DIV-248-CORPORATION", "DIV-89-1-PRIV-CORP", "DIV-186-3-SUBJECT",
            "DIV-248-BAL-DUE", "DIV-186-3-ASSESSABLE", "DIV-186-4",
            "DIV-89-1-TAXABLE-DIV", "DIV-248-NCL", "DIV-248-FARM-LOSS",
        ],
    ),
    rule(
        "DIV-186-1.1", "186", "186(1.1)", "definition", "the Act",
        "Notwithstanding subsection 186(1), where Part IV.1 tax was payable by a corporation on an assessable dividend, its Part IV tax otherwise payable under s. 186(1) shall be reduced by (a) 10% of the assessable dividend (for paragraph 186(1)(a) non-connected dividends) and (b) 30% of the paragraph 186(1)(b) connected amount.",
        "Notwithstanding subsection 186(1), where an assessable dividend was received by a corporation in a taxation year and was included in an amount in respect of which tax under Part IV.1 was payable by the corporation for the year, the tax otherwise payable under this Part by the corporation for the year shall be reduced",
        conditions=[
            "computational tax-relief rule: formula computes the Part IV tax reduction to be subtracted from DIV-186-1 (s. 186(1))",
        ],
        overrides=[
            ov("notwithstanding", "186(1)", "Notwithstanding subsection 186(1),", "reduces Part IV tax to prevent double taxation with Part IV.1 tax on taxable preferred shares"),
        ],
        formula=add(
            rate("10/100", var("partIv1ParaADiv")),
            rate("30/100", var("partIv1ParaBAmount")),
        ),
        amounts=[("partIv1ParaAReductionRate", 10, 100), ("partIv1ParaBReductionRate", 30, 100)],
        defLinks=["DIV-186-3-ASSESSABLE", "DIV-248-CORPORATION"],
    ),
    rule(
        "DIV-186-2", "186", "186(2)", "definition", "the Act",
        "For Part IV (other than the definition 'subject corporation'), one corporation is controlled by another corporation if more than 50% of its issued share capital (having full voting rights under all circumstances) belongs to the other corporation, to non-arm's-length persons, or to both combined.",
        "For the purposes of this Part, other than for the purpose of determining whether a corporation is a subject corporation, one corporation is controlled by another corporation if more than 50% of its issued share capital (having full voting rights under all circumstances) belongs to the other corporation, to persons with whom the other corporation does not deal at arm’s length, or to the other corporation and persons with whom the other corporation does not deal at arm’s length.",
        amounts=[("partIvControlThresholdPct", 50, 100)],
        defLinks=["DIV-248-CORPORATION", "DIV-186-3-SUBJECT", "DIV-248-SHARE", "DIV-248-PERSON"],
    ),
    rule(
        "DIV-186-3-ASSESSABLE", "186", "186(3)", "definition", "the Act",
        "In Part IV, 'assessable dividend' means an amount received by a corporation at a time when it is a private corporation or subject corporation as, on account of, or in lieu/satisfaction of a taxable dividend of a corporation, to the extent deductible under section 112, paragraph 113(1)(a), (a.1), (b) or (d), or subsection 113(2) in computing the recipient's taxable income.",
        "assessable dividend means an amount received by a corporation at a time when it is a private corporation or a subject corporation as, on account of, in lieu of payment of or in satisfaction of, a taxable dividend from a corporation, to the extent of the amount in respect of the dividend that is deductible under section 112, paragraph 113(1)(a), (a.1), (b) or (d) or subsection 113(2) in computing the recipient corporation’s taxable income for the year.",
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-PRIV-CORP", "DIV-186-3-SUBJECT", "DIV-89-1-TAXABLE-DIV", "DIV-248-TAXABLE-INC"],
    ),
    rule(
        "DIV-186-3-SUBJECT", "186", "186(3)", "definition", "the Act",
        "In Part IV, 'subject corporation' means a corporation (other than a private corporation) resident in Canada and controlled, whether by reason of a beneficial interest in one or more trusts or otherwise, by or for the benefit of an individual (other than a trust) or a related group of individuals (other than trusts).",
        "subject corporation means a corporation (other than a private corporation) resident in Canada and controlled, whether because of a beneficial interest in one or more trusts or otherwise, by or for the benefit of an individual (other than a trust) or a related group of individuals (other than trusts).",
        defLinks=["DIV-248-CORPORATION", "DIV-89-1-PRIV-CORP", "DIV-248-TRUST", "DIV-248-INDIVIDUAL"],
    ),
    rule(
        "DIV-186-4", "186", "186(4)", "definition", "the Act",
        "For Part IV, a payer corporation is connected with a particular corporation at a particular time if (a) the payer is controlled (otherwise than via a s. 251(5)(b) right) by the particular corporation at that time, or (b) the particular corporation owned at that time both (i) >10% of the issued voting shares (full voting rights in all circumstances) of the payer and (ii) shares of the payer having FMV >10% of the FMV of all issued shares of the payer.",
        "For the purposes of this Part, a payer corporation is connected with a particular corporation at any time in a taxation year (in this subsection referred to as the “particular year”) of the particular corporation if",
        amounts=[("connectedVotesThresholdPct", 10, 100), ("connectedFmvThresholdPct", 10, 100)],
        defLinks=["DIV-248-CORPORATION", "DIV-186-2", "DIV-248-SHARE"],
    ),
    rule(
        "DIV-186-5", "186", "186(5)", "definition", "the Act",
        "A corporation that is a subject corporation at any time in a taxation year is deemed for paragraph 87(2)(aa) and section 129 to be a private corporation at that time, except that its NERDTOH under subsection 129(4) at year-end is determined without reference to paragraph (a) of that definition (so a subject corporation recovers Part IV tax via dividend refunds without generating CCPC refundable investment tax).",
        "A corporation that is at any time in a taxation year a subject corporation shall, for the purposes of paragraph 87(2)(aa) and section 129, be deemed to be a private corporation at that time, except that its non-eligible refundable dividend tax on hand (as defined in subsection 129(4)) at the end of the year shall be determined without reference to paragraph (a) of that definition.",
        overrides=[
            ov("deeming", "129(1)(a)", "shall, for the purposes of paragraph 87(2)(aa) and section 129, be deemed to be a private corporation at that time,", "grants subject corporations access to s. 129 dividend refunds for Part IV tax"),
            ov("exception", "129(4)", "shall be determined without reference to paragraph (a) of that definition.", "excludes CCPC 30 2/3% AII refundable tax from a subject corporation's NERDTOH"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-186-3-SUBJECT", "DIV-89-1-PRIV-CORP", "DIV-129-4-NERDTOH"],
    ),
    rule(
        "DIV-186-6", "186", "186(6)", "definition", "the Act",
        "For Part IV: (a) taxable dividends received by a partnership in a fiscal period are deemed received by each member to the extent of its share in its taxation year in which the fiscal period ends; and (b) each member is deemed to own shares of each class held by the partnership in proportion to its share of dividends received by the partnership on those shares in that fiscal period.",
        "all amounts received in a fiscal period by a partnership as, on account or in lieu of payment of, or in satisfaction of, taxable dividends shall be deemed to have been received by each member of the partnership",
        overrides=[
            ov("deeming", "186(1)", "shall be deemed to have been received by each member of the partnership", "looks through partnerships for Part IV dividend receipt"),
            ov("deeming", "186(4)", "each member of a partnership shall be deemed to own at any time that proportion of the number of the shares of each class", "looks through partnerships for >10% connected-corporation ownership test"),
        ],
        defLinks=["DIV-89-1-TAXABLE-DIV", "DIV-248-SHARE", "DIV-248-CORPORATION", "DIV-248-PROPERTY", "DIV-248-DIVIDEND"],
    ),
    rule(
        "DIV-186-7", "186", "186(7)", "definition", "the Act",
        "For greater certainty, whenever a provision of the Act or Regulations states that 'connected' has the meaning in subsection 186(4), its meaning is determined taking into account subsection 186(2) unless expressly stated otherwise.",
        "For greater certainty, where a provision of this Act or the regulations indicates that the term connected has the meaning assigned by subsection 186(4), that meaning shall be determined by taking into account the application of subsection 186(2) unless the provision expressly provides otherwise.",
        overrides=[
            ov("forGreaterCertainty", "186(4)", "For greater certainty,", "confirms s. 186(2) control rule applies wherever s. 186(4) connected meaning is imported"),
        ],
        defLinks=["DIV-186-4", "DIV-186-2"],
    ),
    rule(
        "DIV-186.1-EXEMPT", "186.1", "186.1", "exemption", "exempt corporation",
        "No tax is payable under Part IV for a taxation year by a corporation (a) that was a bankrupt at any time in the year, or (b) that was throughout the year a bank, trustee corporation, insurance corporation, prescribed LSVCC, prescribed investment contract corporation, NRO investment corporation, or registered securities dealer member/participating organization of a Canadian designated stock exchange.",
        "No tax is payable under this Part for a taxation year by a corporation",
        overrides=[
            ov("exception", "186(1)", "No tax is payable under this Part for a taxation year by a corporation", "exempts bankrupts and enumerated financial/prescribed corporations from Part IV tax"),
        ],
        defLinks=["DIV-248-CORPORATION", "DIV-248-BANKRUPT", "DIV-248-INS-CORP", "DIV-248-PRESCRIBED", "DIV-248-NRO", "DIV-248-DSE"],
    ),
    rule(
        "DIV-186.2-EXEMPT", "186.2", "186.2", "definition", "the Act",
        "For subsection 186(1), dividends received in a taxation year by a corporation that was throughout the year a prescribed venture capital corporation from a prescribed qualifying corporation are deemed not to be taxable dividends.",
        "For the purposes of subsection 186(1), dividends received in a taxation year by a corporation that was, throughout the year, a prescribed venture capital corporation from a corporation that was a prescribed qualifying corporation with respect to those dividends shall be deemed not to be taxable dividends.",
        overrides=[
            ov("deeming", "186(1)", "shall be deemed not to be taxable dividends.", "exempts prescribed venture capital corporation dividends from Part IV tax"),
        ],
        defLinks=["DIV-248-DIVIDEND", "DIV-248-CORPORATION", "DIV-248-PRESCRIBED", "DIV-89-1-TAXABLE-DIV"],
    ),
    rule(
        "DIV-187-1", "187", "187(1)", "duty", "corporation liable for Part IV tax",
        "Every corporation liable to pay Part IV tax for a taxation year on a dividend received in the year shall file a Part IV return in prescribed form on or before its Part I return filing-due date.",
        "Every corporation that is liable to pay tax under this Part for a taxation year in respect of a dividend received by it in the year shall, on or before the day on or before which it is required to file its return of income under Part I for the year, file a return for the year under this Part in prescribed form.",
        defLinks=["DIV-248-CORPORATION", "DIV-248-DIVIDEND", "DIV-248-PRESCRIBED"],
    ),
    rule(
        "DIV-187-2", "187", "187(2)", "duty", "corporation failing to pay Part IV tax on time",
        "Where a corporation liable for Part IV tax fails to pay all or part on or before the required payment day, it shall pay interest to the Receiver General at the prescribed rate from the required day to the day of payment.",
        "it shall pay to the Receiver General interest at the prescribed rate on the amount that it failed to pay computed from the day on or before which the tax was required to be paid to the day of payment.",
        defLinks=["DIV-248-CORPORATION", "DIV-248-PRESCRIBED"],
    ),
    rule(
        "DIV-187-3", "187", "187(3)", "applicationGate", "the Act",
        "Sections 151, 152, 158 and 159, subsections 161(7) and (11), sections 162 to 167 and Division J of Part I apply to Part IV with such modifications as the circumstances require.",
        "Sections 151, 152, 158 and 159, subsections 161(7) and 161(11), sections 162 to 167 and Division J of Part I are applicable to this Part with such modifications as the circumstances require.",
    ),
]


# Edge-existence combination theorems (rule id, target, kind).
COMBOS = [
    ("DIV-89-1-EEDD-A", "89(1)", "exception"),
    ("DIV-89-1-EEDD-B", "89(1)", "exception"),
    ("DIV-89-1.1", "89(1)", "exception"),
    ("DIV-89-1.2", "89(1)", "exception"),
    ("DIV-89-7", "89(11)", "exception"),
    ("DIV-89-11", "89(12)", "subjectTo"),
    ("DIV-89-12", "89(11)", "exception"),
    ("DIV-89-13", "89(11)", "exception"),
    ("DIV-89-13", "89(12)", "exception"),
    ("DIV-82-1.1", "82(1)(c)", "exception"),
    ("DIV-83-1", "82(1)(a)", "exception"),
    ("DIV-83-2B", "82(1)(a)", "exception"),
    ("DIV-83-2.1", "83(2)(a)", "notwithstanding"),
    ("DIV-83-2.1", "83(2)(b)", "exception"),
    ("DIV-83-2.2", "83(2.1)", "exception"),
    ("DIV-83-2.3", "83(2.1)", "exception"),
    ("DIV-83-2.4", "83(2.1)", "exception"),
    ("DIV-83-3.1B", "83(3)", "exception"),
    ("DIV-184-3", "184(2)", "exception"),
    ("DIV-184-4", "184(3)", "exception"),
    ("DIV-184-5", "184(4)", "exception"),
    ("DIV-184-5", "184(3)", "exception"),
    ("DIV-185.1-2", "185.1(1)", "exception"),
    ("DIV-185.1-2", "89(1)", "notwithstanding"),
    ("DIV-185.1-3", "185.1(2)", "exception"),
    ("DIV-185.1-4", "185.1(3)", "exception"),
    ("DIV-185.1-4", "185.1(2)", "exception"),
    ("DIV-112-2.01", "112(1)", "exception"),
    ("DIV-112-2.01", "112(2)", "exception"),
    ("DIV-112-2.03", "112(2.01)", "exception"),
    ("DIV-112-2.1", "112(1)", "exception"),
    ("DIV-112-2.2", "112(1)", "exception"),
    ("DIV-112-2.21", "112(2.2)", "exception"),
    ("DIV-112-2.3", "112(1)", "exception"),
    ("DIV-112-2.4", "112(1)", "exception"),
    ("DIV-112-2.5", "112(2.4)", "exception"),
    ("DIV-112-3A", "112(5.5)", "subjectTo"),
    ("DIV-112-3B", "112(5.5)", "subjectTo"),
    ("DIV-112-3.01", "112(3)(a)", "exception"),
    ("DIV-112-3.01", "112(3)(b)", "exception"),
    ("DIV-112-3.3", "112(3.2)", "notwithstanding"),
    ("DIV-112-5.2", "112(5.3)", "subjectTo"),
    ("DIV-112-5.3", "112(5.2)", "exception"),
    ("DIV-112-5.5", "112(3)(a)", "exception"),
    ("DIV-112-5.5", "112(3)(b)", "exception"),
    ("DIV-112-5.6", "112(3.01)", "exception"),
    ("DIV-112-9", "112(8)", "exception"),
    ("DIV-129-1.1", "129(1)(a)", "exception"),
    ("DIV-129-2", "129(1)(a)", "exception"),
    ("DIV-129-4-FII", "129(4)", "exception"),
    ("DIV-129-6A", "129(4)", "exception"),
    ("DIV-129-7", "89(1)", "exception"),
    ("DIV-186-1.1", "186(1)", "notwithstanding"),
    ("DIV-186-5", "129(4)", "exception"),
    ("DIV-186-7", "186(4)", "forGreaterCertainty"),
    ("DIV-186.1-EXEMPT", "186(1)", "exception"),
]

EVALUATOR = '''
/-- Whole dollars as an amount, for golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

def nonEligGrossUp (nonEligNetDivs : Amount) : Amount :=
  evalExpr [("nonEligNetDivs", nonEligNetDivs)] (ruleFormula rule_DIV_82_1B_I)

def eligGrossUp (eligNetDivs : Amount) : Amount :=
  evalExpr [("eligNetDivs", eligNetDivs)] (ruleFormula rule_DIV_82_1B_II)

def nonEligDtc (gu : Amount) : Amount :=
  evalExpr [("nonEligGrossUp", gu)] (ruleFormula rule_DIV_121_A)

def eligDtc (gu : Amount) : Amount :=
  evalExpr [("eligGrossUp", gu)] (ruleFormula rule_DIV_121_B)

def lateCdaPenalty (dividendAmount monthsLate : Amount) : Amount :=
  evalExpr [("dividendAmount", dividendAmount), ("monthsLate", monthsLate)]
    (ruleFormula rule_DIV_83_4)

def ccpcGrip (prevGrip grf ati eligDivsF additions prevEligPaid prevEedd frtiPre frtiPost : Amount) : Amount :=
  evalExpr [
    ("prevGrip", prevGrip),
    ("generalRateFactor", grf),
    ("adjustedTaxableIncome", ati),
    ("gripEligDivsAndFaE", eligDivsF),
    ("gripAdditions4to6F", additions),
    ("prevEligDivsPaid", prevEligPaid),
    ("prevEedd", prevEedd),
    ("frtiPreSftcI", frtiPre),
    ("frtiPostSftcJ", frtiPost)
  ] (ruleFormula rule_DIV_89_1_GRIP)

def ccpcEedd (totalEligPaid gripEnd thisShare : Amount) : Amount :=
  evalExpr [
    ("totalEligDivsPaidYear", totalEligPaid),
    ("gripYearEnd", gripEnd),
    ("eligDivYearShare", thisShare)
  ] (ruleFormula rule_DIV_89_1_EEDD_A)

def nonCcpcEedd (totalEligAtTime lripAtTime thisShare : Amount) : Amount :=
  evalExpr [
    ("totalEligDivsAtTime", totalEligAtTime),
    ("lripAtTime", lripAtTime),
    ("eligDivTimeShare", thisShare)
  ] (ruleFormula rule_DIV_89_1_EEDD_B)

def dividendRefund (eligPaid nonEligPaid erdtoh nerdtoh : Amount) : Amount :=
  evalExpr [
    ("eligDivsPaid", eligPaid),
    ("nonEligDivsPaid", nonEligPaid),
    ("erdtohEnd", erdtoh),
    ("nerdtohEnd", nerdtoh)
  ] (ruleFormula rule_DIV_129_1A)

def partIvTax (nonConnDivs connShare payerRefund currLoss carryLoss : Amount) : Amount :=
  evalExpr [
    ("nonConnAssessableDivs", nonConnDivs),
    ("connectedDivShare", connShare),
    ("payerDividendRefund", payerRefund),
    ("currentYearLossesClaimed", currLoss),
    ("carryoverLossesClaimed", carryLoss)
  ] (ruleFormula rule_DIV_186_1)

def partIvLossAllocErtdoh (eNC eC lC lD nNC nC : Amount) : Amount :=
  evalExpr [
    ("partIvEligNonConn", eNC),
    ("partIvEligConn", eC),
    ("lossClaimedC", lC),
    ("lossClaimedD", lD),
    ("partIvNonEligNonConn", nNC),
    ("partIvNonEligConn", nC)
  ] (ruleFormula rule_DIV_129_4_2)

def partIIITax (origDiv deemedCda : Amount) : Amount :=
  evalExpr [
    ("originalDividend", origDiv),
    ("deemedCapitalDividend", deemedCda)
  ] (ruleFormula rule_DIV_184_2)

def partIII1Tax (eedd eeddParaC : Amount) : Amount :=
  evalExpr [
    ("eeddAmount", eedd),
    ("eeddAntiAvoidanceParaC", eeddParaC)
  ] (ruleFormula rule_DIV_185_1_1)

def indivStopLoss (rawLoss capDivs taxDivs : Amount) : Amount :=
  evalExpr [
    ("rawShareLoss", rawLoss),
    ("capitalDivsOnShare", capDivs),
    ("taxableDivsOnShare", taxDivs)
  ] (ruleFormula rule_DIV_112_3A)

def corpStopLoss (rawLoss dedTaxDivs capDivs licdDivs : Amount) : Amount :=
  evalExpr [
    ("rawShareLoss", rawLoss),
    ("deductibleTaxableDivsOnShare", dedTaxDivs),
    ("capitalDivsOnShare", capDivs),
    ("lifeInsCapitalDivsOnShare", licdDivs)
  ] (ruleFormula rule_DIV_112_3B)
'''

GOLDEN = [
    # s. 82 + s. 121: eligible & non-eligible gross-up + DTC
    ("golden_elig_grossup_10000", "amountEq (eligGrossUp (d 10000)) (d 3800) = true"),
    ("golden_elig_dtc_10000", "amountEq (eligDtc (eligGrossUp (d 10000))) ⟨22800, 11⟩ = true"),
    ("golden_nonelig_grossup_10000", "amountEq (nonEligGrossUp (d 10000)) (d 1500) = true"),
    ("golden_nonelig_dtc_10000", "amountEq (nonEligDtc (nonEligGrossUp (d 10000))) ⟨13500, 13⟩ = true"),
    # s. 83(4): late CDA penalty below & above $50,000 crossover
    ("golden_late_cda_below_50k", "amountEq (lateCdaPenalty (d 24000) (d 6)) (d 120) = true"),
    ("golden_late_cda_at_50k", "amountEq (lateCdaPenalty (d 50000) (d 6)) (d 250) = true"),
    ("golden_late_cda_above_50k_capped", "amountEq (lateCdaPenalty (d 200000) (d 6)) (d 250) = true"),
    # s. 89(1): GRIP negative balance & EEDD clamping
    ("golden_grip_negative_allowed", "amountEq (ccpcGrip (d 10000) ⟨72, 100⟩ (d 0) (d 0) (d 0) (d 25000) (d 0) (d 0) (d 0)) (d (-15000)) = true"),
    ("golden_eedd_clamps_negative_grip", "amountEq (ccpcEedd (d 10000) (d (-15000)) (d 1)) (d 10000) = true"),
    ("golden_eedd_nonccpc_zero_lrip", "amountEq (nonCcpcEedd (d 50000) (d 0) (d 1)) (d 0) = true"),
    # s. 129(1)(a): ERDTOH/NERDTOH asymmetric waterfall
    ("golden_div_refund_waterfall_34500", "amountEq (dividendRefund (d 30000) (d 60000) (d 20000) (d 15000)) (d 34500) = true"),
    ("golden_div_refund_elig_no_nerdtoh_draw", "amountEq (dividendRefund (d 90000) (d 0) (d 10000) (d 50000)) (d 10000) = true"),
    ("golden_div_refund_nonelig_spills_erdtoh", "amountEq (dividendRefund (d 0) (d 90000) (d 20000) (d 10000)) (d 30000) = true"),
    # s. 186(1): Part IV tax non-connected & connected
    ("golden_part_iv_nonconn_30000", "amountEq (partIvTax (d 30000) (d 0) (d 0) (d 0) (d 0)) (d 11500) = true"),
    ("golden_part_iv_connected_wholly_owned", "amountEq (partIvTax (d 0) (d 1) (d 11500) (d 0) (d 0)) (d 11500) = true"),
    # s. 129(4.2): Part IV loss allocation reduces NERDTOH first
    ("golden_part_iv_loss_alloc_nerdtoh_first", "amountEq (partIvLossAllocErtdoh (d 11500) (d 0) (d 30000) (d 0) (d 11500) (d 0)) (d 11500) = true"),
    ("golden_part_iv_loss_alloc_overflow_erdtoh", "amountEq (partIvLossAllocErtdoh (d 11500) (d 0) (d 60000) (d 0) (d 11500) (d 0)) (d 0) = true"),
    # s. 184(2) & s. 185.1(1): Part III (60%) & Part III.1 (20% / 30%)
    ("golden_part_iii_excess_60pct", "amountEq (partIIITax (d 100000) (d 60000)) (d 24000) = true"),
    ("golden_part_iii1_standard_20pct", "amountEq (partIII1Tax (d 50000) (d 0)) (d 10000) = true"),
    ("golden_part_iii1_anti_avoidance_30pct", "amountEq (partIII1Tax (d 50000) (d 50000)) (d 15000) = true"),
    # s. 112(3): individual vs corporate share stop-loss
    ("golden_stop_loss_indiv_taxable_cushion", "amountEq (indivStopLoss (d 10000) (d 8000) (d 4000)) (d 4000) = true"),
    ("golden_stop_loss_corp_full_grind", "amountEq (corpStopLoss (d 10000) (d 6000) (d 5000) (d 0)) (d 0) = true"),
]

INTERACTIONS = [
    # Part IV non-connected tax on $60,000 equals s. 129(1)(a) ERDTOH dividend refund when passed through
    ("interaction_part_iv_s129_neutrality",
     "amountEq (partIvTax (d 60000) (d 0) (d 0) (d 0) (d 0)) (dividendRefund (d 60000) (d 0) (partIvTax (d 60000) (d 0) (d 0) (d 0) (d 0)) (d 0)) = true"),
    # Connected wholly-owned subsidiary dividend refund passes 1-for-1 into parent Part IV tax
    ("interaction_connected_sub_parent_neutrality",
     "amountEq (partIvTax (d 0) (d 1) (dividendRefund (d 30000) (d 0) (d 11500) (d 0)) (d 0) (d 0)) (d 11500) = true"),
    # Part III.1 anti-avoidance rate (30%) is exactly 3/2 of standard rate (20%)
    ("interaction_part_iii1_surtax_ratio",
     "amountEq (amountMul ⟨3, 2⟩ (partIII1Tax (d 40000) (d 0))) (partIII1Tax (d 40000) (d 40000)) = true"),
    # Negative GRIP does not inflate EEDD above the dividend paid, capping Part III.1 tax at 20% of dividend
    ("interaction_negative_grip_caps_part_iii1",
     "amountEq (partIII1Tax (ccpcEedd (d 10000) (d (-50000)) (d 1)) (d 0)) (d 2000) = true"),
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
            failures.append(f"{rid}: unknown formula variable {v!r}")
    elif k == "rate":
        try:
            parse_rate(v[0])
        except Exception:
            failures.append(f"{rid}: bad rate {v[0]!r}")
        check_expr(v[1], rid, failures)
    elif k in {"add", "sub", "mul", "lesser", "greater", "excess"}:
        check_expr(v[0], rid, failures)
        check_expr(v[1], rid, failures)
    else:
        failures.append(f"{rid}: unknown expr op {k!r}")


def lean_name(rid):
    return "rule_" + re.sub(r"[^A-Za-z0-9]", "_", rid)


def render(rules, labels, definition_ids, combos, path):
    lines = [
        "import CaLaw.Rules",
        "",
        "set_option maxRecDepth 8192",
        "set_option maxHeartbeats 0",
        "",
        "/-!",
        f"# {NAMESPACE}: Income Tax Act (`I-3.3`) — block `{BLOCK}`",
        "",
        f"Generated by `tools/rules_{BLOCK}.py` from the official Justice Laws XML.",
        "-/",
        "",
        f"namespace {NAMESPACE}",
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
