#!/usr/bin/env python3
"""Rules layer block: Administration (Income Tax Act, I-3.3: Divisions I and J
and Part XV — filing s. 150, assessment & normal reassessment period
ss. 152(2)/(3.1)/(4)/(7)/(8), payment s. 158, arrears interest s. 161(1),
penalties ss. 162(1)/(2)/(7) and 163(1.1), refunds s. 164(1), objections
ss. 165(1)/(3), extensions ss. 166.1(1)/(7), appeals s. 169(1), taxpayer
relief s. 220(3.1), record retention s. 230(4), and requirement for
information s. 231.2(1)).

Block id: ita-administration (docs/rules-blocks.json). Claim issue #90.
Statement hash: stmt-0da2d4c1.

Depends on: pilot-ita (which encoded ss. 152(1), 153(1), 163(1)-(2), 230(1),
231.1(1)/(1)(c), and 241(1)-(3)). This block extends those provisions without
redoing them (for example, s. 163(1.1) supplies the penalty calculation that
pilot-ita's ITA-163-1 marked as an unencoded gap).

Named gaps (provisions and definitions outside this slice):
- Reused from pilot-ita: ss. 152(1), 153(1), 163(1)-(2), 230(1),
  231.1(1)/(1)(c), 241(1)-(3), 248(1) (taxpayer, taxable capital gain).
- Reused from ita-anti-avoidance: s. 245(6) (GAAR consequential request).
- External ITA definitions & provisions: s. 248(1) (balance-due day,
  filing-due date, prescribed, graduated rate estate, registered charity,
  mutual fund trust, Canadian-controlled private corporation, tax treaty);
  ss. 122.6, 125.4-125.6, 127.1 (in ita-sred), 143.2(1), 146.01-146.02,
  150(1.2)/(3), 152(4.01)-(6.1), 156-157 (instalments), 161(2)-(11),
  162(10)/(10.1), 163(2.22), 166.2 (Tax Court extension), 191.5(9),
  212(5.1), 231.2(1.1)/(2) (unnamed persons), 233.3, 237.1-237.5, 257;
  Tax Court of Canada Act; case-law standards ("with all due dispatch",
  "misrepresentation attributable to neglect, carelessness or wilful default",
  "just and equitable", "bona fide intention").

Run: python3 tools/rules_ita-administration.py
Then: lake build CaLaw
"""

