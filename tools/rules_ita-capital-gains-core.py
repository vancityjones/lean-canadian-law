#!/usr/bin/env python3
"""Rules layer: Income Tax Act (I-3.3), block ita-capital-gains-core:
Capital gains core and the principal residence (Division B,
Subdivision c, ss. 38 to 55, and the disposition rules they
rely on).

This block encodes its whole registry scope: s. 38 (paragraphs
(a.1) to (c), with a typed-formula extension of pilot-ita's
s. 38(a), which pilot-ita carries in prose), s. 39(1) and (1.1),
s. 40(1), (1.1) and (2)(a), (b), (c) and (g), s. 41, s. 46(1)
and (5), the core s. 54 definitions, s. 54.1, and the s. 248(1)
and s. 257 definitions it relies on. It was landed as the first
part of the former block ita-capital-gains (PR #78); the rest of
ss. 38 to 55 is registered as the unclaimed sub-blocks
ita-capital-gains-dispositions, ita-capital-gains-acb and
ita-capital-gains-definitions (docs/block-sizing.md).

Encoded by the house method: the definition closure and the
golden cases and worked fact patterns were fixed before
drafting (working notes closure.md and golden.md, commit 67f28a3). The first
pass was judged by a separate second reading against the official
XML text (verdict_01.json, commit 6e4e712); this is the data after
the fix cycle (FIX_CYCLE.md, commit c687d60). The working notes were
removed from the tree before landing and stay in the branch history.
Provisions already encoded
in pilot-ita (s. 38(a), the s. 248(1) definitions of taxpayer
and taxable capital gain) are extended, not redone.

Run: python3 tools/rules_ita-capital-gains-core.py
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
BLOCK = "ita-capital-gains-core"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "CapitalGains.lean")
NAMESPACE = "CaLaw.Rules.CapitalGains"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

VARS = {
    # s. 38
    "capitalGain", "capitalLoss", "businessInvestmentLoss",
    "tcgUnadjusted", "partnershipCost", "acbAdditions", "partnershipAcb",
    # s. 39
    "qualifyingCapitalLoss", "bilReductions", "fxGains", "fxLosses",
    # s. 40
    "proceeds", "acb", "outlays", "reserveClaimed", "reasonableReserve",
    "dispositionGain", "yearsAfterDisposition",
    "prGain", "prFraction", "electionReduction",
    "landGain", "prYears",
    # s. 41
    "lppGains", "lppLosses", "lppLossClaim", "netGain",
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


ACT = "the Act"
TAXPAYER = "a taxpayer"

DATA = [
    # =====================================================================
    # Definition closure encoded in this block: s. 248(1)
    # =====================================================================
    rule(
        "ITA-248-DISP", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “disposition” of any property, except as expressly otherwise provided, includes (a) any transaction or event entitling a taxpayer to proceeds of disposition of the property; (b) any transaction or event by which a share, bond, debenture, note, mortgage or similar property is redeemed, acquired or cancelled in whole or in part, a debt or other right to receive an amount is settled or cancelled, a share is converted because of an amalgamation or merger, an option to acquire or dispose of property expires, or a bare (agent) trust ceases to act as agent for a beneficiary; (b.1) for an interest in a life insurance policy, a disposition within the meaning of s. 148; (c) a transfer of property to a trust, or from a trust to a beneficiary, except as provided by paragraph (f) or (k); and (d) a payment after 1999 from a trust on account of a capital interest in it, except as provided by paragraph (h) or (i). Paragraphs (e) to (n) of the definition, which take listed transfers out of “disposition”, are carried here in summary only: they are not encoded rule by rule.",
        conditions=[
            "except as expressly otherwise provided",
        ],
        overrides=[
            edge("exception", "any provision of this Act that expressly provides otherwise",
                 "except as expressly otherwise provided",
                 "the definition yields to express contrary provision; same treatment as the 'Except as otherwise expressly provided in this Part' edge on ITA-40-1A. Target outside the block."),
        ],
        quote="disposition of any property, except as expressly otherwise provided, includes (a) any transaction or event entitling a taxpayer to proceeds of disposition of the property,",
        def_links=["ITA-248-PROP", "ITA-54-POD"],
    ),
    rule(
        "ITA-248-PROP", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “property” means property of any kind whatever, whether real or personal, immovable or movable, tangible or intangible, or corporeal or incorporeal, and includes (a) a right of any kind whatever, a share or a chose in action, (b) unless a contrary intention is evident, money, (c) a timber resource property, (d) the work in progress of a business that is a profession, and (e) the goodwill of a business, as referred to in s. 13(34).",
        conditions=[
            "money is property unless a contrary intention is evident",
        ],
        quote="property means property of any kind whatever whether real or personal, immovable or movable, tangible or intangible, or corporeal or incorporeal and, without restricting the generality of the foregoing, includes",
    ),
    rule(
        "ITA-248-CG", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “capital gain” for a taxation year from the disposition of any property has the meaning assigned by s. 39, encoded at ITA-39-1A. A definition by cross-reference; nothing is overridden.",
        quote="capital gain for a taxation year from the disposition of any property has the meaning assigned by section 39;",
        def_links=["ITA-39-1A"],
    ),
    rule(
        "ITA-248-CL", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “capital loss” for a taxation year from the disposition of any property has the meaning assigned by s. 39, encoded at ITA-39-1B. A definition by cross-reference; nothing is overridden.",
        quote="capital loss for a taxation year from the disposition of any property has the meaning assigned by section 39;",
        def_links=["ITA-39-1B"],
    ),
    rule(
        "ITA-248-ACL", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “allowable capital loss” has the meaning assigned by s. 38, encoded at ITA-38-B. A definition by cross-reference; nothing is overridden.",
        quote="allowable capital loss has the meaning assigned by section 38;",
        def_links=["ITA-38-B"],
    ),
    rule(
        "ITA-248-ABIL", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “allowable business investment loss” has the meaning assigned by s. 38, encoded at ITA-38-C. A definition by cross-reference; nothing is overridden.",
        quote="allowable business investment loss has the meaning assigned by section 38;",
        def_links=["ITA-38-C"],
    ),
    rule(
        "ITA-248-ACB", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “adjusted cost base” has the meaning assigned by s. 54, encoded at ITA-54-ACB. A definition by cross-reference; nothing is overridden.",
        quote="adjusted cost base has the meaning assigned by section 54;",
        def_links=["ITA-54-ACB"],
    ),
    rule(
        "ITA-248-CP", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “capital property” has the meaning assigned by s. 54, encoded at ITA-54-CP. A definition by cross-reference; nothing is overridden.",
        quote="capital property has the meaning assigned by section 54;",
        def_links=["ITA-54-CP"],
    ),
    rule(
        "ITA-248-LPP", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “listed personal property” has the meaning assigned by s. 54, encoded at ITA-54-LPP. A definition by cross-reference; nothing is overridden.",
        quote="listed personal property has the meaning assigned by section 54;",
        def_links=["ITA-54-LPP"],
    ),
    rule(
        "ITA-248-PUP", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “personal-use property” has the meaning assigned by s. 54, encoded at ITA-54-PUP. A definition by cross-reference; nothing is overridden.",
        quote="personal-use property has the meaning assigned by section 54;",
        def_links=["ITA-54-PUP"],
    ),
    rule(
        "ITA-248-TNG", "248(1)", "248", "definition", ACT,
        "In the Income Tax Act, “taxable net gain from dispositions of listed personal property” has the meaning assigned by s. 41, encoded at ITA-41-1. A definition by cross-reference; nothing is overridden.",
        quote="taxable net gain from dispositions of listed personal property has the meaning assigned by section 41;",
        def_links=["ITA-41-1"],
    ),
    rule(
        "ITA-257", "257", "257", "definition", ACT,
        "Except as specifically otherwise provided, where an amount or a number is required under the Act to be determined or calculated by or in accordance with an algebraic formula, and the result would, but for s. 257, be negative, it is deemed to be nil. Carried as a definition of how formula results are read (the computation convention); the typed formulas of ss. 39(1.1) and 40(2)(b), whose text states no floor of its own, carry this floor as their top-level excess.",
        conditions=[
            "the amount or number is determined by or in accordance with an algebraic formula",
            "no provision specifically provides otherwise",
        ],
        overrides=[
            edge("exception", "any provision of this Act that specifically provides otherwise",
                 "Except as specifically otherwise provided",
                 "the floor yields to a specific contrary provision; consistent with ITA-40-1A. Target outside the block."),
            edge("deeming", "a negative amount or number determined by an algebraic formula",
                 "it shall be deemed to be nil",
                 "the deeming target is a subject matter (a negative formula result), not a provision."),
        ],
        quote="Except as specifically otherwise provided, where an amount or a number is required under this Act to be determined or calculated by or in accordance with an algebraic formula, if the amount or number when so determined or calculated would, but for this section, be a negative amount or number, it shall be deemed to be nil.",
    ),
    # =====================================================================
    # Definition closure encoded in this block: s. 54, s. 54.1
    # =====================================================================
    rule(
        "ITA-54-ACB", "54", "54", "definition", ACT,
        "In Subdivision c, the “adjusted cost base” to a taxpayer of any property at any time means, except as otherwise provided, (a) for depreciable property of the taxpayer, its capital cost to the taxpayer as of that time, and (b) in any other case, its cost to the taxpayer adjusted as of that time in accordance with s. 53; except that (c) for greater certainty, where the property was reacquired after a previous disposition (other than a flow-through entity interest or share last reacquired because of a s. 110.6(19) election), no s. 53 adjustment required before the reacquisition is made to the cost of the property as reacquired, and (d) the adjusted cost base is in no case less than nil. Capital cost (s. 13) and the s. 53 adjustments are not encoded in this block.",
        conditions=[
            "except as otherwise provided",
            "the adjusted cost base is never less than nil (para. (d))",
        ],
        overrides=[
            edge("exception", "any provision of this Act that otherwise provides",
                 "except as otherwise provided",
                 "the definition yields to contrary provision; same treatment as the 'Except as otherwise expressly provided in this Part' edge on ITA-40-1A. Target outside the block."),
            edge("forGreaterCertainty", "53",
                 "for greater certainty, where any property",
                 "para. (c) limits s. 53 adjustments made before a reacquisition; s. 53 is not encoded in this block."),
        ],
        quote="adjusted cost base to a taxpayer of any property at any time means, except as otherwise provided, (a) where the property is depreciable property of the taxpayer, the capital cost to the taxpayer of the property as of that time, and (b) in any other case, the cost to the taxpayer of the property adjusted, as of that time, in accordance with section 53,",
        def_links=["ITA-248-PROP"],
    ),
    rule(
        "ITA-54-CP", "54", "54", "definition", ACT,
        "In Subdivision c, “capital property” of a taxpayer means (a) any depreciable property of the taxpayer, and (b) any property (other than depreciable property) any gain or loss from the disposition of which would, if the property were disposed of, be a capital gain or a capital loss of the taxpayer. Depreciable property (s. 13(21)) is not encoded in this block.",
        quote="capital property of a taxpayer means (a) any depreciable property of the taxpayer, and (b) any property (other than depreciable property), any gain or loss from the disposition of which would, if the property were disposed of, be a capital gain or a capital loss, as the case may be, of the taxpayer;",
        def_links=["ITA-248-PROP", "ITA-248-DISP", "ITA-39-1A", "ITA-39-1B"],
    ),
    rule(
        "ITA-54-LPP", "54", "54", "definition", ACT,
        "In Subdivision c, “listed personal property” of a taxpayer means the taxpayer's personal-use property that is all or any portion of, or any interest in or right to (or, for civil law, any right in or to), any (a) print, etching, drawing, painting, sculpture or other similar work of art, (b) jewellery, (c) rare folio, rare manuscript or rare book, (d) stamp, or (e) coin.",
        quote="listed personal property of a taxpayer means the taxpayer’s personal-use property that is all or any portion of, or any interest in or right to — or, for civil law, any right in or to — any",
        def_links=["ITA-54-PUP"],
    ),
    rule(
        "ITA-54-PUP", "54", "54", "definition", ACT,
        "In Subdivision c, “personal-use property” of a taxpayer includes (a) property owned by the taxpayer that is used primarily for the personal use or enjoyment of the taxpayer, of a person related to the taxpayer, or, where the taxpayer is a trust, of a beneficiary or a person related to a beneficiary; (b) any debt owing to the taxpayer in respect of the disposition of the taxpayer's personal-use property; and (c) an option to acquire property that would be personal-use property of the taxpayer if acquired. Personal-use property of a partnership includes partnership property used primarily for the personal use or enjoyment of a member or of a person related to a member.",
        conditions=[
            "para. (a): the property is used primarily for personal use or enjoyment of the persons listed",
        ],
        quote="personal-use property of a taxpayer includes (a) property owned by the taxpayer that is used primarily for the personal use or enjoyment of the taxpayer or for the personal use or enjoyment of one or more individuals each of whom is",
        def_links=["ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-54-PR", "54", "54", "definition", ACT,
        "In Subdivision c, “principal residence” of a taxpayer for a taxation year means a housing unit, a leasehold interest in a housing unit, or a share of a co-operative housing corporation acquired for the sole purpose of acquiring the right to inhabit a housing unit it owns, that is owned (jointly or otherwise) in the year by the taxpayer, if (a) for an individual other than a personal trust, the unit was ordinarily inhabited in the year by the taxpayer, the taxpayer's spouse or common-law partner or former spouse or common-law partner, or a child of the taxpayer; (a.1) for a personal trust, the unit was ordinarily inhabited in the calendar year ending in the year by a specified beneficiary or that beneficiary's spouse, partner, former spouse or partner, or child; or (b) for a personal trust or an individual other than a trust, the taxpayer elected under s. 45(2) (not rescinded) or s. 45(3) in respect of a change in use of the property. Subject to s. 54.1, the property is not a principal residence for a year (c) of an individual unless designated in prescribed form and manner for the year with no other property designated for the year by the taxpayer or, for years after 1981, by a person who was throughout the year the taxpayer's spouse or common-law partner (other than one who was throughout the year living apart from, and separated under a judicial separation or written separation agreement from, the taxpayer), by the taxpayer's child (other than a child who was at any time in the year a married person, a person in a common-law partnership, or 18 years of age or older), or, where the taxpayer was not at any time in the year a married person, a person in a common-law partnership, or 18 years of age or older, by the taxpayer's mother or father, or brother or sister (other than one who was at any time in the year a married person, a person in a common-law partnership, or 18 years of age or older); (c.1) of a personal trust unless it designates the property, names its specified beneficiaries, has no corporate (other than registered charity) or partnership beneficiary, meets the post-2016 trust-type conditions of (c.1)(iii.1), and no other property is designated for the year by a specified beneficiary or the beneficiary's family unit; or (d) because of para. (b), if solely because of that paragraph the property would otherwise have been a principal residence for 4 or more preceding years. For the definition, (e) the principal residence is deemed to include (except for a co-operative housing share) the subjacent land and the contiguous land that can reasonably be regarded as contributing to the use and enjoyment of the unit as a residence, and where the total area exceeds 1/2 hectare the excess is deemed not to have so contributed unless the taxpayer establishes it was necessary; (f) a trust's designation under (c.1) is deemed made by each specified beneficiary; and (g) a “qualifying individual” is defined for (c.1)(iii.1)(D). The in-definition labels “specified beneficiary” and “qualifying individual” have no rule of their own in this block; ss. 45(2) and 45(3) are not encoded.",
        conditions=[
            "the property is a housing unit, a leasehold interest in a housing unit, or a qualifying co-operative housing corporation share",
            "the property is owned, whether jointly with another person or otherwise, in the year by the taxpayer",
            "the ordinary-habitation test of para. (a) or (a.1), or a s. 45(2) or 45(3) election under para. (b)",
            "para. (c): for an individual, the property is designated in prescribed form and manner and no other property is designated for the year by the taxpayer's family unit as listed",
            "para. (d): para. (b) does not extend the status to 4 or more preceding years",
            "para. (e): land beyond 1/2 hectare is excluded unless the taxpayer establishes it was necessary to the use and enjoyment of the unit as a residence",
        ],
        overrides=[
            edge("subjectTo", "54.1(1)",
                 "except that, subject to section 54.1, a particular property shall be considered not to be a taxpayer’s principal residence for a taxation year",
                 "the exclusions of paras. (c), (c.1) and (d) are subject to s. 54.1; s. 54.1(1) deems certain relocation years not to be previous years for para. (d)."),
            edge("deeming", "the land subjacent to the housing unit and contributing contiguous land",
                 "the principal residence of a taxpayer for a taxation year shall be deemed to include",
                 "para. (e), first deeming: the subjacent and contributing contiguous land is part of the principal residence; the target is a subject matter."),
            edge("deeming", "land exceeding 1/2 hectare",
                 "the excess shall be deemed not to have contributed to the use and enjoyment of the housing unit as a residence unless the taxpayer establishes that it was necessary to such use and enjoyment",
                 "para. (e), second deeming: the excess over 1/2 hectare is deemed not to contribute, unless shown necessary."),
            edge("deeming", "a trust's designation under paragraph (c.1)",
                 "shall be deemed to be property designated for the purposes of this definition by each specified beneficiary of the trust",
                 "para. (f): the trust's designation is deemed made by each specified beneficiary for the calendar year ending in the year."),
        ],
        quote="principal residence of a taxpayer for a taxation year means a particular property that is a housing unit, a leasehold interest in a housing unit or a share of the capital stock of a co-operative housing corporation acquired for the sole purpose of acquiring the right to inhabit a housing unit owned by the corporation and that is owned, whether jointly with another person or otherwise, in the year by the taxpayer, if",
        amounts=[("land_allowance_hectares", 1, 2), ("para_d_preceding_years", 4, 1), ("age_threshold_years", 18, 1)],
        def_links=["ITA-248-PROP"],
    ),
    rule(
        "ITA-54-POD", "54", "54", "definition", ACT,
        "In Subdivision c, “proceeds of disposition” of property includes (a) the sale price of property sold; (b) compensation for property unlawfully taken; (c) compensation for property destroyed and insurance payable for its loss or destruction; (d) compensation for property taken under statutory authority, or the sale price where notice of intention to take it was given; (e) compensation for property injuriously affected; (f) compensation and insurance for damage, except to the extent spent on repairing the damage within a reasonable time; (g) the reduction of a liability to a mortgagee or hypothecary creditor on a sale under the mortgage or hypothec, plus any amount received out of the proceeds; (h) amounts included because of s. 79; and (i) for a share, an amount deemed by s. 88(2)(b)(ii) not to be a dividend; but, notwithstanding any other provision of this Part, does not include (j) an amount deemed by s. 84(2) or (3) to be a dividend (except to the extent deemed by s. 55(2)(b) to be proceeds or by s. 88(2)(b)(ii) not to be a dividend), or (k) an amount deemed by s. 84.1(1), 212.1(1.1) or 212.2(2) to be a dividend paid to the taxpayer (or to a member, if the taxpayer is a partnership).",
        conditions=[
            "para. (f): damage compensation is excluded to the extent expended on repairing the damage within a reasonable time",
        ],
        overrides=[
            edge("notwithstanding", "any other provision of this Part",
                 "but notwithstanding any other provision of this Part, does not include",
                 "the exclusions in paras. (j) and (k) prevail over any other provision of Part I; the target is the rest of the Part, not encoded."),
        ],
        quote="proceeds of disposition of property includes, (a) the sale price of property that has been sold,",
        def_links=["ITA-248-PROP"],
    ),
    rule(
        "ITA-54-SL", "54", "54", "definition", ACT,
        "In Subdivision c, “superficial loss” of a taxpayer means the taxpayer's loss from the disposition of a particular property where (a) during the period that begins 30 days before and ends 30 days after the disposition, the taxpayer or an affiliated person acquires the same or an identical property (the substituted property), and (b) at the end of that period the taxpayer or an affiliated person owns or had a right to acquire the substituted property; except where the disposition was one of those listed in paras. (c) to (h) (deemed dispositions under the listed provisions, the expiry of an option, a s. 40(2)(e.1) disposition, a disposition followed within 30 days by a loss restriction event or by a change in tax-exempt status, or one to which s. 40(3.4) or 69(5) applies). For the definition, (i) a right to acquire a property (other than a security-only right) is deemed identical to the property, and (j) a pre-2013 share of a SIFT wind-up corporation is deemed identical to equity in the SIFT wind-up entity. Affiliated persons (s. 251.1) are not encoded in this block.",
        conditions=[
            "the substituted property is acquired in the 61-day window from 30 days before to 30 days after the disposition",
            "the substituted property is owned, or a right to acquire it held, at the end of that window",
            "the disposition is not one of those excepted in paras. (c) to (h)",
        ],
        overrides=[
            edge("deeming", "a right to acquire a property",
                 "a right to acquire a property (other than a right, as security only, derived from a mortgage, hypothec, agreement for sale or similar obligation) is deemed to be a property that is identical to the property",
                 "para. (i), first deeming: the target is a subject matter."),
            edge("deeming", "a share of the capital stock of a SIFT wind-up corporation",
                 "is, if the share was acquired before 2013, deemed to be a property that is identical to equity in the SIFT wind-up entity",
                 "para. (j), second deeming."),
        ],
        quote="superficial loss of a taxpayer means the taxpayer’s loss from the disposition of a particular property where (a) during the period that begins 30 days before and ends 30 days after the disposition, the taxpayer or a person affiliated with the taxpayer acquires a property (in this definition referred to as the “substituted property”) that is, or is identical to, the particular property, and (b) at the end of that period, the taxpayer or a person affiliated with the taxpayer owns or had a right to acquire the substituted property,",
        amounts=[("window_days_before", 30, 1), ("window_days_after", 30, 1), ("exception_window_days", 30, 1)],
        def_links=["ITA-248-PROP", "ITA-248-DISP", "ITA-40-1B"],
    ),
    rule(
        "ITA-54.1-1", "54.1(1)", "54.1", "definition", ACT,
        "A taxation year in which a taxpayer does not ordinarily inhabit the taxpayer's property because the place of employment of the taxpayer or the taxpayer's spouse or common-law partner was relocated, while employed by an unrelated employer, is deemed not to be a previous taxation year referred to in para. (d) of the principal residence definition, if (a) the property subsequently becomes ordinarily inhabited by the taxpayer during that employment or before the end of the year following the year the employment ends, or (b) the taxpayer dies during that employment.",
        conditions=[
            "the taxpayer does not ordinarily inhabit the property as a consequence of the relocation of the place of employment of the taxpayer or the spouse or common-law partner",
            "the employer is not a person to whom the taxpayer or the spouse or common-law partner is related",
            "the property is later ordinarily inhabited during the employment or before the end of the taxation year following the one in which it terminates, or the taxpayer dies during the employment",
        ],
        overrides=[
            edge("deeming", "54",
                 "is deemed not to be a previous taxation year referred to in paragraph (d) of the definition principal residence in section 54",
                 "deems the relocation year out of the count in para. (d) of the principal residence definition, which is encoded at ITA-54-PR (provision \"54\")."),
        ],
        quote="A taxation year in which a taxpayer does not ordinarily inhabit the taxpayer’s property as a consequence of the relocation of the place of employment of the taxpayer or the taxpayer’s spouse or common-law partner while the taxpayer or the taxpayer’s spouse or common-law partner, as the case may be, is employed by an employer who is not a person to whom the taxpayer or the taxpayer’s spouse or common-law partner is related is deemed not to be a previous taxation year referred to in paragraph (d) of the definition principal residence in section 54 if",
        def_links=["ITA-54-PR", "ITA-54.1-2"],
    ),
    rule(
        "ITA-54.1-2", "54.1(2)", "54.1", "definition", ACT,
        "In s. 54.1, “property”, in relation to a taxpayer, means a housing unit (a) owned by the taxpayer, (b) in which the taxpayer has a leasehold interest, or (c) in respect of which the taxpayer owned a co-operative housing corporation share acquired for the sole purpose of acquiring the right to inhabit it, whether jointly or otherwise in the year, that at all times was at least 40 kilometres farther from the new place of employment of the taxpayer or the spouse or common-law partner than the taxpayer's subsequent place or places of residence.",
        conditions=[
            "the housing unit was at all times at least 40 kilometres farther from the new place of employment than the subsequent residence",
        ],
        quote="In this section, property , in relation to a taxpayer, means a housing unit",
        amounts=[("min_distance_km", 40, 1)],
    ),
]

DATA += [
    # =====================================================================
    # s. 38: taxable capital gain, allowable capital loss, ABIL
    # =====================================================================
    rule(
        "ITA-38-AF", "38(a)", "38", "definition", ACT,
        "Typed-formula extension of pilot-ita's ITA-38-A (Rules/IncomeTaxAct.lean), which carries s. 38(a) in prose and is not redone here: for the purposes of the Act, and subject to paras. (a.1) to (a.3), a taxpayer's taxable capital gain for a taxation year from the disposition of any property is 1/2 of the taxpayer's capital gain for the year from the disposition of the property. Formula: 1/2 of capitalGain. The subjectTo edge to (a.1) to (a.3) is the pilot's; this rule repeats it so that it resolves inside this block, where (a.1) to (a.3) are encoded.",
        overrides=[
            edge("subjectTo", "38(a.1)",
                 "subject to paragraphs (a.1) to (a.3)",
                 "the pilot rule ITA-38-A carries the same words with an unencoded target; here each of (a.1), (a.2) and (a.3) is encoded."),
            edge("subjectTo", "38(a.2)", "subject to paragraphs (a.1) to (a.3)", ""),
            edge("subjectTo", "38(a.3)", "subject to paragraphs (a.1) to (a.3)", ""),
        ],
        quote="subject to paragraphs (a.1) to (a.3), a taxpayer’s taxable capital gain for a taxation year from the disposition of any property is ½ of the taxpayer’s capital gain for the year from the disposition of the property",
        formula=rate("1/2", var("capitalGain")),
        amounts=[("inclusion_fraction", 1, 2)],
        def_links=["ITA-39-1A", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-38-A1", "38(a.1)", "38", "definition", ACT,
        "A taxpayer's taxable capital gain for a taxation year from the disposition of a property is zero if (i) the disposition is the making of a gift to a qualified donee of a share, debt obligation or right listed on a designated stock exchange, a mutual fund corporation share, a mutual fund trust unit, an interest in a related segregated fund trust, or a prescribed debt obligation; (ii) the disposition is deemed by s. 70 to have occurred, the property is such a security, and it is the subject of a gift to which s. 118.1(5.1) applies made by the taxpayer's estate to a qualified donee; or (iii) the disposition is the exchange, for such a security, of a share whose terms, at issue and at disposition, allowed the exchange, and the taxpayer receives no consideration other than the security and gifts the security to a qualified donee not more than 30 days after the exchange.",
        conditions=[
            "one of the three gift cases in subparas. (i) to (iii) is met",
            "subpara. (iii): no consideration other than the security, and the gift is made not more than 30 days after the exchange",
        ],
        quote="a taxpayer’s taxable capital gain for a taxation year from the disposition of a property is equal to zero if (i) the disposition is the making of a gift to a qualified donee of a share, debt obligation or right listed on a designated stock exchange,",
        amounts=[("gift_window_days", 30, 1)],
        def_links=["ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-38-A2", "38(a.2)", "38", "definition", ACT,
        "A taxpayer's taxable capital gain for a taxation year from the disposition of a property is zero if (i) the disposition is the making of a gift to a qualified donee (other than a private foundation) of a property described, in respect of the taxpayer, in s. 110.1(1)(d) or in the definition total ecological gifts in s. 118.1(1), or (ii) the disposition is deemed by s. 70 to have occurred, the property is so described, and it is the subject of a gift to which s. 118.1(5.1) applies made by the taxpayer's estate to a qualified donee (other than a private foundation).",
        conditions=[
            "the donee is a qualified donee other than a private foundation",
            "the property is described in s. 110.1(1)(d) or in the definition total ecological gifts in s. 118.1(1)",
        ],
        quote="a taxpayer’s taxable capital gain for a taxation year from the disposition of a property is equal to zero if (i) the disposition is the making of a gift to a qualified donee (other than a private foundation)",
        def_links=["ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-38-A3", "38(a.3)", "38", "definition", ACT,
        "A taxpayer's taxable capital gain for a taxation year from the disposition of an interest in a partnership (other than a prescribed interest) that would be an exchange described in subpara. (a.1)(iii) if the interest were a share is the lesser of (i) that taxable capital gain determined without reference to para. (a.3) (tcgUnadjusted), and (ii) 1/2 of the amount, if any, by which (A) the total of the cost of the partnership interest (partnershipCost) and each amount added under s. 53(1)(e)(iv) or (x) to its adjusted cost base (acbAdditions) exceeds (B) the adjusted cost base of the interest determined without reference to s. 53(2)(c)(iv) and (v) (partnershipAcb). Formula: lesser(tcgUnadjusted, 1/2 of excess(partnershipCost + acbAdditions, partnershipAcb)).",
        conditions=[
            "the partnership interest is not a prescribed interest",
            "the disposition would be an exchange described in subpara. (a.1)(iii) if the interest were a share",
        ],
        quote="a taxpayer’s taxable capital gain for a taxation year, from the disposition of an interest in a partnership (other than a prescribed interest in a partnership) that would be an exchange described in subparagraph (a.1)(iii) if the interest were a share in the capital stock of a corporation, is equal to the lesser of",
        formula=lesser(var("tcgUnadjusted"),
                       rate("1/2", excess(add(var("partnershipCost"), var("acbAdditions")),
                                          var("partnershipAcb")))),
        amounts=[("fraction", 1, 2)],
        def_links=["ITA-54-ACB", "ITA-248-DISP"],
    ),
    rule(
        "ITA-38-B", "38(b)", "38", "definition", ACT,
        "For the purposes of the Act, a taxpayer's allowable capital loss for a taxation year from the disposition of any property is 1/2 of the taxpayer's capital loss for the year from the disposition of that property. Formula: 1/2 of capitalLoss.",
        quote="a taxpayer’s allowable capital loss for a taxation year from the disposition of any property is 1/2 of the taxpayer’s capital loss for the year from the disposition of that property;",
        formula=rate("1/2", var("capitalLoss")),
        amounts=[("inclusion_fraction", 1, 2)],
        def_links=["ITA-39-1B", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-38-C", "38(c)", "38", "definition", ACT,
        "For the purposes of the Act, a taxpayer's allowable business investment loss for a taxation year from the disposition of any property is 1/2 of the taxpayer's business investment loss for the year from the disposition of that property. Formula: 1/2 of businessInvestmentLoss.",
        quote="a taxpayer’s allowable business investment loss for a taxation year from the disposition of any property is 1/2 of the taxpayer’s business investment loss for the year from the disposition of that property.",
        formula=rate("1/2", var("businessInvestmentLoss")),
        amounts=[("inclusion_fraction", 1, 2)],
        def_links=["ITA-39-1C", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    # =====================================================================
    # s. 39: meaning of capital gain and capital loss
    # =====================================================================
    rule(
        "ITA-39-1A", "39(1)(a)", "39", "definition", ACT,
        "For the purposes of the Act, a taxpayer's capital gain for a taxation year from the disposition of any property is the taxpayer's gain for the year determined under Subdivision c from the disposition of any property of the taxpayer, to the extent it would not be included in computing income for the year or any other year if s. 3 were read without the words “other than a taxable capital gain from the disposition of a property” in para. 3(a) and without para. 3(b), other than a disposition of (i.1) certified cultural property disposed of to a designated institution or public authority (or by the estate as a s. 118.1(5.1) gift to one), (ii) a Canadian resource property, (ii.1) a foreign resource property, (ii.2) property disposed of in a disposition to which s. 142.4(4) or (5) or 142.5(1) applies, (iii) an insurance policy (except the segregated-fund part of a life insurance policy deemed by s. 138.1(1)(e)), (iv) a timber resource property, or (v) an interest of a beneficiary under a qualifying environmental trust. Subpara. (i) is repealed.",
        conditions=[
            "the gain is determined under Subdivision c",
            "only to the extent the gain would not be included in income on the s. 3 reading described (the income-account carve-out)",
            "the property is not one of those excluded by subparas. (i.1) to (v)",
        ],
        quote="a taxpayer’s capital gain for a taxation year from the disposition of any property is the taxpayer’s gain for the year determined under this Subdivision (to the extent of the amount thereof that would not, if section 3 were read without reference to the expression “other than a taxable capital gain from the disposition of a property” in paragraph 3(a) and without reference to paragraph 3(b), be included in computing the taxpayer’s income for the year or any other taxation year) from the disposition of any property of the taxpayer other than",
        def_links=["ITA-40-1A", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-39-1B", "39(1)(b)", "39", "definition", ACT,
        "For the purposes of the Act, a taxpayer's capital loss for a taxation year from the disposition of any property is the taxpayer's loss for the year determined under Subdivision c, to the extent it would not be deductible in computing income for the year or any other year if s. 3 were read in the manner described in para. (a) and without the words “or the taxpayer's allowable business investment loss for the year” in para. 3(d), from the disposition of any property of the taxpayer other than (i) depreciable property, or (ii) property described in any of subparas. 39(1)(a)(ii) to (iii) and (v).",
        conditions=[
            "the loss is determined under Subdivision c",
            "only to the extent the loss would not be deductible in income on the s. 3 reading described",
            "the property is not depreciable property or property described in subparas. 39(1)(a)(ii) to (iii) and (v)",
        ],
        quote="a taxpayer’s capital loss for a taxation year from the disposition of any property is the taxpayer’s loss for the year determined under this Subdivision",
        def_links=["ITA-40-1B", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-39-1C", "39(1)(c)", "39", "definition", ACT,
        "For the purposes of the Act, a taxpayer's business investment loss for a taxation year from the disposition of any property is the amount, if any, by which the taxpayer's capital loss for the year from a disposition after 1977, to which s. 50(1) applies or to a person dealing at arm's length, of a share of a small business corporation or of a debt owed to the taxpayer by a Canadian-controlled private corporation that is a small business corporation (or a bankrupt or insolvent wound-up corporation that was one) (qualifyingCapitalLoss), exceeds the total of the reductions in subparas. (v) to (viii): s. 85(4) increases in the share's adjusted cost base, pre-1972 share dividends received (subpara. (vi) does not apply to a share or substituted share acquired after 1971 from a person with whom the taxpayer was dealing at arm's length), the trust dividend reduction in (vii), and the s. 39(9) or (10) amount (bilReductions). Formula: excess(qualifyingCapitalLoss, bilReductions). The reductions are supplied as one total; their own computation is in prose.",
        conditions=[
            "the disposition is after 1977, and either s. 50(1) applies to it or it is to a person dealing at arm's length with the taxpayer",
            "the property is a share of a small business corporation, or a debt owed by a Canadian-controlled private corporation as described in subpara. (iv)",
            "subpara. (iv) excludes, where the taxpayer is a corporation, a debt owed by a corporation with which it does not deal at arm's length",
            "subpara. (vi) does not apply to a share or substituted share acquired after 1971 from a person with whom the taxpayer was dealing at arm's length",
        ],
        quote="a taxpayer’s business investment loss for a taxation year from the disposition of any property is the amount, if any, by which the taxpayer’s capital loss for the year from a disposition after 1977",
        formula=excess(var("qualifyingCapitalLoss"), var("bilReductions")),
        def_links=["ITA-39-1B", "ITA-54-ACB", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-39-1.1B", "39(1.1)", "39", "definition", ACT,
        "If, because of a currency fluctuation after 1971, an individual (other than a trust) made particular gains or sustained particular losses in a taxation year from dispositions of foreign currency that would otherwise be capital gains or losses under s. 39(1), then (a) s. 39(1) does not apply to them, and (b) the amount A - (B + C) is deemed to be a capital gain of the individual for the year from the disposition of foreign currency, where A is the total of the particular gains (fxGains), B the total of the particular losses (fxLosses), and C is $200. Formula: excess(fxGains, fxLosses + 200); the text states no floor of its own, and s. 257 (ITA-257) deems a negative formula result nil. Para. (c), the deemed capital loss, is ITA-39-1.1C.",
        conditions=[
            "the taxpayer is an individual other than a trust",
            "the gains or losses arise from fluctuations after 1971 in the value of a currency other than Canadian currency",
            "the gains or losses would, in the absence of s. 39(1.1), be capital gains or losses under s. 39(1)",
        ],
        overrides=[
            edge("exception", "39(1)(a)",
                 "subsection (1) does not apply to any of the particular gains or losses",
                 "para. (a) takes the particular gains out of s. 39(1)(a); the same words carry the edge to 39(1)(b) below."),
            edge("exception", "39(1)(b)",
                 "subsection (1) does not apply to any of the particular gains or losses", ""),
            edge("deeming", "a capital gain of the individual from the disposition of currency other than Canadian currency",
                 "the amount determined by the following formula is deemed to be a capital gain of the individual for the year from the disposition of currency other than Canadian currency",
                 "para. (b) deeming; the target is a subject matter."),
        ],
        quote="the amount determined by the following formula is deemed to be a capital gain of the individual for the year from the disposition of currency other than Canadian currency:",
        formula=excess(var("fxGains"), add(var("fxLosses"), lit(200))),
        amounts=[("C_dollars", 200, 1)],
        def_links=["ITA-39-1A", "ITA-257", "ITA-248-DISP"],
    ),
    rule(
        "ITA-39-1.1C", "39(1.1)", "39", "definition", ACT,
        "In the circumstances of s. 39(1.1) (see ITA-39-1.1B), (c) the amount D - (E + F) is deemed to be a capital loss of the individual for the year from the disposition of foreign currency, where D is the total of the particular losses (fxLosses), E the total of the particular gains (fxGains), and F is $200. Formula: excess(fxLosses, fxGains + 200); s. 257 (ITA-257) deems a negative formula result nil.",
        conditions=[
            "the taxpayer is an individual other than a trust",
            "the conditions of the s. 39(1.1) chapeau are met",
        ],
        overrides=[
            edge("deeming", "a capital loss of the individual from the disposition of currency other than Canadian currency",
                 "the amount determined by the following formula is deemed to be a capital loss of the individual for the year from the disposition of currency other than Canadian currency",
                 "para. (c) deeming; the target is a subject matter."),
        ],
        quote="the amount determined by the following formula is deemed to be a capital loss of the individual for the year from the disposition of currency other than Canadian currency:",
        formula=excess(var("fxLosses"), add(var("fxGains"), lit(200))),
        amounts=[("F_dollars", 200, 1)],
        def_links=["ITA-39-1B", "ITA-257", "ITA-248-DISP"],
    ),
    # =====================================================================
    # s. 40: gain and loss, reserves, principal residence, nil losses
    # =====================================================================
    rule(
        "ITA-40-1A", "40(1)(a)", "40", "definition", ACT,
        "Except as otherwise expressly provided in Part I, a taxpayer's gain for a taxation year from the disposition of any property is the amount, if any, by which (i) if the property was disposed of in the year, the amount, if any, by which the proceeds of disposition exceed the total of the adjusted cost base of the property immediately before the disposition and the outlays and expenses made or incurred for the purpose of making the disposition, or (ii) if the property was disposed of before the year, the reserve claimed under subpara. (iii) for the immediately preceding year, exceeds (iii) the reserve the taxpayer claims for the year (ITA-40-1A3). Formula (the subpara. (i) branch, disposition in the year): excess(excess(proceeds, acb + outlays), reserveClaimed). The subpara. (ii) branch (disposition before the year) is carried in this statement only.",
        conditions=[
            "subpara. (i) applies where the property was disposed of in the year; subpara. (ii) where it was disposed of before the year",
            "outlays and expenses count only to the extent made or incurred for the purpose of making the disposition",
        ],
        overrides=[
            edge("exception", "this Part",
                 "Except as otherwise expressly provided in this Part",
                 "s. 40(1) yields to any express provision of Part I; the same words open para. (b). Target outside the block."),
        ],
        quote="a taxpayer’s gain for a taxation year from the disposition of any property is the amount, if any, by which (i) if the property was disposed of in the year, the amount, if any, by which the taxpayer’s proceeds of disposition exceed the total of the adjusted cost base to the taxpayer of the property immediately before the disposition and any outlays and expenses to the extent that they were made or incurred by the taxpayer for the purpose of making the disposition, or",
        formula=excess(excess(var("proceeds"), add(var("acb"), var("outlays"))), var("reserveClaimed")),
        def_links=["ITA-54-POD", "ITA-54-ACB", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-40-1A3", "40(1)(a)(iii)", "40", "permission", TAXPAYER,
        "Subject to ss. 40(1.1) to (1.4), a taxpayer may claim as a deduction in computing the gain under s. 40(1)(a) (an individual other than a trust in prescribed form filed with the return; any other taxpayer in the return) an amount not exceeding the lesser of (C) a reasonable reserve in respect of the proceeds payable after the end of the year that can reasonably be regarded as a portion of the subpara. (i) amount (reasonableReserve), and (D) 1/5 of the subpara. (i) amount (dispositionGain) multiplied by the amount, if any, by which 4 exceeds the number of preceding taxation years of the taxpayer ending after the disposition (yearsAfterDisposition). Formula (the ceiling on the claim): lesser(reasonableReserve, (1/5 of dispositionGain) x excess(4, yearsAfterDisposition)).",
        conditions=[
            "an individual other than a trust claims in prescribed form filed with the return of income for the year; any other taxpayer claims in the return",
            "the reserve relates to proceeds payable to the taxpayer after the end of the year",
        ],
        overrides=[
            edge("subjectTo", "40(1.1)",
                 "subject to subsections (1.1) to (1.4)",
                 "the read-as rules of ss. 40(1.1) to (1.4) replace 1/5 and 4 with 1/10 and 9; (1.1) is encoded, (1.2) to (1.4) are not."),
            edge("subjectTo", "40(1.2) to (1.4)",
                 "subject to subsections (1.1) to (1.4)", ""),
        ],
        quote="such amount as the taxpayer may claim (A) in the case of an individual (other than a trust) in prescribed form filed with the taxpayer’s return of income under this Part for the year, and (B) in any other case, in the taxpayer’s return of income under this Part for the year, as a deduction, not exceeding the lesser of",
        formula=lesser(var("reasonableReserve"),
                       mul(rate("1/5", var("dispositionGain")),
                           excess(lit(4), var("yearsAfterDisposition")))),
        amounts=[("reserve_fraction", 1, 5), ("reserve_years", 4, 1)],
        def_links=["ITA-54-POD", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-40-1B", "40(1)(b)", "40", "definition", ACT,
        "Except as otherwise expressly provided in Part I, a taxpayer's loss for a taxation year from the disposition of any property is (i) if the property was disposed of in the year, the amount, if any, by which the total of the adjusted cost base of the property immediately before the disposition and the outlays and expenses made or incurred for the purpose of making the disposition exceeds the proceeds of disposition, and (ii) in any other case, nil. Formula (the subpara. (i) branch): excess(acb + outlays, proceeds). The opening words of s. 40(1) carry the exception edge on ITA-40-1A.",
        conditions=[
            "subpara. (i) applies where the property was disposed of in the year; otherwise the loss is nil",
            "outlays and expenses count only to the extent made or incurred for the purpose of making the disposition",
        ],
        quote="a taxpayer’s loss for a taxation year from the disposition of any property is, (i) if the property was disposed of in the year, the amount, if any, by which the total of the adjusted cost base to the taxpayer of the property immediately before the disposition and any outlays and expenses to the extent that they were made or incurred by the taxpayer for the purpose of making the disposition, exceeds the taxpayer’s proceeds of disposition of the property, and (ii) in any other case, nil.",
        formula=excess(add(var("acb"), var("outlays")), var("proceeds")),
        def_links=["ITA-54-POD", "ITA-54-ACB", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-40-1.1", "40(1.1)", "40", "definition", ACT,
        "In computing the reserve a taxpayer may claim under s. 40(1)(a)(iii), that subparagraph is read with 1/10 and 9 in place of 1/5 and 4 if (a) the property was disposed of to the taxpayer's child, (b) the child was resident in Canada immediately before the disposition, and (c) the property was, immediately before the disposition, land in Canada or depreciable property in Canada of a prescribed class that was used by the taxpayer, the taxpayer's spouse or common-law partner, a child or a parent of the taxpayer in a farming or fishing business carried on in Canada; a share of a family farm or fishing corporation or an interest in a family farm or fishing partnership of the taxpayer (s. 70(10)); or a qualified small business corporation share of the taxpayer (s. 110.6(1)). Formula (the ceiling so read): lesser(reasonableReserve, (1/10 of dispositionGain) x excess(9, yearsAfterDisposition)).",
        conditions=[
            "the property was disposed of by the taxpayer to the taxpayer's child",
            "the child was resident in Canada immediately before the disposition",
            "the property is one of the farm, fishing or qualified small business corporation properties listed in para. (c)",
        ],
        overrides=[
            edge("exception", "40(1)(a)(iii)",
                 "that subparagraph shall be read as if the references in that subparagraph to “1/5” and “4” were references to “1/10” and “9” respectively",
                 "a read-as substitution in the reserve ceiling, carried as an exception edge on the rewriting provision (the convention of the income-basics s. 7(1.1) rule)."),
        ],
        quote="In computing the amount that a taxpayer may claim under subparagraph (1)(a)(iii) in computing the taxpayer’s gain from the disposition of a property, that subparagraph shall be read as if the references in that subparagraph to “1/5” and “4” were references to “1/10” and “9” respectively, if,",
        formula=lesser(var("reasonableReserve"),
                       mul(rate("1/10", var("dispositionGain")),
                           excess(lit(9), var("yearsAfterDisposition")))),
        amounts=[("reserve_fraction", 1, 10), ("reserve_years", 9, 1)],
        def_links=["ITA-248-PROP", "ITA-248-DISP", "ITA-40-1A"],
    ),
    rule(
        "ITA-40-2A", "40(2)(a)", "40", "prohibition", TAXPAYER,
        "Notwithstanding s. 40(1), subpara. 40(1)(a)(iii) does not permit a taxpayer to claim any reserve in computing a gain for a taxation year if (i) the taxpayer, at the end of the year or at any time in the immediately following year, was not resident in Canada or was exempt from tax under any provision of Part I; (ii) the purchaser is a corporation that, immediately after the sale, was controlled directly or indirectly in any manner whatever by the taxpayer or by a person or group controlling the taxpayer, or (where the taxpayer is a corporation) controlled the taxpayer; or (iii) the purchaser is a partnership in which the taxpayer was, immediately after the sale, a majority-interest partner.",
        conditions=[
            "subpara. (i): non-residence or tax exemption at the end of the year or at any time in the following year",
            "subpara. (ii): a purchaser corporation in the described control relationship immediately after the sale",
            "subpara. (iii): a purchaser partnership of which the taxpayer is a majority-interest partner immediately after the sale",
        ],
        overrides=[
            edge("notwithstanding", "40(1)(a)",
                 "Notwithstanding subsection 40(1)",
                 "the s. 40(2) chapeau; paragraph (a) displaces the reserve claim within para. 40(1)(a)."),
            edge("exception", "40(1)(a)(iii)",
                 "subparagraph 40(1)(a)(iii) does not apply to permit a taxpayer to claim any amount under that subparagraph",
                 "the reserve permission does not apply in the listed cases."),
        ],
        quote="subparagraph 40(1)(a)(iii) does not apply to permit a taxpayer to claim any amount under that subparagraph in computing a gain for a taxation year if",
        def_links=["ITA-40-1A", "ITA-248-PROP"],
    ),
    rule(
        "ITA-40-2B", "40(2)(b)", "40", "definition", ACT,
        "Notwithstanding s. 40(1), where the taxpayer is an individual, the gain for a taxation year from the disposition of a property that was the taxpayer's principal residence at any time after the acquisition date (the later of December 31, 1971 and the day the taxpayer last acquired or reacquired it) is A - (A x B/C) - D, where A is the gain that would be determined without para. (b) and ss. 110.6(19) and (21) (prGain); B is one plus the number of taxation years ending after the acquisition date for which the property is the taxpayer's principal residence and during which the taxpayer was resident in Canada, if the taxpayer was resident in Canada during the year that includes the acquisition date, or otherwise that number without the one; C is the number of taxation years ending after the acquisition date during which the taxpayer owned the property, jointly or otherwise; and D is, where the acquisition date is before February 23, 1994 and a s. 110.6(19) election was made in respect of the property, 4/3 of the lesser of the two election-based totals in subpara. (i) of the description of D, and zero in any other case (electionReduction). Formula: excess(prGain, prGain x prFraction + electionReduction), where prFraction is B/C: the expression type has no division by a variable, so the environment supplies the ratio of the two counts as one exact amount (B over C). The text states no floor of its own; s. 257 (ITA-257) deems a negative formula result nil, which matters where B exceeds C (the one-plus case with every owned year designated). The computation of D is carried in this statement only.",
        conditions=[
            "the taxpayer is an individual",
            "the property was the taxpayer's principal residence at any time after the acquisition date",
            "B counts only taxation years for which the property is the principal residence and during which the taxpayer was resident in Canada",
            "D is nil unless the acquisition date is before February 23, 1994 and a s. 110.6(19) election was made in respect of the property or an interest or right in it",
        ],
        overrides=[
            edge("notwithstanding", "40(1)(a)",
                 "Notwithstanding subsection 40(1)",
                 "the s. 40(2) chapeau; paragraph (b) replaces the gain otherwise computed under para. 40(1)(a)."),
        ],
        quote="where the taxpayer is an individual, the taxpayer’s gain for a taxation year from the disposition of a property that was the taxpayer’s principal residence at any time after the date (in this section referred to as the “acquisition date”) that is the later of December 31, 1971 and the day on which the taxpayer last acquired or reacquired it, as the case may be, is the amount determined by the formula",
        formula=excess(var("prGain"), add(mul(var("prGain"), var("prFraction")), var("electionReduction"))),
        amounts=[("B_plus_one_years", 1, 1), ("D_fraction", 4, 3), ("D_fmv_multiplier", 11, 10)],
        def_links=["ITA-54-PR", "ITA-40-1A", "ITA-257", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-40-2C", "40(2)(c)", "40", "definition", ACT,
        "Notwithstanding s. 40(1), where the taxpayer is an individual, the gain for a taxation year from the disposition of land used in a farming business carried on by the taxpayer that includes property that was at any time the taxpayer's principal residence is (i) the gain otherwise determined on the portion of the land that is not the principal residence, plus the gain, if any, determined under s. 40(2)(b) on the principal residence, or (ii) if the taxpayer so elects in prescribed manner, the gain on the whole land including the residence, determined without s. 40(2)(b) and subpara. (i) (landGain), less the total of $1,000 and $1,000 for each taxation year ending after the acquisition date for which the property was the taxpayer's principal residence and during which the taxpayer was resident in Canada (prYears). Formula (the subpara. (ii) election): landGain - (1,000 + 1,000 x prYears). The text states this as a subtraction (\"less the total of\") with no floor, and it is not an algebraic formula within s. 257, so the formula is a bare subtraction. The subpara. (i) computation is carried in this statement only.",
        conditions=[
            "the taxpayer is an individual",
            "the land was used in a farming business carried on by the taxpayer and includes property that was at any time the taxpayer's principal residence",
            "subpara. (ii) applies only if the taxpayer so elects in prescribed manner in respect of the land",
        ],
        overrides=[
            edge("notwithstanding", "40(1)(a)",
                 "Notwithstanding subsection 40(1)",
                 "the s. 40(2) chapeau; paragraph (c) replaces the gain otherwise computed under para. 40(1)(a)."),
        ],
        quote="where the taxpayer is an individual, the taxpayer’s gain for a taxation year from the disposition of land used in a farming business carried on by the taxpayer that includes property that was at any time the taxpayer’s principal residence is",
        formula=sub(var("landGain"), add(lit(1000), mul(lit(1000), var("prYears")))),
        amounts=[("base_dollars", 1000, 1), ("per_year_dollars", 1000, 1)],
        def_links=["ITA-54-PR", "ITA-40-2B", "ITA-40-1A", "ITA-248-DISP", "ITA-248-PROP"],
    ),
    rule(
        "ITA-40-2G", "40(2)(g)", "40", "definition", ACT,
        "Notwithstanding s. 40(1), a taxpayer's loss, if any, from the disposition of a property (other than, for the foreign affiliate surplus computations described, a property that is or would be excluded property within s. 95(1)) is nil to the extent that it is (i) a superficial loss; (ii) a loss from the disposition of a debt or other right to receive an amount, unless it was acquired to gain or produce income from a business or property (other than exempt income) or as consideration for a disposition of capital property to an arm's length person; (iii) a loss from the disposition of personal-use property of the taxpayer (other than listed personal property or a debt referred to in s. 50(2)); or (iv) a loss from the disposition of property to a trust governed by a DPSP, an employees profit sharing plan, an FHSA, an RDSP, a RRIF or a TFSA under which the taxpayer is a beneficiary or becomes a beneficiary immediately after the disposition, or to an RRSP trust of which the taxpayer or the spouse or common-law partner is or becomes, within 60 days after the end of the year, an annuitant.",
        conditions=[
            "only to the extent the loss is one of those described in subparas. (i) to (iv)",
            "subpara. (iii) excludes listed personal property and a debt referred to in s. 50(2)",
            "subpara. (iv)(A): the taxpayer is a beneficiary, or becomes one immediately after the disposition",
            "subpara. (iv)(B): the annuitant test runs to 60 days after the end of the taxation year",
        ],
        overrides=[
            edge("notwithstanding", "40(1)(b)",
                 "Notwithstanding subsection 40(1)",
                 "the s. 40(2) chapeau; paragraph (g) makes the loss otherwise computed under para. 40(1)(b) nil to the stated extent."),
        ],
        quote="a taxpayer’s loss, if any, from the disposition of a property",
        amounts=[("annuitant_window_days", 60, 1)],
        def_links=["ITA-54-SL", "ITA-54-PUP", "ITA-54-LPP", "ITA-54-CP", "ITA-40-1B", "ITA-248-PROP", "ITA-248-DISP"],
    ),
    # =====================================================================
    # s. 41: listed personal property
    # =====================================================================
    rule(
        "ITA-41-1", "41(1)", "41", "definition", ACT,
        "For the purposes of Part I, a taxpayer's taxable net gain for a taxation year from dispositions of listed personal property is 1/2 of the taxpayer's net gain for the year from such dispositions determined under s. 41(2). Formula: 1/2 of netGain.",
        quote="For the purposes of this Part, a taxpayer’s taxable net gain for a taxation year from dispositions of listed personal property is 1/2 of the amount determined under subsection 41(2) to be the taxpayer’s net gain for the year from dispositions of such property.",
        formula=rate("1/2", var("netGain")),
        amounts=[("inclusion_fraction", 1, 2)],
        def_links=["ITA-41-2", "ITA-54-LPP", "ITA-248-DISP"],
    ),
    rule(
        "ITA-41-2", "41(2)", "41", "definition", ACT,
        "A taxpayer's net gain for a taxation year from dispositions of listed personal property is determined as follows: (a) determine the amount, if any, by which the total of the taxpayer's gains for the year from dispositions of listed personal property (other than property described in subpara. 39(1)(a)(i.1)) exceeds the total of the taxpayer's losses for the year from such dispositions; (b) deduct such portion as the taxpayer may claim of the listed-personal-property losses for the 7 preceding and 3 following taxation years, deductible only to the extent not deducted for preceding years, oldest first, and only to the extent of the para. (a) amount; the remainder is the net gain. Formula: excess(lppGains, lppLosses) - lesser(lppLossClaim, excess(lppGains, lppLosses)), where lppLossClaim is the portion claimed (already limited by subparas. (b)(i) and (ii)); the lesser-of carries the subpara. (b)(iii) limit.",
        conditions=[
            "carried losses come only from the 7 taxation years immediately preceding and the 3 immediately following the year",
            "subpara. (b)(i): a loss is deductible only to the extent it exceeds the amounts already deducted in respect of it for preceding years",
            "subpara. (b)(ii): earlier years' losses are deducted first",
            "subpara. (b)(iii): no deduction beyond the para. (a) amount for the year",
        ],
        quote="A taxpayer’s net gain for a taxation year from dispositions of listed personal property is an amount determined as follows:",
        formula=sub(excess(var("lppGains"), var("lppLosses")),
                    lesser(var("lppLossClaim"), excess(var("lppGains"), var("lppLosses")))),
        amounts=[("carryback_years", 3, 1), ("carryforward_years", 7, 1)],
        def_links=["ITA-41-3", "ITA-54-LPP", "ITA-40-1A", "ITA-40-1B", "ITA-248-DISP"],
    ),
    rule(
        "ITA-41-3", "41(3)", "41", "definition", ACT,
        "In s. 41, a taxpayer's listed-personal-property loss for a taxation year means the amount, if any, by which the total of the taxpayer's losses for the year from dispositions of listed personal property exceeds the total of the taxpayer's gains for the year from such dispositions (other than property described in subpara. 39(1)(a)(i.1)). Formula: excess(lppLosses, lppGains).",
        quote="listed-personal-property loss of a taxpayer for a taxation year means the amount, if any, by which the total of the taxpayer’s losses for the year from dispositions of listed personal property exceeds the total of the taxpayer’s gains for the year from dispositions of listed personal property, other than property described in subparagraph 39(1)(a)(i.1).",
        formula=excess(var("lppLosses"), var("lppGains")),
        def_links=["ITA-54-LPP", "ITA-40-1A", "ITA-40-1B", "ITA-248-DISP"],
    ),
    # =====================================================================
    # s. 46: personal-use property
    # =====================================================================
    rule(
        "ITA-46-1A", "46(1)", "46", "definition", ACT,
        "Where a taxpayer has disposed of a personal-use property (other than an excluded property disposed of in circumstances to which s. 110.1(1), or the definition total charitable gifts, total cultural gifts or total ecological gifts in s. 118.1(1), applies), for the purposes of Subdivision c (a) the adjusted cost base of the property immediately before the disposition is deemed to be the greater of $1,000 and the adjusted cost base otherwise determined. Formula: greater(1,000, acb). Para. (b), the proceeds, is ITA-46-1B.",
        conditions=[
            "the property disposed of is personal-use property of the taxpayer",
            "it is not excluded property disposed of in the gift circumstances listed",
        ],
        overrides=[
            edge("deeming", "the adjusted cost base of the personal-use property",
                 "the adjusted cost base to the taxpayer of the property immediately before the disposition shall be deemed to be the greater of $1,000 and the amount otherwise determined to be its adjusted cost base to the taxpayer at that time",
                 "para. (a) deeming; the target is a subject matter."),
        ],
        quote="the adjusted cost base to the taxpayer of the property immediately before the disposition shall be deemed to be the greater of $1,000 and the amount otherwise determined to be its adjusted cost base to the taxpayer at that time;",
        formula=greater(lit(1000), var("acb")),
        amounts=[("floor_dollars", 1000, 1)],
        def_links=["ITA-54-PUP", "ITA-46-5", "ITA-54-ACB", "ITA-248-DISP"],
    ),
    rule(
        "ITA-46-1B", "46(1)", "46", "definition", ACT,
        "In the circumstances of s. 46(1) (see ITA-46-1A), for the purposes of Subdivision c (b) the taxpayer's proceeds of disposition of the personal-use property are deemed to be the greater of $1,000 and the proceeds otherwise determined. Formula: greater(1,000, proceeds).",
        conditions=[
            "the property disposed of is personal-use property of the taxpayer",
            "it is not excluded property disposed of in the gift circumstances listed",
        ],
        overrides=[
            edge("deeming", "the proceeds of disposition of the personal-use property",
                 "the taxpayer’s proceeds of disposition of the property shall be deemed to be the greater of $1,000 and the taxpayer’s proceeds of disposition of the property otherwise determined",
                 "para. (b) deeming; the target is a subject matter."),
        ],
        quote="the taxpayer’s proceeds of disposition of the property shall be deemed to be the greater of $1,000 and the taxpayer’s proceeds of disposition of the property otherwise determined.",
        formula=greater(lit(1000), var("proceeds")),
        amounts=[("floor_dollars", 1000, 1)],
        def_links=["ITA-54-PUP", "ITA-46-5", "ITA-54-POD", "ITA-248-DISP"],
    ),
    rule(
        "ITA-46-5", "46(5)", "46", "definition", ACT,
        "In s. 46, “excluded property” of a taxpayer means property acquired by the taxpayer, or by a person with whom the taxpayer does not deal at arm's length, in circumstances in which it is reasonable to conclude that the acquisition relates to an arrangement, plan or scheme promoted by another person or partnership under which it is reasonable to conclude that the property will be the subject of a gift to which s. 110.1(1), or the definition total charitable gifts, total cultural gifts or total ecological gifts in s. 118.1(1), applies.",
        quote="For the purpose of this section, excluded property of a taxpayer means property acquired by the taxpayer, or by a person with whom the taxpayer does not deal at arm’s length,",
        def_links=["ITA-248-PROP"],
    ),
]

COMBOS = [
    ("ITA-40-2B", "40(1)(a)", "notwithstanding"),
    ("ITA-40-2C", "40(1)(a)", "notwithstanding"),
    ("ITA-40-2G", "40(1)(b)", "notwithstanding"),
    ("ITA-40-2A", "40(1)(a)(iii)", "exception"),
    ("ITA-40-1.1", "40(1)(a)(iii)", "exception"),
    ("ITA-40-1A3", "40(1.1)", "subjectTo"),
    ("ITA-54-PR", "54.1(1)", "subjectTo"),
    ("ITA-38-AF", "38(a.1)", "subjectTo"),
    ("ITA-38-AF", "38(a.3)", "subjectTo"),
    ("ITA-39-1.1B", "39(1)(a)", "exception"),
]

EVALUATOR = r'''
/-- Whole dollars (or whole counts) as an amount, for golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- s. 38(a), typed extension of the pilot rule: 1/2 of the capital gain. -/
def taxableCapitalGain (g : Amount) : Amount :=
  evalExpr [("capitalGain", g)] (ruleFormula rule_ITA_38_AF)

/-- s. 38(b): 1/2 of the capital loss. -/
def allowableCapitalLoss (l : Amount) : Amount :=
  evalExpr [("capitalLoss", l)] (ruleFormula rule_ITA_38_B)

/-- s. 38(c): 1/2 of the business investment loss. -/
def allowableBil (l : Amount) : Amount :=
  evalExpr [("businessInvestmentLoss", l)] (ruleFormula rule_ITA_38_C)

/-- s. 40(1)(a), disposition in the year:
    excess(excess(proceeds, acb + outlays), reserveClaimed). -/
def gain (proceeds acb outlays reserve : Amount) : Amount :=
  evalExpr [("proceeds", proceeds), ("acb", acb), ("outlays", outlays),
            ("reserveClaimed", reserve)] (ruleFormula rule_ITA_40_1A)

/-- s. 40(1)(b), disposition in the year: excess(acb + outlays, proceeds). -/
def loss (proceeds acb outlays : Amount) : Amount :=
  evalExpr [("proceeds", proceeds), ("acb", acb), ("outlays", outlays)]
    (ruleFormula rule_ITA_40_1B)

/-- s. 40(1)(a)(iii): the reserve ceiling,
    lesser(reasonableReserve, (1/5 of dispositionGain) x excess(4, years)). -/
def reserveCap (reasonable dispositionGain years : Amount) : Amount :=
  evalExpr [("reasonableReserve", reasonable), ("dispositionGain", dispositionGain),
            ("yearsAfterDisposition", years)] (ruleFormula rule_ITA_40_1A3)

/-- s. 40(1.1): the reserve ceiling read with 1/10 and 9. -/
def reserveCapChild (reasonable dispositionGain years : Amount) : Amount :=
  evalExpr [("reasonableReserve", reasonable), ("dispositionGain", dispositionGain),
            ("yearsAfterDisposition", years)] (ruleFormula rule_ITA_40_1_1)

/-- s. 40(2)(b): A - (A x B/C) - D, floored by s. 257;
    `frac` is B/C as one exact amount. -/
def principalResidenceGain (a frac dd : Amount) : Amount :=
  evalExpr [("prGain", a), ("prFraction", frac), ("electionReduction", dd)]
    (ruleFormula rule_ITA_40_2B)

/-- s. 40(2)(c)(ii): the farm-land election, landGain - (1,000 + 1,000 x prYears). -/
def farmLandElectionGain (landGain prYears : Amount) : Amount :=
  evalExpr [("landGain", landGain), ("prYears", prYears)] (ruleFormula rule_ITA_40_2C)

/-- s. 39(1.1)(b): deemed foreign-currency capital gain. -/
def fxGain (gains losses : Amount) : Amount :=
  evalExpr [("fxGains", gains), ("fxLosses", losses)] (ruleFormula rule_ITA_39_1_1B)

/-- s. 39(1.1)(c): deemed foreign-currency capital loss. -/
def fxLoss (gains losses : Amount) : Amount :=
  evalExpr [("fxGains", gains), ("fxLosses", losses)] (ruleFormula rule_ITA_39_1_1C)

/-- s. 41(2): net gain from listed personal property. -/
def lppNetGain (gains losses claim : Amount) : Amount :=
  evalExpr [("lppGains", gains), ("lppLosses", losses), ("lppLossClaim", claim)]
    (ruleFormula rule_ITA_41_2)

/-- s. 41(1): taxable net gain, 1/2 of the net gain. -/
def lppTaxableNetGain (net : Amount) : Amount :=
  evalExpr [("netGain", net)] (ruleFormula rule_ITA_41_1)

/-- s. 46(1)(a): deemed adjusted cost base of personal-use property. -/
def pupAcb (acb : Amount) : Amount :=
  evalExpr [("acb", acb)] (ruleFormula rule_ITA_46_1A)

/-- s. 46(1)(b): deemed proceeds of personal-use property. -/
def pupProceeds (proceeds : Amount) : Amount :=
  evalExpr [("proceeds", proceeds)] (ruleFormula rule_ITA_46_1B)
'''

# Hand-worked fact patterns computed from the statutory text before
# drafting (golden.md, commit 67f28a3, FP1 to FP7).
GOLDEN = [
    # FP1: principal residence, 6 of 10 years designated, plus one.
    ("golden_fp1_gain_before_exemption",
     "amountEq (gain (d 800000) (d 480000) (d 20000) (d 0)) (d 300000) = true"),
    ("golden_fp1_principal_residence_partial",
     "amountEq (principalResidenceGain (d 300000) ⟨7, 10⟩ (d 0)) (d 90000) = true"),
    ("golden_fp1_taxable_capital_gain",
     "amountEq (taxableCapitalGain (principalResidenceGain (d 300000) ⟨7, 10⟩ (d 0))) (d 45000) = true"),
    # FP2: every year designated; B = C + 1, s. 257 floor.
    ("golden_fp2_principal_residence_full_floor",
     "amountEq (principalResidenceGain (d 300000) ⟨11, 10⟩ (d 0)) (d 0) = true"),
    # FP3: reserve in the year of sale and the year after.
    ("golden_fp3_reserve_cap_year_of_sale",
     "amountEq (reserveCap (d 240000) (d 300000) (d 0)) (d 240000) = true"),
    ("golden_fp3_gain_after_reserve",
     "amountEq (gain (d 500000) (d 200000) (d 0) (reserveCap (d 240000) (d 300000) (d 0))) (d 60000) = true"),
    ("golden_fp3_reserve_cap_second_year",
     "amountEq (reserveCap (d 240000) (d 300000) (d 1)) (d 180000) = true"),
    # FP4: personal-use property $1,000 rule.
    ("golden_fp4a_pup_both_floored",
     "amountEq (gain (pupProceeds (d 900)) (pupAcb (d 600)) (d 0) (d 0)) (d 0) = true"),
    ("golden_fp4b_pup_acb_floored",
     "amountEq (gain (pupProceeds (d 1500)) (pupAcb (d 500)) (d 0) (d 0)) (d 500) = true"),
    # FP5: allowable capital loss and ABIL.
    ("golden_fp5_allowable_capital_loss",
     "amountEq (allowableCapitalLoss (d 10000)) (d 5000) = true"),
    ("golden_fp5_allowable_bil",
     "amountEq (allowableBil (d 8000)) (d 4000) = true"),
    # FP6: listed personal property.
    ("golden_fp6_lpp_claim_limited",
     "amountEq (lppNetGain (d 5000) (d 2000) (d 4000)) (d 0) = true"),
    ("golden_fp6_lpp_no_claim",
     "amountEq (lppNetGain (d 5000) (d 2000) (d 0)) (d 3000) = true"),
    ("golden_fp6_lpp_taxable_net_gain",
     "amountEq (lppTaxableNetGain (lppNetGain (d 5000) (d 2000) (d 0))) (d 1500) = true"),
    # FP7: foreign currency, $200 allowance.
    ("golden_fp7_fx_gain",
     "amountEq (fxGain (d 1000) (d 300)) (d 500) = true"),
    ("golden_fp7_fx_loss_floor",
     "amountEq (fxLoss (d 1000) (d 300)) (d 0) = true"),
    # FP8 and FP9 were added after drafting (not part of the set fixed
    # before drafting), because the boundary generator cannot
    # discriminate the literals in these two formulas.
    ("golden_fp8_farm_land_election",
     "amountEq (farmLandElectionGain (d 50000) (d 10)) (d 39000) = true"),
    ("golden_fp9_child_reserve_cap",
     "amountEq (reserveCapChild (d 300000) (d 300000) (d 4)) (d 150000) = true"),
]

INTERACTIONS = [
    ("combo_child_reserve_cap_exceeds_general_after_four_years",
     "amountLe (reserveCap (d 300000) (d 300000) (d 4)) (reserveCapChild (d 300000) (d 300000) (d 4)) = true"),
    ("combo_loss_and_gain_not_both_positive",
     "amountEq (loss (d 500000) (d 200000) (d 0)) (d 0) = true"),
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
        "-- Income Tax Act (I-3.3): rules block ita-capital-gains-core, Capital gains core and the principal residence",
        "-- (Subdivision c in part: ss. 38(a.1)-(c) with a typed extension of pilot s. 38(a), 39(1), 39(1.1), 40(1), 40(1.1), 40(2)(a)-(c), (g), 41, 46(1), 46(5), 54 in part, 54.1, closed over ss. 248(1) in part and 257).",
        "import CaLaw.Rules",
        "",
        "set_option maxRecDepth 8192",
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
    print(
        f"{CHAPTER} {BLOCK}: {len(rules)} rules ({len(definition_ids)} definitions), "
        f"{len(edges)} override edges ({resolved} resolved inside the block, "
        f"{len(edges) - resolved} marked unencoded), {len(COMBOS)} combination theorems"
    )
    print("all quote, override-words and section checks pass")


if __name__ == "__main__":
    main()
