#!/usr/bin/env python3
"""Rules layer block: Anti-avoidance, including the general anti-avoidance rule
(Income Tax Act, I-3.3: Part XVI ss. 245 and 246 in full; s. 248(10) series of
transactions; and core Part I specific anti-avoidance rules ss. 56(4.1)-(4.3),
67, 68, 69(1)/(1.1)/(1.2)/(4)/(5)/(11)-(14), 74.1-74.5, and 103).

Block id: ita-anti-avoidance (docs/rules-blocks.json). Claim issue #64.
Statement hash: stmt-320fd34e.

Depends on: pilot-ita (which encoded the s. 245(1)-(4) core). This block
extends that core to all of s. 245 (using the stage 1 applicationGate kind for
s. 245(4) and correcting the pilot's tax benefit narrowing), completes Part XVI
with s. 246, includes s. 248(10) in the definition closure, and encodes the
core Part I specific anti-avoidance rules not already encoded in
ita-income-basics (which already encoded ss. 56(2) and 56(4)).

Named gaps (definitions, related regimes, and case-law judgment calls not
encoded here):
- Already encoded elsewhere: ss. 56(2) and 56(4) (ita-income-basics); s. 163(2)
  (pilot-ita).
- Separate large anti-avoidance regimes out of scope for this slice: s. 55(2)
  (dividend/capital gains stripping), s. 84.1 (non-arm's length surplus
  stripping), s. 120.4 (Tax on Split Income / specified individual / split
  income), s. 75(2) (reversionary trusts), Part XVI.1 s. 247 (transfer pricing).
- External definitions in the Act/Regulations: s. 248(1) (taxpayer, person,
  property, taxation year, tax treaty, prescribed, small business corporation,
  specified shareholder, cost amount, filing-due date, listed personal property,
  Canadian/foreign resource property, TFSA, FHSA); s. 251 (arm's length,
  related persons); s. 251.1 (affiliated persons); s. 257 (negative amounts
  from formulas deemed nil); ss. 237.3-237.4 (reportable/notifiable transaction
  disclosure); ss. 152(1.11) and 152(4)-(5) (GAAR determinations and
  reassessment periods); ss. 13(21.2), 18(15), 40(3.4)/(3.6), 52(1)-(2),
  56.4(1), 70(3), 73(1), 82(1), 84, 85(3), 90(1), 98(3), 104(6)/(12)/(21),
  110.6-110.62, 122.61(1), 128.1(4)(b), 146(1), 207.01(1); Canada Pension Plan
  s. 65.1; Universal Child Care Benefit Act s. 4.
- Case-law judgment calls (recorded as gaps in statements, never as satisfied
  rules): "reasonable in the circumstances", "misuse or abuse" (s. 245(4)),
  "one of the main purposes" / "principal reason", "significantly lacking in
  economic substance" (s. 245(4.1)-(4.2)), "fair market value", "bona fide".

Run: python3 tools/rules_ita-anti-avoidance.py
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
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "AntiAvoidance.lean")
JSON_OUT = os.path.join(ROOT, "results", "ita-anti-avoidance-rules.json")


def E(kind, target, words, note=""):
    return {"kind": kind, "target": target, "targetEncoded": False,
            "words": words, "note": note}


def R(id, provision, section, kind, actor, statement, conditions, quote,
      overrides=(), formula=None, amounts=(), defLinks=()):
    return {"id": id, "provision": provision, "section": section,
            "kind": kind, "actor": actor, "statement": statement,
            "conditions": list(conditions), "overrides": list(overrides),
            "quote": quote, "formula": formula,
            "amounts": [list(a) for a in amounts],
            "defLinks": list(defLinks)}


DATA = [
    # =========================================================================
    # PART XVI — TAX AVOIDANCE: SECTION 245 (GAAR IN FULL)
    # =========================================================================
    R("ITA-245-0-1", "245(0.1)", "245", "definition", "the Act",
      "Preamble stating the purpose of the general anti-avoidance rule in "
      "section 245: it applies to deny the tax benefit of avoidance "
      "transactions that result directly or indirectly in a misuse of "
      "provisions of the Act (or the enactments listed in subparagraphs "
      "245(4)(a)(ii) to (v)) or an abuse having regard to those provisions "
      "read as a whole, while not preventing taxpayers from obtaining tax "
      "benefits contemplated by Parliament, and strikes a balance between "
      "the Government of Canada's responsibility to protect the tax base and "
      "the fairness of the tax system and taxpayers' need for certainty in "
      "planning their affairs. Carried as a definition of statutory purpose "
      "per docs/rule-shape.md.",
      [],
      "This section of the Act contains the general anti-avoidance rule, which",
      defLinks=["ITA-245-1-TB", "ITA-245-1-TR", "ITA-245-3"]),

    R("ITA-245-1-TB", "245(1)", "245", "definition", "the Act",
      "In section 245, 'tax benefit' means (a) a reduction, avoidance or "
      "deferral of tax or other amount payable under the Act (including by "
      "reason of a tax treaty), (b) an increase in a refund of tax or other "
      "amount under the Act (including as a result of a tax treaty), or (c) a "
      "reduction, increase or preservation of an amount that could at a "
      "subsequent time be relevant for computing an amount in paragraph (a) "
      "or (b) and result in any of the effects described in paragraph (a) or "
      "(b). 'Tax treaty' is defined in subsection 248(1) (named gap).",
      [],
      "tax benefit means (a) a reduction, avoidance or deferral of tax or "
      "other amount payable under this Act, and includes a reduction, "
      "avoidance or deferral of tax or other amount that would be payable "
      "under this Act but for a tax treaty"),

    R("ITA-245-1-TC", "245(1)", "245", "definition", "the Act",
      "In section 245, 'tax consequences', to a person, means (a) the amount "
      "of income, taxable income or taxable income earned in Canada of the "
      "person under the Act, (b) the tax or other amount payable by, or "
      "refundable to, the person under the Act, or (c) any other amount that "
      "is, or could at a subsequent time be, relevant for the purpose of "
      "computing an amount referred to in paragraph (a) or (b).",
      [],
      "tax consequences , to a person, means (a) the amount of income, "
      "taxable income or taxable income earned in Canada of the person under "
      "this Act"),

    R("ITA-245-1-TR", "245(1)", "245", "definition", "the Act",
      "In section 245, 'transaction' includes an arrangement or event.",
      [],
      "transaction includes an arrangement or event."),

    R("ITA-245-2", "245(2)", "245", "duty",
      "the person determining tax consequences under the Act (the Minister "
      "and the courts)",
      "Where a transaction is an avoidance transaction, the tax consequences "
      "to a person shall be determined as is reasonable in the circumstances "
      "in order to deny a tax benefit that, but for section 245, would result "
      "directly or indirectly from that transaction or from a series of "
      "transactions that includes that transaction. What is 'reasonable in "
      "the circumstances' is a judgment call partly fixed by case law (named "
      "gap). Application of this subsection is gated by subsection 245(4).",
      ["The transaction is an avoidance transaction within subsection 245(3)",
       "The subsection 245(4) misuse-or-abuse gate is satisfied"],
      "Where a transaction is an avoidance transaction, the tax consequences "
      "to a person shall be determined as is reasonable in the circumstances "
      "in order to deny a tax benefit that, but for this section, would "
      "result, directly or indirectly, from that transaction or from a series "
      "of transactions that includes that transaction.",
      defLinks=["ITA-245-1-TB", "ITA-245-1-TC", "ITA-245-1-TR", "ITA-245-3",
                "ITA-248-10"]),

    R("ITA-245-3", "245(3)", "245", "definition", "the Act",
      "A transaction is an 'avoidance transaction' if it (a) but for section "
      "245, would result directly or indirectly in a tax benefit, or (b) is "
      "part of a series of transactions that, but for section 245, would "
      "result directly or indirectly in a tax benefit, unless it may "
      "reasonably be considered that obtaining the tax benefit is not one of "
      "the main purposes for undertaking or arranging the transaction. "
      "Whether obtaining the tax benefit is 'one of the main purposes' is a "
      "judgment call partly fixed by case law (named gap).",
      ["Unless it may reasonably be considered that obtaining the tax benefit "
       "is not one of the main purposes for undertaking or arranging the "
       "transaction"],
      "Unless it may reasonably be considered that obtaining the tax benefit "
      "is not one of the main purposes for undertaking or arranging a "
      "transaction, the transaction is an avoidance transaction if the "
      "transaction (a) but for this section, would result, directly or "
      "indirectly, in a tax benefit; or (b) is part of a series of "
      "transactions, which series, but for this section, would result, "
      "directly or indirectly, in a tax benefit.",
      defLinks=["ITA-245-1-TB", "ITA-245-1-TR", "ITA-248-10"]),

    R("ITA-245-4", "245(4)", "245", "applicationGate", "the Act",
      "Application gate for subsection 245(2): subsection 245(2) applies to a "
      "transaction only if it may reasonably be considered that the "
      "transaction would, if the Act were read without reference to section "
      "245, result directly or indirectly in a misuse of the provisions of "
      "any one or more of the Act, the Income Tax Regulations, the Income Tax "
      "Application Rules, a tax treaty, or any other enactment relevant in "
      "computing tax or another amount under the Act, or would result "
      "directly or indirectly in an abuse having regard to those provisions, "
      "other than section 245, read as a whole. Misuse and abuse are judgment "
      "calls partly fixed by case law (named gap).",
      ["It may reasonably be considered that the transaction would result "
       "directly or indirectly in a misuse of one or more listed enactments, "
       "or an abuse having regard to those provisions (other than s. 245) "
       "read as a whole"],
      "Subsection (2) applies to a transaction only if it may reasonably be "
      "considered that the transaction (a) would, if this Act were read "
      "without reference to this section, result directly or indirectly in a "
      "misuse of the provisions of any one or more of",
      overrides=[
          E("subjectTo", "245(2)",
            "Subsection (2) applies to a transaction only if",
            "Subsection 245(4) gates the application of subsection 245(2); "
            "the edge sits on subsection 245(4) where the gating words appear.")
      ],
      defLinks=["ITA-245-1-TR"]),

    R("ITA-245-4-1", "245(4.1)", "245", "definition", "the Act",
      "If an avoidance transaction, or a series of transactions that includes "
      "the avoidance transaction, is significantly lacking in economic "
      "substance, this is an important consideration that tends to indicate "
      "that the transaction results in a misuse under paragraph 245(4)(a) or "
      "an abuse under paragraph 245(4)(b). Whether a transaction is "
      "significantly lacking in economic substance is a judgment call guided "
      "by subsection 245(4.2) and case law (named gap).",
      ["The avoidance transaction, or a series of transactions that includes "
       "it, is significantly lacking in economic substance"],
      "If an avoidance transaction — or a series of transactions that "
      "includes the avoidance transaction — is significantly lacking in "
      "economic substance, this is an important consideration that tends to "
      "indicate that the transaction results in a misuse under paragraph "
      "(4)(a) or an abuse under paragraph (4)(b).",
      defLinks=["ITA-245-1-TR", "ITA-245-3", "ITA-248-10"]),

    R("ITA-245-4-2", "245(4.2)", "245", "definition", "the Act",
      "Non-exhaustive factors establishing that a transaction or series of "
      "transactions is significantly lacking in economic substance: (a) all "
      "or substantially all of the opportunity for gain or profit and risk of "
      "loss of the taxpayer (taken together with non-arm's length taxpayers "
      "other than those with largely adverse economic interests) remains "
      "unchanged, including due to circular flow of funds, offsetting "
      "financial positions, timing between steps, or an accommodation party; "
      "(b) at the time entered into, the expected value of the tax benefit "
      "exceeded the expected non-tax economic return (excluding the tax "
      "benefit and foreign tax advantages); and (c) the entire, or almost "
      "entire, purpose for undertaking or arranging the transaction or series "
      "was to obtain the tax benefit. Weighing these factors is a judgment "
      "call (named gap).",
      ["The listed factors are non-exhaustive ('may include, but are not "
       "limited to')"],
      "Factors that establish that a transaction or series of transactions is "
      "significantly lacking in economic substance may include, but are not "
      "limited to, any of the following:",
      defLinks=["ITA-245-1-TB", "ITA-245-1-TR", "ITA-248-10"]),

    R("ITA-245-5", "245(5)", "245", "power",
      "the person determining tax consequences under subsection 245(2)",
      "Without restricting the generality of subsection 245(2), and "
      "notwithstanding any other enactment, in determining tax consequences "
      "as is reasonable in the circumstances to deny a tax benefit from an "
      "avoidance transaction: (a) any deduction, exemption or exclusion may "
      "be allowed or disallowed in whole or in part; (b) any such deduction, "
      "exemption, exclusion, income, loss or other amount may be allocated to "
      "any person; (c) the nature of any payment or other amount may be "
      "recharacterized; and (d) tax effects that would otherwise result from "
      "other provisions of the Act may be ignored.",
      ["Subsection 245(2) applies to the avoidance transaction"],
      "Without restricting the generality of subsection (2), and "
      "notwithstanding any other enactment,",
      overrides=[
          E("forGreaterCertainty", "245(2)",
            "Without restricting the generality of subsection (2)",
            "Clarifies that the enumerated powers in subsection 245(5) do "
            "not narrow the general GAAR duty in subsection 245(2)."),
          E("notwithstanding", "any other enactment",
            "notwithstanding any other enactment",
            "Powers under subsection 245(5) override any other enactment when "
            "determining reasonable tax consequences under GAAR.")
      ],
      defLinks=["ITA-245-1-TB", "ITA-245-1-TC", "ITA-245-1-TR", "ITA-245-3"]),

    R("ITA-245-5-1", "245(5.1)", "245", "penalty",
      "a person to whom subsection 245(2) applies in respect of an "
      "undisclosed transaction",
      "If subsection 245(2) applies to determine the tax consequences to a "
      "person for a taxation year in respect of a transaction not disclosed "
      "to the Minister in accordance with section 237.3 or 237.4 (named "
      "gaps), the person is liable to a penalty equal to (A + B) x 25% - C, "
      "where A is the increase in tax payable under the Act for the year "
      "resulting from subsection 245(2), B is the decrease in amounts deemed "
      "paid on account of Part I tax payable for the year resulting from "
      "subsection 245(2), and C is any subsection 163(2) penalty (encoded in "
      "pilot-ita) in respect of the transaction or series not already used to "
      "reduce a prior year's subsection 245(5.1) penalty. The typed formula "
      "computes (A + B) x 25% - C directly as written; section 257 (negative "
      "formula amounts deemed nil) is a named gap.",
      ["Subsection 245(2) applies to determine the person's tax consequences "
       "for the taxation year",
       "The transaction was not disclosed by the person to the Minister in "
       "accordance with section 237.3 or 237.4",
       "Subsection 245(5.2) reasonable-reliance exception does not apply"],
      "the person is liable to a penalty for the taxation year equal to the "
      "amount determined by the formula (A + B) × 25% − C",
      formula={"sub": [
          {"rate": ["25/100", {"add": [{"var": "a"}, {"var": "b"}]}]},
          {"var": "c"}
      ]},
      amounts=[["25% GAAR penalty rate on (A + B)", 25, 100]],
      defLinks=["ITA-245-1-TC", "ITA-245-1-TR", "ITA-248-10"]),

    R("ITA-245-5-2", "245(5.2)", "245", "applicationGate",
      "a person demonstrating reasonable reliance on published guidance or "
      "court decisions",
      "Subsection 245(5.1) does not apply to a person in respect of a "
      "transaction if the person demonstrates that, at the time the "
      "transaction was entered into, it was reasonable to conclude that "
      "subsection 245(2) would not apply in reliance on the transaction or "
      "series being identical or almost identical to one that was the subject "
      "of (a) published administrative guidance or statements by the Minister "
      "or another relevant governmental authority, or (b) one or more court "
      "decisions. Reasonableness of reliance is a judgment call (named gap).",
      ["The person demonstrates that at the time the transaction was entered "
       "into it was reasonable to conclude subsection 245(2) would not apply",
       "Reliance is based on the transaction or series being identical or "
       "almost identical to one addressed in published administrative "
       "guidance/statements or court decisions"],
      "Subsection (5.1) does not apply to a person in respect of a "
      "transaction if the person demonstrates that, at the time that the "
      "transaction was entered into, it was reasonable for the person to have "
      "concluded that subsection (2) would not apply to the transaction",
      overrides=[
          E("exception", "245(5.1)",
            "Subsection (5.1) does not apply to a person in respect of a "
            "transaction if",
            "Displaces the GAAR penalty under subsection 245(5.1) where "
            "reasonable reliance on published guidance or court decisions is "
            "established.")
      ],
      defLinks=["ITA-245-1-TR", "ITA-248-10"]),

    R("ITA-245-5-3", "245(5.3)", "245", "definition", "the Act",
      "Sections 152, 158, 159, 160.1, 164 to 167 and Division J of Part I "
      "(assessment, payment, refunds, objections, and appeals — all outside "
      "this block, named gaps) apply to subsection 245(5.1) with such "
      "modifications as the circumstances require.",
      [],
      "Sections 152, 158, 159, 160.1, 164 to 167 and Division J of Part I "
      "apply to subsection (5.1) with such modifications as the circumstances "
      "require."),

    R("ITA-245-6", "245(6)", "245", "permission",
      "any third person affected by a GAAR assessment or determination sent "
      "to another person",
      "Where a notice of assessment, reassessment or additional assessment "
      "involving subsection 245(2), or a notice of determination under "
      "subsection 152(1.11) (named gap), has been sent to a person with "
      "respect to a transaction, any other person is entitled within 180 days "
      "after the day of sending of the notice to request in writing that the "
      "Minister make a consequential assessment, reassessment, additional "
      "assessment or subsection 152(1.11) determination applying subsection "
      "245(2) with respect to that transaction.",
      ["A GAAR notice of assessment/reassessment/additional assessment or "
       "subsection 152(1.11) determination has been sent to another person "
       "with respect to the transaction",
       "The request is made in writing within 180 days after the day of "
       "sending of the notice"],
      "any person (other than a person referred to in paragraph (a) or (b)) "
      "shall be entitled, within 180 days after the day of sending of the "
      "notice, to request in writing that the Minister make an assessment, "
      "reassessment or additional assessment applying subsection (2)",
      amounts=[["180 days after sending of notice to request consequential "
                "adjustment", 180, 1]],
      defLinks=["ITA-245-1-TR"]),

    R("ITA-245-7", "245(7)", "245", "prohibition",
      "any person or authority determining tax consequences following GAAR",
      "Notwithstanding any other provision of the Act, the tax consequences "
      "to any person following the application of section 245 shall only be "
      "determined through a notice of assessment, reassessment, additional "
      "assessment or determination pursuant to subsection 152(1.11) (named "
      "gap) involving the application of section 245.",
      [],
      "Notwithstanding any other provision of this Act, the tax consequences "
      "to any person, following the application of this section, shall only "
      "be determined through a notice of assessment, reassessment, additional "
      "assessment or determination pursuant to subsection 152(1.11) involving "
      "the application of this section.",
      overrides=[
          E("notwithstanding", "any other provision of this Act",
            "Notwithstanding any other provision of this Act",
            "Restricts how GAAR tax consequences may be determined, "
            "overriding any other provision of the Act.")
      ],
      defLinks=["ITA-245-1-TC"]),

    R("ITA-245-8", "245(8)", "245", "duty", "the Minister",
      "On receipt of a request under subsection 245(6), the Minister shall "
      "with all due dispatch consider the request and, notwithstanding "
      "subsection 152(4) (normal reassessment period, named gap), assess, "
      "reassess or make an additional assessment or subsection 152(1.11) "
      "determination with respect to that person, except that it may be made "
      "under this subsection only to the extent it may reasonably be regarded "
      "as relating to the transaction referred to in subsection 245(6).",
      ["A request has been received under subsection 245(6)",
       "Limited to the extent reasonably regarded as relating to the "
       "transaction referred to in subsection 245(6)"],
      "On receipt of a request by a person under subsection 245(6), the "
      "Minister shall, with all due dispatch, consider the request and, "
      "notwithstanding subsection 152(4), assess, reassess or make an "
      "additional assessment or determination pursuant to subsection "
      "152(1.11) with respect to that person",
      overrides=[
          E("notwithstanding", "152(4)",
            "notwithstanding subsection 152(4)",
            "Allows the Minister to assess/reassess outside the normal "
            "reassessment period of subsection 152(4) (outside this block)."),
          E("exception", "assessments not relating to the subsection 245(6) "
            "transaction",
            "except that an assessment, reassessment, additional assessment "
            "or determination may be made under this subsection only to the "
            "extent that it may reasonably be regarded as relating to the "
            "transaction referred to in subsection 245(6)",
            "Limits the scope of the Minister's reassessment duty under "
            "subsection 245(8) to matters relating to the GAAR transaction.")
      ],
      defLinks=["ITA-245-1-TR"]),

    # =========================================================================
    # PART XVI — SECTION 246 (BENEFIT CONFERRED ON A PERSON)
    # =========================================================================
    R("ITA-246-1", "246(1)", "246", "duty",
      "a taxpayer on whom a person confers a benefit",
      "Where at any time a person confers a benefit, directly or indirectly, "
      "by any means whatever, on a taxpayer, the amount of the benefit shall "
      "(to the extent not otherwise included in income or taxable income "
      "earned in Canada under Part I, and to the extent it would be included "
      "if made as a direct payment to a resident taxpayer) be (a) included in "
      "computing the taxpayer's income or taxable income earned in Canada "
      "under Part I for the year, or (b) where the taxpayer is a "
      "non-resident, deemed for Part XIII to be a payment made at that time "
      "in respect of property, services or otherwise depending on the nature "
      "of the benefit.",
      ["A person confers a benefit directly or indirectly on a taxpayer",
       "The amount is not otherwise included in the taxpayer's income or "
       "taxable income earned in Canada under Part I",
       "The amount would be included in income if paid directly to the "
       "taxpayer as a Canadian resident"],
      "Where at any time a person confers a benefit, either directly or "
      "indirectly, by any means whatever, on a taxpayer, the amount of the "
      "benefit shall",
      overrides=[
          E("deeming", "a benefit conferred on a non-resident taxpayer, as a "
            "Part XIII payment",
            "deemed for the purposes of Part XIII to be a payment made at "
            "that time to the taxpayer in respect of property, services or "
            "otherwise, depending on the nature of the benefit",
            "Deems an indirect benefit to a non-resident to be a Part XIII "
            "payment for withholding tax purposes.")
      ]),

    R("ITA-246-2", "246(2)", "246", "applicationGate",
      "parties dealing at arm's length in a bona fide standalone transaction",
      "Where it is established that a transaction was entered into by persons "
      "dealing at arm's length, bona fide, not pursuant to or as part of any "
      "other transaction, and not to effect payment of an existing or future "
      "obligation, no party shall be regarded for the purpose of section 246 "
      "as having conferred a benefit on a party with whom the first-mentioned "
      "party was so dealing. 'Arm's length' (s. 251) and 'bona fide' (case "
      "law) are named gaps.",
      ["The parties deal at arm's length",
       "The transaction is bona fide",
       "Not entered into pursuant to or as part of any other transaction",
       "Not entered into to effect payment in whole or in part of an existing "
       "or future obligation"],
      "Where it is established that a transaction was entered into by persons "
      "dealing at arm’s length, bona fide and not pursuant to, or as part of, "
      "any other transaction and not to effect payment, in whole or in part, "
      "of an existing or future obligation, no party thereto shall be "
      "regarded, for the purpose of this section, as having conferred a "
      "benefit on a party with whom the first-mentioned party was so dealing.",
      overrides=[
          E("exception", "246(1)",
            "no party thereto shall be regarded, for the purpose of this "
            "section, as having conferred a benefit",
            "Carves bona fide standalone arm's length transactions out of "
            "section 246(1) benefit conferral.")
      ]),

    # =========================================================================
    # PART XVII — DEFINITION CLOSURE: SECTION 248(10) (SERIES OF TRANSACTIONS)
    # =========================================================================
    R("ITA-248-10", "248(10)", "248", "definition", "the Act",
      "For the purposes of the Act, where there is a reference to a series of "
      "transactions or events, the series is deemed to include any related "
      "transactions or events completed in contemplation of the series. "
      "What constitutes 'in contemplation of' is partly fixed by case law "
      "(named gap).",
      [],
      "For the purposes of this Act, where there is a reference to a series "
      "of transactions or events, the series shall be deemed to include any "
      "related transactions or events completed in contemplation of the "
      "series.",
      overrides=[
          E("deeming", "a series of transactions or events, as including "
            "related transactions or events completed in contemplation of it",
            "the series shall be deemed to include any related transactions "
            "or events completed in contemplation of the series",
            "Extends common-law series of transactions throughout the Act "
            "(notably s. 245 and s. 69(11)).")
      ]),

    # =========================================================================
    # PART I SPECIFIC ANTI-AVOIDANCE RULES: SECTION 56(4.1)-(4.3)
    # (ss. 56(2) and 56(4) are already encoded in ita-income-basics)
    # =========================================================================
    R("ITA-56-4-1", "56(4.1)", "56", "definition",
      "an individual creditor or creditor trust making a non-arm's length "
      "loan to reduce or avoid tax",
      "Where an individual (or a trust in which the individual is "
      "beneficially interested) receives a loan from or becomes indebted to a "
      "non-arm's length individual creditor (not a trust) or a creditor trust "
      "funded by a non-arm's length Canadian-resident individual, and one of "
      "the main reasons for the loan or indebtedness can reasonably be "
      "considered to be reducing or avoiding tax by causing income from the "
      "loaned, acquired, or substituted property to be included in the "
      "individual's income: (c)(i) where the lender is an individual "
      "creditor, the property income for periods of Canadian residence and "
      "non-arm's length status is deemed to be income of the creditor and not "
      "of the individual (except where s. 74.1 applies or would apply but for "
      "s. 74.5(3), or s. 75(2) applies); (c)(ii) where the lender is a "
      "creditor trust, the income is deemed to be income of the creditor "
      "trust and not of the individual (except where (c)(i) applies, s. 74.1 "
      "applies or would apply but for s. 74.5(3), or s. 75(2) applies "
      "otherwise than because of paragraph 56(4.1)(d)); and (d) where s. "
      "75(2) applies to the property and (c)(ii) applies, s. 75(2) applies "
      "after (c)(ii). 'One of the main reasons' is a judgment call (named "
      "gap); s. 75(2) is a named gap.",
      ["The particular individual or a trust in which they are beneficially "
       "interested received a loan from or became indebted to a non-arm's "
       "length individual creditor or a creditor trust funded by a non-arm's "
       "length original transferor",
       "One of the main reasons for the loan or indebtedness can reasonably "
       "be considered to be reducing or avoiding tax by income splitting",
       "Applies to periods throughout which the creditor or creditor trust "
       "was resident in Canada and the parties were not dealing at arm's "
       "length"],
      "it can reasonably be considered that one of the main reasons for "
      "making the loan or incurring the indebtedness was to reduce or avoid "
      "tax by causing income from",
      overrides=[
          E("deeming", "property income of the borrower under subparagraph "
            "56(4.1)(a)(i), as income of the creditor and not of the borrower",
            "shall be deemed, (i) where subparagraph 56(4.1)(a)(i) applies, "
            "to be income of the creditor for that year and not of the "
            "particular individual",
            "Attributes income from a non-arm's length tax-motivated loan "
            "back to the individual creditor."),
          E("exception", "74.1(1)",
            "except to the extent that (A) section 74.1 applies or would, "
            "but for subsection 74.5(3), apply, or (B) subsection 75(2) "
            "applies to that income",
            "Section 74.1 (subsections 74.1(1) and (2)) and subsection 75(2) "
            "take priority over subparagraph 56(4.1)(c)(i)."),
          E("exception", "74.1(2)",
            "except to the extent that (A) section 74.1 applies or would, "
            "but for subsection 74.5(3), apply, or (B) subsection 75(2) "
            "applies to that income"),
          E("exception", "75(2)",
            "except to the extent that (A) section 74.1 applies or would, "
            "but for subsection 74.5(3), apply, or (B) subsection 75(2) "
            "applies to that income"),
          E("deeming", "property income of the borrower under subparagraph "
            "56(4.1)(a)(ii), as income of the creditor trust and not of the "
            "borrower",
            "(ii) where subparagraph 56(4.1)(a)(ii) applies, to be income of "
            "the creditor trust for that year and not of the particular "
            "individual",
            "Attributes income from a creditor-trust loan back to the "
            "creditor trust."),
          E("exception", "74.1(1)",
            "except to the extent that (A) subparagraph 56(4.1)(c)(i) "
            "applies, (B) section 74.1 applies or would, but for subsection "
            "74.5(3), apply, or (C) subsection 75(2) applies",
            "Subparagraph 56(4.1)(c)(i), section 74.1 (subsections 74.1(1) "
            "and (2)), and subsection 75(2) take priority over subparagraph "
            "56(4.1)(c)(ii)."),
          E("exception", "74.1(2)",
            "except to the extent that (A) subparagraph 56(4.1)(c)(i) "
            "applies, (B) section 74.1 applies or would, but for subsection "
            "74.5(3), apply, or (C) subsection 75(2) applies"),
          E("exception", "75(2)",
            "except to the extent that (A) subparagraph 56(4.1)(c)(i) "
            "applies, (B) section 74.1 applies or would, but for subsection "
            "74.5(3), apply, or (C) subsection 75(2) applies")
      ]),

    R("ITA-56-4-2", "56(4.2)", "56", "applicationGate",
      "parties to a non-arm's length loan bearing prescribed-rate interest "
      "paid on time",
      "Notwithstanding any other provision of the Act, subsection 56(4.1) "
      "does not apply to income derived in a taxation year where (a) interest "
      "was charged on the loan or indebtedness at a rate equal to or greater "
      "than the lesser of the prescribed rate and an arm's length rate at the "
      "time the loan was made or indebtedness arose, (b) interest payable for "
      "the year was paid not later than 30 days after year-end, and (c) "
      "interest payable for each preceding taxation year was paid not later "
      "than 30 days after the end of each preceding year.",
      ["Interest charged at least at the lesser of the prescribed rate and "
       "the arm's length rate at inception",
       "Interest payable for the particular year paid within 30 days after "
       "year-end",
       "Interest payable for every preceding year paid within 30 days after "
       "each preceding year-end"],
      "Notwithstanding any other provision of this Act, subsection 56(4.1) "
      "does not apply to any income derived in a particular taxation year "
      "where",
      overrides=[
          E("notwithstanding", "any other provision of this Act",
            "Notwithstanding any other provision of this Act",
            "Safe harbour for prescribed-rate loans overrides any other "
            "provision of the Act."),
          E("exception", "56(4.1)",
            "subsection 56(4.1) does not apply to any income derived in a "
            "particular taxation year where",
            "Displaces subsection 56(4.1) attribution when prescribed-rate "
            "interest is timely paid.")
      ],
      amounts=[["30 days after year-end interest payment deadline", 30, 1]]),

    R("ITA-56-4-3", "56(4.3)", "56", "definition", "the Act",
      "For the purposes of subsection 56(4.1), where a particular property is "
      "used to repay in whole or in part a loan or indebtedness that enabled "
      "or assisted an individual to acquire another property, the proportion "
      "of income or loss derived after that time from the other property (or "
      "substituted property) that the amount repaid is of the cost of the "
      "other property is included in computing income from the particular "
      "property; for greater certainty, this does not affect the application "
      "of subsection 56(4.1) to income or loss from the other property. The "
      "proportion involves division by a variable (cost), so it is carried in "
      "prose.",
      ["A particular property is used to repay a loan or indebtedness that "
       "enabled or assisted the individual to acquire another property"],
      "For the purposes of subsection 56(4.1), where at any time a particular "
      "property is used to repay, in whole or in part, a loan or indebtedness "
      "that enabled or assisted an individual to acquire another property",
      overrides=[
          E("forGreaterCertainty", "56(4.1)",
            "for greater certainty nothing in this subsection shall affect "
            "the application of subsection 56(4.1) to any income or loss "
            "derived from the other property or from property substituted "
            "therefor",
            "Clarifies that tracing into repaid debt does not narrow "
            "subsection 56(4.1) on the other property.")
      ]),

    # =========================================================================
    # PART I SPECIFIC ANTI-AVOIDANCE RULES: SECTIONS 67 AND 68
    # =========================================================================
    R("ITA-67", "67", "67", "prohibition",
      "a taxpayer deducting an outlay or expense in computing income",
      "In computing income, no deduction shall be made in respect of an "
      "outlay or expense otherwise deductible under the Act, except to the "
      "extent that the outlay or expense was reasonable in the circumstances. "
      "What is 'reasonable in the circumstances' is a judgment call partly "
      "fixed by case law (named gap).",
      ["The outlay or expense is otherwise deductible under the Act",
       "Disallowed to the extent the outlay or expense exceeds what was "
       "reasonable in the circumstances"],
      "In computing income, no deduction shall be made in respect of an "
      "outlay or expense in respect of which any amount is otherwise "
      "deductible under this Act, except to the extent that the outlay or "
      "expense was reasonable in the circumstances.",
      overrides=[
          E("exception", "an outlay or expense otherwise deductible under "
            "this Act",
            "no deduction shall be made in respect of an outlay or expense "
            "in respect of which any amount is otherwise deductible under "
            "this Act, except to the extent that the outlay or expense was "
            "reasonable in the circumstances",
            "Caps any otherwise deductible outlay or expense at what is "
            "reasonable in the circumstances.")
      ]),

    R("ITA-68", "68", "68", "definition", "the Act",
      "If an amount received or receivable can reasonably be regarded as "
      "being in part consideration for (a) the disposition of a particular "
      "property, (b) the provision of particular services, or (c) a "
      "restrictive covenant (as defined in subsection 56.4(1), named gap), "
      "irrespective of the form or legal effect of the contract or agreement, "
      "that part is deemed to be proceeds of disposition and acquisition cost "
      "(paragraph (a)), amount received/receivable and paid/payable for "
      "services (paragraph (b)), or amount received/receivable and "
      "paid/payable for the restrictive covenant (paragraph (c)). What can "
      "'reasonably be regarded' is a judgment call (named gap).",
      ["An amount received or receivable can reasonably be regarded as "
       "being in part consideration for property disposition, services, or a "
       "restrictive covenant"],
      "If an amount received or receivable from a person can reasonably be "
      "regarded as being in part the consideration for the disposition of a "
      "particular property of a taxpayer, for the provision of particular "
      "services by a taxpayer or for a restrictive covenant as defined by "
      "subsection 56.4(1) granted by a taxpayer,",
      overrides=[
          E("deeming", "part of consideration allocable to disposition of "
            "property, as proceeds of disposition to the transferor",
            "shall be deemed to be proceeds of disposition of the particular "
            "property irrespective of the form or legal effect of the "
            "contract or agreement",
            "Paragraph 68(a) first deeming: reallocates purchase price to "
            "property proceeds for the vendor irrespective of contract form."),
          E("deeming", "part of consideration allocable to disposition of "
            "property, as acquisition cost to the transferee",
            "the person to whom the property was disposed of shall be deemed "
            "to have acquired it for an amount equal to that part",
            "Paragraph 68(a) second deeming: fixes matching acquisition cost "
            "for the purchaser."),
          E("deeming", "part of consideration allocable to services, as "
            "amount received or receivable by the service provider",
            "shall be deemed to be an amount received or receivable by the "
            "taxpayer in respect of those services irrespective of the form "
            "or legal effect of the contract or agreement",
            "Paragraph 68(b) first deeming: reallocates consideration to "
            "services for the provider irrespective of contract form."),
          E("deeming", "part of consideration allocable to services, as "
            "amount paid or payable by the service recipient",
            "that part shall be deemed to be an amount paid or payable to "
            "the taxpayer by the person to whom the services were rendered "
            "in respect of those services",
            "Paragraph 68(b) second deeming: fixes matching payment for the "
            "recipient of services."),
          E("deeming", "part of consideration allocable to a restrictive "
            "covenant, as amount received or receivable by the grantor",
            "is deemed to be an amount received or receivable by the "
            "taxpayer in respect of the restrictive covenant irrespective of "
            "the form or legal effect of the contract or agreement",
            "Paragraph 68(c) first deeming: reallocates consideration to a "
            "restrictive covenant for the grantor irrespective of contract "
            "form."),
          E("deeming", "part of consideration allocable to a restrictive "
            "covenant, as amount paid or payable by the grantee",
            "that part is deemed to be an amount paid or payable to the "
            "taxpayer by the person to whom the restrictive covenant was "
            "granted",
            "Paragraph 68(c) second deeming: fixes matching payment for the "
            "grantee of the restrictive covenant.")
      ]),

    # =========================================================================
    # PART I SPECIFIC ANTI-AVOIDANCE RULES: SECTION 69 (INADEQUATE CONSIDERATION
    # AND LOSS-TRADING / ROLLOVER ANTI-AVOIDANCE)
    # =========================================================================
    R("ITA-69-1", "69(1)", "69", "definition", "the Act",
      "Except as expressly otherwise provided in the Act: (a) a taxpayer who "
      "acquires anything from a non-arm's length person at an amount "
      "exceeding fair market value is deemed to acquire it at fair market "
      "value; (b) a taxpayer who disposes of anything to a non-arm's length "
      "person for no proceeds or less than fair market value, or by way of "
      "gift, or to a trust without change in beneficial ownership, is deemed "
      "to receive proceeds equal to fair market value; and (c) a taxpayer who "
      "acquires property by gift, bequest, inheritance, or disposition "
      "without change in beneficial ownership is deemed to acquire it at fair "
      "market value. 'Arm's length' (s. 251) and 'fair market value' (case "
      "law) are named gaps.",
      ["No express contrary provision in the Act applies"],
      "Except as expressly otherwise provided in this Act,",
      overrides=[
          E("exception", "express contrary provisions in this Act",
            "Except as expressly otherwise provided in this Act",
            "Yields to express rollover and special valuation rules in the "
            "Act."),
          E("deeming", "cost of property acquired non-arm's length above FMV, "
            "as fair market value",
            "the taxpayer shall be deemed to have acquired it at that fair "
            "market value",
            "Paragraph 69(1)(a) deems acquisition cost down to FMV."),
          E("deeming", "proceeds of non-arm's length below-FMV disposition, "
            "gift, or no-beneficial-change trust transfer, as FMV",
            "the taxpayer shall be deemed to have received proceeds of "
            "disposition therefor equal to that fair market value",
            "Paragraph 69(1)(b) deems proceeds up to FMV."),
          E("deeming", "cost of property acquired by gift, bequest, "
            "inheritance, or no-beneficial-change transfer, as FMV",
            "the taxpayer is deemed to acquire the property at its fair "
            "market value",
            "Paragraph 69(1)(c) deems acquisition cost to be FMV.")
      ]),

    R("ITA-69-1-1", "69(1.1)", "69", "definition", "the Act",
      "Where a taxpayer acquires property that is a right or thing to which "
      "subsection 70(3) applies (named gap), (a) paragraph 69(1)(c) is not "
      "applicable to that property, and (b) the taxpayer is deemed to have "
      "acquired the property at a cost equal to the undeducted cost to the "
      "deceased taxpayer plus any acquisition expenditures made or incurred "
      "by the taxpayer.",
      ["The property is a right or thing to which subsection 70(3) applies"],
      "Where a taxpayer has acquired property that is a right or thing to "
      "which subsection 70(3) applies, the following rules apply:",
      overrides=[
          E("exception", "69(1)",
            "paragraph 69(1)(c) is not applicable to that property",
            "Displaces paragraph 69(1)(c) FMV cost rule for s. 70(3) rights "
            "or things."),
          E("deeming", "cost of a subsection 70(3) right or thing, as "
            "deceased's undeducted cost plus acquisition expenditures",
            "the taxpayer shall be deemed to have acquired the property at a "
            "cost equal to the total of",
            "Replaces FMV cost with carryover cost plus expenditures.")
      ]),

    R("ITA-69-1-2", "69(1.2)", "69", "definition",
      "a taxpayer disposing of property subject to a below-arm's-length "
      "rent or royalty agreement",
      "Where a taxpayer disposes of property for proceeds equal to or greater "
      "than fair market value, and there existed an agreement with a "
      "non-arm's length person to pay rent, royalty, or other payment for use "
      "of the property below a reasonable arm's length amount, the taxpayer's "
      "proceeds of disposition are deemed to be the greater of (c) the actual "
      "proceeds without reference to this subsection, and (d) the fair market "
      "value of the property determined without reference to the agreement. "
      "The typed formula computes the greater of actual proceeds and FMV "
      "ignoring the agreement.",
      ["Actual proceeds (without s. 69(1.2)) are equal to or greater than "
       "FMV at the time of disposition",
       "A non-arm's length agreement existed for rent, royalty, or other use "
       "payment below a reasonable arm's length amount"],
      "the taxpayer’s proceeds of disposition of the property shall be deemed "
      "to be the greater of (c) those proceeds determined without reference "
      "to this subsection, and (d) the fair market value of the property at "
      "the time of the disposition, determined without reference to the "
      "existence of the agreement.",
      overrides=[
          E("deeming", "proceeds of disposition of property subject to a "
            "below-arm's-length use agreement, as the greater of actual "
            "proceeds and unencumbered FMV",
            "the taxpayer’s proceeds of disposition of the property shall be "
            "deemed to be the greater of",
            "Prevents depressing FMV through a non-arm's length below-market "
            "lease or royalty agreement.")
      ],
      formula={"greater": [{"var": "proceeds"}, {"var": "fmv"}]}),

    R("ITA-69-4", "69(4)", "69", "definition",
      "a corporation whose property is appropriated to a shareholder for "
      "less than fair market value",
      "Where property of a corporation is appropriated in any manner whatever "
      "to or for the benefit of a shareholder for no consideration or less "
      "than fair market value, and a sale at fair market value would have "
      "increased the corporation's income or reduced its loss, the "
      "corporation is deemed to have disposed of the property and received "
      "proceeds equal to its fair market value at that time.",
      ["Corporate property is appropriated to or for the benefit of a "
       "shareholder for no consideration or less than FMV",
       "A sale at FMV would have increased the corporation's income or "
       "reduced a loss of the corporation"],
      "the corporation shall be deemed to have disposed of the property, and "
      "to have received proceeds of disposition therefor equal to its fair "
      "market value, at that time.",
      overrides=[
          E("deeming", "appropriation of corporate property to a shareholder, "
            "as a disposition at FMV",
            "the corporation shall be deemed to have disposed of the "
            "property, and to have received proceeds of disposition therefor "
            "equal to its fair market value, at that time",
            "Taxes the corporation on accrued gain upon shareholder "
            "appropriation.")
      ]),

    R("ITA-69-5", "69(5)", "69", "definition",
      "a corporation and shareholder on winding-up appropriation of property",
      "Where corporate property is appropriated to or for the benefit of a "
      "shareholder on the winding-up of the corporation: (a) the corporation "
      "is deemed to have disposed of the property immediately before "
      "winding-up for FMV proceeds; (b) the shareholder is deemed to have "
      "acquired it at FMV cost; (c) subsections 52(1) and (2) do not apply "
      "to determine the shareholder's cost; and (d) stop-loss rules in "
      "subsections 13(21.2), 18(15), 40(3.4) and 40(3.6) (all named gaps) do "
      "not apply to property disposed of on the winding-up.",
      ["Property of the corporation is appropriated to or for the benefit of "
       "a shareholder on the winding-up of the corporation"],
      "Where in a taxation year of a corporation property of the corporation "
      "has been appropriated in any manner whatever to, or for the benefit "
      "of, a shareholder, on the winding-up of the corporation, the following "
      "rules apply:",
      overrides=[
          E("deeming", "corporate property appropriated on winding-up, as "
            "disposed of by the corporation at FMV",
            "the corporation is deemed, for the purpose of computing its "
            "income for the year, to have disposed of the property "
            "immediately before the winding-up for proceeds equal to its fair "
            "market value at that time",
            "Paragraph 69(5)(a) deems FMV disposition by the corporation."),
          E("deeming", "shareholder's acquisition cost on winding-up, as FMV",
            "the shareholder shall be deemed to have acquired the property at "
            "a cost equal to its fair market value immediately before the "
            "winding-up",
            "Paragraph 69(5)(b) deems FMV cost to the shareholder."),
          E("exception", "subsections 52(1) and (2)",
            "subsections 52(1) and (2) do not apply for the purposes of "
            "determining the cost to the shareholder of the property",
            "Paragraph 69(5)(c) displaces s. 52(1)-(2) cost rules (outside "
            "this block)."),
          E("exception", "subsections 13(21.2), 18(15) and 40(3.4) and (3.6)",
            "subsections 13(21.2), 18(15) and 40(3.4) and (3.6) do not apply "
            "in respect of any property disposed of on the winding-up",
            "Paragraph 69(5)(d) displaces specified stop-loss rules (outside "
            "this block).")
      ]),

    R("ITA-69-11", "69(11)", "69", "definition",
      "a taxpayer disposing of property below FMV in a series to use an "
      "unaffiliated person's tax attributes or exemption",
      "Where as part of a series of transactions or events a taxpayer "
      "disposes of property for proceeds less than FMV and one of the main "
      "purposes of the series can reasonably be considered to be (a) "
      "obtaining the benefit of a deduction (other than ss. 110.6, 110.61 or "
      "110.62 on shares acquired under s. 85(3) or 98(3)) or undeducted "
      "balance available to a person not affiliated with the taxpayer "
      "immediately before the series began (reading s. 251.1 without s. "
      "251.1(3)), or (b) obtaining the benefit of a tax exemption available "
      "to any person on a subsequent disposition of the property or "
      "substituted property, then notwithstanding any other provision of the "
      "Act, if the subsequent disposition occurs or arrangements for it are "
      "made before 3 years after the disposition, the taxpayer is deemed to "
      "have disposed of the property at FMV. 'One of the main purposes' is a "
      "judgment call (named gap); 'affiliated' (s. 251.1) is a named gap.",
      ["Disposition of property for proceeds less than FMV as part of a "
       "series of transactions or events",
       "One of the main purposes of the series is to obtain the benefit of "
       "an unaffiliated person's deduction/balance or any person's tax "
       "exemption on a subsequent disposition",
       "The subsequent disposition occurs, or arrangements for it are made, "
       "before the day that is 3 years after the particular time"],
      "notwithstanding any other provision of this Act, where the subsequent "
      "disposition occurs, or arrangements for the subsequent disposition are "
      "made, before the day that is 3 years after the particular time, the "
      "taxpayer is deemed to have disposed of the property at the particular "
      "time for proceeds of disposition equal to its fair market value at the "
      "particular time.",
      overrides=[
          E("notwithstanding", "any other provision of this Act",
            "notwithstanding any other provision of this Act",
            "Overrides rollover provisions (such as ss. 85, 87, 97) where "
            "the 3-year loss-trading or tax-exempt-shifting anti-avoidance "
            "rule is triggered."),
          E("deeming", "proceeds of disposition of property in a s. 69(11) "
            "series, as fair market value",
            "the taxpayer is deemed to have disposed of the property at the "
            "particular time for proceeds of disposition equal to its fair "
            "market value at the particular time",
            "Denies rollover deferral by deeming FMV proceeds.")
      ],
      amounts=[["3 years window for subsequent disposition or arrangements",
                3, 1]],
      defLinks=["ITA-248-10"]),

    R("ITA-69-12", "69(12)", "69", "power", "the Minister",
      "Notwithstanding subsections 152(4) to 152(5) (normal reassessment "
      "limitations, named gap), the Minister may at any time make any "
      "assessments or reassessments of tax, interest and penalties payable by "
      "the taxpayer necessary to give effect to subsection 69(11).",
      ["Necessary to give effect to subsection 69(11)"],
      "Notwithstanding subsections 152(4) to 152(5), the Minister may at any "
      "time make any assessments or reassessments of the tax, interest and "
      "penalties payable by the taxpayer that are necessary to give effect to "
      "subsection 69(11).",
      overrides=[
          E("notwithstanding", "subsections 152(4) to 152(5)",
            "Notwithstanding subsections 152(4) to 152(5)",
            "Removes normal reassessment time limits for enforcing "
            "subsection 69(11).")
      ]),

    R("ITA-69-13", "69(13)", "69", "definition", "the Act",
      "Where there is an amalgamation or merger of corporations to form a new "
      "corporation, each property of a predecessor that becomes property of "
      "the new corporation is deemed, for determining whether subsection "
      "69(11) applies, to have been disposed of immediately before the "
      "amalgamation for proceeds equal to (a) nil for Canadian or foreign "
      "resource property, and (b) cost amount for any other property.",
      ["An amalgamation or merger of a corporation with one or more other "
       "corporations forms one new corporate entity",
       "Applies for determining whether subsection 69(11) applies"],
      "each property of the corporation that becomes property of the new "
      "corporation as a result of the amalgamation or merger is deemed, for "
      "the purpose of determining whether subsection 69(11) applies to the "
      "amalgamation or merger, to have been disposed of by the corporation "
      "immediately before the amalgamation or merger for proceeds equal to",
      overrides=[
          E("deeming", "predecessor property on amalgamation, as disposed of "
            "at nil (resource property) or cost amount for s. 69(11)",
            "is deemed, for the purpose of determining whether subsection "
            "69(11) applies to the amalgamation or merger, to have been "
            "disposed of by the corporation immediately before the "
            "amalgamation or merger for proceeds equal to",
            "Brings amalgamations within subsection 69(11) despite no "
            "ordinary disposition.")
      ]),

    R("ITA-69-14", "69(14)", "69", "definition", "the Act",
      "For the purpose of subsection 69(11), where a taxpayer is incorporated "
      "or otherwise comes into existence during a series of transactions or "
      "events, the taxpayer is deemed (a) to have existed immediately before "
      "the series began, and (b) to have been affiliated at that time with "
      "every person with whom the taxpayer is affiliated (otherwise than "
      "because of a paragraph 251(5)(b) right) at the time it comes into "
      "existence.",
      ["The taxpayer is incorporated or otherwise comes into existence during "
       "a series of transactions or events",
       "Applies for the purpose of subsection 69(11)"],
      "For the purpose of subsection 69(11), where a taxpayer is incorporated "
      "or otherwise comes into existence at a particular time during a series "
      "of transactions or events, the taxpayer is deemed",
      overrides=[
          E("deeming", "existence of a newly formed taxpayer immediately "
            "before a series began, for s. 69(11)",
            "the taxpayer is deemed (a) to have existed at the time that was "
            "immediately before the series began",
            "Prevents a newly formed affiliated entity from failing the "
            "pre-series affiliation test in subsection 69(11)."),
          E("deeming", "pre-series affiliation of a newly formed taxpayer "
            "for s. 69(11)",
            "(b) to have been affiliated at that time with every person with "
            "whom the taxpayer is affiliated (otherwise than because of a "
            "right referred to in paragraph 251(5)(b)) at the particular "
            "time",
            "Deems pre-series affiliation with persons affiliated at "
            "formation.")
      ],
      defLinks=["ITA-248-10"]),

    # =========================================================================
    # PART I SPECIFIC ANTI-AVOIDANCE RULES: SECTIONS 74.1 TO 74.5 (ATTRIBUTION)
    # =========================================================================
    R("ITA-74.1-1", "74.1(1)", "74.1", "definition",
      "an individual who transferred or lent property to or for the benefit "
      "of a spouse or common-law partner",
      "If an individual has transferred or lent property (other than a CPP "
      "s. 65.1 or comparable provincial pension plan retirement pension "
      "assignment), directly or indirectly, by means of a trust or any other "
      "means, to or for the benefit of a spouse or common-law partner (or "
      "person who has since become one), any income or loss of that person "
      "from the property or substituted property relating to the period in "
      "the year throughout which the individual is resident in Canada and "
      "that person is the individual's spouse or common-law partner is deemed "
      "to be income or loss of the individual and not of that person.",
      ["Individual transferred or lent property (other than CPP/provincial "
       "pension assignment) to or for the benefit of a spouse or common-law "
       "partner (or a person who has since become one)",
       "Relates to the period in the year throughout which the individual is "
       "resident in Canada and the recipient is the spouse or common-law "
       "partner"],
      "any income or loss, as the case may be, of that person for a taxation "
      "year from the property or from property substituted therefor, that "
      "relates to the period in the year throughout which the individual is "
      "resident in Canada and that person is the individual’s spouse or "
      "common-law partner, is deemed to be income or a loss, as the case may "
      "be, of the individual for the year and not of that person.",
      overrides=[
          E("deeming", "property income or loss of a spouse or common-law "
            "partner, as income or loss of the transferor/lender",
            "is deemed to be income or a loss, as the case may be, of the "
            "individual for the year and not of that person",
            "Spousal income/loss attribution rule.")
      ]),

    R("ITA-74.1-2", "74.1(2)", "74.1", "definition",
      "an individual who transferred or lent property to or for a related "
      "minor or niece/nephew under 18",
      "If an individual has transferred or lent property, directly or "
      "indirectly, to or for the benefit of a person under 18 years of age "
      "(other than a subsection 122.61(1) CCB or Universal Child Care "
      "Benefit Act s. 4 amount) who (a) does not deal at arm's length with "
      "the individual or (b) is the individual's niece or nephew, any income "
      "or loss of that person from the property or substituted property "
      "relating to the period in the year throughout which the individual is "
      "resident in Canada is deemed to be income or loss of the individual "
      "and not of that person, unless that person has attained age 18 before "
      "the end of the taxation year.",
      ["Recipient was under 18 years of age and either non-arm's length or a "
       "niece or nephew of the individual",
       "Excludes subsection 122.61(1) CCB and Universal Child Care Benefit "
       "Act s. 4 amounts",
       "Does not apply if the recipient attains age 18 before the end of the "
       "taxation year",
       "Relates to periods in the year throughout which the individual is "
       "resident in Canada"],
      "is deemed to be income or a loss, as the case may be, of the "
      "individual and not of that person unless that person has, before the "
      "end of the taxation year, attained the age of 18 years.",
      overrides=[
          E("deeming", "property income or loss of a related minor or "
            "niece/nephew under 18, as income or loss of the transferor/lender",
            "is deemed to be income or a loss, as the case may be, of the "
            "individual and not of that person unless that person has, before "
            "the end of the taxation year, attained the age of 18 years",
            "Minor income/loss attribution rule.")
      ],
      amounts=[["18 years of age threshold for minor attribution", 18, 1]]),

    R("ITA-74.1-3", "74.1(3)", "74.1", "definition", "the Act",
      "For subsections 74.1(1) and (2), where lent or transferred property "
      "(or substituted property) is used to (a) repay borrowed money used to "
      "acquire other property or (b) reduce an amount payable for other "
      "property, the proportion of income or loss from the other property "
      "(or substituted property) equal to the FMV of the property so used "
      "divided by the cost of the other property at acquisition is included "
      "in income from the lent or transferred property; for greater "
      "certainty, this does not affect subsections 74.1(1) and (2) on the "
      "other property. The ratio divides by a variable (cost), so it is "
      "carried in prose.",
      ["Lent or transferred property (or substituted property) is used to "
       "repay acquisition debt or reduce an amount payable for other property"],
      "For the purposes of subsections 74.1(1) and (2), where, at any time, "
      "an individual has lent or transferred property",
      overrides=[
          E("forGreaterCertainty", "74.1(1)",
            "for greater certainty nothing in this subsection shall affect "
            "the application of subsections 74.1(1) and (2) to any income or "
            "loss derived from the other property or from property "
            "substituted therefor",
            "Clarifies that debt-repayment tracing does not limit "
            "subsections 74.1(1) or (2)."),
          E("forGreaterCertainty", "74.1(2)",
            "for greater certainty nothing in this subsection shall affect "
            "the application of subsections 74.1(1) and (2) to any income or "
            "loss derived from the other property or from property "
            "substituted therefor")
      ]),

    R("ITA-74.2-1", "74.2(1)", "74.2", "definition",
      "an individual who lent or transferred property to or for a spouse or "
      "common-law partner",
      "Where an individual has lent or transferred property to or for the "
      "benefit of a spouse or common-law partner (or a person who has since "
      "become one) (recipient), for computing income for a "
      "taxation year: (a) the excess, if any, of the recipient's taxable "
      "capital gains over allowable capital losses from dispositions of the "
      "property (other than listed personal property) during the attribution "
      "period (Canadian residence and spousal status) is deemed a taxable "
      "capital gain of the individual; (b) the reverse excess is deemed an "
      "allowable capital loss of the individual; (c) and (d) apply the same "
      "netting to gains and losses from listed personal property; and (e) "
      "gains or losses so attributed are deemed not to be those of the "
      "recipient. Multiple symmetric excesses are carried in prose.",
      ["Individual lent or transferred property to or for the benefit of a "
       "spouse or common-law partner (or a person who has since become one)",
       "Dispositions occur during the attribution period (individual resident "
       "in Canada and recipient is spouse or common-law partner)"],
      "Where an individual has lent or transferred property (in this section "
      "referred to as “lent or transferred property”), either directly or "
      "indirectly, by means of a trust or by any other means whatever, to or "
      "for the benefit of a person (in this subsection referred to as the "
      "“recipient”) who is the individual’s spouse or common-law partner",
      overrides=[
          E("deeming", "net taxable capital gains on non-LPP lent/transferred "
            "property, as taxable capital gain of the individual",
            "shall be deemed to be a taxable capital gain of the individual "
            "for the year from the disposition of property other than listed "
            "personal property",
            "Paragraph 74.2(1)(a) attributes net taxable capital gains."),
          E("deeming", "net allowable capital losses on non-LPP "
            "lent/transferred property, as allowable capital loss of the "
            "individual",
            "shall be deemed to be an allowable capital loss of the "
            "individual for the year from the disposition of property other "
            "than listed personal property",
            "Paragraph 74.2(1)(b) attributes net allowable capital losses."),
          E("deeming", "net LPP gains on lent/transferred property, as LPP "
            "gain of the individual",
            "shall be deemed to be a gain of the individual for the year from "
            "the disposition of listed personal property",
            "Paragraph 74.2(1)(c) attributes net LPP gains."),
          E("deeming", "net LPP losses on lent/transferred property, as LPP "
            "loss of the individual",
            "shall be deemed to be a loss of the individual for the year from "
            "the disposition of listed personal property",
            "Paragraph 74.2(1)(d) attributes net LPP losses."),
          E("deeming", "attributed gains/losses, as not those of the recipient",
            "be deemed not to be a taxable capital gain or an allowable "
            "capital loss or a gain or loss, as the case may be, of the "
            "recipient",
            "Paragraph 74.2(1)(e) prevents double taxation in the recipient's "
            "hands.")
      ]),

    R("ITA-74.2-2", "74.2(2)", "74.2", "definition", "the Act",
      "Where an amount is deemed by subsection 74.2(1), 75(2), section 75.1, "
      "or former s. 74(2) to be a taxable capital gain or allowable capital "
      "loss of an individual, (a) for sections 3 and 111 as they apply for "
      "sections 110.6 to 110.62 (lifetime capital gains exemption, named "
      "gaps), the portion reasonably relating to a disposition by another "
      "person is deemed to arise from a disposition by the individual, and "
      "(b) for sections 110.6 to 110.62, the property is deemed disposed of "
      "by the individual on the day disposed of by the other person.",
      ["An amount is deemed under subsection 74.2(1), 75(2), section 75.1, or "
       "former subsection 74(2) to be a taxable capital gain or allowable "
       "capital loss of the individual"],
      "Where an amount is deemed by subsection 74.2(1) or 75(2) or section "
      "75.1 of this Act",
      overrides=[
          E("deeming", "attributed gain or loss, as arising from disposition "
            "by the individual for ss. 3, 111, 110.6-110.62",
            "shall be deemed to arise from the disposition of that property "
            "by the individual in the year",
            "Paragraph 74.2(2)(a) preserves LCGE eligibility."),
          E("deeming", "date of disposition of attributed property, as the "
            "day the other person disposed of it",
            "that property shall be deemed to have been disposed of by the "
            "individual on the day on which it was disposed of by the other "
            "person",
            "Paragraph 74.2(2)(b) fixes the deemed disposition date.")
      ]),

    R("ITA-74.2-3", "74.2(3)", "74.2", "applicationGate",
      "a recipient and transferor jointly electing on an emigration "
      "disposition under paragraph 128.1(4)(b)",
      "Subsection 74.2(1) does not apply to an emigration disposition under "
      "paragraph 128.1(4)(b) (named gap) by a recipient unless the recipient "
      "and the individual jointly elect in their returns for the year of the "
      "recipient's first subsequent disposition that subsection 74.2(1) apply.",
      ["The disposition is an emigration disposition under paragraph "
       "128.1(4)(b)",
       "No joint election is filed by the recipient and the individual for "
       "the year of the first subsequent disposition"],
      "Subsection (1) does not apply to a disposition at any particular time "
      "(in this subsection referred to as the “emigration disposition”) under "
      "paragraph 128.1(4)(b)",
      overrides=[
          E("exception", "74.2(1)",
            "Subsection (1) does not apply to a disposition at any particular "
            "time",
            "Carves emigration deemed dispositions out of spousal capital "
            "gain attribution unless jointly elected.")
      ]),

    R("ITA-74.2-4", "74.2(4)", "74.2", "duty", "the Minister",
      "For applying subsection 74.2(3) and notwithstanding subsections 152(4) "
      "to (5) (named gap), any assessment of tax necessary to take a "
      "subsection 74.2(3) election into account shall be made, except that no "
      "such assessment shall affect (a) interest for any period before the "
      "filing-due date for the year of the first subsequent disposition, or "
      "(b) any penalty payable under the Act.",
      ["A joint election under subsection 74.2(3) is made"],
      "For the purpose of applying subsection (3) and notwithstanding "
      "subsections 152(4) to (5), any assessment of tax payable under this "
      "Act by the recipient or the individual referred to in subsection (1) "
      "shall be made that is necessary to take an election under subsection "
      "(3) into account",
      overrides=[
          E("notwithstanding", "subsections 152(4) to (5)",
            "notwithstanding subsections 152(4) to (5)",
            "Overrides normal reassessment periods to give effect to a "
            "subsection 74.2(3) election."),
          E("exception", "pre-filing-due-date interest and penalties",
            "except that no such assessment shall affect the computation of "
            "(a) interest payable under this Act to or by a taxpayer in "
            "respect of any period that is before the taxpayer’s filing-due "
            "date for the taxation year that includes the first time, after "
            "the particular time referred to in subsection (3), at which the "
            "recipient disposes of the property referred to in that "
            "subsection; or (b) any penalty payable under this Act",
            "Protects pre-disposition-year interest and penalties from "
            "retroactive adjustment.")
      ]),

    R("ITA-74.3-1", "74.3(1)", "74.3", "definition",
      "an individual who lent or transferred property to a trust in which a "
      "designated person is beneficially interested",
      "Where an individual lends or transfers property to a trust in which a "
      "designated person is beneficially interested: (a) for section 74.1, "
      "the designated person's income from the property is deemed to be the "
      "lesser of (i) the paragraph 12(1)(m) trust income inclusion and (ii) "
      "the designated person's pro-rata share among all designated persons of "
      "the trust's income from the lent/transferred or substituted property "
      "before s. 104(6)/(12) deductions; and (b) for section 74.2, the lesser "
      "of (i) the s. 104(21) designated taxable capital gain and (ii) the "
      "amount, if any, by which the trust's taxable capital gains from "
      "dispositions of lent/transferred or substituted property exceed its "
      "allowable capital losses from such dispositions (floored at zero) is "
      "deemed a taxable capital gain of the designated person from "
      "lent/transferred property. Carried in prose because paragraph (a)(ii) "
      "divides by a variable total.",
      ["Individual lent or transferred property to a trust",
       "Another individual who is a designated person in respect of the "
       "individual is beneficially interested in the trust at any time"],
      "Where an individual has lent or transferred property (in this section "
      "referred to as “lent or transferred property”), either directly or "
      "indirectly, by means of a trust or by any other means whatever, to a "
      "trust in which another individual who is at any time a designated "
      "person in respect of the individual is beneficially interested at any "
      "time, the following rules apply:",
      overrides=[
          E("deeming", "designated person's income from trust property for "
            "s. 74.1, as the lesser of s. 12(1)(m) inclusion and pro-rata "
            "trust property income",
            "the income of the designated person for a taxation year from the "
            "lent or transferred property shall be deemed to be an amount "
            "equal to the lesser of",
            "Paragraph 74.3(1)(a) quantifies trust income subject to "
            "section 74.1 attribution."),
          E("deeming", "designated person's taxable capital gain from trust "
            "property for s. 74.2, as the lesser of s. 104(21) designation "
            "and trust's net taxable capital gains",
            "shall be deemed to be a taxable capital gain of the designated "
            "person for the year from the disposition of property (other than "
            "listed personal property) that is lent or transferred property",
            "Paragraph 74.3(1)(b) quantifies trust capital gains subject to "
            "section 74.2 attribution.")
      ],
      defLinks=["ITA-74.3-2", "ITA-74.5-5"]),

    R("ITA-74.3-2", "74.3(2)", "74.3", "definition", "the Act",
      "In section 74.3, 'designated person', in respect of an individual, "
      "has the meaning assigned by subsection 74.5(5) (cross-reference "
      "definition).",
      [],
      "In this section, designated person , in respect of an individual, has "
      "the meaning assigned by subsection 74.5(5).",
      defLinks=["ITA-74.5-5"]),

    R("ITA-74.4-1-DP", "74.4(1)", "74.4", "definition", "the Act",
      "In section 74.4, 'designated person', in respect of an individual, "
      "has the meaning assigned by subsection 74.5(5) (cross-reference "
      "definition).",
      [],
      "designated person , in respect of an individual, has the meaning "
      "assigned by subsection 74.5(5);",
      defLinks=["ITA-74.5-5"]),

    R("ITA-74.4-1-EC", "74.4(1)", "74.4", "definition", "the Act",
      "In section 74.4, 'excluded consideration', at any time, means "
      "consideration received by an individual that is (a) indebtedness, (b) "
      "a share of the capital stock of a corporation, or (c) a right to "
      "receive indebtedness or a share of the capital stock of a corporation.",
      [],
      "excluded consideration , at any time, means consideration received by "
      "an individual that is (a) indebtedness, (b) a share of the capital "
      "stock of a corporation, or (c) a right to receive indebtedness or a "
      "share of the capital stock of a corporation."),

    R("ITA-74.4-2", "74.4(2)", "74.4", "definition",
      "an individual who transferred or lent property to a non-small-business "
      "corporation to reduce income and benefit a designated person",
      "Where an individual transfers or lends property to a corporation and "
      "one of the main purposes may reasonably be considered to be reducing "
      "the individual's income and benefiting a designated person, then for "
      "any period throughout which (a) the designated person would be a "
      "specified shareholder (reading s. 248(1) without paragraphs (a) and "
      "(d) and excluding small business corporations from related "
      "corporations), (b) the individual was resident in Canada, and (c) the "
      "corporation was not a small business corporation, the individual is "
      "deemed to have received as interest in the year the amount, if any, by "
      "which (d) interest on the outstanding amount at the prescribed rate "
      "exceeds the total of (e) actual interest received on the transfer/loan, "
      "(f) taxable dividends included under s. 82(1) or 90(1) (other than "
      "s. 84 deemed dividends) on excluded-consideration shares, and (g) "
      "taxable dividends included in the designated person's split income. "
      "The typed formula computes excess(prescribedInterest, interestReceived "
      "+ dividendsIncluded + splitIncomeDividends). 'One of the main "
      "purposes' is a judgment call; 'specified shareholder', 'small business "
      "corporation', and 'split income' are named gaps.",
      ["Individual transferred or lent property to a corporation",
       "One of the main purposes may reasonably be considered to be reducing "
       "the individual's income and benefiting a designated person",
       "Throughout the period: the designated person is a modified specified "
       "shareholder, the individual is resident in Canada, and the "
       "corporation is not a small business corporation"],
      "the individual shall be deemed to have received as interest in the "
      "year the amount, if any, by which",
      overrides=[
          E("deeming", "excess of prescribed-rate interest over actual "
            "interest, qualifying dividends, and split-income dividends, as "
            "interest received by the individual",
            "the individual shall be deemed to have received as interest in "
            "the year the amount, if any, by which",
            "Corporate attribution deemed interest inclusion.")
      ],
      formula={"excess": [
          {"var": "prescribedInterest"},
          {"add": [
              {"add": [{"var": "interestReceived"},
                       {"var": "dividendsIncluded"}]},
              {"var": "splitIncomeDividends"}
          ]}
      ]},
      defLinks=["ITA-74.4-1-DP", "ITA-74.4-1-EC", "ITA-74.4-3", "ITA-74.5-5"]),

    R("ITA-74.4-3", "74.4(3)", "74.4", "definition", "the Act",
      "For subsection 74.4(2), the 'outstanding amount' at a particular time "
      "is: (a) for a property transfer, the excess, if any, of the property's "
      "FMV at transfer over the FMV of non-excluded consideration received at "
      "transfer plus non-excluded consideration later received from the "
      "corporation or an arm's length person in exchange for excluded "
      "consideration; (b) for a loan, the excess, if any, of the loan's "
      "principal amount (or FMV of property lent) at loan time over the FMV "
      "of non-excluded repayments received. Carried in prose because of the "
      "two distinct branches (transfer vs loan).",
      [],
      "For the purposes of subsection 74.4(2), the outstanding amount of a "
      "transferred property or loan at a particular time is",
      defLinks=["ITA-74.4-1-EC"]),

    R("ITA-74.4-4", "74.4(4)", "74.4", "applicationGate",
      "an individual transferring or lending property to a corporation where "
      "the designated person's only interest is through a restricted trust",
      "For subsection 74.4(2), one of the main purposes of a transfer or loan "
      "to a corporation shall not be considered to be to benefit a designated "
      "person where (a) the designated person's only interest in the "
      "corporation is a beneficial interest in shares held by a trust, (b) "
      "the trust terms prohibit the designated person from receiving or "
      "obtaining use of trust income or capital while a designated person, "
      "and (c) the designated person has not received/used any trust income "
      "or capital and the trust made no s. 104(6)/(12) deduction in respect "
      "of that person while a designated person.",
      ["Designated person's only interest in the corporation is a beneficial "
       "interest in shares held by a trust",
       "Trust terms bar receipt or use of trust income or capital while a "
       "designated person",
       "No income or capital has been received/used and no s. 104(6)/(12) "
       "deduction made for the designated person"],
      "For the purposes of subsection 74.4(2), one of the main purposes of a "
      "transfer or loan by an individual to a corporation shall not be "
      "considered to be to benefit, either directly or indirectly, a "
      "designated person in respect of the individual, where",
      overrides=[
          E("exception", "74.4(2)",
            "one of the main purposes of a transfer or loan by an individual "
            "to a corporation shall not be considered to be to benefit, "
            "either directly or indirectly, a designated person in respect "
            "of the individual, where",
            "Safe harbour for restricted family trusts under corporate "
            "attribution.")
      ],
      defLinks=["ITA-74.4-1-DP", "ITA-74.5-5"]),

    R("ITA-74.5-1", "74.5(1)", "74.5", "applicationGate",
      "an individual transferring property for fair market value "
      "consideration",
      "Notwithstanding any other provision of the Act, subsections 74.1(1) "
      "and (2) and section 74.2 do not apply to income, gain or loss from "
      "transferred (or substituted) property if (a) FMV of transferred "
      "property did not exceed FMV of consideration received, (b) where "
      "consideration included indebtedness, interest was charged at least at "
      "the lesser of the prescribed rate and an arm's length rate at "
      "inception and paid within 30 days after the end of the particular year "
      "and every preceding year, and (c) for a spousal transfer, the "
      "transferor elected out of subsection 73(1) (named gap).",
      ["FMV of transferred property did not exceed FMV of consideration "
       "received",
       "If consideration included indebtedness, at least prescribed/arm's "
       "length interest charged and paid within 30 days after each year-end",
       "For spousal transfers, transferor elected not to have subsection "
       "73(1) apply"],
      "Notwithstanding any other provision of this Act, subsections 74.1(1) "
      "and (2) and section 74.2 do not apply to any income, gain or loss "
      "derived in a particular taxation year from transferred property or "
      "from property substituted therefor if",
      overrides=[
          E("notwithstanding", "any other provision of this Act",
            "Notwithstanding any other provision of this Act",
            "Fair-market-value transfer safe harbour overrides other "
            "provisions."),
          E("exception", "74.1(1)",
            "subsections 74.1(1) and (2) and section 74.2 do not apply",
            "Displaces spousal and minor income attribution and spousal "
            "capital gain attribution for FMV transfers."),
          E("exception", "74.1(2)",
            "subsections 74.1(1) and (2) and section 74.2 do not apply"),
          E("exception", "74.2(1)",
            "subsections 74.1(1) and (2) and section 74.2 do not apply")
      ],
      amounts=[["30 days after year-end interest payment deadline", 30, 1]]),

    R("ITA-74.5-2", "74.5(2)", "74.5", "applicationGate",
      "an individual making a loan at the prescribed rate with timely "
      "interest payment",
      "Notwithstanding any other provision of the Act, subsections 74.1(1) "
      "and (2) and section 74.2 do not apply to income, gain or loss from "
      "lent (or substituted) property if (a) interest was charged at least at "
      "the lesser of the prescribed rate and an arm's length rate when the "
      "loan was made, and (b)-(c) interest payable for the particular year "
      "and every preceding year was paid not later than 30 days after each "
      "year-end.",
      ["Interest charged at least at the lesser of prescribed rate and arm's "
       "length rate when the loan was made",
       "Interest payable for the particular year and every preceding year "
       "paid within 30 days after each year-end"],
      "Notwithstanding any other provision of this Act, subsections 74.1(1) "
      "and (2) and section 74.2 do not apply to any income, gain or loss "
      "derived in a particular taxation year from lent property or from "
      "property substituted therefor if",
      overrides=[
          E("notwithstanding", "any other provision of this Act",
            "Notwithstanding any other provision of this Act",
            "Prescribed-rate loan safe harbour overrides other provisions."),
          E("exception", "74.1(1)",
            "subsections 74.1(1) and (2) and section 74.2 do not apply",
            "Displaces spousal and minor attribution for qualifying "
            "prescribed-rate loans."),
          E("exception", "74.1(2)",
            "subsections 74.1(1) and (2) and section 74.2 do not apply"),
          E("exception", "74.2(1)",
            "subsections 74.1(1) and (2) and section 74.2 do not apply")
      ],
      amounts=[["30 days after year-end interest payment deadline", 30, 1]]),

    R("ITA-74.5-3", "74.5(3)", "74.5", "applicationGate",
      "spouses or common-law partners living separate and apart due to "
      "relationship breakdown",
      "Notwithstanding subsection 74.1(1) and section 74.2, where an "
      "individual lent or transferred property to or for a spouse or "
      "common-law partner (or a person who has since become one): (a) "
      "subsection 74.1(1) does not apply to income or "
      "loss for the period throughout which they live separate and apart due "
      "to marriage or common-law partnership breakdown; and (b) section 74.2 "
      "does not apply to a disposition during separation if a joint election "
      "is filed with the individual's return for that year or a preceding "
      "year.",
      ["Individual and spouse or common-law partner are living separate and "
       "apart by reason of breakdown of their marriage or common-law "
       "partnership",
       "For section 74.2, a joint election is filed with the individual's "
       "return for the disposition year or a preceding year"],
      "Notwithstanding subsection 74.1(1) and section 74.2, where an "
      "individual has lent or transferred property",
      overrides=[
          E("notwithstanding", "74.1(1)",
            "Notwithstanding subsection 74.1(1) and section 74.2",
            "Relationship breakdown ends spousal income attribution "
            "automatically and spousal capital gain attribution upon joint "
            "election."),
          E("notwithstanding", "74.2(1)",
            "Notwithstanding subsection 74.1(1) and section 74.2"),
          E("exception", "74.1(1)",
            "subsection 74.1(1) does not apply with respect to any income or "
            "loss",
            "Paragraph 74.5(3)(a) disapplies subsection 74.1(1) during "
            "separation."),
          E("exception", "74.2(1)",
            "section 74.2 does not apply to a disposition of the property",
            "Paragraph 74.5(3)(b) disapplies section 74.2 upon joint "
            "election.")
      ]),

    R("ITA-74.5-4", "74.5(4)", "74.5", "applicationGate",
      "an individual living separate and apart from a spouse or common-law "
      "partner",
      "No amount shall be included in computing an individual's income under "
      "subsection 74.4(2) in respect of a designated person who is the "
      "individual's spouse or common-law partner for any period throughout "
      "which they live separate and apart due to marriage or common-law "
      "partnership breakdown.",
      ["The designated person is the individual's spouse or common-law "
       "partner",
       "The individual is living separate and apart from the designated "
       "person due to breakdown of their marriage or common-law partnership"],
      "No amount shall be included in computing the income of an individual "
      "under subsection 74.4(2) in respect of a designated person in respect "
      "of the individual who is the spouse or common-law partner of the "
      "individual for any period throughout which the individual is living "
      "separate and apart from the designated person by reason of a breakdown "
      "of their marriage or common-law partnership.",
      overrides=[
          E("exception", "74.4(2)",
            "No amount shall be included in computing the income of an "
            "individual under subsection 74.4(2)",
            "Disapplies corporate attribution in respect of a separated "
            "spouse or common-law partner.")
      ],
      defLinks=["ITA-74.5-5"]),

    R("ITA-74.5-5", "74.5(5)", "74.5", "definition", "the Act",
      "For section 74.5 (and by cross-reference ss. 74.3 and 74.4), "
      "'designated person', in respect of an individual, means a person (a) "
      "who is the spouse or common-law partner of the individual, or (b) who "
      "is under 18 years of age and either (i) does not deal with the "
      "individual at arm's length or (ii) is the individual's niece or "
      "nephew.",
      [],
      "For the purposes of this section, designated person , in respect of an "
      "individual, means a person (a) who is the spouse or common-law partner "
      "of the individual; or (b) who is under 18 years of age",
      amounts=[["18 years of age threshold in designated person definition",
                18, 1]]),

    R("ITA-74.5-6", "74.5(6)", "74.5", "definition",
      "an individual engaging in a back-to-back loan or transfer through a "
      "third party",
      "Where an individual lends or transfers property to another person and "
      "that property (or substituted property) is lent or transferred by a "
      "third party to or for a specified person (or the original transfer/loan "
      "was on condition of such a third-party loan/transfer): (c) for "
      "sections 74.1 to 74.4, the third party's loan or transfer is deemed "
      "made by the individual to or for the specified person; and (d) for "
      "subsection 74.5(1), consideration received by the third party is "
      "deemed received by the individual.",
      ["Back-to-back or conditional loan/transfer via a third party to or "
       "for a specified person"],
      "Where an individual has lent or transferred property (a) to another "
      "person and that property, or property substituted therefor, is lent or "
      "transferred by any person (in this subsection referred to as a “third "
      "party”) directly or indirectly to or for the benefit of a specified "
      "person with respect to the individual",
      overrides=[
          E("deeming", "third-party back-to-back loan or transfer, as made "
            "by the individual for ss. 74.1-74.4",
            "the property lent or transferred by the third party shall be "
            "deemed to have been lent or transferred, as the case may be, by "
            "the individual to or for the benefit of the specified person",
            "Paragraph 74.5(6)(c) looks through back-to-back arrangements."),
          E("deeming", "consideration received by the third party, as "
            "received by the individual for s. 74.5(1)",
            "the consideration received by the third party for the transfer "
            "of the property shall be deemed to have been received by the "
            "individual",
            "Paragraph 74.5(6)(d) attributes third-party consideration for "
            "the FMV test.")
      ],
      defLinks=["ITA-74.5-8"]),

    R("ITA-74.5-7", "74.5(7)", "74.5", "definition",
      "an individual guaranteeing or undertaking to ensure repayment of a "
      "third-party loan to a specified person",
      "Where an individual is obligated (absolutely or contingently) to "
      "effect an undertaking, guarantee, covenant or agreement to ensure "
      "repayment of a third-party loan to or for a specified person or "
      "payment of interest thereon: (a) for sections 74.1 to 74.4, the "
      "third-party loan is deemed lent by the individual to or for the "
      "specified person; and (b) for paragraphs 74.5(2)(b) and (c), interest "
      "paid on the loan is deemed not to include interest paid by the "
      "individual to the third party.",
      ["Individual is absolutely or contingently obligated under a guarantee "
       "or undertaking for a third-party loan to or for a specified person"],
      "Where an individual is obligated, either absolutely or contingently, "
      "to effect any undertaking including any guarantee, covenant or "
      "agreement given to ensure the repayment, in whole or in part, of a "
      "loan made by any person",
      overrides=[
          E("deeming", "guaranteed third-party loan, as lent by the "
            "individual for ss. 74.1-74.4",
            "the property lent by the third party shall be deemed to have "
            "been lent by the individual to or for the benefit of the "
            "specified person",
            "Paragraph 74.5(7)(a) treats guaranteed loans as direct loans."),
          E("deeming", "interest paid by the guarantor individual, as not "
            "included in interest paid for s. 74.5(2)(b)-(c)",
            "the amount of interest that is paid in respect of the loan shall "
            "be deemed not to include any amount paid by the individual to "
            "the third party as interest on the loan",
            "Paragraph 74.5(7)(b) prevents the guarantor from paying the "
            "interest to satisfy the s. 74.5(2) safe harbour.")
      ],
      defLinks=["ITA-74.5-8"]),

    R("ITA-74.5-8", "74.5(8)", "74.5", "definition", "the Act",
      "For subsections 74.5(6) and (7), 'specified person', with respect to "
      "an individual, means (a) a designated person in respect of the "
      "individual, or (b) a corporation (other than a small business "
      "corporation) of which a designated person would be a specified "
      "shareholder if the s. 248(1) definition were read without paragraphs "
      "(a) and (d).",
      [],
      "For the purposes of subsections 74.5(6) and (7), specified person , "
      "with respect to an individual, means (a) a designated person in "
      "respect of the individual; or (b) a corporation, other than a small "
      "business corporation",
      defLinks=["ITA-74.5-5"]),

    R("ITA-74.5-9", "74.5(9)", "74.5", "definition", "the Act",
      "Where a taxpayer lends or transfers property directly or indirectly to "
      "a trust in which another taxpayer is beneficially interested, the "
      "taxpayer is deemed, for section 74.5 and sections 74.1 to 74.4, to "
      "have lent or transferred the property to or for the benefit of the "
      "other taxpayer.",
      ["Taxpayer lent or transferred property to a trust in which another "
       "taxpayer is beneficially interested"],
      "Where a taxpayer has lent or transferred property, either directly or "
      "indirectly, by means of a trust or by any other means whatever, to a "
      "trust in which another taxpayer is beneficially interested, the "
      "taxpayer shall, for the purposes of this section and sections 74.1 to "
      "74.4, be deemed to have lent or transferred the property, as the case "
      "may be, to or for the benefit of the other taxpayer.",
      overrides=[
          E("deeming", "transfer or loan to a trust, as a transfer or loan to "
            "or for the benefit of any beneficially interested taxpayer",
            "be deemed to have lent or transferred the property, as the case "
            "may be, to or for the benefit of the other taxpayer",
            "Looks through trusts for all of sections 74.1 to 74.5.")
      ]),

    R("ITA-74.5-11", "74.5(11)", "74.5", "applicationGate",
      "a taxpayer undertaking an artificial transfer or loan to exploit "
      "attribution for tax reduction",
      "Notwithstanding any other provision of the Act, sections 74.1 to 74.4 "
      "do not apply to a transfer or loan of property where it may reasonably "
      "be concluded that one of the main reasons for the transfer or loan was "
      "to reduce the amount of tax payable under Part I on income and gains "
      "from the property or substituted property (anti-reverse-attribution "
      "rule). 'One of the main reasons' is a judgment call (named gap).",
      ["It may reasonably be concluded that one of the main reasons for the "
       "transfer or loan was to reduce Part I tax on the property's income "
       "and gains"],
      "Notwithstanding any other provision of this Act, sections 74.1 to 74.4 "
      "do not apply to a transfer or loan of property where it may reasonably "
      "be concluded that one of the main reasons for the transfer or loan was "
      "to reduce the amount of tax that would, but for this subsection, be "
      "payable under this Part on the income and gains derived from the "
      "property or from property substituted therefor.",
      overrides=[
          E("notwithstanding", "any other provision of this Act",
            "Notwithstanding any other provision of this Act",
            "Blocks taxpayers from deliberately triggering attribution to "
            "shift losses or income to a lower-bracket transferor."),
          E("exception", "74.1(1)",
            "sections 74.1 to 74.4 do not apply to a transfer or loan of "
            "property where",
            "Disapplies sections 74.1 to 74.4 where reverse attribution is "
            "tax-motivated."),
          E("exception", "74.1(2)",
            "sections 74.1 to 74.4 do not apply to a transfer or loan of "
            "property where"),
          E("exception", "74.2(1)",
            "sections 74.1 to 74.4 do not apply to a transfer or loan of "
            "property where"),
          E("exception", "74.3(1)",
            "sections 74.1 to 74.4 do not apply to a transfer or loan of "
            "property where"),
          E("exception", "74.4(2)",
            "sections 74.1 to 74.4 do not apply to a transfer or loan of "
            "property where")
      ]),

    R("ITA-74.5-12", "74.5(12)", "74.5", "applicationGate",
      "an individual transferring property for spousal RRSP, RDSP, deductible "
      "payments, or spousal TFSA/FHSA",
      "Sections 74.1, 74.2 and 74.3 do not apply to a transfer by an "
      "individual of property (a) as a deductible spousal RRSP premium, "
      "(a.2) as an RDSP contribution, (b) as an amount paid to a spouse, "
      "common-law partner, related minor, or niece/nephew under 18 that is "
      "deductible to the individual and included in the recipient's income, "
      "or (c) to a spouse or common-law partner while held in a TFSA or FHSA "
      "without an excess TFSA/FHSA amount at contribution (s. 207.01(1), "
      "named gap). Paragraphs (a.1) and (d) are repealed.",
      ["Transfer falls within paragraph (a), (a.2), (b), or (c)"],
      "Sections 74.1, 74.2 and 74.3 do not apply in respect of a transfer by "
      "an individual of property",
      overrides=[
          E("exception", "74.1(1)",
            "Sections 74.1, 74.2 and 74.3 do not apply in respect of a "
            "transfer by an individual of property",
            "Carves out registered-plan and deductible/includible transfers "
            "from sections 74.1 to 74.3."),
          E("exception", "74.1(2)",
            "Sections 74.1, 74.2 and 74.3 do not apply in respect of a "
            "transfer by an individual of property"),
          E("exception", "74.2(1)",
            "Sections 74.1, 74.2 and 74.3 do not apply in respect of a "
            "transfer by an individual of property"),
          E("exception", "74.3(1)",
            "Sections 74.1, 74.2 and 74.3 do not apply in respect of a "
            "transfer by an individual of property")
      ],
      amounts=[["18 years of age threshold in paragraph (b)", 18, 1]]),

    R("ITA-74.5-13", "74.5(13)", "74.5", "applicationGate",
      "a specified individual whose amount is included in split income",
      "Subsections 74.1(1) and (2), 74.3(1) and 75(2) (and former s. 74) do "
      "not apply to any amount included in computing a specified individual's "
      "split income for a taxation year (s. 120.4 TOSI takes precedence; "
      "'specified individual' and 'split income' are named gaps).",
      ["The amount is included in computing a specified individual's split "
       "income for a taxation year"],
      "Subsections 74.1(1) and (2), 74.3(1) and 75(2) of this Act and section "
      "74 of the Income Tax Act , chapter 148 of the Revised Statutes of "
      "Canada, 1952, do not apply to any amount that is included in computing "
      "a specified individual’s split income for a taxation year.",
      overrides=[
          E("exception", "74.1(1)",
            "Subsections 74.1(1) and (2), 74.3(1) and 75(2) of this Act and "
            "section 74 of the Income Tax Act , chapter 148 of the Revised "
            "Statutes of Canada, 1952, do not apply",
            "TOSI (s. 120.4) displaces attribution rules on split income."),
          E("exception", "74.1(2)",
            "Subsections 74.1(1) and (2), 74.3(1) and 75(2) of this Act and "
            "section 74 of the Income Tax Act , chapter 148 of the Revised "
            "Statutes of Canada, 1952, do not apply"),
          E("exception", "74.3(1)",
            "Subsections 74.1(1) and (2), 74.3(1) and 75(2) of this Act and "
            "section 74 of the Income Tax Act , chapter 148 of the Revised "
            "Statutes of Canada, 1952, do not apply"),
          E("exception", "75(2)",
            "Subsections 74.1(1) and (2), 74.3(1) and 75(2) of this Act and "
            "section 74 of the Income Tax Act , chapter 148 of the Revised "
            "Statutes of Canada, 1952, do not apply"),
          E("exception", "section 74 of the Income Tax Act, chapter 148 of "
            "the Revised Statutes of Canada, 1952",
            "Subsections 74.1(1) and (2), 74.3(1) and 75(2) of this Act and "
            "section 74 of the Income Tax Act , chapter 148 of the Revised "
            "Statutes of Canada, 1952, do not apply")
      ]),

    # =========================================================================
    # PART I SPECIFIC ANTI-AVOIDANCE RULES: SECTION 103 (PARTNERSHIP ALLOCATION)
    # =========================================================================
    R("ITA-103-1", "103(1)", "103", "definition",
      "members of a partnership agreeing to a tax-motivated allocation",
      "Where partnership members agree to share any partnership income, loss, "
      "or other relevant amount in a specified proportion, and the principal "
      "reason for the agreement may reasonably be considered to be the "
      "reduction or postponement of tax payable under the Act, each member's "
      "share is the amount that is reasonable having regard to all the "
      "circumstances (including profit and loss sharing proportions from "
      "other sources or places). 'Principal reason' and 'reasonable' are "
      "judgment calls (named gaps).",
      ["Members of a partnership agreed to share income, loss, or another "
       "tax-relevant amount in a specified proportion",
       "The principal reason for the agreement may reasonably be considered "
       "to be the reduction or postponement of tax payable under the Act"],
      "the share of each member of the partnership in the income or loss, as "
      "the case may be, or in that other amount, is the amount that is "
      "reasonable having regard to all the circumstances including the "
      "proportions in which the members have agreed to share profits and "
      "losses of the partnership from other sources or from sources in other "
      "places.",
      defLinks=["ITA-103-2"]),

    R("ITA-103-1-1", "103(1.1)", "103", "definition",
      "non-arm's length members of a partnership agreeing to an unreasonable "
      "allocation",
      "Where two or more non-arm's length members of a partnership agree to "
      "share partnership income, loss, or another tax-relevant amount, and "
      "any member's share is not reasonable having regard to capital invested, "
      "work performed, or other relevant factors, that share is deemed, "
      "notwithstanding any agreement, to be the amount that is reasonable in "
      "the circumstances. 'Reasonable in the circumstances' is a judgment "
      "call (named gap).",
      ["Two or more members of a partnership do not deal at arm's length",
       "The agreed share is not reasonable having regard to capital invested, "
       "work performed, or other relevant factors"],
      "that share shall, notwithstanding any agreement, be deemed to be the "
      "amount that is reasonable in the circumstances.",
      overrides=[
          E("notwithstanding", "any partnership sharing agreement",
            "notwithstanding any agreement",
            "Overrides the partnership agreement where a non-arm's length "
            "allocation is unreasonable."),
          E("deeming", "unreasonable non-arm's length partnership share, as "
            "the reasonable amount",
            "be deemed to be the amount that is reasonable in the "
            "circumstances",
            "Reallocates partnership income/loss to a reasonable share.")
      ]),

    R("ITA-103-2", "103(2)", "103", "definition", "the Act",
      "For section 103, the word 'losses' when used in the expression "
      "'profits and losses' means losses determined without reference to "
      "other provisions of the Act.",
      [],
      "For the purposes of this section, the word losses when used in the "
      "expression “profits and losses” means losses determined without "
      "reference to other provisions of this Act."),
]

KINDS = {"duty", "prohibition", "permission", "power", "definition",
         "penalty", "exemption", "applicationGate", "saving"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty",
          "exception", "deeming"}
VARS = {"a", "b", "c", "proceeds", "fmv", "prescribedInterest",
        "interestReceived", "dividendsIncluded", "splitIncomeDividends"}

COMBOS = [
    ("ITA-245-4", "245(2)", "subjectTo"),
    ("ITA-245-5-2", "245(5.1)", "exception"),
    ("ITA-246-2", "246(1)", "exception"),
    ("ITA-56-4-2", "56(4.1)", "exception"),
    ("ITA-69-1-1", "69(1)", "exception"),
    ("ITA-74.5-1", "74.1(1)", "exception"),
    ("ITA-74.5-2", "74.2(1)", "exception"),
    ("ITA-74.5-3", "74.1(1)", "notwithstanding"),
    ("ITA-74.5-11", "74.4(2)", "exception"),
    ("ITA-74.5-13", "74.3(1)", "exception"),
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

/-- The s. 245(5.1) GAAR penalty: (A + B) x 25% - C. -/
def gaarPenalty (a b c : Amount) : Amount :=
  evalExpr [("a", a), ("b", b), ("c", c)] (ruleFormula rule_ITA_245_5_1)

/-- The s. 69(1.2) deemed proceeds: greater of actual proceeds and
    unencumbered fair market value. -/
def deemedProceeds6912 (proceeds fmv : Amount) : Amount :=
  evalExpr [("proceeds", proceeds), ("fmv", fmv)]
    (ruleFormula rule_ITA_69_1_2)

/-- The s. 74.4(2) corporate attribution deemed interest: excess of
    prescribed-rate interest over actual interest, qualifying dividends,
    and split-income dividends. -/
def corpAttribInterest (prescribedInterest interestReceived
    dividendsIncluded splitIncomeDividends : Amount) : Amount :=
  evalExpr [("prescribedInterest", prescribedInterest),
            ("interestReceived", interestReceived),
            ("dividendsIncluded", dividendsIncluded),
            ("splitIncomeDividends", splitIncomeDividends)]
    (ruleFormula rule_ITA_74_4_2)
'''

GOLDEN = [
    # s. 245(5.1) GAAR penalty: (A + B) x 25% - C
    ("golden_gaar_penalty_basic",
     "amountEq (gaarPenalty (d 100000) (d 20000) (d 0)) (d 30000) = true"),
    ("golden_gaar_penalty_with_163_2_offset",
     "amountEq (gaarPenalty (d 100000) (d 20000) (d 10000)) (d 20000) = true"),
    ("golden_gaar_penalty_exact_offset_zero",
     "amountEq (gaarPenalty (d 100000) (d 20000) (d 30000)) (d 0) = true"),
    ("golden_gaar_penalty_zero_inputs",
     "amountEq (gaarPenalty (d 0) (d 0) (d 0)) (d 0) = true"),
    # s. 69(1.2) deemed proceeds: greater(proceeds, fmv)
    ("golden_69_1_2_fmv_binds",
     "amountEq (deemedProceeds6912 (d 400000) (d 550000)) (d 550000) = true"),
    ("golden_69_1_2_proceeds_binds",
     "amountEq (deemedProceeds6912 (d 600000) (d 550000)) (d 600000) = true"),
    ("golden_69_1_2_equal_boundary",
     "amountEq (deemedProceeds6912 (d 550000) (d 550000)) (d 550000) = true"),
    # s. 74.4(2) corporate attribution deemed interest
    ("golden_74_4_2_positive",
     "amountEq (corpAttribInterest (d 25000) (d 5000) (d 8000) (d 0)) "
     "(d 12000) = true"),
    ("golden_74_4_2_exact_offset_zero",
     "amountEq (corpAttribInterest (d 25000) (d 5000) (d 10000) (d 10000)) "
     "(d 0) = true"),
    ("golden_74_4_2_floored_at_zero",
     "amountEq (corpAttribInterest (d 25000) (d 10000) (d 10000) (d 10000)) "
     "(d 0) = true"),
]

INTERACTIONS = [
    # Worked Fact Pattern 1: undisclosed GAAR transaction (A=100k, B=20k, C=10k)
    ("fp1_gaar_penalty_gross",
     "amountEq (gaarPenalty (d 100000) (d 20000) (d 0)) (d 30000) = true"),
    ("fp1_gaar_penalty_net_after_163_2",
     "amountEq (gaarPenalty (d 100000) (d 20000) (d 10000)) (d 20000) = true"),
    # Worked Fact Pattern 2: corporate attribution ($500k loan @ 5% = $25k)
    ("fp2_corp_attrib_net",
     "amountEq (corpAttribInterest (d 25000) (d 5000) (d 8000) (d 0)) "
     "(d 12000) = true"),
    ("fp2_corp_attrib_eliminated_by_tosi_dividends",
     "amountEq (corpAttribInterest (d 25000) (d 5000) (d 8000) (d 15000)) "
     "(d 0) = true"),
]


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_ita-anti-avoidance.py from its "
                 "encoded rule data. Do not edit by hand.")
    lines.append("-- Income Tax Act (I-3.3): rules slice, anti-avoidance "
                 "(Part XVI ss. 245-246 in full,")
    lines.append("-- s. 248(10), and Part I specific anti-avoidance rules "
                 "ss. 56(4.1)-(4.3), 67, 68, 69, 74.1-74.5, 103).")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("open CaLaw.Rules")
    lines.append("")
    lines.append("namespace CaLaw.Rules.AntiAvoidance")
    lines.append("")
    lines.append(f"def sectionLabels : List String := "
                 f"[{', '.join(lean_str(x) for x in labels)}]")
    lines.append("")
    lines.append(f"def definitionIds : List String := "
                 f"[{', '.join(lean_str(x) for x in definition_ids)}]")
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
    lines.append("end CaLaw.Rules.AntiAvoidance")
    lines.append("")
    lines.append("namespace CaLaw.Rules")
    lines.append(f"export CaLaw.Rules.AntiAvoidance "
                 f"({' '.join(names)})")
    lines.append("end CaLaw.Rules")
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return len(lines)


def main():
    cache = json.load(open(CACHE, encoding="utf-8"))
    acts = {inst["chapter"]: inst for inst in cache["en-acts"]}
    inst = acts["I-3.3"]
    labels = [s["label"] for s in inst["sections"] if s["ctx"] == "body"]
    texts = section_texts(os.path.join(XML_DIR, inst["file"]))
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
            failures.append(
                f"{r['id']}: section {r['section']} not in structural layer")
        text = texts.get(r["section"])
        if text is None:
            failures.append(f"{r['id']}: no XML text for s. {r['section']}")
            continue
        if r["quote"] not in text:
            failures.append(
                f"{r['id']}: quote is not a verbatim substring of "
                f"s. {r['section']} text")
        for o in r["overrides"]:
            if o["kind"] not in OKINDS:
                failures.append(f"{r['id']}: bad override kind {o['kind']}")
            if o["words"] not in text:
                failures.append(
                    f"{r['id']}: override words for target {o['target']} "
                    f"not a verbatim substring of s. {r['section']} text")
            o["targetEncoded"] = o["target"] in provisions
        for link in r["defLinks"]:
            if link not in definition_ids:
                failures.append(
                    f"{r['id']}: defLink {link} is not an encoded "
                    f"definition rule")
        if r["formula"] is not None:
            check_expr(r["formula"], r["id"], failures)
        for a in r["amounts"]:
            if len(a) != 3 or not isinstance(a[1], int) \
                    or not isinstance(a[2], int) or a[2] <= 0:
                failures.append(f"{r['id']}: bad amounts entry {a!r}")
    os.makedirs(os.path.dirname(SLICE), exist_ok=True)
    render(rules, labels, definition_ids, SLICE)
    with open(JSON_OUT, "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=1, ensure_ascii=False)
    total_edges = sum(len(r["overrides"]) for r in rules)
    encoded_edges = sum(1 for r in rules for o in r["overrides"]
                        if o["targetEncoded"])
    unencoded_edges = total_edges - encoded_edges
    print(f"I-3.3 anti-avoidance regime: {len(rules)} rules, "
          f"{total_edges} override edges ({encoded_edges} encoded, "
          f"{unencoded_edges} unencoded), "
          f"{sum(len(r['defLinks']) for r in rules)} definition links, "
          f"rendered AntiAvoidance.lean")
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words, section, defLink and formula "
          "checks pass")


if __name__ == "__main__":
    main()