import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "src-data", "cache.json")
XML_PATH = os.path.join(ROOT, "src-data", "laws-lois-xml", "eng", "acts", "I-3.3.xml")
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "Administration.lean")
JSON_OUT = os.path.join(ROOT, "results", "ita-administration-rules.json")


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
    # SECTION 150: FILING OF RETURNS
    # =========================================================================
    R(
        "ITA-150-1",
        "150(1)",
        "150",
        "duty",
        "a taxpayer (or legal representative, guardian, or person required "
        "by Ministerial written notice)",
        "Subject to subsection 150(1.1), a return of income in prescribed "
        "form containing prescribed information shall be filed with the "
        "Minister without notice or demand for each taxation year: (a) for a "
        "corporation (meeting Canadian residence/business/TCP/tax conditions, "
        "excluding corporations whose only Canadian business revenue is "
        "subject to s. 212(5.1) tax, excluded dispositions, or treaty-protected "
        "TCP dispositions), within 6 months after year-end; (b) for an "
        "individual dying after October and on or before the filing-due date, "
        "by legal representatives by the later of the ordinary due date and "
        "6 months after death; (c) for an estate or trust, within 90 days "
        "after year-end; (d) for any other person, by April 30 (or June 15 "
        "if carrying on a business whose expenditures were not primarily "
        "s. 143.2(1) tax shelter investments, or cohabiting spouse/partner "
        "thereof, or later of ordinary due date and 6 months after spouse's "
        "death under (d)(iii)); and (e) where no person described in (a), "
        "(b), or (d) has filed, by any person required by Ministerial written "
        "notice within a reasonable time. 'Prescribed form/information', "
        "'reasonable time', and external cross-references (ss. 212(5.1), "
        "143.2(1), 122.6, 'excluded disposition') are named gaps.",
        [
            "Subject to subsection 150(1.1) filing exceptions",
            "Return must be in prescribed form and contain prescribed "
            "information",
            "Internal carve-outs: para (a) excludes s. 212(5.1)-only revenue, "
            "excluded dispositions, and treaty-protected TCP; para (d)(ii)(A) "
            "excludes s. 143.2(1) tax shelter businesses from the June 15 "
            "extension; para (e) applies where no person under (a), (b), or "
            "(d) has filed",
        ],
        "Subject to subsection (1.1), a return of income that is in "
        "prescribed form and that contains prescribed information shall be "
        "filed with the Minister, without notice or demand for the return, "
        "for each taxation year of a taxpayer,",
        overrides=[
            E(
                "subjectTo",
                "150(1.1)",
                "Subject to subsection (1.1)",
                "Yields to the subsection 150(1.1) exceptions for registered "
                "charity corporations and individuals without tax/gains/HBP/LLP.",
            )
        ],
        amounts=[
            ["6 months after year-end corporate/death filing deadline", 6, 1],
            ["90 days after year-end estate/trust filing deadline", 90, 1],
        ],
    ),
    R(
        "ITA-150-1-1",
        "150(1.1)",
        "150",
        "exemption",
        "the Act",
        "Subject to subsection 150(1.2) (named gap), subsection 150(1) does "
        "not apply to a taxation year if (a) the taxpayer is a corporation "
        "that was a registered charity throughout the year, or (b) the "
        "taxpayer is an individual unless (i) Part I tax is payable, (ii) "
        "resident with a taxable capital gain or capital property "
        "disposition, (iii) non-resident with a taxable capital gain or TCP "
        "disposition (other than excluded disposition), or (iv) positive "
        "year-end HBP or LLP balance.",
        [
            "Subject to subsection 150(1.2)",
            "Taxpayer is a registered charity corporation or an individual "
            "not meeting any of subparagraphs (b)(i)-(iv)",
        ],
        "Subject to subsection (1.2), subsection (1) does not apply to a "
        "taxation year of a taxpayer if",
        overrides=[
            E(
                "subjectTo",
                "150(1.2)",
                "Subject to subsection (1.2)",
                "Yields to subsection 150(1.2) (outside this block).",
            ),
            E(
                "exception",
                "150(1)",
                "subsection (1) does not apply to a taxation year of a "
                "taxpayer if",
                "Exempts registered charities and individuals with no filing "
                "trigger from subsection 150(1).",
            ),
        ],
    ),
    R(
        "ITA-150-2",
        "150(2)",
        "150",
        "duty",
        "every person to whom the Minister sends a demand for a return",
        "Every person, whether or not liable to pay Part I tax and whether "
        "or not a return was filed under subsection 150(1) or (3), shall on "
        "demand sent by the Minister file within the reasonable time "
        "stipulated in the demand a return of income in prescribed form and "
        "containing prescribed information for the designated taxation year. "
        "'Reasonable time', 'prescribed form/information', and subsection "
        "150(3) are named gaps.",
        ["The Minister has sent a demand for a return"],
        "Every person, whether or not the person is liable to pay tax under "
        "this Part for a taxation year and whether or not a return has been "
        "filed under subsection (1) or (3), shall, on demand sent by the "
        "Minister, file, within such reasonable time stipulated in the "
        "demand, with the Minister in prescribed form and containing "
        "prescribed information a return of the income for the taxation year "
        "designated in the demand.",
    ),
    # =========================================================================
    # SECTION 152: NOTICE OF ASSESSMENT, NORMAL REASSESSMENT PERIOD, VALIDITY
    # (s. 152(1) is already encoded in pilot-ita)
    # =========================================================================
    R(
        "ITA-152-2",
        "152(2)",
        "152",
        "duty",
        "the Minister",
        "After examination of a return (under subsection 152(1), pilot-ita), "
        "the Minister shall send a notice of assessment to the person by "
        "whom the return was filed.",
        ["The Minister has examined the return"],
        "After examination of a return, the Minister shall send a notice of "
        "assessment to the person by whom the return was filed.",
    ),
    R(
        "ITA-152-3-1",
        "152(3.1)",
        "152",
        "definition",
        "the Act",
        "For subsections 152(4), (4.01), (4.2), (4.3), (4.31), (5), and (9), "
        "the 'normal reassessment period' for a taxpayer for a taxation year "
        "is: (a) 4 years after the earlier of the day of sending of the "
        "original assessment notice or original nil-tax notification if at "
        "year-end the taxpayer is a mutual fund trust or a corporation other "
        "than a Canadian-controlled private corporation; and (b) 3 years "
        "after that earlier day in any other case (individuals, CCPCs, other "
        "trusts).",
        [],
        "the normal reassessment period for a taxpayer in respect of a "
        "taxation year is (a) if at the end of the year the taxpayer is a "
        "mutual fund trust or a corporation other than a Canadian-controlled "
        "private corporation, the period that ends four years after the "
        "earlier of",
        amounts=[
            ["4 years normal reassessment period for non-CCPC / MFT", 4, 1],
            ["3 years normal reassessment period in any other case", 3, 1],
        ],
    ),
    R(
        "ITA-152-4",
        "152(4)",
        "152",
        "power",
        "the Minister",
        "The Minister may at any time make an assessment, reassessment, or "
        "additional assessment of Part I tax, interest, or penalties, or "
        "issue a nil-tax notification, EXCEPT that an assessment, "
        "reassessment, or additional assessment may be made after the "
        "taxpayer's normal reassessment period only if: (a)(i) "
        "misrepresentation attributable to neglect, carelessness or wilful "
        "default, or fraud; (a)(ii) waiver in prescribed form filed within "
        "the normal reassessment period; (b)–(b.95) extended 3-year / "
        "36-month / 4-year / 6-year / 10-year windows for loss carrybacks, "
        "non-arm's length non-resident/transfer-pricing transactions, "
        "unreported real property, undisclosed GAAR/reportable/notifiable "
        "transactions, and specified forms; (c)–(c.1) waivers within "
        "extended windows; or (d) consequential provincial reassessments "
        "(1 year / 90 days). Misrepresentation/neglect/fraud, prescribed "
        "forms, and full enumeration of paras (b)-(b.95)/(d) triggers are "
        "named gaps (partial coverage).",
        [
            "Within the normal reassessment period, or if after it, one of "
            "the exceptions in paragraphs (a) through (d) applies"
        ],
        "The Minister may at any time make an assessment, reassessment or "
        "additional assessment of tax for a taxation year, interest or "
        "penalties, if any, payable under this Part by a taxpayer or notify "
        "in writing any person by whom a return of income for a taxation "
        "year has been filed that no tax is payable for the year, except "
        "that an assessment, reassessment or additional assessment may be "
        "made after the taxpayer’s normal reassessment period in respect of "
        "the year only if",
        overrides=[
            E(
                "exception",
                "assessments after the normal reassessment period not "
                "falling within paragraphs 152(4)(a)-(d)",
                "except that an assessment, reassessment or additional "
                "assessment may be made after the taxpayer’s normal "
                "reassessment period in respect of the year only if",
                "Statute-bars assessments after the normal reassessment "
                "period unless an enumerated exception applies.",
            )
        ],
        amounts=[
            ["3 years extended reassessment window in para (b)", 3, 1],
            ["4 years extended window for para (3.1)(a) taxpayers in paras (b.5)-(b.8), (b.91)-(b.93), (b.95)", 4, 1],
            ["6 years extended window in para (b.4)", 6, 1],
            ["10 years extended window in subpara (b.9)(ii)", 10, 1],
            ["36 months extended window in paras (b.94)-(b.941)", 36, 1],
            ["1 year consequential provincial reassessment window in para (d)", 1, 1],
            ["90 days notice period in subpara (d)(ii)", 90, 1],
        ],
        defLinks=["ITA-152-3-1"],
    ),
    R(
        "ITA-152-7",
        "152(7)",
        "152",
        "power",
        "the Minister",
        "The Minister is not bound by a return or information supplied by or "
        "on behalf of a taxpayer and may, notwithstanding any return or "
        "information supplied or if no return has been filed, assess the "
        "Part I tax payable (arbitrary/net-worth assessment power).",
        [],
        "The Minister is not bound by a return or information supplied by or "
        "on behalf of a taxpayer and, in making an assessment, may, "
        "notwithstanding a return or information so supplied or if no return "
        "has been filed, assess the tax payable under this Part.",
        overrides=[
            E(
                "notwithstanding",
                "a return or information supplied by or on behalf of a "
                "taxpayer",
                "notwithstanding a return or information so supplied",
                "Allows the Minister to assess independently of filed "
                "returns or supplied information.",
            )
        ],
    ),
    R(
        "ITA-152-8",
        "152(8)",
        "152",
        "definition",
        "the Act",
        "An assessment is, subject to being varied or vacated on an "
        "objection (s. 165) or appeal (s. 169) and subject to reassessment, "
        "deemed to be valid and binding notwithstanding any error, defect, "
        "or omission in the assessment or any related proceeding under the "
        "Act.",
        [],
        "An assessment shall, subject to being varied or vacated on an "
        "objection or appeal under this Part and subject to a reassessment, "
        "be deemed to be valid and binding notwithstanding any error, defect "
        "or omission in the assessment or in any proceeding under this Act "
        "relating thereto.",
        overrides=[
            E(
                "subjectTo",
                "165(1)",
                "subject to being varied or vacated on an objection or "
                "appeal under this Part and subject to a reassessment",
                "Validity yields to variation/vacation on objection "
                "(ss. 165(1)/(3)), appeal (s. 169), or reassessment (s. 152(4)).",
            ),
            E(
                "subjectTo",
                "165(3)",
                "subject to being varied or vacated on an objection or "
                "appeal under this Part and subject to a reassessment",
                "Minister's reconsideration duty on objection varies or "
                "vacates the assessment.",
            ),
            E(
                "subjectTo",
                "169(1)",
                "subject to being varied or vacated on an objection or "
                "appeal under this Part and subject to a reassessment",
            ),
            E(
                "subjectTo",
                "152(4)",
                "subject to being varied or vacated on an objection or "
                "appeal under this Part and subject to a reassessment",
            ),
            E(
                "deeming",
                "an assessment, as valid and binding despite procedural "
                "errors, defects, or omissions",
                "be deemed to be valid and binding",
                "Statutory presumption of validity of assessments.",
            ),
            E(
                "notwithstanding",
                "any error, defect or omission in the assessment or related "
                "proceeding",
                "notwithstanding any error, defect or omission in the "
                "assessment or in any proceeding under this Act relating "
                "thereto",
                "Insulates assessments from technical defects.",
            ),
        ],
    ),
    # =========================================================================
    # SECTIONS 158 & 161: PAYMENT AND ARREARS INTEREST
    # =========================================================================
    R(
        "ITA-158",
        "158",
        "158",
        "duty",
        "a taxpayer to whom the Minister mails a notice of assessment",
        "Where the Minister mails a notice of assessment of any amount "
        "payable by a taxpayer, the unpaid part of the assessed amount is "
        "payable forthwith by the taxpayer to the Receiver General.",
        ["The Minister has mailed a notice of assessment of an amount payable"],
        "Where the Minister mails a notice of assessment of any amount "
        "payable by a taxpayer, that part of the amount assessed then "
        "remaining unpaid is payable forthwith by the taxpayer to the "
        "Receiver General.",
    ),
    R(
        "ITA-161-1",
        "161(1)",
        "161",
        "duty",
        "a taxpayer with unpaid taxes after the balance-due day",
        "Where at any time after a taxpayer's balance-due day for a taxation "
        "year (a) total taxes payable under Parts I, I.3, VI, VI.1, and VI.2 "
        "exceed (b) total amounts paid and applied on account at or before "
        "that time, the taxpayer shall pay to the Receiver General interest "
        "at the prescribed rate on the excess for the period it is "
        "outstanding. Prescribed rate (Reg 4301) is a named gap.",
        [
            "After the taxpayer's balance-due day for the taxation year",
            "Total taxes payable exceed total amounts paid and applied",
        ],
        "the taxpayer shall pay to the Receiver General interest at the "
        "prescribed rate on the excess, computed for the period during which "
        "that excess is outstanding.",
    ),
    # =========================================================================
    # SECTIONS 162 & 163(1.1): PENALTIES (WITH TYPED FORMULAS)
    # =========================================================================
    R(
        "ITA-162-1",
        "162(1)",
        "162",
        "penalty",
        "a person who fails to file a return of income as required by "
        "subsection 150(1)",
        "Every person who fails to file a return of income for a taxation "
        "year as and when required by subsection 150(1) is liable to a "
        "late-filing penalty equal to (a) 5% of unpaid Part I tax when the "
        "return was due, plus (b) 1% of that unpaid tax multiplied by the "
        "number of complete months late, not exceeding 12 months (maximum "
        "17% of unpaid tax). The typed formula computes 5% x unpaidTax + "
        "(1% x unpaidTax) x lesser(months, 12).",
        [
            "Person fails to file a return of income as and when required by "
            "subsection 150(1)",
            "Months counted are complete months late, capped at 12",
        ],
        "Every person who fails to file a return of income for a taxation "
        "year as and when required by subsection 150(1) is liable to a "
        "penalty equal to the total of (a) an amount equal to 5% of the "
        "person’s tax payable under this Part for the year that was unpaid "
        "when the return was required to be filed, and (b) the product "
        "obtained when 1% of the person’s tax payable under this Part for "
        "the year that was unpaid when the return was required to be filed "
        "is multiplied by the number of complete months, not exceeding 12",
        formula={
            "add": [
                {"rate": ["5/100", {"var": "unpaidTax"}]},
                {
                    "mul": [
                        {"rate": ["1/100", {"var": "unpaidTax"}]},
                        {"lesser": [{"var": "months"}, {"lit": "12"}]},
                    ]
                },
            ]
        },
        amounts=[
            ["5% base late-filing penalty rate in para (a)", 5, 100],
            ["1% per complete month late rate in para (b)", 1, 100],
            ["12 complete months maximum in para (b)", 12, 1],
        ],
    ),
    R(
        "ITA-162-2",
        "162(2)",
        "162",
        "penalty",
        "a repeat late filer to whom a subsection 150(2) demand was sent",
        "Every person who (a) fails to file a return as required by "
        "subsection 150(1), (b) was sent a demand under subsection 150(2), "
        "and (c) had, before the time of failure, a penalty payable under "
        "subsection 162(1) or (2) for any of the 3 preceding taxation years "
        "is liable to a repeated late-filing penalty equal to (d) 10% of "
        "unpaid Part I tax when due plus (e) 2% of unpaid tax multiplied by "
        "complete months late, not exceeding 20 months (maximum 50% of "
        "unpaid tax). The typed formula computes 10% x unpaidTax + "
        "(2% x unpaidTax) x lesser(months, 20).",
        [
            "Fails to file as required by subsection 150(1)",
            "Demand sent under subsection 150(2)",
            "Prior penalty payable, before the time of failure, under "
            "s. 162(1) or (2) for any of the 3 preceding taxation years",
        ],
        "is liable to a penalty equal to the total of (d) an amount equal to "
        "10% of the person’s tax payable under this Part for the year that "
        "was unpaid when the return was required to be filed, and (e) the "
        "product obtained when 2% of the person’s tax payable under this "
        "Part for the year that was unpaid when the return was required to "
        "be filed is multiplied by the number of complete months, not "
        "exceeding 20",
        formula={
            "add": [
                {"rate": ["10/100", {"var": "unpaidTax"}]},
                {
                    "mul": [
                        {"rate": ["2/100", {"var": "unpaidTax"}]},
                        {"lesser": [{"var": "months"}, {"lit": "20"}]},
                    ]
                },
            ]
        },
        amounts=[
            ["3 preceding taxation years lookback in para (c)", 3, 1],
            ["10% base repeated late-filing rate in para (d)", 10, 100],
            ["2% per complete month late rate in para (e)", 2, 100],
            ["20 complete months maximum in para (e)", 20, 1],
        ],
    ),
    R(
        "ITA-162-7",
        "162(7)",
        "162",
        "penalty",
        "a person (other than a registered charity) or partnership failing "
        "to file an information return or comply with a duty",
        "Every person (other than a registered charity) or partnership who "
        "fails (a) to file an information return when required or (b) to "
        "comply with a duty or obligation under the Act or regulations is "
        "liable (except where another provision other than ss. 162(10), "
        "162(10.1), or 163(2.22) sets a penalty), for each such failure, to "
        "a penalty equal to the greater of $100 and $25 multiplied by the "
        "number of days the failure continues, not exceeding 100 days "
        "(floor $100, cap $2,500). The typed formula computes "
        "greater(100, 25 x lesser(days, 100)).",
        [
            "Person is not a registered charity",
            "Penalty applies in respect of each such failure",
            "No other provision (other than ss. 162(10), 162(10.1), "
            "163(2.22)) sets a penalty for the failure",
        ],
        "to a penalty equal to the greater of $100 and the product obtained "
        "when $25 is multiplied by the number of days, not exceeding 100, "
        "during which the failure continues.",
        overrides=[
            E(
                "exception",
                "failures for which another provision of this Act sets out a "
                "penalty",
                "except where another provision of this Act (other than "
                "subsection 162(10) or 162(10.1) or 163(2.22)) sets out a "
                "penalty for the failure",
                "General residual penalty yields where a specific penalty "
                "provision applies.",
            )
        ],
        formula={
            "greater": [
                {"lit": "100"},
                {
                    "mul": [
                        {"lit": "25"},
                        {"lesser": [{"var": "days"}, {"lit": "100"}]},
                    ]
                },
            ]
        },
        amounts=[
            ["$100 minimum penalty floor", 100, 1],
            ["$25 per day penalty rate", 25, 1],
            ["100 days maximum duration ($2,500 cap)", 100, 1],
        ],
    ),
    R(
        "ITA-163-1-1",
        "163(1.1)",
        "163",
        "penalty",
        "a person liable to a repeated failure-to-report penalty under "
        "subsection 163(1)",
        "Sets the amount of the repeated failure-to-report penalty imposed "
        "by subsection 163(1) (encoded in pilot-ita): equal to the lesser of "
        "(a) 10% of the unreported amount and (b) 0.5 x (A − B), where A is "
        "the total amounts that would be determined under paragraphs "
        "163(2)(a)–(g) if subsection 163(2) applied to the unreported amount "
        "and B is any amount deducted or withheld under subsection 153(1) "
        "(pilot-ita) that may reasonably be considered to be in respect of "
        "the unreported amount. The typed formula computes lesser(10% x "
        "unreported, 50% x (understatedTax − withheldTax)) directly as "
        "written; the s. 257 nil floor, 'may reasonably be considered to be', "
        "and paras 163(2)(a)-(g) computation of A are named gaps.",
        ["Person is liable to a penalty under subsection 163(1) (pilot-ita)"],
        "The amount of the penalty to which the person is liable under "
        "subsection (1) is equal to the lesser of (a) 10% of the unreported "
        "amount, and (b) the amount determined by the formula 0.5 × (A – B)",
        formula={
            "lesser": [
                {"rate": ["10/100", {"var": "unreported"}]},
                {
                    "rate": [
                        "5/10",
                        {
                            "sub": [
                                {"var": "understatedTax"},
                                {"var": "withheldTax"},
                            ]
                        },
                    ]
                },
            ]
        },
        amounts=[
            ["10% of unreported amount in para (a)", 10, 100],
            ["0.5 (50%) factor in para (b) formula", 5, 10],
        ],
    ),
    # =========================================================================
    # SECTION 164: REFUNDS
    # =========================================================================
    R(
        "ITA-164-1",
        "164(1)",
        "164",
        "duty",
        "the Minister",
        "If a taxpayer's return of income for a taxation year is filed "
        "within 3 years from the end of the year, the Minister (a) may "
        "(discretionary power) refund qualifying pre-assessment refundable "
        "credits (ss. 127.1, 125.4–125.6) and on or after assessment refund "
        "any remaining overpayment, and (b) shall (mandatory duty) with all "
        "due dispatch make the post-assessment overpayment refund if the "
        "taxpayer applies in writing within the Minister's subsection 152(4) "
        "assessment period (reading s. 152(4) without paragraph 152(4)(a)). "
        "'With all due dispatch' and unencoded overpayment/credit definitions "
        "(ss. 164(7), 127.1, 125.4-125.6) are named gaps.",
        [
            "Return of income for the taxation year is filed within 3 years "
            "from the end of the year",
            "Mandatory refund under para (b) requires written application "
            "within the s. 152(4) period (excluding para (4)(a))",
        ],
        "If the return of a taxpayer’s income for a taxation year has been "
        "made within 3 years from the end of the year, the Minister",
        overrides=[
            E(
                "exception",
                "152(4)",
                "if that subsection were read without reference to paragraph "
                "152(4)(a)",
                "Modifies the s. 152(4) assessment period for refund "
                "applications by excluding paragraph 152(4)(a) "
                "(misrepresentation, fraud, or waiver).",
            )
        ],
        amounts=[
            ["3 years from year-end filing deadline for refunds", 3, 1]
        ],
    ),
    # =========================================================================
    # DIVISION J: OBJECTIONS, EXTENSIONS, AND APPEALS (ss. 165, 166.1, 169)
    # =========================================================================
    R(
        "ITA-165-1",
        "165(1)",
        "165",
        "permission",
        "a taxpayer who objects to an assessment under Part I",
        "A taxpayer who objects to a Part I assessment may serve on the "
        "Minister a written notice of objection setting out the reasons and "
        "all relevant facts: (a) for an assessment in respect of a taxation "
        "year of an individual (other than a trust) or graduated rate "
        "estate, on or before the later of 1 year after the filing-due date "
        "for the year and 90 days after sending of the notice of assessment; "
        "and (b) in any other case (corporations, other trusts, or "
        "non-taxation-year assessments), on or before 90 days after sending "
        "of the notice of assessment.",
        [
            "Notice of objection is in writing setting out reasons and all "
            "relevant facts",
            "Served within 90 days after sending of notice of assessment (or, "
            "for an assessment in respect of a taxation year of an individual "
            "or graduated rate estate, the later of 1 year after filing-due "
            "date and 90 days)",
        ],
        "A taxpayer who objects to an assessment under this Part may serve "
        "on the Minister a notice of objection, in writing, setting out the "
        "reasons for the objection and all relevant facts,",
        amounts=[
            ["1 year after filing-due date alternative for individuals/GREs", 1, 1],
            ["90 days after sending of notice of assessment", 90, 1],
        ],
    ),
    R(
        "ITA-165-3",
        "165(3)",
        "165",
        "duty",
        "the Minister",
        "On receipt of a notice of objection under section 165, the Minister "
        "shall with all due dispatch reconsider the assessment and vacate, "
        "confirm, or vary the assessment or reassess, and notify the "
        "taxpayer in writing of the action. 'With all due dispatch' is a "
        "case-law timing standard (named gap).",
        ["The Minister has received a notice of objection under section 165"],
        "On receipt of a notice of objection under this section, the Minister "
        "shall, with all due dispatch, reconsider the assessment and vacate, "
        "confirm or vary the assessment or reassess, and shall thereupon "
        "notify the taxpayer in writing of the Minister’s action.",
    ),
    R(
        "ITA-166.1-1",
        "166.1(1)",
        "166.1",
        "permission",
        "a taxpayer who missed the deadline to object or make a s. 245(6) "
        "request",
        "Where no notice of objection under section 165 or consequential "
        "GAAR request under subsection 245(6) (ita-anti-avoidance) was "
        "served/made within time, the taxpayer may apply to the Minister to "
        "extend the time for serving the objection or making the request.",
        [
            "Time limited by section 165 or subsection 245(6) has expired "
            "without service/request"
        ],
        "Where no notice of objection to an assessment has been served under "
        "section 165, nor any request under subsection 245(6) made, within "
        "the time limited by those provisions for doing so, the taxpayer may "
        "apply to the Minister to extend the time for serving the notice of "
        "objection or making the request.",
    ),
    R(
        "ITA-166.1-7",
        "166.1(7)",
        "166.1",
        "applicationGate",
        "the Minister",
        "Application gate for subsection 166.1(1) extensions: no extension "
        "application shall be granted unless (a) made within 1 year after "
        "expiration of the statutory time limit, and (b) the taxpayer "
        "demonstrates (i) inability to act / instruct another OR bona fide "
        "intention to object/request within time, (ii) it would be just and "
        "equitable to grant the application, and (iii) the application was "
        "made as soon as circumstances permitted. 'Bona fide intention', "
        "'just and equitable', and 'as soon as circumstances permitted' are "
        "case-law judgment calls (named gaps).",
        [
            "Application made within 1 year after expiration of the time limit",
            "Taxpayer satisfies all three prongs of paragraph (b)",
        ],
        "No application shall be granted under this section unless (a) the "
        "application is made within one year after the expiration of the "
        "time otherwise limited by this Act for serving a notice of "
        "objection or making a request, as the case may be;",
        overrides=[
            E(
                "subjectTo",
                "166.1(1)",
                "No application shall be granted under this section unless",
                "Gates time-extension applications under subsection 166.1(1) "
                "(and the Minister's granting power in unencoded s. 166.1(5)).",
            )
        ],
        amounts=[
            ["1 year maximum extension window after original deadline", 1, 1]
        ],
    ),
    R(
        "ITA-169-1",
        "169(1)",
        "169",
        "permission",
        "a taxpayer who has served a notice of objection under section 165",
        "Where a taxpayer has served a notice of objection under section "
        "165, the taxpayer may appeal to the Tax Court of Canada to vacate "
        "or vary the assessment after either (a) the Minister confirms or "
        "reassesses, or (b) 90 days have elapsed after service without "
        "Ministerial notice of action; however, no appeal may be instituted "
        "more than 90 days after notice of confirmation or reassessment is "
        "sent under section 165.",
        [
            "Taxpayer has served a notice of objection under section 165",
            "Either Minister confirmed/reassessed or 90 days elapsed without "
            "notice",
            "Must be instituted within 90 days after confirmation or "
            "reassessment notice is sent",
        ],
        "Where a taxpayer has served notice of objection to an assessment "
        "under section 165, the taxpayer may appeal to the Tax Court of "
        "Canada to have the assessment vacated or varied after either",
        amounts=[
            ["90 days waiting period without Ministerial notice in para (b)", 90, 1],
            ["90 days appeal deadline after confirmation/reassessment", 90, 1],
        ],
    ),
    # =========================================================================
    # PART XV: TAXPAYER RELIEF, RECORD RETENTION, REQUIREMENT FOR INFORMATION
    # (ss. 230(1), 231.1(1)/(1)(c), 241(1)-(3) are already in pilot-ita)
    # =========================================================================
    R(
        "ITA-220-3-1",
        "220(3.1)",
        "220",
        "power",
        "the Minister",
        "Taxpayer relief power: on or before 10 calendar years after the end "
        "of a taxation year (or partnership fiscal period), or on "
        "application made on or before that day, the Minister may waive or "
        "cancel all or any portion of any penalty or interest otherwise "
        "payable under the Act for that year/period, and notwithstanding "
        "subsections 152(4) to (5), any necessary assessment of interest and "
        "penalties shall be made. Discretionary relief criteria live outside "
        "the statute in CRA administrative guidelines (IC07-1R1) and "
        "judicial review reasonableness case law (named gap).",
        [
            "Within 10 calendar years after the end of the taxation year or "
            "fiscal period (or application made within that 10-year window)"
        ],
        "The Minister may, on or before the day that is ten calendar years "
        "after the end of a taxation year of a taxpayer (or in the case of a "
        "partnership, a fiscal period of the partnership) or on application "
        "by the taxpayer or partnership on or before that day, waive or "
        "cancel all or any portion of any penalty or interest otherwise "
        "payable under this Act",
        overrides=[
            E(
                "notwithstanding",
                "152(4)",
                "notwithstanding subsections 152(4) to (5)",
                "Allows assessing cancelled interest/penalties outside the "
                "normal reassessment period of subsection 152(4).",
            ),
            E(
                "notwithstanding",
                "152(4.01) to (4.31)",
                "notwithstanding subsections 152(4) to (5)",
                "Intervening subsections spanned by the statutory range "
                "152(4) to (5) (outside this block).",
            ),
            E(
                "notwithstanding",
                "152(5)",
                "notwithstanding subsections 152(4) to (5)",
            ),
        ],
        amounts=[
            ["10 calendar years taxpayer relief limitation period", 10, 1]
        ],
    ),
    R(
        "ITA-230-4",
        "230(4)",
        "230",
        "duty",
        "every person required by section 230 to keep records and books of "
        "account",
        "Every person required by section 230 (subsection 230(1), pilot-ita) "
        "to keep records and books of account shall retain (a) records with "
        "a prescribed retention period (with supporting accounts and "
        "vouchers) for the prescribed period, and (b) all other records and "
        "books of account (with supporting accounts and vouchers) until the "
        "expiration of 6 years from the end of the last taxation year to "
        "which they relate. Prescribed retention periods (Reg. 5800) and "
        "'necessary to verify' are named gaps.",
        ["Person is required by section 230 to keep records and books of account"],
        "Every person required by this section to keep records and books of "
        "account shall retain",
        amounts=[
            ["6 years general record retention period in para (b)", 6, 1]
        ],
    ),
    R(
        "ITA-231.2-1",
        "231.2(1)",
        "231.2",
        "power",
        "the Minister",
        "Notwithstanding any other provision of the Act, subject to "
        "subsection 231.2(2) (unnamed persons judicial authorization, named "
        "gap), the Minister may for any purpose related to the "
        "administration or enforcement of the Act (including collection), a "
        "listed international agreement, or (for greater certainty) a tax "
        "treaty, by notice sent/served under subsection 231.2(1.1), require "
        "any person to provide within a stipulated reasonable time (a) any "
        "information or additional information (including a return) or (b) "
        "any document. 'Reasonable time', the administration/enforcement "
        "purpose standard, and service rules in s. 231.2(1.1) are named gaps.",
        [
            "Subject to subsection 231.2(2) judicial authorization for "
            "unnamed persons",
            "Purpose relates to administration/enforcement of the Act, "
            "listed international agreement, or tax treaty",
        ],
        "Notwithstanding any other provision of this Act, the Minister may, "
        "subject to subsection (2), for any purpose related to the "
        "administration or enforcement of this Act",
        overrides=[
            E(
                "notwithstanding",
                "any other provision of this Act",
                "Notwithstanding any other provision of this Act",
                "Requirement-for-information power overrides other Act "
                "provisions.",
            ),
            E(
                "subjectTo",
                "231.2(2)",
                "subject to subsection (2)",
                "Yields to judicial-authorization gate in subsection "
                "231.2(2) (outside this block) for unnamed persons.",
            ),
            E(
                "forGreaterCertainty",
                "administration or enforcement of a tax treaty with another "
                "country",
                "for greater certainty, of a tax treaty with another country",
                "Confirms information-gathering power extends to tax treaty "
                "administration.",
            ),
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
OKINDS = {
    "subjectTo",
    "notwithstanding",
    "forGreaterCertainty",
    "exception",
    "deeming",
}
VARS = {
    "unpaidTax",
    "months",
    "days",
    "unreported",
    "understatedTax",
    "withheldTax",
}

COMBOS = [
    ("ITA-150-1", "150(1.1)", "subjectTo"),
    ("ITA-150-1-1", "150(1)", "exception"),
    ("ITA-152-8", "165(1)", "subjectTo"),
    ("ITA-152-8", "169(1)", "subjectTo"),
    ("ITA-152-8", "152(4)", "subjectTo"),
    ("ITA-166.1-7", "166.1(1)", "subjectTo"),
    ("ITA-220-3-1", "152(4)", "notwithstanding"),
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

/-- s. 162(1) late-filing penalty: 5% x unpaidTax + (1% x unpaidTax) x min(months, 12). -/
def lateFilingPenalty (unpaidTax months : Amount) : Amount :=
  evalExpr [("unpaidTax", unpaidTax), ("months", months)]
    (ruleFormula rule_ITA_162_1)

/-- s. 162(2) repeated late-filing penalty: 10% x unpaidTax + (2% x unpaidTax) x min(months, 20). -/
def repeatedLateFilingPenalty (unpaidTax months : Amount) : Amount :=
  evalExpr [("unpaidTax", unpaidTax), ("months", months)]
    (ruleFormula rule_ITA_162_2)

/-- s. 162(7) information return / duty failure penalty: max($100, $25 x min(days, 100)). -/
def infoReturnPenalty (days : Amount) : Amount :=
  evalExpr [("days", days)]
    (ruleFormula rule_ITA_162_7)

/-- s. 163(1.1) repeated failure to report income penalty: min(10% x unreported, 50% x (A - B)). -/
def repeatedOmissionPenalty (unreported understatedTax withheldTax : Amount) : Amount :=
  evalExpr [("unreported", unreported), ("understatedTax", understatedTax),
            ("withheldTax", withheldTax)]
    (ruleFormula rule_ITA_163_1_1)
'''

GOLDEN = [
    ("golden_162_1_zero_months",
     "amountEq (lateFilingPenalty (d 10000) (d 0)) (d 500) = true"),
    ("golden_162_1_five_months",
     "amountEq (lateFilingPenalty (d 10000) (d 5)) (d 1000) = true"),
    ("golden_162_1_capped_at_12_months",
     "amountEq (lateFilingPenalty (d 10000) (d 18)) (d 1700) = true"),
    ("golden_162_2_zero_months",
     "amountEq (repeatedLateFilingPenalty (d 10000) (d 0)) (d 1000) = true"),
    ("golden_162_2_ten_months",
     "amountEq (repeatedLateFilingPenalty (d 10000) (d 10)) (d 3000) = true"),
    ("golden_162_2_capped_at_20_months",
     "amountEq (repeatedLateFilingPenalty (d 10000) (d 30)) (d 5000) = true"),
    ("golden_162_7_floor_at_2_days",
     "amountEq (infoReturnPenalty (d 2)) (d 100) = true"),
    ("golden_162_7_boundary_4_days",
     "amountEq (infoReturnPenalty (d 4)) (d 100) = true"),
    ("golden_162_7_mid_range_20_days",
     "amountEq (infoReturnPenalty (d 20)) (d 500) = true"),
    ("golden_162_7_capped_at_100_days",
     "amountEq (infoReturnPenalty (d 150)) (d 2500) = true"),
    ("golden_163_1_1_ten_pct_binds",
     "amountEq (repeatedOmissionPenalty (d 10000) (d 3500) (d 0)) (d 1000) = true"),
    ("golden_163_1_1_half_tax_binds",
     "amountEq (repeatedOmissionPenalty (d 10000) (d 2000) (d 1200)) (d 400) = true"),
    ("golden_163_1_1_fully_withheld_zero",
     "amountEq (repeatedOmissionPenalty (d 10000) (d 2000) (d 2000)) (d 0) = true"),
]

INTERACTIONS = [
    # Worked Fact Pattern 1: First-time vs repeat late filer ($20,000 unpaid, 15 months late)
    ("fp1_first_time_late_capped",
     "amountEq (lateFilingPenalty (d 20000) (d 15)) (d 3400) = true"),
    ("fp1_repeat_late_15_months",
     "amountEq (repeatedLateFilingPenalty (d 20000) (d 15)) (d 8000) = true"),
    # Worked Fact Pattern 2: Late information return (45 days) + repeated omission ($5,000, tax $1,500, withheld $300)
    ("fp2_info_return_45_days",
     "amountEq (infoReturnPenalty (d 45)) (d 1125) = true"),
    ("fp2_repeated_omission_10pct_binds",
     "amountEq (repeatedOmissionPenalty (d 5000) (d 1500) (d 300)) (d 500) = true"),
]


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_ita-administration.py from its "
                 "encoded rule data. Do not edit by hand.")
    lines.append("-- Income Tax Act (I-3.3): rules slice, administration")
    lines.append("-- (Divisions I and J and Part XV, extending pilot-ita).")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("open CaLaw.Rules")
    lines.append("")
    lines.append("namespace CaLaw.Rules.Administration")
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
    lines.append("end CaLaw.Rules.Administration")
    lines.append("")
    lines.append("namespace CaLaw.Rules")
    lines.append(f"export CaLaw.Rules.Administration ({' '.join(names)})")
    lines.append("end CaLaw.Rules")
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return len(lines)


def main():
    cache = json.load(open(CACHE, encoding="utf-8"))
    inst = {i["chapter"]: i for i in cache["en-acts"]}["I-3.3"]
    labels = [s["label"] for s in inst["sections"] if s["ctx"] == "body"]
    texts = section_texts(XML_PATH)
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
        if r["section"] not in labels:
            failures.append(f"{r['id']}: section {r['section']} not in I-3.3")
        text = texts.get(r["section"])
        if text is None:
            failures.append(f"{r['id']}: no XML text for s. {r['section']}")
            continue
        if r["quote"] not in text:
            failures.append(
                f"{r['id']}: quote not verbatim substring of s. {r['section']}"
            )
        for o in r["overrides"]:
            if o["kind"] not in OKINDS:
                failures.append(f"{r['id']}: bad override kind {o['kind']}")
            if o["words"] not in text:
                failures.append(
                    f"{r['id']}: override words for {o['target']} not verbatim "
                    f"substring of s. {r['section']}"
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
    os.makedirs(os.path.dirname(SLICE), exist_ok=True)
    render(rules, labels, definition_ids, SLICE)
    with open(JSON_OUT, "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=1, ensure_ascii=False)
    total_edges = sum(len(r["overrides"]) for r in rules)
    encoded_edges = sum(1 for r in rules for o in r["overrides"] if o["targetEncoded"])
    unencoded_edges = total_edges - encoded_edges
    print(
        f"I-3.3 administration regime: {len(rules)} rules, "
        f"{total_edges} override edges ({encoded_edges} encoded, {unencoded_edges} unencoded), "
        f"{sum(len(r['defLinks']) for r in rules)} definition links, "
        f"rendered Administration.lean"
    )
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words, section, defLink and formula checks pass")


if __name__ == "__main__":
    main()
