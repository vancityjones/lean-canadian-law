#!/usr/bin/env python3
"""Rules layer: Income Tax Act (I-3.3), block ita-income-basics:
Income basics and common deductions — Division B core: the s. 3
ordering computation, employment income (ss. 5-8), other income
(ss. 9-59 area: s. 9(3) extension and the s. 56 inclusions),
and the Subdivision E deductions this block names (s. 60
selection, moving expenses s. 62, child care expenses s. 63),
closed over the definitions those provisions use (ss. 7(7),
62(3), 63(3), 248(1)).

Encoded by the house method: golden cases and worked fact
patterns fixed before drafting (see the run record), a drafted
first pass, a separate blind second reading against the full
official XML text, and a fix cycle. Provisions already encoded
in pilot-ita (ss. 2, 4, 8(1) chapeau, 9(1), 9(2), 18, 20) are
extended, not redone: this slice adds the s. 8(1) paragraph
rules and s. 9(3) beside them.

Run: python3 tools/rules_ita-income-basics.py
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
BLOCK = "ita-income-basics"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "IncomeBasics.lean")
NAMESPACE = "CaLaw.Rules.IncomeBasics"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

VARS = {"paid", "earned", "annual", "other", "newWorkIncome"}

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


TAXPAYER_EMP = "a taxpayer with income from an office or employment"
TAXPAYER = "a taxpayer"

DATA = [
    # =====================================================================
    # Definition closure encoded in this block (12 terms)
    # =====================================================================
    rule(
        "ITA-248-ER", "248(1)", "248", "definition", "the Act",
        "“eligible relocation” means a relocation of a taxpayer in respect of which: (a) the relocation occurs to enable the taxpayer to carry on a business or to be employed at a location in Canada (the new work location), or to be a student in full-time attendance enrolled in a program at a post-secondary level at a location of a university, college or other educational institution (the new work location); (b) the taxpayer ordinarily resided before the relocation at an old residence; (c) except if the taxpayer is absent from but resident in Canada, both the old residence and the new residence are in Canada; and (d) the distance between the old residence and the new work location is not less than 40 kilometres greater than the distance between the new residence and the new work location.",
        conditions=[
            "the relocation enables the taxpayer to carry on a business, be employed, or attend a post-secondary program full-time, at the new work location",
            "the taxpayer ordinarily resided at the old residence before, and at the new residence after, the relocation",
            "except if the taxpayer is absent from but resident in Canada, both the old residence and the new residence are in Canada",
            "the distance between the old residence and the new work location is not less than 40 kilometres greater than the distance between the new residence and the new work location",
        ],
        amounts=[("min_distance_advantage_km", 40, 1)],
        quote="eligible relocation means a relocation of a taxpayer in respect of which the following apply:",
    ),
    rule(
        "ITA-248-EMPL", "248(1)", "248", "definition", "the Act",
        "“employment” means the position of an individual in the service of some other person (including Her Majesty or a foreign state or sovereign), and “servant” or “employee” means a person holding such a position.",
        quote="employment means the position of an individual in the service of some other person (including Her Majesty or a foreign state or sovereign) and servant or employee means a person holding such a position;",
    ),
    rule(
        "ITA-248-OFFICE", "248(1)", "248", "definition", "the Act",
        "“office” means the position of an individual entitling the individual to a fixed or ascertainable stipend or remuneration, and includes a judicial office, the office of a minister of the Crown, the office of a member of the Senate or House of Commons of Canada, a member of a legislative assembly or a member of a legislative or executive council and any other office, the incumbent of which is elected by popular vote or is elected or appointed in a representative capacity, and also includes the position of a corporation director; and “officer” means a person holding such an office.",
        quote="office means the position of an individual entitling the individual to a fixed or ascertainable stipend or remuneration and includes a judicial office, the office of a minister of the Crown",
    ),
    rule(
        "ITA-7-7-QP", "7(7)", "7", "definition", "the Act",
        "In s. 7 (and the other provisions the subsection names), “qualifying person” means a corporation or a mutual fund trust.",
        quote="qualifying person means a corporation or a mutual fund trust.",
    ),
    rule(
        "ITA-7-7-SEC", "7(7)", "7", "definition", "the Act",
        "In s. 7, “security” of a qualifying person means (a) if the person is a corporation, a share of the capital stock of the corporation, and (b) if the person is a mutual fund trust, a unit of the trust.",
        quote="security of a qualifying person means (a) if the person is a corporation, a share of the capital stock of the corporation; and (b) if the person is a mutual fund trust, a unit of the trust.",
        def_links=["ITA-7-7-QP"],
    ),
    rule(
        "ITA-62-3-ME", "62(3)", "62", "definition", "the Act",
        "In s. 62(1), “moving expenses” includes expenses incurred as or on account of: (a) travel costs (including a reasonable amount for meals and lodging) in moving the taxpayer and household members from the old residence to the new residence; (b) transporting or storing household effects; (c) meals and lodging near either residence for not more than 15 days; (d) cancelling the lease on the old residence; (e) selling costs for the old residence; (f) where the old residence is sold by the taxpayer or the taxpayer's spouse or common-law partner as a result of the move, the cost to the taxpayer of legal services in respect of the purchase of the new residence and of any tax, fee or duty (other than any goods and services tax or value-added tax) imposed on the transfer or registration of title to the new residence; (g) interest, property taxes, insurance and utilities for the old residence, capped at the lesser of $5,000 and the expenses for the vacant, listed-for-sale period; and (h) revising legal documents, replacing driver's licences and non-commercial vehicle permits (excluding any cost for vehicle insurance), and connecting or disconnecting utilities. For greater certainty, it does not include costs (other than the para. (f) costs) of acquiring the new residence.",
        conditions=[
            "para. (c) meals and lodging period does not exceed 15 days",
            "para. (g) carrying costs capped at the lesser of $5,000 and the expenses for the period the old residence is vacant, unrented and reasonably being sold",
        ],
        quote="moving expenses includes any expense incurred as or on account of",
        amounts=[("para_g_cap_dollars", 5000, 1), ("para_c_max_days", 15, 1)],
    ),
    rule(
        "ITA-63-3-ACCEA", "63(3)", "63", "definition", "the Act",
        "In s. 63, the “annual child care expense amount” in respect of an eligible child of a taxpayer for a taxation year is (a) $11,000 if the child is a person in respect of whom an amount may be deducted under s. 118.3 in computing a taxpayer's tax payable under this Part for the year, and (b) otherwise (i) $8,000 if the child is under 7 years of age at the end of the year, and (ii) $5,000 in any other case. Section 118.3 (disability amount) is in the non-refundable credits block, not encoded here.",
        conditions=[
            "$11,000 tier: the child is a person in respect of whom an amount may be deducted under s. 118.3",
            "$8,000 tier: the child is under 7 years of age at the end of the year",
            "$5,000 tier: any other eligible child",
        ],
        quote="annual child care expense amount , in respect of an eligible child of a taxpayer for a taxation year, means (a) $11,000, if the child is a person in respect of whom an amount may be deducted under section 118.3 in computing a taxpayer’s tax payable under this Part for the year, and (b) if the child is not a person referred to in paragraph (a), (i) $8,000, if the child is under 7 years of age at the end of the year, and (ii) $5,000, in any other case;",
        amounts=[("disability_tier_dollars", 11000, 1), ("under7_tier_dollars", 8000, 1), ("other_tier_dollars", 5000, 1)],
    ),
    rule(
        "ITA-63-3-CCE", "63(3)", "63", "definition", "the Act",
        "In s. 63, “child care expense” means an expense incurred in a taxation year to provide child care services in Canada for an eligible child (baby sitting, day nursery, or services at a boarding school or camp), (a) to enable the taxpayer, or the supporting person of the child who resided with the child when the expense was incurred, to work (employment duties, a business carried on alone or as an actively engaged partner), carry on grant-supported research or similar work, or attend a designated educational institution (defined in s. 248(1), not encoded in this block) or secondary school program meeting the duration and hours tests in the definition; and (b) provided by a resident of Canada other than the child's father or mother, a supporting person, a person under 18 related to the taxpayer, or a person in respect of whom s. 118 is deducted by the taxpayer or a supporting person. Boarding school and camp expenses are capped by the periodic amount times weeks attended (para. (c)), and para. (d) provides, for greater certainty, that any expenses described in subsection 118.2(2) and any other expenses that are paid for medical or hospital care, clothing, transportation or education or for board and lodging, except as otherwise expressly provided in this definition, are not child care expenses.",
        conditions=[
            "services provided in Canada for an eligible child",
            "the purpose test in para. (a): work, business, grant research, or a qualifying school program (at least 3 consecutive weeks; at least 10 hours per week or 12 hours per month on courses)",
            "the provider test in para. (b): resident of Canada, not a parent, supporting person, related person under 18, or s. 118 dependant of the taxpayer or a supporting person",
        ],
        quote="child care expense means an expense incurred in a taxation year for the purpose of providing in Canada, for an eligible child of a taxpayer, child care services including baby sitting services, day nursery services or services provided at a boarding school or camp if the services were provided",
        def_links=["ITA-63-3-ELIG", "ITA-63-3-SUPP", "ITA-63-3-PCCEA"],
    ),
    rule(
        "ITA-63-3-EARN", "63(3)", "63", "definition", "the Act",
        "In s. 63, “earned income” of a taxpayer means the total of (a) all salaries, wages and other remuneration, including gratuities, received by the taxpayer in respect of, in the course of, or because of, offices and employments; (b) all amounts included, or that would but for para. 81(1)(a) or s. 81(4) be included, because of s. 6 or 7 or paras. 56(1)(n), (n.1), (o) or (r), in computing the taxpayer's income; (c) all the taxpayer's incomes (or the amounts that would, but for para. 81(1)(a), be the taxpayer's incomes) from all businesses carried on either alone or as a partner actively engaged in the business; and (d) all amounts received by the taxpayer as, on account of, in lieu of payment of or in satisfaction of, a disability pension under the Canada Pension Plan or a provincial pension plan as defined in s. 3 of that Act.",
        quote="earned income of a taxpayer means the total of (a) all salaries, wages and other remuneration, including gratuities, received by the taxpayer in respect of in the course of, or because of, offices and employments,",
    ),
    rule(
        "ITA-63-3-ELIG", "63(3)", "63", "definition", "the Act",
        "In s. 63, “eligible child” of a taxpayer for a taxation year means (a) a child of the taxpayer or of the taxpayer's spouse or common-law partner, or (b) a child dependent on the taxpayer or the taxpayer's spouse or common-law partner for support whose income for the year does not exceed the amount determined for F in s. 118(1.1) for the year, if at any time during the year the child (c) is under 16 years of age, or (d) is dependent on the taxpayer or the spouse or common-law partner and has a mental or physical infirmity.",
        conditions=[
            "the child is under 16 years of age at any time during the year, or is dependent and has a mental or physical infirmity",
            "for a para. (b) child, the child's income for the year does not exceed the s. 118(1.1) F amount for the year",
        ],
        quote="eligible child of a taxpayer for a taxation year means (a) a child of the taxpayer or of the taxpayer’s spouse or common-law partner, or (b) a child dependent on the taxpayer or the taxpayer’s spouse or common-law partner for support and whose income for the year does not exceed the amount determined for F in subsection 118(1.1) for the year if at any time during the year, the child (c) is under 16 years of age, or (d) is dependent on the taxpayer or on the taxpayer’s spouse or common-law partner and has a mental or physical infirmity;",
        amounts=[("eligibility_age_years", 16, 1)],
    ),
    rule(
        "ITA-63-3-PCCEA", "63(3)", "63", "definition", "the Act",
        "In s. 63, the “periodic child care expense amount” in respect of an eligible child of a taxpayer for a taxation year means 1/40 of the annual child care expense amount in respect of the child for the year.",
        quote="periodic child care expense amount , in respect of an eligible child of a taxpayer for a taxation year, means 1/40 of the annual child care expense amount in respect of the child for the year;",
        amounts=[("periodic_fraction_denominator", 40, 1)],
        def_links=["ITA-63-3-ACCEA"],
    ),
    rule(
        "ITA-63-3-SUPP", "63(3)", "63", "definition", "the Act",
        "In s. 63, a “supporting person” of an eligible child of a taxpayer for a taxation year means a person, other than the taxpayer, who is (a) a parent of the child, (b) the taxpayer's spouse or common-law partner, or (c) an individual who deducted an amount under s. 118 for the year in respect of the child, if that person resided with the taxpayer at any time during the year and at any time within 60 days after the end of the year.",
        conditions=[
            "the person resided with the taxpayer at any time during the year and at any time within 60 days after the end of the year",
        ],
        quote="supporting person of an eligible child of a taxpayer for a taxation year means a person, other than the taxpayer, who is (a) a parent of the child, (b) the taxpayer’s spouse or common-law partner, or (c) an individual who deducted an amount under section 118 for the year in respect of the child if the parent, spouse or common-law partner or individual, as the case may be, resided with the taxpayer at any time during the year and at any time within 60 days after the end of the year.",
        amounts=[("residence_window_days_after_year_end", 60, 1)],
    ),
    # =====================================================================
    # Section 3: the Division B ordering computation
    # =====================================================================
    rule(
        "ITA-3", "3", "3", "definition", "the Act",
        "A taxpayer's income for a taxation year for the purposes of Part I is determined by the following rules: (a) determine the total of all amounts each of which is the taxpayer's income for the year (other than a taxable capital gain from the disposition of a property) from a source inside or outside Canada, including income from each office, employment, business and property; (b) determine the amount, if any, by which the total of taxable capital gains (other than from listed personal property) and the taxable net gain from listed personal property exceeds the amount, if any, by which allowable capital losses (other than from listed personal property) exceed allowable business investment losses; (c) determine the amount, if any, by which the para. (a) total plus the para. (b) amount exceeds the deductions permitted by Subdivision E (except to the extent taken into account under para. (a)); (d) determine the amount, if any, by which the para. (c) amount exceeds the total of losses for the year from an office, employment, business or property and allowable business investment losses; (e) where an amount is determined under para. (d), the taxpayer's income for the year is that amount; and (f) in any other case, the taxpayer is deemed to have income for the year of zero. The computation is carried in prose: the para. (b) capital-gains machinery belongs to the capital gains block, and the Subdivision E deductions are the ss. 60 to 66.x provisions, of which this block encodes ss. 60 (in part), 62 and 63.",
        conditions=[
            "para. (a) excludes taxable capital gains from the disposition of a property",
            "para. (c) takes the Subdivision E deductions only except to the extent they were taken into account under para. (a)",
            "para. (f): if no amount is determined under para. (d), income for the year is deemed to be zero",
        ],
        overrides=[
            edge("deeming", "income for the year in an amount equal to zero",
                 "the taxpayer shall be deemed to have income for the year in an amount equal to zero",
                 "para. (f) deems a nil income where the para. (d) computation yields no amount; the target is a subject matter, not a provision."),
        ],
        quote="The income of a taxpayer for a taxation year for the purposes of this Part is the taxpayer’s income for the year determined by the following rules:",
    ),
    # =====================================================================
    # Sections 5 to 8: employment income
    # =====================================================================
    rule(
        "ITA-5-1", "5(1)", "5", "definition", TAXPAYER_EMP,
        "Subject to Part I, a taxpayer's income for a taxation year from an office or employment is the salary, wages and other remuneration, including gratuities, received by the taxpayer in the year.",
        overrides=[
            edge("subjectTo", "this Part", "Subject to this Part",
                 "the chapeau's own words; the inclusions of s. 6 and the deductions of s. 8 operate inside this Part."),
        ],
        quote="Subject to this Part, a taxpayer’s income for a taxation year from an office or employment is the salary, wages and other remuneration, including gratuities, received by the taxpayer in the year.",
        def_links=["ITA-248-EMPL", "ITA-248-OFFICE"],
    ),
    rule(
        "ITA-5-2", "5(2)", "5", "definition", TAXPAYER_EMP,
        "A taxpayer's loss for a taxation year from an office or employment is the amount of the taxpayer's loss, if any, for the year from that source, computed by applying, with such modifications as the circumstances require, the provisions of this Act respecting the computation of income from that source.",
        quote="A taxpayer’s loss for a taxation year from an office or employment is the amount of the taxpayer’s loss, if any, for the taxation year from that source computed by applying, with such modifications as the circumstances require, the provisions of this Act respecting the computation of income from that source.",
        def_links=["ITA-248-EMPL", "ITA-248-OFFICE"],
    ),
    rule(
        "ITA-6-1A", "6(1)(a)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income for a year as income from an office or employment the value of board, lodging and other benefits of any kind whatever received or enjoyed by the taxpayer, or by a person who does not deal at arm's length with the taxpayer, in the year in respect of, in the course of, or by virtue of the taxpayer's office or employment, except any benefit derived from the employer's contributions to or under a deferred profit sharing plan, an employee life and health trust, a group sickness or accident insurance plan, a group term life insurance policy, a pooled registered pension plan, a private health services plan, a registered pension plan, or a supplementary unemployment benefit plan (the full excepted list is in the provision), and except the other benefits the paragraph's subparagraphs carve out.",
        conditions=[
            "the benefit is received or enjoyed in the year by the taxpayer or a person not dealing at arm's length with the taxpayer",
            "the benefit is in respect of, in the course of, or by virtue of the office or employment",
            "benefits from the employer's contributions to the listed plans (including a pooled registered pension plan) are excepted",
        ],
        quote="the value of board, lodging and other benefits of any kind whatever received or enjoyed by the taxpayer, or by a person who does not deal at arm’s length with the taxpayer, in the year in respect of, in the course of, or by virtue of the taxpayer’s office or employment, except any benefit",
        def_links=["ITA-248-EMPL", "ITA-248-OFFICE"],
    ),
    rule(
        "ITA-6-1B", "6(1)(b)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income from an office or employment all amounts received by the taxpayer in the year as an allowance for personal or living expenses or as an allowance for any other purpose, except the travel, personal or living expense allowances the paragraph excepts (allowances expressly fixed in an Act of Parliament, Treasury Board allowances for Inquiries Act appointments, and the other excepted allowances the paragraph lists, including certain automobile allowances measured on distance travelled).",
        conditions=[
            "the amount is received in the year as an allowance for personal or living expenses or for any other purpose",
            "the excepted allowances in subparagraphs (i) to (vii.1) are not included",
        ],
        quote="all amounts received by the taxpayer in the year as an allowance for personal or living expenses or as an allowance for any other purpose, except",
        def_links=["ITA-248-EMPL", "ITA-248-OFFICE"],
    ),
    rule(
        "ITA-6-1C", "6(1)(c)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income from an office or employment director's or other fees received by the taxpayer in the year in respect of, in the course of, or by virtue of an office or employment.",
        quote="director’s or other fees received by the taxpayer in the year in respect of, in the course of, or by virtue of an office or employment;",
        def_links=["ITA-248-OFFICE", "ITA-248-EMPL"],
    ),
    rule(
        "ITA-6-1D", "6(1)(d)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income from an office or employment amounts allocated to the taxpayer in the year by a trustee under an employees profit sharing plan as provided by s. 144 (except s. 144(4)), and amounts required by s. 144(7) to be included in computing the taxpayer's income for the year. Section 144 is not encoded in this block.",
        quote="amounts allocated to the taxpayer in the year by a trustee under an employees profit sharing plan as provided by section 144 except subsection 144(4), and amounts required by subsection 144(7) to be included in computing the taxpayer’s income for the year;",
    ),
    rule(
        "ITA-6-1E", "6(1)(e)", "6", "definition", TAXPAYER_EMP,
        "Where at any time in the year an automobile is made available to the taxpayer, or to a person who does not deal at arm's length with the taxpayer, by an employer because of a previous, current or intended office or employment of the taxpayer, there shall be included the amount, if any, by which a reasonable standby charge for the automobile for the total days it was made available in the year (computed under s. 6(2)) exceeds the total of all amounts, each of which is an amount (other than an expense related to the operation of the automobile) paid in the year by the taxpayer, or the person related to the taxpayer, to the employer for the use of the automobile. The standby charge computation itself is encoded at s. 6(2) in prose.",
        conditions=[
            "an automobile is made available in the year by the employer because of the taxpayer's office or employment",
            "the inclusion is the excess of the reasonable standby charge over amounts paid to the employer in the year for the use of the automobile",
            "the offset in subpara. (ii) counts only amounts other than expenses related to the operation of the automobile",
        ],
        quote="if at any time in the year an automobile is made available to the taxpayer, or to a particular person who does not deal at arm’s length with the taxpayer, by another person (referred to in this paragraph as “the employer”) because of or as a consequence of a previous, the current or an intended office or employment of the taxpayer, the amount, if any, by which",
    ),
    rule(
        "ITA-6-1E1", "6(1)(e.1)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income from an office or employment the total of all amounts contributed in the year in respect of the taxpayer by the taxpayer's employer to a group sickness or accident insurance plan, except to the extent the contributions are attributable to benefits under the plan that, if received by the taxpayer, would be included in the taxpayer's income under para. 6(1)(f) in the year the benefits are received (reading that paragraph without its subparagraph (v)).",
        conditions=[
            "the contributions are made in the year by the employer in respect of the taxpayer to a group sickness or accident insurance plan",
            "contributions attributable to para. (f)-taxable benefits are excepted",
        ],
        overrides=[
            edge("exception", "6(1)(f)",
                 "except to the extent that the contributions are attributable to benefits under the plan that, if received by the taxpayer, would be included in the taxpayer’s income under paragraph (f) in the year the benefits are received if that paragraph were read without regard to its subparagraph (v)"),
        ],
        quote="the total of all amounts contributed in the year in respect of the taxpayer by the taxpayer’s employer to a group sickness or accident insurance plan, except to the extent that the contributions are attributable to benefits under the plan that, if received by the taxpayer, would be included in the taxpayer’s income under paragraph (f) in the year the benefits are received if that paragraph were read without regard to its subparagraph (v);",
    ),
    rule(
        "ITA-6-1F", "6(1)(f)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income from an office or employment the total of all amounts received by the taxpayer in the year that were payable to the taxpayer on a periodic basis in respect of the loss of all or any part of the taxpayer's income from an office or employment, pursuant to (i) a sickness or accident insurance plan, (ii) a disability insurance plan, (iii) an income maintenance insurance plan, or (iii.1) a plan described in any of subparagraphs (i) to (iii) that is administered or provided by an employee life and health trust, in each case to or under which the taxpayer's employer has made a contribution, not exceeding the amount, if any, by which (iv) the total of all such amounts received by the taxpayer pursuant to the plan before the end of the year exceeds (v) the total of the contributions made by the taxpayer under the plan before the end of the year, each total computed with the lookback windows subparagraphs (iv) and (v) prescribe.",
        conditions=[
            "the amounts are received in the year and were payable on a periodic basis in respect of the loss of income from an office or employment",
            "the plan is one of the kinds the paragraph lists, and the taxpayer's employer made a contribution to or under the plan",
            "the inclusion does not exceed the excess of the total amounts received pursuant to the plan before the end of the year over the total of the contributions made by the taxpayer under the plan before the end of the year",
        ],
        quote="the total of all amounts received by the taxpayer in the year that were payable to the taxpayer on a periodic basis in respect of the loss of all or any part of the taxpayer’s income from an office or employment, pursuant to",
    ),
    rule(
        "ITA-6-1G", "6(1)(g)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income from an office or employment the total of all amounts each of which is an amount received by the taxpayer in the year out of or under an employee benefit plan, or from the disposition of any interest in such a plan, other than the portion that is a death benefit (or would be one but for the deduction in the s. 248(1) definition of that term), a return of amounts contributed to the plan by the taxpayer or a deceased employee of whom the taxpayer is an heir or legal representative, to the extent that the amounts were not deducted in computing the taxable income of the taxpayer or the deceased employee for any taxation year, a superannuation or pension benefit attributable to services rendered by a person in a period throughout which the person was not resident in Canada, or a designated employee benefit as defined in s. 144.1(1).",
        conditions=[
            "the amount is received in the year out of or under an employee benefit plan, or from disposing of an interest in one",
            "the portions described in subparagraphs (i) to (iv) are excluded",
        ],
        quote="the total of all amounts each of which is an amount received by the taxpayer in the year out of or under an employee benefit plan or from the disposition of any interest in any such plan, other than the portion thereof that is",
    ),
    rule(
        "ITA-6-1H", "6(1)(h)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income from an office or employment amounts allocated to the taxpayer for the year by a trustee under an employee trust.",
        quote="amounts allocated to the taxpayer for the year by a trustee under an employee trust;",
    ),
    rule(
        "ITA-6-1I", "6(1)(i)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income from an office or employment the amount, if any, by which the total of all amounts received by any person as benefits (other than amounts received by or from a trust governed by a salary deferral arrangement) in the year out of or under a salary deferral arrangement in respect of the taxpayer exceeds the amount, if any, by which the deferred amounts included under para. 6(1)(a) as benefits in the taxpayer's income for preceding years exceed the total of deferred amounts received in preceding years and deferred amounts deducted under para. 8(1)(o) in computing the taxpayer's income for the year or preceding taxation years. The computation is carried in prose; the reference to para. 8(1)(o) is a netting reference inside the computation and is carried here in the statement, not as an override edge.",
        conditions=[
            "benefits are received in the year by any person out of or under a salary deferral arrangement in respect of the taxpayer",
            "amounts received by or from a trust governed by a salary deferral arrangement are excluded",
        ],
        quote="the amount, if any, by which the total of all amounts received by any person as benefits (other than amounts received by or from a trust governed by a salary deferral arrangement) in the year out of or under a salary deferral arrangement in respect of the taxpayer exceeds the amount, if any, by which",
    ),
    rule(
        "ITA-6-1J", "6(1)(j)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income from an office or employment amounts received by the taxpayer in the year as an award or reimbursement in respect of an amount that would, if the taxpayer were entitled to no reimbursements or awards, be deductible under s. 8(1) in computing the taxpayer's income, except to the extent the amounts are otherwise included in the taxpayer's income for the year or are taken into account in computing the amount claimed under s. 8(1) by the taxpayer for the year or a preceding year.",
        conditions=[
            "the amount is an award or reimbursement for an amount that would otherwise be deductible under s. 8(1)",
            "amounts otherwise included in income, or taken into account in a s. 8(1) claim, are excepted",
        ],
        quote="amounts received by the taxpayer in the year as an award or reimbursement in respect of an amount that would, if the taxpayer were entitled to no reimbursements or awards, be deductible under subsection 8(1) in computing the income of the taxpayer, except to the extent that the amounts so received",
    ),
    rule(
        "ITA-6-1K", "6(1)(k)", "6", "definition", TAXPAYER_EMP,
        "Where (i) an amount is determined under para. 6(1)(e) in respect of an automobile made available to the taxpayer, (ii) amounts related to the operation of the automobile are paid or payable by the employer in respect of the periods it was made available, otherwise than because of the use of the automobile in connection with or in the course of the taxpayer's office or employment, and (iii) the total of the amounts so paid or payable is not paid in the year or within 45 days after the end of the year to the payor by the taxpayer or by the person related to the taxpayer, there shall be included the amount in respect of the operation of the automobile determined by the formula A − B, where A is (iv) where the automobile is used primarily in the performance of the duties of the office or employment during those periods and the taxpayer notifies the employer in writing before the end of the year of the taxpayer's intention to use this measure, 1/2 of the amount determined under subpara. 6(1)(e)(i), and (v) in any other case, the amount equal to the product obtained when the amount prescribed for the year is multiplied by the total number of kilometres that the automobile is driven in those periods otherwise than in connection with or in the course of the office or employment, and B is the total of all amounts in respect of the operation of the automobile in the year paid in the year or within 45 days after the end of the year to the payor by the taxpayer or by the person related to the taxpayer. The prescribed amount lives in the Regulations, outside this block; the formula is carried in prose.",
        conditions=[
            "an amount is determined under para. 6(1)(e) in respect of the automobile for the year",
            "the employer pays or is to pay amounts related to the operation of the automobile otherwise than because of its employment use",
            "the total of those amounts is not paid in the year or within 45 days after the end of the year to the payor by the taxpayer or by the person related to the taxpayer",
            "the 1/2-of-standby measure in A requires primary employment use during the periods and written notice to the employer before the end of the year",
        ],
        amounts=[("standby_fraction", 1, 2), ("repayment_window_days", 45, 1)],
        quote="in any other case, the amount equal to the product obtained when the amount prescribed for the year is multiplied by the total number of kilometres that the automobile is driven (otherwise than in connection with or in the course of the taxpayer’s office or employment) during the period or periods referred to in subparagraph 6(1)(k)(ii), and",
    ),
    rule(
        "ITA-6-1L", "6(1)(l)", "6", "definition", TAXPAYER_EMP,
        "There shall be included in computing a taxpayer's income from an office or employment the value of a benefit in respect of the operation of an automobile (other than a benefit to which para. 6(1)(k) applies, or would apply but for subpara. 6(1)(k)(iii)) received or enjoyed by the taxpayer, or by a person related to the taxpayer, in the year in respect of, in the course of, or because of the taxpayer's office or employment.",
        conditions=[
            "the benefit is not one to which para. (k) applies or would apply but for subpara. (k)(iii)",
        ],
        overrides=[
            edge("exception", "6(1)(k)",
                 "other than a benefit to which paragraph (k) applies or would apply but for subparagraph (k)(iii)"),
        ],
        quote="the value of a benefit in respect of the operation of an automobile (other than a benefit to which paragraph (k) applies or would apply but for subparagraph (k)(iii)) received or enjoyed by the taxpayer, or by a person related to the taxpayer, in the year in respect of, in the course of or because of, the taxpayer’s office or employment.",
    ),
    rule(
        "ITA-6-2", "6(2)", "6", "definition", "the Act",
        "For the purposes of para. 6(1)(e), a reasonable standby charge for an automobile for the total number of days (the “total available days”) in a taxation year during which the automobile is made available to a taxpayer, or to a person who does not deal at arm's length with the taxpayer, by the employer shall be deemed to be the amount determined by the formula A/B × [2% × (C × D) + 2/3 × (E − F)], where A is the lesser of the total kilometres that the automobile is driven (otherwise than in connection with or in the course of the taxpayer's office or employment) during the total available days and the value determined for the description of B, if the taxpayer is required by the employer to use the automobile in connection with or in the course of the office or employment and the distance travelled by the automobile in the total available days is primarily in connection with or in the course of the office or employment, and is the value determined for the description of B in any other case; B is the product obtained when 1,667 is multiplied by the quotient obtained by dividing the total available days by 30, with the rounding the subsection prescribes; C is the cost of the automobile to the employer where the employer owns the automobile at any time in the year; D is the number obtained by dividing the days when the employer owns the automobile by 30, with the rounding the subsection prescribes; E is the total of all amounts that may reasonably be regarded as having been payable by the employer to a lessor for the purpose of leasing the automobile for the total available days; and F is the part of E that may reasonably be regarded as having been payable for insurance against loss of, or damage to, the automobile. The term “automobile” is defined in s. 248(1) and is not encoded in this block; it is a named gap. The COVID-19 deeming rules in ss. 6(2.1) to (2.3), the automobile salesperson rule, and ss. 6(1.1), (1.2) and (3.1) are not encoded; they are named here as gaps inside this section. Para. 6(1)(f.1) is likewise not encoded in this block.",
        conditions=[
            "the automobile is made available by the employer to the taxpayer or a person not dealing at arm's length with the taxpayer",
            "the lesser-of measure in A applies only where the taxpayer is required by the employer to use the automobile in the employment and the distance travelled in the total available days is primarily in connection with the employment",
        ],
        overrides=[
            edge("deeming", "a reasonable standby charge for the automobile",
                 "shall be deemed to be the amount determined by the formula",
                 "the subsection deems the formula amount to be the reasonable standby charge; the target is a subject matter, not a provision."),
        ],
        quote="a reasonable standby charge for an automobile for the total number of days (in this subsection referred to as the “total available days”) in a taxation year during which the automobile is made available",
        amounts=[("standby_rate_percent_per_month", 2, 1), ("personal_km_factor", 1667, 1), ("leasing_fraction", 2, 3)],
    ),
    rule(
        "ITA-6-3", "6(3)", "6", "definition", "the Act",
        "An amount received by one person from another during a period while the payee was an officer of, or in the employment of, the payer, or on account, in lieu of payment or in satisfaction of an obligation arising out of an agreement made by the payer with the payee immediately prior to, during or immediately after a period that the payee was an officer of, or in the employment of, the payer, is deemed, for the purposes of s. 5, to be remuneration for the payee's services rendered as an officer or during the period of employment, unless it is established that, irrespective of when the agreement, if any, under which the amount was received was made or the form or legal effect thereof, it cannot reasonably be regarded as having been received as consideration or partial consideration for accepting the office or entering into the contract of employment, as remuneration or partial remuneration for services as an officer or under the contract of employment, or as the other consideration the subsection's paras. (c) to (e) list.",
        overrides=[
            edge("deeming", "5",
                 "shall be deemed, for the purposes of section 5, to be remuneration for the payee’s services rendered as an officer or during the period of employment",
                 "the deeming aims at s. 5 as a whole; this slice encodes ss. 5(1) and 5(2), so the edge target is the section, marked unencoded."),
        ],
        quote="shall be deemed, for the purposes of section 5, to be remuneration for the payee’s services rendered as an officer or during the period of employment, unless it is established that, irrespective of when the agreement, if any, under which the amount was received was made or the form or legal effect thereof, it cannot reasonably be regarded as having been received",
    ),
    rule(
        "ITA-6-4", "6(4)", "6", "definition", TAXPAYER_EMP,
        "Where at any time in a taxation year a taxpayer's life is insured under a group term life insurance policy, there shall be included in computing the taxpayer's income for the year from an office or employment the amount, if any, prescribed for the year in respect of the insurance.",
        conditions=[
            "the prescribed amount lives in the Regulations, outside this block",
        ],
        quote="Where at any time in a taxation year a taxpayer’s life is insured under a group term life insurance policy, there shall be included in computing the taxpayer’s income for the year from an office or employment the amount, if any, prescribed",
    ),
    rule(
        "ITA-6-6", "6(6)", "6", "exemption", TAXPAYER_EMP,
        "Notwithstanding s. 6(1), in computing a taxpayer's income for a taxation year from an office or employment, there shall not be included any amount received or enjoyed by the taxpayer in respect of board, lodging or transportation, or the value of those things, at a special work site or a remote location, where the paragraph's conditions are met (including that the taxpayer's ordinary residence and work patterns meet the special work site or remote location tests the subsection states). Only the exclusion rule is encoded; the subsection's full condition list is in the provision.",
        conditions=[
            "the amount is received or enjoyed in respect of board, lodging or transportation at a special work site or a remote location",
            "the subsection's conditions for the special work site or remote location branch are met",
        ],
        overrides=[
            edge("notwithstanding", "6(1)", "Notwithstanding subsection 6(1),",
                 "the edge aims at s. 6(1) as a whole; this slice encodes s. 6(1) paragraph by paragraph, so the target is marked unencoded."),
        ],
        quote="Notwithstanding subsection 6(1), in computing the income of a taxpayer for a taxation year from an office or employment, there shall not be included any amount received or enjoyed by the taxpayer in respect of, in the course or by virtue of the office or employment",
    ),
    rule(
        "ITA-6-16", "6(16)", "6", "exemption", "an individual with employment income",
        "Notwithstanding s. 6(1), in computing an individual's income for a taxation year from an office or employment, there shall not be included any amount received or enjoyed by the individual in respect of, in the course of or because of the individual's office or employment that is the value of a benefit relating to, or an allowance (not in excess of a reasonable amount) in respect of expenses incurred by the individual for, the disability-related purposes the subsection lists, beginning with the transportation of the individual. Only the exclusion rule is encoded; the subsection's full list is in the provision and in the s. 6(17) definitions, which are not encoded.",
        overrides=[
            edge("notwithstanding", "6(1)", "Notwithstanding subsection 6(1),",
                 "the edge aims at s. 6(1) as a whole; this slice encodes s. 6(1) paragraph by paragraph, so the target is marked unencoded."),
        ],
        quote="Notwithstanding subsection 6(1), in computing an individual’s income for a taxation year from an office or employment, there shall not be included any amount received or enjoyed by the individual in respect of, in the course of or because of the individual’s office or employment that is the value of a benefit relating to, or an allowance (not in excess of a reasonable amount) in respect of expenses incurred by the individual for,",
    ),
    rule(
        "ITA-7-1", "7(1)", "7", "definition", "an employee under a securities agreement",
        "Subject to s. 7(1.1), where a particular qualifying person has agreed to sell or issue securities of the particular qualifying person (or of a qualifying person with which it does not deal at arm's length) to an employee of the particular qualifying person or of a qualifying person with which it does not deal at arm's length, and the employee has acquired securities under the agreement, the employee is deemed to have received, because of the employee's employment, a benefit equal to the amount, if any, by which the value of the securities at the time the employee acquired them exceeds the total of the amount paid or to be paid to the particular qualifying person by the employee for the securities and the amount, if any, paid by the employee to acquire the right to acquire the securities, in the taxation year the paragraph specifies (the year of acquisition, or, for the dispositions the subsection names, the year of disposition or death). The subsection's lettered branches (paras. (a), (b), (b.1), (c), (d), (d.1) and (e)) each deem a benefit received in the circumstances and the taxation year they specify; they are carried in prose in summary and the full computation is in the provision. Subsections 7(1.11), (1.3), (1.31), (1.4), (4) and (6) are not encoded; they are named gaps of this block.",
        conditions=[
            "a qualifying person agreed to sell or issue its securities (or a non-arm's length qualifying person's securities) to an employee",
            "the employee acquired securities under the agreement",
            "the benefit is measured at acquisition value net of the amounts the subsection nets, and is taxed in the year the subsection specifies",
        ],
        overrides=[
            edge("subjectTo", "7(1.1)", "Subject to subsection (1.1),"),
            edge("deeming", "the benefit under paragraph 7(1)(a)",
                 "is deemed to have been received",
                 "para. (a) deems the benefit to have been received by the employee because of the employee's employment."),
            edge("deeming", "the benefit under paragraph 7(1)(b)",
                 "is deemed to have been received",
                 "para. (b) carries the same deeming for its branch."),
            edge("deeming", "the benefit under paragraph 7(1)(b.1)",
                 "is deemed to have been received",
                 "para. (b.1) carries the same deeming for its branch."),
            edge("deeming", "the benefit under paragraph 7(1)(c)",
                 "is deemed to have been received",
                 "para. (c) carries the same deeming for its branch."),
            edge("deeming", "the benefit under paragraph 7(1)(d)",
                 "is deemed to have been received",
                 "para. (d) carries the same deeming for its branch."),
            edge("deeming", "the benefit under paragraph 7(1)(d.1)",
                 "is deemed to have been received",
                 "para. (d.1) carries the same deeming for its branch."),
            edge("deeming", "the benefit under paragraph 7(1)(e)",
                 "is deemed to have been received",
                 "para. (e) carries the same deeming for its branch."),
        ],
        quote="Subject to subsection (1.1), where a particular qualifying person has agreed to sell or issue securities of the particular qualifying person (or of a qualifying person with which the particular qualifying person does not deal at arm’s length) to an employee",
        def_links=["ITA-7-7-QP", "ITA-7-7-SEC", "ITA-248-EMPL"],
    ),
    rule(
        "ITA-7-1.1", "7(1.1)", "7", "definition", "an employee of a Canadian-controlled private corporation",
        "Where after March 31, 1977 a Canadian-controlled private corporation has agreed to sell or issue a share of its capital stock (or of a Canadian-controlled private corporation with which it does not deal at arm's length) to an employee, then in applying para. 7(1)(a) to the employee's acquisition of the share, the reference in that paragraph to the taxation year in which the employee acquired the securities is read as a reference to the taxation year in which the employee disposed of or exchanged the securities, subject to the subsection's own conditions and exceptions.",
        conditions=[
            "the agreement is made after March 31, 1977 by a Canadian-controlled private corporation",
            "the share is of the corporation or of a Canadian-controlled private corporation with which it does not deal at arm's length",
            "at the time immediately after the agreement was made, the employee was dealing at arm's length with the corporation, with the Canadian-controlled private corporation whose share was agreed to be sold by the corporation, and with the Canadian-controlled private corporation that is the employer of the employee",
        ],
        overrides=[
            edge("exception", "7(1)",
                 "in applying paragraph (1)(a) in respect of the employee’s acquisition of the share, the reference in that paragraph to “the taxation year in which the employee acquired the securities” shall be read as a reference to “the taxation year in which the employee disposed of or exchanged the securities”",
                 "s. 7(1.1) rewrites the timing reference in para. 7(1)(a); carried as an exception edge on the rewriting provision."),
        ],
        quote="in applying paragraph (1)(a) in respect of the employee’s acquisition of the share, the reference in that paragraph to “the taxation year in which the employee acquired the securities” shall be read as a reference to “the taxation year in which the employee disposed of or exchanged the securities”.",
        def_links=["ITA-7-7-SEC"],
    ),
    rule(
        "ITA-7-2", "7(2)", "7", "definition", "the Act",
        "If a security is held by a trustee in trust or otherwise, whether absolutely, conditionally or contingently, for an employee, the employee is deemed, for the purposes of s. 7 and paras. 110(1)(d) to (d.1), to have acquired the security at the time the trust began to so hold it, and to have exchanged or disposed of the security at the time the trust exchanged it or disposed of it to any person other than the employee.",
        overrides=[
            edge("deeming", "this section",
                 "the employee is deemed, for the purposes of this section and paragraphs 110(1)(d) to (d.1),",
                 "the deeming target is s. 7 as a whole and the s. 110 deduction provisions, outside this slice's encoded provisions."),
        ],
        quote="the employee is deemed, for the purposes of this section and paragraphs 110(1)(d) to (d.1),",
        def_links=["ITA-7-7-SEC", "ITA-248-EMPL"],
    ),
    rule(
        "ITA-7-3", "7(3)", "7", "definition", "an employee under a securities agreement",
        "If a particular qualifying person has agreed to sell or issue securities of the particular qualifying person, or of a qualifying person with which it does not deal at arm's length, to an employee of the particular qualifying person or of a qualifying person with which it does not deal at arm's length, then (a) except as provided by this section, the employee is deemed to have neither received nor enjoyed any benefit under or because of the agreement, and (b) the income for a taxation year of any person is deemed to be not less than its income for the year would have been if a benefit had not been conferred on the employee by the sale or issue of the securities.",
        conditions=[
            "a particular qualifying person has agreed to sell or issue securities to an employee under a securities agreement",
        ],
        overrides=[
            edge("deeming", "any benefit under or because of the agreement",
                 "the employee is deemed to have neither received nor enjoyed any benefit under or because of the agreement"),
            edge("deeming", "the income for a taxation year of any person",
                 "the income for a taxation year of any person is deemed to be not less than its income for the year would have been if a benefit had not been conferred on the employee by the sale or issue of the securities"),
        ],
        quote="If a particular qualifying person has agreed to sell or issue securities of the particular person, or of a qualifying person with which it does not deal at arm’s length, to an employee of the particular person or of a qualifying person with which it does not deal at arm’s length",
        def_links=["ITA-7-7-QP", "ITA-7-7-SEC"],
    ),
    rule(
        "ITA-7-5", "7(5)", "7", "applicationGate", "the Act",
        "Section 7 does not apply if the benefit conferred by the agreement was not received in respect of, in the course of, or by virtue of, the employment.",
        conditions=[
            "the benefit conferred by the agreement was not received in respect of, in the course of, or by virtue of, the employment",
        ],
        overrides=[
            edge("exception", "7", "This section does not apply",
                 "the gate switches off the whole section; the edge is aimed at the section's operative provision in this slice."),
        ],
        quote="This section does not apply if the benefit conferred by the agreement was not received in respect of, in the course of, or by virtue of, the employment.",
        def_links=["ITA-248-EMPL"],
    ),
    # =====================================================================
    # Section 8 paragraph rules (extending pilot-ita's s. 8(1) chapeau)
    # and s. 8(2), (10), (13)
    # =====================================================================
    rule(
        "ITA-8-1B", "8(1)(b)", "8", "permission", TAXPAYER_EMP,
        "In computing income from an office or employment, there may be deducted amounts paid by the taxpayer in the year as or on account of legal expenses incurred by the taxpayer to collect, or to establish a right to, an amount owed to the taxpayer that, if received by the taxpayer, would be required by this Subdivision to be included in computing the taxpayer's income.",
        quote="amounts paid by the taxpayer in the year as or on account of legal expenses incurred by the taxpayer to collect, or to establish a right to, an amount owed to the taxpayer that, if received by the taxpayer, would be required by this Subdivision to be included in computing the taxpayer’s income;",
    ),
    rule(
        "ITA-8-1C", "8(1)(c)", "8", "permission", TAXPAYER_EMP,
        "Where in the year the taxpayer is a member of the clergy or of a religious order, or a regular minister of a religious denomination, and is in charge of, or ministering to, a diocese, parish or congregation, or engaged exclusively in full-time administrative service by appointment of a religious order or religious denomination, there may be deducted the amount, not exceeding the taxpayer's remuneration for the year from the office or employment, equal to the total of (iii) the total of all amounts each of which is an amount included in computing the taxpayer's income for the year because of section 6 in respect of the taxpayer's residence, and (iv) rent and utilities paid by the taxpayer in respect of the residence, not exceeding the lesser of (A) the greater of (I) $1,000 multiplied by the number of months (to a maximum of ten) in the year during which the taxpayer is a person described in subparagraphs (i) and (ii), and (II) one-third of the taxpayer's remuneration for the year from the office or employment, and (B) the amount, if any, by which the rent paid or the fair rental value of the residence exceeds the total of all amounts deducted, in connection with the same accommodation or residence, in computing an individual's income.",
        conditions=[
            "the taxpayer's remuneration for the year from the office or employment is the cap",
            "the taxpayer must hold one of the paragraph's clergy, order or minister positions and roles in the year",
        ],
        amounts=[("monthly_amount_dollars", 1000, 1), ("max_months", 10, 1), ("remuneration_fraction", 1, 3)],
        quote="the amount, not exceeding the taxpayer’s remuneration for the year from the office or employment, equal to",
    ),
    rule(
        "ITA-8-1F", "8(1)(f)", "8", "permission", TAXPAYER_EMP,
        "Where the taxpayer was employed in the year in connection with the selling of property or negotiating of contracts for the taxpayer's employer, was required by the contract of employment to pay the taxpayer's own expenses, was ordinarily required to carry on the duties of the employment away from the employer's place of business, and was remunerated in whole or part by commissions or other similar amounts fixed by reference to the volume of sales made or contracts negotiated, there may be deducted amounts expended by the taxpayer in the year for the purpose of earning the income from the employment (including amounts expended for travelling in the course of the office or employment and the motor vehicle and aircraft amounts the paragraph allows), not exceeding the commissions or other similar amounts referred to in subpara. (iii) and received by the taxpayer in the year, to the extent the paragraph's other conditions and caps are met. Only the chapeau conditions and the deduction are encoded; the paragraph's detailed inclusions and the s. 8(4) meal rule are in the provision.",
        conditions=[
            "employed in connection with selling property or negotiating contracts for the employer",
            "required by the contract of employment to pay the taxpayer's own expenses",
            "ordinarily required to carry on the duties away from the employer's place of business",
            "remunerated in whole or part by commissions or similar amounts fixed by reference to sales volume or contracts negotiated",
            "the taxpayer was not in receipt of an allowance for travel expenses in respect of the taxation year that was, by virtue of subpara. 6(1)(b)(v), not included in computing the taxpayer's income",
        ],
        quote="where the taxpayer was employed in the year in connection with the selling of property or negotiating of contracts for the taxpayer’s employer, and",
    ),
    rule(
        "ITA-8-1H", "8(1)(h)", "8", "permission", TAXPAYER_EMP,
        "Where the taxpayer in the year was ordinarily required to carry on the duties of the office or employment away from the employer's place of business or in different places, and was required under the contract of employment to pay the travel expenses incurred in the performance of those duties, there may be deducted amounts expended by the taxpayer in the year (other than motor vehicle expenses) for travelling in the course of the office or employment, except where the taxpayer (iii) received an allowance for travel expenses that was, because of subpara. 6(1)(b)(v), (vi) or (vii), not included in computing the taxpayer's income for the year, or (iv) claims a deduction for the year under para. 8(1)(e), (f) or (g).",
        conditions=[
            "ordinarily required to carry on the duties away from the employer's place of business or in different places",
            "required under the contract of employment to pay the travel expenses",
            "motor vehicle expenses are excluded (they are para. (h.1)'s subject)",
            "the deduction is barred where the taxpayer received an allowance for travel expenses that was, because of subpara. 6(1)(b)(v), (vi) or (vii), not included in computing the taxpayer's income for the year",
            "the deduction is barred where the taxpayer claims a deduction for the year under para. 8(1)(e), (f) or (g)",
        ],
        quote="where the taxpayer, in the year, (i) was ordinarily required to carry on the duties of the office or employment away from the employer’s place of business or in different places, and (ii) was required under the contract of employment to pay the travel expenses incurred by the taxpayer in the performance of the duties of the office or employment, amounts expended by the taxpayer in the year (other than motor vehicle expenses) for travelling in the course of the office or employment,",
    ),
    rule(
        "ITA-8-1H1", "8(1)(h.1)", "8", "permission", TAXPAYER_EMP,
        "Where the taxpayer in the year was ordinarily required to carry on the duties of the office or employment away from the employer's place of business or in different places, and was required under the contract of employment to pay motor vehicle expenses incurred in the performance of those duties, there may be deducted amounts expended by the taxpayer in the year in respect of motor vehicle expenses incurred for travelling in the course of the office or employment, except where the taxpayer (iii) received an allowance for motor vehicle expenses that was, because of para. 6(1)(b), not included in computing the taxpayer's income for the year, or (iv) claims a deduction for the year under para. 8(1)(f).",
        conditions=[
            "ordinarily required to carry on the duties away from the employer's place of business or in different places",
            "required under the contract of employment to pay the motor vehicle expenses",
            "the deduction is barred where the taxpayer received an allowance for motor vehicle expenses that was, because of para. 6(1)(b), not included in computing the taxpayer's income for the year",
            "the deduction is barred where the taxpayer claims a deduction for the year under para. 8(1)(f)",
        ],
        quote="where the taxpayer, in the year, (i) was ordinarily required to carry on the duties of the office or employment away from the employer’s place of business or in different places, and (ii) was required under the contract of employment to pay motor vehicle expenses incurred in the performance of the duties of the office or employment, amounts expended by the taxpayer in the year in respect of motor vehicle expenses incurred for travelling in the course of the office or employment,",
    ),
    rule(
        "ITA-8-1I", "8(1)(i)", "8", "permission", TAXPAYER_EMP,
        "In computing income from an office or employment, there may be deducted an amount paid by the taxpayer in the year (or paid on the taxpayer's behalf in the year, if that amount is required to be included in the taxpayer's income for the year) as: (i) annual professional membership dues necessary to maintain a professional status recognized by statute; (ii) office rent, or salary to an assistant or substitute, that the taxpayer was required by the contract of employment to pay; and the other dues and expenses the paragraph's subparagraphs (iii) to (vii) list (including certain board and association dues), in each case to the extent the paragraph allows. The s. 8(5) dues limitation applies to parts of this paragraph and is not encoded.",
        conditions=[
            "the amount is paid by the taxpayer in the year, or on the taxpayer's behalf and included in the taxpayer's income",
            "each subparagraph's own requirement (statutory professional status, contract requirement, and so on) is met",
            "the deduction is allowed only to the extent that the taxpayer has not been reimbursed, and is not entitled to be reimbursed in respect thereof",
        ],
        quote="an amount paid by the taxpayer in the year, or on behalf of the taxpayer in the year if the amount paid on behalf of the taxpayer is required to be included in the taxpayer’s income for the year, as (i) annual professional membership dues the payment of which was necessary to maintain a professional status recognized by statute, (ii) office rent, or salary to an assistant or substitute, the payment of which by the officer or employee was required by the",
    ),
    rule(
        "ITA-8-1J", "8(1)(j)", "8", "permission", TAXPAYER_EMP,
        "Where a deduction may be made under para. 8(1)(f), (h) or (h.1) for a taxation year, there may also be deducted: (i) interest paid by the taxpayer in the year on borrowed money used to acquire, or on an amount payable for, a motor vehicle used, or an aircraft required for use, in the performance of the duties of the office or employment (subject to the paragraph's interest cap); and (ii) the capital cost amounts the paragraph allows for such a vehicle or aircraft, as the paragraph provides.",
        conditions=[
            "a deduction may be made under para. (f), (h) or (h.1) for the year",
            "the interest is on money borrowed to acquire, or an amount payable for, a motor vehicle or aircraft used or required for use in the duties",
        ],
        quote="where a deduction may be made under paragraph 8(1)(f), 8(1)(h) or 8(1)(h.1) in computing the taxpayer’s income from an office or employment for a taxation year, (i) any interest paid by the taxpayer in the year on borrowed money used for the purpose of acquiring, or on an amount payable for the acquisition of, property that is",
    ),
    rule(
        "ITA-8-1M", "8(1)(m)", "8", "permission", TAXPAYER_EMP,
        "In computing income from an office or employment, there may be deducted the amount in respect of contributions to registered pension plans that, by reason of s. 147.2(4), is deductible in computing the taxpayer's income for the year. Section 147.2 is in the registered plans area, not encoded in this block.",
        quote="the amount in respect of contributions to registered pension plans that, by reason of subsection 147.2(4), is deductible in computing the taxpayer’s income for the year;",
    ),
    rule(
        "ITA-8-1S", "8(1)(s)", "8", "permission", TAXPAYER_EMP,
        "If the taxpayer is employed as a tradesperson at any time in the taxation year, there may be deducted the lesser of $1,000 and the amount determined by the formula A − $1,000, where A is the lesser of (i) the total cost of eligible tools acquired by the taxpayer in the year, and (ii) the total of the taxpayer's income for the year from employment as a tradesperson (computed without reference to this paragraph) and the apprenticeship-grant excess the subparagraph describes. The formula is carried in prose: A nets two lesser-of branches the expression type can state only in part, and the $1,000 constants are recorded as amounts. “eligible tool” is defined in s. 8(6.1) and is not encoded.",
        conditions=[
            "the taxpayer is employed as a tradesperson at any time in the year",
            "the deduction is capped at $1,000",
        ],
        quote="if the taxpayer is employed as a tradesperson at any time in the taxation year, the lesser of $1,000 and the amount determined by the formula A - $1,000 where A is the lesser of (i) the total of all amounts each of which is the cost of an eligible tool acquired by the taxpayer in the year, and (ii) the total of",
        amounts=[("deduction_cap_dollars", 1000, 1), ("formula_threshold_dollars", 1000, 1)],
    ),
    rule(
        "ITA-8-1T", "8(1)(t)", "8", "permission", TAXPAYER_EMP,
        "If the taxpayer is an eligible tradesperson for the year, there may be deducted an amount equal to the lesser of $10,000 and the total of all amounts each of which is a temporary relocation deduction of the taxpayer for the year in respect of an eligible temporary relocation of the taxpayer. “eligible tradesperson”, “temporary relocation deduction” and “eligible temporary relocation” are defined and computed in s. 8(14) and following, which are not encoded; only the deduction rule is encoded here.",
        conditions=[
            "the taxpayer is an eligible tradesperson for the year (s. 8(14))",
            "the deduction is capped at $10,000",
        ],
        quote="if the taxpayer is an eligible tradesperson for the year, an amount equal to the lesser of (i) $10,000, and (ii) the total of all amounts each of which is a temporary relocation deduction of the taxpayer for the year in respect of an eligible temporary relocation of the taxpayer.",
        amounts=[("deduction_cap_dollars", 10000, 1)],
    ),
    rule(
        "ITA-8-2", "8(2)", "8", "prohibition", TAXPAYER_EMP,
        "Except as permitted by s. 8, no deductions shall be made in computing a taxpayer's income for a taxation year from an office or employment. Paragraphs of s. 8(1) not encoded in this slice or in pilot-ita: (d), (e), (g), (l.1), (l.2) and (o) to (r); they are named gaps of this block.",
        overrides=[
            edge("exception", "this section", "Except as permitted by this section,",
                 "the exception aims at s. 8 as a whole; the pilot slice encodes the s. 8(1) chapeau and this slice encodes its paragraphs, so the target text is the section's own words."),
        ],
        quote="Except as permitted by this section, no deductions shall be made in computing a taxpayer’s income for a taxation year from an office or employment.",
        def_links=["ITA-248-EMPL", "ITA-248-OFFICE"],
    ),
    rule(
        "ITA-8-10", "8(10)", "8", "prohibition", TAXPAYER_EMP,
        "An amount otherwise deductible for a taxation year under para. 8(1)(c), (f), (h) or (h.1), or subpara. 8(1)(i)(ii) or (iii), shall not be deducted unless the taxpayer's employer confirms in prescribed form that the conditions set out in the applicable provision were met in the year in respect of the taxpayer and the form is filed with the taxpayer's return of income for the year (the prescribed-form confirmation, form T2200 in practice; the form itself lives outside the Act).",
        conditions=[
            "the employer confirms in prescribed form that the conditions set out in the applicable provision were met in the year in respect of the taxpayer",
            "the form is filed with the taxpayer's return of income for the year",
        ],
        overrides=[
            edge("exception", "8(1)(c)",
                 "An amount otherwise deductible for a taxation year under paragraph (1)(c), (f), (h) or (h.1) or subparagraph (1)(i)(ii) or (iii) by a taxpayer shall not be deducted unless",
                 "the gate applies to paras. (c), (f), (h), (h.1) and parts of (i); this edge carries the first-named target, the rest are in the statement."),
        ],
        quote="An amount otherwise deductible for a taxation year under paragraph (1)(c), (f), (h) or (h.1) or subparagraph (1)(i)(ii) or (iii) by a taxpayer shall not be deducted unless the taxpayer’s employer confirms in prescribed form",
    ),
    rule(
        "ITA-8-13", "8(13)", "8", "prohibition", "an individual with employment income",
        "Notwithstanding paras. 8(1)(f) and 8(1)(i), no amount is deductible in computing an individual's income for a taxation year from an office or employment in respect of any part of a self-contained domestic establishment in which the individual resides (the “work space”) except to the extent that the work space is either the place where the individual principally performs the duties of the office or employment, or is used exclusively during the period in respect of which the amount relates for the purpose of earning income from the office or employment and is used on a regular and continuous basis for meeting customers or other persons in the ordinary course of performing those duties; and where part of a work space is deductible, the subsection's further limits apply (including the rule against creating or increasing a loss from the office or employment).",
        conditions=[
            "the expense is in respect of a work space in the home where the individual resides",
            "the work space must be the principal place of duties, or used exclusively for earning the employment income and regularly and continuously for meeting customers or others in the ordinary course",
        ],
        overrides=[
            edge("notwithstanding", "8(1)(f)", "Notwithstanding paragraphs 8(1)(f) and 8(1)(i),"),
            edge("notwithstanding", "8(1)(i)", "Notwithstanding paragraphs 8(1)(f) and 8(1)(i),",
                 "the same quoted words carry both edges; the full note is on the first edge."),
        ],
        quote="Notwithstanding paragraphs 8(1)(f) and 8(1)(i), (a) no amount is deductible in computing an individual’s income for a taxation year from an office or employment in respect of any part (in this subsection referred to as the “work space”) of a self-contained domestic establishment in which the individual resides, except to the extent that the work space is either (i) the place where the individual principally performs the duties of the office or employment, or (ii) used exclusively during the period in respect of which the amount relates for the purpose of earning income from the office or employment",
    ),
    rule(
        "ITA-9-3", "9(3)", "9", "definition", "the Act",
        "In this Act, “income from a property” does not include any capital gain from the disposition of that property, and “loss from a property” does not include any capital loss from the disposition of that property. This rule extends pilot-ita's ss. 9(1) and 9(2); the capital gains machinery it points at is in the capital gains block.",
        quote="In this Act, “income from a property” does not include any capital gain from the disposition of that property and “loss from a property” does not include any capital loss from the disposition of that property.",
    ),
    # =====================================================================
    # Section 56: other income inclusions (Subdivision D selection)
    # =====================================================================
    rule(
        "ITA-56-1", "56(1)", "56", "definition", TAXPAYER,
        "Without restricting the generality of s. 3, there shall be included in computing a taxpayer's income for a taxation year the amounts described in the paragraphs of s. 56(1). This slice encodes the core paragraphs: (a), (a.1), (b), (d), (h), (i), (n), (o), (r), (u), (v) and (x); the remaining paragraphs of s. 56(1) (including (a.2), (a.3), (c.2), (d.2), (e) to (g), (h.1), (h.2), (j) to (m), (n.1), (p), (q), (q.1), (s), (t), (w), (y), (z) and (z.1) to (z.6)) are named here as not encoded in this block; most of them route through the registered plans, seniors, and other blocks named in the pull request.",
        overrides=[
            edge("forGreaterCertainty", "3",
                 "Without restricting the generality of section 3,",
                 "s. 56(1) supplements the s. 3 computation encoded in this slice."),
        ],
        quote="Without restricting the generality of section 3, there shall be included in computing the income of a taxpayer for a taxation year,",
    ),
    rule(
        "ITA-56-1A", "56(1)(a)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year any amount received by the taxpayer in the year as, on account or in lieu of payment of, or in satisfaction of: (i) a superannuation or pension benefit, including the amounts the subparagraph lists (Old Age Security pension, supplement and spouse's or common-law partner's allowance amounts, Canada Pension Plan and provincial pension plan benefits, and the other listed pension amounts); (ii) a retiring allowance; and the further amounts the paragraph's subparagraphs (iii) to (viii) list (including certain death benefits and amounts under registered plans as those subparagraphs provide). Only the head of the paragraph and its first two branches are encoded in substance; the remaining subparagraph branches are in the provision.",
        conditions=[
            "the amount is received in the year as, on account or in lieu of payment of, or in satisfaction of, one of the paragraph's listed amounts",
        ],
        quote="any amount received by the taxpayer in the year as, on account or in lieu of payment of, or in satisfaction of, (i) a superannuation or pension benefit including, without limiting the generality of the foregoing,",
    ),
    rule(
        "ITA-56-1A1", "56(1)(a.1)", "56", "definition", TAXPAYER,
        "Where the taxpayer is an estate that arose on or as a consequence of the death of an individual, there shall be included in computing its income each benefit received under s. 71 of the Canada Pension Plan, or under a similar provision of a provincial pension plan as defined in s. 3 of that Act, after July 1997 and in the year in respect of the death of the individual.",
        quote="where the taxpayer is an estate that arose on or as a consequence of the death of an individual, each benefit received under section 71 of the Canada Pension Plan , or under a similar provision of a provincial pension plan as defined in section 3 of that Act, after July 1997 and in the year in respect of the death of the individual;",
    ),
    rule(
        "ITA-56-1B", "56(1)(b)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year the total of all amounts each of which is an amount determined by the formula A − (B + C), where A is the total of support amounts received after 1996 and before the end of the year by the taxpayer from a particular person where the taxpayer and the particular person were living separate and apart when the amount was received, B is the total of all amounts each of which is a child support amount that became receivable by the taxpayer from the particular person under an agreement or order on or after its commencement day and before the end of the year in respect of a period that began on or after its commencement day, and C is the total of all amounts each of which is a support amount received after 1996 by the taxpayer from the particular person and included in the taxpayer's income for a preceding taxation year. The mirror deduction is para. 60(b). “support amount” and “child support amount” are defined in s. 56.1(4) and are not encoded; the formula is carried in prose.",
        conditions=[
            "the support amounts were received after 1996 from a particular person while living separate and apart from that person",
            "B counts only child support amounts that became receivable on or after the commencement day in respect of a period that began on or after the commencement day",
            "C counts support amounts received after 1996 and included in the taxpayer's income for a preceding taxation year",
        ],
        quote="the total of all amounts each of which is an amount determined by the formula A - (B + C) where A is the total of all amounts each of which is a support amount received after 1996 and before the end of the year by the taxpayer from a particular person where the taxpayer and the particular person were living separate and apart at the time the amount was received,",
    ),
    rule(
        "ITA-56-1D", "56(1)(d)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year any amount received by the taxpayer in the year as an annuity payment, other than an amount otherwise required to be included in the taxpayer's income for the year, an amount in respect of an interest in an annuity contract to which s. 12.2(1) applies (or would apply if the contract had an anniversary day in the year while the taxpayer held the interest), an amount received out of or under an annuity contract issued or effected as a TFSA, or an amount described in subsection 146.5(3) that is not required by that subsection to be included in the taxpayer's income. The capital element is deductible under para. 60(a).",
        conditions=[
            "the amount is received in the year as an annuity payment",
            "the paragraph's exclusions (otherwise-included amounts, s. 12.2 contracts, TFSA annuities, and s. 146.5(3) amounts not required to be included) do not apply",
        ],
        quote="any amount received by the taxpayer in the year as an annuity payment other than an amount (i) otherwise required to be included in computing the taxpayer’s income for the year, (ii) with respect to an interest in an annuity contract to which subsection 12.2(1) applies (or would apply if the contract had an anniversary day in the year at a time when the taxpayer held the interest), (iii) received out of or under an annuity contract issued or effected as a TFSA, or",
    ),
    rule(
        "ITA-56-1H", "56(1)(h)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year amounts required by s. 146 in respect of a registered retirement savings plan or a registered retirement income fund to be included in computing the taxpayer's income for the year. Section 146 is in the registered plans block, not encoded here.",
        quote="amounts required by section 146 in respect of a registered retirement savings plan or a registered retirement income fund to be included in computing the taxpayer’s income for the year;",
    ),
    rule(
        "ITA-56-1I", "56(1)(i)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year amounts received by the taxpayer in the year under a deferred profit sharing plan as provided by s. 147. Section 147 is in the registered plans area, not encoded here.",
        quote="amounts received by the taxpayer in the year under a deferred profit sharing plan as provided by section 147;",
    ),
    rule(
        "ITA-56-1N", "56(1)(n)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year the amount, if any, by which the total of amounts (other than amounts described in para. 56(1)(q), amounts received in the course of business, and amounts received in respect of, in the course of or by virtue of an office or employment) received by the taxpayer in the year as or on account of a scholarship, fellowship or bursary, or a prize for achievement in a field of endeavour ordinarily carried on by the taxpayer, other than a prescribed prize, exceeds the taxpayer's scholarship exemption for the year computed under s. 56(3). The scholarship exemption computation in s. 56(3) and its limits in s. 56(3.1) are not encoded; they are named here as a gap inside this section.",
        conditions=[
            "the amounts are received in the year as or on account of a scholarship, fellowship, bursary or qualifying prize",
            "amounts described in para. (q), received in the course of business, or received in respect of an office or employment are excluded from the total",
            "the amount is not a prescribed prize",
            "the inclusion is the excess over the s. 56(3) scholarship exemption",
        ],
        quote="exceeds (ii) the taxpayer’s scholarship exemption for the year computed under subsection (3);",
    ),
    rule(
        "ITA-56-1O", "56(1)(o)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year the amount, if any, by which any grant received by the taxpayer in the year to enable the taxpayer to carry on research or any similar work exceeds the total of expenses incurred by the taxpayer in the year for the purpose of carrying on the work, other than the expenses the paragraph excludes (personal or living expenses except travel expenses including meals and lodging while away from home in the course of the work, and the other excluded expenses the paragraph lists).",
        conditions=[
            "the grant is received in the year to enable the taxpayer to carry on research or similar work",
            "the inclusion is the excess of the grant over the year's expenses for the work, excluding the paragraph's excepted expenses",
        ],
        quote="the amount, if any, by which any grant received by the taxpayer in the year to enable the taxpayer to carry on research or any similar work exceeds the total of expenses incurred by the taxpayer in the year for the purpose of carrying on the work, other than",
    ),
    rule(
        "ITA-56-1R", "56(1)(r)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year amounts received in the year by the taxpayer as the financial assistance and program amounts the paragraph lists, including earnings supplements under a project sponsored by a government or government agency in Canada to encourage individuals to obtain or keep employment, financial assistance under a program established by the Canada Employment Insurance Commission under Part II of the Employment Insurance Act, and financial assistance under the other government programs the paragraph's subparagraphs describe. Only the head of the paragraph is encoded; the full program list is in the provision.",
        quote="amounts received in the year by the taxpayer as (i) earnings supplements provided under a project sponsored by a government or government agency in Canada to encourage individuals to obtain or keep employment, (ii) financial assistance under a program established by the Canada Employment Insurance Commission under Part II of the Employment Insurance Act ,",
    ),
    rule(
        "ITA-56-1U", "56(1)(u)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year a social assistance payment made on the basis of a means, needs or income test and received in the year by the taxpayer (or, in the married or common-law case the subparagraph describes, by the taxpayer's spouse or common-law partner), as the paragraph provides. The paragraph's spouse-attribution branches are carried here in summary.",
        conditions=[
            "the payment is a social assistance payment made on the basis of a means, needs or income test",
            "the payment is received in the year by the taxpayer or, in the case subpara. (ii) describes, by the taxpayer's spouse or common-law partner",
            "the paragraph does not apply except to the extent that the payment is otherwise required to be included in computing the income for a taxation year of the taxpayer or the taxpayer's spouse or common-law partner",
            "the subpara. (ii) branch applies only if the spouse's or common-law partner's income for the year is less than the taxpayer's income for the year",
        ],
        quote="a social assistance payment made on the basis of a means, needs or income test and received in the year by",
    ),
    rule(
        "ITA-56-1V", "56(1)(v)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year compensation received under an employees' or workers' compensation law of Canada or a province in respect of an injury, a disability or death.",
        quote="compensation received under an employees’ or workers’ compensation law of Canada or a province in respect of an injury, a disability or death;",
    ),
    rule(
        "ITA-56-1X", "56(1)(x)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year any amount, including a return of contributions, received in the year by the taxpayer or another person, other than an amount required to be included in that other person's income for a taxation year under para. 12(1)(n.3), out of or under a retirement compensation arrangement that can reasonably be considered to have been received in respect of an office or employment of the taxpayer.",
        conditions=[
            "the amount is received out of or under a retirement compensation arrangement in respect of the taxpayer's office or employment",
            "amounts required to be included in another person's income under para. 12(1)(n.3) are excluded",
        ],
        quote="any amount, including a return of contributions, received in the year by the taxpayer or another person, other than an amount required to be included in that other person’s income for a taxation year under paragraph 12(1)(n.3), out of or under a retirement compensation arrangement that can reasonably be considered to have been received in respect of an office or employment of the taxpayer;",
    ),
    rule(
        "ITA-56-2", "56(2)", "56", "definition", "the Act",
        "A payment or transfer of property made pursuant to the direction of, or with the concurrence of, a taxpayer to another person for the benefit of the taxpayer, or as a benefit that the taxpayer desired to have conferred on the other person, shall be included in computing the taxpayer's income for a taxation year to the extent it would have been included if the payment or transfer had been made to the taxpayer, The subsection's one stated exclusion is a payment or transfer made by an assignment of any portion of a retirement pension under section 65.1 of the Canada Pension Plan or a comparable provision of a provincial pension plan as defined in section 3 of that Act.",
        quote="A payment or transfer of property made pursuant to the direction of, or with the concurrence of, a taxpayer to another person for the benefit of the taxpayer or as a benefit that the taxpayer desired to have conferred on the other person",
    ),
    rule(
        "ITA-56-4", "56(4)", "56", "definition", "the Act",
        "Where a taxpayer has, at any time before the end of a taxation year, transferred or assigned to a person with whom the taxpayer was not dealing at arm's length the right to an amount (other than any portion of a retirement pension assigned by the taxpayer under s. 65.1 of the Canada Pension Plan or a comparable provision of a provincial pension plan as defined in s. 3 of that Act), the part of the amount that relates to the period in the year throughout which the taxpayer is resident in Canada shall be included in computing the taxpayer's income for the year, unless the income is from property and the taxpayer has also transferred or assigned the property.",
        conditions=[
            "the right to the amount is transferred or assigned before the end of the year to a person not dealing at arm's length with the taxpayer",
            "the retirement pension portions assigned under the Canada Pension Plan s. 65.1 (or a comparable provincial provision) are excluded",
            "only the part of the amount that relates to the period in the year throughout which the taxpayer is resident in Canada is included",
            "the inclusion does not apply where the income is from property and the taxpayer has also transferred or assigned the property",
        ],
        quote="Where a taxpayer has, at any time before the end of a taxation year, transferred or assigned to a person with whom the taxpayer was not dealing at arm’s length the right to an amount (other than any portion of a retirement pension assigned by the taxpayer under section 65.1 of the Canada Pension Plan or a comparable provision of a provincial pension plan as defined in section 3 of that Act)",
    ),
    rule(
        "ITA-56-6", "56(6)", "56", "definition", TAXPAYER,
        "There shall be included in computing a taxpayer's income for a taxation year the total of all amounts each of which is a benefit paid under s. 4 of the Universal Child Care Benefit Act that is received in the taxation year by the taxpayer, or by the taxpayer's cohabiting spouse or common-law partner (within the meaning assigned by s. 122.6) in the attribution case the paragraph describes. The s. 56(6.1) designation, which lets a taxpayer without a cohabiting spouse or common-law partner designate the total to a dependant, is not encoded. The Universal Child Care Benefit Act is repealed for current benefits; the inclusion stands in the consolidated Act for amounts still received under it.",
        conditions=[
            "the benefit is paid under s. 4 of the Universal Child Care Benefit Act and received in the year",
            "branch (a)(ii): the taxpayer's cohabiting spouse or common-law partner received the amount and that person's income for the year is equal to or greater than the taxpayer's income for the year",
            "branch (b): the taxpayer's cohabiting spouse or common-law partner at the end of the taxation year received the amount and that person's income for the taxation year is greater than the taxpayer's income for the taxation year",
        ],
        quote="There shall be included in computing the income of a taxpayer for a taxation year the total of all amounts each of which is a benefit paid under section 4 of the Universal Child Care Benefit Act that is received in the taxation year by",
    ),
    # =====================================================================
    # Section 60: Subdivision E deductions encoded in this block
    # =====================================================================
    rule(
        "ITA-60", "60", "60", "permission", TAXPAYER,
        "In computing a taxpayer's income for a taxation year, there may be deducted such of the amounts described in the paragraphs of s. 60 as are applicable. This slice encodes paras. (a), (b), (i), (j), (l), (n), (o), (v.1) and (w); the remaining paragraphs of s. 60 (including (c), (c.2), (d) to (g), (j.01) to (j.04), (j.1), (j.2), (m) to (m.1), (n.1), (n.2), (o.1), (p), (q), (s), (t), (u), (v) to (v.3), (x), (y), (z) and (z.1)) are named here as not encoded in this block; several of them belong to the seniors, registered plans, and credits blocks.",
        quote="There may be deducted in computing a taxpayer’s income for a taxation year such of the following amounts as are applicable",
    ),
    rule(
        "ITA-60-A", "60(a)", "60", "permission", TAXPAYER,
        "There may be deducted the capital element of each annuity payment included by virtue of para. 56(1)(d) in computing the taxpayer's income for the year: for an annuity paid under a contract, the part of the payment determined in the prescribed manner (the capital element computation lives in the Regulations); for an annuity paid under a will or trust, such part of the payment as can be established by the recipient not to have been paid out of the income of the estate or trust.",
        conditions=[
            "the annuity payment was included under para. 56(1)(d)",
            "only the capital element is deductible; for contract annuities it is determined in prescribed manner",
        ],
        quote="the capital element of each annuity payment included by virtue of paragraph 56(1)(d) in computing the taxpayer’s income for the year, that is to say,",
    ),
    rule(
        "ITA-60-B", "60(b)", "60", "permission", TAXPAYER,
        "There may be deducted the total of all amounts each of which is an amount determined by the formula A − (B + C), where A is the total of support amounts paid after 1996 and before the end of the year by the taxpayer to a particular person, where the taxpayer and the particular person were living separate and apart at the time the amount was paid, B is the total of child support amounts that became payable by the taxpayer to the particular person under an agreement or order on or after its commencement day and before the end of the year in respect of a period that began on or after its commencement day, and C is the total of support amounts paid by the taxpayer to the particular person after 1996 and deductible in computing the taxpayer's income for a preceding taxation year. The mirror inclusion is para. 56(1)(b); “support amount” and “child support amount” are defined in s. 56.1(4) and are not encoded; the formula is carried in prose.",
        conditions=[
            "the support amounts were paid after 1996 while the taxpayer and the particular person were living separate and apart",
            "child support amounts are netted out through B only where they became payable under an agreement or order on or after its commencement day, for a period that began on or after that day",
        ],
        quote="the total of all amounts each of which is an amount determined by the formula A - (B + C) where A is the total of all amounts each of which is a support amount paid after 1996 and before the end of the year by the taxpayer to a particular person, where the taxpayer and the particular person were living separate and apart at the time the amount was paid,",
    ),
    rule(
        "ITA-60-I", "60(i)", "60", "permission", TAXPAYER,
        "There may be deducted any amount that is deductible under s. 146, 146.3 or 146.6, or s. 147.3(13.1) or 147.5(19), in computing the income of the taxpayer for the year. This is the conduit through which the RRSP premium deduction under s. 146(5) and (5.1) enters Subdivision E; s. 146 itself, including the RRSP deduction limit, is in the registered plans block and is not encoded here.",
        quote="any amount that is deductible under section 146, 146.3 or 146.6 or subsection 147.3(13.1) or 147.5(19) in computing the income of the taxpayer for the year;",
    ),
    rule(
        "ITA-60-J", "60(j)", "60", "permission", TAXPAYER,
        "There may be deducted an amount in respect of (i) a superannuation or pension benefit (other than any amount in respect of the benefit that is deducted in computing the taxpayer's taxable income for a taxation year because of subpara. 110(1)(f)(i) or a benefit that is part of a series of periodic payments) payable out of or under a pension plan that is not a registered pension plan, attributable to services rendered by the taxpayer or a spouse or common-law partner or former spouse or common-law partner of the taxpayer in a period throughout which that person was not resident in Canada, and included in computing the taxpayer's income for the year because of subpara. 56(1)(a)(i), (ii) an eligible amount in respect of the taxpayer for the year under section 60.01, subsection 104(27) or 104(27.1) or paragraph 147(10.2)(d), to the extent of the part of the amount that is designated by the taxpayer in the taxpayer's return of income under this Part for the year and does not exceed the amounts paid by the taxpayer in the year or within 60 days after the end of the year as a contribution to a registered pension plan, as a premium under a registered retirement savings plan, or to or under a registered retirement income fund, as the paragraph provides. Retiring allowances are para. 60(j.1), a different paragraph, not encoded in this block.",
        conditions=[
            "the amount is one of the listed receipts (a branch (i) pension benefit, or a branch (ii) eligible amount under s. 60.01, s. 104(27) or (27.1) or para. 147(10.2)(d))",
            "for branch (i), the plan is not a registered pension plan, the services were rendered in a period throughout which the person was not resident in Canada, and the benefit was included in income because of subpara. 56(1)(a)(i)",
            "the deducted part is designated by the taxpayer in the taxpayer's return of income for the year",
            "the deducted part does not exceed the amounts paid by the taxpayer in the year or within 60 days after the end of the year as an RPP contribution, an RRSP premium, or to or under an RRIF",
        ],
        amounts=[("transfer_window_days_after_year_end", 60, 1)],
        quote="such part of the total of all amounts each of which is (i) a superannuation or pension benefit (other than any amount in respect of the benefit that is deducted in computing the taxable income of the taxpayer for a taxation year because of subparagraph 110(1)(f)(i)",
    ),
    rule(
        "ITA-60-L", "60(l)", "60", "permission", TAXPAYER,
        "There may be deducted the total of all amounts each of which is an amount paid by or on behalf of the taxpayer in the year, or within 60 days after the end of the year (or a longer period acceptable to the Minister), as a premium under a registered retirement savings plan under which the taxpayer is the annuitant (subpara. (i)), or as one of the other amounts the paragraph's subparagraphs list, to the extent they allow (including the refund-of-premiums conditions the paragraph states). The deduction limit itself is in s. 146 and is not encoded here.",
        conditions=[
            "the amount is paid in the year or within 60 days after the end of the year (or a longer Minister-accepted period)",
            "the payment is a premium under an RRSP under which the taxpayer is the annuitant, or is for one of the paragraph's other listed acquisitions",
        ],
        quote="the total of all amounts each of which is an amount paid by or on behalf of the taxpayer in the year or within 60 days after the end of the year (or within such longer period after the end of the year as is acceptable to the Minister) (i) as a premium under",
        amounts=[("payment_window_days_after_year_end", 60, 1)],
    ),
    rule(
        "ITA-60-N", "60(n)", "60", "permission", TAXPAYER,
        "There may be deducted any amount paid by the taxpayer in the year as a repayment (otherwise than because of Part VII of the Employment Insurance Act or s. 8 of the Canada Recovery Benefits Act) of any of the amounts the paragraph lists (pension and benefit amounts described in its subparagraphs), to the extent that the amount was included in computing the taxpayer's income, and not deducted in computing the taxpayer's taxable income, for the year or for a preceding taxation year.",
        conditions=[
            "the amount is paid in the year as a repayment of one of the paragraph's listed amounts",
            "the amount was included in computing the taxpayer's income, and not deducted in computing the taxpayer's taxable income, for the year or for a preceding taxation year",
            "repayments because of Part VII of the Employment Insurance Act or s. 8 of the Canada Recovery Benefits Act are excluded",
        ],
        quote="any amount paid by the taxpayer in the year as a repayment (otherwise than because of Part VII of the Employment Insurance Act or section 8 of the Canada Recovery Benefits Act ) of any of the following amounts to the extent that the amount was included in computing the taxpayer’s income, and not deducted in computing",
    ),
    rule(
        "ITA-60-O", "60(o)", "60", "permission", TAXPAYER,
        "There may be deducted amounts paid by the taxpayer in the year in respect of fees or expenses incurred in preparing, instituting or prosecuting an objection to, or an appeal in relation to, an assessment of tax, interest or penalties under this Act or a similar provincial Act, an assessment under the Canada Pension Plan or the Employment Insurance Act, or the other assessments and decisions the paragraph lists, to the extent the paragraph allows.",
        quote="amounts paid by the taxpayer in the year in respect of fees or expenses incurred in preparing, instituting or prosecuting an objection to, or an appeal in relation to, (i) an assessment of tax, interest or penalties under this Act or an Act of a province that imposes a tax similar to",
    ),
    rule(
        "ITA-60-V1", "60(v.1)", "60", "permission", TAXPAYER,
        "There may be deducted any benefit repayment payable by the taxpayer under Part VII of the Employment Insurance Act on or before April 30 of the following year, to the extent the amount was not deductible in computing the taxpayer's income for any preceding taxation year.",
        conditions=[
            "the repayment is payable under Part VII of the Employment Insurance Act on or before April 30 of the following year",
            "the amount was not deductible for any preceding taxation year",
        ],
        quote="any benefit repayment payable by the taxpayer under Part VII of the Employment Insurance Act on or before April 30 of the following year, to the extent that the amount was not deductible in computing the taxpayer’s income for any preceding taxation year;",
    ),
    rule(
        "ITA-60-W", "60(w)", "60", "permission", TAXPAYER,
        "There may be deducted the amount of the taxpayer's tax payable under Part I.2 for the year (the old age security clawback tax).",
        quote="the amount of the taxpayer’s tax payable under Part I.2 for the year;",
    ),
    # =====================================================================
    # Sections 62 and 63: moving expenses and child care expenses
    # =====================================================================
    rule(
        "ITA-62-1", "62(1)", "62", "permission", TAXPAYER,
        "There may be deducted in computing a taxpayer's income for a taxation year amounts paid by the taxpayer as or on account of moving expenses incurred in respect of an eligible relocation, to the extent that (a) they were not paid on the taxpayer's behalf in respect of, in the course of or because of, the taxpayer's office or employment; (b) they were not deductible because of this section in computing the taxpayer's income for the preceding taxation year; (c) the total does not exceed, for a para. (a)(i) eligible relocation, the total of amounts included in computing the taxpayer's income for the year from employment or business at the new work location (or because of subpara. 56(1)(r)(v) in respect of that employment), and, for a para. (a)(ii) student relocation, the total of amounts included in income for the year because of paras. 56(1)(n) and (o); and (d) all reimbursements and allowances received by the taxpayer in respect of those expenses are included in computing the taxpayer's income. The typed formula states the para. (c)(i) branch cap: the lesser of the amounts paid and the new-work-location income (variables paid and newWorkIncome); the student branch cap is the same shape against paras. 56(1)(n) and (o) amounts and is carried in the conditions.",
        conditions=[
            "(a) the amounts were not paid on the taxpayer's behalf in respect of, in the course of or because of, the taxpayer's office or employment",
            "(b) the amounts were not deductible under this section for the preceding taxation year",
            "(c)(i) cap: the total does not exceed the taxpayer's income for the year from employment or business at the new work location (plus subpara. 56(1)(r)(v) amounts for that employment)",
            "(c)(ii) for a student relocation, the cap is the total of amounts included in income for the year because of paras. 56(1)(n) and (o)",
            "(d) all reimbursements and allowances received in respect of the expenses are included in computing the taxpayer's income",
        ],
        quote="There may be deducted in computing a taxpayer’s income for a taxation year amounts paid by the taxpayer as or on account of moving expenses incurred in respect of an eligible relocation, to the extent that",
        formula=lesser(var("paid"), var("newWorkIncome")),
        def_links=["ITA-248-ER", "ITA-62-3-ME"],
    ),
    rule(
        "ITA-62-2", "62(2)", "62", "permission", TAXPAYER,
        "There may be deducted in computing a taxpayer's income for a taxation year the amount, if any, that the taxpayer would be entitled to deduct under s. 62(1) if the definition eligible relocation in s. 248(1) were read without reference to subpara. (a)(i) of that definition and if the word “both” in para. (c) of that definition were read as “either or both” (the student moving expense rule).",
        quote="There may be deducted in computing a taxpayer’s income for a taxation year the amount, if any, that the taxpayer would be entitled to deduct under subsection (1) if the definition eligible relocation in subsection 248(1) were read without reference to subparagraph (a)(i) of that definition and if the word “both” in paragraph (c) of that definition were read as “either or both”.",
        def_links=["ITA-248-ER", "ITA-62-3-ME"],
    ),
    rule(
        "ITA-63-1", "63(1)", "63", "permission", TAXPAYER,
        "Subject to s. 63(2), where a prescribed form containing prescribed information is filed with a taxpayer's return of income under this Part for a taxation year (other than a return filed under s. 70(2) or 104(23), para. 128(2)(e) or s. 150(4)), there may be deducted in computing the taxpayer's income for the year such amount as the taxpayer claims, not exceeding the total of amounts paid as or on account of child care expenses incurred for services rendered in the year in respect of an eligible child of the taxpayer, by the taxpayer (in the s. 63(2) case the paragraph specifies) or by the taxpayer or a supporting person (in any other case), to the extent that the amount is not included in computing another individual's deduction under this subsection and is not an amount in respect of which any taxpayer is or was entitled to a reimbursement or other assistance (other than an amount included in a taxpayer's income and not deductible in computing taxable income), and the payment of which is proven by filing with the Minister one or more receipts each of which was issued by the payee and contains, where the payee is an individual, that individual's Social Insurance Number; and not exceeding the amount, if any, by which the lesser of 2/3 of the taxpayer's earned income for the year and the total of the annual child care expense amounts for the taxpayer's eligible children exceeds the total of amounts deducted under this section, in respect of the taxpayer's eligible children for the year, by an individual (other than the taxpayer) to whom s. 63(2) applies for the year. The typed formula states the whole cap structure: lesser(paid, excess(lesser(2/3 × earned, annual), other)), with variables paid, earned, annual and other.",
        conditions=[
            "a prescribed form containing prescribed information is filed with the taxpayer's return of income for the year (not a s. 70(2), 104(23), 128(2)(e) or 150(4) return)",
            "the expenses are child care expenses incurred for services rendered in the year in respect of an eligible child of the taxpayer",
            "the amount is not included in computing the amount deductible under this subsection by another individual",
            "no taxpayer is or was entitled to a reimbursement or other assistance in respect of the amount (other than an amount included in income and not deductible in computing taxable income)",
            "the payment of which is proven by filing with the Minister one or more receipts each of which was issued by the payee and contains, where the payee is an individual, that individual's Social Insurance Number",
            "cap: the excess of the lesser of 2/3 of earned income and the total annual child care expense amounts over amounts deducted under this section by another individual to whom s. 63(2) applies",
        ],
        overrides=[
            edge("subjectTo", "63(2)", "Subject to subsection 63(2),"),
        ],
        quote="Subject to subsection 63(2), where a prescribed form containing prescribed information is filed with a taxpayer’s return of income (other than a return filed under subsection 70(2) or 104(23), paragraph 128(2)(e) or subsection 150(4)) under this Part for a taxation year, there may be deducted in computing the taxpayer’s income for the year such amount as the taxpayer claims not exceeding the total of all amounts each of which is an amount paid, as or on account of child care expenses incurred for services rendered in the year in respect of an eligible child of the taxpayer,",
        formula=lesser(var("paid"), excess(lesser(rate("2/3", var("earned")), var("annual")), var("other"))),
        def_links=["ITA-63-3-CCE", "ITA-63-3-ELIG", "ITA-63-3-EARN", "ITA-63-3-ACCEA", "ITA-63-3-SUPP"],
    ),
    rule(
        "ITA-63-2", "63(2)", "63", "definition", TAXPAYER,
        "Where the income for a taxation year of a taxpayer who has an eligible child for the year exceeds the income for that year of a supporting person of that child (both incomes computed without reference to this section and paras. 60(v.1) and 60(w)), the amount that may be deducted by the taxpayer under s. 63(1) for the year as or on account of child care expenses shall not exceed the lesser of (a) the amount that would, but for this subsection, be deductible by the taxpayer for the year under s. 63(1), and (b) the amount determined by the formula A × C, where A is the total of the periodic child care expense amounts in respect of the taxpayer's eligible children for the year, and C is the total of the weeks and months the paragraph counts (weeks in which the supporting person was a qualifying student, was incapable of caring for children because of mental or physical infirmity and confinement throughout a period of not less than 2 weeks in the year to bed, to a wheelchair or as a patient in a hospital, an asylum or other similar institution, or was in the year, and is likely to be for a long, continuous and indefinite period, incapable of caring for children because of mental or physical infirmity, was confined to a prison or similar institution for at least 2 weeks, or was living separate and apart for at least 90 days after a marriage or common-law partnership breakdown, plus the student months the paragraph adds). The A × C formula is carried in prose: C is a count of weeks and months under four different conditions, not a single amount variable. Subsections 63(2.1) (equal incomes joint election) and 63(3.1) (COVID-19 reading rules for 2020 and 2021) are not encoded; they are named gaps of this block.",
        conditions=[
            "the taxpayer's income for the year exceeds the supporting person's income for the year, both computed without reference to this section and paras. 60(v.1) and 60(w)",
            "the cap is the lesser of the s. 63(1) amount and the A × C amount",
            "C counts the paragraph's weeks (student weeks; infirmity weeks under branch (B)(I) confinement of at least 2 weeks or branch (B)(II) long, continuous and indefinite incapacity; prison confinement of at least 2 weeks; separation of at least 90 days) and its student months, the student months excluding any month that includes all or part of a week counted in the weeks",
        ],
        quote="the amount that may be deducted by the taxpayer under subsection 63(1) for the year as or on account of child care expenses shall not exceed the lesser of (a) the amount that would, but for this subsection, be deductible by the taxpayer for the year under subsection 63(1), and (b) the amount determined by the formula A × C where A is the total of all amounts each of which is the periodic child care expense amount in respect of an eligible child of the taxpayer for the year, and",
        def_links=["ITA-63-3-ELIG", "ITA-63-3-SUPP", "ITA-63-3-PCCEA"],
    ),
    rule(
        "ITA-63-2.2", "63(2.2)", "63", "permission", TAXPAYER,
        "There may be deducted in computing a taxpayer's income for a taxation year such part of the amount determined under s. 63(2.3) as the taxpayer claims, where (a) the taxpayer is at any time in the year a student in attendance at a designated educational institution or a secondary school, enrolled in a program of at least 3 consecutive weeks' duration that provides that each student spend at least 10 hours per week, or 12 hours per month, on courses or work in the program; (b) there is no supporting person of an eligible child of the taxpayer for the year, or the taxpayer's income for the year exceeds the supporting person's income (computed without reference to this section and paras. 60(v.1) and 60(w)); and (c) a prescribed form containing prescribed information is filed with the taxpayer's return of income for the year (not a s. 70(2), 104(23), 128(2)(e) or 150(4) return). The s. 63(2.3) amount (the least of the five amounts it lists) is not encoded; it is named here as a gap inside this section.",
        conditions=[
            "the taxpayer is a student in a qualifying program (at least 3 consecutive weeks; at least 10 hours per week or 12 hours per month)",
            "there is no supporting person, or the taxpayer's income exceeds the supporting person's income, computed without reference to this section and paras. 60(v.1) and 60(w)",
            "a prescribed form containing prescribed information is filed with the return",
        ],
        quote="There may be deducted in computing a taxpayer’s income for a taxation year such part of the amount determined under subsection 63(2.3) as the taxpayer claims, where",
        amounts=[("program_min_weeks", 3, 1), ("program_hours_per_week", 10, 1), ("program_hours_per_month", 12, 1)],
        def_links=["ITA-63-3-ELIG", "ITA-63-3-SUPP"],
    ),
    rule(
        "ITA-63-4", "63(4)", "63", "definition", "a person residing in Canada near the Canada-United States boundary",
        "Where in a taxation year a person resides in Canada near the boundary between Canada and the United States and, while so resident, incurs expenses for child care services that would be child care expenses if the definition in s. 248(1) were read without the words “in Canada” and with “person” for “resident of Canada” in its para. (b), those expenses (other than expenses for a child's attendance at a boarding school or camp outside Canada) are deemed to be child care expenses for the purpose of this section if the services are provided at a place closer to the person's principal place of residence by a reasonably accessible route than any place in Canada where such services are available; and for those expenses s. 63(1) is read without the Social Insurance Number receipt words. The s. 248(1) definition of “child care expense” on which this subsection operates is not encoded in this block; it is a named gap, distinct from the s. 63(3) definition encoded in this slice.",
        conditions=[
            "the person resides in Canada near the Canada-United States boundary",
            "the services are provided at a place closer to the person's principal residence by a reasonably accessible route than any place in Canada where they are available",
            "expenses for boarding school or camp outside Canada are excluded",
        ],
        overrides=[
            edge("deeming", "child care expenses",
                 "shall be deemed to be child care expenses for the purpose of this section",
                 "the deeming target is the defined term, a subject matter, not a provision."),
        ],
        quote="those expenses (other than expenses paid for a child’s attendance at a boarding school or camp outside Canada) shall be deemed to be child care expenses for the purpose of this section if the child care services are provided at a place that is closer to the person’s principal place of residence by a reasonably accessible route, having regard to the circumstances, than any place in Canada where such child care services are available",
        def_links=["ITA-63-3-CCE"],
    ),
]

COMBOS = [
    ("ITA-56-1", "3", "forGreaterCertainty"),
    ("ITA-8-13", "8(1)(f)", "notwithstanding"),
    ("ITA-8-13", "8(1)(i)", "notwithstanding"),
    ("ITA-63-1", "63(2)", "subjectTo"),
    ("ITA-7-1", "7(1.1)", "subjectTo"),
    ("ITA-6-1E1", "6(1)(f)", "exception"),
    ("ITA-6-1L", "6(1)(k)", "exception"),
    ("ITA-8-10", "8(1)(c)", "exception"),
]

EVALUATOR = r'''
/-- Whole dollars as an amount, for golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- Child care deduction cap under s. 63(1):
    lesser(paid, excess(lesser(2/3 * earned, annual), other)). -/
def childCare (paid earned annual other : Amount) : Amount :=
  evalExpr [("paid", paid), ("earned", earned), ("annual", annual), ("other", other)]
    (ruleFormula rule_ITA_63_1)

/-- Moving expense deduction cap under s. 62(1)(c)(i):
    lesser(paid, newWorkIncome). -/
def moving (paid newWorkIncome : Amount) : Amount :=
  evalExpr [("paid", paid), ("newWorkIncome", newWorkIncome)]
    (ruleFormula rule_ITA_62_1)
'''

# Hand-worked fact patterns computed from the statutory text before drafting
# (see the run record's golden-cases file, FP1 to FP4).
GOLDEN = [
    ("golden_fp1_child_care_annual_cap_binds",
     "amountEq (childCare (d 9000) (d 30000) (d 8000) (d 0)) (d 8000) = true"),
    ("golden_fp2_child_care_two_thirds_cap_binds",
     "amountEq (childCare (d 5000) (d 6000) (d 8000) (d 0)) (d 4000) = true"),
    ("golden_fp3_moving_income_cap_binds",
     "amountEq (moving (d 3000) (d 2000)) (d 2000) = true"),
    ("golden_fp4_moving_expenses_bind",
     "amountEq (moving (d 1500) (d 50000)) (d 1500) = true"),
]

INTERACTIONS = [
    ("combo_child_care_never_exceeds_paid",
     "amountLe (childCare (d 9000) (d 30000) (d 8000) (d 0)) (d 9000) = true"),
    ("combo_moving_never_exceeds_new_work_income",
     "amountLe (moving (d 3000) (d 2000)) (d 2000) = true"),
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
        "-- Income Tax Act (I-3.3): rules block ita-income-basics, Income basics and common deductions",
        "-- (Division B core: ss. 3, 5-9 in part, 56 in part, 60 in part, 62, 63, closed over ss. 7(7), 62(3), 63(3), 248(1)).",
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
