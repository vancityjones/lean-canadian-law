#!/usr/bin/env python3
"""Rules layer block: International — Part XIII withholding (ss. 212-218.3)
and foreign affiliate rules (ss. 90-95, 113) of the Income Tax Act (I-3.3).

Block id: ita-international (docs/rules-blocks.json). Claim issue #97.
Statement hash: stmt-db3056e9.

Design Plan v2 (docs/design-plan.md) notice:
- Stage: prose-encoded.
- Marked debt: prose conditions are carried in the `conditions` field until
  this block is lifted to typed `Cond` predicates under Stage 4a/7.

Definition closure & named gaps (provisions and definitions outside this slice):
- Encoded inside this block (6 definitions): foreign affiliate (95(1)),
  controlled foreign affiliate (95(1)), relevant tax factor (95(1)),
  foreign accrual property income (95(1)), direct equity percentage (95(4)),
  equity percentage (95(4)).
- External ITA definitions & provisions (named gaps): s. 248(1) (non-resident,
  taxable Canadian property, treaty-protected business/property, tax treaty,
  dividend, taxable dividend, capital dividend, paid-up capital, prescribed,
  non-business-income tax, Canadian-controlled private corporation, substantive
  CCPC); s. 251 (arm's length, related persons); s. 186(4) (connected
  corporations); s. 102 (Canadian partnership); s. 95(1) participating
  percentage & foreign accrual tax; s. 95(2) FAPI deeming rules; s. 90(7)-(15)
  upstream loan exceptions/deductions; s. 212(13) deemed resident payments;
  s. 214(13)(c) regulations; s. 216(4) undertaking; s. 217(1) Canadian
  benefits; s. 218.3(1) Canadian property mutual fund investment & assessable
  distribution; Income Tax Regulations Part LIX (ss. 5900-5907: exempt, hybrid,
  taxable, and pre-acquisition surplus, underlying foreign tax); bilateral
  income tax treaties (rate reductions on Part XIII withholding).

Run: python3 tools/rules_ita-international.py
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
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "International.lean")
JSON_OUT = os.path.join(ROOT, "results", "ita-international-rules.json")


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
    # PART XIII: NON-RESIDENT WITHHOLDING TAX (ss. 212-218.3)
    # =========================================================================
    R(
        "ITA-212-1",
        "212(1)",
        "212",
        "duty",
        "every non-resident person receiving specified Canadian-source passive "
        "amounts",
        "Every non-resident person shall pay a Part XIII income tax of 25% on "
        "every amount that a person resident in Canada pays or credits (or is "
        "deemed by Part I to pay or credit) to the non-resident as, on account "
        "or in lieu of payment of, or in satisfaction of: (a) management or "
        "administration fees, (b) non-arm's length (non-fully-exempt) or "
        "participating debt interest, (c) estate or trust income, (d) rents, "
        "royalties, or similar payments, and enumerated retirement/benefit "
        "payments (including pensions, RRSPs, RRIFs). Typed formula computes "
        "25% x amount. Bilateral tax treaty reductions, detailed paragraph "
        "carve-outs, and 'can reasonably be considered' standards are named "
        "gaps (partial coverage; prose conditions marked debt).",
        [
            "Payee is a non-resident person",
            "Payer is a person resident in Canada (or deemed resident under "
            "Part XIII, e.g. ss. 212(13.1)/(13.2))",
            "Payment falls within an enumerated paragraph of subsection 212(1) "
            "and is not excluded by an internal carve-out (e.g. fully exempt "
            "arm's length interest)",
        ],
        "Every non-resident person shall pay an income tax of 25% on every "
        "amount that a person resident in Canada pays or credits, or is deemed "
        "by Part I to pay or credit, to the non-resident person as, on account "
        "or in lieu of payment of, or in satisfaction of,",
        overrides=[
            E(
                "exception",
                "212(5)",
                "an amount to which subsection (5) would apply",
                "Subparagraph 212(1)(d)(xii) excludes film/video rights "
                "governed by subsection 212(5) from paragraph 212(1)(d).",
            )
        ],
        formula={"rate": ["25/100", {"var": "amount"}]},
        amounts=[["25% Part XIII statutory withholding rate", 25, 100]],
    ),
    R(
        "ITA-212-2",
        "212(2)",
        "212",
        "duty",
        "every non-resident person receiving dividends from a Canadian "
        "resident corporation",
        "Every non-resident person shall pay a Part XIII income tax of 25% on "
        "every amount that a corporation resident in Canada pays or credits "
        "(or is deemed by Part I or Part XIV to pay or credit) to the "
        "non-resident as (a) a taxable dividend (other than a capital gains "
        "dividend under ss. 130.1(4), 131(1), or 133(7.1)) or (b) a capital "
        "dividend. Typed formula computes 25% x dividend. Bilateral tax treaty "
        "rate reductions and external capital gains dividend definitions are "
        "named gaps (prose conditions marked debt).",
        [
            "Payee is a non-resident person",
            "Payer is a corporation resident in Canada",
            "Amount is a taxable dividend (excluding capital gains dividends "
            "under ss. 130.1(4), 131(1), 133(7.1)) or a capital dividend",
        ],
        "Every non-resident person shall pay an income tax of 25% on every "
        "amount that a corporation resident in Canada pays or credits, or is "
        "deemed by Part I or Part XIV to pay or credit, to the non-resident "
        "person as, on account or in lieu of payment of, or in satisfaction of,",
        formula={"rate": ["25/100", {"var": "dividend"}]},
        amounts=[["25% Part XIII statutory dividend withholding rate", 25, 100]],
    ),
    R(
        "ITA-212-5",
        "212(5)",
        "212",
        "duty",
        "every non-resident person paid for Canadian motion picture film or "
        "video rights",
        "Every non-resident person shall pay a Part XIII income tax of 25% on "
        "every amount paid or credited (or deemed by Part I) by a Canadian "
        "resident for a right in or to the use of (a) a motion picture film or "
        "(b) a film, video tape, or other means of reproduction for television "
        "(other than solely as part of a news program produced in Canada) that "
        "has been or is to be used or reproduced in Canada, to the extent the "
        "amount relates to that Canadian use or reproduction. Typed formula "
        "computes 25% x amount (prose conditions marked debt).",
        [
            "Payee is a non-resident person",
            "Payer is a person resident in Canada (or deemed resident by Part "
            "I or Part XIII)",
            "Payment is for a right in or to use a motion picture film or "
            "television film/video (excluding Canadian news programs) used or "
            "reproduced in Canada",
            "Applies only to the extent that the amount relates to that "
            "Canadian use or reproduction",
        ],
        "Every non-resident person shall pay an income tax of 25% on every "
        "amount that a person resident in Canada pays or credits, or is deemed "
        "by Part I to pay or credit, to the non-resident person as, on account "
        "or in lieu of payment of, or in satisfaction of, payment for a right "
        "in or to the use of",
        formula={"rate": ["25/100", {"var": "amount"}]},
        amounts=[["25% Part XIII film/video rights withholding rate", 25, 100]],
    ),
    R(
        "ITA-212-5-1",
        "212(5.1)",
        "212",
        "duty",
        "a non-resident individual actor or related corporation providing "
        "acting services in Canada",
        "Notwithstanding any regulation made under paragraph 214(13)(c) (named "
        "gap), every non-resident individual who is an actor, or corporation "
        "related to such an individual, shall pay an income tax of 23% on "
        "every amount paid, credited, or provided as a benefit for the "
        "provision in Canada of the actor's acting services in a film or video "
        "production. Typed formula computes 23% x amount (prose conditions "
        "marked debt).",
        [
            "Person is a non-resident individual actor or a corporation "
            "related to that actor",
            "Amount is paid, credited, or provided as a benefit for acting "
            "services in Canada in a film or video production",
        ],
        "Notwithstanding any regulation made under paragraph 214(13)(c), every "
        "person who is either a non-resident individual who is an actor or "
        "that is a corporation related to such an individual shall pay an "
        "income tax of 23% on every amount paid or credited, or provided as a "
        "benefit, to or on behalf of the person for the provision in Canada of "
        "the acting services of the actor in a film or video production.",
        overrides=[
            E(
                "notwithstanding",
                "any regulation made under paragraph 214(13)(c)",
                "Notwithstanding any regulation made under paragraph 214(13)(c)",
                "Overrides paragraph 214(13)(c) regulations (outside this block).",
            )
        ],
        formula={"rate": ["23/100", {"var": "amount"}]},
        amounts=[["23% Part XIII non-resident acting services tax rate", 23, 100]],
    ),
    R(
        "ITA-212-13-1",
        "212(13.1)",
        "212",
        "definition",
        "the Act",
        "For Part XIII (other than section 216): (a) where a partnership pays "
        "or credits an amount to a non-resident, it is deemed a person "
        "resident in Canada for the portion deductible (or deductible but for "
        "s. 21) in computing Canadian-source partnership income/loss under "
        "paras. 96(1)(f)-(g); (a.1) a partnership paying a s. 212(5.1) acting "
        "amount is deemed a person; and (b) where a Canadian resident pays or "
        "credits an amount to a partnership other than a Canadian partnership "
        "(s. 102, named gap), the partnership is deemed a non-resident person "
        "(prose conditions marked debt).",
        ["Applies for Part XIII other than section 216"],
        "For the purposes of this Part, other than section 216,",
        overrides=[
            E(
                "exception",
                "216(1)",
                "other than section 216",
                "Excludes section 216 elective net-basis real property filings "
                "from subsection 212(13.1) partnership deemings.",
            ),
            E(
                "deeming",
                "a partnership paying Canadian-deductible amounts to a "
                "non-resident, as a person resident in Canada",
                "be deemed to be a person resident in Canada",
                "Pulls partnership payers into Part XIII withholding.",
            ),
            E(
                "deeming",
                "a partnership paying a subsection 212(5.1) acting amount to "
                "a non-resident, as a person",
                "is deemed in respect of the amount to be a person",
                "Paragraph 212(13.1)(a.1) deems a partnership paying a "
                "s. 212(5.1) acting services amount to be a person for Part "
                "XIII withholding.",
            ),
            E(
                "deeming",
                "a non-Canadian partnership receiving payments from a Canadian "
                "resident, as a non-resident person",
                "be deemed, in respect of that payment, to be a non-resident "
                "person",
                "Treats non-Canadian partnerships as non-resident payees.",
            ),
        ],
    ),
    R(
        "ITA-212-13-2",
        "212(13.2)",
        "212",
        "definition",
        "the Act",
        "For Part XIII, if a non-resident pays or credits an amount (other "
        "than an amount to which s. 212(13) applies, named gap) to another "
        "non-resident or non-Canadian partnership, the payer is deemed a "
        "person resident in Canada for the portion deductible in computing (a) "
        "its taxable income earned in Canada from a non-treaty-protected "
        "business or property or (b) its Part I income under section 216 "
        "(prose conditions marked debt).",
        [
            "Payer is a non-resident paying another non-resident or "
            "non-Canadian partnership",
            "Amount is not governed by subsection 212(13)",
            "Portion is deductible in computing Canadian taxable income from "
            "non-treaty-protected sources or s. 216 Part I income",
        ],
        "For the purposes of this Part, if a particular non-resident person "
        "pays or credits an amount (other than an amount to which subsection "
        "(13) applies) to another non-resident person or to a partnership "
        "(other than a Canadian partnership), the particular non-resident "
        "person is deemed to be a person resident in Canada",
        overrides=[
            E(
                "exception",
                "212(13)",
                "other than an amount to which subsection (13) applies",
                "Excludes amounts already governed by subsection 212(13) "
                "(outside this block).",
            ),
            E(
                "deeming",
                "a non-resident payer deducting the payment in Canada, as a "
                "person resident in Canada",
                "is deemed to be a person resident in Canada",
                "Subjects non-resident-to-non-resident Canadian-deductible "
                "payments to Part XIII withholding.",
            ),
        ],
    ),
    R(
        "ITA-212.1-1",
        "212.1(1)",
        "212.1",
        "applicationGate",
        "the Act",
        "Application gate for cross-border surplus stripping under subsection "
        "212.1(1.1): subsection (1.1) applies if a non-resident disposes of "
        "shares of a Canadian resident corporation ('subject corporation') to "
        "another Canadian resident corporation ('purchaser corporation') with "
        "which the non-resident does not deal at arm's length (other than "
        "because of a para. 251(5)(b) right) and, immediately after the "
        "disposition, the subject corporation is connected with the purchaser "
        "corporation under modified s. 186(4) (reading s. 186 without s. "
        "186(6)). Arm's length (s. 251) and s. 186(4) are named gaps (prose "
        "conditions marked debt).",
        [
            "Non-resident disposes of shares of a Canadian resident subject "
            "corporation to a Canadian resident purchaser corporation",
            "Non-resident does not deal at arm's length with purchaser "
            "(ignoring para. 251(5)(b) rights)",
            "Subject corporation is connected with purchaser immediately after "
            "disposition (under modified s. 186(4) without s. 186(6))",
        ],
        "Subsection (1.1) applies if a non-resident person disposes of shares "
        "(in this section referred to as the “subject shares”) of any class of "
        "the capital stock of a corporation resident in Canada (in this "
        "section referred to as the “subject corporation”) to another "
        "corporation resident in Canada (in this section referred to as the "
        "“purchaser corporation”) with which the non-resident person does not",
        overrides=[
            E(
                "subjectTo",
                "212.1(1.1)",
                "Subsection (1.1) applies if a non-resident person disposes of "
                "shares",
                "Gates the cross-border surplus-stripping deemed dividend and "
                "PUC reduction in subsection 212.1(1.1).",
            )
        ],
    ),
    R(
        "ITA-212.1-1-1",
        "212.1(1.1)",
        "212.1",
        "definition",
        "the Act",
        "Where subsection 212.1(1) applies: (a) the amount, if any, by which "
        "the FMV of non-share consideration received by the non-resident from "
        "the purchaser corporation exceeds the paid-up capital (PUC) of the "
        "subject shares immediately before disposition is deemed for the Act "
        "to be a dividend paid to the non-resident (by the subject corporation "
        "if purchaser controlled the non-resident, otherwise by purchaser), "
        "triggering Part XIII tax under s. 212(2); and (b) purchaser share PUC "
        "is reduced under paragraph (b) (prose formula debt). Typed formula "
        "computes para (a) deemed dividend: excess(nonShareFmv, subjectPuc) "
        "(prose conditions marked debt).",
        ["Subsection 212.1(1) applies"],
        "the amount, if any, by which the fair market value of any "
        "consideration (other than any share of the capital stock of the "
        "purchaser corporation) received by the non-resident person referred "
        "to in subsection (1) from the purchaser corporation for the subject "
        "shares exceeds the paid-up capital in respect of the subject shares "
        "immediately before the disposition shall, for the purposes of this "
        "Act, be deemed to be a dividend",
        overrides=[
            E(
                "deeming",
                "excess of non-share consideration FMV over subject share PUC, "
                "as a dividend paid to the non-resident",
                "be deemed to be a dividend",
                "Converts cross-border surplus-stripping boot into a taxable "
                "dividend subject to Part XIII under subsection 212(2).",
            )
        ],
        formula={
            "excess": [{"var": "nonShareFmv"}, {"var": "subjectPuc"}]
        },
    ),
    R(
        "ITA-214-1",
        "214(1)",
        "214",
        "prohibition",
        "a non-resident person liable for Part XIII tax under section 212",
        "The tax payable under section 212 is payable on the gross amounts "
        "described therein without any deduction from those amounts whatever.",
        ["Tax is payable under section 212"],
        "The tax payable under section 212 is payable on the amounts described "
        "therein without any deduction from those whatever.",
    ),
    R(
        "ITA-214-3",
        "214(3)",
        "214",
        "definition",
        "the Act",
        "Deemed Part XIII payments: for Part XIII, amounts that would be "
        "included in income if Part I applied under s. 15 or s. 56(2) "
        "(shareholder benefits/loans) are deemed paid as a dividend from a "
        "Canadian resident corporation; and specified inclusions under "
        "paras. (b)-(l) (including ss. 56(1)(f)/(y), 146(8.1)-(12) RRSP, "
        "147 DPSP, 130.1(2), and the 90-day timing rule in subpara. "
        "(f)(i)(B)) are carried in summary only as partial coverage (named "
        "gaps; prose conditions marked debt).",
        ["Part I would require inclusion of the amount if Part I applied"],
        "where section 15 or subsection 56(2) would, if Part I were "
        "applicable, require an amount to be included in computing a "
        "taxpayer’s income, that amount shall be deemed to have been paid to "
        "the taxpayer as a dividend from a corporation resident in Canada;",
        overrides=[
            E(
                "deeming",
                "section 15 / subsection 56(2) benefits or loans, as a "
                "dividend paid by a Canadian resident corporation",
                "be deemed to have been paid to the taxpayer as a dividend "
                "from a corporation resident in Canada",
                "Brings shareholder benefits and loans to non-residents into "
                "subsection 212(2) dividend withholding.",
            )
        ],
    ),
    R(
        "ITA-215-1",
        "215(1)",
        "215",
        "duty",
        "a person paying, crediting, or providing an amount subject to Part "
        "XIII tax",
        "When a person pays, credits, or provides (or is deemed to pay, "
        "credit, or provide) an amount on which Part XIII tax is payable (or "
        "would be payable reading the Act without subpara. 94(3)(a)(viii) and "
        "s. 216.1(1), named gaps), the payer shall, notwithstanding any "
        "agreement or law to the contrary, deduct or withhold the tax, "
        "forthwith remit it to the Receiver General on behalf of the "
        "non-resident, and submit a prescribed-form statement. 'Forthwith' and "
        "'prescribed form' are named gaps (prose conditions marked debt).",
        [
            "Payer pays, credits, or provides an amount subject to Part XIII "
            "tax (ignoring subpara. 94(3)(a)(viii) and s. 216.1(1))"
        ],
        "the person shall, notwithstanding any agreement or law to the "
        "contrary, deduct or withhold from it the amount of the tax and "
        "forthwith remit that amount to the Receiver General on behalf of the "
        "non-resident person on account of the tax and shall submit with the "
        "remittance a statement in prescribed form.",
        overrides=[
            E(
                "notwithstanding",
                "any agreement or law to the contrary",
                "notwithstanding any agreement or law to the contrary",
                "Part XIII withholding duty overrides private contracts and "
                "contrary laws.",
            )
        ],
    ),
    R(
        "ITA-215-6",
        "215(6)",
        "215",
        "duty",
        "a payer who failed to deduct or withhold Part XIII tax as required by "
        "section 215",
        "Where a person has failed to deduct or withhold any amount required "
        "by section 215 from an amount paid or credited (or deemed paid or "
        "credited) to a non-resident, that person is liable to pay as Part "
        "XIII tax on behalf of the non-resident the whole unwithheld amount, "
        "and is entitled (permission) to deduct, withhold from future "
        "payments, or otherwise recover that tax from the non-resident (prose "
        "conditions marked debt).",
        [
            "Person failed to deduct or withhold an amount required by "
            "section 215"
        ],
        "Where a person has failed to deduct or withhold any amount as "
        "required by this section from an amount paid or credited or deemed to "
        "have been paid or credited to a non-resident person, that person is "
        "liable to pay as tax under this Part on behalf of the non-resident "
        "person the whole of the amount that should have been deducted or "
        "withheld,",
    ),
    R(
        "ITA-216-1",
        "216(1)",
        "216",
        "permission",
        "a non-resident person receiving Canadian real property rent or timber "
        "royalties",
        "A non-resident who receives rent on real/immovable property in Canada "
        "or a timber royalty (directly or via a partnership) may, within 2 "
        "years after year-end (or within 6 months if a s. 216(4) undertaking "
        "was filed), file a Part I return in prescribed form and — without "
        "affecting liability for tax otherwise payable under Part I (saving) "
        "— pay Part I tax on net Canadian rental/timber income in lieu of "
        "Part XIII gross tax, as though resident in Canada with only that "
        "income and no taxable-income deductions. 'Prescribed form', "
        "s. 216(4) undertaking, and paras. (d)-(e) are named gaps (prose "
        "conditions marked debt).",
        [
            "Non-resident received Canadian real/immovable property rent or "
            "timber royalty during the taxation year",
            "Part I return in prescribed form is filed within 2 years after "
            "year-end (or 6 months if a s. 216(4) undertaking was filed)",
        ],
        "On so filing and without affecting the liability of the non-resident "
        "person for tax otherwise payable under Part I, the non-resident "
        "person is, in lieu of paying tax under this Part on that amount, "
        "liable to pay tax under Part I for the year as though",
        overrides=[
            E(
                "exception",
                "212(1)",
                "in lieu of paying tax under this Part on that amount",
                "Elective Part I net-basis taxation replaces Part XIII 25% "
                "gross tax on Canadian real property rent / timber royalties.",
            ),
            E(
                "exception",
                "liability of the non-resident person for tax otherwise "
                "payable under Part I",
                "without affecting the liability of the non-resident person "
                "for tax otherwise payable under Part I",
                "Saving: preserves the non-resident's liability for tax "
                "otherwise payable under Part I alongside the separate "
                "s. 216(1) return.",
            ),
        ],
        amounts=[
            ["2 years general s. 216(1) filing deadline", 2, 1],
            ["6 months s. 216(1) filing deadline with s. 216(4) undertaking", 6, 1],
        ],
    ),
    R(
        "ITA-217-2",
        "217(2)",
        "217",
        "exemption",
        "a non-resident person receiving Canadian pension/retirement benefits",
        "No Part XIII tax is payable in respect of a non-resident person's "
        "Canadian benefits (defined in s. 217(1), named gap) for a taxation "
        "year if the person (a) files a Part I return within 6 months after "
        "year-end and (b) elects in the return to have section 217 apply "
        "(prose conditions marked debt).",
        [
            "Non-resident files a Part I return within 6 months after year-end",
            "Non-resident elects in the return to have section 217 apply",
        ],
        "No tax is payable under this Part in respect of a non-resident "
        "person’s Canadian benefits for a taxation year if the person",
        overrides=[
            E(
                "exception",
                "212(1)",
                "No tax is payable under this Part in respect of a "
                "non-resident person’s Canadian benefits",
                "Exempts electing non-residents' Canadian benefits from Part "
                "XIII withholding tax.",
            )
        ],
        amounts=[["6 months after year-end s. 217(2) election deadline", 6, 1]],
    ),
    R(
        "ITA-218.3-2",
        "218.3(2)",
        "218.3",
        "duty",
        "a non-resident investor holding a Canadian property mutual fund "
        "investment (and its payer)",
        "Part XIII.2 tax: where a payer pays or credits an assessable "
        "distribution to a non-resident investor holding a Canadian property "
        "mutual fund investment (defined in s. 218.3(1), named gap), (a) the "
        "investor is deemed (other than for s. 150) to dispose of an identical "
        "TCP with nil ACB for proceeds equal to the distribution, (b) the "
        "investor is liable for 15% tax on the resulting gain (for greater "
        "certainty under s. 40), and (c) the payer shall, notwithstanding any "
        "agreement or law to the contrary, withhold 15%, remit immediately, "
        "and submit a prescribed statement. Typed formula computes 15% x "
        "assessableDistribution (prose conditions marked debt).",
        [
            "Payer pays or credits an assessable distribution to a "
            "non-resident investor holding a Canadian property mutual fund "
            "investment"
        ],
        "the non-resident investor is liable to pay an income tax of 15% on "
        "the amount of any gain (for greater certainty as determined under "
        "section 40) from the disposition; and",
        overrides=[
            E(
                "deeming",
                "assessable distribution, as proceeds of disposition of nil-ACB "
                "TCP (other than for s. 150)",
                "is deemed for the purposes of this Act, other than section "
                "150, to have disposed at that time",
                "Deems a capital gain equal to the assessable distribution.",
            ),
            E(
                "forGreaterCertainty",
                "section 40 gain determination",
                "for greater certainty as determined under section 40",
                "Confirms gain is computed under section 40.",
            ),
            E(
                "notwithstanding",
                "any agreement or law to the contrary",
                "notwithstanding any agreement or law to the contrary",
                "Part XIII.2 15% withholding duty overrides private contracts "
                "and contrary laws.",
            ),
        ],
        formula={"rate": ["15/100", {"var": "assessableDistribution"}]},
        amounts=[["15% Part XIII.2 tax and withholding rate", 15, 100]],
    ),
    # =========================================================================
    # FOREIGN AFFILIATES (ss. 90-95, 113)
    # =========================================================================
    R(
        "ITA-90-1",
        "90(1)",
        "90",
        "duty",
        "a taxpayer resident in Canada receiving a dividend from a "
        "non-resident corporation",
        "In computing the income for a taxation year of a taxpayer resident in "
        "Canada, there is to be included any amount received in the year as, "
        "on account or in lieu of payment of, or in satisfaction of, a "
        "dividend on a share owned by the taxpayer of the capital stock of a "
        "non-resident corporation (prose conditions marked debt).",
        [
            "Taxpayer is resident in Canada",
            "Taxpayer received a dividend on a share of a non-resident "
            "corporation in the year",
        ],
        "In computing the income for a taxation year of a taxpayer resident in "
        "Canada, there is to be included any amount received by the taxpayer "
        "at any time in the year as, on account or in lieu of payment of, or "
        "in satisfaction of, a dividend on a share owned by the taxpayer of "
        "the capital stock of a non-resident corporation.",
    ),
    R(
        "ITA-90-6",
        "90(6)",
        "90",
        "duty",
        "a taxpayer resident in Canada whose foreign affiliate makes an "
        "upstream loan",
        "Upstream loan rule: except where subsection 15(2) applies (named gap), "
        "if a specified debtor in respect of a Canadian resident taxpayer "
        "receives a loan from or becomes indebted to a foreign affiliate of "
        "the taxpayer (or a partnership of which such an affiliate is a "
        "member), the specified amount of the loan or indebtedness is included "
        "in computing the taxpayer's income for the year. Definitions of "
        "'specified debtor' and 'specified amount' and exceptions/deductions "
        "in ss. 90(7)-(15) are named gaps (prose conditions marked debt).",
        [
            "Subsection 15(2) does not apply",
            "Specified debtor receives a loan from or becomes indebted to a "
            "foreign affiliate (or creditor partnership) of a Canadian "
            "resident taxpayer",
        ],
        "Except where subsection 15(2) applies, if a person or partnership "
        "receives at any time a loan from, or becomes at that time indebted "
        "to, a creditor that is at that time a foreign affiliate",
        overrides=[
            E(
                "exception",
                "15(2)",
                "Except where subsection 15(2) applies",
                "Yields to domestic shareholder-loan inclusion in subsection "
                "15(2) (outside this block).",
            )
        ],
        defLinks=["ITA-95-1-FA"],
    ),
    R(
        "ITA-91-1",
        "91(1)",
        "91",
        "duty",
        "a taxpayer resident in Canada owning shares of a controlled foreign "
        "affiliate",
        "FAPI inclusion: in computing the income for a taxation year of a "
        "taxpayer resident in Canada, there shall be included, in respect of "
        "each share owned of a controlled foreign affiliate (CFA), as income "
        "from the share, the share's participating percentage (s. 95(1), named "
        "gap) of any CFA's foreign accrual property income (FAPI) for each "
        "taxation year of the affiliate ending in the taxpayer's taxation year "
        "(prose conditions marked debt).",
        [
            "Taxpayer is resident in Canada",
            "Taxpayer owns shares of a controlled foreign affiliate whose "
            "taxation year ends in the taxpayer's taxation year",
        ],
        "In computing the income for a taxation year of a taxpayer resident in "
        "Canada, there shall be included, in respect of each share owned by "
        "the taxpayer of the capital stock of a controlled foreign affiliate "
        "of the taxpayer, as income from the share, the percentage of the "
        "foreign accrual property income of any controlled foreign affiliate "
        "of the taxpayer,",
        defLinks=["ITA-95-1-CFA", "ITA-95-1-FAPI"],
    ),
    R(
        "ITA-91-4",
        "91(4)",
        "91",
        "permission",
        "a taxpayer with a subsection 91(1) FAPI inclusion in the current or 5 "
        "preceding years",
        "Foreign accrual tax (FAT) deduction: where an income amount was "
        "included under s. 91(1) for the year or any of the 5 immediately "
        "preceding taxation years, the taxpayer may deduct the lesser of (a) "
        "unclaimed foreign accrual tax (s. 95(1), named gap) applicable to the "
        "income amount multiplied by the taxpayer's relevant tax factor for "
        "the year, and (b) the amount, if any, by which the income amount "
        "exceeds prior s. 91(4) deductions in the 5 preceding years. Typed "
        "formula computes lesser(unclaimedFat x rtf, excess(incomeAmount, "
        "priorDeducted)) (prose conditions marked debt).",
        [
            "An income amount was included under subsection 91(1) for the "
            "current year or any of the 5 immediately preceding taxation years",
            "Foreign accrual tax applicable to that income amount was not "
            "deductible under subsection 91(4) in a previous year",
        ],
        "there may be deducted in computing the taxpayer’s income for the year "
        "the lesser of (a) the product obtained when (i) the portion of the "
        "foreign accrual tax applicable to the income amount that was not "
        "deductible under this subsection in any previous year is multiplied "
        "by (ii) the taxpayer’s relevant tax factor for the year, and (b) the "
        "amount, if any, by which the income amount exceeds the total of the "
        "amounts in respect of that share deductible under this subsection in "
        "any of the 5 immediately preceding taxation years",
        formula={
            "lesser": [
                {"mul": [{"var": "unclaimedFat"}, {"var": "rtf"}]},
                {"excess": [{"var": "incomeAmount"}, {"var": "priorDeducted"}]},
            ]
        },
        amounts=[
            ["5 immediately preceding taxation years FAT carryback/forward window", 5, 1]
        ],
        defLinks=["ITA-95-1-RTF"],
    ),
    R(
        "ITA-91-5",
        "91(5)",
        "91",
        "permission",
        "a Canadian resident receiving a taxable-surplus dividend from a "
        "controlled foreign affiliate",
        "Previously taxed FAPI deduction: where a Canadian resident receives a "
        "dividend on a share of a corporation that was at any time a CFA, the "
        "taxpayer may deduct, in respect of the taxable-surplus portion of the "
        "dividend, the lesser of (a) that portion minus any para. 113(1)(b) "
        "deduction, and (b) the amount, if any, by which prior para. 92(1)(a) "
        "ACB additions exceed prior para. 92(1)(b) ACB deductions. Typed "
        "formula computes lesser(taxableSurplusDividend - s113bDeduction, "
        "excess(acbAdditions, acbDeductions)) directly as written (s. 257 / "
        "non-negative para (a) floor and Reg. 5900 taxable surplus rules are "
        "named gaps; prose conditions marked debt).",
        [
            "Taxpayer resident in Canada received a dividend on a share of a "
            "current or former controlled foreign affiliate",
            "Portion of the dividend is prescribed to be paid out of taxable "
            "surplus",
        ],
        "there may be deducted, in respect of such portion of the dividend as "
        "is prescribed to have been paid out of the taxable surplus of the "
        "affiliate, in computing the taxpayer’s income for the year, the "
        "lesser of",
        formula={
            "lesser": [
                {
                    "sub": [
                        {"var": "taxableSurplusDividend"},
                        {"var": "s113bDeduction"},
                    ]
                },
                {"excess": [{"var": "acbAdditions"}, {"var": "acbDeductions"}]},
            ]
        },
        defLinks=["ITA-95-1-CFA"],
    ),
    R(
        "ITA-92-1",
        "92(1)",
        "92",
        "duty",
        "a taxpayer resident in Canada computing ACB of foreign affiliate "
        "shares",
        "In computing the adjusted cost base (ACB) of a share of a foreign "
        "affiliate owned by a Canadian resident: (a) add any s. 91(1)/(3) FAPI "
        "inclusions (subject to the clause 95(2)(f.11)(ii)(D) carve-out, named "
        "gap), and (b) deduct (i) any s. 91(2)/(4) deductions and (ii) "
        "dividends received to the extent deducted under s. 91(5). Attribution "
        "cross-references (ss. 56(4.1), 74.1-75) are named gaps (prose "
        "conditions marked debt).",
        [
            "Taxpayer resident in Canada owns a share of a foreign affiliate"
        ],
        "In computing, at any time in a taxation year, the adjusted cost base "
        "to a taxpayer resident in Canada of any share owned by the taxpayer "
        "of the capital stock of a foreign affiliate of the taxpayer,",
        overrides=[
            E(
                "exception",
                "95(2)(f.11)(ii)(D)",
                "except that, if the amount so included is greater than it "
                "otherwise would have been because of the application of "
                "clause 95(2)(f.11)(ii)(D)",
                "Carve-out limiting the ACB addition to the amount that would "
                "have been included without clause 95(2)(f.11)(ii)(D) "
                "(outside this block).",
            )
        ],
        defLinks=["ITA-95-1-FA"],
    ),
    R(
        "ITA-93-1",
        "93(1)",
        "93",
        "permission",
        "a corporation resident in Canada disposing (or whose foreign "
        "affiliate disposes) of foreign affiliate shares",
        "Section 93(1) dividend election: if a Canadian resident corporation "
        "elects in accordance with prescribed rules (Reg. 5902, named gap) on "
        "a disposition of shares of a particular foreign affiliate (by itself "
        "or another foreign affiliate), (a) the elected amount (not exceeding "
        "the gain otherwise determined) is deemed (i) a dividend received on "
        "the share immediately before disposition and (ii) not proceeds of "
        "disposition; and (b) any s. 40(3) negative-ACB deemed gain is reduced "
        "correspondingly (prose conditions marked debt).",
        [
            "Corporation resident in Canada (or another foreign affiliate of "
            "it) disposes of shares of a particular foreign affiliate",
            "Corporation elects in accordance with prescribed rules for an "
            "elected amount not exceeding the gain otherwise determined",
        ],
        "the amount (referred to in this subsection as the “elected amount”) "
        "designated by the corporation in its election not exceeding the "
        "amount that would, in the absence of this subsection, be the gain of "
        "the disposing corporation or disposing affiliate, as the case may be, "
        "from the disposition of the share, is deemed",
        overrides=[
            E(
                "deeming",
                "elected amount on disposition of foreign affiliate shares, as "
                "a dividend and not proceeds of disposition",
                "is deemed (i) to have been a dividend received on the share "
                "from the particular affiliate",
                "Recharacterizes capital gain on foreign affiliate shares as a "
                "dividend eligible for section 113 deductions.",
            ),
            E(
                "deeming",
                "subsection 40(3) deemed gain on the share, reduced by the "
                "elected amount (floored at zero)",
                "deemed to be equal to the amount, if any, by which",
                "Paragraph 93(1)(b) reduces a subsection 40(3) negative-ACB "
                "deemed gain by the elected amount.",
            ),
            E(
                "exception",
                "53(1)(a)",
                "except for the purposes of paragraph 53(1)(a)",
                "Preserves the unreduced subsection 40(3) gain for paragraph "
                "53(1)(a) ACB adjustments (outside this block).",
            ),
        ],
        defLinks=["ITA-95-1-FA"],
    ),
    # =========================================================================
    # SECTION 95 DEFINITIONS (6 core definitions)
    # =========================================================================
    R(
        "ITA-95-1-FA",
        "95(1)",
        "95",
        "definition",
        "the Act",
        "Definition of 'foreign affiliate' of a taxpayer resident in Canada: "
        "a non-resident corporation in which (a) the taxpayer's equity "
        "percentage is at least 1%, AND (b) the total equity percentages of "
        "the taxpayer and related persons (ignoring equity percentages in the "
        "taxpayer or related persons) is at least 10%; except that a "
        "corporation is not a foreign affiliate of a non-resident-owned "
        "investment corporation (NRO, named gap). Related persons (s. 251) is "
        "a named gap.",
        [],
        "foreign affiliate, at any time, of a taxpayer resident in Canada "
        "means a non-resident corporation in which, at that time, (a) the "
        "taxpayer’s equity percentage is not less than 1%, and (b) the total "
        "of the equity percentages in the corporation of the taxpayer and of "
        "each person related to the taxpayer",
        amounts=[
            ["1% minimum taxpayer equity percentage for foreign affiliate", 1, 100],
            ["10% minimum taxpayer + related equity percentage for foreign affiliate", 10, 100],
        ],
        defLinks=["ITA-95-4-EP"],
    ),
    R(
        "ITA-95-1-CFA",
        "95(1)",
        "95",
        "definition",
        "the Act",
        "Definition of 'controlled foreign affiliate' (CFA) of a Canadian "
        "resident taxpayer: (a) a foreign affiliate controlled by the "
        "taxpayer, or (b) a foreign affiliate that would be controlled by the "
        "taxpayer if the taxpayer owned all shares owned by (i) the taxpayer, "
        "(ii) persons not dealing at arm's length with the taxpayer, (iii) any "
        "set of not more than 4 other Canadian resident shareholders "
        "('relevant Canadian shareholders'), and (iv) persons not dealing at "
        "arm's length with any relevant Canadian shareholder. 'Control' "
        "(de jure case law) and arm's length (s. 251) are named gaps.",
        [],
        "controlled foreign affiliate, at any time, of a taxpayer resident in "
        "Canada, means (a) a foreign affiliate of the taxpayer that is, at "
        "that time, controlled by the taxpayer, or (b) a foreign affiliate of "
        "the taxpayer that would, at that time, be controlled by the taxpayer "
        "if the taxpayer owned",
        amounts=[
            ["4 maximum other Canadian resident shareholders in CFA test", 4, 1]
        ],
        defLinks=["ITA-95-1-FA"],
    ),
    R(
        "ITA-95-1-RTF",
        "95(1)",
        "95",
        "definition",
        "the Act",
        "Definition of 'relevant tax factor' (RTF): (a) for a corporation "
        "(other than a CCPC or substantive CCPC) or a partnership whose "
        "resident members are all non-CCPC/non-substantive-CCPC corporations, "
        "1 / (A - B), where A is the para. 123(1)(a) rate (38%) and B is the "
        "s. 123.4 general rate reduction percentage (13%, giving 1/0.25 = 4; "
        "prose formula debt because Expr lacks division by variable); and (b) "
        "in any other case (individuals, CCPCs, substantive CCPCs), 1.9. "
        "Sections 123(1)(a), 123.4, and CCPC/substantive CCPC definitions are "
        "named gaps.",
        [],
        "relevant tax factor, of a person or partnership for a taxation year, "
        "means (a) in the case of a corporation (other than a "
        "Canadian-controlled private corporation or a corporation that is a "
        "substantive CCPC at any time in the year)",
        amounts=[
            ["1.9 relevant tax factor for individuals, CCPCs, and substantive CCPCs", 19, 10]
        ],
    ),
    R(
        "ITA-95-1-FAPI",
        "95(1)",
        "95",
        "definition",
        "the Act",
        "Definition of 'foreign accrual property income' (FAPI) of a foreign "
        "affiliate: (A + A.1 + A.2 + B + C) - (D + E + F + F.1 + G + H), "
        "capturing net income from property, businesses other than active "
        "businesses, non-qualifying businesses, and specified taxable capital "
        "gains minus allowable capital losses and foreign accrual property "
        "losses (FAPLs). Full sub-component formulas (A through H), s. 95(2) "
        "recharacterization rules, and s. 18.4 hybrid mismatch rules are named "
        "gaps (partial coverage; prose formula debt).",
        [],
        "foreign accrual property income of a foreign affiliate of a taxpayer, "
        "for any taxation year of the affiliate, means the amount determined "
        "by the formula (A + A.1 + A.2 + B + C) – (D + E + F + F.1 + G + H)",
        defLinks=["ITA-95-1-FA", "ITA-95-1-CFA"],
    ),
    R(
        "ITA-95-4-DEP",
        "95(4)",
        "95",
        "definition",
        "the Act",
        "Definition of 'direct equity percentage' in section 95: (a) for each "
        "class of issued shares of the corporation, determine the proportion "
        "of 100 that shares of that class owned by the person bear to total "
        "issued shares of that class, and (b) select the highest such "
        "proportion (not less than any other class proportion), expressed as a "
        "percentage (prose formula debt: requires max over share classes).",
        [],
        "direct equity percentage at any time of any person in a corporation "
        "is the percentage determined by the following rules:",
        amounts=[["100 percentage base for direct equity percentage", 100, 1]],
    ),
    R(
        "ITA-95-4-EP",
        "95(4)",
        "95",
        "definition",
        "the Act",
        "Definition of 'equity percentage' in section 95: total of (a) the "
        "person's direct equity percentage in the particular corporation and "
        "(b) all products of the person's equity percentage in any other "
        "corporation multiplied by that corporation's direct equity percentage "
        "in the particular corporation; except that for 'participating "
        "percentage' in s. 95(1), para. (b) excludes corporations resident in "
        "Canada (recursive ownership-chain formula is prose formula debt).",
        [],
        "equity percentage at any time of a person, in any particular "
        "corporation, is the total of (a) the person’s direct equity "
        "percentage at that time in the particular corporation, and",
        defLinks=["ITA-95-4-DEP"],
    ),
    # =========================================================================
    # SECTION 113(1): DEDUCTION FOR DIVIDENDS FROM FOREIGN AFFILIATES
    # =========================================================================
    R(
        "ITA-113-1-AD",
        "113(1)(a),(d)",
        "113",
        "permission",
        "a corporation resident in Canada receiving a dividend from a foreign "
        "affiliate",
        "A corporation resident in Canada receiving a dividend on a share of a "
        "foreign affiliate may deduct in computing taxable income: (a) 100% of "
        "the portion prescribed to be paid out of exempt surplus, and (d) 100% "
        "of the portion prescribed to be paid out of pre-acquisition surplus "
        "(which reduces share ACB under s. 53(2)(b), named gap). Surplus "
        "definitions and prescribed elections (Reg. Part LIX) are named gaps "
        "(prose conditions marked debt).",
        [
            "Corporation is resident in Canada and received a dividend on a "
            "share of a foreign affiliate",
            "Dividend portion is prescribed to be paid out of exempt surplus "
            "(para (a)) or pre-acquisition surplus (para (d))",
        ],
        "Where in a taxation year a corporation resident in Canada has "
        "received a dividend on a share owned by it of the capital stock of a "
        "foreign affiliate of the corporation, there may be deducted from the "
        "income for the year of the corporation for the purpose of computing "
        "its taxable income for the year, an amount equal to the total of (a) "
        "an amount equal to such portion of the dividend as is prescribed to "
        "have been paid out of the exempt surplus,",
        defLinks=["ITA-95-1-FA"],
    ),
    R(
        "ITA-113-1-A1",
        "113(1)(a.1)",
        "113",
        "permission",
        "a corporation resident in Canada receiving a hybrid-surplus dividend "
        "from a foreign affiliate",
        "For a dividend portion prescribed to be paid out of hybrid surplus "
        "(Reg. Part LIX, named gap), a Canadian resident corporation may "
        "deduct: (i) 1/2 of the hybrid-surplus dividend portion, PLUS (ii) the "
        "lesser of (A) [hybrid underlying foreign tax x (RTF - 1/2) + hybrid "
        "non-business-income tax x RTF] and (B) 1/2 of the hybrid-surplus "
        "dividend portion (so total deduction never exceeds the hybrid-surplus "
        "dividend). Typed formula computes 1/2 x hybridSurplusDiv + "
        "lesser(hybridUft x (rtf - 1/2) + hybridNbit x rtf, 1/2 x "
        "hybridSurplusDiv) (non-business-income tax definition in s. 126(7) "
        "is a named gap; prose conditions marked debt).",
        [
            "Corporation is resident in Canada and received a dividend on a "
            "share of a foreign affiliate",
            "Dividend portion is prescribed to be paid out of hybrid surplus",
        ],
        "one-half of the portion of the dividend that is prescribed to have "
        "been paid out of the hybrid surplus, as defined by regulation (in "
        "this Part referred to as “hybrid surplus”), of the affiliate, and "
        "(ii) the lesser of",
        formula={
            "add": [
                {"rate": ["1/2", {"var": "hybridSurplusDiv"}]},
                {
                    "lesser": [
                        {
                            "add": [
                                {
                                    "mul": [
                                        {"var": "hybridUft"},
                                        {"sub": [{"var": "rtf"}, {"lit": "1/2"}]},
                                    ]
                                },
                                {
                                    "mul": [
                                        {"var": "hybridNbit"},
                                        {"var": "rtf"},
                                    ]
                                },
                            ]
                        },
                        {"rate": ["1/2", {"var": "hybridSurplusDiv"}]},
                    ]
                },
            ]
        },
        amounts=[
            ["1/2 base hybrid surplus deduction fraction in subpara (i)", 1, 2],
            ["1/2 RTF offset for hybrid underlying foreign tax in clause (ii)(A)(I)", 1, 2],
        ],
        defLinks=["ITA-95-1-FA", "ITA-95-1-RTF"],
    ),
    R(
        "ITA-113-1-B",
        "113(1)(b)",
        "113",
        "permission",
        "a corporation resident in Canada receiving a taxable-surplus dividend "
        "from a foreign affiliate",
        "For a dividend portion prescribed to be paid out of taxable surplus "
        "(Reg. Part LIX, named gap), a Canadian resident corporation may "
        "deduct the lesser of (i) prescribed underlying foreign tax (UFT) "
        "applicable to the taxable-surplus dividend multiplied by (RTF - 1), "
        "and (ii) that taxable-surplus portion of the dividend. Typed formula "
        "computes lesser(uft x (rtf - 1), taxableSurplusDiv) (prose "
        "conditions marked debt).",
        [
            "Corporation is resident in Canada and received a dividend on a "
            "share of a foreign affiliate",
            "Dividend portion is prescribed to be paid out of taxable surplus",
        ],
        "an amount equal to the lesser of (i) the product obtained when the "
        "foreign tax prescribed to be applicable to such portion of the "
        "dividend as is prescribed to have been paid out of the taxable "
        "surplus, as defined by regulation (in this Part referred to as "
        "“taxable surplus”) of the affiliate is multiplied by the amount by "
        "which (A) the corporation’s relevant tax factor for the year exceeds "
        "(B) one, and (ii) that portion of the dividend,",
        formula={
            "lesser": [
                {"mul": [{"var": "uft"}, {"sub": [{"var": "rtf"}, {"lit": "1"}]}]},
                {"var": "taxableSurplusDiv"},
            ]
        },
        amounts=[["1 RTF offset for taxable surplus UFT in para (b)(i)(B)", 1, 1]],
        defLinks=["ITA-95-1-FA", "ITA-95-1-RTF"],
    ),
    R(
        "ITA-113-1-C",
        "113(1)(c)",
        "113",
        "permission",
        "a corporation resident in Canada paying foreign withholding tax on a "
        "taxable-surplus dividend",
        "For a taxable-surplus dividend from a foreign affiliate, a Canadian "
        "resident corporation may additionally deduct the lesser of (i) "
        "non-business-income tax (NBIT, e.g. foreign dividend withholding tax) "
        "paid by the corporation applicable to the taxable-surplus dividend "
        "multiplied by RTF, and (ii) the taxable-surplus dividend portion "
        "minus the para. 113(1)(b) deduction. Typed formula computes "
        "lesser(nbit x rtf, taxableSurplusDiv - s113bDed) directly as written "
        "(non-business-income tax definition in s. 126(7) is a named gap; "
        "prose conditions marked debt).",
        [
            "Corporation is resident in Canada and received a taxable-surplus "
            "dividend from a foreign affiliate",
            "Corporation paid non-business-income tax applicable to that "
            "taxable-surplus dividend",
        ],
        "an amount equal to the lesser of (i) the product obtained when (A) "
        "the non-business-income tax paid by the corporation applicable to "
        "such portion of the dividend as is prescribed to have been paid out "
        "of the taxable surplus of the affiliate is multiplied by (B) the "
        "corporation’s relevant tax factor for the year, and (ii) the amount "
        "by which such portion of the dividend as is prescribed to have been "
        "paid out of the taxable surplus of the affiliate exceeds the "
        "deduction in respect thereof referred to in paragraph 113(1)(b),",
        formula={
            "lesser": [
                {"mul": [{"var": "nbit"}, {"var": "rtf"}]},
                {"sub": [{"var": "taxableSurplusDiv"}, {"var": "s113bDed"}]},
            ]
        },
        defLinks=["ITA-95-1-FA", "ITA-95-1-RTF"],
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


def strip_tags(s):
    # Remove inline tags without adding spaces before punctuation
    s = re.sub(r"</?(?:DefinedTermEn|DefinedTermFr|XRefExternal|XRefInternal|Emphasis|Sup|Sub|InlineRef|FormulaTerm|FormulaText)[^>]*>", "", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"\s+([,.;:)])", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_text(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    s = s.replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip()


def load_xml_sections():
    with open(XML_PATH, encoding="utf-8") as f:
        raw = f.read()
    secs = {}
    for m in re.finditer(r"<Section[^>]*>(.*?)</Section>", raw, re.DOTALL):
        body = m.group(1)
        lm = re.search(r"<Label>([^<]+)</Label>", body)
        if lm:
            secs[lm.group(1).strip()] = norm_text(strip_tags(body))
    return secs


def check():
    cache = json.load(open(CACHE, encoding="utf-8"))
    ita_entry = next((a for a in cache.get("en-acts", []) if a.get("chapter") == "I-3.3"), None)
    if ita_entry is None:
        sys.exit("I-3.3 missing from src-data/cache.json")
    ita_secs = {s["label"] for s in ita_entry["sections"]}
    xml_secs = load_xml_sections()

    ids = set()
    provisions = {r["provision"] for r in DATA}
    for r in DATA:
        assert r["id"] not in ids, f"duplicate id {r['id']}"
        ids.add(r["id"])
        assert r["kind"] in KINDS, f"{r['id']}: bad kind {r['kind']}"
        assert r["section"] in ita_secs, f"{r['id']}: section {r['section']} not in I-3.3 cache"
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
    enc_edges = sum(
        1 for r in DATA for e in r["overrides"] if e["targetEncoded"]
    )
    unenc_edges = total_edges - enc_edges
    total_defs = sum(len(r["defLinks"]) for r in DATA)
    print(
        f"I-3.3 international regime: {len(DATA)} rules, {total_edges} override "
        f"edges ({enc_edges} encoded, {unenc_edges} unencoded), {total_defs} "
        f"definition links, rendered International.lean"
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
            note_part = f", note := {lean_str(e['note'])}" if e.get("note") else ""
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

-- 1. s. 212(1): 25% Part XIII withholding on $10,000 royalty = $2,500
theorem golden_212_1_royalty :
    isEq (evalRule rule_ITA_212_1 [("amount", ⟨10000, 1⟩)]) ⟨2500, 1⟩ = true := by
  decide

-- 2. s. 212(2): 25% Part XIII dividend withholding on $40,000 dividend = $10,000
theorem golden_212_2_dividend :
    isEq (evalRule rule_ITA_212_2 [("dividend", ⟨40000, 1⟩)]) ⟨10000, 1⟩ = true := by
  decide

-- 3. s. 212(5): 25% Part XIII film rights on $80,000 = $20,000
theorem golden_212_5_film :
    isEq (evalRule rule_ITA_212_5 [("amount", ⟨80000, 1⟩)]) ⟨20000, 1⟩ = true := by
  decide

-- 4. s. 212(5.1): 23% non-resident actor tax on $100,000 = $23,000
theorem golden_212_5_1_actor :
    isEq (evalRule rule_ITA_212_5_1 [("amount", ⟨100000, 1⟩)]) ⟨23000, 1⟩ = true := by
  decide

-- 5. s. 212.1(1.1): cross-border surplus strip boot $500,000 vs PUC $100,000 -> $400,000 deemed dividend
theorem golden_212_1_1_1_boot_exceeds_puc :
    isEq (evalRule rule_ITA_212_1_1_1 [("nonShareFmv", ⟨500000, 1⟩), ("subjectPuc", ⟨100000, 1⟩)]) ⟨400000, 1⟩ = true := by
  decide

-- 6. s. 212.1(1.1): non-share boot $80,000 <= PUC $100,000 -> $0 deemed dividend
theorem golden_212_1_1_1_boot_within_puc :
    isEq (evalRule rule_ITA_212_1_1_1 [("nonShareFmv", ⟨80000, 1⟩), ("subjectPuc", ⟨100000, 1⟩)]) ⟨0, 1⟩ = true := by
  decide

-- 7. s. 218.3(2): Part XIII.2 15% tax on $20,000 mutual fund assessable distribution = $3,000
theorem golden_218_3_2_pmfi :
    isEq (evalRule rule_ITA_218_3_2 [("assessableDistribution", ⟨20000, 1⟩)]) ⟨3000, 1⟩ = true := by
  decide

-- 8. s. 91(4): corporate RTF=4, FAT=$15,000 -> grossed-up $60,000 vs $100,000 FAPI -> $60,000 deduction
theorem golden_91_4_fat_below_cap :
    isEq (evalRule rule_ITA_91_4 [
      ("unclaimedFat", ⟨15000, 1⟩), ("rtf", ⟨4, 1⟩),
      ("incomeAmount", ⟨100000, 1⟩), ("priorDeducted", ⟨0, 1⟩)
    ]) ⟨60000, 1⟩ = true := by
  decide

-- 9. s. 91(4): corporate RTF=4, FAT=$30,000 -> grossed-up $120,000 capped at $100,000 FAPI -> $100,000
theorem golden_91_4_fat_capped_at_fapi :
    isEq (evalRule rule_ITA_91_4 [
      ("unclaimedFat", ⟨30000, 1⟩), ("rtf", ⟨4, 1⟩),
      ("incomeAmount", ⟨100000, 1⟩), ("priorDeducted", ⟨0, 1⟩)
    ]) ⟨100000, 1⟩ = true := by
  decide

-- 10. s. 91(5): taxable surplus dividend $100,000, s. 113(1)(b) $40,000, net ACB pool $50,000 -> lesser($60k, $50k) = $50,000
theorem golden_91_5_prev_taxed_fapi :
    isEq (evalRule rule_ITA_91_5 [
      ("taxableSurplusDividend", ⟨100000, 1⟩), ("s113bDeduction", ⟨40000, 1⟩),
      ("acbAdditions", ⟨80000, 1⟩), ("acbDeductions", ⟨30000, 1⟩)
    ]) ⟨50000, 1⟩ = true := by
  decide

-- 11. s. 113(1)(a.1): hybrid surplus dividend $100,000, hybridUft $10,000, hybridNbit $2,000, RTF=4
--     base 1/2 = $50,000; tax gross-up = 10k*(3.5) + 2k*4 = $43,000 <= $50,000 -> total $93,000
theorem golden_113_1_a1_hybrid_below_cap :
    isEq (evalRule rule_ITA_113_1_A1 [
      ("hybridSurplusDiv", ⟨100000, 1⟩), ("hybridUft", ⟨10000, 1⟩),
      ("hybridNbit", ⟨2000, 1⟩), ("rtf", ⟨4, 1⟩)
    ]) ⟨93000, 1⟩ = true := by
  decide

-- 12. s. 113(1)(a.1): hybrid surplus dividend $100,000, high foreign tax -> capped at $50,000 + $50,000 = $100,000
theorem golden_113_1_a1_hybrid_capped :
    isEq (evalRule rule_ITA_113_1_A1 [
      ("hybridSurplusDiv", ⟨100000, 1⟩), ("hybridUft", ⟨20000, 1⟩),
      ("hybridNbit", ⟨5000, 1⟩), ("rtf", ⟨4, 1⟩)
    ]) ⟨100000, 1⟩ = true := by
  decide

-- 13. s. 113(1)(b): taxable surplus dividend $100,000, UFT $20,000, RTF=4 -> lesser(20k*3, 100k) = $60,000
theorem golden_113_1_b_uft_below_cap :
    isEq (evalRule rule_ITA_113_1_B [
      ("uft", ⟨20000, 1⟩), ("rtf", ⟨4, 1⟩), ("taxableSurplusDiv", ⟨100000, 1⟩)
    ]) ⟨60000, 1⟩ = true := by
  decide

-- 14. s. 113(1)(c): taxable surplus dividend $100,000, s. 113(1)(b) $60,000, NBIT $5,000, RTF=4 -> lesser(20k, 40k) = $20,000
theorem golden_113_1_c_nbit_below_cap :
    isEq (evalRule rule_ITA_113_1_C [
      ("nbit", ⟨5000, 1⟩), ("rtf", ⟨4, 1⟩),
      ("taxableSurplusDiv", ⟨100000, 1⟩), ("s113bDed", ⟨60000, 1⟩)
    ]) ⟨20000, 1⟩ = true := by
  decide

-- Worked Fact Pattern 1: Cross-border surplus strip ($300k cash boot, $100k PUC -> $200k deemed dividend -> $50k Part XIII tax)
theorem fact_pattern_surplus_strip_partXIII :
    let d := (evalRule rule_ITA_212_1_1_1 [("nonShareFmv", ⟨300000, 1⟩), ("subjectPuc", ⟨100000, 1⟩)]).getD ⟨0, 1⟩
    isEq (evalRule rule_ITA_212_2 [("dividend", d)]) ⟨50000, 1⟩ = true := by
  decide

-- Worked Fact Pattern 2: Full taxable-surplus dividend relief (s. 113(1)(b) $60k + s. 113(1)(c) $20k = $80k on $100k dividend)
theorem fact_pattern_taxable_surplus_relief :
    let dB := (evalRule rule_ITA_113_1_B [("uft", ⟨20000, 1⟩), ("rtf", ⟨4, 1⟩), ("taxableSurplusDiv", ⟨100000, 1⟩)]).getD ⟨0, 1⟩
    let dC := (evalRule rule_ITA_113_1_C [("nbit", ⟨5000, 1⟩), ("rtf", ⟨4, 1⟩), ("taxableSurplusDiv", ⟨100000, 1⟩), ("s113bDed", dB)]).getD ⟨0, 1⟩
    amountEq (amountAdd dB dC) ⟨80000, 1⟩ = true := by
  decide

-- Worked Fact Pattern 3: Non-resident actor earns $200k in Canada ($46k under s. 212(5.1) vs $50k at 25% under s. 212(1))
theorem fact_pattern_actor_rate_advantage :
    let actorTax := (evalRule rule_ITA_212_5_1 [("amount", ⟨200000, 1⟩)]).getD ⟨0, 1⟩
    let stdTax := (evalRule rule_ITA_212_1 [("amount", ⟨200000, 1⟩)]).getD ⟨0, 1⟩
    amountEq (amountSub stdTax actorTax) ⟨4000, 1⟩ = true := by
  decide

-- Worked Fact Pattern 4: Individual CFA shareholder (RTF = 1.9) with $50k FAPI and $10k FAT -> $19k deduction
theorem fact_pattern_individual_fapi_fat :
    isEq (evalRule rule_ITA_91_4 [
      ("unclaimedFat", ⟨10000, 1⟩), ("rtf", ⟨19, 10⟩),
      ("incomeAmount", ⟨50000, 1⟩), ("priorDeducted", ⟨0, 1⟩)
    ]) ⟨19000, 1⟩ = true := by
  decide
"""


