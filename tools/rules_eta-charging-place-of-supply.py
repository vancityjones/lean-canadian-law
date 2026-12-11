#!/usr/bin/env python3
"""Rules layer: Excise Tax Act (E-15), block eta-charging-place-of-supply:
GST/HST charging and place of supply — Part IX Division II charging,
timing, elections, and exemptions (ss. 165-168), collection (s. 221),
place of supply in/outside Canada (ss. 142-143), place of supply in a
province (s. 144.1, Schedule VIII, and Schedule IX Parts I-IX), closed
over the live s. 123(1) definitions they use.

First rules block in the Excise Tax Act (E-15), unblocking
eta-input-tax-credits.

Run: python3 tools/rules_eta-charging-place-of-supply.py
Then: lake build CaLaw (the slice is imported by CaLaw.lean)
"""

import html
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "src-data", "cache.json")
XML_DIR = os.path.join(ROOT, "src-data", "laws-lois-xml", "eng", "acts")
CHAPTER = "E-15"
BLOCK = "eta-charging-place-of-supply"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "EtaChargingPlaceOfSupply.lean")
NAMESPACE = "CaLaw.Rules.EtaChargingPlaceOfSupply"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

VARS = {
    "consideration",
    "facilityAndOtherConsideration",
    "foodConsideration",
    "itcEntitled",
    "otherNetTaxDeductions",
    "otherRecoveries",
    "pctRecipient",
    "pctSupplier",
    "provRate",
    "taxPaid",
    "totalConsideration",
    "totalRate",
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
    # Part A: Core s. 123(1)-(4) definition & scope closure (62 rules) + Sch. VIII
    # =====================================================================
    rule(
        "ETA-123-AMOUNT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “amount” means money, property, or a service, expressed in terms of the amount of money or the value in terms of money of the property or service.",
        quote="amount means money, property or a service, expressed in terms of the amount of money or the value in terms of money of the property or service;",
        def_links=["ETA-123-PROPERTY", "ETA-123-SERVICE"],
    ),
    rule(
        "ETA-123-BANK", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “bank” means a bank or an authorized foreign bank within the meaning of section 2 of the Bank Act (outside this block).",
        quote="bank means a bank or an authorized foreign bank within the meaning of section 2 of the Bank Act ;",
    ),
    rule(
        "ETA-123-BUSINESS", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “business” includes a profession, calling, trade, manufacture, or undertaking of any kind whatever (whether or not engaged in for profit), and any regular or continuous activity involving the supply of property by way of lease, licence, or similar arrangement, but excludes an office or employment (the s. 123(1) definition of 'office' is outside this block).",
        conditions=["excludes an office or employment"],
        quote="business includes a profession, calling, trade, manufacture or undertaking of any kind whatever, whether the activity or undertaking is engaged in for profit, and any activity engaged in on a regular or continuous basis that involves the supply of property by way of lease, licence or similar arrangement, but does not include an office or employment;",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-123-CAPITAL-PROPERTY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “capital property” of a person means property that is (or would be if the person were an Income Tax Act taxpayer) capital property under the Income Tax Act, other than property in Class 12, 14, 14.1, or 44 of Schedule II to the Income Tax Regulations. External ITA and Regulations classes are outside this block.",
        conditions=["excludes Schedule II Class 12, 14, 14.1, and 44 property under the Income Tax Regulations"],
        quote="capital property , in respect of a person, means property that is, or would be if the person were a taxpayer under the Income Tax Act , capital property of the person within the meaning of that Act, other than property described in Class 12, 14, 14.1 or 44 of Schedule II to the Income Tax Regulations ;",
        def_links=["ETA-123-PERSON", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-123-CARRIER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “carrier” means a person who supplies a freight transportation service within the meaning of subsection 1(1) of Part VII of Schedule VI. Schedule VI is outside this block.",
        quote="carrier means a person who supplies a freight transportation service within the meaning assigned by subsection 1(1) of Part VII of Schedule VI;",
        def_links=["ETA-123-PERSON", "ETA-123-SUPPLY", "ETA-123-SERVICE"],
    ),
    rule(
        "ETA-123-COMMERCIAL-ACTIVITY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “commercial activity” of a person means (a) a business carried on by the person (other than a no-REOP business carried on by an individual, personal trust, or all-individual partnership), except to the extent to which the business involves the making of exempt supplies by the person, (b) an adventure or concern of the person in the nature of trade (other than a no-REOP adventure/concern by an individual, personal trust, or all-individual partnership), except to the extent to which the adventure or concern involves the making of exempt supplies by the person, and (c) the making of a supply (other than an exempt supply) by the person of real property of the person, including anything done in the course of or in connection with making that supply. Schedule V is outside this block.",
        conditions=[
            "(a) business carried on by the person (excluding no-REOP business by individual, personal trust, or all-individual partnership), except to the extent to which the business involves making exempt supplies",
            "(b) adventure or concern in the nature of trade (excluding no-REOP adventure/concern by individual, personal trust, or all-individual partnership), except to the extent to which the adventure or concern involves making exempt supplies",
            "(c) making of a supply (other than an exempt supply) of real property of the person, including anything done in the course of or in connection with it",
        ],
        quote="commercial activity of a person means (a) a business carried on by the person (other than a business carried on without a reasonable expectation of profit by an individual, a personal trust or a partnership, all of the members of which are individuals), except to the extent to which the business involves the making of exempt supplies by the person,",
        def_links=["ETA-123-PERSON", "ETA-123-BUSINESS", "ETA-123-INDIVIDUAL", "ETA-123-PERSONAL-TRUST", "ETA-123-EXEMPT-SUPPLY", "ETA-123-SUPPLY", "ETA-123-REAL-PROPERTY", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-123-CONSIDERATION", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “consideration” includes any amount that is payable for a supply by operation of law.",
        quote="consideration includes any amount that is payable for a supply by operation of law;",
        def_links=["ETA-123-AMOUNT", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-123-CONVENTION", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “convention” means a formal meeting or assembly not open to the general public, excluding meetings whose principal purpose is (a) amusement, entertainment, or recreation, (b) contests or games of chance, or (c) transacting the business of the convenor or attendees (at a public trade show or outside a trade show). Note: FR reads 'réaliser des affaires', signaling ordinary business sense rather than the s. 123(1) defined term 'entreprise'.",
        conditions=[
            "formal meeting or assembly not open to the general public",
            "excludes principal purposes (a) amusement/entertainment/recreation, (b) contests/games of chance, (c) transacting the business of the convenor or attendees at a public trade show or outside a trade show",
        ],
        quote="convention means a formal meeting or assembly that is not open to the general public, but does not include a meeting or assembly the principal purpose of which is (a) to provide any type of amusement, entertainment or recreation,",
    ),
    rule(
        "ETA-123-CONV-FACILITY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “convention facility” means real property acquired by way of lease, licence, or similar arrangement by the sponsor or organizer of a convention for use exclusively as the site for the convention.",
        conditions=[
            "real property acquired by way of lease, licence, or similar arrangement by the sponsor or organizer of a convention",
            "for use exclusively as the site for the convention",
        ],
        quote="convention facility means real property that is acquired by way of lease, licence or similar arrangement by the sponsor or organizer of a convention for use exclusively as the site for the convention;",
        def_links=["ETA-123-REAL-PROPERTY", "ETA-123-PROPERTY", "ETA-123-SPONSOR", "ETA-123-CONVENTION", "ETA-123-EXCLUSIVE"],
    ),
    rule(
        "ETA-123-COURIER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “courier” has the meaning assigned by subsection 2(1) of the Customs Act (disapplied for Schedule IX by Schedule IX, Part I, s. 5). The Customs Act is outside this block.",
        quote="courier has the meaning assigned by subsection 2(1) of the Customs Act ;",
    ),
    rule(
        "ETA-123-DESIG-MUNI-PROP", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “designated municipal property” means property (a) of a person who is at any time designated as a municipality for s. 259, (b) that the person intended at that time to consume, use, or supply in designated activities (and otherwise than exclusively in non-designated activities), and (c) in respect of which, or of an improvement to which, an amount included in total tax charged under s. 259(1) 'non-creditable tax charged' para. (a) is (i) tax on a supply to, or importation or bringing into a participating province by, the person at that time, (ii) an amount deemed paid or collected at that time by the person, (iii) an amount added under s. 129(7) on a branch/division becoming a small supplier division at that time, or (iv) an amount added under s. 171(4)(b) on ceasing at that time to be a registrant. Sections 129, 171, and 259 are outside this block.",
        conditions=[
            "(a) property of a person who is at any time designated to be a municipality for s. 259",
            "(b) intended at that time to be consumed, used, or supplied in designated activities and otherwise than exclusively in non-designated activities",
            "(c) in respect of the property or an improvement to it, an amount included in total tax charged under s. 259(1) 'non-creditable tax charged' para. (a) is (i) tax on supply/importation/bringing into participating province at that time, (ii) amount deemed paid/collected at that time, (iii) s. 129(7) addition on branch/division becoming small supplier division at that time, or (iv) s. 171(4)(b) addition on ceasing at that time to be a registrant",
        ],
        quote="designated municipal property means property (a) that is property of a person who is at any time designated to be a municipality for the purposes of section 259,",
        def_links=["ETA-123-PROPERTY", "ETA-123-PERSON", "ETA-123-MUNICIPALITY", "ETA-123-SUPPLY", "ETA-123-IMPROVEMENT", "ETA-123-AMOUNT", "ETA-123-TAX", "ETA-123-PARTICIPATING-PROV", "ETA-123-REGISTRANT", "ETA-123-SERVICE", "ETA-123-EXCLUSIVE"],
    ),
    rule(
        "ETA-123-EMISSION-ALLOWANCE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “emission allowance” means (a) an allowance, credit, or similar instrument (other than a prescribed allowance, credit, or instrument) that (i) is issued or created by or on behalf of a government, political subdivision, supranational/international regulator, or its board, commission, body, or agency, AND (ii) can be used to satisfy a requirement under a greenhouse-gas regulatory scheme or a prescribed scheme, AND (iii) represents a specific quantity of greenhouse gas emissions expressed as carbon dioxide equivalent; or (b) prescribed property. Prescribed regulations are outside this block.",
        conditions=[
            "(a) non-prescribed allowance, credit, or similar instrument satisfying all three cumulative limbs: (i) issued/created by or on behalf of a regulator or its board/commission/body/agency, (ii) usable to satisfy a requirement under a regulator's greenhouse-gas scheme or prescribed scheme, AND (iii) represents a specific quantity of greenhouse gas emissions expressed as carbon dioxide equivalent",
            "OR (b) prescribed property",
        ],
        quote="emission allowance means (a) an allowance, credit or similar instrument (other than a prescribed allowance, credit or instrument) that (i) is issued or created by, or on behalf of,",
        def_links=["ETA-123-PRESCRIBED", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-123-EXCLUSIVE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “exclusive” means (a) for consumption, use, or supply of property or a service by a non-financial institution, all or substantially all of it, and (b) for a financial institution, all of it. Note: whether this defined adjective governs the adverb 'exclusively' (FR 'exclusivement') in operative provisions is a noted interpretive link. 'Financial institution' is outside this block.",
        conditions=[
            "(a) non-financial institution -> all or substantially all of consumption, use, or supply",
            "(b) financial institution -> all of consumption, use, or supply",
        ],
        quote="exclusive means (a) in respect of the consumption, use or supply of property or a service by a person that is not a financial institution, all or substantially all of the consumption, use or supply of the property or service, and (b) in respect of the consumption, use or supply of property or a service by a financial institution, all of the consumption, use or supply of the property or service;",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-PERSON"],
    ),
    rule(
        "ETA-123-EXEMPT-SUPPLY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “exempt supply” means a supply included in Schedule V (outside this block).",
        quote="exempt supply means a supply included in Schedule V;",
        def_links=["ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-123-FLOATING-HOME", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “floating home” means a structure composed of a floating platform and a permanently affixed residential building, excluding freestanding appliances/furniture sold with it and any self-propelled (or readily adaptable for self-propulsion) structure.",
        conditions=["excludes freestanding appliances or furniture sold with the structure and self-propelled structures"],
        quote="floating home means a structure that is composed of a floating platform and a building designed to be occupied as a place of residence for individuals that is permanently affixed to the platform, but does not include any freestanding appliances or furniture sold with the structure or any structure that has means of, or is capable of being readily adapted for, self-propulsion;",
        def_links=["ETA-123-INDIVIDUAL"],
    ),
    rule(
        "ETA-123-IMPROVEMENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “improvement” in respect of property of a person means any property or service supplied to, or goods imported by, the person to improve the property, to the extent the consideration paid/payable or value of the goods is (or would be if an Income Tax Act taxpayer) included in determining the cost or, for capital property, the adjusted cost base under the Income Tax Act (outside this block).",
        quote="improvement , in respect of property of a person, means any property or service supplied to, or goods imported by, the person for the purpose of improving the property,",
        def_links=["ETA-123-PROPERTY", "ETA-123-PERSON", "ETA-123-SERVICE", "ETA-123-SUPPLY", "ETA-123-CONSIDERATION", "ETA-123-CAPITAL-PROPERTY"],
    ),
    rule(
        "ETA-123-INDIVIDUAL", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “individual” means a natural person (English version only — 'Version anglaise seulement' in the bilingual statute).",
        quote="individual means a natural person;",
    ),
    rule(
        "ETA-123-INVOICE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “invoice” includes a statement of account, a bill, any other similar record regardless of form or characteristics, and a cash register slip or receipt.",
        quote="invoice includes a statement of account, a bill and any other similar record, regardless of its form or characteristics, and a cash register slip or receipt;",
    ),
    rule(
        "ETA-123-MINISTER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “Minister” means the Minister of National Revenue.",
        quote="Minister means the Minister of National Revenue;",
    ),
    rule(
        "ETA-123-MOBILE-HOME", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “mobile home” means a completed or substantially completed residential building equipped with complete plumbing, electrical, and heating facilities designed to be moved to a site for installation on a foundation and connection to service facilities, excluding travel trailers, motor homes, camping trailers, or other recreational vehicles/trailers.",
        conditions=["excludes travel trailers, motor homes, camping trailers, and other recreational vehicles or trailers"],
        quote="mobile home means a building, the manufacture and assembly of which is completed or substantially completed, that is equipped with complete plumbing, electrical and heating facilities and that is designed to be moved to a site for installation on a foundation and connection to service facilities and to be occupied as a place of residence, but does not include any travel trailer, motor home, camping trailer or other vehicle or trailer designed for recreational use;",
    ),
    rule(
        "ETA-123-MONTH", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “month” means a period beginning on a particular day in a calendar month and ending on (a) the day immediately before the same calendar number in the next calendar month, or (b) where the next calendar month has no such day, the last day of that next calendar month.",
        conditions=[
            "(a) ends on the day immediately before the same calendar day in the next calendar month",
            "(b) if next calendar month has no such day -> ends on the last day of that next calendar month",
        ],
        quote="month means a period beginning on a particular day in a calendar month and ending on (a) the day immediately before the day in the next calendar month that has the same calendar number as the particular day, or (b) where the next calendar month does not have a day that has the same calendar number as the particular day, the last day of that next calendar month;",
    ),
    rule(
        "ETA-123-MUNICIPALITY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “municipality” means (a) an incorporated city, town, village, metropolitan authority, township, district, county, rural municipality, or other incorporated municipal body, and (b) any other local authority determined by the Minister to be a municipality for Part IX.",
        quote="municipality means (a) an incorporated city, town, village, metropolitan authority, township, district, county or rural municipality or other incorporated municipal body however designated, and (b) such other local authority as the Minister may determine to be a municipality for the purposes of this Part;",
        def_links=["ETA-123-MINISTER"],
    ),
    rule(
        "ETA-123-NEW-HVAT-SYSTEM", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “new harmonized value-added tax system” has the same meaning as in subsection 277.1(1) (outside this block).",
        quote="new harmonized value-added tax system has the same meaning as in subsection 277.1(1);",
    ),
    rule(
        "ETA-123-NL-OFFSHORE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “Newfoundland offshore area” means the offshore area defined in section 2 of the Canada–Newfoundland and Labrador Atlantic Accord Implementation and Offshore Renewable Energy Management Act (outside this block).",
        quote="Newfoundland offshore area means the offshore area as defined in section 2 of the Canada–Newfoundland and Labrador Atlantic Accord Implementation and Offshore Renewable Energy Management Act ;",
    ),
    rule(
        "ETA-123-NON-PARTICIPATING", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “non-participating province” means (a) a province that is not a participating province, or (b) another area in Canada that is outside the participating provinces.",
        quote="non-participating province means (a) a province that is not a participating province, or (b) another area in Canada that is outside the participating provinces;",
        def_links=["ETA-123-PROVINCE", "ETA-123-PARTICIPATING-PROV", "ETA-123-2-CANADA"],
    ),
    rule(
        "ETA-123-NON-RESIDENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “non-resident” means not resident in Canada (residence deeming rules live in s. 132, outside this block).",
        quote="non-resident means not resident in Canada;",
        def_links=["ETA-123-2-CANADA"],
    ),
    rule(
        "ETA-123-NS-OFFSHORE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “Nova Scotia offshore area” means the offshore area defined in section 2 of the Canada–Nova Scotia Offshore Petroleum Resources Accord Implementation and Offshore Renewable Energy Management Act (outside this block).",
        quote="Nova Scotia offshore area means the offshore area as defined in section 2 of the Canada–Nova Scotia Offshore Petroleum Resources Accord Implementation and Offshore Renewable Energy Management Act ;",
    ),
    rule(
        "ETA-123-OFFSHORE-ACTIVITY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “offshore activity” means (a) in the Nova Scotia offshore area, an activity on which tax would be imposed under s. 212 of the Canada–Nova Scotia Offshore Petroleum Resources Accord Implementation and Offshore Renewable Energy Management Act if Part IX were a Consumption Tax Act under s. 211, and (b) in the Newfoundland offshore area, the parallel activity under ss. 207 and 206 of the Canada–Newfoundland and Labrador Atlantic Accord Implementation and Offshore Renewable Energy Management Act. Both Accord Acts are outside this block.",
        quote="offshore activity means (a) when used in connection with an activity carried on in the Nova Scotia offshore area, an activity in respect of which tax would be imposed under section 212 of the Canada–Nova Scotia Offshore Petroleum Resources Accord Implementation and Offshore Renewable Energy Management Act",
        def_links=["ETA-123-NS-OFFSHORE", "ETA-123-NL-OFFSHORE"],
    ),
    rule(
        "ETA-123-PARTICIPATING-PROV", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “participating province” means (a) a province or area referred to in Schedule VIII (excluding the Nova Scotia and Newfoundland offshore areas except to the extent offshore activities are carried on there), and (b) if there is a sales tax harmonization agreement with the government of a province relating to the new harmonized value-added tax system and the province is a prescribed province, that province. Prescribed provinces under the Regulations are outside this block.",
        conditions=[
            "(a) Schedule VIII province or area (ON, NS, NB, NL; NS and NL offshore areas only to the extent offshore activities are carried on there)",
            "(b) prescribed province with a sales tax harmonization agreement relating to the new harmonized value-added tax system",
        ],
        quote="participating province means (a) a province or area referred to in Schedule VIII, but does not include the Nova Scotia offshore area or the Newfoundland offshore area except to the extent that offshore activities are carried on in that area, and (b) if there is a sales tax harmonization agreement with the government of a province relating to the new harmonized value-added tax system and the province is a prescribed province, that province;",
        def_links=["ETA-123-PROVINCE", "ETA-SCH8", "ETA-123-NS-OFFSHORE", "ETA-123-NL-OFFSHORE", "ETA-123-OFFSHORE-ACTIVITY", "ETA-123-HARMONIZATION-AGMT", "ETA-123-NEW-HVAT-SYSTEM", "ETA-123-PRESCRIBED"],
    ),
    rule(
        "ETA-123-PE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “permanent establishment” of a person means (a) a fixed place of business of the person (including a place of management, branch, office, factory, workshop, mine, oil/gas well, quarry, timberland, or other natural resource extraction site) through which the person makes supplies, or (b) a fixed place of business of another person (excluding a broker, general commission agent, or other independent agent acting in the ordinary course of business) acting in Canada on behalf of the person through whom the person makes supplies in the ordinary course of business.",
        conditions=[
            "(a) fixed place of business of the person through which the person makes supplies",
            "(b) fixed place of business of another person (other than a broker, general commission agent, or other independent agent acting in the ordinary course of business) acting in Canada on behalf of the person through whom the person makes supplies in the ordinary course of business",
        ],
        quote="permanent establishment , in respect of a particular person, means (a) a fixed place of business of the particular person, including (i) a place of management, a branch, an office, a factory or a workshop,",
        def_links=["ETA-123-PERSON", "ETA-123-BUSINESS", "ETA-123-SUPPLY", "ETA-123-2-CANADA"],
    ),
    rule(
        "ETA-123-PERSON", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “person” means an individual, partnership, corporation, estate of a deceased individual, trust, or a body that is a society, union, club, association, commission, or other organization of any kind.",
        quote="person means an individual, a partnership, a corporation, the estate of a deceased individual, a trust, or a body that is a society, union, club, association, commission or other organization of any kind;",
        def_links=["ETA-123-INDIVIDUAL"],
    ),
    rule(
        "ETA-123-PERSONAL-PROPERTY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “personal property” means property that is not real property.",
        quote="personal property means property that is not real property;",
        def_links=["ETA-123-PROPERTY", "ETA-123-REAL-PROPERTY"],
    ),
    rule(
        "ETA-123-PERSONAL-TRUST", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “personal trust” means (a) a testamentary trust, or (b) an inter vivos trust that is a personal trust within Income Tax Act s. 248(1) whose non-contingent beneficiaries are all individuals and whose contingent beneficiaries, if any, are all individuals, charities, or public institutions. ITA s. 248(1) and the s. 123(1) definitions of 'charity' and 'public institution' are outside this block.",
        quote="personal trust means (a) a testamentary trust, or (b) an inter vivos trust that is a personal trust (within the meaning assigned by subsection 248(1) of the Income Tax Act )",
        def_links=["ETA-123-INDIVIDUAL"],
    ),
    rule(
        "ETA-123-PLACE-OF-AMUSEMENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “place of amusement” means any premises or place (whether or not enclosed) at or in any part of which is staged or held any (a) film, slide show, sound and light, or similar presentation, (b) artistic, literary, theatrical, musical, or other performance, entertainment, or exhibition, (c) fair, circus, menagerie, rodeo, or similar event, or (d) race, game of chance, athletic contest, or other contest or game, and includes a museum, historical site, zoo, wildlife or other park, place where bets are placed, and any place, structure, apparatus, machine, or device whose purpose is to provide any type of amusement or recreation.",
        quote="place of amusement means any premises or place, whether or not enclosed, at or in any part of which is staged or held any (a) film, slide show, sound and light or similar presentation,",
    ),
    rule(
        "ETA-123-PRESCRIBED", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “prescribed” means (a) for a form or manner of filing, authorized by the Minister, (b) for information on a form, specified by the Minister, (c) for the manner of making/filing an election, authorized by the Minister, and (d) in any other case, prescribed by regulation or determined under rules prescribed by regulation. Bilingual note: English version only ('Version anglaise seulement'); French carries a separate French-only definition 'règlement' matching limb (d). Regulations and Ministerial forms are outside this block.",
        quote="prescribed means (a) in the case of a form or the manner of filing a form, authorized by the Minister,",
        def_links=["ETA-123-MINISTER"],
    ),
    rule(
        "ETA-123-PROPERTY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “property” means any property — real or personal, movable or immovable, tangible or intangible, corporeal or incorporeal — including a right or interest of any kind, a share, and a chose in action, but excluding money.",
        conditions=["excludes money"],
        quote="property means any property, whether real or personal, movable or immovable, tangible or intangible, corporeal or incorporeal, and includes a right or interest of any kind, a share and a chose in action, but does not include money;",
    ),
    rule(
        "ETA-123-PROVINCE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “province” includes a participating province (bringing the Nova Scotia and Newfoundland offshore areas within 'made in a province' under s. 144.1 and Schedule IX to the extent offshore activities are carried on).",
        quote="province includes a participating province;",
        def_links=["ETA-123-PARTICIPATING-PROV"],
    ),
    rule(
        "ETA-123-REAL-PROPERTY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “real property” includes (a) in Quebec, immovable property and every lease thereof, (b) elsewhere in Canada, messuages, lands, and tenements and every legal or equitable estate or interest in real property, and (c) a mobile home, a floating home, and any leasehold or proprietary interest therein (displaced solely for floating homes and mobile homes not affixed to land by s. 142(3) and Sch. IX Part I s. 2).",
        quote="real property includes (a) in respect of property in the Province of Quebec, immovable property and every lease thereof,",
        def_links=["ETA-123-PROPERTY", "ETA-123-MOBILE-HOME", "ETA-123-FLOATING-HOME", "ETA-123-2-CANADA"],
    ),
    rule(
        "ETA-123-RECIPIENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “recipient” of a supply means (a) where consideration is payable under an agreement, the person liable under the agreement to pay it, (b) otherwise where consideration is payable, the person liable to pay it, and (c) where no consideration is payable, the person to whom property is delivered/made available (sale), possession/use is given/made available (non-sale), or the service is rendered; any reference to a person to whom a supply is made is read as a reference to the recipient.",
        quote="recipient of a supply of property or a service means (a) where consideration for the supply is payable under an agreement for the supply, the person who is liable under the agreement to pay that consideration,",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-CONSIDERATION", "ETA-123-PERSON", "ETA-123-SALE"],
    ),
    rule(
        "ETA-123-REGISTRANT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “registrant” means a person who is registered, or who is required to be registered, under Subdivision D of Division V (registration rules in eta-registration-filing, outside this block).",
        quote="registrant means a person who is registered, or who is required to be registered, under Subdivision D of Division V;",
        def_links=["ETA-123-PERSON"],
    ),
    rule(
        "ETA-123-RELATED-CONV", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “related convention supplies” means property or services acquired, imported, or brought into a participating province exclusively for consumption, use, or supply in connection with a convention, excluding (a) transportation services, other than a chartered service acquired solely to transport attendees between convention facilities, attendees' lodging, or transportation terminals, (b) entertainment, (c) food, beverages, or catering (except for s. 167.2(1) and s. 252.4), and (d) property/services supplied in connection with the convention for consideration separate from the convention admission, unless the recipient acquires them exclusively for promoting property, services, or a business of the recipient at the convention. Section 252.4 is outside this block.",
        conditions=[
            "acquired, imported, or brought into a participating province exclusively for consumption, use, or supply in connection with a convention",
            "excludes (a) transportation services except chartered service acquired solely to transport attendees between convention facilities, lodging, or transportation terminals",
            "excludes (b) entertainment and (c) food/beverages/catering (except for s. 167.2(1) and s. 252.4)",
            "excludes (d) property/services supplied for consideration separate from admission consideration, UNLESS acquired by recipient exclusively to promote recipient's property, services, or business at the convention",
        ],
        quote="related convention supplies means property or services acquired, imported or brought into a participating province by a person exclusively for consumption, use or supply by the person in connection with a convention, but does not include",
        def_links=["ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-PARTICIPATING-PROV", "ETA-123-PERSON", "ETA-123-SUPPLY", "ETA-123-CONVENTION", "ETA-123-CONV-FACILITY", "ETA-123-BUSINESS", "ETA-123-CONSIDERATION", "ETA-123-RECIPIENT", "ETA-123-EXCLUSIVE"],
    ),
    rule(
        "ETA-123-REPORTING-PERIOD", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “reporting period” of a person means the reporting period of the person as determined under sections 211.18 and 245 to 251 (outside this block).",
        quote="reporting period of a person means the reporting period of the person as determined under sections 211.18 and 245 to 251;",
        def_links=["ETA-123-PERSON"],
    ),
    rule(
        "ETA-123-RES-COMPLEX", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “residential complex” means (a) that part of a building containing one or more residential units with common areas, appurtenances, and reasonably necessary contiguous/subjacent land, (b) a semi-detached house, rowhouse unit, residential condominium unit, or similar separate parcel of real property that is a residential unit with attributable land/common areas, (c) the whole of a para. (a) building or para. (b)(i) premises owned by or sold to an individual and used primarily as a place of residence of the individual, a related individual, or a former spouse/common-law partner, (d) a mobile home (with attributable land where affixed to land other than a site in a residential trailer park), and (e) a floating home; EXCLUDING a hotel, motel, inn, boarding house, lodging house, or similar premises not described in para. (c) where all or substantially all of the leases/licences/similar arrangements provide (or are expected to provide) for continuous possession or use of less than 60 days.",
        conditions=[
            "includes (a) building part with residential unit(s), (b) semi-detached/rowhouse/condo unit, (c) whole building/premises owned by or sold to an individual used primarily as residence, (d) mobile home (excluding residential trailer park site land), (e) floating home",
            "excludes hotel, motel, inn, boarding house, lodging house, or similar premises where NOT described in para. (c) AND all or substantially all leases/licences provide or are expected to provide continuous possession or use of < 60 days",
        ],
        quote="residential complex means (a) that part of a building in which one or more residential units are located, together with",
        def_links=["ETA-123-RES-UNIT", "ETA-123-RES-CONDO-UNIT", "ETA-123-INDIVIDUAL", "ETA-123-MOBILE-HOME", "ETA-123-FLOATING-HOME", "ETA-123-PROPERTY", "ETA-123-REAL-PROPERTY", "ETA-123-SALE"],
    ),
    rule(
        "ETA-123-RES-CONDO-UNIT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “residential condominium unit” means a residential complex that is (or is intended to be) a bounded space in a building designated or described as a separate unit on a registered condominium or strata lot plan or description, or a similar plan or description registered under the laws of a province, and includes any interest in land pertaining to ownership of the unit.",
        quote="residential condominium unit means a residential complex that is, or is intended to be, a bounded space in a building designated or described as a separate unit on a registered condominium or strata lot plan or description, or a similar plan or description registered under the laws of a province, and includes any interest in land pertaining to ownership of the unit;",
        def_links=["ETA-123-RES-COMPLEX", "ETA-123-PROVINCE"],
    ),
    rule(
        "ETA-123-RES-UNIT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “residential unit” means (a) a detached house, semi-detached house, rowhouse unit, condominium unit, mobile home, floating home, or apartment, (b) a suite or room in a hotel, motel, inn, boarding/lodging house, or student/seniors/disability/other residence, or (c) similar premises (or part thereof) that is (d) occupied by an individual as a residence or lodging, (e) supplied by lease/licence/similar arrangement for such occupancy, (f) vacant after last such occupancy/supply, or (g) never used/occupied but intended for such use.",
        quote="residential unit means (a) a detached house, semi-detached house, rowhouse unit, condominium unit, mobile home, floating home or apartment,",
        def_links=["ETA-123-MOBILE-HOME", "ETA-123-FLOATING-HOME", "ETA-123-INDIVIDUAL", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-123-SALE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “sale” of property includes any transfer of ownership of the property and any transfer of possession under an agreement to transfer ownership.",
        quote="sale , in respect of property, includes any transfer of the ownership of the property and a transfer of the possession of the property under an agreement to transfer ownership of the property;",
        def_links=["ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-123-HARMONIZATION-AGMT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “sales tax harmonization agreement” has the same meaning as in subsection 2(1) of the Federal-Provincial Fiscal Arrangements Act (outside this block).",
        quote="sales tax harmonization agreement has the same meaning as in subsection 2(1) of the Federal-Provincial Fiscal Arrangements Act ;",
    ),
    rule(
        "ETA-123-SERVICE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “service” means anything other than (a) property, (b) money, and (c) anything supplied to an employer by a person who is or agrees to become an employee in the course of or in relation to the office or employment ('money', 'employee', 'employer', and 'office' are outside this block).",
        conditions=["excludes (a) property, (b) money, and (c) employee services supplied to an employer in relation to office or employment"],
        quote="service means anything other than (a) property, (b) money, and (c) anything that is supplied to an employer by a person who is or agrees to become an employee of the employer in the course of or in relation to the office or employment of that person;",
        def_links=["ETA-123-PROPERTY", "ETA-123-SUPPLY", "ETA-123-PERSON"],
    ),
    rule(
        "ETA-123-SMALL-SUPPLIER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “small supplier” at any time means a person who is at that time a small supplier under section 148 or 148.1 (thresholds in eta-registration-filing, outside this block).",
        quote="small supplier , at any time, means a person who is at that time a small supplier under section 148 or 148.1;",
        def_links=["ETA-123-PERSON"],
    ),
    rule(
        "ETA-123-SPEC-MOTOR-VEH", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “specified motor vehicle” means (a) goods that are, or would be if imported, classified under enumerated Customs Tariff Schedule I motor-vehicle headings/tariff items (not individually enumerated here; excluding heading 87.03 racing cars and prescribed vehicles), and (b) prescribed motor vehicles. Customs Tariff and regulations are outside this block.",
        quote="specified motor vehicle means (a) goods that are or would, if they were imported, be classified under any of tariff item 8701.20.00,",
        def_links=["ETA-123-PRESCRIBED"],
    ),
    rule(
        "ETA-123-SPONSOR", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “sponsor” of a convention means the person who convenes the convention and supplies admissions to it.",
        quote="sponsor of a convention means the person who convenes the convention and supplies admissions to it;",
        def_links=["ETA-123-CONVENTION", "ETA-123-PERSON", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-123-SUPPLIER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “supplier” in respect of a supply means the person making the supply (English version only — 'Version anglaise seulement' in the bilingual statute).",
        quote="supplier , in respect of a supply, means the person making the supply;",
        def_links=["ETA-123-SUPPLY", "ETA-123-PERSON"],
    ),
    rule(
        "ETA-123-SUPPLY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “supply” means, subject to sections 133 and 134, the provision of property or a service in any manner, including sale, transfer, barter, exchange, licence, rental, lease, gift, or disposition. Sections 133 and 134 are outside this block.",
        overrides=[
            edge("subjectTo", "sections 133 and 134", "subject to sections 133 and 134",
                 "yields to s. 133 agreement-timing and s. 134 security-interest transfer rules outside this block"),
        ],
        quote="supply means, subject to sections 133 and 134, the provision of property or a service in any manner, including sale, transfer, barter, exchange, licence, rental, lease, gift or disposition;",
        def_links=["ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-SALE"],
    ),
    rule(
        "ETA-123-TAX", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “tax” means tax payable under Part IX.",
        quote="tax means tax payable under this Part;",
    ),
    rule(
        "ETA-123-TAX-RATE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “tax rate” for or in relation to a participating province means (a) if there is a sales tax harmonization agreement with the province relating to the new harmonized value-added tax system, the rate prescribed for that province, (b) if the participating province is an offshore area referred to in the definition 'participating province', the rate prescribed for that offshore area, and (c) in the absence of a rate prescribed for the participating province, the rate set opposite its name in Schedule VIII (8%). Prescribed regulatory rates are outside this block.",
        conditions=[
            "(a) harmonization agreement relating to new harmonized value-added tax system -> prescribed rate",
            "(b) offshore area participating province -> prescribed rate",
            "(c) absence of a prescribed rate for the participating province -> Schedule VIII statutory rate",
        ],
        quote="tax rate , for or in relation to a participating province, means (a) if there is a sales tax harmonization agreement with the government of the participating province relating to the new harmonized value-added tax system, the rate that is prescribed for the participating province,",
        def_links=["ETA-123-PARTICIPATING-PROV", "ETA-123-HARMONIZATION-AGMT", "ETA-123-NEW-HVAT-SYSTEM", "ETA-123-PRESCRIBED", "ETA-SCH8"],
    ),
    rule(
        "ETA-123-TAXABLE-SUPPLY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “taxable supply” means a supply that is made in the course of a commercial activity.",
        quote="taxable supply means a supply that is made in the course of a commercial activity;",
        def_links=["ETA-123-SUPPLY", "ETA-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "ETA-123-TELECOM-FACILITY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “telecommunications facility” means any facility, apparatus, or other thing (including any wire, cable, radio, optical, or other electromagnetic system, or any similar technical system, or any part thereof) that is used or is capable of being used for telecommunications.",
        quote="telecommunications facility means any facility, apparatus or other thing (including any wire, cable, radio, optical or other electromagnetic system, or any similar technical system, or any part thereof) that is used or is capable of being used for telecommunications;",
    ),
    rule(
        "ETA-123-TELECOM-SERVICE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “telecommunication service” means (a) emitting, transmitting, or receiving signs, signals, writing, images, sounds, or intelligence by wire, cable, radio, optical, electromagnetic, or similar technical system, or (b) making available for such emission, transmission, or reception telecommunications facilities of a person carrying on the business of supplying para. (a) services.",
        quote="telecommunication service means (a) the service of emitting, transmitting or receiving signs, signals, writing, images or sounds or intelligence of any nature by wire, cable, radio, optical or other electromagnetic system, or by any similar technical system,",
        def_links=["ETA-123-SERVICE", "ETA-123-TELECOM-FACILITY", "ETA-123-PERSON", "ETA-123-BUSINESS"],
    ),
    rule(
        "ETA-123-ZERO-RATED", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “zero-rated supply” means a supply included in Schedule VI (outside this block).",
        quote="zero-rated supply means a supply included in Schedule VI.",
        def_links=["ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-123-2-CANADA", "123(2)", "123", "definition", "the Act",
        "Meaning of 'Canada' in Part IX: subject to s. 123(3), in Part IX 'Canada' includes (a) the sea bed and subsoil of submarine areas adjacent to Canada's coasts in respect of which Canada or a province may grant mineral exploration/exploitation rights, and (b) the seas and airspace above those submarine areas in respect of mineral exploration/exploitation activities.",
        overrides=[
            edge("subjectTo", "123(3)", "Subject to subsection (3)",
                 "yields to s. 123(3) Customs Act meaning of 'Canada' in Division III"),
        ],
        quote="(2) Subject to subsection (3), in this Part, Canada includes (a) the sea bed and subsoil of the submarine areas adjacent to the coasts of Canada in respect of which the government of Canada or of a province may grant a right, licence or privilege to explore for or exploit any minerals;",
        def_links=["ETA-123-PROVINCE"],
    ),
    rule(
        "ETA-123-3-CANADA", "123(3)", "123", "definition", "the Act",
        "Meaning of 'Canada' in Division III: in or in respect of Division III (tax on importation of goods, outside this block), 'Canada' has the same meaning as in the Customs Act (outside this block).",
        quote="(3) In or in respect of Division III, Canada has the same meaning as in the Customs Act .",
    ),
    rule(
        "ETA-123-4-SCHEDULES", "123(4)", "123", "applicationGate", "the Act",
        "Application of Part IX provisions to Schedules V to X: any provision of Part IX that applies for the purposes of Part IX also applies for the purposes of Schedules V to X (carrying Part IX deeming and interpretive provisions into Schedules VIII and IX).",
        quote="(4) Any provision of this Part that applies for the purposes of this Part also applies for the purposes of Schedules V to X.",
    ),
    rule(
        "ETA-SCH8", "Sch. VIII", "Sch. VIII", "definition", "the Act",
        "Schedule VIII statutory participating provinces and default provincial tax rates: Ontario 8%, Nova Scotia 8%, New Brunswick 8%, Newfoundland and Labrador 8%, Nova Scotia offshore area 8%, and Newfoundland offshore area 8% (item 4 repealed, 2012, c. 19, s. 44). Under s. 123(1) 'tax rate' paras. (a), (b), and (c), EVERY Schedule VIII rate applies only in the absence of a rate prescribed for the participating province (including prescribed rates for agreement provinces under para. (a) and offshore areas under para. (b); prescribed regulatory rates are outside this block).",
        conditions=[
            "every Schedule VIII rate below applies only in the absence of a prescribed rate under s. 123(1) 'tax rate' paras. (a)-(c)",
            "item 1: Ontario = 8%",
            "item 2: Nova Scotia = 8%",
            "item 3: New Brunswick = 8%",
            "item 5: Newfoundland and Labrador = 8%",
            "item 6: Nova Scotia offshore area = 8% (participating only to the extent offshore activities are carried on)",
            "item 7: Newfoundland offshore area = 8% (participating only to the extent offshore activities are carried on)",
        ],
        quote="Participating Provinces and Applicable Tax Rates Participating Province Tax Rate 1 Ontario 8% 2 Nova Scotia 8% 3 New Brunswick 8%",
        formula=lit("8/100"),
        amounts=[("sch8_default_prov_rate", 8, 100)],
        def_links=["ETA-123-PARTICIPATING-PROV", "ETA-123-TAX-RATE", "ETA-123-NS-OFFSHORE", "ETA-123-NL-OFFSHORE", "ETA-123-OFFSHORE-ACTIVITY"],
    ),

    # =====================================================================
    # Part B: Place of supply in/outside Canada (ss. 142-143) & province (144.1)
    # =====================================================================
    rule(
        "ETA-142-1", "142(1)", "142", "definition", "the Act",
        "For the purposes of Part IX, general rule — supply deemed made in Canada: subject to ss. 143, 144, and 179, a supply is deemed made in Canada if (a) sale of TPP: is, or is to be, delivered or made available in Canada to recipient, (b) non-sale TPP: possession or use is given or made available in Canada, (c) IPP: may be used in whole or part in Canada OR relates to Canadian real property, TPP ordinarily situated in Canada, or a service to be performed in Canada, (d) real property or real-property service: real property situated in Canada, (f) prescribed service, or (g) any other service: is, or is to be, performed in whole or part in Canada (para. (e) repealed). Inbound overrides outside this block: s. 142.1(2) (telecommunication services); ss. 144 and 179 and prescribed services are also outside this block.",
        conditions=[
            "alternative (a) sale of TPP that is, or is to be, delivered or made available in Canada to recipient",
            "OR (b) non-sale supply of TPP with possession or use given or made available in Canada",
            "OR (c) IPP that may be used in whole or part in Canada, or relates to Canadian real property, TPP ordinarily situated in Canada, or a service to be performed in Canada",
            "OR (d) real property or service in relation to real property situated in Canada",
            "OR (f) prescribed service",
            "OR (g) any other service that is, or is to be, performed in whole or in part in Canada",
        ],
        overrides=[
            edge("subjectTo", "143(1)", "subject to sections 143, 144 and 179",
                 "yields to s. 143 non-resident outside-Canada deeming"),
            edge("subjectTo", "sections 144 and 179", "subject to sections 143, 144 and 179",
                 "yields to s. 144 (before release from customs) and s. 179 (drop-shipment) outside this block"),
            edge("deeming", "supply deemed made in Canada for Part IX",
                 "a supply shall be deemed to be made in Canada",
                 "determines federal GST territorial nexus"),
        ],
        quote="For the purposes of this Part, subject to sections 143, 144 and 179, a supply shall be deemed to be made in Canada if",
        def_links=["ETA-123-SUPPLY", "ETA-123-SALE", "ETA-123-PERSONAL-PROPERTY", "ETA-123-RECIPIENT", "ETA-123-REAL-PROPERTY", "ETA-123-SERVICE", "ETA-123-PRESCRIBED", "ETA-142-3", "ETA-123-PROPERTY", "ETA-123-2-CANADA"],
    ),
    rule(
        "ETA-142-2", "142(2)", "142", "definition", "the Act",
        "For the purposes of Part IX, general rule — supply deemed made outside Canada: a supply is deemed made outside Canada if (a) sale of TPP: is, or is to be, delivered or made available outside Canada, (b) non-sale TPP: possession or use is given or made available outside Canada, (c) IPP: may not be used in Canada OR relates to foreign real property, TPP ordinarily situated outside Canada, or a service to be performed wholly outside Canada, (d) real property or real-property service: real property situated outside Canada, (f) prescribed service, or (g) any other service: is, or is to be, performed wholly outside Canada (para. (e) repealed). Inbound overrides outside this block: s. 142.1(2) (telecommunication services) and s. 143.1 (prescribed TPP by registered supplier).",
        conditions=[
            "alternative (a) sale of TPP that is, or is to be, delivered or made available outside Canada",
            "OR (b) non-sale TPP with possession or use given or made available outside Canada",
            "OR (c) IPP that may not be used in Canada, or relates to foreign real property, TPP ordinarily situated outside Canada, or a service to be performed wholly outside Canada",
            "OR (d) real property or service in relation to real property situated outside Canada",
            "OR (f) prescribed service",
            "OR (g) any other service that is, or is to be, performed wholly outside Canada",
        ],
        overrides=[
            edge("deeming", "supply deemed made outside Canada for Part IX",
                 "a supply shall be deemed to be made outside Canada",
                 "removes supply from s. 165(1) Canadian GST imposition"),
        ],
        quote="For the purposes of this Part, a supply shall be deemed to be made outside Canada if",
        def_links=["ETA-123-SUPPLY", "ETA-123-SALE", "ETA-123-PERSONAL-PROPERTY", "ETA-123-RECIPIENT", "ETA-123-REAL-PROPERTY", "ETA-123-SERVICE", "ETA-123-PRESCRIBED", "ETA-142-3", "ETA-123-PROPERTY", "ETA-123-2-CANADA"],
    ),
    rule(
        "ETA-142-3", "142(3)", "142", "definition", "the Act",
        "Mobile and floating homes under s. 142: for the purposes of s. 142, a floating home and a mobile home not affixed to land are each deemed to be tangible personal property and not real property (displacing s. 123(1) 'real property' para. (c) for s. 142).",
        conditions=["applies for purposes of s. 142 to (a) a floating home and (b) a mobile home not affixed to land"],
        overrides=[
            edge("deeming", "floating home and unaffixed mobile home as tangible personal property for s. 142",
                 "shall each be deemed to be tangible personal property and not real property",
                 "reclassifies unaffixed mobile homes and floating homes as TPP for s. 142 place-of-supply purposes"),
            edge("deeming", "floating home and unaffixed mobile home deemed not real property for s. 142",
                 "not real property",
                 "carves unaffixed mobile homes and floating homes out of s. 123(1) 'real property' para. (c) for s. 142"),
        ],
        quote="For the purposes of this section, (a) a floating home, and (b) a mobile home that is not affixed to land shall each be deemed to be tangible personal property and not real property.",
        def_links=["ETA-123-FLOATING-HOME", "ETA-123-MOBILE-HOME", "ETA-123-PERSONAL-PROPERTY", "ETA-123-REAL-PROPERTY", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-143-1", "143(1)", "143", "definition", "the Act",
        "For the purposes of Part IX, supply by a non-resident person: a supply of personal property or a service made in Canada by a non-resident person is deemed made outside Canada, unless (a) made in the course of a business carried on in Canada, (b) the supplier is registered under Subdivision D of Division V at the time the supply is made, (b.1) it is a s. 211.1(1) qualifying TPP supply and the supplier is required under s. 211.22 to be registered under Subdivision D of Division V at the time the supply is made, or (c) it is an admission to a place of amusement, seminar, activity, or event where the non-resident person did not acquire the admission from another person. Inbound override outside this block: s. 143.1; ss. 211.1(1) and 211.22 are also outside this block.",
        conditions=[
            "supply of personal property or a service made in Canada by a non-resident person",
            "does not apply if (a) made in course of business carried on in Canada, (b) registered under Subdiv. D of Div. V at the time of supply, (b.1) qualifying TPP supply under s. 211.1(1) where supplier is required under s. 211.22 to be registered under Subdiv. D of Div. V at the time of supply, or (c) admission to a place of amusement, seminar, activity, or event where the non-resident did not acquire the admission from another person",
        ],
        overrides=[
            edge("deeming", "supply of personal property or service by non-resident deemed outside Canada",
                 "a supply of personal property or a service made in Canada by a non-resident person shall be deemed to be made outside Canada",
                 "overrides s. 142(1) to deem qualifying non-resident supplies outside Canada"),
            edge("exception", "142(1)",
                 "a supply of personal property or a service made in Canada by a non-resident person shall be deemed to be made outside Canada",
                 "displaces s. 142(1) in-Canada deeming for non-residents unless limb (a), (b), (b.1), or (c) applies"),
        ],
        quote="For the purposes of this Part, a supply of personal property or a service made in Canada by a non-resident person shall be deemed to be made outside Canada, unless",
        def_links=["ETA-123-SUPPLY", "ETA-123-PERSONAL-PROPERTY", "ETA-123-SERVICE", "ETA-123-NON-RESIDENT", "ETA-123-PERSON", "ETA-123-BUSINESS", "ETA-123-PROPERTY", "ETA-123-PLACE-OF-AMUSEMENT", "ETA-123-2-CANADA", "ETA-142-1"],
    ),
    rule(
        "ETA-144.1", "144.1", "144.1", "definition", "the Act",
        "Supply in a province (Schedule IX gateway): for Part IX, (1) a supply is deemed made in a province if it is made in Canada and is, under Schedule IX, made in the province; (2) it is deemed made outside the province in any other case; and (3) a supply made in Canada that is not made in any participating province is deemed made in a non-participating province.",
        conditions=[
            "supply made in Canada and made in the province under Schedule IX -> deemed made in the province",
            "any other case -> deemed made outside the province",
            "supply made in Canada and not made in any participating province -> deemed made in a non-participating province",
        ],
        overrides=[
            edge("deeming", "supply deemed made in a province where made in Canada and in the province under Schedule IX",
                 "a supply is deemed to be made in a province if it is made in Canada and is, under the rules set out in Schedule IX, made in the province",
                 "connects Schedule IX provincial rules to s. 165(2) provincial HST imposition"),
            edge("deeming", "supply deemed made outside the province in any other case",
                 "is deemed to be made outside the province in any other case",
                 "excludes supplies not satisfying Canada + Schedule IX provincial nexus"),
            edge("deeming", "supply made in Canada not in any participating province deemed made in a non-participating province",
                 "a supply made in Canada that is not made in any participating province is deemed to be made in a non-participating province",
                 "assigns residual Canadian supplies to non-participating province (federal 5% GST only)"),
        ],
        quote="For the purposes of this Part, a supply is deemed to be made in a province if it is made in Canada and is, under the rules set out in Schedule IX, made in the province, but is deemed to be made outside the province in any other case and a supply made in Canada that is not made in any participating province is deemed to be made in a non-participating province.",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROVINCE", "ETA-123-PARTICIPATING-PROV", "ETA-123-NON-PARTICIPATING", "ETA-123-2-CANADA", "ETA-142-1", "ETA-143-1"],
    ),

    # =====================================================================
    # Part C: Schedule IX — Supply in a Province (ALL 9 Parts, 43 rules)
    # =====================================================================
    # Schedule IX, Part I: Interpretation
    rule(
        "ETA-SCH9-P1-1-LI", "Sch. IX, Part I(1)", "Sch. IX, Part I", "definition", "the Act",
        "In Schedule IX, “lease interval” for a lease, licence, or similar arrangement has the same meaning as in s. 136.1 of the Act (outside this block).",
        quote="lease interval , in respect of a supply by way of lease, licence or similar arrangement, has the same meaning as in section 136.1 of the Act.",
        def_links=["ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-SCH9-P1-1-PON", "Sch. IX, Part I(1)", "Sch. IX, Part I", "definition", "the Act",
        "In Schedule IX, “place of negotiation” of a supply means the location of the supplier's permanent establishment at which the individual principally involved in negotiating for the supplier the agreement for the supply ordinarily works, or to which that individual ordinarily reports, in the performance of the individual's duties in relation to the activities of the supplier in the course of which the supply is made; negotiating includes the making or acceptance of an offer.",
        quote="place of negotiation of a supply means the location of the supplier’s permanent establishment at which the individual principally involved in negotiating for the supplier the agreement for the supply ordinarily works, or to which that individual ordinarily reports,",
        def_links=["ETA-123-SUPPLY", "ETA-123-SUPPLIER", "ETA-123-PE", "ETA-123-INDIVIDUAL"],
    ),
    rule(
        "ETA-SCH9-P1-2", "Sch. IX, Part I(2)", "Sch. IX, Part I", "definition", "the Act",
        "In Schedule IX, a floating home and a mobile home not affixed to land are each deemed to be tangible personal property and not real property (displacing s. 123(1) 'real property' para. (c) for Schedule IX).",
        overrides=[
            edge("deeming", "floating home and unaffixed mobile home as tangible personal property for Schedule IX",
                 "are each deemed to be tangible personal property and not real property",
                 "routes floating and unaffixed mobile homes into Schedule IX Part II instead of Part IV"),
            edge("deeming", "floating home and unaffixed mobile home deemed not real property for Schedule IX",
                 "not real property",
                 "displaces s. 123(1) 'real property' para. (c) for Schedule IX"),
        ],
        quote="For the purposes of this Schedule, (a) a floating home, and (b) a mobile home that is not affixed to land are each deemed to be tangible personal property and not real property.",
        def_links=["ETA-123-FLOATING-HOME", "ETA-123-MOBILE-HOME", "ETA-123-PERSONAL-PROPERTY", "ETA-123-REAL-PROPERTY", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-SCH9-P1-3", "Sch. IX, Part I(3)", "Sch. IX, Part I", "definition", "the Act",
        "In Schedule IX, where an agreement for property or a service is entered into but the property is never delivered to the recipient or the service is never performed, the property is deemed delivered or the service deemed performed where it was to be delivered or performed under the agreement.",
        conditions=["agreement for property or service entered into, but property is never delivered to the recipient or service is never performed"],
        overrides=[
            edge("deeming", "undelivered property deemed delivered where it was to be delivered under the agreement",
                 "the property is deemed to have been delivered",
                 "fixes provincial place of delivery for undelivered property"),
            edge("deeming", "unperformed service deemed performed where it was to be performed under the agreement",
                 "the service is deemed to have been performed, where the property or service was to be delivered or performed, as the case may be, under the terms of the agreement",
                 "fixes provincial place of performance for unperformed services"),
        ],
        quote="For the purposes of this Schedule, where an agreement for the supply of property or a service is entered into but the property is never delivered to the recipient or the service is never performed, the property is deemed to have been delivered, or the service is deemed to have been performed, where the property or service was to be delivered or performed, as the case may be, under the terms of the agreement.",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-RECIPIENT"],
    ),
    rule(
        "ETA-SCH9-P1-4", "Sch. IX, Part I(4)", "Sch. IX, Part I", "definition", "the Act",
        "In Schedule IX, where for determining under Schedule IX if a supply is made in a province reference is made to the ordinary location of property, and the supplier and recipient mutually agree from time to time on its ordinary location at a particular time, that agreed location is deemed to be its ordinary location at that time.",
        conditions=[
            "for the purpose of determining under Schedule IX if a supply is made in a province, reference is made to the ordinary location of property",
            "supplier and recipient mutually agree from time to time on what is to be the ordinary location of the property at the particular time",
        ],
        overrides=[
            edge("deeming", "mutually agreed ordinary location of property for Schedule IX",
                 "that location is deemed, for the purposes of this Schedule, to be the ordinary location of that property at the particular time",
                 "fixes ordinary location by mutual agreement"),
        ],
        quote="Where, for the purpose of determining, under this Schedule, if a supply is made in a province, reference is made to the ordinary location of property and, from time to time, the supplier and recipient mutually agree upon what is to be the ordinary location of the property at a particular time, that location is deemed, for the purposes of this Schedule, to be the ordinary location of that property at the particular time.",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROVINCE", "ETA-123-PROPERTY", "ETA-123-SUPPLIER", "ETA-123-RECIPIENT"],
    ),
    rule(
        "ETA-SCH9-P1-5", "Sch. IX, Part I(5)", "Sch. IX, Part I", "applicationGate", "the Act",
        "Disapplication of s. 123(1) 'courier' definition in Schedule IX: the definition 'courier' in s. 123(1) does not apply for the purposes of Schedule IX.",
        overrides=[
            edge("exception", "123(1)", "The definition courier in subsection 123(1) does not apply for the purposes of this Schedule.",
                 "displaces s. 123(1) 'courier' across Schedule IX"),
        ],
        quote="The definition courier in subsection 123(1) does not apply for the purposes of this Schedule.",
        def_links=["ETA-123-COURIER"],
    ),

    # Schedule IX, Part II: Tangible Personal Property
    rule(
        "ETA-SCH9-P2-1", "Sch. IX, Part II(1)", "Sch. IX, Part II", "definition", "the Act",
        "Sale of tangible personal property in a province: subject to Schedule IX Part VI s. 3 (on-board supplies), a supply by way of sale of tangible personal property is made in a province if the supplier delivers the property or makes it available in the province to the recipient.",
        conditions=["supplier delivers the TPP or makes it available in the province to the recipient"],
        overrides=[
            edge("subjectTo", "Sch. IX, Part VI(3)", "Subject to section 3 of Part VI",
                 "yields to the Part VI s. 3 on-board conveyance leg rule"),
        ],
        quote="Subject to section 3 of Part VI, a supply by way of sale of tangible personal property is made in a province if the supplier delivers the property or makes it available in the province to the recipient of the supply.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SALE", "ETA-123-PERSONAL-PROPERTY", "ETA-123-PROVINCE", "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-SCH9-P1-2", "ETA-SCH9-P1-3", "ETA-SCH9-P2-3", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-SCH9-P2-2", "Sch. IX, Part II(2)", "Sch. IX, Part II", "definition", "the Act",
        "Supply of tangible personal property otherwise than by way of sale in a province: made in a province if (a) made under an agreement providing continuous possession or use for <= 3 months and supplier delivers or makes it available in the province, or (b) in any other case, (i) for a specified motor vehicle, it is required at the time of supply to be registered under the province's motor-vehicle registration laws, or (ii) otherwise, its ordinary location at the time of supply is in the province.",
        conditions=[
            "(a) supply under an agreement providing continuous possession or use <= 3 months -> delivered or made available in the province",
            "(b)(i) in any other case, for a specified motor vehicle -> required to be registered in the province at time of supply",
            "(b)(ii) in any other case, for other TPP -> ordinary location at time of supply is in the province",
        ],
        quote="A supply of tangible personal property otherwise than by way of sale is made in a province if (a) in the case of a supply made under an agreement under which continuous possession or use of the property is provided for a period of no more than three months, the supplier delivers the property or makes it available in the province to the recipient of the supply;",
        amounts=[("short_term_lease_max_months", 3, 1)],
        def_links=["ETA-123-SUPPLY", "ETA-123-SALE", "ETA-123-PERSONAL-PROPERTY", "ETA-123-PROVINCE", "ETA-123-MONTH", "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-123-SPEC-MOTOR-VEH", "ETA-SCH9-P1-2", "ETA-SCH9-P1-3", "ETA-SCH9-P1-4", "ETA-SCH9-P2-3", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-SCH9-P2-3", "Sch. IX, Part II(3)", "Sch. IX, Part II", "definition", "the Act",
        "Delivery by shipping, carrier, mail, or courier: for Parts II and VII, property is deemed delivered in a particular province and deemed not delivered in any other province where the supplier (a) ships it to a destination in that province specified in the contract for carriage (FR 'contrat de factage') or transfers possession to a common carrier/consignee retained by the supplier on the recipient's behalf to ship there, or (b) sends it by mail or courier (note: Sch. IX Part I s. 5 disapplies the s. 123(1) Customs Act definition of 'courier') to an address in that province.",
        conditions=[
            "(a) ships to destination in the province specified in carriage contract, or transfers to common carrier/consignee retained by supplier on recipient's behalf for that destination",
            "(b) sends by mail or courier (Sch. IX Part I s. 5 disapplies s. 123(1) 'courier') to an address in the province",
        ],
        overrides=[
            edge("deeming", "delivery of shipped, mailed, or couriered property in the particular destination province",
                 "property is deemed to be delivered in a particular province by a supplier",
                 "fixes destination-province delivery for shipped/mailed/couriered goods under Parts II and VII"),
            edge("deeming", "shipped, mailed, or couriered property deemed not delivered in any other province",
                 "is deemed not to be delivered in any other province by the supplier",
                 "prevents origin-province delivery from competing with destination-province delivery"),
        ],
        quote="For the purposes of this Part and Part VII, property is deemed to be delivered in a particular province by a supplier and is deemed not to be delivered in any other province by the supplier where the supplier",
        def_links=["ETA-123-PROPERTY", "ETA-123-PROVINCE", "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-123-CARRIER"],
    ),
    rule(
        "ETA-SCH9-P2-4", "Sch. IX, Part II(4)", "Sch. IX, Part II", "definition", "the Act",
        "Short-term lease multi-supply continuity: if a TPP lease/licence provides continuous possession/use for <= 3 months, s. 136.1(1)(a) deems multiple supplies under the arrangement, and absent s. 136.1(1)(a) the supply would be made in a province, all those deemed supplies are made in that province. Section 136.1(1)(a) is outside this block.",
        conditions=[
            "(a) lease/licence of TPP for continuous possession/use <= 3 months",
            "(b) s. 136.1(1)(a) deems more than one supply under the arrangement",
            "(c) absent s. 136.1(1)(a), the supply would be made in the province",
        ],
        quote="If (a) a supply of tangible personal property is made by way of lease, licence or similar arrangement under which continuous possession or use of the property is provided for a period of no more than three months,",
        amounts=[("short_term_lease_max_months", 3, 1)],
        def_links=["ETA-123-SUPPLY", "ETA-123-PERSONAL-PROPERTY", "ETA-123-PROVINCE", "ETA-123-MONTH", "ETA-SCH9-P1-2", "ETA-SCH9-P2-2", "ETA-123-PROPERTY"],
    ),

    # Schedule IX, Part III: Intangible Personal Property
    rule(
        "ETA-SCH9-P3-1", "Sch. IX, Part III(1)", "Sch. IX, Part III", "definition", "the Act",
        "In Schedule IX Part III, “Canadian rights” in respect of intangible personal property means that part of the property that can be used in Canada.",
        quote="In this Part, Canadian rights , in respect of intangible personal property, means that part of the property that can be used in Canada.",
        def_links=["ETA-123-PERSONAL-PROPERTY", "ETA-123-PROPERTY", "ETA-123-2-CANADA"],
    ),
    rule(
        "ETA-SCH9-P3-2", "Sch. IX, Part III(2)", "Sch. IX, Part III", "definition", "the Act",
        "General place-of-supply rule for intangible personal property: made in a province if (a) relating to real property situated in Canada, (b) relating to TPP ordinarily located in Canada, or (c) relating to services to be performed in Canada: (i) all or substantially all of that real property is situated, TPP is ordinarily located, or services are to be performed in the province, OR (ii) place of negotiation is in the province and it is not the case that all or substantially all are outside the province; or (d) in any other case: (i) all or substantially all of the Canadian rights can be used only in the province, OR (ii) place of negotiation is in the province and the property can be used otherwise than exclusively outside the province.",
        conditions=[
            "(a)-(c) IPP relating to real property (situated), TPP (ordinarily located), or services (to be performed) -> (i) all or substantially all in Canada is situated/ordinarily located/to be performed in the province, OR (ii) place of negotiation is in the province and not all or substantially all outside the province",
            "(d) other IPP -> (i) all or substantially all Canadian rights usable only in the province, OR (ii) place of negotiation is in the province and usable otherwise than exclusively outside the province",
        ],
        quote="A supply of intangible personal property is made in a province if (a) in the case of property that relates to real property,",
        def_links=["ETA-123-SUPPLY", "ETA-123-PERSONAL-PROPERTY", "ETA-123-PROVINCE", "ETA-123-REAL-PROPERTY", "ETA-123-SERVICE", "ETA-123-EXCLUSIVE", "ETA-123-2-CANADA", "ETA-SCH9-P1-1-PON", "ETA-SCH9-P1-4", "ETA-SCH9-P3-1", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-SCH9-P3-3", "Sch. IX, Part III(3)", "Sch. IX, Part III", "definition", "the Act",
        "Participating-province greatest-proportion fallback for intangible personal property: subject to Part III s. 2, where the Canadian real property, TPP, services, or Canadian rights are primarily in the participating provinces — and if place of negotiation is outside Canada, (a)-(c) all or substantially all of the real property/TPP/services are in Canada, or (d)(ii) the property cannot be used otherwise than exclusively in Canada — the supply is made in the participating province with the greatest proportion.",
        conditions=[
            "subject to Schedule IX Part III s. 2",
            "Canadian real property, TPP, services, or Canadian rights are primarily in participating provinces",
            "if place of negotiation is outside Canada: for (a)-(c) all or substantially all real property/TPP/services are in Canada; for (d)(ii) the property cannot be used otherwise than exclusively in Canada",
        ],
        overrides=[
            edge("subjectTo", "Sch. IX, Part III(2)", "Subject to section 2",
                 "applies only where Part III s. 2 does not determine the province"),
        ],
        quote="Subject to section 2, where a supply of intangible personal property is made and (a) in the case of intangible personal property that relates to real property,",
        def_links=["ETA-123-SUPPLY", "ETA-123-PERSONAL-PROPERTY", "ETA-123-REAL-PROPERTY", "ETA-123-SERVICE", "ETA-123-PARTICIPATING-PROV", "ETA-123-EXCLUSIVE", "ETA-123-2-CANADA", "ETA-SCH9-P1-1-PON", "ETA-SCH9-P1-4", "ETA-SCH9-P3-1", "ETA-123-PROPERTY"],
    ),

    # Schedule IX, Part IV: Real Property
    rule(
        "ETA-SCH9-P4-1", "Sch. IX, Part IV(1)", "Sch. IX, Part IV", "definition", "the Act",
        "Real property in a province: a supply of real property is made in a province if the property is situated in the province.",
        conditions=["the real property is situated in the province"],
        quote="A supply of real property is made in a province if the property is situated in the province.",
        def_links=["ETA-123-SUPPLY", "ETA-123-REAL-PROPERTY", "ETA-123-PROVINCE", "ETA-SCH9-P1-2", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-SCH9-P4-2", "Sch. IX, Part IV(2)", "Sch. IX, Part IV", "definition", "the Act",
        "Service in relation to real property: made in a province if (a) all or substantially all of the real property situated in Canada is situated in the province, or (b) the place of negotiation is in the province and it is not the case that all or substantially all of the real property is situated outside the province.",
        conditions=[
            "(a) all or substantially all of the real property situated in Canada is in the province, OR",
            "(b) place of negotiation is in the province and not all or substantially all of the real property is outside the province",
        ],
        quote="A supply of a service in relation to real property is made in a province if (a) all or substantially all of the real property that is situated in Canada is situated in the province; or (b) the place of negotiation of the supply is in the province and it is not the case that all or substantially all of the real property is situated outside the province.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE", "ETA-123-REAL-PROPERTY", "ETA-123-PROVINCE", "ETA-123-2-CANADA", "ETA-SCH9-P1-1-PON", "ETA-SCH9-P1-2", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-SCH9-P4-3", "Sch. IX, Part IV(3)", "Sch. IX, Part IV", "definition", "the Act",
        "Participating-province greatest-proportion fallback for real-property services: subject to Part IV s. 2, where the Canadian real property is situated primarily in participating provinces, the supply is made in the participating province with the greatest proportion, unless place of negotiation is outside Canada and it is not the case that all or substantially all of the property is in Canada. Bilingual contestable note: EN uses one conjunctive exception ('unless A and B'); FR reads 'sauf si A et sauf si B', which could read as two independent exceptions (unlike parallel Part V s. 3 FR, which is conjunctive); encoded following the narrower shared conjunctive meaning.",
        conditions=[
            "subject to Schedule IX Part IV s. 2",
            "real property situated in Canada is situated primarily in participating provinces",
            "carve-out (EN conjunctive shared meaning; FR bilingual divergence noted): does not apply if place of negotiation is outside Canada AND not all or substantially all of the property is situated in Canada",
        ],
        overrides=[
            edge("subjectTo", "Sch. IX, Part IV(2)", "Subject to section 2",
                 "applies only where Part IV s. 2 does not determine the province"),
        ],
        quote="Subject to section 2, where a supply of a service in relation to real property is made and the real property that is situated in Canada is situated primarily in participating provinces, the supply is made in the participating province in which the greatest proportion of the real property that is situated in the participating provinces is situated, unless the place of negotiation of the supply is outside Canada and it is not the case that all or substantially all of the property is situated in Canada.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE", "ETA-123-REAL-PROPERTY", "ETA-123-PARTICIPATING-PROV", "ETA-123-2-CANADA", "ETA-SCH9-P1-1-PON", "ETA-SCH9-P1-2", "ETA-123-PROPERTY"],
    ),

    # Schedule IX, Part V: Services
    rule(
        "ETA-SCH9-P5-1", "Sch. IX, Part V(1)", "Sch. IX, Part V", "definition", "the Act",
        "In Schedule IX Part V, “Canadian element” of a service means the portion of the service that is performed in Canada.",
        quote="In this Part, Canadian element of a service means the portion of the service that is performed in Canada.",
        def_links=["ETA-123-SERVICE", "ETA-123-2-CANADA"],
    ),
    rule(
        "ETA-SCH9-P5-2", "Sch. IX, Part V(2)", "Sch. IX, Part V", "definition", "the Act",
        "General place-of-supply rule for services: subject to Parts IV and VI to VIII, a supply of a service is made in a province if (a) all or substantially all of the Canadian element is performed in the province, or (b) the place of negotiation is in the province and it is not the case that all or substantially all of the service is performed outside the province.",
        conditions=[
            "(a) all or substantially all of the Canadian element of the service is performed in the province, OR",
            "(b) place of negotiation is in the province and not all or substantially all of the service is performed outside the province",
        ],
        overrides=[
            edge("subjectTo", "Sch. IX, Part IV(2)", "Subject to Parts IV and VI to VIII",
                 "yields to all operative service rules in Parts IV (real property), VI (transportation), VII (postage), and VIII (telecom)"),
            edge("subjectTo", "Sch. IX, Part IV(3)", "Subject to Parts IV and VI to VIII", ""),
            edge("subjectTo", "Sch. IX, Part VI(2)", "Subject to Parts IV and VI to VIII", ""),
            edge("subjectTo", "Sch. IX, Part VI(3)", "Subject to Parts IV and VI to VIII", ""),
            edge("subjectTo", "Sch. IX, Part VI(4)", "Subject to Parts IV and VI to VIII", ""),
            edge("subjectTo", "Sch. IX, Part VI(4.1)", "Subject to Parts IV and VI to VIII", ""),
            edge("subjectTo", "Sch. IX, Part VI(5)", "Subject to Parts IV and VI to VIII", ""),
            edge("subjectTo", "Sch. IX, Part VII(2)", "Subject to Parts IV and VI to VIII", ""),
            edge("subjectTo", "Sch. IX, Part VII(3)", "Subject to Parts IV and VI to VIII", ""),
            edge("subjectTo", "Sch. IX, Part VII(4)", "Subject to Parts IV and VI to VIII", ""),
            edge("subjectTo", "Sch. IX, Part VIII(2)", "Subject to Parts IV and VI to VIII", ""),
            edge("subjectTo", "Sch. IX, Part VIII(3)", "Subject to Parts IV and VI to VIII", ""),
        ],
        quote="Subject to Parts IV and VI to VIII, a supply of a service is made in a province if (a) all or substantially all of the Canadian element of the service is performed in the province; or (b) the place of negotiation of the supply is in the province and it is not the case that all or substantially all of the service is performed outside the province.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE", "ETA-123-PROVINCE", "ETA-SCH9-P5-1", "ETA-SCH9-P1-1-PON", "ETA-SCH9-P1-3"],
    ),
    rule(
        "ETA-SCH9-P5-3", "Sch. IX, Part V(3)", "Sch. IX, Part V", "definition", "the Act",
        "Participating-province greatest-proportion fallback for services: subject to Part V s. 2, where the Canadian element is performed primarily in the participating provinces, the supply is made in the participating province where the greatest proportion of the Canadian element is performed, unless place of negotiation is outside Canada and not all or substantially all of the service is performed in Canada.",
        conditions=[
            "subject to Schedule IX Part V s. 2",
            "Canadian element of the service is performed primarily in the participating provinces",
            "carve-out: does not apply if place of negotiation is outside Canada and not all or substantially all of the service is performed in Canada",
        ],
        overrides=[
            edge("subjectTo", "Sch. IX, Part V(2)", "Subject to section 2",
                 "applies only where Part V s. 2 does not determine the province"),
        ],
        quote="Subject to section 2, where the Canadian element of a service is performed primarily in the participating provinces, the supply of the service is made in the participating province in which the greatest proportion of the Canadian element is performed, unless the place of negotiation of the supply is outside Canada and it is not the case that all or substantially all of the service is performed in Canada.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE", "ETA-123-PARTICIPATING-PROV", "ETA-123-2-CANADA", "ETA-SCH9-P5-1", "ETA-SCH9-P1-1-PON", "ETA-SCH9-P1-3"],
    ),

    # Schedule IX, Part VI: Transportation Services
    rule(
        "ETA-SCH9-P6-1-CJ", "Sch. IX, Part VI(1)", "Sch. IX, Part VI", "definition", "the Act",
        "In Schedule IX Part VI, “continuous journey” has the meaning assigned by section 1 of Part VII of Schedule VI (outside this block).",
        quote="continuous journey has the meaning assigned by section 1 of Part VII of Schedule VI.",
    ),
    rule(
        "ETA-SCH9-P6-1-DEST", "Sch. IX, Part VI(1)", "Sch. IX, Part VI", "definition", "the Act",
        "In Schedule IX Part VI, “destination” of a freight transportation service means the place specified by the shipper where possession of the property is transferred to the consignee or addressee.",
        quote="destination of a freight transportation service means the place specified by the shipper of the property where possession of the property is transferred to the person to whom the property is consigned or addressed by the shipper.",
        def_links=["ETA-123-PROPERTY", "ETA-123-PERSON", "ETA-SCH9-P6-1-FTS"],
    ),
    rule(
        "ETA-SCH9-P6-1-FTS", "Sch. IX, Part VI(1)", "Sch. IX, Part VI", "definition", "the Act",
        "In Schedule IX Part VI, “freight transportation service” has the meaning assigned by section 1 of Part VII of Schedule VI (outside this block).",
        quote="freight transportation service has the meaning assigned by section 1 of Part VII of Schedule VI.",
    ),
    rule(
        "ETA-SCH9-P6-1-LEG", "Sch. IX, Part VI(1)", "Sch. IX, Part VI", "definition", "the Act",
        "In Schedule IX Part VI, “leg” of a journey on a conveyance means a part of the journey beginning where passengers embark/disembark or the conveyance stops for servicing/refuelling and ending at the next such stop.",
        quote="leg of a journey on a conveyance means a part of the journey that begins where passengers embark or disembark the conveyance or where it is stopped to allow for its servicing or refuelling and ends where it is next stopped for any of those purposes.",
    ),
    rule(
        "ETA-SCH9-P6-1-ORIGIN", "Sch. IX, Part VI(1)", "Sch. IX, Part VI", "definition", "the Act",
        "In Schedule IX Part VI, “origin” of a continuous journey has the meaning assigned by section 1 of Part VII of Schedule VI (outside this block).",
        quote="origin of a continuous journey has the meaning assigned by section 1 of Part VII of Schedule VI.",
        def_links=["ETA-SCH9-P6-1-CJ"],
    ),
    rule(
        "ETA-SCH9-P6-1-STOPOVER", "Sch. IX, Part VI(1)", "Sch. IX, Part VI", "definition", "the Act",
        "In Schedule IX Part VI, “stopover” in a continuous journey has the Schedule VI Part VII s. 1 meaning, except it excludes any place outside Canada on a non-air continuous journey of an individual or group with origin and termination in Canada where, at the time the journey begins, the individual or group is not scheduled to be outside Canada for an uninterrupted period of at least 24 hours. Schedule VI Part VII is outside this block.",
        conditions=[
            "carve-out: non-air continuous journey of an individual or group with origin and termination in Canada where, at the time the journey begins, scheduled foreign stay is < 24 uninterrupted hours is not a stopover",
        ],
        quote="stopover , in respect of a continuous journey, has the meaning assigned by section 1 of Part VII of Schedule VI except that it does not include, in the case of a continuous journey of an individual or group of individuals that does not include transportation by air and the origin and termination of which are in Canada, any place outside Canada where, at the time the journey begins, the individual or group is not scheduled to be outside Canada for an uninterrupted period of at least 24 hours during the course of the journey.",
        amounts=[("non_air_stopover_min_hours", 24, 1)],
        def_links=["ETA-123-INDIVIDUAL", "ETA-123-2-CANADA", "ETA-SCH9-P6-1-CJ", "ETA-SCH9-P6-1-ORIGIN", "ETA-SCH9-P6-1-TERM"],
    ),
    rule(
        "ETA-SCH9-P6-1-TERM", "Sch. IX, Part VI(1)", "Sch. IX, Part VI", "definition", "the Act",
        "In Schedule IX Part VI, “termination” of a continuous journey has the meaning assigned by section 1 of Part VII of Schedule VI (outside this block).",
        quote="termination of a continuous journey has the meaning assigned by section 1 of Part VII of Schedule VI.",
        def_links=["ETA-SCH9-P6-1-CJ"],
    ),
    rule(
        "ETA-SCH9-P6-2", "Sch. IX, Part VI(2)", "Sch. IX, Part VI", "definition", "the Act",
        "Passenger transportation service in a continuous journey: made in a province if (a) the ticket/voucher for the first passenger transportation service specifies the origin, that origin is in the province, and the termination and all stopovers are in Canada, or (b) in any other case, the place of negotiation is in the province.",
        conditions=[
            "(a) first ticket/voucher specifies origin in the province AND termination and all stopovers are in Canada",
            "(b) otherwise -> place of negotiation is in the province",
        ],
        quote="A supply of a passenger transportation service that is part of a continuous journey is made in a province if, (a) where the ticket or voucher issued in respect of the passenger transportation service included in the continuous journey that is provided first specifies the origin of the continuous journey, the origin is a place in the province and the termination, and all stopovers, in respect of the continuous journey are in Canada; and (b) in any other case, the place of negotiation of the supply is in the province.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE", "ETA-123-PROVINCE", "ETA-123-2-CANADA", "ETA-SCH9-P6-1-CJ", "ETA-SCH9-P6-1-ORIGIN", "ETA-SCH9-P6-1-TERM", "ETA-SCH9-P6-1-STOPOVER", "ETA-SCH9-P1-1-PON"],
    ),
    rule(
        "ETA-SCH9-P6-3", "Sch. IX, Part VI(3)", "Sch. IX, Part VI", "definition", "the Act",
        "On-board sales of TPP or non-passenger services: where supplied to an individual on board a conveyance in the course of a passenger transportation business and physical possession is transferred or the service is wholly performed on board during a leg beginning in a participating province and ending in a participating province, the supply is made in the participating province where that leg begins.",
        conditions=[
            "sale of TPP or supply of a non-passenger service to an individual on board a conveyance in a passenger transportation business",
            "physical possession transferred or service wholly performed on board during a leg that begins in any participating province and ends in any participating province",
        ],
        quote="Where a supply by way of sale of tangible personal property or a service (other than a passenger transportation service) is made to an individual on board a conveyance in the course of a business of supplying passenger transportation services and physical possession of the property is transferred to the individual, or the service is wholly performed, on board the conveyance during any leg of the journey that begins in any participating province and ends in any participating province, the supply is made in the participating province in which that leg of the journey begins.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SALE", "ETA-123-PERSONAL-PROPERTY", "ETA-123-SERVICE", "ETA-123-INDIVIDUAL", "ETA-123-BUSINESS", "ETA-123-PARTICIPATING-PROV", "ETA-SCH9-P6-1-LEG", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-SCH9-P6-4", "Sch. IX, Part VI(4)", "Sch. IX, Part VI", "definition", "the Act",
        "Ancillary passenger services: baggage transportation or unaccompanied-child supervision supplied by a person in connection with their passenger transportation service is made in the same province as the passenger transportation service.",
        conditions=["supplied by the same person in connection with a passenger transportation service: (a) baggage transport or (b) supervising an unaccompanied child"],
        quote="A supply of any of the following services made by a person in connection with the supply by that person of a passenger transportation service is made in a province if the supply of the passenger transportation service is made in the province: (a) a service of transporting an individual’s baggage; and (b) a service of supervising an unaccompanied child.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE", "ETA-123-PERSON", "ETA-123-INDIVIDUAL", "ETA-123-PROVINCE", "ETA-SCH9-P6-2"],
    ),
    rule(
        "ETA-SCH9-P6-4.1", "Sch. IX, Part VI(4.1)", "Sch. IX, Part VI", "definition", "the Act",
        "Ticketing and reservation services: a supply by a person of a service of issuing, delivering, amending, replacing, or cancelling a ticket, voucher, or reservation for a supply by that same person of a passenger transportation service is made in the province where that passenger transportation service would be made if completed under the agreement.",
        conditions=["service of issuing, delivering, amending, replacing, or cancelling a ticket, voucher, or reservation supplied by a person for a supply by that same person of a passenger transportation service"],
        quote="A supply by a person of a service of issuing, delivering, amending, replacing or cancelling a ticket, voucher or reservation for a supply by that person of a passenger transportation service is made in a province if the supply of the passenger transportation service would, if it were completed in accordance with the agreement for that supply, be made in the province.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE", "ETA-123-PERSON", "ETA-123-PROVINCE", "ETA-SCH9-P6-2"],
    ),
    rule(
        "ETA-SCH9-P6-5", "Sch. IX, Part VI(5)", "Sch. IX, Part VI", "definition", "the Act",
        "Freight transportation services: subject to Part VII (postage), a supply of a freight transportation service is made in a province if the destination of the service is in the province.",
        conditions=["destination of the freight transportation service is in the province"],
        overrides=[
            edge("subjectTo", "Sch. IX, Part VII(2)", "Subject to Part VII",
                 "yields to Part VII postage rules (ss. 2–4) for Canada Post mail delivery"),
            edge("subjectTo", "Sch. IX, Part VII(3)", "Subject to Part VII", ""),
            edge("subjectTo", "Sch. IX, Part VII(4)", "Subject to Part VII", ""),
        ],
        quote="Subject to Part VII, a supply of a freight transportation service is made in a province if the destination of the service is in the province.",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROVINCE", "ETA-SCH9-P6-1-FTS", "ETA-SCH9-P6-1-DEST", "ETA-123-SERVICE"],
    ),

    # Schedule IX, Part VII: Postage
    rule(
        "ETA-SCH9-P7-1-STAMP", "Sch. IX, Part VII(1)", "Sch. IX, Part VII", "definition", "the Act",
        "In Schedule IX Part VII, “postage stamp” means a stamp authorized by Canada Post Corporation as evidence of postage payment, excluding a postage meter impression, a permit imprint, or any 'business reply' indicia or item bearing that indicia.",
        quote="postage stamp means a stamp authorized by the Canada Post Corporation for use as evidence of the payment of postage, but does not include a postage meter impression, a permit imprint or any “business reply” indicia or item bearing that indicia.",
        def_links=["ETA-SCH9-P7-1-IMPRINT"],
    ),
    rule(
        "ETA-SCH9-P7-1-IMPRINT", "Sch. IX, Part VII(1)", "Sch. IX, Part VII", "definition", "the Act",
        "In Schedule IX Part VII, “permit imprint” means indicia authorized exclusively for a person under a Canada Post Corporation agreement as evidence of postage payment, excluding a postage meter impression or any 'business reply' indicia or item bearing that indicia.",
        quote="permit imprint means an indicia the use of which as evidence of the payment of postage exclusively by a person is authorized under an agreement between the Canada Post Corporation and the person, but does not include a postage meter impression or any “business reply” indicia or item bearing that indicia.",
        def_links=["ETA-123-PERSON", "ETA-123-EXCLUSIVE"],
    ),
    rule(
        "ETA-SCH9-P7-2A", "Sch. IX, Part VII(2)", "Sch. IX, Part VII", "definition", "the Act",
        "Supply of postage stamps and postage-paid items: a supply of a postage stamp or postage-paid card, package, or similar item (other than an item bearing a 'business reply' indicia) authorized by Canada Post Corporation is made in a province if the supplier delivers the stamp or item in the province to the recipient.",
        conditions=[
            "postage stamp or postage-paid card, package, or similar item (other than one bearing a 'business reply' indicia) authorized by Canada Post Corporation",
            "supplier delivers the stamp or item in the province to the recipient",
        ],
        quote="A supply of a postage stamp or a postage-paid card, package or similar item (other than an item bearing a “business reply” indicia) that is authorized by the Canada Post Corporation is made in a province if the supplier delivers the stamp or item in the province to the recipient of the supply",
        def_links=["ETA-123-SUPPLY", "ETA-SCH9-P7-1-STAMP", "ETA-123-PROVINCE", "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-SCH9-P2-3"],
    ),
    rule(
        "ETA-SCH9-P7-2B", "Sch. IX, Part VII(2)", "Sch. IX, Part VII", "definition", "the Act",
        "Mail delivery service evidenced by a postage stamp or postage-paid item: where such a stamp or item delivered in a province is used as evidence of payment of postage for a mail delivery service, the supply of the mail delivery service is made in that province, UNLESS (a) made pursuant to a bill of lading, or (b) consideration for the service is $5 or more and the address to which the mail is sent is not in a participating province.",
        conditions=[
            "stamp or postage-paid item delivered in the province is used as evidence of payment of postage for a mail delivery service",
            "exception (service only): does not apply if (a) made pursuant to a bill of lading, OR (b) consideration for the mail delivery service >= $5 and destination address is not in a participating province",
        ],
        quote="where the stamp or item is used as evidence of the payment of postage for a mail delivery service, the supply of the service is made in that province, unless (a) the supply of the service is made pursuant to a bill of lading; or (b) the consideration for the supply of the service is $5 or more and the address to which the mail is sent is not in a participating province.",
        amounts=[("postage_non_part_threshold_dollars", 5, 1)],
        def_links=["ETA-123-SUPPLY", "ETA-SCH9-P7-1-STAMP", "ETA-SCH9-P7-2A", "ETA-123-PROVINCE", "ETA-123-SERVICE", "ETA-123-CONSIDERATION", "ETA-123-PARTICIPATING-PROV"],
    ),
    rule(
        "ETA-SCH9-P7-3", "Sch. IX, Part VII(3)", "Sch. IX, Part VII", "definition", "the Act",
        "Postage meter impressions: a Canada Post mail delivery service evidenced by a postage meter impression is made in the province where the meter is ordinarily located when the recipient pays Canada Post for that postage, unless made pursuant to a bill of lading.",
        conditions=["not made pursuant to a bill of lading"],
        quote="Where the payment of postage for a mail delivery service supplied by the Canada Post Corporation is evidenced by a postage meter impression printed by a meter, the supply of the service is made in a province if the ordinary location of the meter, as determined at the time the recipient of the supply pays an amount to the Corporation for the purpose of paying that postage, is in the province, unless the supply is made pursuant to a bill of lading.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE", "ETA-123-PROVINCE", "ETA-123-RECIPIENT", "ETA-123-AMOUNT", "ETA-SCH9-P1-4"],
    ),
    rule(
        "ETA-SCH9-P7-4", "Sch. IX, Part VII(4)", "Sch. IX, Part VII", "definition", "the Act",
        "Permit imprints: a Canada Post mail delivery service (not under a bill of lading) evidenced by a permit imprint is made in the province where the recipient deposits the mail with Canada Post under the permit-imprint agreement.",
        conditions=["otherwise than pursuant to a bill of lading"],
        quote="Where the payment of postage for a mail delivery service supplied by the Canada Post Corporation otherwise than pursuant to a bill of lading is evidenced by a permit imprint, the supply of the service is made in the province in which the recipient of the supply deposits the mail with the Corporation in accordance with the agreement between the recipient and the Corporation authorizing the use of the permit imprint.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE", "ETA-123-PROVINCE", "ETA-123-RECIPIENT", "ETA-SCH9-P7-1-IMPRINT"],
    ),

    # Schedule IX, Part VIII: Telecommunication Services
    rule(
        "ETA-SCH9-P8-1", "Sch. IX, Part VIII(1)", "Sch. IX, Part VIII", "definition", "the Act",
        "In Schedule IX Part VIII, “billing location” for a telecommunication service supplied to a recipient is in a province if (a) consideration paid or payable for the service is charged or applied to an account that the recipient has with a person carrying on the business of supplying telecommunication services and the account relates to telecommunications facilities that are used or are available for use by the recipient to obtain telecommunication services and all of which are ordinarily located in the province, or (b) in any other case, the telecommunications facility used to initiate the service is located in the province.",
        conditions=[
            "(a) consideration paid or payable is charged or applied to recipient's account with a telecom supplier relating to telecommunications facilities used or available for use by recipient to obtain telecom services, all of which are ordinarily located in the province",
            "(b) in any other case -> telecommunications facility used to initiate the service is located in the province",
        ],
        quote="For the purposes of this Part, the billing location for a telecommunication service supplied to a recipient is in a province if,",
        def_links=["ETA-123-TELECOM-SERVICE", "ETA-123-TELECOM-FACILITY", "ETA-123-SUPPLY", "ETA-123-RECIPIENT", "ETA-123-PROVINCE", "ETA-123-CONSIDERATION", "ETA-123-PERSON", "ETA-123-BUSINESS", "ETA-SCH9-P1-4", "ETA-123-SERVICE"],
    ),
    rule(
        "ETA-SCH9-P8-2", "Sch. IX, Part VIII(2)", "Sch. IX, Part VIII", "definition", "the Act",
        "General place-of-supply rule for telecommunication services (other than a s. 3 sole-access channel): (a) making facilities available -> in the province where all facilities are ordinarily located, or else where the invoice is sent; (b) any other telecom service -> in the province if (i) emitted AND received in the province, (ii) emitted OR received in the province AND billing location is in the province, or (iii) emitted in the province, received outside, and billing location is not in a province in which the telecommunication is emitted or received.",
        conditions=[
            "other than a telecommunication service referred to in Part VIII s. 3",
            "(a) making facilities available: (i) all ordinarily located in the province, OR (ii) invoice sent to an address in the province",
            "(b) other telecom service: (i) emitted and received in the province, (ii) emitted or received in the province AND billing location in the province, OR (iii) emitted in the province, received outside, and billing location not in a province where emitted or received",
        ],
        overrides=[
            edge("exception", "Sch. IX, Part VIII(3)", "other than a service referred to in section 3",
                 "defers sole-access telecommunications channels to Part VIII s. 3"),
        ],
        quote="A supply of a telecommunication service (other than a service referred to in section 3) is made in a province if,",
        def_links=["ETA-123-SUPPLY", "ETA-123-TELECOM-SERVICE", "ETA-123-TELECOM-FACILITY", "ETA-123-PROVINCE", "ETA-123-INVOICE", "ETA-SCH9-P8-1", "ETA-SCH9-P8-3", "ETA-SCH9-P1-4", "ETA-123-SERVICE"],
    ),
    rule(
        "ETA-SCH9-P8-3", "Sch. IX, Part VIII(3)", "Sch. IX, Part VIII", "definition", "the Act",
        "Sole-access telecommunications channel: granting sole access to a telecommunications channel (within s. 136.4) is made in a province if deemed under s. 136.4 to be made in that province. Section 136.4 is outside this block.",
        quote="A supply of a telecommunication service of granting to the recipient of the supply sole access to a telecommunications channel, within the meaning assigned by section 136.4 of the Act, is made in a province if the supply is deemed under that section to be made in the province.",
        def_links=["ETA-123-SUPPLY", "ETA-123-TELECOM-SERVICE", "ETA-123-RECIPIENT", "ETA-123-PROVINCE", "ETA-123-SERVICE"],
    ),

    # Schedule IX, Part IX: Deemed Supplies and Prescribed Supplies
    rule(
        "ETA-SCH9-P9-1", "Sch. IX, Part IX(1)", "Sch. IX, Part IX", "definition", "the Act",
        "Deemed property supplies under listed Part IX sections: notwithstanding any other Part of Schedule IX, a supply of property deemed made or received at any time under ss. 129, 129.1, 171, 171.1, 172, 183(1)/(4), 184(1)/(3), 196.1, or 268 is made where the property is situated at that time. Those listed deeming sections are outside this block.",
        overrides=[
            edge("notwithstanding", "Sch. IX, Part II(1)", "Notwithstanding any other Part of this Schedule",
                 "overrides all other Schedule IX Parts for listed statutory deemed property supplies"),
            edge("notwithstanding", "Sch. IX, Part II(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part II(4)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part III(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part III(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part IV(1)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VII(2)", "Notwithstanding any other Part of this Schedule", ""),
        ],
        quote="Notwithstanding any other Part of this Schedule, a supply of property that is deemed under any of sections 129, 129.1, 171, 171.1 and 172, subsections 183(1) and (4) and 184(1) and (3) and sections 196.1 and 268 of the Act to have been made or received at any time is made where the property is situated at that time.",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-SCH9-P9-2", "Sch. IX, Part IX(2)", "Sch. IX, Part IX", "definition", "the Act",
        "Supplies deemed in a province under Part IX or regulations: notwithstanding any other Part of Schedule IX, a supply of property or a service is made in a province if deemed under Part IX or regulations made under Part IX to be made in the province. Regulations are outside this block.",
        overrides=[
            edge("notwithstanding", "Sch. IX, Part II(1)", "Notwithstanding any other Part of this Schedule",
                 "overrides all other Schedule IX Parts whenever Part IX or Part IX regulations deem a provincial place of supply"),
            edge("notwithstanding", "Sch. IX, Part II(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part II(4)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part III(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part III(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part IV(1)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part IV(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part IV(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part V(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part V(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(4)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(4.1)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(5)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VII(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VII(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VII(4)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VIII(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VIII(3)", "Notwithstanding any other Part of this Schedule", ""),
        ],
        quote="Notwithstanding any other Part of this Schedule, a supply of property or a service is made in a province if the supply is deemed under Part IX of the Act or regulations made under that Part to be made in the province.",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-PROVINCE"],
    ),
    rule(
        "ETA-SCH9-P9-3", "Sch. IX, Part IX(3)", "Sch. IX, Part IX", "definition", "the Act",
        "Prescribed supplies in a province: notwithstanding any other Part of Schedule IX, a supply of property or a service is made in a province if prescribed to be made in the province. Prescribed rules in the Regulations are outside this block.",
        overrides=[
            edge("notwithstanding", "Sch. IX, Part II(1)", "Notwithstanding any other Part of this Schedule",
                 "overrides all other Schedule IX Parts for prescribed provincial supplies"),
            edge("notwithstanding", "Sch. IX, Part II(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part II(4)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part III(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part III(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part IV(1)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part IV(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part IV(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part V(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part V(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(4)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(4.1)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VI(5)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VII(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VII(3)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VII(4)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VIII(2)", "Notwithstanding any other Part of this Schedule", ""),
            edge("notwithstanding", "Sch. IX, Part VIII(3)", "Notwithstanding any other Part of this Schedule", ""),
        ],
        quote="Notwithstanding any other Part of this Schedule, a supply of property or a service is made in a province if the supply is prescribed to be made in the province.",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-PROVINCE", "ETA-123-PRESCRIBED"],
    ),

    # =====================================================================
    # Part D: Division II Charging, Rates, Rounding & Small Supplier (11 rules)
    # =====================================================================
    rule(
        "ETA-165-1", "165(1)", "165", "duty", "every recipient of a taxable supply made in Canada",
        "Federal GST imposition: subject to Part IX, every recipient of a taxable supply made in Canada shall pay to Her Majesty in right of Canada tax calculated at 5% on the value of the consideration for the supply (typed formula variable `consideration` represents the value of the consideration).",
        conditions=["taxable supply made in Canada (determined under ss. 142–143)"],
        overrides=[
            edge("subjectTo", "Part IX", "Subject to this Part",
                 "yields to zero-rating (s. 165(3)), small-supplier exclusion (s. 166), elections (ss. 167, 167.11), goodwill/convention exclusions (ss. 167.1, 167.2), and other Part IX relieving rules"),
        ],
        quote="Subject to this Part, every recipient of a taxable supply made in Canada shall pay to Her Majesty in right of Canada tax in respect of the supply calculated at the rate of 5% on the value of the consideration for the supply.",
        formula=rate("5/100", var("consideration")),
        amounts=[("gst_rate", 5, 100)],
        def_links=["ETA-123-RECIPIENT", "ETA-123-TAXABLE-SUPPLY", "ETA-123-TAX", "ETA-123-CONSIDERATION", "ETA-123-2-CANADA", "ETA-142-1", "ETA-143-1", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-165-2", "165(2)", "165", "duty", "every recipient of a taxable supply made in a participating province",
        "Provincial HST component: subject to Part IX, every recipient of a taxable supply made in a participating province shall pay to Her Majesty in right of Canada, in addition to the 5% tax under s. 165(1), tax calculated at the tax rate for that province on the value of the consideration for the supply.",
        conditions=["taxable supply made in a participating province (determined under s. 144.1 and Schedule IX)"],
        overrides=[
            edge("subjectTo", "Part IX", "Subject to this Part",
                 "yields to offshore exclusion (s. 165(4)), zero-rating (s. 165(3)), and other Part IX relieving rules"),
        ],
        quote="Subject to this Part, every recipient of a taxable supply made in a participating province shall pay to Her Majesty in right of Canada, in addition to the tax imposed by subsection (1), tax in respect of the supply calculated at the tax rate for that province on the value of the consideration for the supply.",
        formula=mul(var("provRate"), var("consideration")),
        def_links=["ETA-123-RECIPIENT", "ETA-123-TAXABLE-SUPPLY", "ETA-123-PARTICIPATING-PROV", "ETA-123-TAX", "ETA-123-TAX-RATE", "ETA-123-CONSIDERATION", "ETA-144.1", "ETA-SCH8", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-165-3", "165(3)", "165", "definition", "the Act",
        "Zero-rated supply rate: the tax rate in respect of a taxable supply that is a zero-rated supply (Schedule VI, outside this block) is 0%. Note: FR 'Le taux de la taxe relative à une fourniture détaxée est nul' confirms this is not the s. 123(1) participating-province 'tax rate' ('taux de taxe').",
        conditions=["taxable supply is a zero-rated supply (included in Schedule VI)"],
        overrides=[
            edge("exception", "165(1)", "The tax rate in respect of a taxable supply that is a zero-rated supply is 0%.",
                 "replaces the 5% federal GST rate with 0% for zero-rated supplies"),
            edge("exception", "165(2)", "The tax rate in respect of a taxable supply that is a zero-rated supply is 0%.",
                 "replaces the provincial HST component rate with 0% for zero-rated supplies"),
        ],
        quote="The tax rate in respect of a taxable supply that is a zero-rated supply is 0%.",
        formula=lit(0),
        amounts=[("zero_rated_rate", 0, 1)],
        def_links=["ETA-123-TAXABLE-SUPPLY", "ETA-123-ZERO-RATED", "ETA-123-SUPPLY", "ETA-123-TAX"],
    ),
    rule(
        "ETA-165-4", "165(4)", "165", "applicationGate", "the Act",
        "Offshore-area non-application of provincial HST: s. 165(2) does not apply to a supply of property or a service made in the Nova Scotia offshore area or the Newfoundland offshore area unless the supplier makes the supply in the course of an offshore activity or the recipient acquires the property or service for consumption, use, or supply in the course of an offshore activity.",
        conditions=[
            "supply of property or a service made in the Nova Scotia offshore area or the Newfoundland offshore area",
            "s. 165(2) does apply where the supplier makes the supply in the course of an offshore activity, or the recipient acquires the property or service for consumption, use, or supply in the course of an offshore activity",
        ],
        overrides=[
            edge("exception", "165(2)",
                 "Subsection (2) does not apply to a supply of property or a service made in the Nova Scotia offshore area or the Newfoundland offshore area",
                 "disapplies the s. 165(2) provincial HST component for non-offshore-activity supplies in NS/NL offshore areas"),
        ],
        quote="Subsection (2) does not apply to a supply of property or a service made in the Nova Scotia offshore area or the Newfoundland offshore area unless the supplier makes the supply in the course of an offshore activity or the recipient of the supply acquires the property or service for consumption, use or supply in the course of an offshore activity.",
        def_links=[
            "ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE",
            "ETA-123-NS-OFFSHORE", "ETA-123-NL-OFFSHORE", "ETA-123-SUPPLIER",
            "ETA-123-OFFSHORE-ACTIVITY", "ETA-123-RECIPIENT",
        ],
    ),
    rule(
        "ETA-165.1-1A", "165.1(1)", "165.1", "definition", "the Act",
        "Pay telephones (deposit <= $0.25): where consideration for a telecommunication service is paid by depositing coins in a coin-operated telephone and the amount deposited does not exceed $0.25, the tax payable is $0.",
        conditions=[
            "consideration for a supply of a telecommunication service is paid by depositing coins in a coin-operated telephone",
            "amount deposited for the supply <= $0.25",
        ],
        overrides=[
            edge("exception", "165(1)", "the tax payable in respect of the supply is equal to (a) zero where the amount deposited for the supply does not exceed $0.25;",
                 "eliminates GST on coin-operated telephone calls of $0.25 or less"),
            edge("exception", "165(2)", "the tax payable in respect of the supply is equal to (a) zero where the amount deposited for the supply does not exceed $0.25;",
                 "eliminates provincial HST on coin-operated telephone calls of $0.25 or less"),
        ],
        quote="Where the consideration for a supply of a telecommunication service is paid by depositing coins in a coin-operated telephone, the tax payable in respect of the supply is equal to (a) zero where the amount deposited for the supply does not exceed $0.25;",
        formula=lit(0),
        amounts=[("payphone_zero_threshold_dollars", 25, 100)],
        def_links=["ETA-123-CONSIDERATION", "ETA-123-SUPPLY", "ETA-123-TELECOM-SERVICE", "ETA-123-AMOUNT", "ETA-123-TAX", "ETA-123-SERVICE"],
    ),
    rule(
        "ETA-165.1-1B", "165.1(1)", "165.1", "definition", "the Act",
        "Pay telephones (deposit > $0.25): where coins deposited in a coin-operated telephone exceed $0.25, tax payable is the total of ss. 165(1) and (2) amounts, rounded to the nearest $0.05 (fractions < $0.025: EN 'may be disregarded' [permissive] vs FR 'il n'est pas tenu compte' [mandatory] — recorded bilingual contestable point; fractions >= $0.025 deemed $0.05 in both versions). The typed formula computes the unrounded combined tax; nearest-$0.05 rounding has no Expr operator and is recorded in conditions and amounts.",
        conditions=[
            "consideration for a supply of a telecommunication service is paid by depositing coins in a coin-operated telephone",
            "amount deposited > $0.25",
            "rounding: fractional remainder of a $0.05 multiple < $0.025 EN 'may be disregarded' / FR 'il n'est pas tenu compte' (bilingual divergence noted); >= $0.025 deemed $0.05",
        ],
        overrides=[
            edge("exception", "165(1)", "except that where that total is equal to a multiple of $0.05 plus a fraction of $0.05",
                 "displaces exact s. 165(1) federal GST with nickel-rounded pay-telephone tax"),
            edge("exception", "165(2)", "except that where that total is equal to a multiple of $0.05 plus a fraction of $0.05",
                 "displaces exact s. 165(2) provincial HST with nickel-rounded pay-telephone tax"),
            edge("deeming", "fraction of $0.05 equal to or greater than $0.025 on pay-telephone tax",
                 "if equal to or greater than $0.025, shall be deemed, for the purposes of this Part, to be an amount equal to $0.05",
                 "rounds pay-telephone tax upward to the next nickel at the $0.025 midpoint"),
        ],
        quote="(b) in any other case, the total of the amounts computed in accordance with subsections 165(1) and (2), except that where that total is equal to a multiple of $0.05 plus a fraction of $0.05, the fraction (i) if less than $0.025, may be disregarded for the purposes of this Part, and (ii) if equal to or greater than $0.025, shall be deemed, for the purposes of this Part, to be an amount equal to $0.05.",
        formula=add(rate("5/100", var("consideration")), mul(var("provRate"), var("consideration"))),
        amounts=[
            ("payphone_rounding_unit_dollars", 5, 100),
            ("payphone_rounding_midpoint_dollars", 25, 1000),
            ("gst_rate", 5, 100),
        ],
        def_links=["ETA-123-CONSIDERATION", "ETA-123-SUPPLY", "ETA-123-TELECOM-SERVICE", "ETA-123-AMOUNT", "ETA-123-TAX", "ETA-123-TAX-RATE", "ETA-123-SERVICE"],
    ),
    rule(
        "ETA-165.1-2", "165.1(2)", "165.1", "definition", "the Act",
        "Mechanical single-coin devices (<= $0.25): where consideration for TPP or a service is paid by depositing a single coin in a mechanical coin-operated device designed to accept only a single coin of $0.25 or less and the TPP is dispensed or service rendered through operating the device, tax payable is $0.",
        conditions=[
            "consideration for TPP or a service paid by depositing a single coin in a mechanical coin-operated device",
            "device is designed to accept only a single coin of $0.25 or less as total consideration",
            "TPP is dispensed from or service is rendered through operation of the device",
        ],
        overrides=[
            edge("exception", "165(1)", "the tax payable in respect of the supply is equal to zero.",
                 "sets GST to zero for single-coin <= $0.25 mechanical vending/coin-operated devices"),
            edge("exception", "165(2)", "the tax payable in respect of the supply is equal to zero.",
                 "sets provincial HST to zero for single-coin <= $0.25 mechanical devices"),
        ],
        quote="Where the consideration for a supply of tangible personal property or a service is paid by depositing a single coin in a mechanical coin-operated device that is designed to accept only a single coin of twenty-five cents or less as the total consideration for the supply and the tangible personal property is dispensed from the device or the service is rendered through the operation of the device, the tax payable in respect of the supply is equal to zero.",
        formula=lit(0),
        amounts=[("coin_device_max_dollars", 25, 100)],
        def_links=["ETA-123-CONSIDERATION", "ETA-123-SUPPLY", "ETA-123-PERSONAL-PROPERTY", "ETA-123-SERVICE", "ETA-123-TAX", "ETA-165.1-3", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-165.1-3", "165.1(3)", "165.1", "definition", "the Act",
        "Right to use a single-coin mechanical device: for s. 165.1(2), a supply of a right to use such a device is deemed to be a supply of a service rendered through the operation of the device.",
        overrides=[
            edge("deeming", "supply of right to use mechanical coin-operated device as service rendered for s. 165.1(2)",
                 "a supply of a right to use a device described in that subsection is deemed to be a supply of a service rendered through the operation of the device",
                 "extends the s. 165.1(2) $0 tax rule to rights to use coin-operated devices"),
        ],
        quote="For the purpose of subsection (2), a supply of a right to use a device described in that subsection is deemed to be a supply of a service rendered through the operation of the device.",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE"],
    ),
    rule(
        "ETA-165.2-1", "165.2(1)", "165.2", "permission", "a supplier or recipient",
        "Calculation of tax on several supplies: where two or more taxable supplies are included in one invoice, receipt, or agreement and taxed under s. 165 at the same rate or rates, tax calculated on the consideration for those supplies that is included in the invoice, receipt, or agreement may be calculated on the total of that consideration (`totalRate` is the common rate or sum of rates under s. 165; `totalConsideration` is the total included consideration).",
        conditions=[
            "two or more taxable supplies are included in an invoice, receipt, or agreement",
            "tax under s. 165 is imposed on each supply at the same rate or rates",
            "base is limited to the consideration for those supplies that is included in the invoice, receipt, or agreement",
        ],
        quote="Where two or more taxable supplies are included in an invoice, receipt or agreement and tax under section 165 is imposed in respect of each of those supplies at the same rate or rates, the tax payable in respect of those supplies, calculated on the consideration for those supplies that is included in the invoice, receipt or agreement, may be calculated on the total of that consideration.",
        formula=mul(var("totalRate"), var("totalConsideration")),
        def_links=["ETA-123-TAXABLE-SUPPLY", "ETA-123-SUPPLY", "ETA-123-INVOICE", "ETA-123-TAX", "ETA-123-CONSIDERATION"],
    ),
    rule(
        "ETA-165.2-2", "165.2(2)", "165.2", "definition", "the Act",
        "Half-cent rounding of Division II tax: where tax payable under Division II on one or more supplies in an invoice, receipt, or agreement includes a fraction of a cent, (a) a fraction < $0.005 (EN 'may be disregarded' [permissive] vs FR 'il n'est pas tenu compte' [mandatory] — recorded bilingual contestable point), and (b) a fraction >= $0.005 is deemed to be $0.01 (one cent) in both versions. Carried in prose because Expr has no nearest-cent rounding operator.",
        conditions=[
            "tax payable under Division II on one or more supplies in an invoice, receipt, or agreement includes a fraction of a cent",
            "(a) fraction < half a cent ($0.005) -> EN 'may be disregarded' / FR 'il n'est pas tenu compte' (bilingual divergence noted)",
            "(b) fraction >= half a cent ($0.005) -> deemed equal to one cent ($0.01)",
        ],
        overrides=[
            edge("deeming", "fraction of a cent equal to or greater than half a cent on Division II tax",
                 "if equal to or greater than half of a cent, shall be deemed, for the purposes of this Part, to be an amount equal to one cent",
                 "rounds Division II tax upward to the next cent at the half-cent midpoint"),
        ],
        quote="Where tax that is at any time payable under this Division in respect of one or more supplies included in an invoice, receipt or agreement is an amount that includes a fraction of a cent, the fraction (a) if less than half of a cent, may be disregarded for the purposes of this Part; and (b) if equal to or greater than half of a cent, shall be deemed, for the purposes of this Part, to be an amount equal to one cent.",
        amounts=[("cent_rounding_midpoint_dollars", 1, 200), ("cent_rounding_unit_dollars", 1, 100)],
        def_links=["ETA-123-TAX", "ETA-123-SUPPLY", "ETA-123-INVOICE", "ETA-123-AMOUNT"],
    ),
    rule(
        "ETA-166", "166", "166", "exemption", "a recipient of a taxable supply made by a non-registrant small supplier",
        "Small-supplier non-registrant exclusion: consideration (or part) becoming due or paid early at a time when the person is a small supplier who is not a registrant is excluded from calculating tax payable, EXCEPT for (a) a sale of real property, (b) a sale of capital personal property by a municipality, or (c) a sale of capital designated municipal property by a person designated as a municipality for s. 259 (s. 259 is outside this block). Bilingual note: EN tests both small-supplier and non-registrant status at due/payment time; FR attaches small-supplier status to making the supply and non-registration to due/payment time.",
        conditions=[
            "consideration or part becomes due, or is paid before becoming due, at a time when the person is a small supplier who is not a registrant (EN; FR timing nuance noted)",
            "carve-outs (exclusion does NOT apply): (a) sale of real property, (b) sale of capital personal property by a municipality, or (c) sale of capital designated municipal property by a s. 259 designated municipality",
        ],
        overrides=[
            edge("exception", "165(1)",
                 "that consideration or part, as the case may be, shall not be included in calculating the tax payable in respect of the supply",
                 "excludes non-registrant small-supplier consideration from federal GST base (subject to 3 carve-outs)"),
            edge("exception", "165(2)",
                 "that consideration or part, as the case may be, shall not be included in calculating the tax payable in respect of the supply",
                 "excludes non-registrant small-supplier consideration from provincial HST base (subject to 3 carve-outs)"),
        ],
        quote="If a person makes a taxable supply and the consideration or a part of it for the supply becomes due, or is paid before it becomes due, at a time when the person is a small supplier who is not a registrant, that consideration or part, as the case may be, shall not be included in calculating the tax payable in respect of the supply except if the supply is",
        def_links=["ETA-123-PERSON", "ETA-123-TAXABLE-SUPPLY", "ETA-123-CONSIDERATION", "ETA-123-SMALL-SUPPLIER", "ETA-123-REGISTRANT", "ETA-123-TAX", "ETA-123-SALE", "ETA-123-REAL-PROPERTY", "ETA-123-PERSONAL-PROPERTY", "ETA-123-MUNICIPALITY", "ETA-123-CAPITAL-PROPERTY", "ETA-123-DESIG-MUNI-PROP", "ETA-123-PROPERTY", "ETA-123-SUPPLY"],
    ),

    # =====================================================================
    # Part E: Business Assets, Goodwill, Foreign Banks, Conventions (19 rules)
    # =====================================================================
    rule(
        "ETA-167-1A", "167(1)", "167", "definition", "the Act",
        "For the purposes of Part IX, supply of business assets — separate-supply deeming: where a supplier supplies a business or part of a business and the recipient acquires ownership, possession, or use of all or substantially all property reasonably necessary to carry it on as a business, the supplier is deemed to make a separate supply of each property and service for the part of consideration reasonably attributable to it (FR 'imputable', without reasonableness qualifier).",
        conditions=[
            "supplier makes a supply of a business or part of a business established or carried on by the supplier (or acquired from another who established/carried it on)",
            "under the agreement, recipient acquires ownership, possession, or use of all or substantially all property reasonably necessary to carry on the business or part as a business",
        ],
        overrides=[
            edge("deeming", "separate supply of each property and service transferred in a business-asset sale",
                 "the supplier shall be deemed to have made a separate supply of each property and service that is supplied under the agreement for consideration equal to that part of the consideration for the supply of the business or part that can reasonably be attributed to that property or service",
                 "breaks a lump-sum business sale into individual asset/service supplies for Part IX"),
        ],
        quote="Where a supplier makes a supply of a business or part of a business that was established or carried on by the supplier or that was established or carried on by another person and acquired by the supplier, and, under the agreement for the supply, the recipient is acquiring ownership, possession or use of all or substantially all of the property that can reasonably be regarded as being necessary for the recipient to be capable of carrying on the business or part as a business, (a) for the purposes of this Part, the supplier shall be deemed to have made a separate supply of each property and service that is supplied under the agreement",
        def_links=["ETA-123-SUPPLIER", "ETA-123-SUPPLY", "ETA-123-BUSINESS", "ETA-123-PERSON", "ETA-123-RECIPIENT", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-CONSIDERATION"],
    ),
    rule(
        "ETA-167-1B", "167(1)", "167", "permission", "the supplier and the recipient",
        "Joint election for business-asset supply: under a qualifying s. 167(1) supply of a business or part, the supplier and recipient may jointly elect in prescribed form containing prescribed information to have s. 167(1.1) apply, EXCEPT where the supplier is a registrant and the recipient is not a registrant.",
        conditions=[
            "qualifying s. 167(1) supply of a business or part",
            "carve-out: not available where supplier is a registrant and recipient is not a registrant",
            "joint election in prescribed form containing prescribed information",
        ],
        quote="(b) except where the supplier is a registrant and the recipient is not a registrant, the supplier and the recipient may make a joint election in prescribed form containing prescribed information to have subsection (1.1) apply to those supplies.",
        def_links=["ETA-123-SUPPLIER", "ETA-123-REGISTRANT", "ETA-123-RECIPIENT", "ETA-123-PRESCRIBED", "ETA-123-SUPPLY", "ETA-123-BUSINESS", "ETA-123-CONSIDERATION", "ETA-123-PERSON", "ETA-123-PROPERTY", "ETA-123-SERVICE"],
    ),
    rule(
        "ETA-167-1.1", "167(1.1)", "167", "exemption", "the recipient of a business-asset supply under a s. 167(1) joint election",
        "Effect of s. 167(1) joint election: where a supplier and recipient make a joint election under s. 167(1) and the recipient, if a registrant, files the election with the Minister by the Division V return due date for the recipient's first reporting period in which tax would otherwise become payable (or a later day the Minister may determine on application of the recipient): (a) no tax is payable on supplies under the agreement EXCEPT (i) a taxable service to be rendered by the supplier, (ii) a taxable lease/licence/similar arrangement of property, and (iii) if recipient is not a registrant, a taxable sale of real property; and (b) for the purposes of Part IX, for property that was capital property of the supplier being acquired for use as capital property of the recipient, the recipient is deemed to acquire it for use exclusively in commercial activities (if but for s. 167(1.1) tax would have been payable) or exclusively in non-commercial activities (if notwithstanding s. 167(1.1) tax would not have been payable).",
        conditions=[
            "joint election made under s. 167(1) (see ETA-167-1B)",
            "if recipient is a registrant, recipient files election with Minister by Division V return due date for first reporting period in which tax would otherwise become payable (or later day Minister may determine on application of the recipient)",
            "carve-outs where tax remains payable: (a)(i) taxable service to be rendered by supplier, (a)(ii) taxable lease/licence/similar arrangement, (a)(iii) taxable sale of real property if recipient is not a registrant",
            "(b) capital-property preconditions: property was capital property of supplier AND is being acquired by recipient for use as capital property of recipient",
            "(b)(i) commercial-use deeming applies where, but for s. 167(1.1), tax would have been payable by recipient; (b)(ii) non-commercial-use deeming applies where, notwithstanding s. 167(1.1), tax would not have been payable",
        ],
        overrides=[
            edge("exception", "165(1)", "no tax is payable in respect of a supply of any property or service made under the agreement",
                 "relieves GST on qualifying business-asset transfers under a s. 167(1) election (subject to 3 carve-outs)"),
            edge("exception", "165(2)", "no tax is payable in respect of a supply of any property or service made under the agreement",
                 "relieves provincial HST on qualifying business-asset transfers under a s. 167(1) election"),
            edge("deeming", "exclusive commercial use of capital property on which tax would otherwise have been payable",
                 "the recipient shall be deemed to have so acquired the property for use exclusively in the course of commercial activities of the recipient",
                 "sets post-acquisition commercial-use baseline for transferred capital property under s. 167(1.1)(b)(i)"),
            edge("deeming", "exclusive non-commercial use of otherwise-untaxed capital property under s. 167(1.1)(b)(ii)",
                 "the recipient shall be deemed to have so acquired the property for use exclusively in activities of the recipient that are not commercial activities",
                 "sets post-acquisition non-commercial baseline where no tax would have been payable anyway"),
        ],
        quote="Where a supplier and a recipient make a joint election under subsection (1) in respect of a supply of a business or part of a business and the recipient, if a registrant, files the election with the Minister not later than the day on or before which the return under Division V is required to be filed for the recipient’s first reporting period in which tax would, but for this subsection, have become payable",
        def_links=[
            "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-123-BUSINESS", "ETA-123-REGISTRANT",
            "ETA-123-MINISTER", "ETA-123-REPORTING-PERIOD", "ETA-123-EXCLUSIVE",
            "ETA-123-TAX", "ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE",
            "ETA-123-TAXABLE-SUPPLY", "ETA-123-SALE", "ETA-123-REAL-PROPERTY",
            "ETA-123-CAPITAL-PROPERTY", "ETA-123-COMMERCIAL-ACTIVITY",
        ],
    ),
    rule(
        "ETA-167-2", "167(2)", "167", "exemption", "a registrant beneficiary receiving business assets from a deceased individual's estate",
        "Supply of business assets of a deceased individual: where (a) immediately before death an individual held property for a business carried on by the individual immediately before death (FR 'une entreprise qu'il exploitait alors' fixes the narrower shared meaning), (b) estate supplies it under will or succession laws to an individual beneficiary who is a registrant, (c) beneficiary receives it for commercial activities, and (d) estate and beneficiary jointly elect, no tax is payable and beneficiary is deemed to acquire the property exclusively for commercial activities.",
        conditions=[
            "(a) immediately before death, deceased individual held property for consumption, use, or supply in a business carried on by the individual immediately before death",
            "(b) estate supplies property under will or succession law to an individual beneficiary who is a registrant",
            "(c) property is received for consumption, use, or supply in commercial activities of the beneficiary",
            "(d) estate and beneficiary jointly elect under s. 167(2)",
        ],
        overrides=[
            edge("exception", "165(1)", "no tax is payable in respect of the supply",
                 "relieves GST on elected estate business-asset transfers to registrant beneficiaries"),
            edge("exception", "165(2)", "no tax is payable in respect of the supply",
                 "relieves provincial HST on elected estate business-asset transfers"),
            edge("deeming", "exclusive commercial use of inherited business property under s. 167(2)",
                 "the other individual shall, for the purposes of this Part, be deemed to have acquired the property for use exclusively in commercial activities of the individual",
                 "deems inherited business assets acquired exclusively for commercial activities"),
        ],
        quote="Where (a) immediately before death, an individual held property for consumption, use or supply in the course of a business carried on immediately before the individual’s death,",
        def_links=[
            "ETA-123-INDIVIDUAL", "ETA-123-PROPERTY", "ETA-123-SUPPLY", "ETA-123-BUSINESS", "ETA-123-REGISTRANT",
            "ETA-123-COMMERCIAL-ACTIVITY", "ETA-123-EXCLUSIVE", "ETA-123-TAX",
        ],
    ),
    rule(
        "ETA-167.1", "167.1", "167.1", "exemption", "the recipient of a business supply including goodwill",
        "Goodwill exclusion: for Part IX, where a supplier supplies a business or part of a business, the recipient acquires ownership, possession, or use of all or substantially all property reasonably necessary to carry it on as a business, and part of the consideration can reasonably be attributed to goodwill (FR 'est imputable'), that goodwill consideration is excluded from calculating tax payable.",
        conditions=[
            "supply of a business or part of a business established or carried on by supplier (or acquired from another who established/carried it on)",
            "recipient acquires ownership, possession, or use of all or substantially all property reasonably necessary to carry on the business or part as a business",
            "part of consideration is reasonably attributable to goodwill of the business or part",
        ],
        overrides=[
            edge("exception", "165(1)", "that part of the consideration shall not be included in calculating the tax payable in respect of the supply",
                 "excludes business goodwill from federal GST calculation"),
            edge("exception", "165(2)", "that part of the consideration shall not be included in calculating the tax payable in respect of the supply",
                 "excludes business goodwill from provincial HST calculation"),
        ],
        quote="For the purposes of this Part, where a supplier makes a supply of a business or part of a business that was established or carried on by the supplier or that was established or carried on by another person and acquired by the supplier, the recipient is acquiring ownership, possession or use of all or substantially all of the property that can reasonably be regarded as being necessary for the recipient to be capable of carrying on the business or part as a business, and part of the consideration for the supply can reasonably be attributed to goodwill of the business or part, that part of the consideration shall not be included in calculating the tax payable in respect of the supply.",
        def_links=[
            "ETA-123-SUPPLIER", "ETA-123-SUPPLY", "ETA-123-BUSINESS", "ETA-123-PERSON",
            "ETA-123-RECIPIENT", "ETA-123-PROPERTY", "ETA-123-CONSIDERATION", "ETA-123-TAX",
        ],
    ),
    rule(
        "ETA-167.11-1-AFB", "167.11(1)", "167.11", "definition", "the Act",
        "In s. 167.11, “authorized foreign bank” has the meaning assigned by section 2 of the Bank Act (outside this block).",
        quote="authorized foreign bank has the meaning assigned by section 2 of the Bank Act .",
    ),
    rule(
        "ETA-167.11-1-FBB", "167.11(1)", "167.11", "definition", "the Act",
        "In s. 167.11, “foreign bank branch” means a branch as defined in paragraph (b) of the definition 'branch' in section 2 of the Bank Act (outside this block).",
        quote="foreign bank branch means a branch as defined in paragraph (b) of the definition branch in section 2 of the Bank Act .",
    ),
    rule(
        "ETA-167.11-1-QS", "167.11(1)", "167.11", "definition", "the Act",
        "In s. 167.11, “qualifying supply” means a supply in Canada under an agreement (other than registrant supplier to non-registrant recipient at agreement time) (a) made by a corporation resident in Canada related to the recipient, (b) made after June 27, 1999 and before the day that is one year after (i) the day of a Bank Act s. 534(1) Superintendent order in respect of the recipient (if made after the royal assent day and before the day one year after it) or (ii) otherwise, the royal assent day, and (c) received by a non-resident that is (or applied under Bank Act s. 524(1) to become) an authorized foreign bank and that acquired the property or service for consumption, use, or supply by the recipient for the purpose of the establishment and commencement of business in Canada by the recipient as an authorized foreign bank at a foreign bank branch of the authorized foreign bank. Bank Act provisions, 'resident in Canada' (s. 132), and 'related' (s. 126) are outside this block.",
        conditions=[
            "supply of property or service made in Canada under an agreement (excluding registrant supplier to non-registrant recipient at agreement time)",
            "(a) made by a corporation resident in Canada related to the recipient",
            "(b) made after June 27, 1999 and before the day that is one year after (i) the day of a Bank Act s. 534(1) order in respect of the recipient, if made after the royal assent day and before the day one year after it, or (ii) otherwise, the royal assent day",
            "(c) recipient is non-resident, is or applied under Bank Act s. 524(1) to become an authorized foreign bank, and acquired the property or service for consumption, use, or supply by the recipient for the purpose of establishing and commencing business in Canada as an authorized foreign bank at a foreign bank branch of the authorized foreign bank",
        ],
        quote="qualifying supply means a supply of property or a service that is made in Canada under an agreement for the supply (other than an agreement between a supplier that is a registrant and a recipient that is not a registrant at the time the agreement is entered into)",
        amounts=[("afb_window_years", 1, 1)],
        def_links=["ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-SUPPLIER", "ETA-123-REGISTRANT", "ETA-123-RECIPIENT", "ETA-123-NON-RESIDENT", "ETA-123-BUSINESS", "ETA-123-BANK", "ETA-123-2-CANADA", "ETA-167.11-1-AFB", "ETA-167.11-1-FBB", "ETA-123-PERSON"],
    ),
    rule(
        "ETA-167.11-2", "167.11(2)", "167.11", "definition", "the Act",
        "For the purposes of Part IX, foreign bank branch asset transfer election — separate supplies and goodwill deeming: if supplier and recipient of a qualifying supply make a valid joint election under s. 167.11(7), (a) supplier is deemed to make and recipient to receive a separate supply of each property and service supplied under the agreement for reasonably attributable consideration, (b) goodwill consideration is deemed attributed to a taxable supply of IPP unless s. 167.1 applies to the qualifying supply, and (c) ss. 167.11(3)–(6) apply to the supply of each property and service that is supplied under the agreement for the qualifying supply.",
        conditions=[
            "supplier and recipient of a qualifying supply make a joint election in accordance with s. 167.11(7)",
            "(b) goodwill deeming does not operate where s. 167.1 applies to the qualifying supply",
        ],
        overrides=[
            edge("subjectTo", "167.1", "unless section 167.1 applies to the qualifying supply",
                 "yields to s. 167.1 goodwill exclusion where s. 167.1 applies"),
            edge("deeming", "separate supplies of each property and service under a s. 167.11 qualifying supply",
                 "the supplier is deemed to have made, and the recipient is deemed to have received, a separate supply of each property and service that is supplied under the agreement for the qualifying supply",
                 "splits qualifying supply into individual asset/service supplies"),
            edge("deeming", "goodwill consideration as taxable IPP under s. 167.11(2)(b) unless s. 167.1 applies",
                 "any part of the consideration for the qualifying supply attributed to goodwill is deemed to be attributed to a taxable supply of intangible personal property unless section 167.1 applies to the qualifying supply",
                 "treats goodwill as taxable IPP when s. 167.1 does not exclude it"),
        ],
        quote="For the purposes of this Part, if a supplier and a recipient of a qualifying supply make a joint election in accordance with subsection (7) in respect of the qualifying supply,",
        def_links=[
            "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-167.11-1-QS", "ETA-123-SUPPLY",
            "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-CONSIDERATION", "ETA-123-TAXABLE-SUPPLY", "ETA-123-PERSONAL-PROPERTY",
        ],
    ),
    rule(
        "ETA-167.11-3A", "167.11(3)", "167.11", "exemption", "the recipient of a qualifying supply under a s. 167.11(2) election",
        "For the purposes of Part IX, effect of s. 167.11(2) election — tax relief (para. (a)): no tax is payable on supplies under the agreement EXCEPT (i) taxable service to be rendered by supplier, (ii) taxable service unless s. 167(1)(a) applies, (iii) taxable lease/licence/similar arrangement, (iv) taxable sale of real property if recipient is not a registrant, (v) property/service previously relieved under s. 167.11(3), and (vi) non-capital IPP where A − B exceeds 10 percentage points, where A = extent (as a percentage of the supplier's total use) of the supplier's use of the property in commercial activities immediately before the qualifying supply and B = the recipient's corresponding extent immediately after (typed formula carries A − B only with fraction-of-1 inputs `pctSupplier`, `pctRecipient`; the strict `> 10%` comparison is in prose).",
        conditions=[
            "joint election made under s. 167.11(2) in respect of a qualifying supply",
            "carve-outs where tax remains payable: (a)(i) service to be rendered by supplier, (a)(ii) service unless s. 167(1)(a) applies, (a)(iii) lease/licence, (a)(iv) non-registrant real property sale, (a)(v) repeat s. 167.11(3) relief, (a)(vi) non-capital IPP where A − B > 10 percentage points (A = supplier commercial-use percentage immediately before; B = recipient commercial-use percentage immediately after; fractions of 1 > 10/100)",
        ],
        overrides=[
            edge("exception", "165(1)", "no tax is payable in respect of a supply of any property or service made under the agreement for the qualifying supply",
                 "relieves GST on elected foreign bank branch transfers (subject to 6 carve-outs)"),
            edge("exception", "165(2)", "no tax is payable in respect of a supply of any property or service made under the agreement for the qualifying supply",
                 "relieves provincial HST on elected foreign bank branch transfers"),
        ],
        quote="For the purposes of this Part, if a supplier and a recipient make a joint election referred to in subsection (2) in respect of a qualifying supply made at any time, (a) no tax is payable in respect of a supply of any property or service made under the agreement for the qualifying supply other than",
        formula=sub(var("pctSupplier"), var("pctRecipient")),
        amounts=[("ipp_commercial_use_drop_threshold", 10, 100)],
        def_links=[
            "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-167.11-1-QS", "ETA-167.11-2", "ETA-123-TAX",
            "ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-TAXABLE-SUPPLY",
            "ETA-123-REGISTRANT", "ETA-123-SALE", "ETA-123-REAL-PROPERTY", "ETA-123-PERSONAL-PROPERTY",
            "ETA-123-CAPITAL-PROPERTY", "ETA-123-COMMERCIAL-ACTIVITY", "ETA-167-1A",
        ],
    ),
    rule(
        "ETA-167.11-3B", "167.11(3)", "167.11", "definition", "the Act",
        "For the purposes of Part IX, s. 167.11(3)(b) commercial capital-property deeming: under a s. 167.11(2) joint election, if absent s. 167.11(3) tax would have been payable by the recipient on a supply of property under the agreement, the property was capital property of the supplier, and it is being acquired by the recipient for use as capital property of the recipient, the recipient is deemed to have so acquired it for use exclusively in the course of commercial activities of the recipient.",
        conditions=[
            "joint election under s. 167.11(2) in respect of a qualifying supply",
            "in the absence of s. 167.11(3), tax would have been payable by the recipient in respect of the supply",
            "property was capital property of the supplier AND is being acquired by the recipient for use as capital property of the recipient",
        ],
        overrides=[
            edge("deeming", "exclusive commercial use of otherwise-taxable capital property under s. 167.11(3)(b)",
                 "the recipient is deemed to have so acquired the property for use exclusively in the course of commercial activities of the recipient",
                 "sets commercial-use baseline for transferred capital property"),
        ],
        quote="(b) if, in the absence of this subsection, tax would have been payable by the recipient in respect of a supply of property made under the agreement for the qualifying supply, the property was capital property of the supplier and the property is being acquired by the recipient for use as capital property of the recipient, the recipient is deemed to have so acquired the property for use exclusively in the course of commercial activities of the recipient;",
        def_links=[
            "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-167.11-1-QS", "ETA-167.11-2",
            "ETA-123-TAX", "ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-CAPITAL-PROPERTY",
            "ETA-123-COMMERCIAL-ACTIVITY", "ETA-123-EXCLUSIVE",
        ],
    ),
    rule(
        "ETA-167.11-3C", "167.11(3)", "167.11", "definition", "the Act",
        "For the purposes of Part IX, s. 167.11(3)(c) non-commercial capital-property deeming: under a s. 167.11(2) joint election, if despite s. 167.11(3) tax would not have been payable by the recipient on a supply of property under the agreement, the property was capital property of the supplier, and it is being acquired by the recipient for use as capital property of the recipient, the recipient is deemed to have so acquired it for use exclusively in activities of the recipient that are not commercial activities.",
        conditions=[
            "joint election under s. 167.11(2) in respect of a qualifying supply",
            "despite s. 167.11(3), tax would not have been payable by the recipient in respect of the supply",
            "property was capital property of the supplier AND is being acquired by the recipient for use as capital property of the recipient",
        ],
        overrides=[
            edge("deeming", "exclusive non-commercial use of untaxed capital property under s. 167.11(3)(c)",
                 "the recipient is deemed to have so acquired the property for use exclusively in activities of the recipient that are not commercial activities",
                 "sets non-commercial baseline for otherwise-untaxed capital property"),
        ],
        quote="(c) if, despite this subsection, tax would not have been payable by the recipient in respect of a supply of property made under the agreement for the qualifying supply, the property was capital property of the supplier and the property is being acquired by the recipient for use as capital property of the recipient, the recipient is deemed to have so acquired the property for use exclusively in activities of the recipient that are not commercial activities;",
        def_links=[
            "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-167.11-1-QS", "ETA-167.11-2",
            "ETA-123-TAX", "ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-CAPITAL-PROPERTY",
            "ETA-123-COMMERCIAL-ACTIVITY", "ETA-123-EXCLUSIVE",
        ],
    ),
    rule(
        "ETA-167.11-3D", "167.11(3)", "167.11", "definition", "the Act",
        "For the purposes of Part IX, s. 167.11(3)(d) non-capital property deeming: under a s. 167.11(2) joint election, if the recipient acquires under the agreement property of the supplier that was used by the supplier immediately before that time otherwise than as capital property of the supplier and, absent para. (d), tax would have been payable by the recipient, the recipient is deemed to have acquired the property for consumption, use, or supply in the course of commercial activities and otherwise than as capital property of the recipient.",
        conditions=[
            "joint election under s. 167.11(2) in respect of a qualifying supply",
            "property of the supplier was used by the supplier immediately before that time otherwise than as capital property of the supplier",
            "in the absence of s. 167.11(3)(d), tax would have been payable by the recipient in respect of the supply",
        ],
        overrides=[
            edge("deeming", "commercial-activity non-capital acquisition under s. 167.11(3)(d)",
                 "the recipient is deemed to have acquired the property for consumption, use or supply in the course of commercial activities and otherwise than as capital property of the recipient",
                 "sets commercial-activity and non-capital baseline for transferred non-capital property"),
        ],
        quote="(d) if the recipient acquires under the agreement for the qualifying supply property of the supplier that was used by the supplier immediately before that time otherwise than as capital property of the supplier and, in the absence of this paragraph, tax would have been payable by the recipient in respect of the supply of the property, the recipient is deemed to have acquired the property for consumption, use or supply in the course of commercial activities and otherwise than as capital property of the recipient.",
        def_links=[
            "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-167.11-1-QS", "ETA-167.11-2",
            "ETA-123-TAX", "ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-CAPITAL-PROPERTY",
            "ETA-123-COMMERCIAL-ACTIVITY",
        ],
    ),
    rule(
        "ETA-167.11-4", "167.11(4)", "167.11", "definition", "the Act",
        "For the purposes of Part IX, basic tax content continuity under s. 167.11(3): where capital property of the supplier passes tax-free under s. 167.11(3), references in paras. (a) and (b) of s. 123(1) 'basic tax content' are read as references to the supplier for (a) last acquisition/importation (where recipient's last acquisition was the qualifying supply), (b) last supply (where the last supply to the recipient of the property was the qualifying supply), and (c) at any particular time on or after the supplier's last acquisition/importation and before the qualifying supply, where the property or an improvement to it is acquired, imported, or brought into a participating province, including tax payable/exempt, SLFI s. 225.2(2) provincial percentages, and prior rebates, refunds, remissions, or other recoveries. The s. 123(1) 'basic tax content' and 'selected listed financial institution' definitions and s. 225.2(2) are outside this block.",
        conditions=[
            "joint election under s. 167.11(2), property was capital property of supplier immediately before qualifying supply, and no tax payable by reason of s. 167.11(3)",
            "(a) applies if the last acquisition of the property by the recipient is the acquisition at the time the qualifying supply is made",
            "(b) applies if the last supply to the recipient of the property is the supply at the time the qualifying supply is made",
            "(c) applies at any particular time on or after the last acquisition or importation by the supplier and before the qualifying supply",
        ],
        overrides=[
            edge("deeming", "paragraphs (a) and (b) of the definition basic tax content in subsection 123(1)",
                 "shall be read as a reference to the last acquisition or importation of the property by the supplier and not the acquisition by the recipient at the time the qualifying supply is made",
                 "reads supplier's acquisition/importation, supply, improvement, and recovery history into s. 123(1) 'basic tax content' (outside this block)"),
        ],
        quote="For the purposes of this Part, if a supplier and a recipient make a joint election referred to in subsection (2) in respect of a qualifying supply and, under the agreement for the qualifying supply, the supplier makes a supply of property that is, immediately before the time the qualifying supply is made, capital property of the supplier and, by reason of subsection (3), no tax is payable in respect of the supply of the property, the basic tax content of the property of the recipient at any time shall be determined by applying the following rules:",
        def_links=[
            "ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-167.11-1-QS", "ETA-167.11-2", "ETA-123-SUPPLY",
            "ETA-123-PROPERTY", "ETA-123-CAPITAL-PROPERTY", "ETA-123-IMPROVEMENT", "ETA-123-AMOUNT", "ETA-123-TAX", "ETA-123-PARTICIPATING-PROV", "ETA-123-PERSON",
        ],
    ),
    rule(
        "ETA-167.11-5", "167.11(5)", "167.11", "permission", "the recipient of a pre-November 17, 2005 elected qualifying supply",
        "For the purposes of Part IX, net-tax adjustment for pre-November 17, 2005 elected qualifying supplies: where tax was paid despite s. 167.11(3) relief, that tax is deemed (except for s. 167.11(4) and despite s. 167.11(3)) to have been payable, and the recipient may deduct, in determining net tax for the reporting period in which the election is filed with the Minister, the total of all per-supply amounts determined by A − B, where A is the tax paid by the recipient despite s. 167.11(3) and B is the total of (a) input tax credits the recipient was entitled to claim, (b) other net-tax deductions (other than under s. 167.11(5)), and (c) rebates, refunds, remissions, or other recoveries (other than (a) and (b)). Note: no floor words appear in EN or FR; the typed formula carries one per-supply A − B term, and a negative term offsets positive terms in the total. 'Net tax' and 'input tax credit' live in eta-input-tax-credits (outside this block).",
        conditions=[
            "joint election under s. 167.11(2) for a qualifying supply made before November 17, 2005",
            "tax was paid by the recipient despite no tax being payable under s. 167.11(3)",
            "deduction taken in determining net tax for the reporting period in which the election is filed with the Minister (sum of per-supply A − B amounts)",
        ],
        overrides=[
            edge("notwithstanding", "167.11(3)", "except for the purposes of subsection (4) and despite subsection (3)",
                 "overrides s. 167.11(3) non-payability so pre-Nov 17, 2005 tax paid is deemed payable for net-tax adjustment"),
            edge("exception", "167.11(4)", "except for the purposes of subsection (4) and despite subsection (3)",
                 "preserves s. 167.11(4) basic tax content rules unaffected by this deeming"),
            edge("deeming", "pre-November 17, 2005 tax paid despite s. 167.11(3) deemed payable",
                 "the tax is deemed, except for the purposes of subsection (4) and despite subsection (3), to have been payable by the recipient in respect of the supply of the property or service",
                 "enables retroactive net-tax recovery via sum of per-supply A − B"),
        ],
        quote="For the purposes of this Part, if a supplier and a recipient make a joint election referred to in subsection (2) in respect of a qualifying supply made before November 17, 2005 under an agreement for the qualifying supply and tax is paid by the recipient in respect of property or a service supplied under the agreement for the qualifying supply despite no tax being payable in respect of that supply as a result of subsection (3),",
        formula=sub(var("taxPaid"), add(add(var("itcEntitled"), var("otherNetTaxDeductions")), var("otherRecoveries"))),
        def_links=["ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-167.11-1-QS", "ETA-167.11-2", "ETA-123-TAX", "ETA-123-AMOUNT", "ETA-123-MINISTER", "ETA-123-REPORTING-PERIOD", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-167.11-6", "167.11(6)", "167.11", "power", "the Minister",
        "Assessment limitation period for s. 167.11(2) elections: s. 298 applies, and the Minister has until 4 years after the later of the day on which the election under s. 167.11(2) is filed with the Minister and the day on which the qualifying supply is made to assess, reassess, or make an additional assessment solely to take into account amounts arising from the elected supply. Section 298 is outside this block.",
        conditions=[
            "joint election made under s. 167.11(2) in respect of a qualifying supply",
            "assessment/reassessment is solely to account for tax, net tax, or other amounts payable by recipient or remittable by supplier for the supply",
            "made within 4 years after the later of election filing day and qualifying supply day",
        ],
        overrides=[
            edge("exception", "section 298",
                 "the Minister has until the day that is four years after the later of the day on which the election under subsection (2) is filed with the Minister and the day on which the qualifying supply is made",
                 "sets a separate four-year period, from the later of filing day and supply day, for assessments made solely to take the elected supply into account"),
        ],
        quote="If a supplier and a recipient make a joint election referred to in subsection (2) in respect of a qualifying supply, section 298 applies to any assessment, reassessment or additional assessment of an amount payable by the recipient in respect of a supply of property or a service made under the agreement for the qualifying supply, but the Minister has until the day that is four years after the later of the day on which the election under subsection (2) is filed with the Minister and the day on which the qualifying supply is made,",
        amounts=[("election_assessment_years", 4, 1)],
        def_links=["ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-167.11-1-QS", "ETA-167.11-2", "ETA-123-MINISTER", "ETA-123-AMOUNT", "ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-TAX"],
    ),
    rule(
        "ETA-167.11-7", "167.11(7)", "167.11", "applicationGate", "the Act",
        "Validity conditions for s. 167.11(2) joint election: valid only if (a) recipient files in prescribed form/info by the latest of (i) registrant return due date (or 1 month after period end for non-registrant at the time of qualifying supply) for the recipient's reporting period in which tax would absent s. 167.11 have become payable, (ii) 1 year after royal assent, or (iii) the day the Minister may determine on application of the recipient; (b) qualifying supply is made on or before the day that is 1 year after the recipient first received an elected qualifying supply; and (c) recipient has not made a s. 167(1.1) election on or before the filing day for the same supply.",
        conditions=[
            "(a) recipient files in prescribed form containing prescribed information by the latest of: (i) return due date if registrant at time of qualifying supply (or 1 month after period end if non-registrant) for the recipient's reporting period in which tax would absent s. 167.11 have become payable, (ii) 1 year after royal assent, or (iii) the day the Minister may determine on application of the recipient",
            "(b) qualifying supply is made on or before the day that is 1 year after recipient first received an elected qualifying supply",
            "(c) no s. 167(1.1) election made on or before the filing day for the same qualifying supply",
        ],
        overrides=[
            edge("subjectTo", "167.11(2)",
                 "A joint election referred to in subsection (2) made by a supplier and a recipient in respect of a qualifying supply is valid only if",
                 "gates the validity and effect of a s. 167.11(2) joint election"),
        ],
        quote="A joint election referred to in subsection (2) made by a supplier and a recipient in respect of a qualifying supply is valid only if",
        amounts=[
            ("non_registrant_filing_months", 1, 1),
            ("afb_election_royal_assent_years", 1, 1),
            ("afb_election_subsequent_supply_years", 1, 1),
        ],
        def_links=["ETA-123-SUPPLIER", "ETA-123-RECIPIENT", "ETA-167.11-1-QS", "ETA-167.11-2", "ETA-123-MINISTER", "ETA-123-REPORTING-PERIOD", "ETA-123-MONTH", "ETA-123-PRESCRIBED", "ETA-123-REGISTRANT", "ETA-123-TAX", "ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-SERVICE"],
    ),
    rule(
        "ETA-167.2-1", "167.2(1)", "167.2", "exemption", "a non-resident recipient of a convention admission",
        "Non-resident convention admissions: where a convention sponsor makes a taxable supply of an admission to a non-resident, tax calculation excludes the sum of (a) 100% of consideration reasonably attributable to the convention facility or non-food/beverage/catering related convention supplies (`facilityAndOtherConsideration`), and (b) 50% of consideration reasonably attributable to related convention supplies that are food, beverages, or catering (`foodConsideration`). Both limbs are carried in the typed formula.",
        conditions=[
            "sponsor of a convention makes a taxable supply of an admission to the convention to a non-resident person",
            "effect: excluded base equals (a) 100% of convention facility / non-food related convention supply consideration PLUS (b) 50% of food, beverage, or catering related convention supply consideration",
        ],
        overrides=[
            edge("exception", "165(1)", "the following shall not be included in calculating the tax payable in respect of the supply:",
                 "excludes 100% of facility/non-food and 50% of food/catering convention admission consideration from GST"),
            edge("exception", "165(2)", "the following shall not be included in calculating the tax payable in respect of the supply:",
                 "excludes the same convention admission portions from provincial HST"),
        ],
        quote="If a sponsor of a convention makes a taxable supply of an admission to the convention to a non-resident person, the following shall not be included in calculating the tax payable in respect of the supply: (a) that portion of the consideration for the admission that is reasonably attributable to the provision of the convention facility or related convention supplies other than property or services that are food or beverages or are supplied under a contract for catering; and (b) 50% of that portion of the consideration for the admission that is reasonably attributable to the provision of related convention supplies that are food or beverages or are supplied under a contract for catering.",
        formula=add(var("facilityAndOtherConsideration"), rate("1/2", var("foodConsideration"))),
        amounts=[("convention_food_exclusion_rate", 1, 2)],
        def_links=["ETA-123-SPONSOR", "ETA-123-CONVENTION", "ETA-123-CONV-FACILITY", "ETA-123-TAXABLE-SUPPLY", "ETA-123-NON-RESIDENT", "ETA-123-PERSON", "ETA-123-TAX", "ETA-123-CONSIDERATION", "ETA-123-RELATED-CONV", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-167.2-2", "167.2(2)", "167.2", "exemption", "a non-resident exhibitor at a convention",
        "Supplies to non-resident convention exhibitors: where a convention sponsor makes a taxable supply by lease, licence, or similar arrangement of real property to a non-resident exclusively as a promotional convention site, no tax is payable on that site supply or on any supply by the sponsor to that non-resident of related convention supplies.",
        conditions=[
            "sponsor of a convention makes a taxable supply by lease, licence, or similar arrangement of real property to a non-resident",
            "real property is acquired exclusively as a site for promoting property, services, or a business of the non-resident at the convention",
            "covers both the real-property site supply and sponsor supplies of related convention supplies to that exhibitor",
        ],
        overrides=[
            edge("exception", "165(1)", "no tax is payable in respect of that supply to the person or in respect of any supply by the sponsor to the person of property or services that are acquired by the person for consumption or use as related convention supplies in respect of the convention",
                 "exempts non-resident convention exhibitor site and related convention supplies from GST"),
            edge("exception", "165(2)", "no tax is payable in respect of that supply to the person or in respect of any supply by the sponsor to the person of property or services that are acquired by the person for consumption or use as related convention supplies in respect of the convention",
                 "exempts non-resident convention exhibitor site and related convention supplies from provincial HST"),
        ],
        quote="Where a sponsor of a convention makes a taxable supply by way of lease, licence or similar arrangement to a non-resident person of real property that is acquired by the person exclusively for use as a site for the promotion, at the convention, of property or services supplied by, or of a business of, the person, no tax is payable in respect of that supply to the person or in respect of any supply by the sponsor to the person of property or services that are acquired by the person for consumption or use as related convention supplies in respect of the convention.",
        def_links=["ETA-123-SPONSOR", "ETA-123-CONVENTION", "ETA-123-TAXABLE-SUPPLY", "ETA-123-NON-RESIDENT", "ETA-123-PERSON", "ETA-123-REAL-PROPERTY", "ETA-123-PROPERTY", "ETA-123-SERVICE", "ETA-123-BUSINESS", "ETA-123-EXCLUSIVE", "ETA-123-TAX", "ETA-123-RELATED-CONV", "ETA-123-SUPPLY"],
    ),

    # =====================================================================
    # Part F: Timing of Liability (s. 168) & Collection Duty (s. 221) (15 rules)
    # =====================================================================
    rule(
        "ETA-168-1", "168(1)", "168", "duty", "the recipient of a taxable supply",
        "General timing rule: Division II tax on a taxable supply is payable by the recipient on the earlier of the day consideration is paid and the day consideration becomes due (when consideration 'becomes due' is governed by s. 152, outside this block).",
        quote="Tax under this Division in respect of a taxable supply is payable by the recipient on the earlier of the day the consideration for the supply is paid and the day the consideration for the supply becomes due.",
        def_links=["ETA-123-TAX", "ETA-123-TAXABLE-SUPPLY", "ETA-123-RECIPIENT", "ETA-123-CONSIDERATION", "ETA-168-9", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-168-2", "168(2)", "168", "duty", "the recipient of a taxable supply with partial consideration",
        "Partial consideration timing: notwithstanding s. 168(1), where consideration is paid or becomes due on more than one day, Division II tax is payable on each earlier-of-paid-or-due day calculated on the value of the part paid or becoming due that day.",
        conditions=["consideration for a taxable supply is paid or becomes due on more than one day"],
        overrides=[
            edge("notwithstanding", "168(1)", "Notwithstanding subsection (1)",
                 "splits timing of tax liability across multiple instalment/partial-payment days"),
        ],
        quote="Notwithstanding subsection (1), where consideration for a taxable supply is paid or becomes due on more than one day, (a) tax under this Division in respect of the supply is payable on each day that is the earlier of the day a part of the consideration is paid and the day that part becomes due; and (b) the tax that is payable on each such day shall be calculated on the value of the part of the consideration that is paid or becomes due, as the case may be, on that day.",
        def_links=["ETA-123-CONSIDERATION", "ETA-123-TAXABLE-SUPPLY", "ETA-123-TAX", "ETA-168-9", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-168-3", "168(3)", "168", "duty", "the recipient of a completed supply",
        "Override timing on completed supplies: notwithstanding ss. 168(1) and (2), where all or part of consideration has not been paid or become due on or before the last day of the calendar month immediately following the trigger month, tax under Division II calculated on the value of that consideration or part is payable on that day; triggers are (a) TPP sale: ownership or possession transferred, (b) TPP sale on approval, consignment, sale-or-return, or other similar terms: recipient acquires ownership or supplies to a third party, or (c) written agreement for construction, renovation, alteration, or repair of (i) any real property (no duration threshold), or (ii) any ship or other marine vessel where work is reasonably expected to require > 3 months (both EN XML Subparagraph (ii) and FR 'dans ce dernier cas' attach the > 3 months test to ships/vessels only): work is substantially completed.",
        conditions=[
            "all or part of consideration has not been paid or become due on or before the last day of the calendar month immediately following the trigger month",
            "(a) TPP sale (other than (b) or (c)): ownership or possession transferred",
            "(b) TPP sale on approval, consignment, sale-or-return basis, or other similar terms: recipient acquires ownership or supplies to a third party",
            "(c)(i) written agreement for construction, renovation, alteration, or repair of any real property (any duration): work substantially completed",
            "(c)(ii) written agreement for construction, renovation, alteration, or repair of any ship or other marine vessel reasonably expected to require > 3 months to complete: work substantially completed",
        ],
        overrides=[
            edge("notwithstanding", "168(1)", "Notwithstanding subsections (1) and (2)",
                 "accelerates unpaid/undue tax to end of month following delivery/completion"),
            edge("notwithstanding", "168(2)", "Notwithstanding subsections (1) and (2)", ""),
        ],
        quote="Notwithstanding subsections (1) and (2), where all or any part of the consideration for a taxable supply has not been paid or become due on or before the last day of the calendar month immediately following the first calendar month in which",
        amounts=[("marine_vessel_construction_threshold_months", 3, 1)],
        def_links=["ETA-123-CONSIDERATION", "ETA-123-TAXABLE-SUPPLY", "ETA-123-SALE", "ETA-123-PERSONAL-PROPERTY", "ETA-123-RECIPIENT", "ETA-123-SUPPLIER", "ETA-123-REAL-PROPERTY", "ETA-123-TAX", "ETA-123-MONTH", "ETA-168-8", "ETA-168-9", "ETA-123-PERSON", "ETA-123-PROPERTY", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-168-4", "168(4)", "168", "applicationGate", "the Act",
        "Continuous conduit supplies non-application of s. 168(3): s. 168(3) does not apply to water, electricity, natural gas, steam, or any other property delivered or made available to the recipient on a continuous basis by wire, pipeline, or other conduit where the supplier invoices the recipient on a regular or periodic basis.",
        conditions=[
            "supply of water, electricity, natural gas, steam, or any other property delivered or made available to the recipient on a continuous basis by wire, pipeline, or other conduit",
            "supplier invoices the recipient in respect of that supply on a regular or periodic basis",
        ],
        overrides=[
            edge("exception", "168(3)", "Subsection (3) does not apply in respect of a supply of water, electricity, natural gas, steam or any other property",
                 "disapplies the s. 168(3) month-after-delivery rule for continuously delivered or made-available conduit property invoiced periodically"),
        ],
        quote="Subsection (3) does not apply in respect of a supply of water, electricity, natural gas, steam or any other property where the property is delivered or made available to the recipient on a continuous basis by means of a wire, pipeline or other conduit and the supplier invoices the recipient in respect of that supply on a regular or periodic basis.",
        def_links=["ETA-123-SUPPLY", "ETA-123-PROPERTY", "ETA-123-RECIPIENT", "ETA-123-SUPPLIER", "ETA-123-INVOICE"],
    ),
    rule(
        "ETA-168-5", "168(5)", "168", "duty", "the recipient of a taxable sale of real property",
        "Real property sale timing: notwithstanding ss. 168(1) and (2), Division II tax on a taxable sale of real property is payable (a) for a residential condominium unit where possession transfers after 1990 before condominium registration, on the earlier of ownership transfer and 60 days after condominium registration, and (b) in any other case, on the earlier of ownership transfer and possession transfer under the agreement ('condominium complex' is outside this block).",
        conditions=[
            "(a) residential condominium unit with possession transferred after 1990 before registration -> earlier of ownership transfer and 60 days after registration",
            "(b) any other real property sale -> earlier of ownership transfer and possession transfer under the agreement",
        ],
        overrides=[
            edge("notwithstanding", "168(1)", "Notwithstanding subsections (1) and (2)",
                 "fixes real-property sale tax timing by ownership/possession/condo-registration rather than payment/due date"),
            edge("notwithstanding", "168(2)", "Notwithstanding subsections (1) and (2)", ""),
        ],
        quote="Notwithstanding subsections (1) and (2), tax under this Division in respect of a taxable supply of real property by way of sale is payable",
        amounts=[("condo_registration_grace_days", 60, 1)],
        def_links=["ETA-123-TAX", "ETA-123-TAXABLE-SUPPLY", "ETA-123-REAL-PROPERTY", "ETA-123-RES-CONDO-UNIT", "ETA-123-SALE", "ETA-123-RECIPIENT", "ETA-168-8", "ETA-123-PROPERTY", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-168-6", "168(6)", "168", "duty", "the recipient of a supply with unascertainable consideration",
        "Value not ascertainable on s. 168(3) or (5) day: where tax is payable on a day under s. 168(3) or (5) and all or part of the consideration is not ascertainable that day, (a) tax on the ascertainable part is payable that day, and (b) tax on the unascertainable part is payable on the day its value becomes ascertainable.",
        conditions=["tax is payable on a day under s. 168(3) or (5) and value of consideration or part is not ascertainable on that day"],
        overrides=[
            edge("exception", "168(3)",
                 "tax calculated on the value of the consideration or part, as the case may be, that is not ascertainable on that day is payable on the day the value becomes ascertainable",
                 "defers s. 168(3) tax on unascertainable consideration until ascertainable"),
            edge("exception", "168(5)",
                 "tax calculated on the value of the consideration or part, as the case may be, that is not ascertainable on that day is payable on the day the value becomes ascertainable",
                 "defers s. 168(5) real-property tax on unascertainable consideration until ascertainable"),
        ],
        quote="Where under subsection (3) or (5) tax is payable on a day and the value of the consideration, or any part thereof, for the taxable supply is not ascertainable on that day,",
        def_links=["ETA-123-TAX", "ETA-123-CONSIDERATION", "ETA-123-TAXABLE-SUPPLY", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-168-7", "168(7)", "168", "duty", "the recipient retaining a holdback",
        "Statutory or construction holdbacks: notwithstanding ss. 168(1), (2), (3), (5), and (6), where a recipient retains part of the consideration pending full and satisfactory performance of the supply, or any part thereof, pursuant to (a) a federal or provincial statute or (b) a written construction/renovation/alteration/repair agreement for real property or a ship/marine vessel, Division II tax on the retained part is payable on the earlier of the day it is paid and the day it becomes payable.",
        conditions=[
            "recipient retains part of consideration pending full and satisfactory performance of the supply, or any part thereof, pursuant to (a) a federal or provincial Act, OR (b) a written construction/renovation/alteration/repair agreement for real property or a ship/marine vessel",
        ],
        overrides=[
            edge("notwithstanding", "168(1)", "Notwithstanding subsections (1), (2), (3), (5) and (6)",
                 "defers tax on statutory/construction holdbacks until earlier of paid or payable"),
            edge("notwithstanding", "168(2)", "Notwithstanding subsections (1), (2), (3), (5) and (6)", ""),
            edge("notwithstanding", "168(3)", "Notwithstanding subsections (1), (2), (3), (5) and (6)", ""),
            edge("notwithstanding", "168(5)", "Notwithstanding subsections (1), (2), (3), (5) and (6)", ""),
            edge("notwithstanding", "168(6)", "Notwithstanding subsections (1), (2), (3), (5) and (6)", ""),
        ],
        quote="Notwithstanding subsections (1), (2), (3), (5) and (6), where the recipient of a taxable supply retains, pursuant to (a) an Act of Parliament or of the legislature of a province, or (b) an agreement in writing for the construction, renovation or alteration of, or repair to, any real property or any ship or other marine vessel, a part of the consideration for the supply pending full and satisfactory performance of the supply, or any part thereof,",
        def_links=["ETA-123-RECIPIENT", "ETA-123-TAXABLE-SUPPLY", "ETA-123-REAL-PROPERTY", "ETA-123-CONSIDERATION", "ETA-123-TAX", "ETA-123-PROPERTY", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-168-8", "168(8)", "168", "definition", "the Act",
        "Combined supply characterization for s. 168: where a supply combines service, personal property, or real property without separately identifying consideration for each element, (a) if one element's value can reasonably be regarded as exceeding each other element's value, the whole supply is deemed to be only of that predominant element; (b) in any other case, deemed only real property if one element is real property, else only a service.",
        conditions=["combined supply of service, personal property, or real property with unallocated consideration"],
        overrides=[
            edge("deeming", "single-element characterization of a combined supply for s. 168 timing",
                 "the supply of all of the elements shall be deemed to be a supply only of the particular element",
                 "assigns combined supply to predominant element's s. 168 timing rule"),
            edge("deeming", "fallback real-property or service characterization of a combined supply for s. 168",
                 "the supply of all of the elements shall be deemed (i) where one of the elements is real property, to be a supply only of real property, and (ii) in any other case, to be a supply only of a service",
                 "in any other case where no single element can reasonably be regarded as predominant, deems real property if present else service"),
        ],
        quote="For the purposes of this section, where a supply of any combination of service, personal property or real property (each of which is in this subsection referred to as an “element”) is made and the consideration for each element is not separately identified,",
        def_links=["ETA-123-SUPPLY", "ETA-123-SERVICE", "ETA-123-PERSONAL-PROPERTY", "ETA-123-REAL-PROPERTY", "ETA-123-CONSIDERATION", "ETA-123-PROPERTY"],
    ),
    rule(
        "ETA-168-9", "168(9)", "168", "definition", "the Act",
        "Deposits under s. 168: a deposit (whether refundable or not, other than a s. 137 container/covering deposit) is not considered consideration paid until the supplier applies the deposit as consideration for the supply. Section 137 is outside this block.",
        conditions=["deposit other than a s. 137 covering or container deposit"],
        quote="For the purposes of this section, a deposit (other than a deposit in respect of a covering or container in respect of which section 137 applies), whether refundable or not, given in respect of a supply shall not be considered as consideration paid for the supply unless and until the supplier applies the deposit as consideration for the supply.",
        def_links=["ETA-123-SUPPLY", "ETA-123-CONSIDERATION", "ETA-123-SUPPLIER"],
    ),
    rule(
        "ETA-221-1", "221(1)", "221", "duty", "every person who makes a taxable supply",
        "Mandatory collection of Division II tax: every person who makes a taxable supply shall, as agent of Her Majesty in right of Canada, collect the tax under Division II payable by the recipient in respect of the supply.",
        quote="Every person who makes a taxable supply shall, as agent of Her Majesty in right of Canada, collect the tax under Division II payable by the recipient in respect of the supply.",
        def_links=["ETA-123-PERSON", "ETA-123-TAXABLE-SUPPLY", "ETA-123-TAX", "ETA-123-RECIPIENT", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-221-2", "221(2)", "221", "exemption", "a supplier (other than a prescribed supplier) making a taxable sale of real property",
        "Real property sale collection exception: a supplier (other than a prescribed supplier) making a taxable sale of real property is not required to collect Division II tax where (a) supplier is non-resident or resident only under s. 132(2), (b) recipient is registered under Subdiv. D (and if an individual, property is neither a residential complex nor a cemetery/burial plot), (b.1) supplier and recipient made a Schedule V Part I s. 2 election, or (c) recipient is a prescribed recipient. Note: s. 221(2) relieves collection only; any recipient self-assessment duty lies outside this block (s. 228(4)), as do s. 132(2), Schedule V, and prescribed regulations.",
        conditions=[
            "supplier is not a prescribed supplier",
            "taxable supply of real property by way of sale",
            "any of: (a) non-resident or s. 132(2)-only resident supplier, (b) registered recipient (if individual, not residential complex or cemetery/burial plot), (b.1) Schedule V Part I s. 2 election, or (c) prescribed recipient",
        ],
        overrides=[
            edge("exception", "221(1)",
                 "is not required to collect tax under Division II payable by the recipient in respect of the supply",
                 "relieves supplier from collecting Division II tax on qualifying real property sales"),
        ],
        quote="A supplier (other than a prescribed supplier) who makes a taxable supply of real property by way of sale is not required to collect tax under Division II payable by the recipient in respect of the supply where",
        def_links=["ETA-123-SUPPLIER", "ETA-123-PRESCRIBED", "ETA-123-TAXABLE-SUPPLY", "ETA-123-REAL-PROPERTY", "ETA-123-SALE", "ETA-123-TAX", "ETA-123-RECIPIENT", "ETA-123-NON-RESIDENT", "ETA-123-PERSON", "ETA-123-INDIVIDUAL", "ETA-123-RES-COMPLEX", "ETA-123-PROPERTY", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-221-2.1", "221(2.1)", "221", "exemption", "a supplier (other than a prescribed supplier) making a taxable supply of an emission allowance",
        "Emission allowance collection exception: a supplier (other than a prescribed supplier) making a taxable supply of an emission allowance is not required to collect Division II tax (any recipient self-assessment duty lies outside this block).",
        conditions=["supplier is not a prescribed supplier", "taxable supply of an emission allowance"],
        overrides=[
            edge("exception", "221(1)",
                 "is not required to collect tax under Division II payable by the recipient in respect of the supply",
                 "relieves supplier from collecting Division II tax on emission allowances"),
        ],
        quote="A supplier (other than a prescribed supplier) that makes a taxable supply of an emission allowance is not required to collect tax under Division II payable by the recipient in respect of the supply.",
        def_links=["ETA-123-SUPPLIER", "ETA-123-PRESCRIBED", "ETA-123-TAXABLE-SUPPLY", "ETA-123-EMISSION-ALLOWANCE", "ETA-123-TAX", "ETA-123-RECIPIENT", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-221-3", "221(3)", "221", "exemption", "a carrier supplying a freight transportation service for export",
        "Carrier export-declaration collection exception: a carrier supplying a TPP transportation service (and incidental supplies) is not required to collect tax where (a) provided a Schedule VI Part VII s. 7 shipper declaration, and (b) at or before tax becomes payable the carrier did not know and could not reasonably be expected to know that the property was not shipped for export, the transportation by the carrier was not part of a continuous outbound freight movement in respect of the property, or there had been or was to be any diversion of the property to a final destination in Canada. Schedule VI Part VII is outside this block.",
        conditions=[
            "(a) shipper provides a Schedule VI Part VII s. 7 declaration",
            "(b) at or before tax becomes payable, carrier did not know and could not reasonably be expected to know that the property was not shipped for export, the transportation by the carrier was not part of a continuous outbound freight movement in respect of the property, or there had been or was to be any diversion to a final destination in Canada",
        ],
        overrides=[
            edge("exception", "221(1)",
                 "the carrier is not required to collect tax in respect of the particular supply or any supply that is incidental to the particular supply",
                 "protects good-faith export carriers from collection liability on shipper declarations"),
        ],
        quote="Where a carrier who makes a particular taxable supply of a service of transporting tangible personal property (a) is provided with a declaration referred to in section 7 of Part VII of Schedule VI by the shipper,",
        def_links=["ETA-123-CARRIER", "ETA-123-TAXABLE-SUPPLY", "ETA-123-SERVICE", "ETA-123-PERSONAL-PROPERTY", "ETA-123-TAX", "ETA-123-2-CANADA", "ETA-221-4-COFM", "ETA-221-4-SHIPPER", "ETA-123-PROPERTY", "ETA-123-SUPPLY"],
    ),
    rule(
        "ETA-221-4-COFM", "221(4)", "221", "definition", "the Act",
        "In s. 221(3), “continuous outbound freight movement” has the same meaning as in Part VII of Schedule VI (outside this block).",
        quote="In subsection (3), continuous outbound freight movement and shipper have the same meanings as in Part VII of Schedule VI.",
    ),
    rule(
        "ETA-221-4-SHIPPER", "221(4)", "221", "definition", "the Act",
        "In s. 221(3), “shipper” has the same meaning as in Part VII of Schedule VI (outside this block).",
        quote="continuous outbound freight movement and shipper have the same meanings as in Part VII of Schedule VI.",
    ),
]

COMBOS = [
    ("ETA-123-2-CANADA", "123(3)", "subjectTo"),
    ("ETA-142-1", "143(1)", "subjectTo"),
    ("ETA-143-1", "142(1)", "exception"),
    ("ETA-SCH9-P1-5", "123(1)", "exception"),
    ("ETA-SCH9-P2-1", "Sch. IX, Part VI(3)", "subjectTo"),
    ("ETA-SCH9-P3-3", "Sch. IX, Part III(2)", "subjectTo"),
    ("ETA-SCH9-P4-3", "Sch. IX, Part IV(2)", "subjectTo"),
    ("ETA-SCH9-P5-2", "Sch. IX, Part IV(2)", "subjectTo"),
    ("ETA-SCH9-P5-2", "Sch. IX, Part VI(2)", "subjectTo"),
    ("ETA-SCH9-P5-2", "Sch. IX, Part VII(2)", "subjectTo"),
    ("ETA-SCH9-P5-2", "Sch. IX, Part VIII(2)", "subjectTo"),
    ("ETA-SCH9-P5-3", "Sch. IX, Part V(2)", "subjectTo"),
    ("ETA-SCH9-P6-5", "Sch. IX, Part VII(2)", "subjectTo"),
    ("ETA-SCH9-P8-2", "Sch. IX, Part VIII(3)", "exception"),
    ("ETA-SCH9-P9-1", "Sch. IX, Part II(1)", "notwithstanding"),
    ("ETA-SCH9-P9-2", "Sch. IX, Part V(2)", "notwithstanding"),
    ("ETA-165-3", "165(1)", "exception"),
    ("ETA-165-3", "165(2)", "exception"),
    ("ETA-165-4", "165(2)", "exception"),
    ("ETA-165.1-1B", "165(1)", "exception"),
    ("ETA-165.1-1B", "165(2)", "exception"),
    ("ETA-166", "165(1)", "exception"),
    ("ETA-166", "165(2)", "exception"),
    ("ETA-167-1.1", "165(1)", "exception"),
    ("ETA-167-2", "165(1)", "exception"),
    ("ETA-167.1", "165(1)", "exception"),
    ("ETA-167.11-2", "167.1", "subjectTo"),
    ("ETA-167.11-3A", "165(1)", "exception"),
    ("ETA-167.11-5", "167.11(3)", "notwithstanding"),
    ("ETA-167.11-5", "167.11(4)", "exception"),
    ("ETA-167.11-7", "167.11(2)", "subjectTo"),
    ("ETA-167.2-1", "165(1)", "exception"),
    ("ETA-167.2-2", "165(1)", "exception"),
    ("ETA-168-2", "168(1)", "notwithstanding"),
    ("ETA-168-3", "168(1)", "notwithstanding"),
    ("ETA-168-4", "168(3)", "exception"),
    ("ETA-168-5", "168(1)", "notwithstanding"),
    ("ETA-168-6", "168(3)", "exception"),
    ("ETA-168-7", "168(1)", "notwithstanding"),
    ("ETA-221-2", "221(1)", "exception"),
    ("ETA-221-2.1", "221(1)", "exception"),
    ("ETA-221-3", "221(1)", "exception"),
]

EVALUATOR = r'''
/-- Whole dollars as an amount, for golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- Federal 5% GST (s. 165(1)). -/
def gstFederal (consideration : Amount) : Amount :=
  evalExpr [("consideration", consideration)] (ruleFormula rule_ETA_165_1)

/-- Provincial HST component (s. 165(2)). -/
def hstProvincial (provRate consideration : Amount) : Amount :=
  evalExpr [("provRate", provRate), ("consideration", consideration)] (ruleFormula rule_ETA_165_2)

/-- Combined HST = federal GST (s. 165(1)) + provincial component (s. 165(2)). -/
def hstCombined (provRate consideration : Amount) : Amount :=
  amountAdd (gstFederal consideration) (hstProvincial provRate consideration)

/-- Schedule VIII statutory default provincial rate (8%). -/
def sch8Rate : Amount := evalExpr [] (ruleFormula rule_ETA_SCH8)

/-- Zero-rated supply tax rate (s. 165(3)). -/
def zeroRatedTax : Amount := evalExpr [] (ruleFormula rule_ETA_165_3)

/-- Unrounded pay-phone tax above $0.25 (s. 165.1(1)(b)). -/
def payphoneTaxRaw (provRate consideration : Amount) : Amount :=
  evalExpr [("provRate", provRate), ("consideration", consideration)] (ruleFormula rule_ETA_165_1_1B)

/-- Multi-supply invoice aggregation (s. 165.2(1)). -/
def invoiceTax (totalRate totalConsideration : Amount) : Amount :=
  evalExpr [("totalRate", totalRate), ("totalConsideration", totalConsideration)] (ruleFormula rule_ETA_165_2_1)

/-- Foreign bank branch IPP commercial-use drop `A - B` in fraction units (s. 167.11(3)(a)(vi)). -/
def afbIppUseDrop (pctSupplier pctRecipient : Amount) : Amount :=
  evalExpr [("pctSupplier", pctSupplier), ("pctRecipient", pctRecipient)] (ruleFormula rule_ETA_167_11_3A)

/-- Pre-Nov 17, 2005 foreign bank branch per-supply net-tax deduction `A - (B1 + B2 + B3)` (s. 167.11(5)). -/
def afbNetTaxDeduct (taxPaid itcEntitled otherNetTaxDeductions otherRecoveries : Amount) : Amount :=
  evalExpr [
    ("taxPaid", taxPaid),
    ("itcEntitled", itcEntitled),
    ("otherNetTaxDeductions", otherNetTaxDeductions),
    ("otherRecoveries", otherRecoveries)
  ] (ruleFormula rule_ETA_167_11_5)

/-- Non-resident convention admission exclusion `facilityAndOther + 50% × food` (s. 167.2(1)(a)-(b)). -/
def conventionExcl (facilityAndOtherConsideration foodConsideration : Amount) : Amount :=
  evalExpr [
    ("facilityAndOtherConsideration", facilityAndOtherConsideration),
    ("foodConsideration", foodConsideration)
  ] (ruleFormula rule_ETA_167_2_1)
'''

GOLDEN = [
    ("golden_fp1_bc_gst_5pct_on_100",
     "amountEq (gstFederal (d 100)) (d 5) = true"),
    ("golden_fp2_ontario_sch8_prov_8pct_on_100",
     "amountEq (hstProvincial sch8Rate (d 100)) (d 8) = true"),
    ("golden_fp3_ontario_combined_hst_13pct_on_100",
     "amountEq (hstCombined sch8Rate (d 100)) (d 13) = true"),
    ("golden_fp4_atlantic_combined_hst_15pct_on_200",
     "amountEq (hstCombined ⟨10, 100⟩ (d 200)) (d 30) = true"),
    ("golden_fp5_zero_rated_is_zero",
     "amountEq zeroRatedTax (d 0) = true"),
    ("golden_fp6_payphone_50c_ontario_13pct",
     "amountEq (payphoneTaxRaw sch8Rate ⟨50, 100⟩) ⟨13, 200⟩ = true"),
    ("golden_fp7_invoice_aggregation_13pct_on_250",
     "amountEq (invoiceTax ⟨13, 100⟩ (d 250)) ⟨65, 2⟩ = true"),
    ("golden_fp8_afb_ipp_drop_15pct_above_10pct_threshold",
     "amountEq (afbIppUseDrop ⟨90, 100⟩ ⟨75, 100⟩) ⟨15, 100⟩ = true"),
    ("golden_fp9_afb_net_tax_deduct_5000_minus_700_300_200",
     "amountEq (afbNetTaxDeduct (d 5000) (d 700) (d 300) (d 200)) (d 3800) = true"),
    ("golden_fp10_convention_excl_600_facility_plus_50pct_of_400_food",
     "amountEq (conventionExcl (d 600) (d 400)) (d 800) = true"),
    ("golden_fp11_ontario_directfile_150_service_hst",
     "amountEq (hstCombined sch8Rate (d 150)) ⟨39, 2⟩ = true"),
    ("golden_fp12_bc_directfile_150_service_gst",
     "amountEq (gstFederal (d 150)) ⟨15, 2⟩ = true"),
]

INTERACTIONS = [
    ("combo_ontario_hst_equals_invoice_13pct_on_100",
     "amountEq (hstCombined sch8Rate (d 100)) (invoiceTax ⟨13, 100⟩ (d 100)) = true"),
    ("combo_payphone_matches_combined_hst_at_100",
     "amountEq (payphoneTaxRaw sch8Rate (d 100)) (hstCombined sch8Rate (d 100)) = true"),
    ("combo_ontario_hst_ge_federal_gst_on_100",
     "amountLe (gstFederal (d 100)) (hstCombined sch8Rate (d 100)) = true"),
    ("combo_zero_rated_le_gst_on_100",
     "amountLe zeroRatedTax (gstFederal (d 100)) = true"),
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
    # Extract Schedule VIII and Schedule IX Parts I–IX directly from official XML
    tree = ET.parse(path)
    root = tree.getroot()
    sched_labels = []
    for sch in root.iter("Schedule"):
        lbl_el = sch.find(".//Label")
        t = lbl_el.text.strip() if lbl_el is not None and lbl_el.text else ""
        if t == "SCHEDULE VIII":
            out["Sch. VIII"] = strip_tags(ET.tostring(sch, encoding="unicode"))
            sched_labels.append("Sch. VIII")
        elif t == "SCHEDULE IX":
            for grp in sch.findall(".//Group"):
                gl = grp.find(".//GroupHeading/Label")
                if gl is not None and gl.text:
                    part = gl.text.strip()  # e.g. "PART I"
                    part_title = "Sch. IX, Part " + part.replace("PART ", "").strip()
                    out[part_title] = strip_tags(ET.tostring(grp, encoding="unicode"))
                    sched_labels.append(part_title)
    return out, sched_labels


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
        "-- Excise Tax Act (E-15): rules block eta-charging-place-of-supply,",
        "-- GST/HST charging, timing, collection, and place of supply (ss. 142-144.1, 165-168, 221, Sch. VIII & IX).",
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
    body_labels = [s["label"] for s in inst["sections"] if s["ctx"] == "body"]
    texts, sched_labels = section_texts(os.path.join(XML_DIR, inst["file"]))
    labels = body_labels + sched_labels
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
