#!/usr/bin/env python3
"""Rules block bia-property-exemptions: Bankruptcy and Insolvency Act
(B-3), Part IV, ss. 67 to 101.2 (the property of the bankrupt and what
it does not comprise, assignments of wages, the stays of proceedings,
the vesting of property in the trustee and its protection, rights of
persons claiming property, the special securities for farmers,
fishermen, aquaculturists, unpaid wages and pension contributions and
unpaid suppliers of perishables, Crown claims, preferences, transfers
at undervalue, protected transactions and dividends and redemptions).

s. 68 is encoded by block bia-surplus-income and is left out. Repeal
placeholders (ss. 89-90, 91, 92-93, 94, 100, 101.2) carry no rule.

Typed formulas: s. 81.3(1) and (3) (the $2,000 and $1,000 wage and
disbursement securities), s. 81.4(1) and (3) (the same in a
receivership) and s. 96(1) (the payment order measure).

This tool is the checker and the renderer, not the encoder. Same
checks and rendering as tools/rules_bia-property-exemptions.py. It renders
CaLaw/Rules/BiaPropertyExemptions.lean and writes
results/bia-property-exemptions-rules.json.

Run: python3 tools/rules_bia-property-exemptions.py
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
CHAPTER = "B-3"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "BiaPropertyExemptions.lean")
JSON_OUT = os.path.join(ROOT, "results", "bia-property-exemptions-rules.json")

def E(kind, target, words, note=""):
    """An override edge; targetEncoded is computed by main()."""
    return {"kind": kind, "target": target, "targetEncoded": False,
            "words": words, "note": note}


def R(id, provision, section, kind, actor, statement, conditions, quote,
      overrides=(), amounts=(), defLinks=(), formula=None):
    return {"id": id, "provision": provision, "section": section,
            "kind": kind, "actor": actor, "statement": statement,
            "conditions": list(conditions), "overrides": list(overrides),
            "quote": quote, "formula": formula,
            "amounts": [list(a) for a in amounts],
            "defLinks": list(defLinks)}



DIBE = " The date of the initial bankruptcy event (s. 2) is not encoded."
ARM = " Arm's length (s. 4) is not encoded."
PRESC = " What is prescribed (General Rules) is not encoded."
LIAB = (" The measure is typed as lesser(claimAmount, amountRealized), where "
        "claimAmount is the claim or amounts the security covers (the "
        "secured part, not the gross claim): the liability is that secured "
        "claim, capped at the amount realized.")

DATA = []

# ==== DATA CHUNKS (appended below) ====



# ---------------- s. 67 ----------------
DATA += [
    R("BIA-67-1", "67(1)", "67", "definition", "the Act",
      "Section 67(1) fixes the property of a bankrupt divisible among the "
      "creditors: it does not comprise the classes in paragraphs (a) to "
      "(b.3), but it does comprise the property and powers in paragraphs "
      "(c) and (d). Carried as a definition of the divisible estate; each "
      "paragraph is its own rule.",
      ["The person is a bankrupt"],
      "The property of a bankrupt divisible among his creditors shall not "
      "comprise"),
    R("BIA-67-1-a", "67(1)(a)", "67", "exemption", "the Act",
      "Property the bankrupt holds in trust for any other person is not "
      "part of the property divisible among the creditors.",
      ["The property is held by the bankrupt in trust for another person"],
      "property held by the bankrupt in trust for any other person;"),
    R("BIA-67-1-b", "67(1)(b)", "67", "exemption", "the Act",
      "Property that, as against the bankrupt, is exempt from execution or "
      "seizure under the laws of the province where the property is "
      "situated and the bankrupt resides is not part of the divisible "
      "property. The provincial exemption laws are an input outside the "
      "Act and are not encoded.",
      ["The property is exempt from execution or seizure as against the "
       "bankrupt under laws applicable in the province",
       "The property is situated in that province",
       "The bankrupt resides in that province"],
      "any property that as against the bankrupt is exempt from execution "
      "or seizure under any laws applicable in the province within which "
      "the property is situated and within which the bankrupt resides;"),
    R("BIA-67-1-b.1", "67(1)(b.1)", "67", "exemption", "the Act",
      "Goods and services tax credit payments made to the bankrupt in "
      "prescribed circumstances, other than property already caught by "
      "paragraph (a) or (b), are not part of the divisible property." + PRESC,
      ["The payment is a goods and services tax credit payment",
       "The payment is made to the bankrupt in prescribed circumstances",
       "The payment is not property referred to in paragraph (a) or (b)"],
      "goods and services tax credit payments that are made in prescribed "
      "circumstances to the bankrupt",
      [E("exception", "67(1)(a)",
         "that are not property referred to in paragraph (a) or (b)",
         "Keeps the paragraphs from overlapping: property already excluded "
         "by (a) or (b) is excluded there, not here."),
       E("exception", "67(1)(b)",
         "that are not property referred to in paragraph (a) or (b)")]),
    R("BIA-67-1-b.2", "67(1)(b.2)", "67", "exemption", "the Act",
      "Prescribed payments relating to the essential needs of an "
      "individual, made to the bankrupt in prescribed circumstances, other "
      "than property already caught by paragraph (a) or (b), are not part "
      "of the divisible property." + PRESC,
      ["The payment is a prescribed payment relating to the essential "
       "needs of an individual",
       "The payment is made to the bankrupt in prescribed circumstances",
       "The payment is not property referred to in paragraph (a) or (b)"],
      "prescribed payments relating to the essential needs of an "
      "individual that are made in prescribed circumstances to the bankrupt",
      [E("exception", "67(1)(a)",
         "that are not property referred to in paragraph (a) or (b); or",
         "Same non-overlap words as in paragraph (b.1)."),
       E("exception", "67(1)(b)",
         "that are not property referred to in paragraph (a) or (b); or")]),
    R("BIA-67-1-b.3", "67(1)(b.3)", "67", "exemption", "the Act",
      "Property in a registered retirement savings plan, a registered "
      "retirement income fund or a registered disability savings plan (as "
      "the Income Tax Act defines them) or in a prescribed plan is not part "
      "of the divisible property, other than property contributed to the "
      "plan or fund in the 12 months before the date of bankruptcy. The "
      "carve-out identifies property rather than computing an amount, so "
      "no typed formula is carried. The plan definitions in the Income Tax "
      "Act are not encoded." + PRESC,
      ["The property is in an RRSP, a RRIF or an RDSP as defined in the "
       "Income Tax Act, or in a prescribed plan",
       "The property was not contributed to the plan or fund in the 12 "
       "months before the date of bankruptcy"],
      "property in a registered retirement savings plan , a registered "
      "retirement income fund or a registered disability savings plan , as "
      "those expressions are defined in the Income Tax Act , or in any "
      "prescribed plan, other than property contributed to any such plan or "
      "fund in the 12 months before the date of bankruptcy",
      [E("forGreaterCertainty", "67(1)(b)",
         "without restricting the generality of paragraph (b)",
         "The registered plan exemption adds to the provincial exemption in "
         "paragraph (b) and does not narrow it.")],
      amounts=[("look-back period for contributions, months", 12, 1)]),
    R("BIA-67-1-c", "67(1)(c)", "67", "definition", "the Act",
      "The divisible property comprises all property of the bankrupt, "
      "wherever situated, at the date of the bankruptcy or acquired by or "
      "devolving on the bankrupt before discharge, including any Income Tax "
      "Act refund for the year (calendar year, or the bankrupt's fiscal year "
      "if different) in which the person became bankrupt, except the "
      "portions in subparagraphs (i) and (ii).",
      ["Property of the bankrupt at the date of the bankruptcy, wherever "
       "situated, or property acquired by or devolving on the bankrupt "
       "before discharge",
       "Includes the income tax refund for the year of the bankruptcy"],
      "all property wherever situated of the bankrupt at the date of the "
      "bankruptcy or that may be acquired by or devolve on the bankrupt "
      "before their discharge",
      [E("exception", "67(1)(c)(i)", "except the portion that",
         "The portions in (c)(i) and (c)(ii) are taken out of the property "
         "the paragraph brings in."),
       E("exception", "67(1)(c)(ii)", "except the portion that")]),
    R("BIA-67-1-c-i", "67(1)(c)(i)", "67", "exemption", "the Act",
      "The portion of the property in paragraph (c) that is not subject to "
      "the operation of the Act is not part of the divisible property.",
      ["The portion is not subject to the operation of this Act"],
      "is not subject to the operation of this Act, or"),
    R("BIA-67-1-c-ii", "67(1)(c)(ii)", "67", "exemption", "the Act",
      "Where the bankrupt is the judgment debtor named in a garnishee "
      "summons served on Her Majesty under the Family Orders and Agreements "
      "Enforcement Assistance Act, the garnishable money payable to the "
      "bankrupt and to be paid under the summons is not part of the "
      "divisible property. That Act is not encoded.",
      ["The bankrupt is the judgment debtor named in a garnishee summons "
       "served on Her Majesty under the Family Orders and Agreements "
       "Enforcement Assistance Act",
       "The money is garnishable, payable to the bankrupt, and to be paid "
       "under the garnishee summons"],
      "is garnishable money that is payable to the bankrupt and is to be "
      "paid under the garnishee summons"),
    R("BIA-67-1-d", "67(1)(d)", "67", "definition", "the Act",
      "The divisible property comprises the powers in, over or in respect "
      "of the property that the bankrupt might have exercised for the "
      "bankrupt's own benefit.",
      ["A power the bankrupt might have exercised for the bankrupt's own "
       "benefit in, over or in respect of the property"],
      "such powers in or over or in respect of the property as might have "
      "been exercised by the bankrupt for his own benefit."),
    R("BIA-67-2", "67(2)", "67", "definition", "the Act",
      "For paragraph 67(1)(a), property of a bankrupt is not regarded as "
      "held in trust for Her Majesty merely because federal or provincial "
      "legislation deems it so held; it is so regarded only if it would be "
      "in the absence of that statutory provision. Subject to subsection "
      "67(3).",
      ["A federal or provincial provision deems the property to be held in "
       "trust for Her Majesty",
       "The property would not be regarded as held in trust absent that "
       "statutory provision"],
      "property of a bankrupt shall not be regarded as held in trust for "
      "Her Majesty for the purpose of paragraph",
      [E("subjectTo", "67(3)", "Subject to subsection (3)",
         "The source-deduction deemed trusts in subsection (3) survive."),
       E("notwithstanding",
         "any provision in federal or provincial legislation that has the "
         "effect of deeming property to be held in trust for Her Majesty",
         "notwithstanding any provision in federal or provincial "
         "legislation that has the effect of deeming property to be held in "
         "trust for Her Majesty",
         "The target is legislation outside the Act."),
       E("exception", "67(1)(a)",
         "shall not be regarded as held in trust for Her Majesty for the "
         "purpose of paragraph",
         "Narrows the trust exclusion in 67(1)(a) for statutory Crown "
         "trusts.")]),
    R("BIA-67-3", "67(3)", "67", "definition", "the Act",
      "Subsection 67(2) does not apply to amounts deemed held in trust "
      "under ITA 227(4) or (4.1), CPP 23(3) or (4) or EI Act 86(2) or (2.1) "
      "(the federal provisions), nor to amounts deemed held in trust under a "
      "provincial law whose sole purpose is to ensure remittance of amounts "
      "deducted or withheld under a provincial law, where paragraph (a) or "
      "(b) is met; such a provincial deemed trust has the same effect and "
      "scope against any creditor, however secured, as the corresponding "
      "federal provision. The federal provisions are outside the Act and "
      "not encoded.",
      ["The amounts are deemed held in trust under a federal provision, or "
       "under a provincial law meeting paragraph (a) or (b)"],
      "does not apply in respect of amounts deemed to be held in trust "
      "under subsection",
      [E("exception", "67(2)", "does not apply in respect of amounts "
         "deemed to be held in trust under subsection",
         "Carries the saving of the source-deduction deemed trusts from "
         "subsection (2)."),
       E("deeming", "a provincial deemed trust",
         "deemed to have the same effect and scope against any creditor, "
         "however secured, as the corresponding federal provision",
         "Deems the provincial trust provision equal in effect to the "
         "federal one."),
       E("notwithstanding", "any Act of Canada or of a province or any "
         "other law", "notwithstanding any Act of Canada or of a province "
         "or any other law")]),
    R("BIA-67-3-a", "67(3)(a)", "67", "definition", "the Act",
      "First provincial branch: the provincial law imposes a tax similar to "
      "the Income Tax Act tax and the amounts deducted or withheld are of "
      "the same nature as those in ITA 227(4) or (4.1).",
      ["The provincial law imposes a tax similar in nature to the Income "
       "Tax Act tax",
       "The amounts deducted or withheld are of the same nature as those in "
       "ITA 227(4) or (4.1)"],
      "that law of the province imposes a tax similar in nature to the tax "
      "imposed under the Income Tax Act"),
    R("BIA-67-3-b", "67(3)(b)", "67", "definition", "the Act",
      "Second provincial branch: the province provides a comprehensive "
      "pension plan, its law establishes a provincial pension plan (both as "
      "defined in CPP 3(1)), and the amounts are of the same nature as "
      "those in CPP 23(3) or (4). The CPP definitions are not encoded.",
      ["The province is a province providing a comprehensive pension plan "
       "(CPP 3(1))",
       "The provincial law establishes a provincial pension plan (CPP 3(1))",
       "The amounts are of the same nature as those in CPP 23(3) or (4)"],
      "the province is a province providing a comprehensive pension plan as "
      "defined in subsection 3"),
]

# ---------------- s. 68.1 ----------------
DATA += [
    R("BIA-68.1-1", "68.1(1)", "68.1", "definition", "the Act",
      "An assignment of existing or future wages made by a debtor before "
      "becoming bankrupt has no effect on wages earned after the "
      "bankruptcy.",
      ["The assignment of wages was made before the debtor became bankrupt",
       "The wages were earned after the bankruptcy"],
      "An assignment of existing or future wages made by a debtor before "
      "the debtor became bankrupt is of no effect in respect of wages "
      "earned after the bankruptcy."),
    R("BIA-68.1-2", "68.1(2)", "68.1", "definition", "the Act",
      "An assignment by an individual debtor, made before bankruptcy, of "
      "existing or future amounts receivable for services (payment, "
      "commission or professional fees) has no effect on such amounts "
      "earned or generated after the bankruptcy.",
      ["The debtor is an individual",
       "The assignment was made before the debtor became bankrupt",
       "The amounts were earned or generated after the bankruptcy"],
      "is of no effect in respect of such amounts earned or generated after "
      "the bankruptcy."),
]


# ---------------- s. 69: stay on a notice of intention ----------------
NOI = ("The stay runs from the filing of a notice of intention under "
       "section 50.4 until a proposal is filed under subsection 62(1) or "
       "the insolvent person becomes bankrupt.")
CROWN = (" ITA 224(1.2) and the CPP and EI Act collection provisions are "
         "outside the Act and not encoded.")
DATA += [
    R("BIA-69-1", "69(1)", "69", "applicationGate", "the Act",
      "On the filing of a notice of intention under section 50.4 by an "
      "insolvent person, the stays in paragraphs (a) to (d) apply. " + NOI +
      " Each paragraph is its own rule.",
      ["A notice of intention under section 50.4 has been filed by an "
       "insolvent person",
       "No proposal has yet been filed under subsection 62(1) and the "
       "insolvent person is not bankrupt"],
      "on the filing of a notice of intention under section 50.4 by an "
      "insolvent person,",
      [E("subjectTo", "69(2)(a)", "Subject to subsections (2) and (3) and "
         "sections 69.4, 69.5 and 69.6",
         "The stay yields to the limits in 69(2)(a) to (c) and 69(3), the court's "
         "power to lift it (69.4), provincial legislation (69.5) and the "
         "regulatory-body rule (69.6(2)). Subsections encoded by paragraph are "
         "targeted by paragraph."),
       E("subjectTo", "69(2)(b)", "Subject to subsections (2) and (3) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69(2)(c)", "Subject to subsections (2) and (3) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69(3)", "Subject to subsections (2) and (3) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.4", "Subject to subsections (2) and (3) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.5", "Subject to subsections (2) and (3) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.6(2)", "Subject to subsections (2) and (3) and "
         "sections 69.4, 69.5 and 69.6")]),
    R("BIA-69-1-a", "69(1)(a)", "69", "prohibition", "creditor",
      "No creditor has any remedy against the insolvent person or the "
      "person's property, or may commence or continue any action, "
      "execution or other proceeding, for the recovery of a claim provable "
      "in bankruptcy. " + NOI + " Claim provable in bankruptcy (s. 2) is "
      "not encoded.",
      ["The claim is a claim provable in bankruptcy"],
      "no creditor has any remedy against the insolvent person or the "
      "insolvent person’s property, or shall commence or continue any "
      "action, execution or other proceedings, for the recovery of a claim "
      "provable in bankruptcy,"),
    R("BIA-69-1-b", "69(1)(b)", "69", "prohibition", "secured creditor",
      "No provision of a security agreement with a secured creditor that "
      "ends the insolvent person's rights to use or deal with the secured "
      "assets on the person's insolvency, default under the agreement, or "
      "filing of the notice of intention has any force or effect. " + NOI,
      ["The provision is in a security agreement between the insolvent "
       "person and a secured creditor",
       "In substance it ends the insolvent person's rights to use or deal "
       "with the secured assets on (i) insolvency, (ii) default under the "
       "agreement, or (iii) the filing of a notice of intention under "
       "section 50.4 (any one)"],
      "the insolvent person ceases to have such rights to use or deal with "
      "assets secured under the agreement as he would otherwise have, has "
      "any force or effect,"),
    R("BIA-69-1-c", "69(1)(c)", "69", "prohibition", "Her Majesty in right of Canada",
      "Her Majesty in right of Canada may not exercise her rights under ITA "
      "224(1.2), or under a CPP or EI Act provision that refers to it and "
      "provides for the collection of contributions or premiums and related "
      "amounts, in respect of an insolvent person who is a tax debtor under "
      "it. " + NOI + CROWN,
      ["The insolvent person is a tax debtor under ITA 224(1.2) or the "
       "referring CPP or EI Act provision"],
      "Her Majesty in right of Canada may not exercise Her rights under"),
    R("BIA-69-1-d", "69(1)(d)", "69", "prohibition", "Her Majesty in right of a province",
      "Her Majesty in right of a province may not exercise her rights under "
      "a provincial provision similar in purpose to ITA 224(1.2), or "
      "referring to it, to collect a sum withheld or deducted in respect of "
      "a tax similar to the federal income tax on individuals, or a sum of "
      "the same nature as a CPP contribution in a province providing a "
      "comprehensive pension plan. " + NOI + CROWN,
      ["The insolvent person is a debtor under the provincial legislation",
       "The provincial provision has a similar purpose to ITA 224(1.2) or "
       "refers to it",
       "The sum is a withheld or deducted income-tax-like amount, or is of "
       "the same nature as a CPP contribution under a provincial pension "
       "plan (either)"],
      "Her Majesty in right of a province may not exercise her rights under "
      "any provision of provincial legislation in respect of the insolvent "
      "person"),
    R("BIA-69-2-a", "69(2)(a)", "69", "exemption", "secured creditor",
      "The stays in 69(1) do not prevent a secured creditor who took "
      "possession of secured assets for realization before the notice of "
      "intention was filed from dealing with those assets.",
      ["The secured creditor took possession of the secured assets for "
       "realization before the notice of intention was filed"],
      "to prevent a secured creditor who took possession of secured assets "
      "of the insolvent person for the purpose of realization before the "
      "notice of intention under section 50.4 was filed from dealing with "
      "those assets;",
      [E("exception", "69(1)", "The stays provided by subsection (1) do not "
         "apply", "The three limits in 69(2) each carry this edge; the "
         "full note is here.")]),
    R("BIA-69-2-b", "69(2)(b)", "69", "exemption", "secured creditor",
      "The stays do not prevent a secured creditor who gave notice under "
      "subsection 244(1) more than ten days before the notice of intention "
      "was filed from enforcing the security, unless the creditor consents "
      "to the stay. Section 244 is outside the block and not encoded.",
      ["Notice of intention to enforce under 244(1) given more than ten "
       "days before the notice of intention under 50.4 was filed",
       "The secured creditor does not consent to the stay"],
      "more than ten days before the notice of intention under section "
      "50.4 was filed, from enforcing that security, unless the secured "
      "creditor consents to the stay;",
      [E("exception", "69(1)", "The stays provided by subsection (1) do not "
         "apply")],
      amounts=[("days before the notice of intention, more than", 10, 1)]),
    R("BIA-69-2-c", "69(2)(c)", "69", "exemption", "secured creditor",
      "The stays do not prevent a secured creditor who gave notice under "
      "244(1) from enforcing the security where the insolvent person "
      "consented to enforcement under 244(2).",
      ["Notice under 244(1) given",
       "The insolvent person consented to the enforcement action under "
       "244(2)"],
      "to prevent a secured creditor who gave notice of intention under "
      "subsection 244(1) to enforce that creditor’s security from enforcing "
      "the security if the insolvent person has, under subsection 244(2), "
      "consented to the enforcement action; or",
      [E("exception", "69(1)", "The stays provided by subsection (1) do not "
         "apply")]),
    R("BIA-69-3", "69(3)", "69", "applicationGate", "the Act",
      "The Crown stays in 69(1)(c) and (d) do not apply, or end, for Her "
      "Majesty in right of Canada and every province if (a) the insolvent "
      "person defaults on an amount that falls due to Her Majesty after the "
      "notice of intention was filed and could be demanded under ITA "
      "224(1.2) or a referring or similar federal or provincial provision, "
      "or (b) any other creditor becomes entitled to realize a security on "
      "property Her Majesty could claim under those provisions." + CROWN,
      ["Either (a) a post-filing default on an amount due to Her Majesty "
       "that could be subject to a 224(1.2)-type demand, or (b) another "
       "creditor is or becomes entitled to realize a security on property "
       "Her Majesty could claim under those provisions"],
      "does not apply, or terminates, in respect of Her Majesty in right of "
      "Canada and every province if",
      [E("exception", "69(1)(c)", "A stay provided by paragraph (1)(c) or "
         "(d) does not apply, or terminates,",
         "Ends the Crown stays on a post-filing default or a competing "
         "realization."),
       E("exception", "69(1)(d)", "A stay provided by paragraph (1)(c) or "
         "(d) does not apply, or terminates,")]),
]

# ---------------- s. 69.1: stay on a Division I proposal ----------------
PROP = ("The stay runs from the filing of a proposal under subsection "
        "62(1).")
DATA += [
    R("BIA-69.1-1", "69.1(1)", "69.1", "applicationGate", "the Act",
      "On the filing of a proposal under subsection 62(1) in respect of an "
      "insolvent person, the stays in paragraphs (a) to (d) apply. Each paragraph is its own "
      "rule.",
      ["A proposal under subsection 62(1) has been filed in respect of an "
       "insolvent person"],
      "on the filing of a proposal under subsection 62(1) in respect of an "
      "insolvent person,",
      [E("subjectTo", "69.1(2)(a)", "Subject to subsections (2) to (6) and "
         "sections 69.4, 69.5 and 69.6",
         "The stay yields to 69.1(2) to (6), 69.4, 69.5 and 69.6."),
       E("subjectTo", "69.1(2)(b)", "Subject to subsections (2) to (6) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.1(2)(c)", "Subject to subsections (2) to (6) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.1(3)", "Subject to subsections (2) to (6) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.1(4)", "Subject to subsections (2) to (6) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.1(5)", "Subject to subsections (2) to (6) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.1(6)", "Subject to subsections (2) to (6) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.4", "Subject to subsections (2) to (6) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.5", "Subject to subsections (2) to (6) and "
         "sections 69.4, 69.5 and 69.6"),
       E("subjectTo", "69.6(2)", "Subject to subsections (2) to (6) and "
         "sections 69.4, 69.5 and 69.6")]),
    R("BIA-69.1-1-a", "69.1(1)(a)", "69.1", "prohibition", "creditor",
      "No creditor has any remedy against the insolvent person or the "
      "person's property, or may commence or continue proceedings, for the "
      "recovery of a claim provable in bankruptcy, until the trustee has "
      "been discharged or the insolvent person becomes bankrupt. " + PROP +
      " Claim provable in bankruptcy (s. 2) is not encoded.",
      ["The claim is a claim provable in bankruptcy",
       "Ends when the trustee is discharged or the insolvent person becomes "
       "bankrupt"],
      "for the recovery of a claim provable in bankruptcy, until the "
      "trustee has been discharged or the insolvent person becomes "
      "bankrupt;"),
    R("BIA-69.1-1-b", "69.1(1)(b)", "69.1", "prohibition", "secured creditor",
      "No security agreement provision that ends the insolvent person's "
      "rights over the secured assets on insolvency, default, or the filing "
      "of a notice of intention or proposal has any force or effect until "
      "the trustee is discharged or the insolvent person becomes bankrupt.",
      ["The provision is in a security agreement with a secured creditor",
       "In substance it ends the insolvent person's rights over the secured "
       "assets on insolvency, default, or the filing of a notice of "
       "intention or proposal (any one)",
       "Ends when the trustee is discharged or the insolvent person becomes "
       "bankrupt"],
      "has any force or effect until the trustee has been discharged or the "
      "insolvent person becomes bankrupt;"),
    R("BIA-69.1-1-c", "69.1(1)(c)", "69.1", "prohibition", "Her Majesty in right of Canada",
      "Her Majesty in right of Canada may not exercise her rights under ITA "
      "224(1.2) or a referring CPP or EI Act provision against an insolvent "
      "person who is a tax debtor under it, until the trustee is "
      "discharged, six months have elapsed after court approval of the "
      "proposal, or the insolvent person becomes bankrupt." + CROWN,
      ["The insolvent person is a tax debtor under the provision",
       "Ends at the earliest of: trustee discharged; six months after court "
       "approval of the proposal; bankruptcy"],
      "six months have elapsed following court approval of the proposal, "
      "or (iii) the insolvent person becomes bankrupt; and",
      amounts=[("months after court approval of the proposal", 6, 1)]),
    R("BIA-69.1-1-d", "69.1(1)(d)", "69.1", "prohibition", "Her Majesty in right of a province",
      "Her Majesty in right of a province may not exercise her rights under "
      "a provincial provision similar to or referring to ITA 224(1.2) to "
      "collect withheld income-tax-like sums or CPP-like contributions from "
      "an insolvent person who is a debtor under it, until the trustee is "
      "discharged, six months have elapsed after court approval, or the "
      "insolvent person becomes bankrupt." + CROWN,
      ["The insolvent person is a debtor under the provincial legislation",
       "The sum is a withheld income-tax-like amount or a CPP-like "
       "contribution (either)",
       "Ends at the earliest of: trustee discharged; six months after court "
       "approval; bankruptcy"],
      "Her Majesty in right of a province may not exercise Her rights under "
      "any provision of provincial legislation that has a similar purpose "
      "to subsection 224(1.2) of the Income Tax Act",
      amounts=[("months after court approval of the proposal", 6, 1)]),
    R("BIA-69.1-2-a", "69.1(2)(a)", "69.1", "exemption", "secured creditor",
      "The stays in 69.1(1) do not prevent a secured creditor who took "
      "possession of secured assets for realization before the proposal "
      "was filed from dealing with them.",
      ["Possession taken for realization before the proposal was filed"],
      "to prevent a secured creditor who took possession of secured assets "
      "of the insolvent person for the purpose of realization before the "
      "proposal was filed from dealing with those assets;",
      [E("exception", "69.1(1)", "The stays provided by subsection (1) do "
         "not apply", "The three limits in 69.1(2) each carry this edge.")]),
    R("BIA-69.1-2-b", "69.1(2)(b)", "69.1", "exemption", "secured creditor",
      "Unless the secured creditor agrees otherwise, the stays do not "
      "prevent a secured creditor who gave notice under 244(1) more than "
      "ten days before the notice of intention (or, if none, the proposal) "
      "was filed from enforcing the security.",
      ["Notice under 244(1) given more than ten days before the notice of "
       "intention was filed, or before the proposal was filed if no notice "
       "of intention was filed",
       "The secured creditor has not agreed otherwise"],
      "unless the secured creditor otherwise agrees, to prevent a secured "
      "creditor who gave notice of intention under subsection 244(1) to "
      "enforce that creditor’s security against the insolvent person more "
      "than ten days before",
      [E("exception", "69.1(1)", "The stays provided by subsection (1) do "
         "not apply")],
      amounts=[("days before the filing, more than", 10, 1)]),
    R("BIA-69.1-2-c", "69.1(2)(c)", "69.1", "exemption", "secured creditor",
      "The stays do not prevent enforcement by a secured creditor who gave "
      "notice under 244(1) where the insolvent person consented under "
      "244(2).",
      ["Notice under 244(1) given",
       "Consent to enforcement under 244(2)"],
      "to prevent a secured creditor who gave notice of intention under "
      "subsection 244(1) to enforce that creditor’s security from enforcing "
      "the security if the insolvent person has, under subsection 244(2), "
      "consented to the enforcement action; or",
      [E("exception", "69.1(1)", "The stays provided by subsection (1) do "
         "not apply")]),
    R("BIA-69.1-3", "69.1(3)", "69.1", "applicationGate", "the Act",
      "The Crown stays in 69.1(1)(c) and (d) do not apply, or end, for Her "
      "Majesty in right of Canada and every province on (a) a post-filing "
      "default on an amount that could be subject to a 224(1.2)-type "
      "demand, or (b) another creditor becoming entitled to realize a "
      "security on property Her Majesty could claim." + CROWN,
      ["Either (a) a default on an amount due to Her Majesty after the "
       "filing of the proposal, or (b) another creditor entitled to realize "
       "a security on property Her Majesty could claim"],
      "does not apply, or terminates, in respect of Her Majesty in right of "
      "Canada and every province if (a) the insolvent person defaults on "
      "payment of any amount that becomes due to Her Majesty after the "
      "filing of the proposal",
      [E("exception", "69.1(1)(c)", "A stay provided by paragraph (1)(c) or "
         "(d) does not apply, or terminates,", "As in 69(3)."),
       E("exception", "69.1(1)(d)", "A stay provided by paragraph (1)(c) or "
         "(d) does not apply, or terminates,")]),
    R("BIA-69.1-4", "69.1(4)", "69.1", "applicationGate", "the Act",
      "If the Crown stay under 69(1)(c) or (d) does not apply or ends by "
      "virtue of 69(3), the Crown stay under 69.1(1)(c) or (d) does not "
      "apply either.",
      ["The stay under 69(1)(c) or (d) does not apply or has terminated by "
       "virtue of 69(3)"],
      "the stay provided by paragraph (1)(c) or (d) of this section does "
      "not apply.",
      [E("exception", "69.1(1)(c)", "the stay provided by paragraph (1)(c) "
         "or (d) of this section does not apply.",
         "Carries a lapse of the notice-of-intention Crown stay into the "
         "proposal stage."),
       E("exception", "69.1(1)(d)", "the stay provided by paragraph (1)(c) "
         "or (d) of this section does not apply.")]),
    R("BIA-69.1-5", "69.1(5)", "69.1", "exemption", "secured creditor",
      "Filing a proposal does not prevent a secured creditor to whom the "
      "proposal was not made, for a particular security, from realizing or "
      "dealing with that security as if section 69.1 had not been passed. "
      "Subject to sections 79 and 127 to 135 and subsection 248(1) "
      "(sections 127 to 135 and 248(1) are outside the block).",
      ["The proposal was not made to the secured creditor in respect of the "
       "particular security"],
      "the filing of a proposal under subsection 62(1) does not prevent a "
      "secured creditor to whom the proposal has not been made in respect "
      "of a particular security from realizing or otherwise dealing with "
      "that security",
      [E("subjectTo", "79", "Subject to sections 79 and 127 to 135 and "
         "subsection 248(1)", "Section 79 is in the block; 127 to 135 and "
         "248(1) are not."),
       E("subjectTo", "127 to 135", "Subject to sections 79 and 127 to 135 "
         "and subsection 248(1)"),
       E("subjectTo", "248(1)", "Subject to sections 79 and 127 to 135 and "
         "subsection 248(1)"),
       E("exception", "69.1(1)", "does not prevent a secured creditor to "
         "whom the proposal has not been made",
         "Takes the unaffected secured creditor out of the stay.")]),
    R("BIA-69.1-6", "69.1(6)", "69.1", "exemption", "secured creditor",
      "Where the secured creditors of a class vote to refuse a proposal, a "
      "secured creditor of that class may then realize or deal with the "
      "security as if section 69.1 had not been passed. Subject to sections "
      "79 and 127 to 135 and subsection 248(1).",
      ["The secured creditors holding the class of secured claim voted for "
       "the refusal of the proposal",
       "The creditor holds a secured claim of that class"],
      "where secured creditors holding a particular class of secured claim "
      "vote for the refusal of a proposal, a secured creditor holding a "
      "secured claim of that class may henceforth realize or otherwise deal "
      "with his security",
      [E("subjectTo", "79", "Subject to sections 79 and 127 to 135 and "
         "subsection 248(1)", "As in 69.1(5)."),
       E("subjectTo", "127 to 135", "Subject to sections 79 and 127 to 135 "
         "and subsection 248(1)"),
       E("subjectTo", "248(1)", "Subject to sections 79 and 127 to 135 and "
         "subsection 248(1)"),
       E("exception", "69.1(1)", "may henceforth realize or otherwise deal "
         "with his security", "Releases the class from the stay.")]),
]


# ---------------- s. 69.2: stay on a consumer proposal ----------------
SEC = ("Sections 127 to 135 and subsection 248(1) are outside the block and "
       "not encoded.")
DATA += [
    R("BIA-69.2-1", "69.2(1)", "69.2", "prohibition", "creditor",
      "On the filing of a consumer proposal under 66.13(2), or of an "
      "amendment under 66.37(1), in respect of a consumer debtor, no "
      "creditor has any remedy against the debtor or the debtor's property, "
      "or may commence or continue proceedings, for the recovery of a claim "
      "provable in bankruptcy, until (a) the proposal or amended proposal is "
      "withdrawn, refused, annulled or deemed annulled, or (b) the "
      "administrator is discharged. Claim provable in bankruptcy (s. 2) is "
      "not encoded.",
      ["A consumer proposal under 66.13(2), or an amendment under "
       "66.37(1), has been filed in respect of a consumer debtor",
       "The claim is a claim provable in bankruptcy",
       "Ends when the proposal is withdrawn, refused, annulled or deemed "
       "annulled, or the administrator is discharged (whichever first)"],
      "no creditor has any remedy against the debtor or the debtor’s "
      "property, or shall commence or continue any action, execution or "
      "other proceedings, for the recovery of a claim provable in "
      "bankruptcy until",
      [E("subjectTo", "69.2(2)", "Subject to subsections (2) to (4) and "
         "sections 69.4 and 69.5",
         "The stay yields to 69.2(2) to (4), 69.4 and 69.5."),
       E("subjectTo", "69.2(3)", "Subject to subsections (2) to (4) and "
         "sections 69.4 and 69.5"),
       E("subjectTo", "69.2(4)", "Subject to subsections (2) to (4) and "
         "sections 69.4 and 69.5"),
       E("subjectTo", "69.4", "Subject to subsections (2) to (4) and "
         "sections 69.4 and 69.5"),
       E("subjectTo", "69.5", "Subject to subsections (2) to (4) and "
         "sections 69.4 and 69.5")]),
    R("BIA-69.2-2", "69.2(2)", "69.2", "exemption", "the Act",
      "The consumer proposal stay does not apply to a consumer proposal "
      "(other than an amendment under 66.37) filed within six months after "
      "a previous consumer proposal for the same debtor.",
      ["The consumer proposal is not an amendment under section 66.37",
       "It is filed within six months after the filing of a previous "
       "consumer proposal in respect of the same debtor"],
      "is filed within six months after the filing of a previous consumer "
      "proposal in respect of the same debtor.",
      [E("exception", "69.2(1)", "does not apply where the consumer "
         "proposal, other than an amendment to a consumer proposal referred "
         "to in section 66.37,", "Repeat proposals get no stay.")],
      amounts=[("months after the previous consumer proposal, within", 6, 1)]),
    R("BIA-69.2-3", "69.2(3)", "69.2", "exemption", "the Act",
      "The consumer proposal stay does not apply to an amendment filed "
      "within six months after a previous amendment to the same consumer "
      "proposal.",
      ["An amendment is filed within six months after a previous amendment "
       "to the same consumer proposal"],
      "does not apply where an amendment to a consumer proposal is filed "
      "within six months after the filing of a previous amendment to the "
      "same consumer proposal.",
      [E("exception", "69.2(1)", "does not apply where an amendment to a "
         "consumer proposal is filed", "Repeat amendments get no stay.")],
      amounts=[("months after the previous amendment, within", 6, 1)]),
    R("BIA-69.2-4", "69.2(4)", "69.2", "exemption", "secured creditor",
      "Filing a consumer proposal does not prevent a secured creditor from "
      "realizing or dealing with the security as if section 69.2 had not "
      "been passed, unless the court orders otherwise; any postponement the "
      "court orders is limited by paragraphs (a) and (b). Subject to "
      "sections 79 and 127 to 135 and subsection 248(1). " + SEC,
      ["A consumer proposal has been filed under 66.13(2)",
       "No court order to the contrary"],
      "the filing of a consumer proposal under subsection 66.13(2) does not "
      "prevent a secured creditor from realizing or otherwise dealing with "
      "his security",
      [E("subjectTo", "79", "Subject to sections 79 and 127 to 135 and "
         "subsection 248(1)", "Section 79 is in the block."),
       E("subjectTo", "127 to 135", "Subject to sections 79 and 127 to 135 "
         "and subsection 248(1)"),
       E("subjectTo", "248(1)", "Subject to sections 79 and 127 to 135 and "
         "subsection 248(1)"),
       E("exception", "69.2(1)", "does not prevent a secured creditor from "
         "realizing or otherwise dealing with his security",
         "Takes secured creditors out of the consumer proposal stay unless "
         "the court orders otherwise.")]),
    R("BIA-69.2-4-a", "69.2(4)(a)", "69.2", "prohibition", "court",
      "For a security for a debt due at the approval (or deemed approval) "
      "of the consumer proposal, or due within six months after, the court "
      "may not postpone the secured creditor's right for more than six "
      "months from that date.",
      ["The debt is due at the date of approval or deemed approval, or "
       "becomes due not later than six months after"],
      "that right shall not be postponed for more than six months from that "
      "date; and",
      amounts=[("months, maximum postponement", 6, 1)]),
    R("BIA-69.2-4-b", "69.2(4)(b)", "69.2", "prohibition", "court",
      "For a security for a debt not due until more than six months after "
      "approval, the court may not postpone the right for more than six "
      "months from that date unless interest more than six months in "
      "arrears is paid and other defaults of more than six months are "
      "cured, and then only while none remains so, and in no case beyond "
      "the date the secured debt becomes payable.",
      ["The debt does not become due until more than six months after "
       "approval or deemed approval",
       "Longer postponement only if interest arrears and defaults of more "
       "than six months are paid or cured, and only while none recurs",
       "Never beyond the date the secured debt becomes payable"],
      "unless all instalments of interest that are more than six months in "
      "arrears are paid and all other defaults of more than six months "
      "standing are cured",
      amounts=[("months, threshold and postponement limit", 6, 1)]),
    R("BIA-69.2-5", "69.2(5)", "69.2", "prohibition", "court",
      "No order under 69.2(4) may be made if it would prevent a secured "
      "creditor from realizing or dealing with financial collateral. "
      "Financial collateral (s. 2) is not encoded.",
      ["The order would prevent a secured creditor from realizing or "
       "dealing with financial collateral"],
      "if the order would have the effect of preventing a secured creditor "
      "from realizing or otherwise dealing with financial collateral.",
      [E("exception", "69.2(4)", "No order may be made under subsection (4)",
         "Limits the court's power to restrain secured creditors.")]),
]

# ---------------- s. 69.3: stay on bankruptcy ----------------
DATA += [
    R("BIA-69.3-1", "69.3(1)", "69.3", "prohibition", "creditor",
      "On the bankruptcy of any debtor, no creditor has any remedy against "
      "the debtor or the debtor's property, or may commence or continue "
      "proceedings, for the recovery of a claim provable in bankruptcy. "
      "Claim provable in bankruptcy (s. 2) is not encoded.",
      ["The debtor is bankrupt",
       "The claim is a claim provable in bankruptcy"],
      "on the bankruptcy of any debtor, no creditor has any remedy against "
      "the debtor or the debtor’s property, or shall commence or continue "
      "any action, execution or other proceedings, for the recovery of a "
      "claim provable in bankruptcy.",
      [E("subjectTo", "69.3(1.1)", "Subject to subsections (1.1) and (2) "
         "and sections 69.4 and 69.5", "The stay yields to 69.3(1.1), "
         "69.3(2), 69.4 and 69.5."),
       E("subjectTo", "69.3(2)", "Subject to subsections (1.1) and (2) and "
         "sections 69.4 and 69.5"),
       E("subjectTo", "69.4", "Subject to subsections (1.1) and (2) and "
         "sections 69.4 and 69.5"),
       E("subjectTo", "69.5", "Subject to subsections (1.1) and (2) and "
         "sections 69.4 and 69.5")]),
    R("BIA-69.3-1.1", "69.3(1.1)", "69.3", "applicationGate", "the Act",
      "The bankruptcy stay ceases to apply to a creditor on the day the "
      "trustee is discharged.",
      ["The trustee has been discharged"],
      "ceases to apply in respect of a creditor on the day on which the "
      "trustee is discharged.",
      [E("exception", "69.3(1)", "ceases to apply in respect of a creditor",
         "Ends the stay at the trustee's discharge.")]),
    R("BIA-69.3-2", "69.3(2)", "69.3", "exemption", "secured creditor",
      "The bankruptcy of a debtor does not prevent a secured creditor from "
      "realizing or dealing with the security as if section 69.3 had not "
      "been passed, unless the court orders otherwise; any postponement is "
      "limited by paragraphs (a) and (b). Subject to sections 79 and 127 to "
      "135 and subsection 248(1). " + SEC,
      ["The debtor is bankrupt", "No court order to the contrary"],
      "the bankruptcy of a debtor does not prevent a secured creditor from "
      "realizing or otherwise dealing with his or her security",
      [E("subjectTo", "79", "Subject to sections 79 and 127 to 135 and "
         "subsection 248(1)", "Section 79 is in the block."),
       E("subjectTo", "127 to 135", "Subject to sections 79 and 127 to 135 "
         "and subsection 248(1)"),
       E("subjectTo", "248(1)", "Subject to sections 79 and 127 to 135 and "
         "subsection 248(1)"),
       E("exception", "69.3(1)", "does not prevent a secured creditor from "
         "realizing or otherwise dealing with his or her security",
         "Takes secured creditors out of the bankruptcy stay unless the "
         "court orders otherwise.")]),
    R("BIA-69.3-2-a", "69.3(2)(a)", "69.3", "prohibition", "court",
      "For a security for a debt due when the bankrupt became bankrupt, or "
      "due within six months after, the court may not postpone the secured "
      "creditor's right for more than six months from that date.",
      ["The debt is due at the date of bankruptcy or becomes due not later "
       "than six months after"],
      "in the case of a security for a debt that is due at the date the "
      "bankrupt became bankrupt or that becomes due not later than six "
      "months thereafter, that right shall not be postponed for more than "
      "six months from that date; and",
      amounts=[("months, maximum postponement", 6, 1)]),
    R("BIA-69.3-2-b", "69.3(2)(b)", "69.3", "prohibition", "court",
      "For a security for a debt not due until more than six months after "
      "the bankruptcy, the court may not postpone the right for more than "
      "six months unless interest arrears and defaults of more than six "
      "months are paid or cured, then only while none recurs, and never "
      "beyond the date the secured debt becomes payable.",
      ["The debt does not become due until more than six months after the "
       "date of bankruptcy",
       "Longer postponement only if arrears and defaults of more than six "
       "months are paid or cured, and only while none recurs",
       "Never beyond the date the secured debt becomes payable"],
      "in the case of a security for a debt that does not become due until "
      "more than six months after the date the bankrupt became bankrupt",
      amounts=[("months, threshold and postponement limit", 6, 1)]),
    R("BIA-69.3-2.1", "69.3(2.1)", "69.3", "prohibition", "court",
      "No order under 69.3(2) may be made if it would prevent a secured "
      "creditor from realizing or dealing with financial collateral. "
      "Financial collateral (s. 2) is not encoded.",
      ["The order would prevent a secured creditor from realizing or "
       "dealing with financial collateral"],
      "if the order would have the effect of preventing a secured creditor "
      "from realizing or otherwise dealing with financial collateral.",
      [E("exception", "69.3(2)", "No order may be made under subsection (2)",
         "Limits the court's power to restrain secured creditors.")]),
]

# ---------------- s. 69.31: stay of actions against directors ----------------
DATA += [
    R("BIA-69.31-1", "69.31(1)", "69.31", "prohibition", "any person",
      "Where an insolvent corporation has filed a notice of intention under "
      "50.4(1) or made a proposal, no person may commence or continue an "
      "action against a director on a pre-proceedings claim relating to "
      "obligations of the corporation for which directors are liable as "
      "directors, until the proposal (if filed) is approved by the court or "
      "the corporation becomes bankrupt.",
      ["A notice of intention under 50.4(1) has been filed, or a proposal "
       "made, by an insolvent corporation",
       "The claim arose before the proceedings and relates to obligations "
       "of the corporation for which directors are liable in that capacity",
       "Ends on court approval of the proposal (if filed) or bankruptcy of "
       "the corporation"],
      "no person may commence or continue any action against a director of "
      "the corporation on any claim against directors that arose before "
      "the commencement of proceedings under this Act",
      defLinks=["BIA-69.31-3"]),
    R("BIA-69.31-2", "69.31(2)", "69.31", "exemption", "the Act",
      "The directors' stay does not apply to an action on a guarantee the "
      "director gave for the corporation's obligations, or to an action "
      "for injunctive relief against a director in relation to the "
      "corporation.",
      ["The action is on a guarantee given by the director relating to the "
       "corporation's obligations, or seeks injunctive relief against the "
       "director in relation to the corporation (either)"],
      "does not apply in respect of an action against a director on a "
      "guarantee given by the director relating to the corporation’s "
      "obligations or an action seeking injunctive relief against a "
      "director in relation to the corporation.",
      [E("exception", "69.31(1)", "does not apply in respect of an action "
         "against a director on a guarantee",
         "Guarantee and injunction actions are outside the stay.")]),
    R("BIA-69.31-3", "69.31(3)", "69.31", "definition", "the Act",
      "Where all directors have resigned or been removed by the "
      "shareholders without replacement, any person who manages or "
      "supervises the management of the corporation's business and affairs "
      "is deemed a director for section 69.31.",
      ["All directors have resigned or been removed by the shareholders "
       "without replacement",
       "The person manages or supervises the management of the business "
       "and affairs of the corporation"],
      "any person who manages or supervises the management of the business "
      "and affairs of the corporation shall be deemed to be a director for "
      "the purposes of this section.",
      [E("deeming", "a person managing the corporation, as a director",
         "shall be deemed to be a director for the purposes of this section",
         "Deems the de facto manager a director for the stay.")]),
]

# ---------------- ss. 69.4 to 69.42 ----------------
DATA += [
    R("BIA-69.4", "69.4", "69.4", "power", "court",
      "On application by a creditor affected by sections 69 to 69.31 (or "
      "any other person affected by 69.31), the court may declare that "
      "those sections no longer operate in respect of that creditor or "
      "person, subject to any qualifications it considers proper, if "
      "satisfied that (a) the applicant is likely to be materially "
      "prejudiced by their continued operation, or (b) it is equitable on "
      "other grounds.",
      ["Application by an affected creditor, or by a person affected by "
       "section 69.31",
       "The applicant is likely to be materially prejudiced by the "
       "continued operation of the stay, or it is equitable on other "
       "grounds (either)"],
      "may apply to the court for a declaration that those sections no "
      "longer operate in respect of that creditor or person, and the court "
      "may make such a declaration",
      [E("exception", "sections 69 to 69.31", "a declaration that those "
         "sections no longer operate in respect of that creditor or person",
         "The court may lift any stay in ss. 69 to 69.31, including the "
         "directors' stay, for the applicant; the range is named as one "
         "target.")]),
    R("BIA-69.41-1", "69.41(1)", "69.41", "exemption", "the Act",
      "Sections 69 to 69.31 do not apply to a claim referred to in "
      "subsection 121(4). Section 121 is outside the block and not "
      "encoded.",
      ["The claim is a claim referred to in subsection 121(4)"],
      "Sections 69 to 69.31 do not apply in respect of a claim referred to "
      "in subsection 121(4).",
      [E("exception", "sections 69 to 69.31", "Sections 69 to 69.31 do not "
         "apply", "Takes 121(4) claims out of every stay in the range; the "
         "range is named as one target.")]),
    R("BIA-69.41-2", "69.41(2)", "69.41", "prohibition", "creditor",
      "Even so, no creditor with a 121(4) claim has any remedy, or may "
      "commence or continue proceedings, against (a) property of a bankrupt "
      "that has vested in the trustee or (b) amounts payable to the estate "
      "under section 68.",
      ["The creditor has a claim referred to in subsection 121(4)",
       "The target is property of the bankrupt vested in the trustee, or "
       "amounts payable to the estate under section 68 (either)"],
      "no creditor with a claim referred to in subsection 121(4) has any "
      "remedy, or shall commence or continue any action, execution or other "
      "proceeding, against",
      [E("notwithstanding", "69.41(1)", "Notwithstanding subsection (1)",
         "Keeps vested property and section 68 payments protected from "
         "121(4) creditors.")]),
    R("BIA-69.42", "69.42", "69.42", "prohibition", "the Act",
      "No provision of the Act stays or restrains, and no order under the "
      "Act may stay or restrain, the exercise of powers, duties or "
      "functions given (a) to the Minister of Finance or the Superintendent "
      "of Financial Institutions by the Bank Act, the Cooperative Credit "
      "Associations Act, the Insurance Companies Act or the Trust and Loan "
      "Companies Act; (b) to the Governor in Council, the Minister of "
      "Finance or CDIC by the CDIC Act; or (c) to the Attorney General of "
      "Canada by the Winding-up and Restructuring Act. Those Acts are "
      "outside the Act and not encoded.",
      ["The power, duty or function is one listed in paragraphs (a) to (c)"],
      "no provision of this Act shall have the effect of staying or "
      "restraining, and no order may be made under this Act staying or "
      "restraining,",
      [E("notwithstanding", "anything in this Act", "Despite anything in "
         "this Act", "Overrides every stay in the Act for these "
         "regulators.")]),
    R("BIA-69.5", "69.5", "69.5", "saving", "the Act",
      "Apart from the Crown stays in 69(1)(c) and (d) and 69.1(1)(c) and "
      "(d), sections 69 to 69.3 do not affect a provincial provision "
      "similar to or referring to ITA 224(1.2) that collects withheld "
      "income-tax-like sums or CPP-like contributions, and such a provision "
      "is deemed to have the same effect and scope against any creditor, "
      "however secured, as ITA 224(1.2) or CPP 23(2)." + CROWN,
      ["The provincial provision has a similar purpose to ITA 224(1.2) or "
       "refers to it",
       "The sum is a withheld income-tax-like amount, or is of the same "
       "nature as a CPP contribution under a provincial pension plan "
       "(either)",
       "The stay in question is not one under 69(1)(c) or (d) or 69.1(1)(c) "
       "or (d)"],
      "sections 69 to 69.3 do not affect the operation of any provision of "
      "provincial legislation that has a similar purpose to subsection "
      "224(1.2) of the Income Tax Act",
      [E("exception", "provincial garnishment provisions similar to ITA "
         "224(1.2)", "sections 69 to 69.3 do not affect the operation of "
         "any provision of provincial legislation",
         "A saving: the stays leave these provincial provisions intact."),
       E("exception", "69(1)(c)", "Except for paragraphs 69(1)(c) and (d) "
         "and 69.1(1)(c) and (d)", "A carve-out from this saving, not an "
         "override of the stays: the Crown stays in 69(1)(c), (d) and "
         "69.1(1)(c), (d) are kept out of the saving and still bind "
         "provincial collection."),
       E("exception", "69(1)(d)", "Except for paragraphs 69(1)(c) and (d) "
         "and 69.1(1)(c) and (d)"),
       E("exception", "69.1(1)(c)", "Except for paragraphs 69(1)(c) and (d) "
         "and 69.1(1)(c) and (d)"),
       E("exception", "69.1(1)(d)", "Except for paragraphs 69(1)(c) and (d) "
         "and 69.1(1)(c) and (d)"),
       E("deeming", "the provincial provision for (a) sums, as ITA 224(1.2)",
         "deemed to have the same effect and scope against any creditor, "
         "however secured, as subsection 224(1.2) of the Income Tax Act",
         ""),
       E("deeming", "the provincial provision for (b) sums, as CPP 23(2)",
         "or as subsection 23(2) of the Canada Pension Plan in respect of a "
         "sum referred to in paragraph (b)", ""),
       E("notwithstanding", "any Act of Canada or of a province or any "
         "other law", "despite any Act of Canada or of a province or any "
         "other law")]),
]

# ---------------- s. 69.6: regulatory bodies ----------------
DATA += [
    R("BIA-69.6-1", "69.6(1)", "69.6", "definition", "the Act",
      "In section 69.6, a regulatory body is a person or body with powers, "
      "duties or functions relating to the enforcement or administration "
      "of a federal or provincial Act, including a person or body "
      "prescribed to be one." + PRESC,
      ["Powers, duties or functions relating to enforcing or administering "
       "an Act of Parliament or of a provincial legislature, or prescribed "
       "as a regulatory body"],
      "regulatory body means a person or body that has powers, duties or "
      "functions relating to the enforcement or administration of an Act of "
      "Parliament or of the legislature of a province"),
    R("BIA-69.6-2", "69.6(2)", "69.6", "exemption", "regulatory body",
      "No stay under section 69 or 69.1 affects a regulatory body's "
      "investigation of an insolvent person, or an action, suit or "
      "proceeding by or before it, other than the enforcement of a payment "
      "ordered by the regulatory body or the court.",
      ["The matter is an investigation, action, suit or proceeding by or "
       "before a regulatory body in respect of the insolvent person",
       "It is not the enforcement of a payment ordered by the regulatory "
       "body or the court"],
      "no stay provided by section 69 or 69.1 affects a regulatory body’s "
      "investigation in respect of an insolvent person",
      [E("subjectTo", "69.6(3)", "Subject to subsection (3)",
         "The court may switch this off under 69.6(3)."),
       E("exception", "69(1)", "no stay provided by section 69 or 69.1 "
         "affects a regulatory body’s investigation",
         "Takes regulatory proceedings out of the proposal-stage stays."),
       E("exception", "69.1(1)", "no stay provided by section 69 or 69.1 "
         "affects a regulatory body’s investigation")],
      defLinks=["BIA-69.6-1"]),
    R("BIA-69.6-3", "69.6(3)", "69.6", "power", "court",
      "On application by the insolvent person, with notice to the "
      "regulatory body and likely affected persons, the court may order "
      "that 69.6(2) not apply to one or more of the regulatory body's "
      "proceedings if in its opinion (a) a viable proposal could not be "
      "made if 69.6(2) applied and (b) it is not contrary to the public "
      "interest that the regulatory body be affected by the stay.",
      ["Application by the insolvent person on notice to the regulatory "
       "body and likely affected persons",
       "A viable proposal could not be made if 69.6(2) applied",
       "It is not contrary to the public interest that the regulatory body "
       "be affected by the stay"],
      "the court may order that subsection (2) not apply in respect of one "
      "or more of the actions, suits or proceedings taken by or before the "
      "regulatory body",
      [E("exception", "69.6(2)", "the court may order that subsection (2) "
         "not apply", "Restores the stay for named proceedings.")],
      defLinks=["BIA-69.6-1"]),
    R("BIA-69.6-4", "69.6(4)", "69.6", "power", "court",
      "Where it is disputed whether a regulatory body is seeking to enforce "
      "its rights as a creditor, the court may, on the insolvent person's "
      "application with notice to the regulatory body, declare both that it "
      "is doing so and that the enforcement is stayed.",
      ["A dispute as to whether the regulatory body is seeking to enforce "
       "its rights as a creditor",
       "Application by the insolvent person on notice to the regulatory "
       "body"],
      "make an order declaring both that the regulatory body is seeking to "
      "enforce its rights as a creditor and that the enforcement of those "
      "rights is stayed.",
      defLinks=["BIA-69.6-1"]),
]


# ---------------- ss. 70 to 80 ----------------
DATA += [
    R("BIA-70-1", "70(1)", "70", "definition", "the Act",
      "Every bankruptcy order and assignment takes precedence over all "
      "attachments, garnishments, judgments, certificates of judgment, "
      "legal hypothecs of judgment creditors, executions and other process "
      "against the bankrupt's property, except process completely executed "
      "by payment to the creditor or the creditor's representative, and "
      "except the rights of a secured creditor.",
      ["The process is against the property of a bankrupt",
       "It has not been completely executed by payment to the creditor or "
       "the creditor's representative",
       "It is not a right of a secured creditor"],
      "Every bankruptcy order and every assignment made under this Act "
      "takes precedence over all judicial or other attachments,"),
    R("BIA-70-2", "70(2)", "70", "duty", "the estate",
      "Despite 70(1), one bill of costs of a barrister, solicitor or (in "
      "Quebec) an advocate, including executing officer's fees and land "
      "registration fees, is payable to the creditor who first attached by "
      "garnishment or filed an attachment, execution or other process "
      "with the executing officer.",
      ["The creditor first attached by garnishment, or first filed with the "
       "executing officer an attachment, execution or other process against "
       "the bankrupt's property",
       "One bill of costs only"],
      "one bill of costs of a barrister or solicitor or, in the Province of "
      "Quebec, an advocate, including the executing officer’s fees and land "
      "registration fees, shall be payable to the creditor who has first "
      "attached",
      [E("notwithstanding", "70(1)", "Despite subsection (1)",
         "The first attaching creditor keeps one bill of costs.")]),
    R("BIA-71", "71", "71", "definition", "the Act",
      "On a bankruptcy order or the filing of an assignment with an "
      "official receiver, the bankrupt ceases to have capacity to dispose "
      "of or deal with their property, which immediately passes to and "
      "vests in the trustee named, subject to the Act and to the rights of "
      "secured creditors; on a change of trustee it passes from trustee to "
      "trustee without any assignment or transfer.",
      ["A bankruptcy order has been made, or an assignment filed with an "
       "official receiver"],
      "a bankrupt ceases to have any capacity to dispose of or otherwise "
      "deal with their property, which shall, subject to this Act and to "
      "the rights of secured creditors, immediately pass to and vest in the "
      "trustee named in the bankruptcy order or assignment",
      [E("subjectTo", "this Act and the rights of secured creditors",
         "subject to this Act and to the rights of secured creditors",
         "Vesting yields to the rest of the Act and to secured "
         "creditors.")]),
    R("BIA-72-1", "72(1)", "72", "saving", "the Act",
      "The Act does not abrogate or supersede the substantive provisions "
      "of any other law relating to property and civil rights that are not "
      "in conflict with it, and the trustee may use all rights and remedies "
      "under that law in addition to those under the Act.",
      ["The other law relates to property and civil rights",
       "It is not in conflict with this Act"],
      "The provisions of this Act shall not be deemed to abrogate or "
      "supersede the substantive provisions of any other law or statute "
      "relating to property and civil rights that are not in conflict with "
      "this Act",
      [E("exception", "other law relating to property and civil rights",
         "shall not be deemed to abrogate or supersede the substantive "
         "provisions of any other law or statute",
         "A saving of non-conflicting provincial and other law (no saving "
         "kind exists yet).")]),
    R("BIA-72-2", "72(2)", "72", "exemption", "the Act",
      "Except as the Act otherwise provides, no bankruptcy order, "
      "assignment or other document made or executed under the Act is "
      "within the operation of provincial enactments on deeds, mortgages, "
      "hypothecs, judgments, bills of sale, chattel mortgages, property or "
      "registration of documents affecting title.",
      ["The document is a bankruptcy order, assignment or other document "
       "made or executed under the authority of this Act",
       "This Act does not otherwise provide"],
      "No bankruptcy order, assignment or other document made or executed "
      "under the authority of this Act shall, except as otherwise provided "
      "in this Act, be within the operation of any legislative enactment in "
      "force at any time in any province",
      [E("exception", "this Act", "except as otherwise provided in this Act",
         "")]),
    R("BIA-72.1-1", "72.1(1)", "72.1", "exemption", "licensee",
      "A sale or disposition by the trustee of intellectual property does "
      "not affect another party's right under an agreement with the "
      "bankrupt to use it (including to enforce an exclusive use) for the "
      "term of the agreement and any extension as of right, as long as that "
      "party keeps performing its obligations relating to the use.",
      ["The bankrupt is a party to an agreement granting another party a "
       "right to use the intellectual property",
       "The intellectual property is included in a sale or disposition by "
       "the trustee",
       "The other party continues to perform its obligations relating to "
       "the use"],
      "that sale or disposition does not affect that other party’s right to "
      "use the intellectual property"),
    R("BIA-72.1-2", "72.1(2)", "72.1", "exemption", "licensee",
      "The trustee's disclaimer or resiliation of an agreement granting "
      "another party a right to use intellectual property does not affect "
      "that party's right to use it for the term and any extension as of "
      "right, as long as it keeps performing its obligations relating to "
      "the use.",
      ["The bankrupt is a party to an agreement granting another party a "
       "right to use intellectual property",
       "The trustee disclaims or resiliates the agreement",
       "The other party continues to perform its obligations relating to "
       "the use"],
      "the disclaimer or resiliation of that agreement by the trustee does "
      "not affect that other party’s right to use the intellectual property"),
    R("BIA-73-1", "73(1)", "73", "definition", "the Act",
      "An execution by seizure and sale of the bankrupt's property is not "
      "invalid only because it is an act of bankruptcy, and a good faith "
      "purchaser at the executing officer's sale acquires good title "
      "against the trustee.",
      ["The property was purchased in good faith under a sale by the "
       "executing officer"],
      "a person who purchases the property in good faith under a sale by "
      "the executing officer acquires a good title to the property against "
      "the trustee."),
    R("BIA-73-2", "73(2)", "73", "duty",
      "executing officer, other court officer or other person who seized the property",
      "Once an assignment or bankruptcy order has been made, the executing "
      "officer, other court officer or anyone who has seized the bankrupt's "
      "property under execution, attachment or other process must, on "
      "receiving a copy certified by the trustee, immediately deliver all "
      "the bankrupt's property in their hands to the trustee.",
      ["An assignment or bankruptcy order has been made",
       "The person has seized property of the bankrupt under execution, "
       "attachment or other process",
       "The person has received a copy of the assignment or order certified "
       "by the trustee as a true copy"],
      "immediately deliver to the trustee all the property of the bankrupt "
      "in their hands."),
    R("BIA-73-3", "73(3)", "73", "duty", "executing officer",
      "If the executing officer has sold any of the bankrupt's property, "
      "the officer must deliver to the trustee the money realized, less the "
      "officer's fees and the costs referred to in 70(2). Typed as money "
      "realized minus (fees plus 70(2) costs); the text carries no floor "
      "words.",
      ["The executing officer has sold property of the bankrupt"],
      "the executing officer shall deliver to the trustee the money so "
      "realized less the executing officer’s fees and the costs referred to "
      "in subsection 70(2).",
      formula={"sub": [{"var": "moneyRealized"},
                       {"add": [{"var": "executingOfficerFees"},
                                {"var": "costs70_2"}]}]}),
    R("BIA-73-4", "73(4)", "73", "duty", "person holding the property",
      "Property of a bankrupt under seizure for rent or taxes must be "
      "delivered without delay to the trustee on production of a certified "
      "copy of the order or assignment; the costs of distress (in Quebec, "
      "seizure) are secured by a security ranking ahead of any other on the "
      "property, and if it has been sold the proceeds less those costs and "
      "the sale costs are paid to the trustee. The remittance is typed as "
      "proceeds minus (costs of distress or seizure plus costs of sale); "
      "the text carries no floor words.",
      ["The property is under seizure for rent or taxes",
       "A copy of the bankruptcy order or assignment certified by the "
       "trustee is produced"],
      "Any property of a bankrupt under seizure for rent or taxes shall on "
      "production of a copy of the bankruptcy order or the assignment "
      "certified by the trustee as a true copy be delivered without delay "
      "to the trustee",
      formula={"sub": [{"var": "saleProceeds"},
                       {"add": [{"var": "distressCosts"},
                                {"var": "saleCosts"}]}]}),
    R("BIA-74-1", "74(1)", "74", "permission", "trustee",
      "The bankruptcy order (or a copy certified by the court officer) or "
      "the assignment (or a copy certified by the official receiver) may be "
      "registered by or for the trustee against any real property or "
      "immovable in which the bankrupt has an interest, estate or right, "
      "in the provincial registry office where title documents are "
      "registered.",
      ["The bankrupt has an interest or estate in the real property, or a "
       "right in the immovable"],
      "may be registered by or on behalf of the trustee in respect of the "
      "whole or any part of any real property in which the bankrupt has any "
      "interest or estate"),
    R("BIA-74-2", "74(2)", "74", "definition", "the Act",
      "If the bankrupt is the registered owner of real property or an "
      "immovable, or the registered holder of a charge, the trustee, on "
      "registering the 74(1) documents, is entitled to be registered as "
      "owner or holder free of all the encumbrances and charges mentioned "
      "in 70(1).",
      ["The bankrupt is the registered owner of the real property or "
       "immovable, or the registered holder of the charge",
       "The documents referred to in 74(1) have been registered"],
      "is entitled to be registered as owner of the real property or "
      "immovable or holder of the charge free of all encumbrances or "
      "charges mentioned in subsection 70(1)."),
    R("BIA-74-3", "74(3)", "74", "permission", "trustee",
      "If the bankrupt owns, holds or is believed to have an interest in "
      "registered real property, an immovable or a charge, and the order or "
      "assignment has not been registered, the trustee may file a caveat or "
      "caution with the land registry; later registrations are subject to "
      "it unless it is removed or cancelled under the governing Act.",
      ["The bankrupt owns, holds or has or is believed to have an interest, "
       "estate or right in registered real property, an immovable or a "
       "charge",
       "A copy of the bankruptcy order or assignment has not been "
       "registered under 74(1)"],
      "a caveat or caution may be filed with the official in charge of the "
      "land registry by the trustee"),
    R("BIA-74-4", "74(4)", "74", "duty", "registry official",
      "Every registry official to whom a trustee tenders a bankruptcy "
      "order, assignment or other document for registration must register "
      "it under the ordinary procedure for real property or immovables.",
      ["The trustee tenders the document for registration"],
      "shall register it according to the ordinary procedure for "
      "registering within the official’s office documents relating to real "
      "property or immovables."),
    R("BIA-75", "75", "75", "definition", "the Act",
      "Despite anything in the Act, a deed, transfer, agreement for sale, "
      "mortgage, charge or hypothec made to a bona fide purchaser, "
      "mortgagee or hypothecary creditor for adequate valuable "
      "consideration, covering real property or an immovable affected by a "
      "bankruptcy order or assignment, is valid under its terms and "
      "provincial law as if there were no bankruptcy order or assignment, "
      "unless the order, assignment, notice or caution was registered "
      "against the property first. The s. 97(2) meaning of adequate "
      "valuable consideration is limited to s. 97(1)(c) and (d) and is not "
      "linked here.",
      ["Made to or in favour of a bona fide purchaser, mortgagee or "
       "hypothecary creditor",
       "For adequate valuable consideration",
       "The bankruptcy order, assignment, notice or caution was not "
       "registered against the property before the instrument"],
      "is valid and effectual according to the tenor of the deed, transfer, "
      "agreement for sale, mortgage, charge or hypothec and according to "
      "the laws of the province in which the property is situated",
      [E("notwithstanding", "anything in this Act", "Despite anything in "
         "this Act", "Protects the registered purchaser against the "
         "vesting in s. 71.")]),
    R("BIA-76", "76", "76", "prohibition", "any person",
      "No property of a bankrupt may be removed from the province where it "
      "was at the date of the order or assignment without the inspectors' "
      "permission or an order of the court.",
      ["No permission of the inspectors and no court order"],
      "No property of a bankrupt shall be removed out of the province in "
      "which the property was at the date when the bankruptcy order or "
      "assignment was made"),
    R("BIA-77-1", "77(1)", "77", "duty", "shareholder or member",
      "Every shareholder or member of a bankrupt corporation must "
      "contribute the amount unpaid on their shares or on their liability "
      "to the corporation, its members or creditors under its Act, charter, "
      "instrument of incorporation or otherwise.",
      ["The person is a shareholder or member of a bankrupt corporation",
       "An amount is unpaid on the shares or the liability"],
      "Every shareholder or member of a bankrupt corporation is liable to "
      "contribute the amount unpaid on his shares of the capital"),
    R("BIA-77-2", "77(2)", "77", "definition", "the Act",
      "The amount a contributory must contribute under 77(1) is deemed an "
      "asset of the corporation and a debt payable to the trustee at once "
      "on the corporation's bankruptcy.",
      ["The amount is one the contributory is liable to contribute under "
       "77(1)"],
      "shall be deemed an asset of the corporation and a debt payable to "
      "the trustee forthwith on the bankruptcy of the corporation.",
      [E("deeming", "the unpaid contribution, as an asset and a debt",
         "shall be deemed an asset of the corporation and a debt payable to "
         "the trustee", "")]),
    R("BIA-78", "78", "78", "duty", "banker",
      "A banker who learns that an account holder is an undischarged "
      "bankrupt must at once inform the trustee of the account, and then "
      "make no payments out of it except under a court order or the "
      "trustee's instructions, unless one month passes after informing the "
      "trustee without instructions.",
      ["The banker has ascertained that the account holder is an "
       "undischarged bankrupt",
       "Payment restriction lifts if no instructions are received from the "
       "trustee within one month of the information"],
      "it is his duty forthwith to inform the trustee of the existence of "
      "the account",
      amounts=[("months after informing the trustee", 1, 1)]),
    R("BIA-79", "79", "79", "prohibition", "secured creditor",
      "Where the bankrupt's property is held as a pledge, hypothec, pawn or "
      "other security, the trustee may give written notice of intention to "
      "inspect it, and the person notified may not then realize the "
      "security until the trustee has had a reasonable opportunity to "
      "inspect and to exercise the right of redemption.",
      ["The property of the bankrupt is held as a pledge, hypothec, pawn or "
       "other security",
       "The trustee has given written notice of intention to inspect",
       "The trustee has not yet had a reasonable opportunity to inspect and "
       "to exercise the right of redemption"],
      "the person so notified is not thereafter entitled to realize the "
      "security until the person has given the trustee a reasonable "
      "opportunity of inspecting the property"),
    R("BIA-80", "80", "80", "exemption", "trustee",
      "A trustee who seized or disposed of property in the possession or "
      "on the premises of a bankrupt without notice of a claim is not "
      "personally liable for loss or damage, or for costs of proceedings to "
      "establish a claim, if it later appears that at the date of the "
      "bankruptcy the property was not the bankrupt's or was subject to an "
      "unregistered security or charge, unless the court finds the trustee "
      "negligent in its duties regarding the property.",
      ["The trustee seized or disposed of the property without notice of "
       "any claim",
       "At the date of the bankruptcy the property was not the bankrupt's "
       "or was subject to an unregistered security or charge",
       "The court is not of the opinion that the trustee was negligent"],
      "the trustee is not personally liable for any loss or damage arising "
      "from the seizure or disposal"),
]


# ---------------- s. 81: persons claiming property ----------------
DATA += [
    R("BIA-81-1", "81(1)", "81", "duty", "claimant",
      "A person who claims property, or an interest in it, in the "
      "bankrupt's possession at the time of the bankruptcy must file with "
      "the trustee a proof of claim verified by affidavit, giving its "
      "grounds and enough particulars to identify the property.",
      ["The property was in the possession of the bankrupt at the time of "
       "the bankruptcy",
       "The person claims the property or an interest in it"],
      "he shall file with the trustee a proof of claim verified by "
      "affidavit giving the grounds on which the claim is based and "
      "sufficient particulars to enable the property to be identified."),
    R("BIA-81-2", "81(2)", "81", "duty", "trustee",
      "Within 15 days after the claim is filed or after the first meeting "
      "of creditors, whichever is later, the trustee must either admit the "
      "claim and deliver the property, or send notice (in the prescribed "
      "manner) that it is disputed, with reasons. Unless the claimant "
      "appeals to the court within 15 days after the notice is sent, the "
      "claimant is deemed to have abandoned all right to the property, and "
      "the trustee may sell it free of the claimant's interest." + PRESC,
      ["A proof of claim was filed under 81(1)",
       "Deadline: the later of 15 days after filing and 15 days after the "
       "first meeting of creditors",
       "Deemed abandonment unless the claimant appeals within 15 days after "
       "the notice of dispute is sent"],
      "either admit the claim and deliver possession of the property to the "
      "claimant or send notice in the prescribed manner to the claimant "
      "that the claim is disputed",
      [E("deeming", "the claimant's interest, as abandoned to the trustee",
         "the claimant is deemed to have abandoned or relinquished all his "
         "or her right to or interest in the property to the trustee", "")],
      amounts=[("days to admit or dispute", 15, 1),
               ("days to appeal the notice of dispute", 15, 1)]),
    R("BIA-81-3", "81(3)", "81", "definition", "the Act",
      "The onus of establishing a claim to or in property under section 81 "
      "is on the claimant.",
      ["The claim is to or in property under section 81"],
      "The onus of establishing a claim to or in property under this "
      "section is on the claimant."),
    R("BIA-81-4", "81(4)", "81", "power", "trustee",
      "The trustee may send notice (in the prescribed manner) to anyone to "
      "prove their claim to property under section 81; unless that person "
      "files a proof of claim in the prescribed form within 15 days after "
      "the notice is sent, the trustee may, with leave of the court, sell "
      "or dispose of the property free of that person's interest." + PRESC,
      ["Notice to prove the claim was sent in the prescribed manner",
       "No proof of claim in the prescribed form filed within 15 days after "
       "the notice was sent",
       "Leave of the court for the sale or disposition"],
      "the trustee may then, with the leave of the court, sell or dispose "
      "of the property free of any right, title or interest of that person.",
      amounts=[("days to file a proof of claim after notice", 15, 1)]),
    R("BIA-81-5", "81(5)", "81", "prohibition", "any person",
      "No proceedings may be instituted to establish a claim to, or recover "
      "an interest in, property in the bankrupt's possession at the time of "
      "the bankruptcy, except as section 81 provides.",
      ["The property was in the possession of the bankrupt at the time of "
       "the bankruptcy"],
      "No proceedings shall be instituted to establish a claim to, or to "
      "recover any right or interest in, any property in the possession of "
      "a bankrupt at the time of the bankruptcy, except as provided in this "
      "section."),
    R("BIA-81-6", "81(6)", "81", "definition", "the Act",
      "Nothing in section 81 extends the rights of any person other than "
      "the trustee.",
      ["Applies to every person other than the trustee"],
      "Nothing in this section shall be construed as extending the rights "
      "of any person other than the trustee.",
      [E("forGreaterCertainty", "81", "Nothing in this section shall be "
         "construed as extending the rights",
         "An interpretive limit on section 81 as a whole.")]),
]

# ---------------- s. 81.1: unpaid supplier's right to repossess ----------------
DATA += [
    R("BIA-81.1-1", "81.1(1)", "81.1", "permission", "supplier",
      "An unpaid supplier who sold and delivered goods for use in the "
      "purchaser's business may have access to and repossess them at its "
      "own expense, and the purchaser, trustee or receiver must release "
      "them, if (a) a written demand in the prescribed form is presented "
      "within 15 days after the purchaser became bankrupt or subject to a "
      "receivership, (b) the goods were delivered within 30 days before "
      "that day, (c) when the demand is presented the goods are in the "
      "possession of the purchaser, trustee or receiver, identifiable, in "
      "the same state, not resold and not under an agreement for sale at "
      "arm's length, and (d) the balance owing is not paid forthwith after "
      "the demand." + PRESC,
      ["Goods sold and delivered for use in the purchaser's business and "
       "not fully paid for",
       "(a) Written demand in the prescribed form within 15 days after the "
       "purchaser became bankrupt or subject to a receivership",
       "(b) Goods delivered within 30 days before that day",
       "(c) At the demand, the goods are in the possession of the "
       "purchaser, trustee or receiver, identifiable as the supplier's "
       "unpaid goods, in the same state as on delivery, not resold at arm's "
       "length and not subject to an agreement for sale at arm's length",
       "(d) The entire balance owing is not paid forthwith after the demand"],
      "the supplier may have access to and repossess the goods at the "
      "supplier’s own expense, and the purchaser, trustee or receiver, or "
      "the purchaser’s agent or mandatary, as the case may be, shall "
      "release the goods, if",
      [E("subjectTo", "81.1", "Subject to this section",
         "The right is shaped by the rest of section 81.1.")],
      amounts=[("days after bankruptcy or receivership to demand", 15, 1),
               ("days before bankruptcy or receivership for delivery", 30, 1)],
      defLinks=["BIA-81.1-12-PSR", "BIA-81.1-12-R"]),
    R("BIA-81.1-2", "81.1(2)", "81.1", "definition", "the Act",
      "If the goods were partly paid for when the demand was presented, the "
      "right to repossess is read as a right (a) to repossess a portion "
      "proportional to the unpaid amount, or (b) to repossess all the goods "
      "on paying back the partial payment. The proportion in (a) divides by "
      "a variable (the price), which the expression type cannot state, so it "
      "stays in prose.",
      ["The goods were partly paid for when the demand under 81.1(1)(a) "
       "was presented"],
      "the supplier’s right to repossess under subsection (1) shall be read "
      "as a right",
      [E("deeming", "the right to repossess, as a proportional or "
         "repayment right", "shall be read as a right", "")],
      defLinks=["BIA-81.1-12-R"]),
    R("BIA-81.1-4", "81.1(4)", "81.1", "definition", "the Act",
      "If a notice of intention under 50.4 or a proposal was filed after "
      "delivery and before the bankruptcy or receivership, the 30-day "
      "delivery period in 81.1(1)(b) is the 30 days before the notice of "
      "intention was filed (or, if none, the proposal).",
      ["A notice of intention or proposal was filed after delivery and "
       "before the purchaser became bankrupt or subject to a receivership"],
      "the 30-day period referred to in paragraph (1)(b) is the 30-day "
      "period before the filing of the notice of intention",
      amounts=[("days before the filing", 30, 1)],
      defLinks=["BIA-81.1-12-PSR"]),
    R("BIA-81.1-5", "81.1(5)", "81.1", "definition", "the Act",
      "The supplier's right expires if not exercised within the 15-day "
      "period in 81.1(1)(a), unless the trustee, receiver or court extends "
      "it before it expires.",
      ["Not exercised within the 15-day period",
       "Not extended before expiry by the trustee, receiver or court"],
      "A supplier’s right to repossess goods under this section expires if "
      "not exercised within the 15-day period referred to in paragraph "
      "(1)(a)",
      amounts=[("days to exercise the right", 15, 1)],
      defLinks=["BIA-81.1-12-R"]),
    R("BIA-81.1-6", "81.1(6)", "81.1", "definition", "the Act",
      "The supplier's right ranks above every other claim or right against "
      "the purchaser in respect of the goods, other than that of a bona "
      "fide subsequent purchaser for value without notice of the demand.",
      ["Not against a bona fide subsequent purchaser for value without "
       "notice of the demand"],
      "a supplier’s right to repossess goods pursuant to this section ranks "
      "above every other claim or right against the purchaser in respect of "
      "those goods",
      [E("notwithstanding", "any other federal or provincial Act or law",
         "Notwithstanding any other federal or provincial Act or law", "")]),
    R("BIA-81.1-7", "81.1(7)", "81.1", "duty", "court",
      "The purchaser, trustee or receiver may apply to the court for "
      "directions on any matter under section 81.1, and the court must give "
      "in writing the directions it considers proper.",
      ["Application by the purchaser, trustee or receiver"],
      "the court shall give, in writing, such directions, if any, as it "
      "considers proper in the circumstances.",
      defLinks=["BIA-81.1-12-R"]),
    R("BIA-81.1-8", "81.1(8)", "81.1", "power", "court",
      "A supplier aggrieved by an act, omission or decision of the "
      "purchaser, trustee or receiver may apply to the court, which may make "
      "the order it considers proper.",
      ["The supplier is aggrieved by an act, omission or decision of the "
       "purchaser, trustee or receiver"],
      "the supplier may apply to the court and the court may make such "
      "order as it considers proper in the circumstances.",
      defLinks=["BIA-81.1-12-R"]),
    R("BIA-81.1-9", "81.1(9)", "81.1", "saving", "the Act",
      "Subsections 81.1(7) and (8) do not stop anyone exercising a right "
      "under 34(1) or section 37 (outside the block). A saving.",
      ["The right is one under subsection 34(1) or section 37"],
      "precludes a person from exercising any right that the person may "
      "have under subsection 34(1) or section 37.",
      [E("exception", "34(1) or section 37", "precludes a person from "
         "exercising any right that the person may have under subsection "
         "34(1) or section 37",
         "A saving of the rights to apply under 34(1) and 37 (no saving "
         "kind exists yet).")]),
    R("BIA-81.1-10", "81.1(10)", "81.1", "prohibition", "supplier",
      "A supplier who repossesses goods under section 81.1 is not entitled "
      "to be paid for them.",
      ["The supplier repossessed the goods under section 81.1"],
      "A supplier who repossesses goods pursuant to this section is not "
      "entitled to be paid for those goods."),
    R("BIA-81.1-11", "81.1(11)", "81.1", "saving", "the Act",
      "Section 81.1 does not stop a supplier exercising any right under "
      "provincial law. A saving.",
      ["The right arises under the law of a province"],
      "Nothing in this section precludes a supplier from exercising any "
      "right that the supplier may have under the law of a province.",
      [E("exception", "the law of a province", "Nothing in this section "
         "precludes a supplier from exercising any right",
         "A saving of provincial rights.")]),
    R("BIA-81.1-12-PSR", "81.1(12)", "81.1", "definition", "the Act",
      "In section 81.1, a person who is subject to a receivership is a "
      "person any of whose property is under the possession or control of "
      "a receiver.",
      ["Some property of the person is under the possession or control of "
       "a receiver"],
      "person who is subject to a receivership means a person in respect "
      "of whom any property is under the possession or control of a "
      "receiver.",
      defLinks=["BIA-81.1-12-R"]),
    R("BIA-81.1-12-R", "81.1(12)", "81.1", "definition", "the Act",
      "In section 81.1, receiver means a receiver within the meaning of "
      "subsection 243(2) (outside the block; cross-reference recorded "
      "here).",
      ["A receiver within the meaning of subsection 243(2)"],
      "receiver means a receiver within the meaning of subsection 243(2)."),
]

# ---------------- s. 81.2: farmers, fishermen and aquaculturists ----------------
DATA += [
    R("BIA-81.2-1", "81.2(1)", "81.2", "definition", "the Act",
      "A farmer, fisherman or aquaculturist who sold and delivered products "
      "for use in the purchaser's business within the fifteen days before "
      "the purchaser's bankruptcy (or the first day of a receiver under "
      "243(2)), was not fully paid by that day, and files a proof of claim "
      "in the prescribed form within thirty days after it, has a claim for "
      "the unpaid amount secured on all the purchaser's inventory as of "
      "that day. The security ranks above every other claim, right, charge "
      "or security against the inventory, whenever it arose, except a "
      "supplier's right under 81.1. The trustee's or receiver's liability "
      "on disposing of the inventory is rule BIA-81.2-1-L." + PRESC,
      ["(a) Products of agriculture, of the sea, lakes and rivers, or of "
       "aquaculture sold and delivered for use in the purchaser's business",
       "(b) Delivered within the fifteen days before the purchaser's "
       "bankruptcy or the first day on which there was a receiver (243(2)) "
       "in relation to the purchaser",
       "(c) Not fully paid as of that day",
       "(d) Proof of claim in the prescribed form filed within thirty days "
       "after that day"],
      "the claim of the farmer, fisherman or aquaculturist for the unpaid "
      "amount in respect of the products is secured by security on all the "
      "inventory of or held by the purchaser",
      [E("exception", "81.1", "except a supplier’s right, under section "
         "81.1, to repossess goods",
         "The supplier's repossession right outranks this security."),
       E("notwithstanding", "any other federal or provincial Act or law",
         "despite any other federal or provincial Act or law", "")],
      amounts=[("days before bankruptcy or receivership for delivery", 15, 1),
               ("days to file the proof of claim", 30, 1)],
      defLinks=["BIA-81.2-2-FARMER", "BIA-81.2-2-FISHERMAN",
                "BIA-81.2-2-AQUACULTURIST", "BIA-81.2-2-PAGR",
                "BIA-81.2-2-PSEA", "BIA-81.2-2-PAQ"]),
    R("BIA-81.2-1-L", "81.2(1)", "81.2", "duty", "trustee or receiver",
      "A trustee or receiver who takes possession of or in any way disposes "
      "of inventory covered by the 81.2(1) security is liable for the "
      "farmer's, fisherman's or aquaculturist's claim to the extent of the "
      "net amount realized on the disposition after deducting the cost of "
      "realization, and is subrogated to their rights to the extent of the "
      "amounts paid. Typed as lesser(claim, excess(realized, cost of "
      "realization)): a net amount realized cannot be below zero, so the "
      "inner difference is floored; the outer cap is the claim.",
      ["The trustee or receiver took possession of or disposed of inventory "
       "covered by the security"],
      "the trustee or receiver is liable for the claim of the farmer, "
      "fisherman or aquaculturist to the extent of the net amount realized "
      "on the disposition of that inventory, after deducting the cost of "
      "realization",
      defLinks=["BIA-81.2-2-FARMER", "BIA-81.2-2-FISHERMAN",
                "BIA-81.2-2-AQUACULTURIST"],
      formula={"lesser": [{"var": "claimAmount"},
                          {"excess": [{"var": "amountRealized"},
                                      {"var": "realizationCost"}]}]}),
    R("BIA-81.2-2-AQUACULTURE", "81.2(2)", "81.2", "definition", "the Act",
      "In section 81.2, aquaculture means the cultivation of aquatic plants "
      "and animals.",
      ["Cultivation of aquatic plants and animals"],
      "aquaculture means the cultivation of aquatic plants and animals;",
      defLinks=["BIA-81.2-2-APA"]),
    R("BIA-81.2-2-AQOP", "81.2(2)", "81.2", "definition", "the Act",
      "An aquaculture operation is any premises or site where aquaculture "
      "is carried out.",
      ["Premises or site where aquaculture is carried out"],
      "aquaculture operation means any premises or site where aquaculture "
      "is carried out;",
      defLinks=["BIA-81.2-2-AQUACULTURE"]),
    R("BIA-81.2-2-AQUACULTURIST", "81.2(2)", "81.2", "definition", "the Act",
      "Aquaculturist includes the owner, occupier, lessor and lessee of an "
      "aquaculture operation.",
      ["Owner, occupier, lessor or lessee of an aquaculture operation "
       "(inclusive definition)"],
      "aquaculturist includes the owner, occupier, lessor and lessee of an "
      "aquaculture operation;",
      defLinks=["BIA-81.2-2-AQOP"]),
    R("BIA-81.2-2-APA", "81.2(2)", "81.2", "definition", "the Act",
      "Aquatic plants and animals are plants and animals that live in an "
      "aquatic environment at most stages of their development or life "
      "cycles.",
      ["Live in an aquatic environment at most stages of development or "
       "life cycle"],
      "aquatic plants and animals means plants and animals that, at most "
      "stages of their development or life cycles, live in an aquatic "
      "environment;"),
    R("BIA-81.2-2-FARM", "81.2(2)", "81.2", "definition", "the Act",
      "Farm means land in Canada used for farming, which includes livestock "
      "raising, dairying, bee-keeping, fruit growing, the growing of trees "
      "and all tillage of the soil.",
      ["Land in Canada used for farming as described"],
      "farm means land in Canada used for the purpose of farming, which "
      "term includes livestock raising, dairying, bee-keeping, fruit "
      "growing, the growing of trees and all tillage of the soil;"),
    R("BIA-81.2-2-FARMER", "81.2(2)", "81.2", "definition", "the Act",
      "Farmer includes the owner, occupier, lessor and lessee of a farm.",
      ["Owner, occupier, lessor or lessee of a farm (inclusive "
       "definition)"],
      "farmer includes the owner, occupier, lessor and lessee of a farm;",
      defLinks=["BIA-81.2-2-FARM"]),
    R("BIA-81.2-2-FISH", "81.2(2)", "81.2", "definition", "the Act",
      "Fish includes shellfish, crustaceans and marine animals.",
      ["Inclusive definition"],
      "fish includes shellfish, crustaceans and marine animals;"),
    R("BIA-81.2-2-FISHERMAN", "81.2(2)", "81.2", "definition", "the Act",
      "A fisherman is a person whose business consists wholly or partly of "
      "fishing.",
      ["The person's business consists in whole or in part of fishing"],
      "fisherman means a person whose business consists in whole or in "
      "part of fishing;",
      defLinks=["BIA-81.2-2-FISHING"]),
    R("BIA-81.2-2-FISHING", "81.2(2)", "81.2", "definition", "the Act",
      "Fishing means fishing for or catching fish by any method.",
      ["Fishing for or catching fish by any method"],
      "fishing means fishing for or catching fish by any method;",
      defLinks=["BIA-81.2-2-FISH"]),
    R("BIA-81.2-2-PAGR", "81.2(2)", "81.2", "definition", "the Act",
      "Products of agriculture include (a) grain, hay, roots, vegetables, "
      "fruits, other crops and all other direct products of the soil, and "
      "(b) honey, livestock (alive or dead), dairy products, eggs and all "
      "other indirect products of the soil.",
      ["Direct products of the soil (a) or indirect products of the soil "
       "(b) (inclusive definition)"],
      "grain, hay, roots, vegetables, fruits, other crops and all other "
      "direct products of the soil"),
    R("BIA-81.2-2-PAQ", "81.2(2)", "81.2", "definition", "the Act",
      "Products of aquaculture include all cultivated aquatic plants and "
      "animals.",
      ["Cultivated aquatic plants and animals (inclusive definition)"],
      "products of aquaculture includes all cultivated aquatic plants and "
      "animals;",
      defLinks=["BIA-81.2-2-APA"]),
    R("BIA-81.2-2-PSEA", "81.2(2)", "81.2", "definition", "the Act",
      "Products of the sea, lakes and rivers include fish of all kinds, "
      "marine and freshwater organic and inorganic life and any substances "
      "extracted or derived from any water, but not products of "
      "aquaculture.",
      ["Fish, marine and freshwater life, and substances from any water",
       "Not products of aquaculture"],
      "products of the sea, lakes and rivers includes fish of all kinds, "
      "marine and freshwater organic and inorganic life and any substances "
      "extracted or derived from any water, but does not include products "
      "of aquaculture.",
      defLinks=["BIA-81.2-2-FISH", "BIA-81.2-2-PAQ"]),
    R("BIA-81.2-3", "81.2(3)", "81.2", "definition", "the Act",
      "For section 81.2, each thing within products of agriculture, "
      "products of aquaculture and products of the sea, lakes and rivers "
      "comprises that thing in any form or state, any part of it, and any "
      "product or by-product of or derived from it.",
      ["The thing is included in one of the three product definitions"],
      "comprises that thing in any form or state and any part thereof and "
      "any product or by-product thereof or derived therefrom.",
      defLinks=["BIA-81.2-2-PAGR", "BIA-81.2-2-PAQ", "BIA-81.2-2-PSEA"]),
    R("BIA-81.2-4", "81.2(4)", "81.2", "definition", "the Act",
      "For greater certainty, goods in section 81.1 include products of "
      "agriculture, of the sea, lakes and rivers, and of aquaculture.",
      ["The goods are products in one of the three classes"],
      "“goods” in section 81.1 includes products of agriculture, products "
      "of the sea, lakes and rivers, and products of aquaculture.",
      [E("forGreaterCertainty", "81.1(1)", "For greater certainty",
         "Confirms that farm, fish and aquaculture products are goods an "
         "unpaid supplier may repossess.")],
      defLinks=["BIA-81.2-2-PAGR", "BIA-81.2-2-PAQ", "BIA-81.2-2-PSEA"]),
    R("BIA-81.2-5", "81.2(5)", "81.2", "saving", "the Act",
      "Section 81.2 does not stop a farmer, fisherman or aquaculturist "
      "from exercising (a) the right to repossess under 81.1 or (b) any "
      "right under provincial law. A saving.",
      ["The right is under section 81.1 or the law of a province"],
      "Nothing in this section precludes a farmer, fisherman or "
      "aquaculturist from exercising",
      [E("exception", "81.1(1)", "Nothing in this section precludes a "
         "farmer, fisherman or aquaculturist from exercising",
         "A saving of the 81.1 repossession right and of provincial "
         "rights."),
       E("exception", "the law of a province", "Nothing in this section "
         "precludes a farmer, fisherman or aquaculturist from exercising")]),
]


# ---------------- s. 81.3: wage security in a bankruptcy (typed formulas) ----------------
WAGE = ("The cap is reduced by amounts already paid for those services, and "
        "floored at zero: secured = lesser(owed, excess(cap, paid)), where "
        "owed is the balance still owed after any such payment. ")
DISB = ("The cap is reduced by amounts already paid for those disbursements, "
        "and floored at zero: secured = lesser(owed, excess(cap, paid)), "
        "where owed is the balance still owed after any such payment. ")
DATA += [
    R("BIA-81.3-1", "81.3(1)", "81.3", "definition", "the Act",
      "The claim of a clerk, servant, travelling salesperson, labourer or "
      "worker owed wages, salaries, commissions or compensation by a "
      "bankrupt for services in the period from six months before the date "
      "of the initial bankruptcy event to the date of the bankruptcy is "
      "secured, as of the date of the bankruptcy, up to $2,000 less any "
      "amount the trustee or a receiver paid for those services, by "
      "security on the bankrupt's current assets on that date. " + WAGE +
      "Current assets (s. 2) is not encoded." + DIBE,
      ["The claimant is a clerk, servant, travelling salesperson, labourer "
       "or worker",
       "Owed wages, salaries, commissions or compensation for services "
       "rendered from six months before the date of the initial bankruptcy "
       "event to the date of the bankruptcy",
       "Secured amount: at most $2,000 less amounts paid by the trustee or "
       "a receiver for those services"],
      "is secured, as of the date of the bankruptcy, to the extent of "
      "$2,000 — less any amount paid for those services by the trustee or "
      "by a receiver — by security on the bankrupt’s current assets on the "
      "date of the bankruptcy.",
      amounts=[("cap, dollars", 2000, 1),
               ("months before the initial bankruptcy event", 6, 1)],
      defLinks=["BIA-81.3-9-COMP", "BIA-81.3-9-R"],
      formula={"lesser": [{"var": "owedWages"},
                          {"excess": [{"lit": "2000"},
                                      {"var": "paidWages"}]}]}),
    R("BIA-81.3-2", "81.3(2)", "81.3", "definition", "the Act",
      "For 81.3(1), commissions payable when goods are shipped, delivered "
      "or paid for, if that happens in the 81.3(1) period, are deemed earned "
      "in that period.",
      ["The commission is payable on shipment, delivery or payment",
       "The shipment, delivery or payment happened in the 81.3(1) period"],
      "are deemed to have been earned in that period.",
      [E("deeming", "commissions, as earned in the period",
         "are deemed to have been earned in that period", "")]),
    R("BIA-81.3-3", "81.3(3)", "81.3", "definition", "the Act",
      "The claim of a travelling salesperson owed money by a bankrupt for "
      "disbursements properly incurred in the bankrupt's business during "
      "the 81.3(1) period is secured, as of the date of the bankruptcy, up "
      "to $1,000 less any amount the trustee or a receiver paid for those "
      "disbursements, by security on the bankrupt's current assets on that "
      "date. " + DISB,
      ["The claimant is a travelling salesperson",
       "Owed money for disbursements properly incurred in and about the "
       "bankrupt's business during the 81.3(1) period",
       "Secured amount: at most $1,000 less amounts paid by the trustee or "
       "a receiver for those disbursements"],
      "is secured, as of the date of the bankruptcy, to the extent of "
      "$1,000 — less any amount paid for those disbursements by the trustee "
      "or by a receiver — by security on the bankrupt’s current assets on "
      "that date.",
      amounts=[("cap, dollars", 1000, 1)],
      defLinks=["BIA-81.3-9-R"],
      formula={"lesser": [{"var": "owedDisbursements"},
                          {"excess": [{"lit": "1000"},
                                      {"var": "paidDisbursements"}]}]}),
    R("BIA-81.3-4", "81.3(4)", "81.3", "definition", "the Act",
      "A security under section 81.3 ranks above every other claim, right, "
      "charge or security against the bankrupt's current assets, whenever "
      "it arose, except rights under sections 81.1 and 81.2 and amounts in "
      "67(3) deemed held in trust.",
      ["The competing claim is against the bankrupt's current assets"],
      "A security under this section ranks above every other claim, right, "
      "charge or security against the bankrupt’s current assets",
      [E("exception", "81.1(1)", "except rights under sections 81.1 and "
         "81.2 and amounts referred to in subsection 67(3) that have been "
         "deemed to be held in trust",
         "The unpaid supplier, the farmer, fisherman and aquaculturist "
         "security and the source-deduction deemed trusts outrank the wage "
         "security."),
       E("exception", "81.2(1)", "except rights under sections 81.1 and "
         "81.2"),
       E("exception", "67(3)", "amounts referred to in subsection 67(3) "
         "that have been deemed to be held in trust")]),
    R("BIA-81.3-5", "81.3(5)", "81.3", "duty", "trustee",
      "A trustee who disposes of current assets covered by the security is "
      "liable for the employee's claim up to the amount realized on the "
      "disposition, and is subrogated to the employee's rights for amounts "
      "the trustee paid." + LIAB,
      ["The trustee disposed of current assets covered by the security"],
      "the trustee is liable for the claim of the clerk, servant, "
      "travelling salesperson, labourer or worker to the extent of the "
      "amount realized on the disposition of the current assets",
      formula={"lesser": [{"var": "claimAmount"}, {"var": "amountRealized"}]}),
    R("BIA-81.3-6", "81.3(6)", "81.3", "prohibition", "officer or director",
      "No officer or director of the bankrupt is entitled to a claim "
      "secured under section 81.3.",
      ["The claimant is an officer or director of the bankrupt"],
      "No officer or director of the bankrupt is entitled to have a claim "
      "secured under this section.",
      [E("exception", "81.3(1)", "No officer or director of the bankrupt is "
         "entitled to have a claim secured under this section.",
         "Takes officers and directors out of both securities."),
       E("exception", "81.3(3)", "No officer or director of the bankrupt is "
         "entitled to have a claim secured under this section.")]),
    R("BIA-81.3-7", "81.3(7)", "81.3", "prohibition", "non-arm's length claimant",
      "A person not dealing at arm's length with the bankrupt in a "
      "transaction is not entitled to a security under section 81.3 for a "
      "claim from it, unless the trustee considers it reasonable to "
      "conclude, having regard to the circumstances (remuneration, terms, "
      "duration, nature and importance of the services), that they would "
      "have entered into a substantially similar transaction at arm's "
      "length." + ARM,
      ["The person was not dealing at arm's length with the bankrupt in "
       "respect of the transaction",
       "The trustee is not of the opinion that a substantially similar "
       "transaction would have been entered into at arm's length"],
      "is not entitled to have a claim arising from that transaction "
      "secured by this section unless, in the opinion of the trustee",
      [E("exception", "81.3(1)", "is not entitled to have a claim arising "
         "from that transaction secured by this section",
         "Takes non-arm's length claims out of both securities, unless the "
         "trustee's opinion saves them."),
       E("exception", "81.3(3)", "is not entitled to have a claim arising "
         "from that transaction secured by this section")]),
    R("BIA-81.3-8", "81.3(8)", "81.3", "duty", "claimant",
      "A claim under section 81.3 is proved by delivering to the trustee a "
      "proof of claim in the prescribed form." + PRESC,
      ["The claim is one referred to in section 81.3"],
      "A claim referred to in this section is proved by delivering to the "
      "trustee a proof of claim in the prescribed form."),
    R("BIA-81.3-9-COMP", "81.3(9)", "81.3", "definition", "the Act",
      "In section 81.3, compensation includes vacation pay but not "
      "termination or severance pay.",
      ["Includes vacation pay", "Excludes termination and severance pay"],
      "compensation includes vacation pay but does not include termination "
      "or severance pay."),
    R("BIA-81.3-9-R", "81.3(9)", "81.3", "definition", "the Act",
      "In section 81.3, receiver means a receiver within the meaning of "
      "243(2) or an interim receiver appointed under 46(1), 47(1) or "
      "47.1(1) (cross-references outside the block).",
      ["A receiver under 243(2), or an interim receiver under 46(1), 47(1) "
       "or 47.1(1)"],
      "receiver means a receiver within the meaning of subsection 243(2) or "
      "an interim receiver appointed under subsection 46(1), 47(1) or "
      "47.1(1)."),
]

# ---------------- s. 81.4: wage security in a receivership (typed formulas) ----------------
DATA += [
    R("BIA-81.4-1", "81.4(1)", "81.4", "definition", "the Act",
      "The claim of a clerk, servant, travelling salesperson, labourer or "
      "worker owed wages, salaries, commissions or compensation by a person "
      "subject to a receivership for services in the six months before the "
      "first day there was a receiver is secured, as of that day, up to "
      "$2,000 less any amount a receiver or trustee paid for those "
      "services, by security on the person's current assets in the "
      "receiver's possession or control. " + WAGE,
      ["The claimant is a clerk, servant, travelling salesperson, labourer "
       "or worker",
       "Owed by a person subject to a receivership for services rendered in "
       "the six months before the first day there was a receiver",
       "Secured amount: at most $2,000 less amounts paid by a receiver or "
       "trustee for those services"],
      "is secured, as of that day, to the extent of $2,000 — less any "
      "amount paid for those services by a receiver or trustee — by "
      "security on the person’s current assets that are in the possession "
      "or under the control of the receiver.",
      amounts=[("cap, dollars", 2000, 1),
               ("months before the first day of the receiver", 6, 1)],
      defLinks=["BIA-81.4-9-COMP", "BIA-81.4-9-PSR", "BIA-81.4-9-R"],
      formula={"lesser": [{"var": "owedWages"},
                          {"excess": [{"lit": "2000"},
                                      {"var": "paidWages"}]}]}),
    R("BIA-81.4-2", "81.4(2)", "81.4", "definition", "the Act",
      "For 81.4(1), commissions payable on shipment, delivery or payment "
      "within the six-month period are deemed earned in those six months.",
      ["Shipment, delivery or payment within the six-month period"],
      "are deemed to have been earned in those six months.",
      [E("deeming", "commissions, as earned in the six months",
         "are deemed to have been earned in those six months", "")]),
    R("BIA-81.4-3", "81.4(3)", "81.4", "definition", "the Act",
      "The claim of a travelling salesperson owed money by a person subject "
      "to a receivership for disbursements properly incurred in the "
      "person's business in the six months before the first day of the "
      "receiver is secured, as of that day, up to $1,000 less any amount a "
      "receiver or trustee paid for them, by security on the current assets "
      "in the receiver's possession or control. " + DISB,
      ["The claimant is a travelling salesperson",
       "Owed for disbursements properly incurred in the six months before "
       "the first day of the receiver",
       "Secured amount: at most $1,000 less amounts paid by a receiver or "
       "trustee"],
      "is secured, as of that day, to the extent of $1,000 — less any "
      "amount paid for those disbursements by a receiver or trustee — by "
      "security on the person’s current assets that are in the possession "
      "or under the control of the receiver.",
      amounts=[("cap, dollars", 1000, 1),
               ("months before the first day of the receiver", 6, 1)],
      defLinks=["BIA-81.4-9-PSR", "BIA-81.4-9-R"],
      formula={"lesser": [{"var": "owedDisbursements"},
                          {"excess": [{"lit": "1000"},
                                      {"var": "paidDisbursements"}]}]}),
    R("BIA-81.4-4", "81.4(4)", "81.4", "definition", "the Act",
      "A security under section 81.4 ranks above every other claim, right, "
      "charge or security against the person's current assets, whenever it "
      "arose, except rights under sections 81.1 and 81.2.",
      ["The competing claim is against the person's current assets"],
      "A security under this section ranks above every other claim, right, "
      "charge or security against the person’s current assets",
      [E("exception", "81.1(1)", "except rights under sections 81.1 and "
         "81.2.", "Unlike 81.3(4), no exception for 67(3) deemed trusts."),
       E("exception", "81.2(1)", "except rights under sections 81.1 and "
         "81.2.")]),
    R("BIA-81.4-5", "81.4(5)", "81.4", "duty", "receiver",
      "A receiver who takes possession of or disposes of current assets "
      "covered by the security is liable for the employee's claim up to "
      "the amount realized, and is subrogated to the employee's rights for "
      "amounts the receiver paid." + LIAB,
      ["The receiver took possession of or disposed of current assets "
       "covered by the security"],
      "the receiver is liable for the claim of the clerk, servant, "
      "travelling salesperson, labourer or worker to the extent of the "
      "amount realized on the disposition of the current assets",
      formula={"lesser": [{"var": "claimAmount"}, {"var": "amountRealized"}]}),
    R("BIA-81.4-6", "81.4(6)", "81.4", "prohibition", "officer or director",
      "No officer or director of the person subject to a receivership is "
      "entitled to a claim secured under section 81.4.",
      ["The claimant is an officer or director of the person"],
      "No officer or director of the person who is subject to a "
      "receivership is entitled to have a claim secured under this section.",
      [E("exception", "81.4(1)", "No officer or director of the person who "
         "is subject to a receivership is entitled to have a claim secured "
         "under this section.", "Takes officers and directors out of both "
         "securities."),
       E("exception", "81.4(3)", "No officer or director of the person who "
         "is subject to a receivership is entitled to have a claim secured "
         "under this section.")]),
    R("BIA-81.4-7", "81.4(7)", "81.4", "prohibition", "non-arm's length claimant",
      "A person not dealing at arm's length with the person subject to a "
      "receivership in a transaction is not entitled to a security under "
      "section 81.4 for a claim from it, unless the receiver considers it "
      "reasonable to conclude they would have entered into a substantially "
      "similar transaction at arm's length." + ARM,
      ["Not dealing at arm's length in respect of the transaction",
       "The receiver is not of the opinion that a substantially similar "
       "transaction would have been entered into at arm's length"],
      "is not entitled to have a claim arising from that transaction "
      "secured by this section unless, in the opinion of the receiver",
      [E("exception", "81.4(1)", "is not entitled to have a claim arising "
         "from that transaction secured by this section",
         "Takes non-arm's length claims out of both securities, unless the "
         "receiver's opinion saves them."),
       E("exception", "81.4(3)", "is not entitled to have a claim arising "
         "from that transaction secured by this section")]),
    R("BIA-81.4-8", "81.4(8)", "81.4", "duty", "claimant",
      "A claim under section 81.4 is proved by delivering to the receiver a "
      "proof of claim in the prescribed form." + PRESC,
      ["The claim is one referred to in section 81.4"],
      "A claim referred to in this section is proved by delivering to the "
      "receiver a proof of claim in the prescribed form."),
    R("BIA-81.4-9-COMP", "81.4(9)", "81.4", "definition", "the Act",
      "In section 81.4, compensation includes vacation pay but not "
      "termination or severance pay.",
      ["Includes vacation pay", "Excludes termination and severance pay"],
      "compensation includes vacation pay but does not include termination "
      "or severance pay."),
    R("BIA-81.4-9-PSR", "81.4(9)", "81.4", "definition", "the Act",
      "In section 81.4, a person who is subject to a receivership is a "
      "person any of whose property is in the possession or under the "
      "control of a receiver.",
      ["Some property is in the possession or under the control of a "
       "receiver"],
      "person who is subject to a receivership means a person any of whose "
      "property is in the possession or under the control of a receiver."),
    R("BIA-81.4-9-R", "81.4(9)", "81.4", "definition", "the Act",
      "In section 81.4, receiver means a receiver within the meaning of "
      "243(2) or an interim receiver appointed under 46(1), 47(1) or "
      "47.1(1).",
      ["A receiver under 243(2), or an interim receiver under 46(1), 47(1) "
       "or 47.1(1)"],
      "receiver means a receiver within the meaning of subsection 243(2) or "
      "an interim receiver appointed under subsection 46(1), 47(1) or "
      "47.1(1)."),
]

# ---------------- ss. 81.5 and 81.6: pension contribution securities ----------------
PBSR = (" The amounts are measured under the Pension Benefits Standards Act, "
        "1985, its Regulations and the Pooled Registered Pension Plans Act, "
        "outside the Act; the section adds no computation of its own, so no "
        "typed formula is carried." + PRESC)
DATA += [
    R("BIA-81.5-1", "81.5(1)", "81.5", "definition", "the Act",
      "If the bankrupt is an employer that participated or participates in "
      "a prescribed pension plan for its employees, the amounts unpaid to "
      "the plan's fund on the date of bankruptcy are secured on all the "
      "bankrupt's assets: (a) employee deductions for the fund; (b) for a "
      "federally regulated plan, the employer's normal cost, special "
      "payments, other unfunded liability or solvency deficiency amounts, "
      "defined contribution amounts and PRPP amounts; (c) for any other "
      "prescribed plan, the equivalent amounts as if federally "
      "regulated." + PBSR,
      ["The bankrupt is an employer that participated or participates in a "
       "prescribed pension plan for its employees",
       "The amounts are unpaid to the fund on the date of bankruptcy",
       "The amounts are of a kind listed in paragraph (a), (b) or (c)"],
      "the following amounts that are unpaid on the date of bankruptcy to "
      "the fund established for the purpose of the pension plan are secured "
      "by security on all the assets of the bankrupt:"),
    R("BIA-81.5-2", "81.5(2)", "81.5", "definition", "the Act",
      "A security under section 81.5 ranks above every other claim, right, "
      "charge or security against the bankrupt's assets, whenever it arose, "
      "except (a) rights under 81.1 and 81.2, (b) 67(3) deemed trust "
      "amounts and (c) securities under 81.3 and 81.4.",
      ["The competing claim is against the bankrupt's assets"],
      "A security under this section ranks above every other claim, right, "
      "charge or security against the bankrupt’s assets",
      [E("exception", "81.1(1)", "rights under sections 81.1 and 81.2;",
         "Five interests outrank the pension security."),
       E("exception", "81.2(1)", "rights under sections 81.1 and 81.2;"),
       E("exception", "67(3)", "amounts referred to in subsection 67(3) "
         "that have been deemed to be held in trust;"),
       E("exception", "81.3(1)", "securities under sections 81.3 and 81.4."),
       E("exception", "81.4(1)", "securities under sections 81.3 and "
         "81.4.")]),
    R("BIA-81.5-3", "81.5(3)", "81.5", "duty", "trustee",
      "A trustee who disposes of assets covered by the security is liable "
      "for the 81.5(1) amounts up to the amount realized, and is subrogated "
      "to the fund's rights for those amounts." + LIAB,
      ["The trustee disposed of assets covered by the security"],
      "the trustee is liable for the amounts referred to in subsection (1) "
      "to the extent of the amount realized on the disposition of the "
      "assets",
      formula={"lesser": [{"var": "claimAmount"}, {"var": "amountRealized"}]}),
    R("BIA-81.6-1", "81.6(1)", "81.6", "definition", "the Act",
      "If a person subject to a receivership is an employer that "
      "participated or participates in a prescribed pension plan, the "
      "amounts listed in (a) to (c) unpaid immediately before the first day "
      "there was a receiver are secured on all the person's assets." + PBSR,
      ["The person subject to a receivership is an employer in a prescribed "
       "pension plan for its employees",
       "The amounts are unpaid immediately before the first day there was a "
       "receiver",
       "The amounts are of a kind listed in paragraph (a), (b) or (c)"],
      "the following amounts that are unpaid immediately before the first "
      "day on which there was a receiver in relation to the person are "
      "secured by security on all the person’s assets:",
      defLinks=["BIA-81.6-4-PSR", "BIA-81.6-4-R"]),
    R("BIA-81.6-2", "81.6(2)", "81.6", "definition", "the Act",
      "A security under section 81.6 ranks above every other claim, right, "
      "charge or security against the person's assets, whenever it arose, "
      "except rights under 81.1 and 81.2 and securities under 81.3 and "
      "81.4.",
      ["The competing claim is against the person's assets"],
      "A security under this section ranks above every other claim, right, "
      "charge or security against the person’s assets",
      [E("exception", "81.1(1)", "except rights under sections 81.1 and "
         "81.2 and securities under sections 81.3 and 81.4.",
         "Four interests outrank the receivership pension security."),
       E("exception", "81.2(1)", "except rights under sections 81.1 and "
         "81.2 and securities under sections 81.3 and 81.4."),
       E("exception", "81.3(1)", "except rights under sections 81.1 and "
         "81.2 and securities under sections 81.3 and 81.4."),
       E("exception", "81.4(1)", "except rights under sections 81.1 and "
         "81.2 and securities under sections 81.3 and 81.4.")]),
    R("BIA-81.6-3", "81.6(3)", "81.6", "duty", "receiver",
      "A receiver who disposes of assets covered by the security is liable "
      "for the 81.6(1) amounts up to the amount realized, and is subrogated "
      "to the fund's rights for those amounts." + LIAB,
      ["The receiver disposed of assets covered by the security"],
      "the receiver is liable for the amounts referred to in subsection (1) "
      "to the extent of the amount realized on the disposition of the "
      "assets",
      formula={"lesser": [{"var": "claimAmount"}, {"var": "amountRealized"}]}),
    R("BIA-81.6-4-PSR", "81.6(4)", "81.6", "definition", "the Act",
      "In section 81.6, a person who is subject to a receivership is a "
      "person any of whose property is in the possession or under the "
      "control of a receiver.",
      ["Some property is in the possession or under the control of a "
       "receiver"],
      "person who is subject to a receivership means a person any of whose "
      "property is in the possession or under the control of a receiver."),
    R("BIA-81.6-4-R", "81.6(4)", "81.6", "definition", "the Act",
      "In section 81.6, receiver means a receiver within the meaning of "
      "243(2) or an interim receiver appointed under 46(1), 47(1) or "
      "47.1(1).",
      ["A receiver under 243(2), or an interim receiver under 46(1), 47(1) "
       "or 47.1(1)"],
      "receiver means a receiver within the meaning of subsection 243(2) or "
      "an interim receiver appointed under subsection 46(1), 47(1) or "
      "47.1(1)."),
]

# ---------------- s. 81.7: perishable fruits or vegetables ----------------
DATA += [
    R("BIA-81.7-1", "81.7(1)", "81.7", "definition", "the Act",
      "If a supplier sold perishable fruits or vegetables for use in the "
      "purchaser's business and has not been fully paid, the produce and "
      "any proceeds of sale are deemed held in trust by the purchaser for "
      "the supplier, if (a) the supplier gave notice in the invoice, or "
      "otherwise within 30 days of the purchaser's receipt, in the "
      "prescribed form and manner, of its intention to rely on its right as "
      "beneficial owner if the purchaser becomes bankrupt or subject to a "
      "receivership, (b) the purchaser has 30 days or less to pay the whole "
      "balance, and (c) the purchaser, trustee or receiver does not pay the "
      "balance when due under the invoice." + PRESC,
      ["The supplier sold perishable fruits or vegetables for use in the "
       "purchaser's business and is not fully paid",
       "(a) Notice in the invoice, or otherwise within 30 days of receipt, "
       "in the prescribed form and manner",
       "(b) Payment terms of 30 days or less for the whole balance",
       "(c) The whole balance is not paid when due under the invoice"],
      "are deemed to be held in trust by the purchaser for the supplier, if",
      [E("subjectTo", "81.7", "Subject to this section",
         "The trust is shaped by the rest of section 81.7."),
       E("deeming", "the produce and proceeds, as held in trust for the "
         "supplier", "are deemed to be held in trust by the purchaser for "
         "the supplier", "")],
      amounts=[("days after receipt to give notice", 30, 1),
               ("days or less to pay", 30, 1)],
      defLinks=["BIA-81.7-7-PFV", "BIA-81.7-7-POS", "BIA-81.7-7-R",
                "BIA-81.7-7-STR"]),
    R("BIA-81.7-2", "81.7(2)", "81.7", "definition", "the Act",
      "For greater certainty, 67(1)(a) applies once the produce and its "
      "proceeds are deemed held in trust under 81.7(1), so they are not "
      "divisible among the purchaser's creditors.",
      ["The produce and proceeds are deemed held in trust under 81.7(1)"],
      "paragraph 67(1)(a) applies once the perishable fruits or vegetables, "
      "as well as any of the proceeds of sale, are deemed to be held in "
      "trust",
      [E("forGreaterCertainty", "67(1)(a)", "For greater certainty",
         "Connects the produce trust to the trust exclusion in 67(1)(a).")],
      defLinks=["BIA-81.7-7-PFV", "BIA-81.7-7-POS"]),
    R("BIA-81.7-3", "81.7(3)", "81.7", "duty", "court",
      "The purchaser, trustee or receiver may apply to the court for "
      "directions on any matter under section 81.7, and the court must give "
      "in writing the directions it considers proper.",
      ["Application by the purchaser, trustee or receiver"],
      "the court shall give, in writing, the directions, if any, that it "
      "considers proper in the circumstances."),
    R("BIA-81.7-4", "81.7(4)", "81.7", "power", "court",
      "A supplier aggrieved by an act, omission or decision of the "
      "purchaser, trustee or receiver may apply to the court, which may make "
      "any order it considers proper.",
      ["The supplier is aggrieved by an act, omission or decision of the "
       "purchaser, trustee or receiver"],
      "the supplier may apply to the court and the court may make any order "
      "that it considers proper in the circumstances."),
    R("BIA-81.7-5", "81.7(5)", "81.7", "saving", "the Act",
      "Subsections 81.7(3) and (4) do not stop anyone exercising a right "
      "under 34(1) or section 37. A saving.",
      ["The right is one under subsection 34(1) or section 37"],
      "precludes a person from exercising any right that the person may "
      "have under subsection 34(1) or section 37.",
      [E("exception", "34(1) or section 37", "precludes a person from "
         "exercising any right that the person may have under subsection "
         "34(1) or section 37", "A saving.")]),
    R("BIA-81.7-6", "81.7(6)", "81.7", "definition", "the Act",
      "The general trust law of the province where the purchaser resided or "
      "carried on business when it became bankrupt applies to the trust, "
      "and prevails over section 81.7 to the extent of any inconsistency or "
      "conflict.",
      ["The province is where the purchaser resided or carried on business "
       "when it became bankrupt"],
      "the provisions of those laws prevail to the extent of the "
      "inconsistency or conflict.",
      [E("subjectTo", "provincial laws of general application on trusts",
         "in the event of any inconsistency or conflict between this "
         "section and the provisions of any of those laws, the provisions "
         "of those laws prevail",
         "Section 81.7 yields to provincial trust law on conflict.")]),
    R("BIA-81.7-7-PFV", "81.7(7)", "81.7", "definition", "the Act",
      "In section 81.7, perishable fruits or vegetables include perishable "
      "fruits and vegetables the purchaser has repackaged or transformed, "
      "so long as their nature remains unchanged.",
      ["Repackaged or transformed produce counts if its nature remains "
       "unchanged (inclusive definition)"],
      "perishable fruits or vegetables includes perishable fruits and "
      "vegetables that have been repackaged or transformed by the purchaser "
      "to the extent that the nature of the fruits or vegetables remains "
      "unchanged."),
    R("BIA-81.7-7-POS", "81.7(7)", "81.7", "definition", "the Act",
      "Proceeds of sale are the proceeds of the purchaser's sale of the "
      "produce subject to the trust, whether or not kept in a separate "
      "account or mixed with other funds.",
      ["Proceeds of the purchaser's sale of the produce subject to the "
       "trust", "Segregated or mixed"],
      "proceeds of sale means the proceeds from the sale by the purchaser "
      "of the perishable fruits or vegetables that are subject to the trust",
      defLinks=["BIA-81.7-7-PFV"]),
    R("BIA-81.7-7-R", "81.7(7)", "81.7", "definition", "the Act",
      "In section 81.7, receiver means a receiver within the meaning of "
      "243(2).",
      ["A receiver within the meaning of subsection 243(2)"],
      "receiver means a receiver within the meaning of subsection 243(2)."),
    R("BIA-81.7-7-STR", "81.7(7)", "81.7", "definition", "the Act",
      "Subject to a receivership, in relation to a person, means that some "
      "of the person's property is under the possession or control of a "
      "receiver.",
      ["Some property is under the possession or control of a receiver"],
      "in relation to a person, means in respect of whom any property is "
      "under the possession or control of a receiver.",
      defLinks=["BIA-81.7-7-R"]),
]


# ---------------- s. 82: patented articles ----------------
DATA += [
    R("BIA-82-1", "82(1)", "82", "permission", "trustee",
      "If the bankrupt's property vesting in the trustee includes articles "
      "subject to a patent or certificate of supplementary protection under "
      "the Patent Act that were sold to the bankrupt with restrictions or "
      "limitations, the trustee is not bound by them and may sell the "
      "articles free and clear of them. The Patent Act is not encoded.",
      ["The articles are subject to a patent or a certificate of "
       "supplementary protection under the Patent Act",
       "They were sold to the bankrupt subject to restrictions or "
       "limitations"],
      "the trustee is not bound by the restrictions or limitations but may "
      "sell and dispose of the articles free and clear of the restrictions "
      "or limitations."),
    R("BIA-82-2", "82(2)", "82", "permission", "manufacturer or vendor",
      "If the manufacturer or vendor objects to the trustee's disposition "
      "and gives written notice of the objection before the sale, it may "
      "buy the articles at their invoice prices, less any reasonable "
      "deduction for depreciation or deterioration.",
      ["The manufacturer or vendor objects to the disposition",
       "Written notice of the objection is given to the trustee before the "
       "sale or disposition"],
      "that manufacturer or vendor has the right to purchase the articles "
      "at their invoice prices, subject to any reasonable deduction for "
      "depreciation or deterioration."),
]

# ---------------- s. 83: copyright and manuscripts ----------------
DATA += [
    R("BIA-83-1", "83(1)", "83", "applicationGate", "the Act",
      "Despite anything in this or any other statute, the author's "
      "manuscripts and any copyright or interest in a copyright assigned to "
      "a publisher, printer, firm or person who becomes bankrupt are dealt "
      "with as paragraphs (a) to (c) provide. Each paragraph is its own rule.",
      ["The manuscripts or copyright were assigned, in whole or in part, to "
       "the publisher, printer, firm or person becoming bankrupt"],
      "the author’s manuscripts and any copyright or any interest in a "
      "copyright in whole or in part assigned to a publisher, printer, firm "
      "or person becoming bankrupt shall,",
      [E("notwithstanding", "anything in this Act or in any other statute",
         "Notwithstanding anything in this Act or in any other statute",
         "Overrides the vesting in the trustee (s. 71) for authors' rights.")]),
    R("BIA-83-1-a", "83(1)(a)", "83", "definition", "the Act",
      "If the work was not published and put on the market at the time of "
      "the bankruptcy and no expense was incurred on it, the manuscripts "
      "and copyright revert to the author or heirs, and any contract with "
      "the bankrupt terminates and is void (in Quebec, null).",
      ["Not published and put on the market at the time of the bankruptcy",
       "No expense incurred in connection with the work"],
      "if the work covered by the copyright has not been published and put "
      "on the market at the time of the bankruptcy and no expense has been "
      "incurred in connection with that work, revert and be delivered to "
      "the author or their heirs"),
    R("BIA-83-1-b", "83(1)(b)", "83", "definition", "the Act",
      "If the work was put into type in whole or part and the bankrupt "
      "incurred expenses, it reverts to the author on payment of those "
      "expenses, with the product of them, and the contract terminates; but "
      "if the author does not exercise this right within six months after "
      "the date of the bankruptcy, the trustee may carry out the original "
      "contract.",
      ["The work has been put into type in whole or in part",
       "The bankrupt incurred expenses",
       "The author pays the expenses within six months after the date of "
       "the bankruptcy; otherwise the trustee may carry out the contract"],
      "if the author does not exercise their rights under this paragraph "
      "within six months after the date of the bankruptcy, the trustee may "
      "carry out the original contract;",
      amounts=[("months after the date of the bankruptcy", 6, 1)]),
    R("BIA-83-1-c", "83(1)(c)", "83", "definition", "the Act",
      "If, at the end of six months from the date of the bankruptcy, the "
      "trustee decides not to carry out the contract, the work reverts to "
      "the author without expense and the contract terminates.",
      ["At the end of six months from the date of the bankruptcy the "
       "trustee decides not to carry out the contract"],
      "if the trustee at the end of the six-month period from the date of "
      "the bankruptcy decides not to carry out the contract, revert without "
      "expense to the author",
      amounts=[("months from the date of the bankruptcy", 6, 1)]),
    R("BIA-83-2", "83(2)", "83", "permission", "trustee",
      "If the work was published and on the market at the time of the "
      "bankruptcy, the trustee may sell or authorize sale or reproduction "
      "of copies, or perform or authorize performance of the work, subject "
      "to paragraphs (a) to (c).",
      ["The work was published and put on the market at the time of the "
       "bankruptcy"],
      "the trustee is entitled to sell, or authorize the sale or "
      "reproduction of, any copies of the published work, or to perform or "
      "authorize the performance of the work"),
    R("BIA-83-2-a", "83(2)(a)", "83", "duty", "trustee",
      "The author or heirs must be paid the royalties or share of profits "
      "the bankrupt would have had to pay.",
      ["The trustee exercises the 83(2) right"],
      "there shall be paid to the author or his heirs such sums by way of "
      "royalties or share of the profits as would have been payable by the "
      "bankrupt;"),
    R("BIA-83-2-b", "83(2)(b)", "83", "prohibition", "trustee",
      "Without the written consent of the author or heirs, the trustee may "
      "not assign the copyright, transfer the interest or license it, "
      "except on terms guaranteeing royalties or profit share at a rate not "
      "less than the bankrupt was liable to pay.",
      ["No written consent of the author or heirs",
       "The terms do not guarantee payment at a rate not less than the "
       "bankrupt's rate"],
      "the trustee is not, without the written consent of the author or "
      "his heirs, entitled to assign the copyright or transfer the interest "
      "or to grant any interest therein by licence or otherwise"),
    R("BIA-83-2-c", "83(2)(c)", "83", "definition", "the Act",
      "Any contract between the author or heirs and the bankrupt "
      "terminates and is void (in Quebec, null), except as to disposing "
      "under 83(2) of copies published and put on the market before the "
      "bankruptcy.",
      ["The work was published and put on the market at the time of the "
       "bankruptcy"],
      "except with respect to the disposal, under this subsection, of "
      "copies of the work published and put on the market before the "
      "bankruptcy."),
    R("BIA-83-3", "83(3)", "83", "duty", "trustee",
      "Before disposing of manufactured or marketable copies under section "
      "83, the trustee must offer in writing to the author or heirs the "
      "right to buy them at a price and on terms the trustee considers fair "
      "and proper.",
      ["The copies are manufactured or marketable copies of the copyright "
       "work in the estate",
       "Before their disposal under section 83"],
      "The trustee shall offer in writing to the author or his heirs the "
      "right to purchase the manufactured or marketable copies of the "
      "copyright work comprised in the estate of the bankrupt"),
]

# ---------------- ss. 84 to 84.2 ----------------
DATA += [
    R("BIA-84", "84", "84", "definition", "the Act",
      "Every sale of property by a trustee vests in the purchaser all the "
      "legal and equitable estate of the bankrupt in it.",
      ["The sale is made by the trustee"],
      "All sales of property made by a trustee vest in the purchaser all "
      "the legal and equitable estate of the bankrupt therein."),
    R("BIA-84.1-1", "84.1(1)", "84.1", "power", "court",
      "On a trustee's application, with notice to every party to an "
      "agreement, the court may assign the bankrupt's rights and "
      "obligations under it to a person the court specifies who agrees.",
      ["Application by the trustee on notice to every party to the "
       "agreement",
       "The assignee is specified by the court and agrees"],
      "a court may make an order assigning the rights and obligations of a "
      "bankrupt under the agreement to any person who is specified by the "
      "court and agrees to the assignment."),
    R("BIA-84.1-2-a", "84.1(2)(a)", "84.1", "prohibition", "trustee",
      "For an individual bankrupt, no 84.1(1) application may be made "
      "unless the individual is carrying on a business.",
      ["The bankrupt is an individual",
       "The individual is not carrying on a business"],
      "they may not make an application under subsection (1) unless they "
      "are carrying on a business;",
      [E("exception", "84.1(1)", "they may not make an application under "
         "subsection (1) unless they are carrying on a business",
         "Limits the assignment power for individual bankrupts.")]),
    R("BIA-84.1-2-b", "84.1(2)(b)", "84.1", "prohibition", "court",
      "For an individual bankrupt, only rights and obligations relating to "
      "the business may be assigned under 84.1(1).",
      ["The bankrupt is an individual",
       "The rights and obligations do not relate to the business"],
      "only rights and obligations in relation to the business may be "
      "assigned.",
      [E("exception", "84.1(1)", "only rights and obligations in relation "
         "to the business may be assigned",
         "Narrows what the court may assign for an individual.")]),
    R("BIA-84.1-3", "84.1(3)", "84.1", "exemption", "the Act",
      "The assignment power does not apply to rights and obligations not "
      "assignable by their nature, or arising under (a) an agreement made "
      "on or after the date of the bankruptcy, (b) an eligible financial "
      "contract, or (c) a collective agreement. Eligible financial contract "
      "and collective agreement (s. 2) are not encoded.",
      ["Not assignable by nature, or arising under a post-bankruptcy "
       "agreement, an eligible financial contract or a collective agreement "
       "(any)"],
      "does not apply in respect of rights and obligations that are not "
      "assignable by reason of their nature or that arise under",
      [E("exception", "84.1(1)", "does not apply in respect of rights and "
         "obligations that are not assignable by reason of their nature", "")]),
    R("BIA-84.1-4", "84.1(4)", "84.1", "duty", "court",
      "In deciding whether to assign, the court is to consider, among other "
      "things, (a) whether the assignee can perform the obligations and (b) "
      "whether assignment to that person is appropriate.",
      ["The court is deciding an 84.1(1) application"],
      "In deciding whether to make the order, the court is to consider, "
      "among other things,"),
    R("BIA-84.1-5", "84.1(5)", "84.1", "prohibition", "court",
      "The court may not order the assignment unless satisfied that all "
      "monetary defaults under the agreement, other than those arising only "
      "from the bankruptcy, insolvency or a non-monetary failure, will be "
      "remedied by the day the court fixes.",
      ["The court is not satisfied that the monetary defaults will be "
       "remedied by the day it fixes"],
      "The court may not make the order unless it is satisfied that all "
      "monetary defaults in relation to the agreement",
      [E("exception", "84.1(1)", "The court may not make the order unless",
         "A precondition on the assignment power.")]),
    R("BIA-84.1-6", "84.1(6)", "84.1", "duty", "applicant",
      "The applicant must send a copy of the order to every party to the "
      "agreement.",
      ["An 84.1(1) order was made"],
      "The applicant is to send a copy of the order to every party to the "
      "agreement."),
    R("BIA-84.2-1", "84.2(1)", "84.2", "prohibition", "any person",
      "No one may terminate or amend, or claim an accelerated payment or "
      "forfeiture of the term under, any agreement (including a security "
      "agreement) with a bankrupt individual only because of the "
      "individual's bankruptcy or insolvency.",
      ["The counterparty is a bankrupt individual",
       "The only reason is the bankruptcy or insolvency"],
      "No person may terminate or amend — or claim an accelerated payment "
      "or forfeiture of the term under — any agreement, including a "
      "security agreement, with a bankrupt individual by reason only of the "
      "individual’s bankruptcy or insolvency."),
    R("BIA-84.2-2", "84.2(2)", "84.2", "prohibition", "lessor",
      "If the agreement is a lease, the lessor may not terminate, amend or "
      "accelerate it only because of the bankruptcy or insolvency or "
      "because rent for a period before the time of the bankruptcy is "
      "unpaid.",
      ["The agreement is a lease",
       "The only reason is the bankruptcy, insolvency or pre-bankruptcy "
       "unpaid rent"],
      "the lessor may not terminate or amend, or claim an accelerated "
      "payment or forfeiture of the term under, the lease"),
    R("BIA-84.2-3", "84.2(3)", "84.2", "prohibition", "public utility",
      "No public utility may discontinue service to a bankrupt individual "
      "only because of the bankruptcy or insolvency or unpaid "
      "pre-bankruptcy services or material. Public utility (s. 2) is not "
      "encoded.",
      ["The customer is a bankrupt individual",
       "The only reason is the bankruptcy, insolvency or unpaid "
       "pre-bankruptcy services"],
      "No public utility may discontinue service to a bankrupt individual"),
    R("BIA-84.2-4", "84.2(4)", "84.2", "definition", "the Act",
      "Section 84.2 does not (a) stop anyone requiring cash payment for "
      "goods, services, leased property or other value provided after the "
      "time of the bankruptcy, or (b) require further advances of money or "
      "credit.",
      ["The consideration is provided after the time of the bankruptcy, or "
       "the question is a further advance (either)"],
      "Nothing in this section is to be construed as",
      [E("forGreaterCertainty", "84.2", "Nothing in this section is to be "
         "construed as", "An interpretive limit on section 84.2.")]),
    R("BIA-84.2-5", "84.2(5)", "84.2", "prohibition", "the Act",
      "Any agreement provision that in substance provides for or permits "
      "anything contrary to section 84.2 is of no force or effect.",
      ["The provision in substance is contrary to section 84.2"],
      "Any provision in an agreement that has the effect of providing for, "
      "or permitting, anything that, in substance, is contrary to this "
      "section is of no force or effect."),
    R("BIA-84.2-6", "84.2(6)", "84.2", "power", "court",
      "On application by a party to an agreement or a public utility, the "
      "court may declare that section 84.2 does not apply, or applies only "
      "to a stated extent, if the applicant shows it would likely cause the "
      "applicant significant financial hardship.",
      ["Application by a party to the agreement or a public utility",
       "The section would likely cause the applicant significant financial "
       "hardship"],
      "the court may declare that this section does not apply — or applies "
      "only to the extent declared by the court —",
      [E("exception", "84.2(1)", "the court may declare that this section "
         "does not apply", "The hardship relief reaches every protection "
         "in the section."),
       E("exception", "84.2(2)", "the court may declare that this section "
         "does not apply"),
       E("exception", "84.2(3)", "the court may declare that this section "
         "does not apply"),
       E("exception", "84.2(5)", "the court may declare that this section "
         "does not apply")]),
    R("BIA-84.2-7", "84.2(7)", "84.2", "exemption", "the Act",
      "84.2(1) does not apply (a) to an eligible financial contract, or (b) "
      "to stop a Canadian Payments Association member ceasing to act as "
      "clearing agent or group clearer for an insolvent person under the "
      "Canadian Payments Act and the Association's by-laws and rules. That "
      "Act is not encoded.",
      ["An eligible financial contract, or a CPA member ceasing to act as "
       "clearing agent or group clearer (either)"],
      "in respect of an eligible financial contract; or",
      [E("exception", "84.2(1)", "Subsection (1) does not apply", "")]),
    R("BIA-84.2-8", "84.2(8)", "84.2", "permission", "counterparty",
      "Despite section 69.3, for an eligible financial contract made before "
      "the time of the bankruptcy and terminated on or after it, the "
      "following are permitted, but only under the contract: (a) netting, "
      "set-off or compensation of obligations between the bankrupt and the "
      "other parties, and (b) any dealing with financial collateral, "
      "including its sale, foreclosure or surrender and set-off or "
      "application of its proceeds. Financial collateral (s. 2) is not "
      "encoded.",
      ["The eligible financial contract was entered into before the time "
       "of the bankruptcy and terminated on or after it",
       "The action accords with the contract's provisions"],
      "the following actions are permitted in respect of an eligible "
      "financial contract that is entered into before the time of the "
      "bankruptcy, and is terminated on or after that time, but only in "
      "accordance with the provisions of that contract:",
      [E("notwithstanding", "69.3(1)", "Despite section 69.3",
         "The text names section 69.3; the stay it overrides is 69.3(1). "
         "Lets netting and collateral dealings proceed through the "
         "bankruptcy stay.")]),
    R("BIA-84.2-9", "84.2(9)", "84.2", "definition", "the Act",
      "If net termination values under an 84.2(8) contract are owed by the "
      "bankrupt to another party, that party is deemed, for 69(1)(a) and "
      "69.1(1)(a), a creditor with a claim provable in bankruptcy for them. "
      "Net termination value and claim provable in bankruptcy (s. 2) are "
      "not encoded.",
      ["Net termination values under the contract are owed by the "
       "individual bankrupt to the other party"],
      "that other party is deemed, for the purposes of paragraphs 69(1)(a) "
      "and 69.1(1)(a), to be a creditor of the individual bankrupt with a "
      "claim provable in bankruptcy in respect of those net termination "
      "values.",
      [E("deeming", "the counterparty, as a creditor with a provable claim",
         "that other party is deemed, for the purposes of paragraphs "
         "69(1)(a) and 69.1(1)(a), to be a creditor", "")]),
]

# ---------------- s. 85: partnerships ----------------
DATA += [
    R("BIA-85-1", "85(1)", "85", "definition", "the Act",
      "The Act applies to limited partnerships as if they were ordinary "
      "partnerships, and when all the general partners become bankrupt the "
      "limited partnership's property vests in the trustee.",
      ["The partnership is a limited partnership"],
      "on all the general partners of a limited partnership becoming "
      "bankrupt, the property of the limited partnership vests in the "
      "trustee.",
      [E("deeming", "limited partnerships, as ordinary partnerships",
         "This Act applies to limited partnerships in like manner as if "
         "limited partnerships were ordinary partnerships",
         "The whole Act applies to limited partnerships as if they were "
         "ordinary partnerships.")]),
    R("BIA-85-2", "85(2)", "85", "power", "court",
      "If a member of a partnership becomes bankrupt, the court may "
      "authorize the trustee to bring an action in the names of the trustee "
      "and the bankrupt's partner, and any release of the debt by the "
      "partner is void (in Quebec, null).",
      ["A member of a partnership has become bankrupt"],
      "the court may authorize the trustee to commence and prosecute any "
      "action in the names of the trustee and of the bankrupt’s partner"),
    R("BIA-85-3", "85(3)", "85", "duty", "trustee",
      "Notice of the application under 85(2) must be given to the "
      "bankrupt's partner, who may show cause; the court may direct that the "
      "partner receive a proper share of the proceeds, and a partner who "
      "claims no benefit is to be indemnified against costs as the court "
      "directs.",
      ["An application under 85(2) is made"],
      "shall be given to the bankrupt’s partner, who may show cause against "
      "it"),
]


# ---------------- ss. 86 to 88: Crown claims ----------------
DATA += [
    R("BIA-86-1", "86(1)", "86", "definition", "the Act",
      "In a bankruptcy or proposal, all provable claims, including secured "
      "claims, of Her Majesty in right of Canada or a province or of a "
      "workers' compensation body rank as unsecured claims. Provable claim "
      "(s. 2) is not encoded.",
      ["The claim is a provable claim of Her Majesty in right of Canada or "
       "a province, or of a workers' compensation body",
       "In relation to a bankruptcy or proposal"],
      "all provable claims, including secured claims, of Her Majesty in "
      "right of Canada or a province or of any body under an Act respecting "
      "workers’ compensation,",
      [], defLinks=["BIA-86-1-WCB"]),
    R("BIA-86-1-WCB", "86(1)", "86", "definition", "the Act",
      "In sections 86 and 87, a workers' compensation body is any body "
      "under an Act respecting workers' compensation.",
      ["A body under an Act respecting workers' compensation"],
      "any body under an Act respecting workers’ compensation, in this "
      "section and in section 87 called a “workers’ compensation body”"),
    R("BIA-86-2-a", "86(2)(a)", "86", "exemption", "the Act",
      "86(1) does not apply to claims secured by a security or charge of a "
      "kind others can also obtain, under any law, or under federal or "
      "provincial legislation whose sole or principal purpose is not to "
      "secure Crown or workers' compensation claims.",
      ["The security or charge is of a kind persons other than Her Majesty "
       "or a workers' compensation body can obtain, under any law or under "
       "legislation not mainly aimed at securing Crown claims"],
      "to claims that are secured by a security or charge of a kind that "
      "can be obtained by persons other than Her Majesty or a workers’ "
      "compensation body",
      [E("exception", "86(1)", "does not apply", "Ordinary securities keep "
         "their rank in Crown hands.")],
      defLinks=["BIA-86-1-WCB"]),
    R("BIA-86-2-b", "86(2)(b)", "86", "exemption", "the Act",
      "86(1) does not apply, to the extent 87(2) provides, to claims secured "
      "by a statutory Crown security under 87(1) that is registered as that "
      "subsection requires.",
      ["The claim is secured by a security referred to in 87(1)",
       "The security is registered in accordance with 87(1)"],
      "to the extent provided in subsection 87(2), to claims that are "
      "secured by a security referred to in subsection 87(1), if the "
      "security is registered in accordance with that subsection.",
      [E("exception", "86(1)", "does not apply", ""),
       E("subjectTo", "87(2)(a)", "to the extent provided in subsection "
         "87(2)", "The registered Crown security keeps its rank only within "
         "87(2), encoded by paragraph."),
       E("subjectTo", "87(2)(b)", "to the extent provided in subsection "
         "87(2)")]),
    R("BIA-86-3", "86(3)", "86", "saving", "the Act",
      "86(1) does not affect (a) ITA 224(1.2) and (1.3), (b) CPP and EI Act "
      "provisions referring to ITA 224(1.2), or (c) similar provincial "
      "provisions for withheld income-tax-like sums or CPP-like "
      "contributions, which are deemed to have the same effect against any "
      "creditor, however secured, as ITA 224(1.2) or CPP 23(2). A saving." +
      CROWN,
      ["The provision is one listed in paragraphs (a) to (c)"],
      "does not affect the operation of",
      [E("exception", "ITA 224(1.2) and (1.3), and the CPP, EI Act and "
         "provincial provisions in 86(3)(b) and (c)",
         "does not affect the operation of",
         "A saving: preserves the source-deduction garnishment provisions "
         "from the effect of 86(1)."),
       E("deeming", "the provincial provision for (c)(i) sums, as ITA "
         "224(1.2)", "deemed to have the same effect and scope against any "
         "creditor, however secured, as subsection 224(1.2) of the Income "
         "Tax Act", ""),
       E("deeming", "the provincial provision for (c)(ii) sums, as CPP "
         "23(2)", "or as subsection 23(2) of the Canada Pension Plan in "
         "respect of a sum referred to in subparagraph (c)(ii)", ""),
       E("notwithstanding", "any Act of Canada or of a province or any "
         "other law", "despite any Act of Canada or of a province or any "
         "other law")]),
    R("BIA-87-1", "87(1)", "87", "definition", "the Act",
      "A security created by federal or provincial legislation for the sole "
      "or principal purpose of securing a claim of Her Majesty or a "
      "workers' compensation body is valid in a bankruptcy or proposal only "
      "if registered under a prescribed system before the date of the "
      "initial bankruptcy event." + DIBE + PRESC,
      ["The security is provided for in legislation for the sole or "
       "principal purpose of securing a Crown or workers' compensation "
       "claim",
       "Registered under a prescribed system of registration before the "
       "date of the initial bankruptcy event"],
      "is valid in relation to a bankruptcy or proposal only if the "
      "security is registered under a prescribed system of registration "
      "before the date of the initial bankruptcy event.",
      defLinks=["BIA-86-1-WCB"]),
    R("BIA-87-2-a", "87(2)(a)", "87", "definition", "the Act",
      "In a bankruptcy or proposal, a registered 87(1) security is "
      "subordinate to securities for which every step to make them "
      "effective against other creditors was taken before its "
      "registration.",
      ["The security is one referred to in 87(1), registered under it"],
      "is subordinate to securities in respect of which all steps necessary "
      "to make them effective against other creditors were taken before "
      "that registration;"),
    R("BIA-87-2-b", "87(2)(b)", "87", "definition", "the Act",
      "In a bankruptcy or proposal, a registered 87(1) security is valid "
      "only for amounts owing to Her Majesty or a workers' compensation "
      "body at the time of registration, plus interest accruing after.",
      ["The security is one referred to in 87(1), registered under it"],
      "is valid only in respect of amounts owing to Her Majesty or a "
      "workers’ compensation body at the time of that registration, plus "
      "any interest subsequently accruing on those amounts.",
      defLinks=["BIA-86-1-WCB"]),
    R("BIA-88", "88", "88", "prohibition", "court",
      "In a bankruptcy or proposal, no order may be made under the Act that "
      "would subordinate financial collateral. Financial collateral (s. 2) "
      "is not encoded.",
      ["The order would have the effect of subordinating financial "
       "collateral"],
      "no order may be made under this Act if the order would have the "
      "effect of subordinating financial collateral."),
]

# ---------------- s. 95: preferences ----------------
DATA += [
    R("BIA-95-1-a", "95(1)(a)", "95", "definition", "the Act",
      "A transfer of property, provision of services, charge, payment, "
      "obligation or judicial proceeding by an insolvent person in favour "
      "of an arm's length creditor (or a person in trust for it), with a "
      "view to giving that creditor a preference over another, is void as "
      "against the trustee (in Quebec, may not be set up against it) if "
      "made in the period from three months before the date of the initial "
      "bankruptcy event to the date of the bankruptcy. Insolvent person "
      "(s. 2) is not encoded." + ARM + DIBE,
      ["Made, incurred, taken or suffered by an insolvent person",
       "In favour of a creditor dealing at arm's length, or a person in "
       "trust for that creditor",
       "With a view to giving that creditor a preference over another "
       "creditor",
       "In the period from three months before the date of the initial "
       "bankruptcy event to the date of the bankruptcy"],
      "with a view to giving that creditor a preference over another "
      "creditor is void as against — or, in Quebec, may not be set up "
      "against — the trustee",
      amounts=[("months before the initial bankruptcy event", 3, 1)],
      defLinks=["BIA-95-3-CREDITOR"]),
    R("BIA-95-1-b", "95(1)(b)", "95", "definition", "the Act",
      "The same, in favour of a creditor not dealing at arm's length, that "
      "has the effect of giving that creditor a preference (no intent "
      "needed), is void as against the trustee if made in the period from "
      "12 months before the date of the initial bankruptcy event to the "
      "date of the bankruptcy." + ARM + DIBE,
      ["Made, incurred, taken or suffered by an insolvent person",
       "In favour of a creditor not dealing at arm's length, or a person in "
       "trust for that creditor",
       "Has the effect of giving that creditor a preference over another "
       "creditor",
       "In the period from 12 months before the date of the initial "
       "bankruptcy event to the date of the bankruptcy"],
      "that has the effect of giving that creditor a preference over "
      "another creditor is void as against",
      amounts=[("months before the initial bankruptcy event", 12, 1)],
      defLinks=["BIA-95-3-CREDITOR"]),
    R("BIA-95-2", "95(2)", "95", "definition", "the Act",
      "If a 95(1)(a) transaction has the effect of giving the creditor a "
      "preference, it is presumed, absent evidence to the contrary, to have "
      "been made with a view to the preference, even if made under "
      "pressure, and evidence of pressure is not admissible to support it.",
      ["The transaction is one referred to in 95(1)(a)",
       "It has the effect of giving the creditor a preference",
       "No evidence to the contrary (pressure evidence is inadmissible)"],
      "it is, in the absence of evidence to the contrary, presumed to have "
      "been made, incurred, taken or suffered with a view to giving the "
      "creditor the preference",
      defLinks=["BIA-95-3-CREDITOR"]),
    R("BIA-95-2.1", "95(2.1)", "95", "definition", "the Act",
      "95(2) does not apply, and the parties are deemed to deal at arm's "
      "length, for (a) a margin deposit by a clearing member with a "
      "clearing house, or (b) a transfer, charge or payment in connection "
      "with financial collateral under an eligible financial contract.",
      ["A margin deposit by a clearing member with a clearing house, or a "
       "financial collateral transfer, charge or payment under an eligible "
       "financial contract (either)"],
      "does not apply, and the parties are deemed to be dealing with each "
      "other at arm’s length, in respect of the following:",
      [E("exception", "95(2)", "Subsection (2) does not apply",
         "No presumed intent for margin deposits and financial collateral."),
       E("deeming", "the parties, as dealing at arm's length",
         "the parties are deemed to be dealing with each other at arm’s "
         "length", "Moves these transactions under 95(1)(a), not (b).")],
      defLinks=["BIA-95-3-MD", "BIA-95-3-CM", "BIA-95-3-CH"]),
    R("BIA-95-3-CH", "95(3)", "95", "definition", "the Act",
      "In section 95, a clearing house is a body that acts as intermediary "
      "for its clearing members in effecting securities transactions.",
      ["Acts as intermediary for clearing members in securities "
       "transactions"],
      "clearing house means a body that acts as an intermediary for its "
      "clearing members in effecting securities transactions;"),
    R("BIA-95-3-CM", "95(3)", "95", "definition", "the Act",
      "A clearing member is a person in the business of effecting "
      "securities transactions who uses a clearing house as intermediary.",
      ["In the business of effecting securities transactions",
       "Uses a clearing house as intermediary"],
      "clearing member means a person engaged in the business of effecting "
      "securities transactions who uses a clearing house as intermediary;",
      defLinks=["BIA-95-3-CH"]),
    R("BIA-95-3-CREDITOR", "95(3)", "95", "definition", "the Act",
      "In section 95, creditor includes a surety or guarantor for the debt "
      "due to the creditor.",
      ["Includes a surety or guarantor for the debt (inclusive "
       "definition)"],
      "creditor includes a surety or guarantor for the debt due to the "
      "creditor;"),
    R("BIA-95-3-MD", "95(3)", "95", "definition", "the Act",
      "A margin deposit is a payment, deposit or transfer to a clearing "
      "house under its rules to assure or fulfil a clearing member's "
      "obligations in securities transactions, including futures, options "
      "or other derivatives.",
      ["Payment, deposit or transfer to a clearing house under its rules",
       "To assure the performance of, or fulfil, a clearing member's "
       "obligations in securities transactions"],
      "margin deposit means a payment, deposit or transfer to a clearing "
      "house under the rules of the clearing house to assure the "
      "performance of the obligations of a clearing member",
      defLinks=["BIA-95-3-CH", "BIA-95-3-CM"]),
]

# ---------------- s. 96: transfers at undervalue (typed formula) ----------------
DATA += [
    R("BIA-96-1", "96(1)", "96", "power", "court",
      "On the trustee's application, the court may declare a transfer at "
      "undervalue void as against the trustee (in Quebec, not opposable), "
      "or order a party to it or any person privy to it, or all of them, to "
      "pay the estate the difference between the value of the consideration "
      "received by the debtor and the value of the consideration given by "
      "the debtor, if paragraph (a) or (b) is met. The payment measure is "
      "typed as given minus received, with no floor: the rule applies only "
      "to a transfer at undervalue, where the consideration given exceeds "
      "the consideration received, so the difference is positive and the "
      "text carries no floor words; the text names the two values in the "
      "other order. Transfer at undervalue (s. 2) is not encoded.",
      ["Application by the trustee",
       "The transaction is a transfer at undervalue",
       "Paragraph (a) or (b) is met"],
      "pay to the estate the difference between the value of the "
      "consideration received by the debtor and the value of the "
      "consideration given by the debtor",
      defLinks=["BIA-96-3"],
      formula={"sub": [{"var": "considerationGiven"},
                       {"var": "considerationReceived"}]}),
    R("BIA-96-1-a", "96(1)(a)", "96", "definition", "the Act",
      "Arm's length branch: the party dealt at arm's length with the "
      "debtor and (i) the transfer occurred in the period from one year "
      "before the date of the initial bankruptcy event to the date of the "
      "bankruptcy, (ii) the debtor was insolvent at the time or rendered "
      "insolvent by it, and (iii) the debtor intended to defraud, defeat "
      "or delay a creditor (all three)." + ARM + DIBE,
      ["The party was dealing at arm's length with the debtor",
       "(i) Transfer within one year before the date of the initial "
       "bankruptcy event to the date of the bankruptcy",
       "(ii) Debtor insolvent at the time or rendered insolvent by it",
       "(iii) Debtor intended to defraud, defeat or delay a creditor"],
      "the debtor intended to defraud, defeat or delay a creditor; or",
      amounts=[("years before the initial bankruptcy event", 1, 1)]),
    R("BIA-96-1-b", "96(1)(b)", "96", "definition", "the Act",
      "Non-arm's length branch: the party did not deal at arm's length "
      "with the debtor and either (i) the transfer occurred in the one-year "
      "period, or (ii) it occurred in the period from five years before the "
      "date of the initial bankruptcy event to the day before the one-year "
      "period begins and (A) the debtor was insolvent or rendered insolvent "
      "by it, or (B) the debtor intended to defraud, defeat or delay a "
      "creditor." + ARM + DIBE,
      ["The party was not dealing at arm's length with the debtor",
       "(i) Transfer within the one-year period; or (ii) within the earlier "
       "four years of the five-year period and (A) insolvency or (B) intent "
       "to defraud, defeat or delay a creditor"],
      "the transfer occurred during the period that begins on the day that "
      "is five years before the date of the initial bankruptcy event",
      amounts=[("years before the initial bankruptcy event, near period", 1, 1),
               ("years before the initial bankruptcy event, far period", 5, 1)]),
    R("BIA-96-2", "96(2)", "96", "duty", "trustee",
      "In the application the trustee must state, in the trustee's "
      "opinion, the fair market value of the property or services and the "
      "value of the actual consideration given or received by the debtor; "
      "absent evidence to the contrary, the values the trustee states are "
      "the values on which the court's findings rest.",
      ["The trustee applies under section 96"],
      "the trustee shall state what, in the trustee’s opinion, was the fair "
      "market value of the property or services"),
    R("BIA-96-3", "96(3)", "96", "definition", "the Act",
      "In section 96, a person who is privy is a person not dealing at "
      "arm's length with a party to a transfer who, by reason of the "
      "transfer, directly or indirectly receives a benefit or causes a "
      "benefit to be received by another person." + ARM,
      ["Not dealing at arm's length with a party to the transfer",
       "By reason of the transfer, receives a benefit or causes a benefit "
       "to be received by another, directly or indirectly"],
      "a person who is privy means a person who is not dealing at arm’s "
      "length with a party to a transfer and, by reason of the transfer, "
      "directly or indirectly, receives a benefit or causes a benefit to be "
      "received by another person."),
]

# ---------------- s. 97: protected transactions ----------------
DATA += [
    R("BIA-97-1", "97(1)", "97", "definition", "the Act",
      "No payment, contract, dealing or transaction to, by or with a "
      "bankrupt between the date of the initial bankruptcy event and the "
      "date of the bankruptcy is valid, except (a) a payment by the "
      "bankrupt to a creditor, (b) a payment or delivery to the bankrupt, "
      "(c) a transfer by the bankrupt for adequate valuable consideration, "
      "and (d) a contract, dealing or transaction (including giving "
      "security) by or with the bankrupt for adequate valuable "
      "consideration, which are valid if made in good faith, subject to the "
      "Act's rules on executions and other process and on preferences and "
      "transfers at undervalue." + DIBE,
      ["Between the date of the initial bankruptcy event and the date of "
       "the bankruptcy",
       "Valid only if within (a) to (d) and made in good faith"],
      "No payment, contract, dealing or transaction to, by or with a "
      "bankrupt made between the date of the initial bankruptcy event and "
      "the date of the bankruptcy is valid, except the following",
      [E("subjectTo", "70(1)", "subject to the provisions of "
         "this Act with respect to the effect of bankruptcy on an execution, "
         "attachment or other process against property",
         "The protected transactions still yield to s. 70 and the "
         "preference and undervalue rules."),
       E("subjectTo", "95(1)(a)", "subject to the provisions of this Act "
         "respecting preferences and transfers at undervalue"),
       E("subjectTo", "95(1)(b)", "subject to the provisions of this Act "
         "respecting preferences and transfers at undervalue"),
       E("subjectTo", "96(1)", "subject to the provisions of this Act "
         "respecting preferences and transfers at undervalue")],
      defLinks=["BIA-97-2"]),
    R("BIA-97-2", "97(2)", "97", "definition", "the Act",
      "Adequate valuable consideration means, in 97(1)(c), consideration of "
      "fair and reasonable money value relative to the property transferred "
      "and, in 97(1)(d), relative to the known or reasonably anticipated "
      "benefits of the contract, dealing or transaction.",
      ["For 97(1)(c): fair and reasonable money value relative to the "
       "property transferred",
       "For 97(1)(d): fair and reasonable money value relative to the known "
       "or reasonably anticipated benefits"],
      "means a consideration of fair and reasonable money value with "
      "relation to that of the property assigned or transferred"),
    R("BIA-97-3", "97(3)", "97", "definition", "the Act",
      "The law of set-off or compensation applies to all claims against the "
      "estate and all trustee actions to recover debts due to the bankrupt, "
      "as if the bankrupt were the party, except so far as the Act's rules "
      "on frauds or fraudulent preferences affect the set-off.",
      ["The claim is against the estate, or the action is by the trustee "
       "to recover a debt due to the bankrupt"],
      "The law of set-off or compensation applies to all claims made "
      "against the estate of the bankrupt",
      [E("exception", "95(1)(a)", "except in so far as any claim for "
         "set-off or compensation is affected by the provisions of this Act "
         "respecting frauds or fraudulent preferences",
         "Set-off yields to the preference rules."),
       E("exception", "95(1)(b)", "except in so far as any claim for "
         "set-off or compensation is affected by the provisions of this Act "
         "respecting frauds or fraudulent preferences")]),
]

# ---------------- ss. 98 to 99 ----------------
DATA += [
    R("BIA-98-1", "98(1)", "98", "definition", "the Act",
      "If a person acquired the bankrupt's property under a transaction "
      "that is void or voidable and set aside (in Quebec, null or "
      "annullable and set aside) and has sold, disposed of, realized or "
      "collected it, the money or other proceeds, further disposed of or "
      "not, are deemed the property of the trustee.",
      ["The transaction is void or voidable and set aside",
       "The person sold, disposed of, realized or collected the property"],
      "the money or other proceeds, whether further disposed of or not, "
      "shall be deemed the property of the trustee.",
      [E("deeming", "the proceeds, as property of the trustee",
         "shall be deemed the property of the trustee", "")]),
    R("BIA-98-2", "98(2)", "98", "power", "trustee",
      "The trustee may recover the property, its value, or the money or "
      "proceeds from the person who acquired it from the bankrupt or any "
      "other person to whom the proceeds were passed, as fully as if it had "
      "not been sold, disposed of, realized or collected.",
      ["The property falls under 98(1)"],
      "The trustee may recover the property or the value thereof or the "
      "money or proceeds therefrom from the person who acquired it from the "
      "bankrupt"),
    R("BIA-98-3", "98(3)", "98", "exemption", "good faith purchaser",
      "Despite 98(1), a person to whom the property was sold who paid "
      "adequate valuable consideration in good faith is not subject to "
      "section 98; the trustee's recourse is solely against the person who "
      "dealt with the bankrupt, for the consideration paid or its value.",
      ["The person paid or gave adequate valuable consideration in good "
       "faith"],
      "he is not subject to the operation of this section but the "
      "trustee’s recourse shall be solely against the person entering into "
      "the transaction with the bankrupt",
      [E("notwithstanding", "98(1)", "Notwithstanding subsection (1)",
         "Protects the good faith purchaser for value."),
       E("exception", "98(2)", "he is not subject to the operation of this "
         "section", "")]),
    R("BIA-98-4", "98(4)", "98", "definition", "the Act",
      "Where the consideration on any sale or resale of the property "
      "remains unsatisfied, the trustee is subrogated to the vendor's "
      "rights to compel payment.",
      ["The consideration remains unsatisfied"],
      "the trustee is subrogated to the rights of the vendor to compel "
      "payment or satisfaction."),
    R("BIA-98.1-1", "98.1(1)", "98.1", "definition", "the Act",
      "If a person in trade or business assigns existing or future book "
      "debts (or a class or part of them) and later becomes bankrupt, the "
      "assignment is void as against the trustee (in Quebec, not "
      "opposable) for book debts unpaid at the date of the bankruptcy.",
      ["The assignor was engaged in a trade or business",
       "The assignment covers existing or future book debts, or a class or "
       "part of them",
       "The assignor later became bankrupt",
       "The book debts were unpaid at the date of the bankruptcy"],
      "the assignment of book debts is void as against, or, in the "
      "Province of Quebec, may not be set up against, the trustee with "
      "respect to any book debts that have not been paid at the date of the "
      "bankruptcy.",
      [],
      defLinks=["BIA-98.1-4"]),
    R("BIA-98.1-2", "98.1(2)", "98.1", "exemption", "the Act",
      "98.1(1) does not apply to an assignment registered under a "
      "provincial statute for registering assignments of book debts, if "
      "valid under provincial law.",
      ["Registered under a provincial book debts registration statute",
       "Valid under the laws of the province"],
      "does not apply to an assignment of book debts that is registered "
      "under any statute of any province providing for the registration of "
      "assignments of book debts",
      [E("exception", "98.1(1)", "does not apply to an assignment of book "
         "debts that is registered", "")],
      defLinks=["BIA-98.1-4"]),
    R("BIA-98.1-3", "98.1(3)", "98.1", "exemption", "the Act",
      "98.1(1) does not avoid an assignment of book debts due at the "
      "assignment from specified debtors, of debts growing due under "
      "specified contracts, or of book debts included in a good faith "
      "transfer of a business for adequate valuable consideration.",
      ["Book debts from specified debtors, debts under specified "
       "contracts, or book debts in a good faith business transfer for "
       "adequate valuable consideration (any)"],
      "renders void or, in the Province of Quebec, null any assignment of "
      "book debts due at the date of the assignment from specified debtors",
      [E("exception", "98.1(1)", "Nothing in subsection (1) renders void",
         "")],
      defLinks=["BIA-98.1-4"]),
    R("BIA-98.1-4", "98.1(4)", "98.1", "definition", "the Act",
      "In section 98.1, assignment includes assignment by way of security, "
      "hypothec and other charges on book debts.",
      ["Inclusive definition"],
      "assignment includes assignment by way of security, hypothec and "
      "other charges on book debts."),
    R("BIA-99-1", "99(1)", "99", "definition", "the Act",
      "Transactions by a bankrupt with a person dealing in good faith and "
      "for value, concerning property the bankrupt acquired after the "
      "bankruptcy, are valid against the trustee if completed before the "
      "trustee intervenes, and the trustee's vested interest passes as "
      "needed to give them effect.",
      ["The property was acquired by the bankrupt after the bankruptcy",
       "The other person dealt in good faith and for value",
       "Completed before any intervention by the trustee"],
      "if completed before any intervention by the trustee, are valid "
      "against the trustee"),
    R("BIA-99-2", "99(2)", "99", "definition", "the Act",
      "For section 99, a banker's receipt of money, securities or "
      "negotiable instruments from or at the direction of a bankrupt, and "
      "any payment or delivery by the banker to or at the bankrupt's "
      "direction, is deemed a transaction with the banker dealing for "
      "value.",
      ["The banker received or paid out money, a security or a negotiable "
       "instrument from, to or at the direction of the bankrupt"],
      "shall be deemed to be a transaction by the bankrupt with his banker "
      "dealing with him for value.",
      [E("deeming", "banking receipts and payments, as transactions for "
         "value", "shall be deemed to be a transaction by the bankrupt with "
         "his banker dealing with him for value", "")]),
]

# ---------------- s. 101: dividends, redemptions and compensation ----------------
DATA += [
    R("BIA-101-1", "101(1)", "101", "power", "court",
      "If a bankrupt corporation paid a dividend (other than a stock "
      "dividend), redeemed or purchased its shares for cancellation, or paid "
      "termination pay, severance pay, incentive or other benefits to a "
      "director, officer or manager, in the period from one year before the "
      "date of the initial bankruptcy event to the date of the bankruptcy "
      "(both included), the court may, on the trustee's application, "
      "inquire whether it occurred when the corporation was insolvent or "
      "rendered it insolvent." + DIBE,
      ["The corporation is bankrupt",
       "A dividend (not a stock dividend), a redemption or purchase for "
       "cancellation, or termination, severance, incentive or other "
       "benefits to a director, officer or manager",
       "In the period from one year before the date of the initial "
       "bankruptcy event to the date of the bankruptcy, both included",
       "Application by the trustee"],
      "the court may, on the application of the trustee, inquire into the "
      "transaction",
      amounts=[("years before the initial bankruptcy event", 1, 1)]),
    R("BIA-101-2", "101(2)", "101", "power", "court",
      "The court may give judgment to the trustee against the directors, "
      "jointly and severally (solidarily), for the unrepaid dividend or "
      "redemption or purchase price with interest, if it finds (a) the "
      "transaction occurred when the corporation was insolvent or rendered "
      "it insolvent, and (b) the directors had no reasonable grounds to "
      "believe otherwise. The judgment amount is an input (the unrepaid "
      "amount), not a computation.",
      ["(a) Insolvent at the time, or rendered insolvent",
       "(b) No reasonable grounds for the directors to believe the "
       "corporation was not, or would not be rendered, insolvent"],
      "the court may give judgment to the trustee against the directors of "
      "the corporation, jointly and severally, or solidarily, in the amount "
      "of the dividend or redemption or purchase price",
      []),
    R("BIA-101-2.01", "101(2.01)", "101", "power", "court",
      "For compensation payments, the court may give judgment against the "
      "directors, jointly and severally, for the unrepaid termination, "
      "severance, incentive or other benefits with interest, if it finds "
      "(a) the payment occurred when insolvent or rendered the corporation "
      "insolvent, was conspicuously over the fair market value of what the "
      "corporation received, and was outside the ordinary course of "
      "business, and (b) the directors had no reasonable grounds to believe "
      "otherwise on each point.",
      ["(a) Insolvent or rendered insolvent, conspicuously over fair market "
       "value, and outside the ordinary course of business (all)",
       "(b) No reasonable grounds for the directors to believe the "
       "contrary"],
      "in the amount of the termination pay, severance pay or incentive "
      "benefits or other benefits, with interest on the amount, that has "
      "not been paid to the corporation"),
    R("BIA-101-2.1", "101(2.1)", "101", "duty", "court",
      "In deciding 101(2)(b) or (2.01)(b), the court must consider whether "
      "the directors acted as prudent and diligent persons would have, and "
      "whether they relied in good faith on (a) financial statements "
      "represented by officers or the auditor, or auditor's reports, or (b) "
      "a report by a lawyer, notary, accountant, engineer, appraiser or "
      "other professional.",
      ["The court is determining 101(2)(b) or 101(2.01)(b)"],
      "the court shall consider whether the directors acted as prudent and "
      "diligent persons would have acted in the same circumstances"),
    R("BIA-101-2.2", "101(2.2)", "101", "power", "court",
      "Where the court finds the 101(2)(a) insolvency, it may give judgment "
      "against a shareholder who is related to a director or the "
      "corporation, or who is a director not liable under 101(2)(b) or "
      "101(3), for the dividend or redemption or purchase price received and "
      "not repaid, with interest. Related persons (s. 4) is not encoded.",
      ["The court made the finding in 101(2)(a)",
       "The shareholder is related to one or more directors or to the "
       "corporation, or is a director not liable under 101(2)(b) or 101(3)"],
      "the court may give judgment to the trustee against a shareholder who "
      "is related to one or more directors or to the corporation"),
    R("BIA-101-3", "101(3)", "101", "exemption", "director",
      "A 101(2) judgment may not be entered against or bind a director who, "
      "under the law governing the corporation, protested against the "
      "dividend, redemption or purchase and so exonerated themselves.",
      ["The director protested under the governing corporate law and was "
       "exonerated by it"],
      "shall not be entered against or be binding on a director who had, "
      "in accordance with any applicable law governing the operation of the "
      "corporation, protested against the payment of the dividend",
      [E("exception", "101(2)", "A judgment pursuant to subsection (2) shall "
         "not be entered against or be binding on a director",
         "Exonerated directors are outside the 101(2) judgment.")]),
    R("BIA-101-3.1", "101(3.1)", "101", "exemption", "director",
      "A 101(2.01) judgment may not be entered against or bind a director "
      "who protested the compensation payment under the governing law and "
      "was exonerated by it.",
      ["The director protested under the governing corporate law and was "
       "exonerated by it"],
      "protested against the payment of termination pay, severance pay or "
      "incentive benefits or other benefits",
      [E("exception", "101(2.01)", "A judgment under subsection (2.01) "
         "shall not be entered against or be binding on a director", "")]),
    R("BIA-101-4", "101(4)", "101", "saving", "the Act",
      "Section 101 does not affect any right of the directors, under the "
      "governing corporate law, to recover from a shareholder a dividend or "
      "redemption or purchase price paid while insolvent or that rendered "
      "the corporation insolvent. A saving.",
      ["The right arises under the law governing the corporation"],
      "Nothing in this section shall be construed to affect any right, "
      "under any applicable law governing the operation of the corporation, "
      "of the directors to recover from a shareholder",
      [E("exception", "the directors' recovery rights under corporate law",
         "Nothing in this section shall be construed to affect any right",
         "A saving.")]),
    R("BIA-101-5", "101(5)", "101", "definition", "the Act",
      "For 101(2), the directors bear the onus of proving (a) the "
      "corporation was not insolvent and not rendered insolvent, or (b) "
      "they had reasonable grounds to believe so.",
      ["The proceeding is under 101(2)"],
      "lies on the directors."),
    R("BIA-101-5.1", "101(5.1)", "101", "definition", "the Act",
      "For 101(2.01), a director bears the onus of proving any of the "
      "facts in paragraphs (a) and (b) (not insolvent, not conspicuously "
      "over fair market value, or in the ordinary course; or reasonable "
      "grounds to believe so).",
      ["The proceeding is under 101(2.01)"],
      "For the purposes of subsection (2.01), a director has the onus of "
      "proving any of the following:"),
    R("BIA-101-6", "101(6)", "101", "definition", "the Act",
      "For 101(2.2), the shareholder bears the onus of proving the "
      "corporation was not insolvent when the transaction occurred and was "
      "not rendered insolvent by it.",
      ["The proceeding is under 101(2.2)"],
      "the onus of proving that the corporation was not insolvent at the "
      "time the transaction occurred and that the transaction did not "
      "render the corporation insolvent lies on the shareholder."),
]

# ---------------- s. 101.1: proposals ----------------
DATA += [
    R("BIA-101.1-1", "101.1(1)", "101.1", "applicationGate", "the Act",
      "Sections 95 to 101 apply, with the necessary modifications, to a "
      "Division I proposal unless the proposal provides otherwise.",
      ["The proposal is made under Division I of Part III",
       "The proposal does not provide otherwise"],
      "Sections 95 to 101 apply, with any modifications that the "
      "circumstances require, to a proposal made under Division I of Part "
      "III unless the proposal provides otherwise.",
      [E("subjectTo", "sections 95 to 101", "Sections 95 to 101 apply",
         "The gate carries the provisions it extends to proposals; the "
         "range is named as one target.")]),
    R("BIA-101.1-2", "101.1(2)", "101.1", "definition", "the Act",
      "For 101.1(1), in sections 95 to 101 (a) date of the bankruptcy reads "
      "as the day a notice of intention is filed or, if none, the day the "
      "proposal is filed, and (b) bankrupt, insolvent person or debtor "
      "reads as the debtor in respect of whom the proposal is filed.",
      ["Applying sections 95 to 101 to a proposal under 101.1(1)"],
      "is to be read as a reference to “day on which a notice of intention "
      "is filed”",
      [E("deeming", "date of the bankruptcy in ss. 95 to 101, as the day "
         "the notice of intention or proposal is filed",
         "is to be read as a reference to “day on which a notice of "
         "intention is filed”", ""),
       E("deeming", "bankrupt, insolvent person or debtor in ss. 95 to 101, "
         "as the debtor in respect of whom the proposal is filed",
         "is to be read as a reference to “debtor in respect of whom the "
         "proposal is filed”", "")]),
    R("BIA-101.1-3", "101.1(3)", "101.1", "definition", "the Act",
      "If the proposal is annulled by the court under 63(1), or because of "
      "a bankruptcy order or assignment, sections 95 to 101 apply as though "
      "the debtor became bankrupt on the date of the initial bankruptcy "
      "event." + DIBE,
      ["The proposal is annulled under 63(1) or as a result of a bankruptcy "
       "order or assignment"],
      "sections 95 to 101 apply as though the debtor became bankrupt on the "
      "date of the initial bankruptcy event.",
      [E("deeming", "the debtor, as bankrupt on the date of the initial "
         "bankruptcy event", "apply as though the debtor became bankrupt on "
         "the date of the initial bankruptcy event", "")]),
]

KINDS = {"duty", "prohibition", "permission", "power", "definition",
         "penalty", "exemption", "applicationGate", "saving"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty",
          "exception", "deeming"}
VARS = {"owedWages", "paidWages", "owedDisbursements", "paidDisbursements",
        "considerationGiven", "considerationReceived", "moneyRealized",
        "executingOfficerFees", "costs70_2", "saleProceeds", "distressCosts",
        "saleCosts", "claimAmount", "amountRealized", "realizationCost"}

# Edge-existence combination theorems (rule id, target, kind).
COMBOS = [
    ("BIA-67-1-b.3", "67(1)(b)", "forGreaterCertainty"),
    ("BIA-67-2", "67(3)", "subjectTo"),
    ("BIA-67-3", "67(2)", "exception"),
    ("BIA-69-1", "69.4", "subjectTo"),
    ("BIA-69.3-1.1", "69.3(1)", "exception"),
    ("BIA-81.3-4", "67(3)", "exception"),
    ("BIA-81.5-2", "81.3(1)", "exception"),
    ("BIA-81.7-2", "67(1)(a)", "forGreaterCertainty"),
    ("BIA-84.2-8", "69.3(1)", "notwithstanding"),
    ("BIA-95-2.1", "95(2)", "exception"),
    ("BIA-98-3", "98(1)", "notwithstanding"),
    ("BIA-101-3", "101(2)", "exception"),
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
/-- Whole dollars as an amount, for the worked fact patterns. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- s. 81.3(1): the secured part of a wage claim in a bankruptcy,
    evaluated from the encoded rule's own formula. -/
def wageSecured (owed paid : Amount) : Amount :=
  evalExpr [("owedWages", owed), ("paidWages", paid)]
    (ruleFormula rule_BIA_81_3_1)

/-- s. 81.3(3): the secured part of a travelling salesperson's
    disbursement claim in a bankruptcy. -/
def disbursementSecured (owed paid : Amount) : Amount :=
  evalExpr [("owedDisbursements", owed), ("paidDisbursements", paid)]
    (ruleFormula rule_BIA_81_3_3)

/-- s. 81.4(1): the same wage security in a receivership. -/
def wageSecuredReceivership (owed paid : Amount) : Amount :=
  evalExpr [("owedWages", owed), ("paidWages", paid)]
    (ruleFormula rule_BIA_81_4_1)

/-- s. 73(3): the money the executing officer remits to the trustee. -/
def remittance73 (realized fees costs : Amount) : Amount :=
  evalExpr [("moneyRealized", realized), ("executingOfficerFees", fees),
            ("costs70_2", costs)] (ruleFormula rule_BIA_73_3)

/-- s. 81.2(1): the trustee's or receiver's liability on disposing of
    inventory covered by the farmer, fisherman or aquaculturist
    security. -/
def liability81_2 (claim realized cost : Amount) : Amount :=
  evalExpr [("claimAmount", claim), ("amountRealized", realized),
            ("realizationCost", cost)] (ruleFormula rule_BIA_81_2_1_L)

/-- s. 81.3(5): the trustee's liability on disposing of current
    assets covered by the wage security. -/
def liability81_3 (claim realized : Amount) : Amount :=
  evalExpr [("claimAmount", claim), ("amountRealized", realized)]
    (ruleFormula rule_BIA_81_3_5)

/-- s. 96(1): the payment order measure for a transfer at undervalue. -/
def undervalueOrder (given received : Amount) : Amount :=
  evalExpr [("considerationGiven", given), ("considerationReceived", received)]
    (ruleFormula rule_BIA_96_1)
'''

# Worked fact patterns W1-W3 and the boundary points, computed by hand
# from s. 81.3 before drafting (notes: 02-golden.md).
GOLDEN = [
    ("golden_w1_cap_reduced_by_payment",
     "amountEq (wageSecured (d 3000) (d 500)) (d 1500) = true"),
    ("golden_w2_under_cap",
     "amountEq (wageSecured (d 1200) (d 0)) (d 1200) = true"),
    ("golden_w3_cap_floored_at_zero",
     "amountEq (disbursementSecured (d 1400) (d 1200)) (d 0) = true"),
    ("golden_at_cap_inclusive",
     "amountEq (wageSecured (d 2000) (d 0)) (d 2000) = true"),
    ("golden_one_over_cap",
     "amountEq (wageSecured (d 2001) (d 0)) (d 2000) = true"),
    ("golden_remittance_73_3",
     "amountEq (remittance73 (d 10000) (d 500) (d 300)) (d 9200) = true"),
    ("golden_liability_81_2_net",
     "amountEq (liability81_2 (d 5000) (d 4000) (d 1000)) (d 3000) = true"),
    ("golden_liability_81_2_costs_exceed",
     "amountEq (liability81_2 (d 5000) (d 800) (d 1000)) (d 0) = true"),
    ("golden_liability_81_3_capped",
     "amountEq (liability81_3 (d 1500) (d 1000)) (d 1000) = true"),
    ("golden_undervalue_difference",
     "amountEq (undervalueOrder (d 100000) (d 40000)) (d 60000) = true"),
]

INTERACTIONS = [
    # The receivership wage security computes as the bankruptcy one.
    ("combo_receivership_matches_bankruptcy",
     "amountEq (wageSecuredReceivership (d 3000) (d 500)) "
     "(wageSecured (d 3000) (d 500)) = true"),
    # One dollar of undervalue is a one dollar payment order.
    ("combo_one_dollar_undervalue",
     "amountEq (undervalueOrder (d 40001) (d 40000)) (d 1) = true"),
]


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_bia-property-exemptions.py from its "
                 "encoded rule data. Do not edit by hand.")
    lines.append("-- Bankruptcy and Insolvency Act (B-3): rules block "
                 "bia-property-exemptions")
    lines.append("-- (Part IV, ss. 67 to 101.2, less s. 68).")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("namespace CaLaw.Rules.BiaPropertyExemptions")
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
    if EVALUATOR:
        lines.append(EVALUATOR)
    for name, stmt in GOLDEN:
        lines.append(f"theorem {name} : {stmt} := by decide")
    lines.append("")
    for name, stmt in INTERACTIONS:
        lines.append(f"theorem {name} : {stmt} := by decide")
    lines.append("")
    lines.append("end CaLaw.Rules.BiaPropertyExemptions")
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
    definition_ids = [r["id"] for r in rules if r["kind"] == "definition"]
    provisions = {r["provision"] for r in rules}
    for r in rules:
        if r["kind"] not in KINDS:
            failures.append(f"{r['id']}: bad kind {r['kind']}")
        if r["section"] not in labels:
            failures.append(
                f"{r['id']}: section {r['section']} not in the "
                f"structural layer for {CHAPTER}")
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
            o["targetEncoded"] = (o["kind"] != "deeming"
                                  and o["target"] in provisions)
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
    print(f"{CHAPTER} bia-property-exemptions: {len(rules)} rules, "
          f"{sum(len(r['overrides']) for r in rules)} override edges, "
          f"{sum(len(r['defLinks']) for r in rules)} definition links, "
          f"rendered BiaPropertyExemptions.lean")
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words, section, defLink and formula "
          "checks pass")


if __name__ == "__main__":
    main()