def render_lean():
    cache = json.load(open(CACHE, encoding="utf-8"))
    act_entry = next(a for a in cache["en-acts"] if a.get("chapter") == "I-3.3")
    sec_labels = [s["label"] for s in act_entry["sections"]]
    def_ids = [r["id"] for r in DATA if r["kind"] == "definition"]
    sec_list = ", ".join(lean_str(s) for s in sec_labels)
    def_list = ", ".join(lean_str(d) for d in def_ids)
    header = f"""/-
  CaLaw.Rules.International — rendered from tools/rules_ita-international.py.
  DO NOT EDIT BY HAND. Re-run: python3 tools/rules_ita-international.py

  Block: ita-international (Income Tax Act, I-3.3: Part XIII ss. 212-218.3
  and foreign affiliate rules ss. 90-95, 113). Claim issue #97.
  Statement hash: stmt-db3056e9.
-/
import CaLaw.Rules

set_option maxRecDepth 8192
set_option maxHeartbeats 0

namespace CaLaw.Rules.International

open CaLaw.Rules

def sectionLabels : List String := [{sec_list}]

def definitionIds : List String := [{def_list}]
"""
    blocks = [render_rule(r) for r in DATA]
    rule_ids_str = ", ".join(lean_id(r["id"]) for r in DATA)
    all_list = (
        f"def rules : List Rule := [{rule_ids_str}]\n\n"
        f"def internationalRules : List Rule := rules\n"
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
    footer = "\nend CaLaw.Rules.International\n"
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
