#!/usr/bin/env python3
"""Rules layer: Excise Tax Act (E-15), block eta-registration-filing:
Part IX, Division V — small supplier thresholds (ss. 148, 148.1), net tax and
ITC limitations (s. 225), calculation, remittance, SLFI interim/final returns,
self-assessment, set-off, and net tax refunds (ss. 228, 229), return filing
deadlines (s. 238), mandatory and voluntary registration, taxi business, SLFI
group registration, security, Ministerial registration and cancellation
(ss. 240-242), and reporting periods, elections, and threshold amounts
(ss. 245-251), closed over the 56 live s. 123(1) definitions they use.

Statement hash: stmt-dd1ed330 (claim issue #66).

Schema note: CaLaw.Rules.RuleKind has no separate `deeming` kind, so statutory
deeming and legal-effect rules are encoded as `kind = definition` with `.deeming`
override edges (never marked targetEncoded per docs/rule-shape.md).

Run: python3 tools/rules_eta-registration-filing.py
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
BLOCK = "eta-registration-filing"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "EtaRegistrationFiling.lean")
NAMESPACE = "CaLaw.Rules.EtaRegistrationFiling"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

VARS = {
    "absInterimNetTaxRefund",
    "absNegativeNetTax",
    "associatePrecedingQuarters",
    "associatesAnnualizedTotal",
    "capitalGains",
    "capitalLosses",
    "gifts",
    "grants",
    "itaRevenue",
    "itcClaimed",
    "netTaxAdditions",
    "netTaxDeductions",
    "otherRevenue",
    "personBaseConsideration",
    "personBaseYearDayReciprocal",
    "personPrecedingQuarters",
    "preItcNetTax",
    "priorPeriodAmountsRequiredToBeRemitted",
    "priorPeriodPenaltyInterestInstalmentRepayment",
    "prizes",
    "refundOrRebate",
    "remittanceAmount",
    "satisfactorySecurity",
    "securityMaintained",
    "taxCollectibleOrCollected",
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
    # Part A: Live s. 123(1) definition closure (56 rules: 34 shared + 22 new)
    # =====================================================================
    rule(
        'RF-123-AMOUNT', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “amount” means money, property, or a service, expressed in terms of the amount of money or the value in terms of money of the property or service.',
        quote='amount means money, property or a service, expressed in terms of the amount of money or the value in terms of money of the property or service;',
        def_links=['RF-123-PROPERTY', 'RF-123-SERVICE', 'RF-123-MONEY'],
    ),
    rule(
        'RF-123-BUSINESS', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “business” includes a profession, calling, trade, manufacture, or undertaking of any kind whatever (whether or not engaged in for profit (FR 'avec ou sans but lucratif' resolves EN 'whether the activity or undertaking is engaged in for profit')), and any regular or continuous activity involving the supply of property by way of lease, licence, or similar arrangement, but excludes an office or employment (the s. 123(1) definition of 'office' is outside this block).",
        conditions=['excludes an office or employment'],
        quote='business includes a profession, calling, trade, manufacture or undertaking of any kind whatever, whether the activity or undertaking is engaged in for profit, and any activity engaged in on a regular or continuous basis that involves the supply of property by way of lease, licence or similar arrangement, but does not include an office or employment;',
        def_links=['RF-123-SUPPLY', 'RF-123-PROPERTY'],
    ),
    rule(
        'RF-123-CAPITAL-PROPERTY', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “capital property” of a person means property that is (or would be if the person were an Income Tax Act taxpayer) capital property under the Income Tax Act, other than property in Class 12, 14, 14.1, or 44 of Schedule II to the Income Tax Regulations. External ITA and Regulations classes are outside this block.',
        conditions=['excludes Schedule II Class 12, 14, 14.1, and 44 property under the Income Tax Regulations'],
        quote='capital property , in respect of a person, means property that is, or would be if the person were a taxpayer under the Income Tax Act , capital property of the person within the meaning of that Act, other than property described in Class 12, 14, 14.1 or 44 of Schedule II to the Income Tax Regulations ;',
        def_links=['RF-123-PERSON', 'RF-123-PROPERTY'],
    ),
    rule(
        'RF-123-COMMERCIAL-ACTIVITY', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “commercial activity” of a person means (a) a business carried on by the person (other than a no-REOP business carried on by an individual, personal trust, or all-individual partnership), except to the extent to which the business involves the making of exempt supplies by the person, (b) an adventure or concern of the person in the nature of trade (other than a no-REOP adventure/concern by an individual, personal trust, or all-individual partnership), except to the extent to which the adventure or concern involves the making of exempt supplies by the person, and (c) the making of a supply (other than an exempt supply) by the person of real property of the person, including anything done by the person in the course of or in connection with making that supply. Schedule V and \'personal trust\' (s. 123(1)) are outside this block.',
        conditions=['(a) business carried on by the person (excluding no-REOP business by individual, personal trust, or all-individual partnership), except to the extent to which the business involves making exempt supplies', '(b) adventure or concern in the nature of trade (excluding no-REOP adventure/concern by individual, personal trust, or all-individual partnership), except to the extent to which the adventure or concern involves making exempt supplies', '(c) making of a supply (other than an exempt supply) by the person of real property of the person, including anything done by the person in the course of or in connection with making that supply'],
        quote='commercial activity of a person means (a) a business carried on by the person (other than a business carried on without a reasonable expectation of profit by an individual, a personal trust or a partnership, all of the members of which are individuals), except to the extent to which the business involves the making of exempt supplies by the person,',
        def_links=['RF-123-PERSON', 'RF-123-BUSINESS', 'RF-123-INDIVIDUAL', 'RF-123-EXEMPT-SUPPLY', 'RF-123-SUPPLY', 'RF-123-REAL-PROPERTY', 'RF-123-PROPERTY'],
    ),
    rule(
        'RF-123-CONSIDERATION', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “consideration” includes any amount that is payable for a supply by operation of law.',
        quote='consideration includes any amount that is payable for a supply by operation of law;',
        def_links=['RF-123-AMOUNT', 'RF-123-SUPPLY'],
    ),
    rule(
        'RF-123-COURIER', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “courier” has the meaning assigned by subsection 2(1) of the Customs Act (Customs Act is outside this block).',
        quote='courier has the meaning assigned by subsection 2(1) of the Customs Act ;',
    ),
    rule(
        'RF-123-EMISSION-ALLOWANCE', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “emission allowance” means (a) an allowance, credit or similar instrument (other than a prescribed allowance, credit or instrument) that (i) is issued or created by, or on behalf of, (A) a government, a government of a foreign country, a government of a political subdivision of a country, a supranational organization or an international organization (each referred to as a 'regulator'), (B) a board, commission or other body established by a regulator, or (C) an agency of a regulator, (ii) can be used to satisfy a requirement under (A) a scheme or arrangement implemented by, or on behalf of, a regulator to regulate greenhouse gas emissions, or (B) a prescribed scheme or arrangement, and (iii) represents a specific quantity of greenhouse gas emissions expressed as carbon dioxide equivalent, or (b) a prescribed property.",
        conditions=["(a) non-prescribed allowance, credit, or similar instrument satisfying all three cumulative limbs: (i) issued/created by or on behalf of a regulator or its board/commission/body/agency, (ii) usable to satisfy a requirement under a regulator's greenhouse-gas scheme or prescribed scheme, AND (iii) represents a specific quantity of greenhouse gas emissions expressed as carbon dioxide equivalent", 'OR (b) prescribed property'],
        quote='emission allowance means (a) an allowance, credit or similar instrument (other than a prescribed allowance, credit or instrument) that (i) is issued or created by, or on behalf of,',
        def_links=['RF-123-PRESCRIBED', 'RF-123-PROPERTY', 'RF-123-GOVERNMENT'],
    ),
    rule(
        'RF-123-EXEMPT-SUPPLY', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “exempt supply” means a supply included in Schedule V (outside this block).',
        quote='exempt supply means a supply included in Schedule V;',
        def_links=['RF-123-SUPPLY'],
    ),
    rule(
        'RF-123-IMPROVEMENT', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “improvement” in respect of property of a person means any property or service supplied to, or goods imported by, the person to improve the property, to the extent the consideration paid/payable or value of the goods is (or would be if an Income Tax Act taxpayer) included in determining the cost or, for capital property, the adjusted cost base under the Income Tax Act (outside this block).',
        conditions=['applies to the extent that the consideration paid or payable for the property, service, or imported goods is, or would be (if the person were a taxpayer under the Income Tax Act), included in determining the cost or adjusted cost base of the property for Income Tax Act purposes'],
        quote='improvement , in respect of property of a person, means any property or service supplied to, or goods imported by, the person for the purpose of improving the property,',
        def_links=['RF-123-PROPERTY', 'RF-123-PERSON', 'RF-123-SERVICE', 'RF-123-SUPPLY', 'RF-123-CONSIDERATION', 'RF-123-CAPITAL-PROPERTY', 'RF-123-IMPORT'],
    ),
    rule(
        'RF-123-INDIVIDUAL', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “individual” means a natural person (English version only — 'Version anglaise seulement' in the bilingual statute).",
        quote='individual means a natural person;',
        def_links=['RF-123-PERSON'],
    ),
    rule(
        'RF-123-MINISTER', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “Minister” means the Minister of National Revenue.',
        quote='Minister means the Minister of National Revenue;',
    ),
    rule(
        'RF-123-MONTH', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “month” means a period beginning on a particular day in a calendar month and ending on (a) the day immediately before the day in the next calendar month that has the same calendar number as the particular day, or (b) if the next calendar month does not have a day with that calendar number, the last day of that next calendar month.',
        conditions=['(a) ends on the day immediately before the same calendar day in the next calendar month', '(b) if next calendar month has no such day -> ends on the last day of that next calendar month'],
        quote='month means a period beginning on a particular day in a calendar month and ending on (a) the day immediately before the day in the next calendar month that has the same calendar number as the particular day, or (b) where the next calendar month does not have a day that has the same calendar number as the particular day, the last day of that next calendar month;',
    ),
    rule(
        'RF-123-MUNICIPALITY', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “municipality” means (a) an incorporated city, town, village, metropolitan authority, township, district, county or rural municipality or other incorporated municipal body however designated, and (b) such other local authority as the Minister may determine to be a municipality for the purposes of Part IX.',
        quote='municipality means (a) an incorporated city, town, village, metropolitan authority, township, district, county or rural municipality or other incorporated municipal body however designated, and (b) such other local authority as the Minister may determine to be a municipality for the purposes of this Part;',
        def_links=['RF-123-MINISTER'],
    ),
    rule(
        'RF-123-NON-RESIDENT', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “non-resident” means not resident in Canada (residence deeming rules live in s. 132, outside this block).',
        quote='non-resident means not resident in Canada;',
    ),
    rule(
        'RF-123-PARTICIPATING-PROV', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “participating province” means (a) a province or area referred to in Schedule VIII, excluding the Nova Scotia offshore area and the Newfoundland offshore area except to the extent that offshore activities are carried on in that area, and (b) if there is a sales tax harmonization agreement with the government of a province relating to the new harmonized value-added tax system and the province is a prescribed province, that province (Schedule VIII, offshore definitions, 'sales tax harmonization agreement', and 'new harmonized value-added tax system' are outside this block).",
        conditions=['(a) province or area referred to in Schedule VIII (excluding Nova Scotia and Newfoundland offshore areas except to the extent offshore activities are carried on there)', '(b) prescribed province with a sales tax harmonization agreement with the government of the province relating to the new harmonized value-added tax system'],
        quote='participating province means (a) a province or area referred to in Schedule VIII, but does not include the Nova Scotia offshore area or the Newfoundland offshore area except to the extent that offshore activities are carried on in that area, and (b) if there is a sales tax harmonization agreement with the government of a province relating to the new harmonized value-added tax system and the province is a prescribed province, that province;',
        def_links=['RF-123-PROVINCE', 'RF-123-PRESCRIBED', 'RF-123-GOVERNMENT'],
    ),
    rule(
        'RF-123-PE', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “permanent establishment” of a person means (a) a fixed place of business of the person (including a place of management, branch, office, factory, workshop, mine, oil/gas well, quarry, timberland, or other natural resource extraction site) through which the person makes supplies, or (b) a fixed place of business of another person (excluding a broker, general commission agent, or other independent agent acting in the ordinary course of business) acting in Canada on behalf of the person through whom the person makes supplies in the ordinary course of business. Bilingual parity note: FR para. (b) uses 'mandataire' (agent) and 'dans le cours normal de son entreprise' where EN says 'acting on behalf of'.",
        conditions=['(a) fixed place of business of the person through which the person makes supplies', '(b) fixed place of business of another person (other than a broker, general commission agent, or other independent agent acting in the ordinary course of business) acting in Canada on behalf of the person through whom the person makes supplies in the ordinary course of business'],
        quote='permanent establishment , in respect of a particular person, means (a) a fixed place of business of the particular person, including (i) a place of management, a branch, an office, a factory or a workshop,',
        def_links=['RF-123-PERSON', 'RF-123-BUSINESS', 'RF-123-SUPPLY'],
    ),
    rule(
        'RF-123-PERSON', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “person” means an individual, partnership, corporation, estate of a deceased individual, trust, or a body that is a society, union, club, association, commission, or other organization of any kind. Bilingual parity note: FR omits 'society', renders 'estate of a deceased individual' as 'succession', and adds a sentence covering indefinite pronouns/impersonal formulations.",
        quote='person means an individual, a partnership, a corporation, the estate of a deceased individual, a trust, or a body that is a society, union, club, association, commission or other organization of any kind;',
        def_links=['RF-123-INDIVIDUAL'],
    ),
    rule(
        'RF-123-PERSONAL-PROPERTY', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “personal property” means property that is not real property.',
        quote='personal property means property that is not real property;',
        def_links=['RF-123-PROPERTY', 'RF-123-REAL-PROPERTY'],
    ),
    rule(
        'RF-123-PLACE-OF-AMUSEMENT', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “place of amusement” means any premises or place (whether or not enclosed) at or in any part of which is staged or held any (a) film, slide show, sound and light, or similar presentation, (b) artistic, literary, theatrical, musical, or other performance, entertainment, or exhibition, (c) fair, circus, menagerie, rodeo, or similar event, or (d) race, game of chance, athletic contest, or other contest or game, and includes a museum, historical site, zoo, wildlife or other park, place where bets are placed, and any place, structure, apparatus, machine, or device whose purpose is to provide any type of amusement or recreation.',
        quote='place of amusement means any premises or place, whether or not enclosed, at or in any part of which is staged or held any (a) film, slide show, sound and light or similar presentation,',
        def_links=['RF-123-GAME-OF-CHANCE'],
    ),
    rule(
        'RF-123-PRESCRIBED', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “prescribed” means (a) for a form or the manner of filing a form, authorized by the Minister, (b) for the information to be given on or with a form, specified by the Minister, (c) for the manner of making or filing an election, authorized by the Minister, and (d) in any other case, prescribed by regulation or determined in accordance with rules prescribed by regulation (English version only).',
        quote='prescribed means (a) in the case of a form or the manner of filing a form, authorized by the Minister,',
        def_links=['RF-123-MINISTER'],
    ),
    rule(
        'RF-123-PROPERTY', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “property” means any property — real or personal, movable or immovable, tangible or intangible, corporeal or incorporeal — including a right or interest of any kind, a share, and a chose in action, but excluding money. Bilingual parity note: FR includes 'une action ou une part' and has no express 'chose in action'.",
        conditions=['excludes money'],
        quote='property means any property, whether real or personal, movable or immovable, tangible or intangible, corporeal or incorporeal, and includes a right or interest of any kind, a share and a chose in action, but does not include money;',
        def_links=['RF-123-MONEY'],
    ),
    rule(
        'RF-123-PROVINCE', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “province” includes a participating province.',
        quote='province includes a participating province;',
        def_links=['RF-123-PARTICIPATING-PROV'],
    ),
    rule(
        'RF-123-REAL-PROPERTY', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “real property” includes (a) in respect of property in the Province of Quebec, immovable property and every lease thereof, (b) in respect of property in any other place in Canada, messuages, lands and tenements of every nature and description and every estate or interest in real property, whether legal or equitable, and (c) a mobile home, a floating home and any leasehold or proprietary interest therein ('mobile home', 'floating home', s. 142(3), and Schedule IX Part I s. 2 are outside this block).",
        quote='real property includes (a) in respect of property in the Province of Quebec, immovable property and every lease thereof,',
        def_links=['RF-123-PROPERTY', 'RF-123-PROVINCE'],
    ),
    rule(
        'RF-123-RECIPIENT', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “recipient” of a supply means (a) where consideration is payable under an agreement, the person liable under the agreement to pay it, (b) otherwise where consideration is payable, the person liable to pay it, and (c) where no consideration is payable, the person to whom property is delivered/made available (sale), possession/use is given/made available (non-sale), or the service is rendered; any reference to a person to whom a supply is made is read as a reference to the recipient.',
        conditions=['(a) where consideration for the supply is payable under an agreement for the supply, the person who is liable under the agreement to pay that consideration', '(b) where para. (a) does not apply and consideration is payable for the supply, the person who is liable to pay that consideration', '(c) where no consideration is payable for the supply, the person to whom the property is delivered/made available or the service is rendered', 'any reference to a person to whom a supply is made shall be read as a reference to the recipient of the supply'],
        overrides=[edge('deeming', 'reference to a person to whom a supply is made read as reference to recipient', 'any reference to a person to whom a supply is made shall be read as a reference to the recipient of the supply', "construction direction equating 'person to whom a supply is made' with 'recipient' (FR: 'vaut mention de l’acquéreur')")],
        quote='recipient of a supply of property or a service means (a) where consideration for the supply is payable under an agreement for the supply, the person who is liable under the agreement to pay that consideration,',
        def_links=['RF-123-SUPPLY', 'RF-123-PROPERTY', 'RF-123-SERVICE', 'RF-123-CONSIDERATION', 'RF-123-PERSON', 'RF-123-SALE'],
    ),
    rule(
        'RF-123-REGISTRANT', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “registrant” means a person who is registered, or who is required to be registered, under Subdivision D of Division V (ss. 240 to 242 are encoded in this block).',
        quote='registrant means a person who is registered, or who is required to be registered, under Subdivision D of Division V;',
        def_links=['RF-123-PERSON'],
    ),
    rule(
        'RF-123-REPORTING-PERIOD', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “reporting period” of a person means the reporting period of the person as determined under sections 211.18 and 245 to 251 (s. 211.18 is outside this block; ss. 245 to 251 are encoded in this block).',
        quote='reporting period of a person means the reporting period of the person as determined under sections 211.18 and 245 to 251;',
        def_links=['RF-123-PERSON', 'RF-245-1', 'RF-245-2', 'RF-248-3', 'RF-249-1', 'RF-249-2', 'RF-251-1', 'RF-251-2'],
    ),
    rule(
        'RF-123-RES-COMPLEX', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “residential complex” means (a) that part of a building in which one or more residential units are located, together with reasonably necessary common areas, appurtenances, contiguous land, and proportionate subjacent land, (b) that part of a building that is (i) the whole or part of a semi-detached house, rowhouse unit, residential condominium unit, or other similar premises that is, or is intended to be, a separate parcel or other division of real property owned, or intended to be owned, apart from any other unit in the building, and (ii) a residential unit, together with attributable reasonably necessary common areas, appurtenances, and subjacent/contiguous land, (c) the whole of a building in (a) or premises in (b)(i) owned by or supplied by way of sale to an individual and used primarily as a residence of the individual, a related individual, or a former spouse/common-law partner (together with reasonably necessary appurtenances, common areas where applicable, and subjacent/contiguous land), (d) a mobile home (with appurtenances and reasonably necessary subjacent/contiguous land when affixed outside a residential trailer park site), and (e) a floating home — excluding a building or part of a building (and attributable land and appurtenances) that is a hotel, motel, inn, boarding house, lodging house (FR: 'pension ou gîte semblable'), or other similar premises where the building is NOT described in para. (c) and all or substantially all leases, licences, or similar arrangements provide (or are expected to provide) continuous possession or use of less than 60 days ('residential unit', 'residential condominium unit', 'mobile home', 'floating home', 'residential trailer park', and 'common-law partner' are outside this block).",
        conditions=['includes (a) building part with residential unit(s), (b) semi-detached/rowhouse/condo unit, (c) whole building/premises owned by or sold to an individual used primarily as residence, (d) mobile home (excluding residential trailer park site land), (e) floating home', 'excludes hotel, motel, inn, boarding house, lodging house, or similar premises where NOT described in para. (c) AND all or substantially all leases/licences provide or are expected to provide continuous possession or use of < 60 days'],
        quote='residential complex means (a) that part of a building in which one or more residential units are located, together with',
        def_links=['RF-123-INDIVIDUAL', 'RF-123-PROPERTY', 'RF-123-REAL-PROPERTY', 'RF-123-SALE', 'RF-123-SUPPLY'],
    ),
    rule(
        'RF-123-SALE', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “sale” of property includes any transfer of ownership of the property and any transfer of possession under an agreement to transfer ownership.',
        quote='sale , in respect of property, includes any transfer of the ownership of the property and a transfer of the possession of the property under an agreement to transfer ownership of the property;',
        def_links=['RF-123-PROPERTY'],
    ),
    rule(
        'RF-123-SERVICE', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “service” means anything other than (a) property, (b) money, and (c) anything that is supplied to an employer by a person who is or agrees to become an employee of the employer in the course of or in relation to the office or employment of that person ('employer' and 'office' are outside this block).",
        conditions=['excludes (a) property, (b) money, and (c) employee services supplied to an employer in relation to office or employment'],
        quote='service means anything other than (a) property, (b) money, and (c) anything that is supplied to an employer by a person who is or agrees to become an employee of the employer in the course of or in relation to the office or employment of that person;',
        def_links=['RF-123-PROPERTY', 'RF-123-SUPPLY', 'RF-123-PERSON', 'RF-123-MONEY', 'RF-123-EMPLOYEE'],
    ),
    rule(
        'RF-123-SMALL-SUPPLIER', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “small supplier”, at any time, means a person who is at that time a small supplier under section 148 or 148.1 (encoded in this block; bilingual parity note: FR omits 'at any time ... at that time').",
        quote='small supplier , at any time, means a person who is at that time a small supplier under section 148 or 148.1;',
        def_links=['RF-123-PERSON', 'RF-148-1', 'RF-148-1-PSB', 'RF-148-2', 'RF-148-2-PSB', 'RF-148.1-2'],
    ),
    rule(
        'RF-123-SUPPLIER', '123(1)', '123', 'definition', 'the Act',
        "In section 121, Part IX and Schedules V to X, “supplier” in respect of a supply means the person making the supply (English version only — 'Version anglaise seulement' in the bilingual statute).",
        quote='supplier , in respect of a supply, means the person making the supply;',
        def_links=['RF-123-SUPPLY', 'RF-123-PERSON'],
    ),
    rule(
        'RF-123-SUPPLY', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “supply” means, subject to sections 133 and 134, the provision of property or a service in any manner, including sale, transfer, barter, exchange, licence, rental, lease, gift, or disposition. Sections 133 and 134 are outside this block.',
        overrides=[edge('subjectTo', 'sections 133 and 134', 'subject to sections 133 and 134', 'yields to s. 133 agreement-timing and s. 134 security-interest transfer rules outside this block')],
        quote='supply means, subject to sections 133 and 134, the provision of property or a service in any manner, including sale, transfer, barter, exchange, licence, rental, lease, gift or disposition;',
        def_links=['RF-123-PROPERTY', 'RF-123-SERVICE', 'RF-123-SALE'],
    ),
    rule(
        'RF-123-TAX', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “tax” means tax payable under Part IX.',
        quote='tax means tax payable under this Part;',
    ),
    rule(
        'RF-123-TAXABLE-SUPPLY', '123(1)', '123', 'definition', 'the Act',
        'In section 121, Part IX and Schedules V to X, “taxable supply” means a supply that is made in the course of a commercial activity.',
        quote='taxable supply means a supply that is made in the course of a commercial activity;',
        def_links=['RF-123-SUPPLY', 'RF-123-COMMERCIAL-ACTIVITY'],
    ),
    # --- 22 additional s. 123(1) definitions used by Division V & ss. 148/148.1 ---
    rule(
        "RF-123-ASSESSMENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “assessment” means an assessment under Part IX and includes a reassessment under Part IX.",
        quote="assessment means an assessment under this Part and includes a reassessment under this Part;",
    ),
    rule(
        "RF-123-CALENDAR-QUARTER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “calendar quarter” means a period of three months beginning on the first day of January, April, July or October in each calendar year.",
        quote="calendar quarter means a period of three months beginning on the first day of January, April, July or October in each calendar year;",
        amounts=[("calendar_quarter_months", 3, 1)],
        def_links=["RF-123-MONTH"],
    ),
    rule(
        "RF-123-CHARITY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “charity” means a registered charity or registered Canadian amateur athletic association within the meaning of Income Tax Act s. 248(1), but does not include a public institution (Income Tax Act s. 248(1) is outside this block).",
        conditions=["carve-out: does not include a public institution"],
        quote="charity means a registered charity or registered Canadian amateur athletic association within the meaning assigned to those expressions by subsection 248(1) of the Income Tax Act , but does not include a public institution;",
        def_links=["RF-123-PUBLIC-INSTITUTION"],
    ),
    rule(
        "RF-123-CREDIT-NOTE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “credit note” means a credit note issued under subsection 232(3) (s. 232 is outside this block).",
        quote="credit note means a credit note issued under subsection 232(3);",
    ),
    rule(
        "RF-123-DEBIT-NOTE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “debit note” means a debit note issued under subsection 232(3) (s. 232 is outside this block).",
        quote="debit note means a debit note issued under subsection 232(3);",
    ),
    rule(
        "RF-123-EMPLOYEE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “employee” includes an officer ('officer' in s. 123(1) is outside this block). Bilingual divergence: FR reads 'Est assimilée à un salarié la personne qui reçoit un traitement, une rémunération ou toute autre rétribution' (reaching officers via remuneration received rather than holding an office).",
        quote="employee includes an officer;",
    ),
    rule(
        "RF-123-EXPORT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “export” means export from Canada.",
        quote="export means export from Canada;",
    ),
    rule(
        "RF-123-FINANCIAL-INSTITUTION", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “financial institution”, at any time, means a person who is at that time a financial institution under section 149 (s. 149 is outside this block).",
        quote="financial institution , at any time, means a person who is at that time a financial institution under section 149;",
        def_links=["RF-123-PERSON"],
    ),
    rule(
        "RF-123-FINANCIAL-SERVICE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “financial service” means any service listed in paras. (a)–(m) (including money exchange/transfer, account operation, lending/borrowing/issuing/transferring/underwriting financial instruments, dividends/interest/insurance claims, credit/charge card services, agreeing to provide or arranging for a listed service) and excludes paras. (n)–(t) (including investment/asset management, administrative/data-processing/clearing services, taxable-deemed services, and prescribed services; 'financial instrument' and detailed sub-paras. live outside this block).",
        conditions=[
            "includes listed financial activities in paras. (a)-(m)",
            "excludes paras. (n)-(t) (investment/asset management, administrative/clearing services, taxable-deemed services, prescribed services)",
        ],
        quote="financial service means (a) the exchange, payment, issue, receipt or transfer of money, whether effected by the exchange of currency, by crediting or debiting accounts or otherwise,",
        def_links=["RF-123-MONEY", "RF-123-AMOUNT", "RF-123-SERVICE", "RF-123-SUPPLY", "RF-123-TAXABLE-SUPPLY", "RF-123-PRESCRIBED", "RF-123-CONSIDERATION", "RF-123-PERSON"],
    ),
    rule(
        "RF-123-FISCAL-MONTH", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “fiscal month” of a person means a period determined under section 243 to be the fiscal month of the person (s. 243 is outside this block).",
        quote="fiscal month of a person means a period that is determined under section 243 to be the fiscal month of the person;",
        def_links=["RF-123-PERSON"],
    ),
    rule(
        "RF-123-FISCAL-QUARTER", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “fiscal quarter” of a person means a period determined under section 243 to be the fiscal quarter of the person (s. 243 is outside this block).",
        quote="fiscal quarter of a person means a period that is determined under section 243 to be the fiscal quarter of the person;",
        def_links=["RF-123-PERSON"],
    ),
    rule(
        "RF-123-FISCAL-YEAR", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “fiscal year” of a person means (a) if s. 244.1 applies, the period determined under s. 244.1, (b) if s. 244.1 does not apply and an election under s. 244 is in effect, the elected period, and (c) in all other cases, the taxation year of the person (ss. 244 and 244.1 are outside this block).",
        conditions=[
            "(a) if s. 244.1 applies to the person -> period determined under s. 244.1",
            "(b) if s. 244.1 does not apply and a s. 244 election is in effect -> elected period",
            "(c) in all other cases -> taxation year of the person",
        ],
        quote="fiscal year of a person means (a) if section 244.1 applies to the person, the period determined under that section,",
        def_links=["RF-123-PERSON", "RF-123-TAXATION-YEAR"],
    ),
    rule(
        "RF-123-GAME-OF-CHANCE", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “game of chance” means a lottery or other scheme under which prizes or winnings are awarded by way of chance or by way of a mixture of chance and other factors where the result depends more on chance than on the other factors.",
        quote="game of chance means a lottery or other scheme under which prizes or winnings are awarded by way of chance or by way of a mixture of chance and other factors where the result depends more on chance than on the other factors;",
    ),
    rule(
        "RF-123-GOVERNMENT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “government” means Her Majesty in right of Canada or a province.",
        quote="government means Her Majesty in right of Canada or a province;",
        def_links=["RF-123-PROVINCE"],
    ),
    rule(
        "RF-123-IMPORT", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “import” means import into Canada.",
        quote="import means import into Canada;",
    ),
    rule(
        "RF-123-LFI", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “listed financial institution” means a person referred to in paragraph 149(1)(a) (s. 149 is outside this block).",
        quote="listed financial institution means a person referred to in paragraph 149(1)(a);",
        def_links=["RF-123-PERSON"],
    ),
    rule(
        "RF-123-MONEY", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “money” includes any currency, cheque, promissory note, letter of credit, draft, traveller's cheque, bill of exchange, postal note, money order, postal remittance and other similar instrument, whether Canadian or foreign, excluding currency whose fair market value exceeds its stated legal-tender value in the country of issuance or that is supplied or held for its numismatic value.",
        conditions=[
            "carve-out: does not include currency whose fair market value exceeds its stated legal-tender value in the country of issuance or currency supplied or held for its numismatic value",
        ],
        quote="money includes any currency, cheque, promissory note, letter of credit, draft, traveller’s cheque, bill of exchange, postal note, money order, postal remittance and other similar instrument, whether Canadian or foreign,",
    ),
    rule(
        "RF-123-PUBLIC-INSTITUTION", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “public institution” means a registered charity (within the meaning assigned by Income Tax Act s. 248(1)) that is a school authority, a public college, a university, a hospital authority or a local authority determined under para. (b) of 'municipality' to be a municipality (school/hospital authority, public college, and university definitions in s. 123(1) are outside this block).",
        quote="public institution means a registered charity (within the meaning assigned by subsection 248(1) of the Income Tax Act ) that is a school authority, a public college, a university, a hospital authority or a local authority determined under paragraph (b) of the definition municipality to be a municipality;",
        def_links=["RF-123-MUNICIPALITY"],
    ),
    rule(
        "RF-123-PSB", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “public service body” means a non-profit organization, a charity, a municipality, a school authority, a hospital authority, a public college or a university (non-profit organization, school/hospital authority, public college, and university definitions in s. 123(1) are outside this block).",
        quote="public service body means a non-profit organization, a charity, a municipality, a school authority, a hospital authority, a public college or a university;",
        def_links=["RF-123-CHARITY", "RF-123-MUNICIPALITY"],
    ),
    rule(
        "RF-123-SLFI", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “selected listed financial institution” means, at any time, a listed financial institution who is at that time a selected listed financial institution under subsection 225.2(1) (s. 225.2 is outside this block; bilingual parity note: FR omits 'at any time ... at that time').",
        quote="selected listed financial institution means, at any time, a listed financial institution who is at that time a selected listed financial institution under subsection 225.2(1);",
        def_links=["RF-123-LFI"],
    ),
    rule(
        "RF-123-TAXATION-YEAR", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “taxation year” of a person means (a) where the person is a taxpayer within the meaning of that term in the Income Tax Act (other than an unincorporated person exempt because of ITA s. 149(1) from Part I tax on all or part of taxable income), the ITA taxation year, (b) where the person is a partnership described in ITA s. 249.1(1)(b)(ii), the fiscal period of its business under s. 249.1(1), and (c) in any other case, the period that would be the ITA taxation year if the person were a corporation other than a professional corporation (within the meaning assigned by subsection 248(1) of that Act) (Income Tax Act is outside this block).",
        conditions=[
            "(a) ITA taxpayer (carve-out: excludes an unincorporated person exempt under ITA s. 149(1) from Part I tax on all or part of taxable income)",
            "(b) ITA s. 249.1(1)(b)(ii) partnership -> fiscal period of the business",
            "(c) in any other case -> hypothetical ITA corporate taxation year (excluding professional corporation under ITA s. 248(1))",
        ],
        quote="taxation year of a person means (a) where the person is a taxpayer, within the meaning of that term in the Income Tax Act",
        def_links=["RF-123-PERSON", "RF-123-BUSINESS"],
    ),
    rule(
        "RF-123-TAXI-BUSINESS", "123(1)", "123", "definition", "the Act",
        "In section 121, Part IX and Schedules V to X, “taxi business” means (a) a business carried on in Canada of transporting passengers by taxi or other similar vehicle for fares regulated under Canadian or provincial law, or (b) a business carried on in Canada by a person of transporting passengers for fares by a motor vehicle that would be an ITA s. 248(1) 'automobile' (read without 'a motor vehicle acquired primarily for use as a taxi,' in EN para. (c) and without EN para. (e); FR cites paras. b) and d)) within a particular municipality and its environs if arranged or coordinated through an electronic platform or system, other than, for paragraph (b) only, (i) the part of the business that does not involve the making of taxable supplies by the person, (ii) the operation of a sightseeing service or elementary/secondary school transportation, or (iii) a prescribed business or prescribed activity of a business (Income Tax Act s. 248(1) is outside this block).",
        conditions=[
            "(a) regulated taxi passenger-transport business in Canada, OR",
            "(b) platform-arranged motor-vehicle passenger transport in a municipality/environs (carve-outs for para. (b) only: excludes (i) non-taxable-supply part, (ii) sightseeing or elementary/secondary school transport, (iii) prescribed business/activity)",
        ],
        quote="taxi business means (a) a business carried on in Canada of transporting passengers by taxi or other similar vehicle for fares that are regulated under the laws of Canada or a province,",
        def_links=["RF-123-BUSINESS", "RF-123-PROVINCE", "RF-123-PERSON", "RF-123-MUNICIPALITY", "RF-123-TAXABLE-SUPPLY", "RF-123-SERVICE", "RF-123-PRESCRIBED"],
    ),

    # =====================================================================
    # Part B: Small Suppliers (ss. 148, 148.1) — 8 rules
    # =====================================================================
    rule(
        "RF-148-1", "148(1)", "148", "definition", "a person other than a public service body",
        "Small supplier four-quarter test (general, $30,000): for Part IX, a person (other than a public service body) is a small supplier throughout a particular calendar quarter and the first month immediately following that quarter if total value of the consideration (excluding s. 167.1 goodwill, financial services, and sales of capital property of the person or associate) that became due or was paid without becoming due in the immediately preceding four calendar quarters to the person or an associate (at the beginning of the particular quarter) for worldwide taxable supplies does not exceed `$30,000 + prizes` (EN paras. (b)-(c); FR paras. a)-b)). Here `prizes` is total money paid or payable, and consideration paid or payable for property or a service given, whenever paid or payable, as a prize or winnings in a game of chance (or in satisfaction of a bet) for which the person or associate made a taxable supply of a right to participate (or a deemed s. 187 taxable supply) in those four preceding calendar quarters (zero if no such supply was made). See RF-148-2 and RF-148-3, whose override edges point here. Sections 167.1 and 187 are outside this block.",
        conditions=[
            "person is not a public service body (public service bodies use RF-148-1-PSB with $50,000)",
            "value of four-quarter worldwide taxable-supply consideration of person + associates at beginning of particular quarter (excluding s. 167.1 goodwill, financial services, and capital property sales) <= $30,000 + prizes",
            "prizes = money paid or payable, and consideration paid or payable for property or a service given, as a prize or winnings in a game (or in satisfaction of a bet) for which the person or associate made a taxable supply of a right to participate (or deemed s. 187 supply) in the four preceding calendar quarters; zero if no such supply was made",
        ],
        quote="For the purposes of this Part, a person is a small supplier throughout a particular calendar quarter and the first month immediately following the particular calendar quarter if",
        formula=add(lit(30000), var("prizes")),
        amounts=[
            ("small_supplier_general_dollars", 30000, 1),
            ("small_supplier_lookback_quarters", 4, 1),
            ("small_supplier_grace_months", 1, 1),
        ],
        def_links=["RF-123-PERSON", "RF-123-CALENDAR-QUARTER", "RF-123-MONTH", "RF-123-AMOUNT", "RF-123-CONSIDERATION", "RF-123-BUSINESS", "RF-148-4", "RF-123-TAXABLE-SUPPLY", "RF-123-SUPPLY", "RF-123-FINANCIAL-SERVICE", "RF-123-SALE", "RF-123-CAPITAL-PROPERTY", "RF-123-GAME-OF-CHANCE", "RF-123-MONEY", "RF-123-PROPERTY", "RF-123-SERVICE"],
    ),
    rule(
        "RF-148-1-PSB", "148(1)", "148", "definition", "a public service body",
        "Small supplier four-quarter test (public service body, $50,000): for Part IX, a public service body is a small supplier throughout a particular calendar quarter and the first month immediately following that quarter if total value of the consideration (excluding s. 167.1 goodwill, financial services, and sales of capital property of the person or associate) that became due or was paid without becoming due in the immediately preceding four calendar quarters to the person or an associate (at the beginning of the particular quarter) for worldwide taxable supplies does not exceed `$50,000 + prizes`, where `prizes` is total money paid or payable, and consideration paid or payable for property or a service given (whenever paid or payable), as a prize or winnings in a game or bet for which the person or associate made a taxable supply (or deemed s. 187 supply) in those four preceding calendar quarters. See RF-148-2-PSB and RF-148-3, whose override edges point here.",
        conditions=[
            "person is a public service body",
            "value of four-quarter worldwide taxable-supply consideration of person + associates at beginning of particular quarter (excluding s. 167.1 goodwill, financial services, and capital property sales) <= $50,000 + prizes",
            "prizes = money paid or payable, and consideration paid or payable for property or a service given, as a prize or winnings in a game (or in satisfaction of a bet) for which the person or associate made a taxable supply (or deemed s. 187 supply) in the four preceding calendar quarters; zero if no such supply was made",
        ],
        quote="$30,000 or, where the person is a public service body, $50,000, and",
        formula=add(lit(50000), var("prizes")),
        amounts=[
            ("small_supplier_psb_dollars", 50000, 1),
            ("small_supplier_lookback_quarters", 4, 1),
            ("small_supplier_grace_months", 1, 1),
        ],
        def_links=["RF-123-PERSON", "RF-123-PSB", "RF-123-CALENDAR-QUARTER", "RF-123-MONTH", "RF-123-AMOUNT", "RF-123-CONSIDERATION", "RF-123-BUSINESS", "RF-148-4", "RF-123-TAXABLE-SUPPLY", "RF-123-SUPPLY", "RF-123-FINANCIAL-SERVICE", "RF-123-SALE", "RF-123-CAPITAL-PROPERTY", "RF-123-GAME-OF-CHANCE", "RF-123-MONEY", "RF-123-PROPERTY", "RF-123-SERVICE"],
    ),
    rule(
        "RF-148-2", "148(2)", "148", "definition", "a person other than a public service body",
        "Single-quarter small supplier loss (general, $30,000): notwithstanding s. 148(1), where at any time in a calendar quarter the total value of the consideration (excluding s. 167.1 goodwill, financial services, and sales of capital property of the person or associate) that became due or was paid without becoming due in that calendar quarter to a person (other than a public service body) or an associate of the person at the beginning of that calendar quarter for worldwide taxable supplies exceeds `$30,000 + prizes` — where `prizes` is total money paid or payable, and consideration paid or payable for property or a service given (whenever paid or payable), as a prize or winnings in a game or bet for which the person or associate made a taxable supply (or deemed s. 187 supply) in that calendar quarter — the person is NOT a small supplier throughout the period beginning immediately before that time and ending on the last day of the calendar quarter. Sections 167.1 and 187 are outside this block.",
        conditions=[
            "person is not a public service body (public service bodies use RF-148-2-PSB with $50,000)",
            "value of single-quarter worldwide taxable-supply consideration to the person or an associate of the person at the beginning of that calendar quarter (excluding s. 167.1 goodwill, financial services, and capital property sales) > $30,000 + prizes",
            "prizes = money paid or payable, and consideration paid or payable for property or a service given (whenever paid or payable), as a prize or winnings in a game or bet for which the person or associate made a taxable supply (or deemed s. 187 supply) in that calendar quarter; zero if no such supply was made",
            "loss of small supplier status applies throughout the period beginning immediately before that time and ending on the last day of the calendar quarter",
        ],
        overrides=[
            edge("notwithstanding", "148(1)", "Notwithstanding subsection (1)",
                 "terminates small supplier status mid-quarter immediately before that time when single-quarter consideration exceeds $30,000 + prizes"),
        ],
        quote="Notwithstanding subsection (1), where at any time in a calendar quarter",
        formula=add(lit(30000), var("prizes")),
        amounts=[("small_supplier_general_dollars", 30000, 1)],
        def_links=["RF-123-CALENDAR-QUARTER", "RF-123-AMOUNT", "RF-123-CONSIDERATION", "RF-123-BUSINESS", "RF-123-PERSON", "RF-148-4", "RF-123-TAXABLE-SUPPLY", "RF-123-SUPPLY", "RF-123-FINANCIAL-SERVICE", "RF-123-SALE", "RF-123-CAPITAL-PROPERTY", "RF-123-GAME-OF-CHANCE", "RF-123-MONEY", "RF-123-PROPERTY", "RF-123-SERVICE"],
    ),
    rule(
        "RF-148-2-PSB", "148(2)", "148", "definition", "a public service body",
        "Single-quarter small supplier loss (public service body, $50,000): notwithstanding s. 148(1), where at any time in a calendar quarter the total value of the consideration (excluding s. 167.1 goodwill, financial services, and sales of capital property of the person or associate) that became due or was paid without becoming due in that calendar quarter to a public service body or an associate of the person at the beginning of that calendar quarter for worldwide taxable supplies exceeds `$50,000 + prizes` — where `prizes` is total money paid or payable, and consideration paid or payable for property or a service given (whenever paid or payable), as a prize or winnings in a game or bet for which the person or associate made a taxable supply (or deemed s. 187 supply) in that calendar quarter — the public service body is NOT a small supplier throughout the period beginning immediately before that time and ending on the last day of the calendar quarter. Sections 167.1 and 187 are outside this block.",
        conditions=[
            "person is a public service body",
            "value of single-quarter worldwide taxable-supply consideration to the public service body or an associate at the beginning of that calendar quarter (excluding s. 167.1 goodwill, financial services, and capital property sales) > $50,000 + prizes",
            "prizes = money paid or payable, and consideration paid or payable for property or a service given (whenever paid or payable), as a prize or winnings in a game or bet for which the person or associate made a taxable supply (or deemed s. 187 supply) in that calendar quarter; zero if no such supply was made",
            "loss of small supplier status applies throughout the period beginning immediately before that time and ending on the last day of the calendar quarter",
        ],
        overrides=[
            edge("notwithstanding", "148(1)", "Notwithstanding subsection (1)",
                 "terminates PSB small supplier status mid-quarter immediately before that time when single-quarter consideration exceeds $50,000 + prizes"),
        ],
        quote="the person is not a small supplier throughout the period beginning immediately before that time and ending on the last day of the calendar quarter.",
        formula=add(lit(50000), var("prizes")),
        amounts=[("small_supplier_psb_dollars", 50000, 1)],
        def_links=["RF-123-CALENDAR-QUARTER", "RF-123-AMOUNT", "RF-123-CONSIDERATION", "RF-123-BUSINESS", "RF-123-PERSON", "RF-123-PSB", "RF-148-4", "RF-123-TAXABLE-SUPPLY", "RF-123-SUPPLY", "RF-123-FINANCIAL-SERVICE", "RF-123-SALE", "RF-123-CAPITAL-PROPERTY", "RF-123-GAME-OF-CHANCE", "RF-123-MONEY", "RF-123-PROPERTY", "RF-123-SERVICE"],
    ),
    rule(
        "RF-148-3", "148(3)", "148", "applicationGate", "the Act",
        "Non-application of s. 148 small supplier rules: s. 148 does not apply to (a) a person registered under Subdivision E of Division II (outside this block), or (b) a non-resident person that makes a supply in Canada of admissions in respect of a place of amusement, a seminar, an activity, or an event and whose only business carried on in Canada (FR: 'dont la seule entreprise au Canada', omitting 'carried on') is the making of such supplies. Bilingual gap note: 'admission' has no English s. 123(1) definition; French s. 123(1) defines 'droit d’entrée' (right of access to, entry to, or attendance at the place, seminar, activity, or event), not separately encoded.",
        conditions=[
            "(a) person registered under Subdivision E of Division II, OR",
            "(b) non-resident making a supply in Canada of admissions in respect of a place of amusement, seminar, activity, or event whose only business carried on in Canada is the making of such supplies",
        ],
        overrides=[
            edge("exception", "148(1)", "This section does not apply to",
                 "excludes Subdivision E registrants and non-resident admissions suppliers from s. 148(1) small supplier status"),
            edge("exception", "148(2)", "This section does not apply to",
                 "excludes Subdivision E registrants and non-resident admissions suppliers from s. 148(2)"),
        ],
        quote="This section does not apply to (a) a person registered under Subdivision E of Division II; or (b) a non-resident person that makes a supply in Canada of admissions in respect of a place of amusement, a seminar, an activity or an event and whose only business carried on in Canada is the making of such supplies.",
        def_links=["RF-123-PERSON", "RF-123-NON-RESIDENT", "RF-123-SUPPLY", "RF-123-PLACE-OF-AMUSEMENT", "RF-123-BUSINESS"],
    ),
    rule(
        "RF-148-4", "148(4)", "148", "definition", "the Act",
        "In section 148, “associate” of a particular person at any time means another person who is associated at that time with the particular person (association rules in s. 127 are outside this block).",
        quote="In this section, associate of a particular person at any time means another person who is associated at that time with the particular person.",
        def_links=["RF-123-PERSON"],
    ),
    rule(
        "RF-148.1-1", "148.1(1)", "148.1", "definition", "the Act",
        "In section 148.1, “gross revenue” of a person for a fiscal year means the amount, if any, by which (a) the total of (i) gifts received or receivable (`gifts`), (ii) monetary grants, subsidies, forgivable loans, or other assistance (excluding refunds, rebates, or credits for taxes, duties, or fees imposed by an Act of Parliament or a provincial legislature) received or receivable from a government, municipality, or other public authority (`grants`), (iii) revenue included (or that would be included if the person were an ITA taxpayer) in determining income for the fiscal year from property, a business, an adventure or concern in the nature of trade, or other source not in (ii) (`itaRevenue`), (iv) ITA capital gains for the fiscal year from property dispositions (`capitalGains`), and (v) other revenue of any kind whatever (excluding ITA capital gain/loss amounts) received or receivable (`otherRevenue`) — none previously included under (a) for a preceding fiscal year — exceeds (b) total ITA capital losses for the fiscal year from property dispositions (`capitalLosses`). Income Tax Act is outside this block.",
        conditions=[
            "(i) gifts, (ii) grants, and (v) other revenue are counted when received or receivable under the person's accounting method; (iii) itaRevenue and (iv) capitalGains are counted as included for the fiscal year under the Income Tax Act",
            "excludes any amount already included under para. (a) for a preceding fiscal year",
            "grants exclude refunds, rebates, or credits in respect of taxes, duties, or fees imposed by an Act of Parliament or a provincial legislature",
        ],
        quote="In this section, gross revenue of a person for a fiscal year of the person means the amount, if any, by which",
        formula=excess(
            add(add(add(add(var("gifts"), var("grants")), var("itaRevenue")), var("capitalGains")), var("otherRevenue")),
            var("capitalLosses"),
        ),
        def_links=["RF-123-PERSON", "RF-123-FISCAL-YEAR", "RF-123-AMOUNT", "RF-123-PROVINCE", "RF-123-MONEY", "RF-123-GOVERNMENT", "RF-123-MUNICIPALITY", "RF-123-PROPERTY", "RF-123-BUSINESS"],
    ),
    rule(
        "RF-148.1-2", "148.1(2)", "148.1", "definition", "the Act",
        "Charity and public institution gross-revenue small supplier test: for Part IX, a person that is a charity or a public institution at any time in a particular fiscal year (bilingual parity note: FR 'au cours duquel elle est' lacks 'at any time' and FR marginal note says 'réputés' though the text does not deem) is a small supplier throughout that fiscal year if (a) it is the person's first fiscal year, (b) it is the person's second fiscal year and gross revenue for the first fiscal year was $250,000 or less, or (c) it is a subsequent fiscal year and gross revenue for either of the two immediately preceding fiscal years was $250,000 or less.",
        conditions=[
            "person is a charity or public institution at any time in the particular fiscal year",
            "(a) first fiscal year of the person, OR (b) second fiscal year with first-year gross revenue <= $250,000, OR (c) third+ fiscal year with gross revenue <= $250,000 in either of the two immediately preceding fiscal years",
        ],
        quote="For the purposes of this Part, a person that is a charity or a public institution at any time in a particular fiscal year of the person is a small supplier throughout the particular fiscal year if",
        amounts=[("charity_gross_revenue_threshold_dollars", 250000, 1)],
        def_links=["RF-123-PERSON", "RF-123-CHARITY", "RF-123-PUBLIC-INSTITUTION", "RF-123-FISCAL-YEAR", "RF-148.1-1"],
    ),

    # =====================================================================
    # Part C: Net Tax, Remittance & Refunds (ss. 225, 228, 229) — 35 rules
    # =====================================================================
    rule(
        "RF-225-1", "225(1)", "225", "definition", "the Act",
        "Net tax formula: subject to Subdivision B of Division V (ss. 225–237), the net tax for a particular reporting period of a person is the positive or negative amount `A - B` (unfloored bare subtraction; positive net tax is remittable under s. 228(2)/(2.3) and negative net tax is claimable as a net tax refund under s. 228(3)), where `A` is the total of (a) all amounts that became collectible and all other amounts collected in the period as or on account of Division II tax (`taxCollectibleOrCollected`) and (b) all required Part IX additions to net tax (`netTaxAdditions`), and `B` is the total of (a) all ITCs for the period or a preceding period claimed in the return (`itcClaimed`) and (b) all Part IX net tax deductions claimed in the return (`netTaxDeductions`). Specialized net tax regimes in ss. 225.1–227 and adjustments in ss. 230–237 are outside this block.",
        conditions=[
            "subject to restrictions in ss. 225(2)-(6) and other Subdivision B rules (ss. 225-237)",
        ],
        overrides=[
            edge("subjectTo", "Subdivision B of Division V of Part IX (ss. 225-237)",
                 "Subject to this Subdivision",
                 "yields to s. 225(2)-(6) restrictions and specialized net tax calculation rules in Subdivision B (ss. 225-237)"),
        ],
        quote="Subject to this Subdivision, the net tax for a particular reporting period of a person is the positive or negative amount determined by the formula A - B",
        formula=sub(
            add(var("taxCollectibleOrCollected"), var("netTaxAdditions")),
            add(var("itcClaimed"), var("netTaxDeductions")),
        ),
        def_links=["RF-123-REPORTING-PERIOD", "RF-123-PERSON", "RF-123-AMOUNT", "RF-123-TAX"],
    ),
    rule(
        "RF-225-2", "225(2)", "225", "prohibition", "a person calculating net tax",
        "No double inclusion in A: an amount shall not be included in total A in s. 225(1) for a reporting period to the extent it was included in total A for a preceding reporting period of the person.",
        overrides=[
            edge("exception", "225(1)", "An amount shall not be included in the total for A in the formula set out in subsection (1) for a reporting period of a person to the extent that that amount was included in that total for a preceding reporting period of the person.",
                 "prevents counting the same tax or net tax addition in A across two reporting periods"),
        ],
        quote="An amount shall not be included in the total for A in the formula set out in subsection (1) for a reporting period of a person to the extent that that amount was included in that total for a preceding reporting period of the person.",
        def_links=["RF-123-AMOUNT", "RF-123-REPORTING-PERIOD", "RF-123-PERSON"],
    ),
    rule(
        "RF-225-3", "225(3)", "225", "prohibition", "a person calculating net tax",
        "No double claim in B: an amount shall not be included in total B in s. 225(1) for a particular reporting period to the extent it was claimed or included as an ITC or deduction in determining net tax for a preceding reporting period, UNLESS (a) the person was disentitled in the preceding period solely because the person did not satisfy the requirements of s. 169(4) before the return for that preceding period was filed, AND (b) where the person is claiming the amount in a return for the particular reporting period and the Minister has not disallowed the ITC in assessing net tax (FR: 'lors de l’établissement d’une cotisation') for that preceding period, (i) the person reports the prior claiming error in writing to the Minister at or before filing the return, and (ii) if not reported at least 3 months before the s. 298(1) assessment limitation expires, the person pays the amount and any applicable interest to the Receiver General at or before filing. Sections 169(4) and 298(1) are outside this block.",
        conditions=[
            "bars duplicate ITC or deduction claim in B for an amount already claimed in a preceding reporting period",
            "exception if (a) prior disentitlement was solely for failing s. 169(4) requirements before filing that return AND (b) where claiming in a return for the particular period and the Minister has not disallowed it on assessment, written error report at/before filing plus payment with interest if within 3 months of s. 298(1) limitation expiry",
        ],
        overrides=[
            edge("exception", "225(1)", "An amount shall not be included in the total for B in the formula set out in subsection (1) for a particular reporting period of a person to the extent that the amount was claimed or included as an input tax credit or deduction in determining the net tax for a preceding reporting period of the person",
                 "prevents double-claiming ITCs or deductions in B across reporting periods, with narrow s. 169(4) cure"),
        ],
        quote="An amount shall not be included in the total for B in the formula set out in subsection (1) for a particular reporting period of a person to the extent that the amount was claimed or included as an input tax credit or deduction in determining the net tax for a preceding reporting period of the person unless",
        amounts=[("itc_error_report_before_expiry_months", 3, 1)],
        def_links=["RF-123-AMOUNT", "RF-123-REPORTING-PERIOD", "RF-123-PERSON", "RF-123-MINISTER", "RF-123-MONTH", "RF-123-ASSESSMENT", "RF-225-1"],
    ),
    rule(
        "RF-225-3.1", "225(3.1)", "225", "prohibition", "a person calculating net tax",
        "No inclusion in B for credited or recovered amounts: an amount shall not be included in total B in s. 225(1) for a reporting period to the extent that, before the end of the period, the amount (a) is included in an adjustment, refund, or credit for which a s. 232(3) credit note was received or debit note was issued by the person, or (b) was otherwise rebated, refunded, remitted, or recovered under the ETA or any other Act of Parliament.",
        overrides=[
            edge("exception", "225(1)", "An amount shall not be included in the total for B in the formula set out in subsection (1) for a reporting period of a person to the extent that, before the end of the period, the amount",
                 "bars claiming ITCs/deductions in B for amounts already reversed by credit/debit note or otherwise recovered"),
        ],
        quote="An amount shall not be included in the total for B in the formula set out in subsection (1) for a reporting period of a person to the extent that, before the end of the period, the amount",
        def_links=["RF-123-AMOUNT", "RF-123-REPORTING-PERIOD", "RF-123-PERSON", "RF-123-CREDIT-NOTE", "RF-123-DEBIT-NOTE"],
    ),
    rule(
        "RF-225-4A-i", "225(4)(a)(i)", "225", "prohibition", "a specified person claiming an ITC after late supplier billing",
        "Specified-person ITC time limit (late supplier billing): an ITC of a specified person (s. 225(4.1)) for property or a service supplied by a supplier who did not, before the end of the particular reporting period, charge the tax that became payable during that particular period — where the person pays that tax after the end of the particular reporting period and before the ITC is claimed — shall not be claimed (FR frames s. 225(4) as a filing duty 'doit produire une déclaration ... au plus tard') unless claimed in a Division V return filed on or before the earlier of (A) the return due date for the last reporting period ending within 2 years after the end of the person's fiscal year in which the supplier charges that tax, and (B) the return due date for the last reporting period ending within 4 years after the end of the particular reporting period.",
        conditions=[
            "person is a specified person (s. 225(4.1)) during the particular reporting period",
            "supplier did not charge the tax that became payable during the particular reporting period before the end of that period",
            "person pays that tax after the end of the particular reporting period and before the ITC is claimed",
            "deadline: earlier of (A) 2 years after fiscal year in which supplier charges tax and (B) 4 years after end of particular reporting period",
        ],
        overrides=[
            edge("exception", "225(1)", "An input tax credit of a person for a particular reporting period of the person shall not be claimed by the person unless it is claimed in a return under this Division filed by the person on or before the day that is",
                 "limits specified-person late-billed ITC claims in B to earlier of 2 years from billing fiscal year or 4 years from period"),
        ],
        quote="(i) if the input tax credit is in respect of property or a service supplied to the person by a supplier who did not, before the end of the particular reporting period, charge the tax in respect of the supply that became payable during the particular reporting period and the person pays that tax after the end of the particular reporting period and before the input tax credit is claimed,",
        amounts=[
            ("itc_limit_specified_person_years", 2, 1),
            ("itc_limit_general_years", 4, 1),
        ],
        def_links=["RF-123-PERSON", "RF-123-REPORTING-PERIOD", "RF-225-4.1", "RF-123-PROPERTY", "RF-123-SERVICE", "RF-123-SUPPLIER", "RF-123-TAX", "RF-123-SUPPLY", "RF-123-FISCAL-YEAR"],
    ),
    rule(
        "RF-225-4A-ii", "225(4)(a)(ii)", "225", "prohibition", "a specified person claiming an ITC erroneously claimed by another person",
        "Specified-person ITC time limit (prior erroneous claim by another person): an ITC of a specified person (s. 225(4.1)) that was claimed in a Division V return filed within the 2-year specified-person window by another person who was not entitled to claim it — where the person has paid the tax payable in respect of the acquisition or importation of the property or service — shall not be claimed unless claimed in a Division V return filed on or before the return due date for the last reporting period ending within 4 years after the end of the particular reporting period.",
        conditions=[
            "person is a specified person (s. 225(4.1)) during the particular reporting period",
            "ITC was previously claimed within the 2-year window by another person who was not entitled to claim it",
            "person has paid the tax payable in respect of the acquisition or importation of the property or service",
            "deadline: return due date for last reporting period ending within 4 years after end of particular reporting period",
        ],
        overrides=[
            edge("exception", "225(1)", "An input tax credit of a person for a particular reporting period of the person shall not be claimed by the person unless it is claimed in a return under this Division filed by the person on or before the day that is",
                 "sets 4-year deadline for specified-person ITC previously claimed in error by another person"),
        ],
        quote="(ii) if the input tax credit was claimed in a return under this Division filed, on or before the day on or before which the return under this Division is required to be filed for the last reporting period of the person that ends within two years after the end of the person’s fiscal year that includes the particular reporting period, by another person who was not entitled to claim it and the person has paid the tax payable in respect of the acquisition or importation of the property or service,",
        amounts=[
            ("itc_limit_specified_person_years", 2, 1),
            ("itc_limit_general_years", 4, 1),
        ],
        def_links=["RF-123-PERSON", "RF-123-REPORTING-PERIOD", "RF-225-4.1", "RF-123-FISCAL-YEAR", "RF-123-TAX", "RF-123-IMPORT", "RF-123-PROPERTY", "RF-123-SERVICE"],
    ),
    rule(
        "RF-225-4A-iii", "225(4)(a)(iii)", "225", "prohibition", "a specified person claiming an ITC (general 2-year limit)",
        "Specified-person ITC time limit (general 2-year rule): in any case not covered by s. 225(4)(a)(i) or (ii), an ITC of a specified person (s. 225(4.1)) for a particular reporting period shall not be claimed unless claimed in a Division V return filed on or before the return due date for the last reporting period ending within 2 years after the end of the person's fiscal year that includes the particular reporting period.",
        conditions=[
            "person is a specified person (s. 225(4.1)) during the particular reporting period and neither (a)(i) nor (a)(ii) applies",
            "deadline: return due date for last reporting period ending within 2 years after end of the fiscal year including the particular reporting period",
        ],
        overrides=[
            edge("exception", "225(1)", "An input tax credit of a person for a particular reporting period of the person shall not be claimed by the person unless it is claimed in a return under this Division filed by the person on or before the day that is",
                 "imposes 2-year ITC limitation on specified persons"),
        ],
        quote="(iii) in any other case, the day on or before which the return under this Division is required to be filed for the last reporting period of the person that ends within two years after the end of the person’s fiscal year that includes the particular reporting period;",
        amounts=[("itc_limit_specified_person_years", 2, 1)],
        def_links=["RF-123-PERSON", "RF-123-REPORTING-PERIOD", "RF-225-4.1", "RF-123-FISCAL-YEAR"],
    ),
    rule(
        "RF-225-4B", "225(4)(b)", "225", "prohibition", "a non-specified person claiming an ITC (general 4-year limit)",
        "General ITC time limit (4 years): where the person is not a specified person (s. 225(4.1)) during the particular reporting period, an ITC for that period shall not be claimed unless claimed in a Division V return filed on or before the return due date for the last reporting period ending within 4 years after the end of the particular reporting period.",
        conditions=[
            "person is not a specified person (s. 225(4.1)) during the particular reporting period",
            "deadline: return due date for last reporting period ending within 4 years after end of the particular reporting period",
        ],
        overrides=[
            edge("exception", "225(1)", "An input tax credit of a person for a particular reporting period of the person shall not be claimed by the person unless it is claimed in a return under this Division filed by the person on or before the day that is",
                 "imposes 4-year general ITC limitation on non-specified persons"),
        ],
        quote="(b) where the person is not a specified person during the particular reporting period, the day on or before which the return under this Division is required to be filed for the last reporting period of the person that ends within four years after the end of the particular reporting period; or",
        amounts=[("itc_limit_general_years", 4, 1)],
        def_links=["RF-123-PERSON", "RF-123-REPORTING-PERIOD", "RF-225-4.1"],
    ),
    rule(
        "RF-225-4C", "225(4)(c)", "225", "prohibition", "a person claiming an ITC after post-4-year supplier assessment",
        "Post-4-year supplier-assessment ITC window: where (i) a supplier did not, before the end of the last reporting period ending within 4 years after the particular reporting period, charge the tax that became payable during that particular period and discloses in writing to the person that the Minister has assessed the supplier (FR: 'a établi une cotisation' — omits explicitly stating the supplier was assessed) for that tax, and (ii) the person pays that tax after the end of that last reporting period and before claiming the ITC, the ITC shall not be claimed unless claimed in a Division V return filed on or before the return due date for the reporting period in which the person pays that tax.",
        conditions=[
            "(i) supplier did not charge the tax that became payable during the particular reporting period before end of the 4-year window AND discloses in writing that the Minister assessed the supplier for that tax",
            "(ii) person pays that tax after the 4-year window and before the ITC is claimed",
            "deadline: return due date for the reporting period in which the person pays that tax",
        ],
        overrides=[
            edge("exception", "225(1)", "An input tax credit of a person for a particular reporting period of the person shall not be claimed by the person unless it is claimed in a return under this Division filed by the person on or before the day that is",
                 "opens return-period-of-payment ITC deadline after a post-4-year supplier assessment"),
        ],
        quote="(c) where (i) the input tax credit is in respect of property or a service supplied to the person by a supplier who did not, before the end of the last reporting period of the person that ends within four years after the end of the particular reporting period, charge the tax in respect of the supply that became payable during the particular reporting period and the supplier discloses in writing to the person that the Minister has assessed the supplier for that tax,",
        amounts=[("itc_limit_general_years", 4, 1)],
        def_links=["RF-123-PERSON", "RF-123-REPORTING-PERIOD", "RF-123-PROPERTY", "RF-123-SERVICE", "RF-123-SUPPLIER", "RF-123-TAX", "RF-123-SUPPLY", "RF-123-MINISTER", "RF-123-ASSESSMENT"],
    ),
    rule(
        "RF-225-4.1", "225(4.1)", "225", "definition", "the Act",
        "Meaning of “specified person” for s. 225(4): a person is a specified person during a reporting period if (a) the person is a listed financial institution described in s. 149(1)(a)(i)–(x) during the period, or (b) the person's s. 249(1) threshold amounts exceed $6 million ($6,000,000) for BOTH the fiscal year that includes the period and the previous fiscal year — UNLESS (for a person not a s. 149(1)(a)(i)–(x) listed financial institution) the person is a charity during the period OR all or substantially all of its supplies (other than supplies of financial services) in either of the two immediately preceding fiscal years are taxable supplies.",
        conditions=[
            "(a) listed financial institution under s. 149(1)(a)(i)-(x), OR (b) s. 249(1) threshold amount > $6 million ($6,000,000) in both current and previous fiscal year",
            "carve-out for non-149(1)(a)(i)-(x) persons: NOT a specified person if a charity during the period OR all or substantially all supplies (excluding financial services) in either of the 2 preceding fiscal years are taxable supplies",
        ],
        quote="For the purposes of subsection (4), a person is a specified person during a reporting period of the person if",
        amounts=[("specified_person_threshold_dollars", 6000000, 1)],
        def_links=["RF-123-PERSON", "RF-123-REPORTING-PERIOD", "RF-123-LFI", "RF-249-1", "RF-123-FISCAL-YEAR", "RF-123-CHARITY", "RF-123-SUPPLY", "RF-123-FINANCIAL-SERVICE", "RF-123-TAXABLE-SUPPLY"],
    ),
    rule(
        "RF-225-5", "225(5)", "225", "prohibition", "a registrant making an exempt sale of a residential complex",
        "No post-transfer ITC on exempt sale of residential complex: where a registrant makes an exempt supply by way of sale of a residential complex, the registrant shall not claim an ITC in respect of (a) the last acquisition of the complex or (b) an improvement acquired, imported, or brought into a participating province after last acquisition, in a return filed on or after the day the registrant transfers ownership or possession of the complex to the recipient.",
        overrides=[
            edge("exception", "225(1)", "the registrant shall not claim an input tax credit in respect of",
                 "bars post-transfer ITC claims in B relating to an exempt sale of a residential complex"),
        ],
        quote="Where a registrant makes an exempt supply by way of sale of a residential complex, the registrant shall not claim an input tax credit in respect of",
        def_links=["RF-123-REGISTRANT", "RF-123-EXEMPT-SUPPLY", "RF-123-SALE", "RF-123-RES-COMPLEX", "RF-123-IMPROVEMENT", "RF-123-IMPORT", "RF-123-PARTICIPATING-PROV", "RF-123-RECIPIENT", "RF-123-SUPPLY"],
    ),
    rule(
        "RF-225-6A", "225(6)(a)", "225", "prohibition", "a trustee or bankrupt registrant",
        "Bankruptcy cap on pre-appointment ITCs/deductions: where a Bankruptcy and Insolvency Act trustee is appointed for a bankrupt registrant, total ITCs claimed and amounts deducted in a return filed after appointment for a reporting period ending before appointment shall not exceed `preItcNetTax + priorPeriodAmountsRequiredToBeRemitted + priorPeriodPenaltyInterestInstalmentRepayment` — the total of (i) net tax for that period without ITCs/deductions and (ii) all amounts required under Part IX to be remitted for reporting periods ending before that period plus all amounts payable under Part IX as penalty, interest, an instalment of tax, or a repayment for those periods — UNLESS on or before filing that return all pre-appointment returns (including real property acquisitions) have been filed and all pre-appointment remittances, penalties, interest, instalments, and repayments have been remitted or paid. Bankruptcy and Insolvency Act is outside this block.",
        conditions=[
            "trustee appointed under Bankruptcy and Insolvency Act for bankrupt registrant",
            "return filed after appointment for a pre-appointment reporting period",
            "carve-out: cap lifts if all pre-appointment returns are filed and all pre-appointment amounts are remitted/paid on or before filing",
        ],
        overrides=[
            edge("exception", "225(1)", "the total of all input tax credits claimed, and all amounts deducted, in a return filed after the appointment for a reporting period of the registrant ending before the appointment shall not exceed the total of",
                 "caps B in pre-appointment returns filed after bankruptcy unless pre-appointment compliance is complete"),
        ],
        quote="(a) the total of all input tax credits claimed, and all amounts deducted, in a return filed after the appointment for a reporting period of the registrant ending before the appointment shall not exceed the total of",
        formula=add(
            var("preItcNetTax"),
            add(var("priorPeriodAmountsRequiredToBeRemitted"), var("priorPeriodPenaltyInterestInstalmentRepayment")),
        ),
        def_links=["RF-123-REGISTRANT", "RF-123-AMOUNT", "RF-123-REPORTING-PERIOD", "RF-123-TAX", "RF-123-REAL-PROPERTY", "RF-225-1"],
    ),
    rule(
        "RF-225-6B", "225(6)(b)", "225", "prohibition", "a trustee or bankrupt registrant",
        "Bankruptcy bar on post-appointment claim of pre-appointment ITCs/deductions: where a Bankruptcy and Insolvency Act trustee is appointed for a bankrupt registrant, an ITC or net tax deduction for a reporting period ending before appointment shall not be claimed or deducted in a return for a reporting period ending after appointment (bilingual contestable point: FR reads 'qui prend fin après le mandat du syndic' — after the trustee's mandate — whereas FR (a) and the trailing 'unless' clause use 'nomination', supporting EN 'after the appointment'), UNLESS on or before filing that return all pre-appointment returns (including real property acquisitions) have been filed and all pre-appointment remittances, penalties, interest, instalments, and repayments have been remitted or paid.",
        conditions=[
            "trustee appointed under Bankruptcy and Insolvency Act for bankrupt registrant",
            "pre-appointment ITC/deduction claimed in a return for a reporting period ending after appointment (FR: 'après le mandat du syndic')",
            "carve-out: bar lifts if all pre-appointment returns are filed and all pre-appointment amounts are remitted/paid on or before filing",
        ],
        overrides=[
            edge("exception", "225(1)", "an input tax credit, or an amount that may be deducted in determining net tax, for a reporting period of the registrant ending before the appointment shall not be claimed or deducted in a return for a reporting period of the registrant ending after the appointment,",
                 "bars carrying pre-appointment ITCs/deductions into post-appointment returns unless pre-appointment compliance is complete"),
        ],
        quote="(b) an input tax credit, or an amount that may be deducted in determining net tax, for a reporting period of the registrant ending before the appointment shall not be claimed or deducted in a return for a reporting period of the registrant ending after the appointment,",
        def_links=["RF-123-REGISTRANT", "RF-123-AMOUNT", "RF-123-REPORTING-PERIOD", "RF-123-TAX", "RF-123-REAL-PROPERTY", "RF-225-1"],
    ),
    rule(
        "RF-228-1", "228(1)", "228", "duty", "every person required to file a Division V return",
        "Calculation of net tax in return: every person required to file a return under Division V shall calculate the person's net tax for the reporting period in the return, except where s. 228(2.1) or s. 228(2.3) (SLFI interim/final returns) applies.",
        overrides=[
            edge("exception", "228(2.1)(a)", "except where subsection (2.1) or (2.3) applies in respect of the reporting period.",
                 "defers to s. 228(2.1) interim net tax calculation for SLFI interim returns"),
            edge("exception", "228(2.3)(a)", "except where subsection (2.1) or (2.3) applies in respect of the reporting period.",
                 "defers to s. 228(2.3) final net tax calculation for SLFI final returns"),
        ],
        quote="Every person who is required to file a return under this Division shall, in the return, calculate the net tax of the person for the reporting period for which the return is required to be filed, except where subsection (2.1) or (2.3) applies in respect of the reporting period.",
        def_links=["RF-123-PERSON", "RF-123-REPORTING-PERIOD", "RF-225-1"],
    ),
    rule(
        "RF-228-2", "228(2)", "228", "duty", "a person with positive net tax",
        "Remittance of positive net tax: where the net tax for a reporting period is a positive amount, the person shall (except where s. 228(2.1) or (2.3) applies; source note: FR reads 'sauf les paragraphes (2.1) ou (2.3) s’appliquent', missing 'si') remit that amount to the Receiver General (a) on or before April 30 of the following year if the person is an individual to whom s. 238(1)(a)(ii) applies (calendar-year individual who carried on a business with a June 15 ITA filing-due date), and (b) in any other case, on or before the day on or before which the return for that period is required to be filed.",
        conditions=[
            "net tax for the reporting period is a positive amount and s. 228(2.1)/(2.3) do not apply",
            "(a) individual under s. 238(1)(a)(ii): remit on or before April 30 of following year; (b) otherwise: remit on or before return filing deadline",
        ],
        overrides=[
            edge("exception", "228(2.1)(b)", "except where subsection (2.1) or (2.3) applies in respect of the reporting period,",
                 "defers to s. 228(2.1)(b) SLFI interim payment"),
            edge("exception", "228(2.3)(b)", "except where subsection (2.1) or (2.3) applies in respect of the reporting period,",
                 "defers to s. 228(2.3)(b) SLFI final remittance"),
        ],
        quote="Where the net tax for a reporting period of a person is a positive amount, the person shall, except where subsection (2.1) or (2.3) applies in respect of the reporting period, remit that amount to the Receiver General,",
        def_links=["RF-123-REPORTING-PERIOD", "RF-123-PERSON", "RF-123-AMOUNT", "RF-123-INDIVIDUAL", "RF-225-1"],
    ),
    rule(
        "RF-228-2.1A-INT", "228(2.1)(a)", "228", "definition", "the Act",
        "Part-wide definition of “interim net tax”: in Part IX, subject to s. 228(2.2), “interim net tax” (FR: 'taxe nette provisoire') of a selected listed financial institution required to file an interim return under s. 238(2.1) is the amount that would be the person's net tax for the reporting period if the description of C in s. 225.2(2) were read as the lesser of the financial institution's prescribed provincial percentage for the taxation year and for the immediately preceding taxation year (s. 225.2 and prescribed rules are outside this block).",
        conditions=[
            "person is an SLFI required to file an interim return under s. 238(2.1)",
            "subject to s. 228(2.2) first-fiscal-year modification",
        ],
        overrides=[
            edge("subjectTo", "228(2.2)", "subject to subsection (2.2),",
                 "yields to s. 228(2.2) first-fiscal-year SLFI interim net tax rule"),
            edge("deeming", "description of C in the formula in subsection 225.2(2)",
                 "if the description of C in the formula in subsection 225.2(2) were read as",
                 "modifies element C of s. 225.2(2) to lesser of current and prior taxation year provincial percentages (outside this block)"),
        ],
        quote="the amount (in this Part referred to as the “interim net tax”) that would be the net tax of the person for the reporting period if the description of C in the formula in subsection 225.2(2) were read as",
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-REPORTING-PERIOD", "RF-123-AMOUNT", "RF-123-FINANCIAL-INSTITUTION", "RF-123-PARTICIPATING-PROV", "RF-123-TAXATION-YEAR", "RF-123-PRESCRIBED", "RF-225-1"],
    ),
    rule(
        "RF-228-2.1A", "228(2.1)(a)", "228", "duty", "a selected listed financial institution filing an interim return",
        "SLFI interim net tax calculation duty: where a selected listed financial institution is required to file an interim return for a reporting period under s. 238(2.1), subject to s. 228(2.2), it shall calculate its interim net tax (RF-228-2.1A-INT) in the interim return.",
        conditions=["person is an SLFI required to file an interim return under s. 238(2.1)"],
        overrides=[
            edge("subjectTo", "228(2.2)", "subject to subsection (2.2),",
                 "yields to s. 228(2.2) first-fiscal-year SLFI interim net tax rule"),
        ],
        quote="(a) subject to subsection (2.2), the person shall calculate in the interim return the amount (in this Part referred to as the “interim net tax”) that would be the net tax of the person for the reporting period",
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-REPORTING-PERIOD", "RF-123-AMOUNT", "RF-228-2.1A-INT", "RF-225-1"],
    ),
    rule(
        "RF-228-2.1B", "228(2.1)(b)", "228", "duty", "a selected listed financial institution with positive interim net tax",
        "SLFI interim payment: where a selected listed financial institution is required to file an interim return under s. 238(2.1) and its interim net tax for the reporting period is a positive amount, it shall pay that amount to the Receiver General on account of the net tax it is required to remit under s. 228(2.3)(b) on or before the interim return due date.",
        conditions=[
            "person is an SLFI required to file an interim return under s. 238(2.1)",
            "interim net tax for the reporting period is a positive amount",
        ],
        quote="(b) where the interim net tax for the reporting period is a positive amount, the person shall pay that amount, on account of the person’s net tax for the reporting period that the person is required to remit under paragraph (2.3)(b), to the Receiver General on or before the day on or before which that interim return is required to be filed.",
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-REPORTING-PERIOD", "RF-123-AMOUNT", "RF-228-2.1A-INT", "RF-225-1"],
    ),
    rule(
        "RF-228-2.2", "228(2.2)", "228", "definition", "the Act",
        "SLFI first-fiscal-year interim net tax modification: for s. 228(2.1)(a), where a person becomes a selected listed financial institution during a reporting period ending in a fiscal year beginning on or after April 1, 1997, interim net tax for each reporting period in that fiscal year is calculated as if the description of C in s. 225.2(2) read as the financial institution's prescribed participating-province percentage for the immediately preceding reporting period (s. 225.2 and prescribed rules are outside this block).",
        conditions=["person becomes an SLFI during a reporting period ending in a fiscal year beginning on or after April 1, 1997"],
        overrides=[
            edge("exception", "228(2.1)(a)", "For the purposes of paragraph (2.1)(a), where a person becomes a selected listed financial institution during a reporting period of the person that ends in a fiscal year of the person that begins on or after April 1, 1997, the interim net tax for each reporting period in the fiscal year is",
                 "substitutes immediately-preceding-period percentage in SLFI's first fiscal year"),
            edge("deeming", "description of C in the formula in subsection 225.2(2)",
                 "if the description of C in the formula in subsection 225.2(2) read",
                 "modifies element C of s. 225.2(2) to immediately preceding reporting period percentage (outside this block)"),
        ],
        quote="For the purposes of paragraph (2.1)(a), where a person becomes a selected listed financial institution during a reporting period of the person that ends in a fiscal year of the person that begins on or after April 1, 1997, the interim net tax for each reporting period in the fiscal year is",
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-REPORTING-PERIOD", "RF-123-FISCAL-YEAR", "RF-123-AMOUNT", "RF-123-FINANCIAL-INSTITUTION", "RF-123-PARTICIPATING-PROV", "RF-123-PRESCRIBED", "RF-228-2.1A-INT", "RF-225-1"],
    ),
    rule(
        "RF-228-2.3A", "228(2.3)(a)", "228", "duty", "a selected listed financial institution filing a final return",
        "SLFI final net tax calculation: where a selected listed financial institution is required to file a final return under s. 238(2.1) for a reporting period, it shall calculate its net tax for the reporting period in the final return.",
        conditions=["person is an SLFI required to file a final return under s. 238(2.1) for the reporting period"],
        quote="(a) the person shall calculate in the final return the net tax of the person for the reporting period;",
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-REPORTING-PERIOD", "RF-225-1"],
    ),
    rule(
        "RF-228-2.3B", "228(2.3)(b)", "228", "duty", "a selected listed financial institution with positive net tax in a final return",
        "SLFI final remittance: where a selected listed financial institution required to file a final return under s. 238(2.1) has a positive net tax for the reporting period, it shall remit that amount to the Receiver General on or before the final return due date.",
        conditions=[
            "person is an SLFI required to file a final return under s. 238(2.1)",
            "net tax for the reporting period is a positive amount",
        ],
        quote="(b) where the net tax of the person for the reporting period is a positive amount, the person shall remit that amount to the Receiver General on or before the day on or before which the final return for the reporting period is required to be filed;",
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-REPORTING-PERIOD", "RF-123-AMOUNT", "RF-225-1"],
    ),
    rule(
        "RF-228-2.3C", "228(2.3)(c)", "228", "duty", "a selected listed financial institution filing a final return",
        "SLFI final return reporting of interim amounts: the selected listed financial institution shall report in its final return the positive amount, if any, paid on account of net tax under s. 228(2.1) or the negative amount, if any, claimed in the interim return as an interim net tax refund under s. 228(2.4) (whose magnitude is `absInterimNetTaxRefund` in s. 228(2.3)(d)/(3)(a)).",
        conditions=["person is an SLFI required to file a final return under s. 238(2.1)"],
        quote="(c) the person shall report in the final return the positive amount, if any, that the person paid on account of the person’s net tax for the period under subsection (2.1) or the negative amount, if any, that the person claimed in the interim return for the period as an interim net tax refund for the period under subsection (2.4); and",
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-AMOUNT", "RF-228-2.1A-INT", "RF-225-1"],
    ),
    rule(
        "RF-228-2.3D-i", "228(2.3)(d)(i)", "228", "duty", "a selected listed financial institution that over-claimed an interim net tax refund",
        "SLFI repayment of excess interim refund: where a selected listed financial institution claimed an interim net tax refund under s. 228(2.4) (magnitude `absInterimNetTaxRefund`) that exceeds the net tax refund that would be payable under s. 228(3) had no interim refund been claimed (magnitude `absNegativeNetTax`, i.e., element A of s. 228(3)(a), or 0 when net tax is not negative), it shall pay the excess `excess(absInterimNetTaxRefund, absNegativeNetTax)` to the Receiver General on or before the final return due date. Contestable-overlap note: read literally, (d)(i) also bites when net tax is positive (where `absNegativeNetTax = 0`), overlapping (d)(ii); both demand the full interim refund, and (d)(i) is read as applying when net tax is not positive while (d)(ii) governs positive net tax.",
        conditions=[
            "SLFI claimed an interim net tax refund under s. 228(2.4) (represented as positive magnitude `absInterimNetTaxRefund`)",
            "absInterimNetTaxRefund exceeds the counterfactual net tax refund that s. 228(3) would give had no interim refund been claimed (`absNegativeNetTax`, 0 if net tax is not negative)",
        ],
        overrides=[
            edge("exception", "228(3)(a)",
                 "that would be the net tax refund for the period payable to the person under subsection (3) if the person had not claimed that interim net tax refund",
                 "counterfactual evaluation of s. 228(3)(a) ignoring the interim refund (equals element A = absNegativeNetTax)"),
        ],
        quote="(i) if the interim net tax refund exceeds the amount that would be the net tax refund for the period payable to the person under subsection (3) if the person had not claimed that interim net tax refund, the person shall pay an amount equal to the excess to the Receiver General on or before the day on or before which the final return for the reporting period is required to be filed, and",
        formula=excess(var("absInterimNetTaxRefund"), var("absNegativeNetTax")),
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-AMOUNT", "RF-123-REPORTING-PERIOD", "RF-225-1"],
    ),
    rule(
        "RF-228-2.3D-ii", "228(2.3)(d)(ii)", "228", "duty", "a selected listed financial institution with positive net tax after an interim refund",
        "SLFI repayment of full interim refund on positive net tax: where a selected listed financial institution claimed an interim net tax refund under s. 228(2.4) and its net tax for the period is a positive amount, it shall pay an amount equal to the interim net tax refund (`absInterimNetTaxRefund`, positive magnitude) to the Receiver General on or before the final return due date.",
        conditions=[
            "SLFI claimed an interim net tax refund under s. 228(2.4)",
            "net tax for the reporting period is a positive amount",
        ],
        quote="(ii) if the person’s net tax for the period is a positive amount, the person shall pay an amount equal to the interim net tax refund to the Receiver General on or before the day on or before which the final return for the reporting period is required to be filed.",
        formula=var("absInterimNetTaxRefund"),
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-AMOUNT", "RF-123-REPORTING-PERIOD", "RF-225-1"],
    ),
    rule(
        "RF-228-2.4", "228(2.4)", "228", "permission", "a selected listed financial institution with negative interim net tax",
        "SLFI interim net tax refund claim: where interim net tax under s. 228(2.1)(a) is a negative amount, the selected listed financial institution may claim that amount (represented by positive magnitude `absInterimNetTaxRefund` in s. 228(2.3)(d) and s. 228(3)(a)) in the interim return filed before the final return due date as an interim net tax refund payable by the Minister.",
        conditions=[
            "person is an SLFI whose interim net tax under s. 228(2.1)(a) is a negative amount",
            "claimed in the interim return filed before the final return due date",
        ],
        quote="Where the amount determined in accordance with paragraph (2.1)(a) for a reporting period of a person who is a selected listed financial institution is a negative amount, the person may claim that amount, in the interim return for that reporting period filed before the day on or before which the final return for the period is required to be filed, as an interim net tax refund for the period payable to the person by the Minister.",
        def_links=["RF-123-AMOUNT", "RF-123-REPORTING-PERIOD", "RF-123-PERSON", "RF-123-SLFI", "RF-123-MINISTER", "RF-228-2.1A-INT"],
    ),
    rule(
        "RF-228-3A", "228(3)(a)", "228", "permission", "a selected listed financial institution filing a final return with negative net tax",
        "SLFI final net tax refund claim: where net tax for a reporting period of a selected listed financial institution required to file a final return under s. 238(2.1) is a negative amount, it may claim in the final return as a net tax refund payable by the Minister the amount, if any (bilingual note: EN writes 'the amount, if any, determined by the formula A - B' while FR writes 'le résultat du calcul suivant ... A - B' with no 'éventuel'/'excédent'; `excess` matches EN and s. 228(2.3)(d)(i) clawback of overages), determined by `A - B` (`excess(absNegativeNetTax, absInterimNetTaxRefund)`), where `A` is the absolute value of that negative net tax and `B` is the magnitude (`absInterimNetTaxRefund`) of any interim net tax refund claimed under s. 228(2.4).",
        conditions=[
            "net tax for the reporting period is a negative amount",
            "person is an SLFI required to file a final return for the reporting period under s. 238(2.1)",
            "absInterimNetTaxRefund is the positive magnitude of any interim net tax refund claimed under s. 228(2.4)",
        ],
        quote="(a) where the person is a selected listed financial institution that is required to file a final return for the reporting period under subsection 238(2.1), the person may claim, in the final return for that reporting period as a net tax refund for the period payable to the person by the Minister, the amount, if any, determined by the formula A - B",
        formula=excess(var("absNegativeNetTax"), var("absInterimNetTaxRefund")),
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-REPORTING-PERIOD", "RF-123-MINISTER", "RF-123-AMOUNT", "RF-225-1"],
    ),
    rule(
        "RF-228-3B", "228(3)(b)", "228", "permission", "a person not required to file a final return for the period under s. 238(2.1)",
        "General net tax refund claim: in any case other than s. 228(3)(a) (including an SLFI with a fiscal-year reporting period not filing a s. 238(2.1) final return), where net tax for a reporting period is a negative amount, the person may claim the amount of that negative net tax (magnitude `absNegativeNetTax`) in the return for that reporting period as a net tax refund payable by the Minister.",
        conditions=[
            "net tax for the reporting period is a negative amount",
            "person is not an SLFI required to file a final return for the reporting period under s. 238(2.1)",
        ],
        quote="(b) in any other case, the person may claim in the return for that reporting period the amount of that net tax as a net tax refund for the period, payable to the person by the Minister.",
        formula=var("absNegativeNetTax"),
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-REPORTING-PERIOD", "RF-123-AMOUNT", "RF-123-MINISTER", "RF-225-1"],
    ),
    rule(
        "RF-228-4A", "228(4)(a)", "228", "duty", "a registrant acquiring real property or an emission allowance primarily for commercial activities",
        "Self-assessment by registrant on real property or emission allowance: if Division II tax is payable by a registrant on a supply of real property or an emission allowance, the supplier is neither required to collect nor deemed to have collected the tax, and the registrant acquired the property for use or supply primarily in commercial activities, the registrant shall pay the tax to the Receiver General and report it in the return on or before the return due date for the reporting period in which tax became payable.",
        conditions=[
            "Division II tax payable on real property or emission allowance AND supplier not required to collect and not deemed to have collected the tax",
            "person is a registrant who acquired the property for use or supply primarily in commercial activities",
        ],
        quote="(a) where the person is a registrant and acquired the property for use or supply primarily in the course of commercial activities of the person, the person shall, on or before the day on or before which the person’s return for the reporting period in which the tax became payable is required to be filed, pay the tax to the Receiver General and report the tax in that return; and",
        def_links=["RF-123-TAX", "RF-123-PERSON", "RF-123-SUPPLY", "RF-123-PROPERTY", "RF-123-REAL-PROPERTY", "RF-123-EMISSION-ALLOWANCE", "RF-123-SUPPLIER", "RF-123-REGISTRANT", "RF-123-COMMERCIAL-ACTIVITY", "RF-123-REPORTING-PERIOD"],
    ),
    rule(
        "RF-228-4B", "228(4)(b)", "228", "duty", "any other recipient of real property or an emission allowance where supplier does not collect tax",
        "Self-assessment by non-registrant or non-commercial recipient on real property or emission allowance: in any case not covered by s. 228(4)(a) where Division II tax is payable on real property or an emission allowance and the supplier is neither required to collect nor deemed to have collected the tax, the person shall, on or before the last day of the month following the calendar month in which tax became payable, pay the tax to the Receiver General and file a prescribed return with the Minister.",
        conditions=[
            "Division II tax payable on real property or emission allowance AND supplier not required to collect and not deemed to have collected the tax",
            "s. 228(4)(a) does not apply",
        ],
        quote="(b) in any other case, the person shall, on or before the last day of the month following the calendar month in which the tax became payable, pay the tax to the Receiver General and file with the Minister in prescribed manner a return in respect of the tax in prescribed form containing prescribed information.",
        def_links=["RF-123-TAX", "RF-123-PERSON", "RF-123-SUPPLY", "RF-123-PROPERTY", "RF-123-REAL-PROPERTY", "RF-123-EMISSION-ALLOWANCE", "RF-123-SUPPLIER", "RF-123-MONTH", "RF-123-MINISTER", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-228-6", "228(6)", "228", "definition", "the Act",
        "Set-off of refunds or rebates against remittance: where at any time a person files a return reporting a remittance amount required to be remitted under s. 228(2) or (2.3) or paid under s. 228(2.1) or (4) or Division IV or IV.1, and claims a Part IX (other than Division III) refund or rebate payable at that time in that return or in another return or application filed with it, the person is deemed to have remitted at that time on account of the remittance amount, and the Minister is deemed to have paid at that time on account of the refund or rebate, `lesser(remittanceAmount, refundOrRebate)`. Divisions III, IV, and IV.1 are outside this block.",
        conditions=[
            "person files return reporting an amount required to be remitted under s. 228(2)/(2.3) or paid under s. 228(2.1)/(4) or Division IV/IV.1",
            "person claims a Part IX (other than Division III) refund or rebate payable at that time in that return or an accompanying return/application",
        ],
        overrides=[
            edge("deeming", "person deemed to have remitted at that time lesser of remittance amount and refund/rebate",
                 "the person is deemed to have remitted at that time on account of the person’s remittance amount,",
                 "treats set-off amount as remitted at that time on account of the person's remittance liability"),
            edge("deeming", "Minister deemed to have paid at that time lesser of remittance amount and refund/rebate",
                 "and the Minister is deemed to have paid at that time on account of the refund or rebate, an amount equal to the lesser of the remittance amount and the amount of the refund or rebate.",
                 "treats set-off amount as paid at that time by the Minister on account of the refund or rebate"),
        ],
        quote="Where at any time a person files a particular return under this Part in which the person reports an amount (in this subsection referred to as the “remittance amount”) that is required to be remitted under subsection (2) or (2.3) or paid under subsection (2.1) or (4) or Division IV or IV.1 by the person",
        formula=lesser(var("remittanceAmount"), var("refundOrRebate")),
        def_links=["RF-123-PERSON", "RF-123-AMOUNT", "RF-123-MINISTER"],
    ),
    rule(
        "RF-228-7", "228(7)", "228", "permission", "a person remitting or paying tax",
        "Offset by another person's refund or rebate: a person may, in prescribed circumstances and subject to prescribed conditions and rules, reduce or offset tax required to be remitted under s. 228(2) or (2.3) or paid under s. 228(2.1) or (4) or Division IV or IV.1 at any time by the amount of any Part IX refund or rebate to which another person may at that time be entitled (prescribed regulations are outside this block).",
        conditions=["in prescribed circumstances and subject to prescribed conditions and rules"],
        overrides=[
            edge("subjectTo", "prescribed conditions and rules",
                 "subject to prescribed conditions and rules,",
                 "governed by prescribed offset regulations outside this block"),
        ],
        quote="A person may, in prescribed circumstances and subject to prescribed conditions and rules, reduce or offset the tax that is required to be remitted under subsection (2) or (2.3) or paid under subsection (2.1) or (4) or Division IV or IV.1 by that person at any time by the amount of any refund or rebate to which another person may at that time be entitled under this Part.",
        def_links=["RF-123-PERSON", "RF-123-PRESCRIBED", "RF-123-TAX", "RF-123-AMOUNT"],
    ),
    rule(
        "RF-229-1", "229(1)", "229", "duty", "the Minister",
        "Payment of net tax refund: where a net tax refund payable to a person is claimed in a Division V return, the Minister shall pay the refund to the person with all due dispatch after the return is filed (see ss. 229(2) and (2.1)).",
        conditions=["net tax refund payable to the person is claimed in a return filed under Division V"],
        quote="Where a net tax refund payable to a person is claimed in a return filed under this Division by the person, the Minister shall pay the refund to the person with all due dispatch after the return is filed.",
        def_links=["RF-123-PERSON", "RF-123-MINISTER", "RF-225-1"],
    ),
    rule(
        "RF-229-2", "229(2)", "229", "prohibition", "the Minister",
        "Return-compliance restriction on net tax refund: a net tax refund shall not be paid under s. 229(1) at any time unless all returns of which the Minister has knowledge required to be filed at or before that time by the person under the Excise Tax Act, Income Tax Act, Air Travellers Security Charge Act, Excise Act, 2001, Underused Housing Tax Act, Select Luxury Items Tax Act, and Global Minimum Tax Act have been filed with the Minister (those external Acts are outside this block).",
        conditions=["all returns known to the Minister required at or before that time under the seven listed Acts have been filed"],
        overrides=[
            edge("exception", "229(1)", "A net tax refund for a reporting period of a person shall not be paid to the person under subsection (1) at any time unless all returns of which the Minister has knowledge",
                 "holds back payment of a net tax refund while any known return under the seven listed federal tax Acts is unfiled"),
        ],
        quote="A net tax refund for a reporting period of a person shall not be paid to the person under subsection (1) at any time unless all returns of which the Minister has knowledge and that are required to be filed at or before that time by the person under this Act, the Income Tax Act , the Air Travellers Security Charge Act , the Excise Act, 2001 , the Underused Housing Tax Act , the Select Luxury Items Tax Act and the Global Minimum Tax Act have been filed with the Minister.",
        def_links=["RF-123-REPORTING-PERIOD", "RF-123-PERSON", "RF-123-MINISTER", "RF-225-1"],
    ),
    rule(
        "RF-229-2.1", "229(2.1)", "229", "exemption", "the Minister",
        "Registration-information restriction on net tax refund: the Minister is not required to pay a net tax refund under s. 229(1) to a registrant unless satisfied that all contact, identification, and business-activity information required on the person's s. 240 registration application has been provided and is accurate.",
        conditions=["registrant's s. 240 contact, identification, and business-activity information is not provided or not accurate to the Minister's satisfaction"],
        overrides=[
            edge("exception", "229(1)", "The Minister is not required to pay a net tax refund under subsection (1) to a person that is a registrant unless the Minister is satisfied",
                 "relieves the Minister from paying a registrant's refund until s. 240 registration details are complete and accurate"),
        ],
        quote="The Minister is not required to pay a net tax refund under subsection (1) to a person that is a registrant unless the Minister is satisfied that all information, that is contact information or that is information relating to the identification and business activities of the person, to be given by the person on the application for registration made by the person under section 240 has been provided and is accurate.",
        def_links=["RF-123-MINISTER", "RF-123-PERSON", "RF-123-REGISTRANT", "RF-123-BUSINESS", "RF-225-1"],
    ),
    rule(
        "RF-229-3", "229(3)", "229", "duty", "the Minister",
        "Interest on net tax refund: if a net tax refund is paid under s. 229(1), interest at the prescribed rate shall be paid to the person on the net tax refund (passive voice in both EN and FR; actor inferred as the Minister) for the period beginning 30 days after the later of the day the return is filed with the Minister and the day following the last day of the reporting period, and ending on the day the refund is paid (prescribed interest rate regulations are outside this block).",
        conditions=["a net tax refund for a reporting period is paid to the person under s. 229(1)"],
        quote="If a net tax refund for a reporting period of a person is paid to the person under subsection (1), interest at the prescribed rate shall be paid to the person on the net tax refund for the period beginning on the day that is 30 days after the later of the day the return in which the refund is claimed is filed with the Minister and the day following the last day of the reporting period and ending on the day the refund is paid.",
        amounts=[("refund_interest_delay_days", 30, 1)],
        def_links=["RF-123-REPORTING-PERIOD", "RF-123-PERSON", "RF-123-PRESCRIBED", "RF-123-MINISTER", "RF-225-1"],
    ),

    # =====================================================================
    # Part D: Return Filing Deadlines & Form (s. 238) — 9 rules
    # =====================================================================
    rule(
        "RF-238-1A-i", "238(1)(a)(i)", "238", "duty", "a registrant that is a s. 149(1)(a)(i)-(x) listed financial institution with annual reporting",
        "Annual return filing deadline (LFI): every registrant whose reporting period is (or would, in the absence of s. 251(1), be) the fiscal year and that is a listed financial institution described in s. 149(1)(a)(i)–(x) shall file a return with the Minister within 6 months after the end of the year.",
        conditions=[
            "reporting period is (or would, in the absence of s. 251(1), be) the fiscal year",
            "registrant is a listed financial institution described in s. 149(1)(a)(i)-(x)",
        ],
        overrides=[
            edge("exception", "251(1)", "in the absence of subsection 251(1),",
                 "counterfactual disregard of s. 251(1) stub split when testing whether reporting period is the fiscal year"),
        ],
        quote="(i) if the registrant is a listed financial institution described in any of subparagraphs 149(1)(a)(i) to (x), within six months after the end of the year,",
        amounts=[("annual_return_lfi_months", 6, 1)],
        def_links=["RF-123-REGISTRANT", "RF-123-MINISTER", "RF-123-REPORTING-PERIOD", "RF-123-FISCAL-YEAR", "RF-123-LFI", "RF-123-MONTH"],
    ),
    rule(
        "RF-238-1A-ii", "238(1)(a)(ii)", "238", "duty", "an individual registrant with calendar-year business and June 15 ITA filing-due date",
        "Annual return filing deadline (June 15 individual): every registrant (not covered by s. 238(1)(a)(i)) whose reporting period is (or would, in the absence of s. 251(1), be) the fiscal year, who is an individual with a calendar fiscal year who carried on a business in the year for ITA purposes and whose ITA filing-due date is June 15 of the following year, shall file a return with the Minister on or before June 15 of the following year.",
        conditions=[
            "reporting period is (or would, in the absence of s. 251(1), be) the fiscal year and subpara. (i) does not apply",
            "registrant is an individual whose fiscal year is a calendar year, carried on a business in the year for ITA purposes, and has an ITA filing-due date of June 15 of the following year",
        ],
        overrides=[
            edge("exception", "251(1)", "in the absence of subsection 251(1),",
                 "counterfactual disregard of s. 251(1) stub split when testing whether reporting period is the fiscal year"),
        ],
        quote="(ii) if subparagraph (i) does not apply, the registrant is an individual, the fiscal year is a calendar year and, for the purposes of the Income Tax Act , the individual carried on a business in the year and the filing-due date of the individual for the year is June 15 of the following year, on or before that day, and",
        def_links=["RF-123-REGISTRANT", "RF-123-MINISTER", "RF-123-REPORTING-PERIOD", "RF-123-FISCAL-YEAR", "RF-123-INDIVIDUAL", "RF-123-BUSINESS"],
    ),
    rule(
        "RF-238-1A-iii", "238(1)(a)(iii)", "238", "duty", "any other registrant with annual reporting",
        "Annual return filing deadline (general 3-month rule): every registrant whose reporting period is (or would, in the absence of s. 251(1), be) the fiscal year and to whom neither s. 238(1)(a)(i) nor (ii) applies shall file a return with the Minister within 3 months after the end of the year.",
        conditions=[
            "reporting period is (or would, in the absence of s. 251(1), be) the fiscal year",
            "neither subpara. (i) nor subpara. (ii) applies",
        ],
        overrides=[
            edge("exception", "251(1)", "in the absence of subsection 251(1),",
                 "counterfactual disregard of s. 251(1) stub split when testing whether reporting period is the fiscal year"),
        ],
        quote="(iii) in any other case, within three months after the end of the year; and",
        amounts=[("annual_return_general_months", 3, 1)],
        def_links=["RF-123-REGISTRANT", "RF-123-MINISTER", "RF-123-REPORTING-PERIOD", "RF-123-FISCAL-YEAR", "RF-123-MONTH"],
    ),
    rule(
        "RF-238-1B", "238(1)(b)", "238", "duty", "every registrant in any non-annual case",
        "Periodic return filing deadline (1-month rule): in every case other than s. 238(1)(a), every registrant shall file a return with the Minister for each reporting period within 1 month after the end of the reporting period.",
        conditions=["case other than s. 238(1)(a)"],
        quote="(b) in every other case, within one month after the end of the reporting period of the registrant.",
        amounts=[("periodic_return_months", 1, 1)],
        def_links=["RF-123-REGISTRANT", "RF-123-MINISTER", "RF-123-REPORTING-PERIOD", "RF-123-MONTH"],
    ),
    rule(
        "RF-238-2", "238(2)", "238", "duty", "every person who is not a registrant",
        "Non-registrant return filing: every person who is not a registrant shall file a return with the Minister for each reporting period for which net tax is remittable by the person within 1 month after the end of the reporting period.",
        conditions=["person is not a registrant and has remittable net tax for the reporting period"],
        quote="Every person who is not a registrant shall file a return with the Minister for each reporting period of the person for which net tax is remittable by the person within one month after the end of the reporting period.",
        amounts=[("non_registrant_return_months", 1, 1)],
        def_links=["RF-123-PERSON", "RF-123-REGISTRANT", "RF-123-MINISTER", "RF-123-REPORTING-PERIOD", "RF-123-MONTH", "RF-225-1"],
    ),
    rule(
        "RF-238-2.1", "238(2.1)", "238", "duty", "a selected listed financial institution with monthly or quarterly reporting periods",
        "SLFI interim and final returns: despite s. 238(1)(b) and s. 238(2), if a selected listed financial institution's reporting period is a fiscal month or fiscal quarter, it shall (a) file an interim return with the Minister within 1 month after the end of the period, and (b) file a final return with the Minister within 6 months after the end of the fiscal year in which the period ends.",
        conditions=["SLFI's reporting period is a fiscal month or fiscal quarter"],
        overrides=[
            edge("notwithstanding", "238(1)(b)", "Despite paragraph (1)(b) and subsection (2),",
                 "replaces single 1-month return under s. 238(1)(b) with interim (1-month) + final (6-month post-year-end) returns for SLFIs"),
            edge("notwithstanding", "238(2)", "Despite paragraph (1)(b) and subsection (2),",
                 "replaces s. 238(2) non-registrant single return for SLFIs"),
        ],
        quote="Despite paragraph (1)(b) and subsection (2), if a selected listed financial institution’s reporting period is a fiscal month or fiscal quarter, the financial institution shall",
        amounts=[
            ("slfi_interim_return_months", 1, 1),
            ("slfi_final_return_months", 6, 1),
        ],
        def_links=["RF-123-SLFI", "RF-123-REPORTING-PERIOD", "RF-123-FISCAL-MONTH", "RF-123-FISCAL-QUARTER", "RF-123-FINANCIAL-INSTITUTION", "RF-123-MINISTER", "RF-123-MONTH", "RF-123-FISCAL-YEAR"],
    ),
    rule(
        "RF-238-3A", "238(3)(a)", "238", "duty", "a non-resident supplier of taxable admissions in Canada",
        "Non-resident admissions supplier accelerated return filing: notwithstanding s. 238(1), where in a reporting period a non-resident person makes a taxable supply in Canada of an admission in respect of a place of amusement, seminar, activity, or event, the person shall file a return with the Minister on or before the earlier of (i) the s. 238(1) return due date and (ii) the day the person, or one or more employees of the person who are involved in the commercial activity in which the supply was made, leaves Canada.",
        conditions=["non-resident person makes a taxable supply in Canada of an admission to a place of amusement, seminar, activity, or event in the reporting period"],
        overrides=[
            edge("notwithstanding", "238(1)(a)(i)", "Notwithstanding subsection (1),",
                 "accelerates return filing to departure from Canada if earlier than s. 238(1)(a)(i)"),
            edge("notwithstanding", "238(1)(a)(ii)", "Notwithstanding subsection (1),",
                 "accelerates return filing to departure from Canada if earlier than s. 238(1)(a)(ii)"),
            edge("notwithstanding", "238(1)(a)(iii)", "Notwithstanding subsection (1),",
                 "accelerates return filing to departure from Canada if earlier than s. 238(1)(a)(iii)"),
            edge("notwithstanding", "238(1)(b)", "Notwithstanding subsection (1),",
                 "accelerates return filing to departure from Canada if earlier than s. 238(1)(b)"),
        ],
        quote="(a) file with the Minister a return for that period on or before the earlier of (i) the day on or before which a return for that period is required to be filed under subsection (1), and (ii) the day the person, or one or more employees of the person who are involved in the commercial activity in which the supply was made, leaves Canada; and",
        def_links=["RF-123-REPORTING-PERIOD", "RF-123-NON-RESIDENT", "RF-123-PERSON", "RF-123-TAXABLE-SUPPLY", "RF-123-PLACE-OF-AMUSEMENT", "RF-123-MINISTER", "RF-123-EMPLOYEE", "RF-123-COMMERCIAL-ACTIVITY", "RF-123-SUPPLY"],
    ),
    rule(
        "RF-238-3B", "238(3)(b)", "238", "duty", "a non-resident supplier of taxable admissions in Canada",
        "Non-resident admissions supplier accelerated gross tax remittance: notwithstanding s. 238(1), where s. 238(3) applies, the non-resident person shall, on or before the earlier day under s. 238(3)(a), remit all amounts that became collectible, and all other amounts collected by the person, in the period as or on account of tax under Division II (gross tax collected/collectible, not net tax).",
        conditions=["non-resident person makes a taxable supply in Canada of an admission to a place of amusement, seminar, activity, or event in the reporting period"],
        quote="(b) on or before that earlier day, remit all amounts that became collectible, and all other amounts collected by the person, in the period as or on an account of tax under Division II.",
        def_links=["RF-123-NON-RESIDENT", "RF-123-PERSON", "RF-123-AMOUNT", "RF-123-TAX"],
    ),
    rule(
        "RF-238-4", "238(4)", "238", "duty", "every person filing a Subdivision C return",
        "Return form, information, and manner: every return under Subdivision C of Division V shall be made in prescribed form containing prescribed information and filed in prescribed manner (bilingual divergence: FR omits 'under this Subdivision' — 'La déclaration doit être produite' — and uses 'déterminés par le ministre' rather than 'prescrit').",
        quote="Every return under this Subdivision shall be made in prescribed form containing prescribed information and shall be filed in prescribed manner.",
        def_links=["RF-123-PRESCRIBED"],
    ),

    # =====================================================================
    # Part E: Registration, Ministerial Registration & Cancellation (ss. 240-242) — 43 rules
    # =====================================================================
    rule(
        "RF-240-1", "240(1)", "240", "duty", "every person making a taxable supply in Canada in a commercial activity",
        "Mandatory registration: every person who makes a taxable supply in Canada in the course of a commercial activity engaged in by the person in Canada is required to be registered for Part IX, EXCEPT where (a) the person is a small supplier, (b) the person's only commercial activity is making supplies of real property by way of sale otherwise than in the course of a business, or (c) the person is a non-resident who does not carry on any business in Canada.",
        conditions=[
            "makes a taxable supply in Canada in the course of a commercial activity engaged in by the person in Canada",
            "exceptions: (a) small supplier, (b) only commercial activity is non-business sale of real property, (c) non-resident not carrying on business in Canada",
        ],
        quote="Every person who makes a taxable supply in Canada in the course of a commercial activity engaged in by the person in Canada is required to be registered for the purposes of this Part, except where",
        def_links=["RF-123-PERSON", "RF-123-TAXABLE-SUPPLY", "RF-123-COMMERCIAL-ACTIVITY", "RF-123-SMALL-SUPPLIER", "RF-123-SUPPLY", "RF-123-REAL-PROPERTY", "RF-123-SALE", "RF-123-BUSINESS", "RF-123-NON-RESIDENT"],
    ),
    rule(
        "RF-240-1.1", "240(1.1)", "240", "duty", "every small supplier carrying on a taxi business",
        "Mandatory taxi business registration: notwithstanding s. 240(1), every small supplier who carries on a taxi business is required to be registered for Part IX in respect of that business.",
        conditions=["person is a small supplier carrying on a taxi business"],
        overrides=[
            edge("notwithstanding", "240(1)", "Notwithstanding subsection (1),",
                 "removes the small supplier registration exemption for taxi businesses"),
        ],
        quote="Notwithstanding subsection (1), every small supplier who carries on a taxi business is required to be registered for the purposes of this Part in respect of that business.",
        def_links=["RF-123-SMALL-SUPPLIER", "RF-123-TAXI-BUSINESS", "RF-123-BUSINESS"],
    ),
    rule(
        "RF-240-1.2", "240(1.2)", "240", "duty", "every prescribed selected listed financial institution",
        "Mandatory registration of prescribed SLFIs: every selected listed financial institution that is prescribed is required to be registered for Part IX (SLFI regulations are outside this block).",
        conditions=["selected listed financial institution is prescribed"],
        quote="Every selected listed financial institution that is prescribed is required to be registered for the purposes of this Part.",
        def_links=["RF-123-SLFI", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-240-1.3A", "240(1.3)(a)", "240", "duty", "a prescribed group of selected listed financial institutions",
        "Mandatory registration of prescribed SLFI group: a prescribed group of selected listed financial institutions is required to be registered for Part IX.",
        conditions=["group of selected listed financial institutions is prescribed"],
        quote="The following rules apply in respect of a prescribed group of selected listed financial institutions: (a) the group is required to be registered for the purposes of this Part;",
        def_links=["RF-123-PRESCRIBED", "RF-123-SLFI"],
    ),
    rule(
        "RF-240-1.3B", "240(1.3)(b)", "240", "duty", "a person prescribed in respect of a prescribed SLFI group",
        "Application duty for prescribed SLFI group: a person prescribed in respect of a prescribed group of selected listed financial institutions must apply to the Minister for registration of the group before the prescribed day.",
        conditions=["person is prescribed in respect of a prescribed SLFI group"],
        quote="(b) a person that is prescribed in respect of the group must apply to the Minister for registration of the group before the day that is prescribed;",
        def_links=["RF-123-PERSON", "RF-123-PRESCRIBED", "RF-123-MINISTER", "RF-123-SLFI"],
    ),
    rule(
        "RF-240-1.3C", "240(1.3)(c)", "240", "definition", "the Act",
        "SLFI group members deemed registrants: for a prescribed group of selected listed financial institutions under s. 240(1.3), each member of the group is deemed to be a registrant for Part IX.",
        overrides=[
            edge("deeming", "each member of a prescribed SLFI group deemed a registrant for Part IX",
                 "(c) each member of the group is deemed to be a registrant for the purposes of this Part; and",
                 "confers Part IX registrant status on every member of a prescribed SLFI group"),
        ],
        quote="(c) each member of the group is deemed to be a registrant for the purposes of this Part; and",
        def_links=["RF-123-REGISTRANT", "RF-123-SLFI"],
    ),
    rule(
        "RF-240-1.3D", "240(1.3)(d)", "240", "exemption", "each member of a prescribed SLFI group",
        "No separate registration for SLFI group members: despite ss. 240(1)–(1.2), each member of a prescribed group of selected listed financial institutions is not required to be separately registered.",
        overrides=[
            edge("notwithstanding", "240(1)", "despite subsections (1) to (1.2),",
                 "exempts SLFI group members from separate s. 240(1) registration"),
            edge("notwithstanding", "240(1.1)", "despite subsections (1) to (1.2),",
                 "exempts SLFI group members from separate s. 240(1.1) registration"),
            edge("notwithstanding", "240(1.2)", "despite subsections (1) to (1.2),",
                 "exempts SLFI group members from separate s. 240(1.2) registration"),
        ],
        quote="(d) despite subsections (1) to (1.2), each member of the group is not required to be separately registered.",
        def_links=["RF-123-SLFI"],
    ),
    rule(
        "RF-240-1.4A", "240(1.4)(a)", "240", "duty", "the applicant for an existing SLFI group required to be registered",
        "Listing new SLFI group member on group application: if an SLFI becomes, on a particular day, a member of an existing group that is required to be registered for Part IX, the application for registration of the group under s. 240(1.3)(b) must list the financial institution as a member of the group.",
        conditions=["SLFI becomes a member of an existing group required to be registered for Part IX"],
        quote="If a selected listed financial institution becomes, on a particular day, a member of an existing group that is required to be registered for the purposes of this Part or that is registered under this Subdivision, the following rules apply: (a) if the group is required to be registered, the application for the registration of the group under paragraph (1.3)(b) must list the financial institution as a member of the group;",
        def_links=["RF-123-SLFI", "RF-123-FINANCIAL-INSTITUTION"],
    ),
    rule(
        "RF-240-1.4B", "240(1.4)(b)", "240", "duty", "the new SLFI member or the person prescribed in respect of the registered group",
        "30-day application to add new SLFI member to registered group: if an SLFI becomes, on a particular day, a member of an existing group already registered under Subdivision D, the financial institution or the person prescribed for s. 240(1.3)(b) must apply to the Minister before the day that is 30 days after the particular day to add the financial institution to the group registration.",
        conditions=["SLFI becomes a member of an existing group registered under Subdivision D"],
        quote="(b) if the group is registered, the financial institution or the person that is prescribed in respect of the group for the purpose of paragraph (1.3)(b) must, before the day that is 30 days after the particular day, apply to the Minister to add the financial institution to the registration of the group;",
        amounts=[("slfi_group_addition_deadline_days", 30, 1)],
        def_links=["RF-123-SLFI", "RF-123-FINANCIAL-INSTITUTION", "RF-123-PERSON", "RF-123-PRESCRIBED", "RF-123-MINISTER"],
    ),
    rule(
        "RF-240-1.4C", "240(1.4)(c)", "240", "definition", "the Act",
        "New SLFI group member deemed registrant: an SLFI joining an existing group that is required to be registered or is registered under Subdivision D on a particular day is deemed to be a registrant for Part IX as of that particular day.",
        conditions=["SLFI becomes a member of an existing group required to be registered or registered under Subdivision D"],
        overrides=[
            edge("deeming", "new SLFI group member deemed a registrant as of joining day",
                 "(c) the financial institution is deemed to be a registrant for the purposes of this Part as of the particular day; and",
                 "confers Part IX registrant status on the joining SLFI from its joining date"),
        ],
        quote="(c) the financial institution is deemed to be a registrant for the purposes of this Part as of the particular day; and",
        def_links=["RF-123-SLFI", "RF-123-FINANCIAL-INSTITUTION", "RF-123-REGISTRANT"],
    ),
    rule(
        "RF-240-1.4D", "240(1.4)(d)", "240", "exemption", "a new SLFI group member",
        "No separate registration for new SLFI group member: despite ss. 240(1)–(1.2), an SLFI joining an existing group that is required to be registered or is registered under Subdivision D is not required to be separately registered as of the joining day.",
        conditions=["SLFI becomes a member of an existing group required to be registered or registered under Subdivision D"],
        overrides=[
            edge("notwithstanding", "240(1)", "despite subsections (1) to (1.2),",
                 "exempts joining SLFI from separate s. 240(1) registration"),
            edge("notwithstanding", "240(1.1)", "despite subsections (1) to (1.2),",
                 "exempts joining SLFI from separate s. 240(1.1) registration"),
            edge("notwithstanding", "240(1.2)", "despite subsections (1) to (1.2),",
                 "exempts joining SLFI from separate s. 240(1.2) registration"),
        ],
        quote="(d) despite subsections (1) to (1.2), the financial institution is not required to be separately registered as of the particular day.",
        def_links=["RF-123-SLFI", "RF-123-FINANCIAL-INSTITUTION"],
    ),
    rule(
        "RF-240-1.5", "240(1.5)", "240", "duty", "a person required under s. 211.22 to register",
        "Section 211.22 mandatory registration: despite s. 240(1), every person required under s. 211.22 (outside this block) to be registered under Subdivision D is required to be registered for Part IX.",
        conditions=["person is required under s. 211.22 to be registered under Subdivision D"],
        overrides=[
            edge("notwithstanding", "240(1)", "Despite subsection (1),",
                 "overrides s. 240(1) generally where s. 211.22 requires Subdivision D registration"),
        ],
        quote="Despite subsection (1), every person that is required under section 211.22 to be registered under this Subdivision is required to be registered for the purposes of this Part.",
        def_links=["RF-123-PERSON"],
    ),
    rule(
        "RF-240-2", "240(2)", "240", "duty", "every person entering Canada to make taxable supplies of admissions",
        "Non-resident performers / admissions registration: every person (other than a person registered under Subdivision E of Division II) that enters Canada for the purpose of making taxable supplies of admissions in respect of a place of amusement, seminar, activity, or event is required to be registered for Part IX and shall apply to the Minister BEFORE making any such supply. Bilingual gap note: 'admission' has no English s. 123(1) definition; French s. 123(1) defines 'droit d’entrée' (right of access to, entry to, or attendance at the place, seminar, activity, or event), not separately encoded.",
        conditions=[
            "enters Canada for the purpose of making taxable supplies of admissions in respect of a place of amusement, seminar, activity, or event",
            "carve-out: other than a person registered under Subdivision E of Division II",
            "must apply to the Minister before making any such supply",
        ],
        quote="Every person (other than a person registered under Subdivision E of Division II) that enters Canada for the purpose of making taxable supplies of admissions in respect of a place of amusement, a seminar, an activity or an event is required to be registered for the purposes of this Part and shall, before making any such supply, apply to the Minister for registration.",
        def_links=["RF-123-PERSON", "RF-123-TAXABLE-SUPPLY", "RF-123-PLACE-OF-AMUSEMENT", "RF-123-SUPPLY", "RF-123-MINISTER"],
    ),
    rule(
        "RF-240-2.1", "240(2.1)", "240", "duty", "a person required to register under s. 240(1)-(1.2) or (1.5)",
        "30-day registration application deadline: a person required under ss. 240(1)–(1.2) or (1.5) to be registered must apply to the Minister before the day that is 30 days after (a) for a taxi business under (1.1), the day of the first taxable supply in Canada in that business, (a.1) for a prescribed SLFI under (1.2), the prescribed day, (a.2) for a s. 211.22 supplier under (1.5), the first day registration is required under s. 211.22, and (b) in any other case, the day the person first makes a taxable supply in Canada otherwise than as a small supplier in the course of a commercial activity in Canada.",
        conditions=["person is required under any of ss. 240(1) to (1.2) and (1.5) to be registered"],
        quote="A person required under any of subsections (1) to (1.2) and (1.5) to be registered must apply to the Minister for registration before the day that is 30 days after",
        amounts=[("registration_application_deadline_days", 30, 1)],
        def_links=["RF-123-PERSON", "RF-123-MINISTER", "RF-123-TAXI-BUSINESS", "RF-123-TAXABLE-SUPPLY", "RF-123-BUSINESS", "RF-123-SLFI", "RF-123-PRESCRIBED", "RF-123-SMALL-SUPPLIER", "RF-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "RF-240-3", "240(3)", "240", "permission", "an eligible person not required to be registered",
        "Voluntary registration: an application for Part IX registration may be made to the Minister by any person not required to be registered under ss. 240(1), (1.1), (1.2), (1.5), (2), or (4) and not required to be included in, or added to, the registration of a group under (1.3) or (1.4) who satisfies any of paras. (a)–(f): (a) engaged in a commercial activity in Canada; (b) non-resident who in the ordinary course of carrying on business outside Canada (i) regularly solicits orders for export/delivery of TPP to Canada or (ii) has entered into an agreement to supply services to be performed in Canada or IPP to be used in Canada or relating to real property situated in Canada, TPP ordinarily situated in Canada, or services to be performed in Canada; (c) listed financial institution resident in Canada; (d) resident in Canada (s. 132 outside this block) that (i) is a corporation, partnership, or trust owning units (s. 186(0.1)) or holding indebtedness of a s. 186 operating corporation, or (ii) is a corporation acquiring or proposing to acquire all or substantially all full-voting-right shares of another corporation whose property is all or substantially all last manufactured/produced/acquired/imported for exclusive commercial-activity use; (e) recipient of a qualifying supply (s. 167.11(1)), OR of a supply that would be a qualifying supply if the recipient were a registrant, who files a s. 167.11(2) election before the particular day in s. 167.11(7)(a) (FR: 'avant le dernier en date des jours visés à l’alinéa 167.11(7)a)'); or (f) a corporation that would be a temporary member (s. 156(1)) in the absence of para. (a) of that definition (FR: 'elle est une personne morale qui serait un membre temporaire'). Sections 132, 156, 167.11, and 186 are outside this block.",
        conditions=[
            "not required to be registered under s. 240(1), (1.1), (1.2), (1.5), (2), or (4), and not required to be included in, or added to, the registration of a group under (1.3) or (1.4)",
            "satisfies ANY ONE of the following six alternative limbs (a) to (f):",
            "(a) engaged in a commercial activity in Canada",
            "(b) non-resident who in the ordinary course of carrying on business outside Canada (i) regularly solicits orders for TPP export/delivery to Canada, or (ii) agreed to supply Canadian-performed services or IPP to be used in Canada or relating to real property situated in Canada, TPP ordinarily situated in Canada, or services to be performed in Canada",
            "(c) listed financial institution resident in Canada",
            "(d) Canadian-resident (i) corporation, partnership, or trust owning s. 186(0.1) units or holding indebtedness of a s. 186 operating corporation, or (ii) corporation acquiring/proposing to acquire all or substantially all full-voting shares of a corporation all or substantially all of whose property is for exclusive commercial activities",
            "(e) recipient of a s. 167.11(1) qualifying supply, or of a supply that would be a qualifying supply if the recipient were a registrant, who files a s. 167.11(2) election before the s. 167.11(7)(a) day",
            "(f) a corporation that would be a temporary member (s. 156(1)) in the absence of paragraph (a) of that definition",
        ],
        overrides=[
            edge("exception", "paragraph (a) of the definition temporary member in subsection 156(1)",
                 "in the absence of paragraph (a) of that definition.",
                 "counterfactual disregard of para. (a) of s. 156(1) 'temporary member' (outside this block)"),
        ],
        quote="An application for registration for the purposes of this Part may be made to the Minister by any person that is not required under subsection (1), (1.1), (1.2), (1.5), (2) or (4) to be registered, that is not required to be included in, or added to, the registration of a group under subsection (1.3) or (1.4) and that",
        def_links=["RF-123-MINISTER", "RF-123-PERSON", "RF-123-COMMERCIAL-ACTIVITY", "RF-123-NON-RESIDENT", "RF-123-BUSINESS", "RF-123-SUPPLY", "RF-123-PERSONAL-PROPERTY", "RF-123-EXPORT", "RF-123-SERVICE", "RF-123-REAL-PROPERTY", "RF-123-LFI", "RF-123-PROPERTY", "RF-123-IMPORT", "RF-123-RECIPIENT", "RF-123-REGISTRANT"],
    ),
    rule(
        "RF-240-3.1", "240(3.1)", "240", "power", "the Minister",
        "Extended registration for small-supplier taxi business: where a small supplier carrying on a taxi business files a prescribed request with the Minister to have its registration apply to all commercial activities engaged in by the person in Canada, the Minister may approve the request and shall notify the person in writing of the effective date (bilingual note: EN grants explicit discretion 'may approve', while FR frames the request as the supplier's 'peut demander ... Sur approbation de la demande').",
        conditions=["small supplier carrying on a taxi business files a prescribed request to extend registration to all Canadian commercial activities"],
        quote="Where a person who is a small supplier carrying on a taxi business files with the Minister in prescribed manner a request, in prescribed form containing prescribed information, to have the registration of the person apply in respect of all commercial activities engaged in by the person in Canada, the Minister may approve the request and shall thereupon notify the person in writing of the date from which the registration so applies.",
        def_links=["RF-123-PERSON", "RF-123-SMALL-SUPPLIER", "RF-123-TAXI-BUSINESS", "RF-123-MINISTER", "RF-123-PRESCRIBED", "RF-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "RF-240-4A", "240(4)(a)", "240", "definition", "the Act",
        "Prescribed mail/courier suppliers deemed carrying on business in Canada: every person (other than a small supplier), whether or not resident in Canada, who in Canada — whether through an employee or agent or by means of advertising directed at the Canadian market (bilingual divergence: EN 'whether through ... or by means of' can read as illustrative while FR 'par l’intermédiaire d’un salarié ou d’un mandataire ou au moyen d’une publicité' is limitative) — solicits orders for the supply by the person of, or offers to supply, s. 143.1 prescribed property to be sent by mail or courier to a Canadian address is deemed for Part IX to be carrying on business in Canada (s. 143.1 is outside this block).",
        conditions=[
            "person is not a small supplier (applies whether or not resident in Canada)",
            "in Canada, solicits orders for the supply by the person of, or offers to supply, s. 143.1 prescribed property to be sent by mail or courier to a Canadian address (via employee, agent, or Canadian-directed advertising)",
        ],
        overrides=[
            edge("deeming", "person soliciting s. 143.1 prescribed mail/courier property deemed carrying on business in Canada",
                 "(a) shall be deemed, for the purposes of this Part, to be carrying on business in Canada; and",
                 "deems qualifying mail/courier suppliers (resident or non-resident) to be carrying on business in Canada"),
        ],
        quote="Every person (other than a small supplier), whether or not resident in Canada, who, in Canada, whether through an employee or agent or by means of advertising directed at the Canadian market, solicits orders for the supply by the person of, or offers to supply, property that is prescribed property for the purposes of section 143.1 and that is to be sent by mail or courier to the recipient at an address in Canada (a) shall be deemed, for the purposes of this Part, to be carrying on business in Canada; and",
        def_links=["RF-123-PERSON", "RF-123-SMALL-SUPPLIER", "RF-123-EMPLOYEE", "RF-123-SUPPLY", "RF-123-PROPERTY", "RF-123-PRESCRIBED", "RF-123-COURIER", "RF-123-RECIPIENT", "RF-123-BUSINESS"],
    ),
    rule(
        "RF-240-4B", "240(4)(b)", "240", "duty", "a non-small-supplier soliciting s. 143.1 prescribed mail/courier property in Canada",
        "Mandatory registration for prescribed mail/courier suppliers: every person (other than a small supplier), whether or not resident in Canada, who in Canada (via employee, agent, or Canadian-directed advertising) solicits orders for the supply by the person of, or offers to supply, s. 143.1 prescribed property to be sent by mail or courier to a Canadian address is required to be registered for Part IX.",
        conditions=[
            "person is not a small supplier",
            "in Canada, solicits orders for the supply by the person of, or offers to supply, s. 143.1 prescribed property to be sent by mail or courier to a Canadian address",
        ],
        quote="(b) is required to be registered for the purposes of this Part.",
        def_links=["RF-123-PERSON", "RF-123-SMALL-SUPPLIER", "RF-123-EMPLOYEE", "RF-123-SUPPLY", "RF-123-PROPERTY", "RF-123-PRESCRIBED", "RF-123-COURIER", "RF-123-RECIPIENT"],
    ),
    rule(
        "RF-240-5", "240(5)", "240", "duty", "every registration applicant",
        "Registration application form and manner: an application for registration, or to be added to a group registration, is to be filed with the Minister in prescribed manner and made in prescribed form containing prescribed information.",
        quote="An application for registration, or an application to be added to the registration of a group, is to be filed with the Minister in prescribed manner and is to be made in prescribed form containing prescribed information.",
        def_links=["RF-123-MINISTER", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-240-6", "240(6)", "240", "duty", "a non-resident without a Canadian permanent establishment who applies or is required to be registered",
        "Security requirement for non-residents without permanent establishment: every person who (a) is not resident in Canada (or would not be resident but for s. 132(2)), (b) does not have a permanent establishment in Canada (or would not have one but for para. (b) of s. 123(1) 'permanent establishment'), and (c) applies or is required to be registered for Part IX (FR: 'tenu d’être un inscrit') shall give and thereafter maintain security, in an amount and a form satisfactory to the Minister, that the person will pay or remit all Part IX amounts. Section 132 is outside this block.",
        conditions=[
            "(a) not resident in Canada (or would not be resident but for s. 132(2))",
            "(b) no permanent establishment in Canada (or would not have one but for para. (b) of s. 123(1) 'permanent establishment')",
            "(c) applies or is required to be registered for Part IX",
        ],
        overrides=[
            edge("exception", "subsection 132(2)",
                 "would not, but for subsection 132(2), be resident in Canada,",
                 "counterfactual disregard of s. 132(2) deemed Canadian residence (outside this block)"),
            edge("exception", "123(1)",
                 "would not, but for paragraph (b) of the definition permanent establishment in subsection 123(1), have such an establishment,",
                 "counterfactual disregard of para. (b) of RF-123-PE (agent permanent establishment)"),
        ],
        quote="Every person who (a) is not resident in Canada or would not, but for subsection 132(2), be resident in Canada, (b) does not have a permanent establishment in Canada or would not, but for paragraph (b) of the definition permanent establishment in subsection 123(1), have such an establishment, and (c) applies or is required to be registered for the purposes of this Part shall give and thereafter maintain security, in an amount and a form satisfactory to the Minister, that the person will pay or remit all amounts payable or remittable by the person under this Part.",
        def_links=["RF-123-PERSON", "RF-123-NON-RESIDENT", "RF-123-PE", "RF-123-AMOUNT", "RF-123-MINISTER"],
    ),
    rule(
        "RF-240-7", "240(7)", "240", "power", "the Minister",
        "Ministerial retention of security shortfall: where a s. 240(6) person fails to give or maintain security in an amount satisfactory to the Minister (bilingual divergence: FR 'ne se conforme pas ou cesse de se conformer au paragraphe (6)' triggers on any s. 240(6) non-compliance including form, and FR (b) omits 'if any'), the Minister may retain as security out of any amount that may be or may become payable under Part IX to the person up to `excess(satisfactorySecurity, securityMaintained)`, and the amount retained is deemed (c) paid at that time by the Minister to the person and (d) given immediately after that time by the person as s. 240(6) security.",
        conditions=["s. 240(6) person fails to give or maintain security in an amount satisfactory to the Minister (FR: fails to comply with s. 240(6))"],
        overrides=[
            edge("deeming", "retained shortfall deemed paid at that time by Minister to the person",
                 "(c) to have been paid, at that time, by the Minister to the person, and",
                 "discharges Minister's payment obligation for the retained amount"),
            edge("deeming", "retained shortfall deemed given immediately after that time by the person as s. 240(6) security",
                 "(d) to have been given, immediately after that time, by the person as security in accordance with subsection (6).",
                 "satisfies the person's s. 240(6) security obligation for the retained amount"),
        ],
        quote="Where, at any time, a person referred to in subsection (6) fails to give or maintain, as required under that subsection, security in an amount satisfactory to the Minister, the Minister may retain as security, out of any amount that may be or may become payable under this Part to the person, an amount not exceeding the amount by which",
        formula=excess(var("satisfactorySecurity"), var("securityMaintained")),
        def_links=["RF-123-PERSON", "RF-123-AMOUNT", "RF-123-MINISTER"],
    ),
    rule(
        "RF-241-1", "241(1)", "241", "power", "the Minister",
        "Registration by Minister: the Minister may register any applicant and, upon doing so, must assign a registration number and notify the person in writing of the registration number and effective date.",
        quote="The Minister may register any person that applies for registration and, upon doing so, must assign a registration number to the person and notify the person in writing of the registration number and the effective date of the registration.",
        def_links=["RF-123-MINISTER", "RF-123-PERSON"],
    ),
    rule(
        "RF-241-1.1", "241(1.1)", "241", "power", "the Minister",
        "SLFI group registration power and notice: if a person applies to register a prescribed s. 240(1.3) SLFI group, the Minister may register the group and, upon doing so, must assign a group registration number and notify in writing the prescribed s. 240(1.3)(b) person and each financial institution listed on the application of the registration number and effective date.",
        conditions=["person applies to register a group of SLFIs prescribed for s. 240(1.3)"],
        quote="If a person applies to register a group of selected listed financial institutions that is prescribed for the purposes of subsection 240(1.3), the Minister may register the group and, upon doing so, the following rules apply: (a) the Minister must assign a registration number to the group and notify in writing the person that is prescribed in respect of the group for the purpose of paragraph 240(1.3)(b) and each financial institution listed on the application of the registration number and the effective date of the registration of the group;",
        def_links=["RF-123-PERSON", "RF-123-SLFI", "RF-123-PRESCRIBED", "RF-123-MINISTER", "RF-123-FINANCIAL-INSTITUTION"],
    ),
    rule(
        "RF-241-1.1B", "241(1.1)(b)", "241", "definition", "the Act",
        "Automatic cancellation of prior individual registrations on SLFI group registration: upon registration of an SLFI group under s. 241(1.1), for each member of the group registered under Subdivision D on the day preceding the effective date, that individual registration is cancelled by operation of law as of the effective date of the group registration.",
        conditions=["Minister registers an SLFI group under s. 241(1.1) and a group member was registered under Subdivision D on the day before the effective date"],
        quote="(b) for each member of the group that is registered under this Subdivision on the day preceding the effective date, that registration is cancelled as of the effective date of the registration of the group; and",
        def_links=["RF-123-SLFI", "RF-123-REGISTRANT"],
    ),
    rule(
        "RF-241-1.1C", "241(1.1)(c)", "241", "definition", "the Act",
        "SLFI group members deemed registered under group number: upon group registration under s. 241(1.1), each member of the group is deemed, for Part IX other than s. 242, (1) to be registered under Subdivision D as of the effective date and (2) to have a registration number that is the same as the group's registration number.",
        conditions=["Minister registers an SLFI group under s. 241(1.1)"],
        overrides=[
            edge("deeming", "each SLFI group member deemed registered under Subdivision D (except for s. 242)",
                 "(c) each member of the group is deemed, for the purposes of this Part other than section 242, to be registered under this Subdivision as of the effective date of the registration of the group",
                 "treats each SLFI group member as registered under Subdivision D except for s. 242 cancellation"),
            edge("deeming", "each SLFI group member deemed to have the group's registration number",
                 "and to have a registration number that is the same as the registration number of the group.",
                 "assigns the group's registration number to each member by deeming"),
        ],
        quote="(c) each member of the group is deemed, for the purposes of this Part other than section 242, to be registered under this Subdivision as of the effective date of the registration of the group and to have a registration number that is the same as the registration number of the group.",
        def_links=["RF-123-SLFI", "RF-123-REGISTRANT"],
    ),
    rule(
        "RF-241-1.2", "241(1.2)", "241", "power", "the Minister",
        "Addition of new SLFI member to group registration: on application under s. 240(1.4)(b), the Minister may add the SLFI to the group registration and, upon doing so, must notify in writing the prescribed s. 240(1.3)(b) person and the financial institution of the effective date of the addition.",
        conditions=["application is made under s. 240(1.4)(b) to add an SLFI to a group registration"],
        quote="If an application is made to add a selected listed financial institution to the registration of a group under paragraph 240(1.4)(b), the Minister may add the financial institution to the registration and, upon doing so, the following rules apply: (a) the Minister must notify in writing the person that is prescribed in respect of the group for the purpose of paragraph 240(1.3)(b) and the financial institution of the effective date of the addition to the registration;",
        def_links=["RF-123-SLFI", "RF-123-MINISTER", "RF-123-FINANCIAL-INSTITUTION", "RF-123-PERSON", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-241-1.2B", "241(1.2)(b)", "241", "definition", "the Act",
        "Automatic cancellation of added SLFI's prior registration: upon adding an SLFI to a group registration under s. 241(1.2), if the financial institution was registered under Subdivision D on the day preceding the effective date, that individual registration is cancelled by operation of law as of the effective date.",
        conditions=["Minister adds an SLFI to a group registration under s. 241(1.2) and the SLFI was registered under Subdivision D on the day before the effective date"],
        quote="(b) if the financial institution is registered under this Subdivision on the day preceding the effective date, that registration of the financial institution is cancelled as of the effective date; and",
        def_links=["RF-123-FINANCIAL-INSTITUTION", "RF-123-REGISTRANT"],
    ),
    rule(
        "RF-241-1.2C", "241(1.2)(c)", "241", "definition", "the Act",
        "Added SLFI member deemed registered under group number: upon addition under s. 241(1.2), the financial institution is deemed, for Part IX other than s. 242, (1) to be registered under Subdivision D as of the effective date and (2) to have a registration number that is the same as the group's registration number.",
        conditions=["Minister adds an SLFI to a group registration under s. 241(1.2)"],
        overrides=[
            edge("deeming", "added SLFI member deemed registered under Subdivision D (except for s. 242)",
                 "(c) the financial institution is deemed, for the purposes of this Part other than section 242, to be registered under this Subdivision as of the effective date",
                 "treats added SLFI member as registered under Subdivision D except for s. 242"),
            edge("deeming", "added SLFI member deemed to have the group's registration number",
                 "and to have a registration number that is the same as the registration number of the group.",
                 "assigns the group's registration number to the added member by deeming"),
        ],
        quote="(c) the financial institution is deemed, for the purposes of this Part other than section 242, to be registered under this Subdivision as of the effective date and to have a registration number that is the same as the registration number of the group.",
        def_links=["RF-123-FINANCIAL-INSTITUTION", "RF-123-SLFI", "RF-123-REGISTRANT"],
    ),
    rule(
        "RF-241-1.3", "241(1.3)", "241", "power", "the Minister",
        "Notice of intent to register: if the Minister has reason to believe an unregistered person is required to be registered for Part IX and has failed to apply as and when required, the Minister may send a written “notice of intent” proposing to register the person under s. 241(1.5).",
        conditions=["Minister has reason to believe a person not registered under Subdivision D is required to be registered for Part IX and has failed to apply as and when required"],
        quote="If the Minister has reason to believe that a person that is not registered under this Subdivision is required to be registered for the purposes of this Part and has failed to apply for registration under this Subdivision as and when required, the Minister may send a notice in writing (in this section referred to as a “notice of intent”) to the person that the Minister proposes to register the person under subsection (1.5).",
        def_links=["RF-123-MINISTER", "RF-123-PERSON"],
    ),
    rule(
        "RF-241-1.4", "241(1.4)", "241", "duty", "a person receiving a notice of intent",
        "Response to notice of intent: upon receipt of a notice of intent, the person shall either apply for registration under Subdivision D or establish to the Minister's satisfaction that the person is not required to be registered for Part IX.",
        conditions=["person receives a notice of intent sent by the Minister under s. 241(1.3)"],
        quote="Upon receipt of a notice of intent, a person shall apply for registration under this Subdivision or establish to the satisfaction of the Minister that the person is not required to be registered for the purposes of this Part.",
        def_links=["RF-123-PERSON", "RF-123-MINISTER"],
    ),
    rule(
        "RF-241-1.5", "241(1.5)", "241", "power", "the Minister",
        "Unilateral registration by Minister after 60 days: if, after 60 days after sending a notice of intent (bilingual boundary note: EN 'after 60 days after the particular day' vs FR 'au terme de la période de 60 jours'), the person has not applied and the Minister is not satisfied the person is not required to be registered, the Minister may register the person, assign a registration number, and notify the person in writing of the number and effective date (which effective date is not to be earlier than 60 days after the notice was sent).",
        conditions=[
            "more than 60 days elapsed since notice of intent was sent (FR: 'au terme de la période de 60 jours')",
            "person has not applied and Minister is not satisfied registration is not required",
            "effective date cannot be earlier than 60 days after notice was sent",
        ],
        quote="If, after 60 days after the particular day on which a notice of intent was sent by the Minister to a person, the person has not applied for registration under this Subdivision and the Minister is not satisfied that the person is not required to be registered for the purposes of this Part, the Minister may register the person and, upon doing so, shall assign a registration number to the person and notify the person in writing of the registration number and the effective date of the registration, which effective date is not to be earlier than 60 days after the particular day.",
        amounts=[("ministerial_registration_wait_days", 60, 1)],
        def_links=["RF-123-MINISTER", "RF-123-PERSON"],
    ),
    rule(
        "RF-241-2", "241(2)", "241", "applicationGate", "the Act",
        "Scope limit on small-supplier taxi business registration: where on the effective date of registration under s. 241(1) or variation under s. 242(2.1) a person is a small supplier carrying on a taxi business without a s. 240(3.1) approval taking effect that day, the registration does NOT apply to any other commercial activity in Canada throughout the period commencing on that day and ending on the earlier of (1) EN: 'the first day thereafter that the person ceases to be a small supplier' / FR divergence (+1 day): 'du lendemain du jour où il cesse d’être un petit fournisseur' (the day after ceasing), and (2) the effective date specified in a s. 240(3.1) notice.",
        conditions=[
            "on effective date of s. 241(1) registration or s. 242(2.1) variation, person is a small supplier carrying on a taxi business and no s. 240(3.1) approval takes effect that day",
            "bilingual 1-day divergence on period end: EN 'the first day thereafter that the person ceases to be a small supplier' vs FR 'du lendemain du jour où il cesse d’être un petit fournisseur'",
        ],
        overrides=[
            edge("exception", "241(1)", "the registration does not apply to any other commercial activity engaged in by the person in Canada",
                 "confines small-supplier taxi registration under s. 241(1) to the taxi business"),
            edge("exception", "242(2.1)", "the registration does not apply to any other commercial activity engaged in by the person in Canada",
                 "confines small-supplier taxi registration varied under s. 242(2.1) to the taxi business"),
        ],
        quote="Where, on the day on which the registration under subsection (1) of a person becomes effective or is varied under subsection 242(2.1), the person is a small supplier carrying on a taxi business and an approval under subsection 240(3.1) in respect of the registration does not become effective on that day, the registration does not apply to any other commercial activity engaged in by the person in Canada",
        def_links=["RF-123-PERSON", "RF-123-SMALL-SUPPLIER", "RF-123-TAXI-BUSINESS", "RF-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "RF-242-1", "242(1)", "242", "power", "the Minister",
        "Ministerial cancellation of registration: the Minister may, after giving reasonable written notice to a registered person, cancel the registration if satisfied that registration is not required for Part IX.",
        conditions=[
            "Minister gives the registered person reasonable written notice",
            "Minister is satisfied that registration is not required for Part IX",
        ],
        quote="The Minister may, after giving a person who is registered under this Subdivision reasonable written notice, cancel the registration of the person if the Minister is satisfied that the registration is not required for the purposes of this Part.",
        def_links=["RF-123-MINISTER", "RF-123-PERSON"],
    ),
    rule(
        "RF-242-1.1", "242(1.1)", "242", "power", "the Minister",
        "Discretionary cancellation of SLFI group registration: the Minister may, after giving reasonable written notice to each group member and the prescribed s. 240(1.3)(b) person, cancel the group registration if satisfied it is not required for Part IX.",
        conditions=[
            "Minister gives reasonable written notice to each group member and the prescribed s. 240(1.3)(b) person",
            "Minister is satisfied that group registration is not required for Part IX",
        ],
        quote="The Minister may, after giving reasonable written notice to each member of a group that is registered under this Subdivision and to the person that is prescribed in respect of the group for the purposes of paragraph 240(1.3)(b), cancel the registration of the group if the Minister is satisfied that the registration is not required for the purposes of this Part.",
        def_links=["RF-123-MINISTER", "RF-123-PERSON", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-242-1.2", "242(1.2)", "242", "duty", "the Minister",
        "Mandatory cancellation of SLFI group registration: the Minister must cancel the registration of a group in prescribed circumstances.",
        conditions=["prescribed circumstances apply"],
        quote="The Minister must cancel the registration of a group in prescribed circumstances.",
        def_links=["RF-123-MINISTER", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-242-1.3", "242(1.3)", "242", "power", "the Minister",
        "Discretionary removal from SLFI group registration: the Minister may, after giving reasonable written notice to a group member and the prescribed s. 240(1.3)(b) person, remove that member from the group registration if satisfied it is not required to be included for Part IX.",
        conditions=[
            "Minister gives reasonable written notice to the particular group member and the prescribed s. 240(1.3)(b) person",
            "Minister is satisfied that the particular person is not required to be included in the registration for Part IX",
        ],
        quote="The Minister may, after giving reasonable written notice to a particular person that is a member of a group that is registered under this Subdivision and to the person that is prescribed in respect of the group for the purposes of paragraph 240(1.3)(b), remove the particular person from the registration of the group if the Minister is satisfied that the particular person is not required to be included in the registration for the purposes of this Part.",
        def_links=["RF-123-MINISTER", "RF-123-PERSON", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-242-1.4", "242(1.4)", "242", "duty", "the Minister",
        "Mandatory removal from SLFI group registration: the Minister must remove a person from the registration of a group in prescribed circumstances.",
        conditions=["prescribed circumstances apply"],
        quote="The Minister must remove a person from the registration of a group in prescribed circumstances.",
        def_links=["RF-123-MINISTER", "RF-123-PERSON", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-242-2", "242(2)", "242", "duty", "the Minister",
        "Small supplier request for cancellation: the Minister shall cancel the registration of a person not carrying on a taxi business, effective the day after the last day of a fiscal year (EN: 'effective after the last day of a fiscal year'; FR resolves exact day as 'prend effet le lendemain du dernier jour de son exercice' and frames it as the supplier's entitlement 'a droit à l’annulation'), where (a) the person is a small supplier and files a prescribed request with the Minister, and (b) the person has been registered for at least 1 year ending on that day.",
        conditions=[
            "person is not carrying on a taxi business and is a small supplier",
            "files prescribed request with Minister AND registered for not less than 1 year ending on the last day of the fiscal year",
        ],
        quote="The Minister shall cancel the registration of a person who is not carrying on a taxi business, effective after the last day of a fiscal year of the person, where",
        amounts=[("cancellation_min_registration_years", 1, 1)],
        def_links=["RF-123-MINISTER", "RF-123-PERSON", "RF-123-TAXI-BUSINESS", "RF-123-FISCAL-YEAR", "RF-123-SMALL-SUPPLIER", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-242-2.1", "242(2.1)", "242", "duty", "the Minister",
        "Taxi small supplier request for variation: where a small supplier carrying on a taxi business files a prescribed request to vary its registration to apply only to the taxi business, the Minister shall vary it effective on the first day of a fiscal year that is at least 1 year after registration last became applicable to all commercial activities engaged in by the person in Canada.",
        conditions=[
            "small supplier carrying on a taxi business files a prescribed request to vary registration to taxi business only",
            "effective on first day of a fiscal year at least 1 year after registration last became applicable to all Canadian commercial activities",
        ],
        quote="Where a small supplier carrying on a taxi business files with the Minister in prescribed manner a request, in prescribed form containing prescribed information, to have the registration of the person varied to apply only to that business, the Minister shall so vary the registration, effective on a day that is the first day of a fiscal year of the person and that is at least one year after the registration of the person last became applicable to all commercial activities engaged in by the person in Canada.",
        amounts=[("taxi_variation_min_years", 1, 1)],
        def_links=["RF-123-SMALL-SUPPLIER", "RF-123-TAXI-BUSINESS", "RF-123-MINISTER", "RF-123-PRESCRIBED", "RF-123-PERSON", "RF-123-BUSINESS", "RF-123-FISCAL-YEAR", "RF-123-COMMERCIAL-ACTIVITY"],
    ),
    rule(
        "RF-242-2.2", "242(2.2)", "242", "duty", "the Minister",
        "Direct-seller independent sales contractor cancellation: where at any time a s. 178.2(3) direct-seller approval is in effect, an independent sales contractor (s. 178.1) who would be a small supplier had the approval been in effect at all times before that time (bilingual divergence: FR reads 'avant sa prise d’effet' — before the approval took effect — rather than 'before that time') files a prescribed cancellation request, the Minister shall cancel the contractor's registration (ss. 178.1–178.2 are outside this block).",
        conditions=[
            "s. 178.2(3) direct-seller approval is in effect at that time",
            "independent sales contractor (s. 178.1) would be a small supplier had the approval been in effect at all times before that time (FR: 'avant sa prise d’effet')",
            "contractor files a prescribed cancellation request with the Minister",
        ],
        quote="Where at any time that an approval granted under subsection 178.2(3) in respect of a direct seller is in effect, an independent sales contractor (within the meaning assigned by section 178.1) of the direct seller would be a small supplier if the approval had been in effect at all times before that time and the contractor files with the Minister in prescribed manner a request, in prescribed form containing prescribed information, to have the registration of the contractor cancelled, the Minister shall cancel the registration of the contractor.",
        def_links=["RF-123-SMALL-SUPPLIER", "RF-123-MINISTER", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-242-2.3", "242(2.3)", "242", "duty", "the Minister",
        "Network-seller sales representative cancellation: where at any time a s. 178(5) approval in respect of a network seller (s. 178(1)) and each of its sales representatives (s. 178(1)) is in effect, a sales representative who would be a small supplier had the approval been in effect at all times before that time (FR: 'avant ce moment') files a prescribed cancellation request, the Minister shall cancel the representative's registration (s. 178 is outside this block).",
        conditions=[
            "s. 178(5) approval in respect of the network seller and each of its sales representatives is in effect at that time",
            "sales representative would be a small supplier had the approval been in effect at all times before that time",
            "sales representative files a prescribed cancellation request with the Minister",
        ],
        quote="If, at any time when an approval granted under subsection 178(5) in respect of a network seller (as defined in subsection 178(1)) and each of its sales representatives (as defined in that subsection) is in effect, a sales representative of the network seller would be a small supplier if the approval had been in effect at all times before that time and the sales representative files with the Minister in prescribed manner a request, in prescribed form containing prescribed information, to have the registration of the sales representative cancelled, the Minister shall cancel the registration of the sales representative.",
        def_links=["RF-123-SMALL-SUPPLIER", "RF-123-MINISTER", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-242-3", "242(3)", "242", "duty", "the Minister",
        "Written notice of cancellation or variation: if the Minister cancels or varies a person's registration, the Minister must notify the person in writing of the cancellation or variation and its effective date.",
        quote="If the Minister cancels or varies the registration of a person, the Minister must notify the person in writing of the cancellation or variation and its effective date.",
        def_links=["RF-123-MINISTER", "RF-123-PERSON"],
    ),
    rule(
        "RF-242-4A", "242(4)(a)", "242", "duty", "the Minister",
        "Notice of group registration cancellation: if the Minister cancels a group registration (under s. 242(1.1) or (1.2)), the Minister must notify in writing each group member and the prescribed s. 240(1.3)(b) person of the cancellation and its effective date.",
        quote="If the Minister cancels the registration of a group, (a) the Minister must notify in writing each member of the group and the person that is prescribed in respect of the group for the purposes of paragraph 240(1.3)(b) of the cancellation and its effective date; and",
        def_links=["RF-123-MINISTER", "RF-123-PERSON", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-242-4B", "242(4)(b)", "242", "definition", "the Act",
        "Deemed deregistration on group cancellation: if the Minister cancels a group registration (under s. 242(1.1) or (1.2)), each member of the group is deemed for Part IX to no longer be registered under Subdivision D as of the effective date of the cancellation.",
        overrides=[
            edge("deeming", "each member of cancelled SLFI group deemed no longer registered as of effective date",
                 "(b) each member of the group is deemed, for the purposes of this Part, to no longer be registered under this Subdivision as of the effective date of the cancellation.",
                 "terminates individual Subdivision D registrant status of all members upon group cancellation"),
        ],
        quote="(b) each member of the group is deemed, for the purposes of this Part, to no longer be registered under this Subdivision as of the effective date of the cancellation.",
        def_links=["RF-123-REGISTRANT", "RF-123-SLFI"],
    ),
    rule(
        "RF-242-5A", "242(5)(a)", "242", "duty", "the Minister",
        "Notice of removal from group registration: if the Minister removes a particular person from a group registration (under s. 242(1.3) or (1.4)), the Minister must notify in writing that person and the prescribed s. 240(1.3)(b) person of the removal and its effective date.",
        quote="If the Minister removes a particular person from the registration of a group, (a) the Minister must notify in writing the particular person and the person that is prescribed in respect of the group for the purposes of paragraph 240(1.3)(b) of the removal and its effective date; and",
        def_links=["RF-123-MINISTER", "RF-123-PERSON", "RF-123-PRESCRIBED"],
    ),
    rule(
        "RF-242-5B", "242(5)(b)", "242", "definition", "the Act",
        "Deemed deregistration on removal from group: if the Minister removes a particular person from a group registration (under s. 242(1.3) or (1.4)), that person is deemed for Part IX to no longer be registered under Subdivision D as of the effective date of the removal.",
        overrides=[
            edge("deeming", "removed SLFI group member deemed no longer registered as of effective date",
                 "(b) the particular person is deemed, for the purposes of this Part, to no longer be registered under this Subdivision as of the effective date of the removal.",
                 "terminates Subdivision D registrant status of the removed member"),
        ],
        quote="(b) the particular person is deemed, for the purposes of this Part, to no longer be registered under this Subdivision as of the effective date of the removal.",
        def_links=["RF-123-PERSON", "RF-123-REGISTRANT"],
    ),

    # =====================================================================
    # Part F: Reporting Periods, Elections & Thresholds (ss. 245-251) — 17 rules
    # =====================================================================
    rule(
        "RF-245-1", "245(1)", "245", "definition", "the Act",
        "Reporting period of non-registrant: subject to s. 251, the reporting period of a person who is not a registrant is a calendar month.",
        overrides=[
            edge("subjectTo", "251(1)", "Subject to section 251,",
                 "yields to s. 251(1) split stub periods when becoming a registrant"),
            edge("subjectTo", "251(2)", "Subject to section 251,",
                 "yields to s. 251(2) split stub periods when ceasing to be a registrant"),
        ],
        quote="Subject to section 251, the reporting period of a person who is not a registrant is a calendar month.",
        def_links=["RF-123-REPORTING-PERIOD", "RF-123-PERSON", "RF-123-REGISTRANT", "RF-123-MONTH"],
    ),
    rule(
        "RF-245-2", "245(2)", "245", "definition", "the Act",
        "Reporting period of registrant: subject to s. 248(3), s. 251, ss. 265–267 (bankruptcy/receivership/estates), and s. 322.1 (outside this block), a registrant's reporting period at a particular time in a fiscal year is: (a) the fiscal year if (i) a s. 248 election is effective, (ii) no s. 246/247 election is effective, a s. 248 election would be effective if made at year-start, and the last reporting period was a fiscal year (except for s. 251(1)/265–267 separate stub periods), (iii) the registrant is a charity with no s. 246/247 election, or (iv) the registrant is a s. 149(1)(a)(i)–(x) listed financial institution with no s. 246/247 election; (b) the fiscal month if (i) threshold amount for the fiscal year or fiscal quarter exceeds $6,000,000 and registrant is neither a s. 149(1)(a)(i)–(x) LFI nor a charity, (ii) last reporting period was a fiscal month with no s. 247/248 election, or (iii) a s. 246 election is effective; and (c) the fiscal quarter in all other cases. Note: (a)(iv) and (b)(ii) can overlap for an LFI that has just revoked a s. 246 election, with no statutory priority rule.",
        conditions=[
            "(a) fiscal year: active s. 248 election, continuing eligible annual filer, charity with no s. 246/247 election, or s. 149(1)(a)(i)-(x) LFI with no s. 246/247 election",
            "(b) fiscal month: threshold amount > $6,000,000 (non-charity, non-149(1)(a)(i)-(x) LFI), continuing monthly filer with no s. 247/248 election, or active s. 246 election",
            "(c) fiscal quarter: all other cases",
        ],
        overrides=[
            edge("subjectTo", "248(3)", "Subject to subsection 248(3) and sections 251, 265 to 267 and 322.1,",
                 "yields to s. 248(3) mid-year stub reporting period when ceasing annual filing"),
            edge("subjectTo", "251(1)", "Subject to subsection 248(3) and sections 251, 265 to 267 and 322.1,",
                 "yields to s. 251(1) stub periods on becoming a registrant"),
            edge("subjectTo", "251(2)", "Subject to subsection 248(3) and sections 251, 265 to 267 and 322.1,",
                 "yields to s. 251(2) stub periods on ceasing to be a registrant"),
            edge("subjectTo", "sections 265 to 267 and 322.1", "Subject to subsection 248(3) and sections 251, 265 to 267 and 322.1,",
                 "yields to ss. 265-267 and s. 322.1 (outside this block)"),
        ],
        quote="Subject to subsection 248(3) and sections 251, 265 to 267 and 322.1, the reporting period of a registrant at a particular time in a fiscal year of the registrant is",
        amounts=[("monthly_mandatory_threshold_dollars", 6000000, 1)],
        def_links=["RF-123-REPORTING-PERIOD", "RF-123-REGISTRANT", "RF-123-FISCAL-YEAR", "RF-123-CHARITY", "RF-123-LFI", "RF-123-FISCAL-QUARTER", "RF-123-FISCAL-MONTH", "RF-249-1", "RF-249-2"],
    ),
    rule(
        "RF-246-1", "246(1)", "246", "permission", "any person",
        "Election for fiscal months: any person may elect to have reporting periods that are fiscal months, taking effect (a) on the first day of a fiscal year if a registrant, or (b) on the day the person becomes a registrant.",
        quote="Any person may make an election to have reporting periods that are fiscal months of the person, to take effect",
        def_links=["RF-123-PERSON", "RF-123-REPORTING-PERIOD", "RF-123-FISCAL-MONTH", "RF-123-REGISTRANT", "RF-123-FISCAL-YEAR"],
    ),
    rule(
        "RF-246-2", "246(2)", "246", "permission", "a person whose s. 248 annual election ceased mid-year under s. 248(2)(b)",
        "Mid-year election for fiscal months: where a person's s. 248 annual election ceases at the beginning of a fiscal quarter specified in s. 248(2)(b), the person may elect fiscal months effective on the first day of that fiscal quarter.",
        conditions=["person made a s. 248 election that ceases to have effect at the beginning of a fiscal quarter under s. 248(2)(b)"],
        quote="Where a person has made an election under section 248 and the election ceases to have effect on the beginning of a fiscal quarter of the person specified in paragraph 248(2)(b), the person may make an election, to take effect on the first day of that fiscal quarter, to have reporting periods that are fiscal months of the person.",
        def_links=["RF-123-PERSON", "RF-123-FISCAL-QUARTER", "RF-123-REPORTING-PERIOD", "RF-123-FISCAL-MONTH"],
    ),
    rule(
        "RF-246-3", "246(3)", "246", "applicationGate", "the Act",
        "Duration of fiscal-month election: a s. 246 election remains in effect until the earlier of (a) the beginning of the day a s. 247 or s. 248 election takes effect, and (b) the day a s. 246(4) revocation becomes effective.",
        quote="An election made under this section by a person is to remain in effect until the earlier of (a) the beginning of the day on which an election by the person under section 247 or 248 takes effect, and (b) the day on which a revocation of the election by the person under subsection (4) becomes effective.",
        def_links=["RF-123-PERSON"],
    ),
    rule(
        "RF-246-4", "246(4)", "246", "permission", "a listed financial institution",
        "Revocation of fiscal-month election by LFI: a listed financial institution that elected under s. 246 may revoke the election, effective on the first day of a fiscal year, by filing a prescribed notice of revocation with the Minister not later than the effective date (or any later day the Minister allows).",
        quote="A listed financial institution that has made an election under this section may revoke the election, effective on the first day of a fiscal year of the financial institution, by filing in prescribed manner with the Minister a notice of revocation in prescribed form containing prescribed information not later than the day on which the revocation is to become effective or any later day that the Minister may allow.",
        def_links=["RF-123-LFI", "RF-123-FISCAL-YEAR", "RF-123-FINANCIAL-INSTITUTION", "RF-123-PRESCRIBED", "RF-123-MINISTER"],
    ),
    rule(
        "RF-247-1", "247(1)", "247", "permission", "a charity or a person with threshold amount <= $6,000,000",
        "Election for fiscal quarters: a person that is a charity on the first day of a fiscal year or whose s. 249(1) threshold amount for a fiscal year does not exceed $6,000,000 may elect fiscal-quarter reporting periods, effective (a) on the first day of that fiscal year if a registrant that day, or (b) on the day in that fiscal year the person becomes a registrant.",
        conditions=["charity on first day of fiscal year OR s. 249(1) threshold amount for the fiscal year <= $6,000,000"],
        quote="A person that is a charity on the first day of a fiscal year of the person or whose threshold amount for a fiscal year does not exceed $6,000,000 may make an election to have reporting periods that are fiscal quarters of the person, to take effect",
        amounts=[("quarterly_election_threshold_dollars", 6000000, 1)],
        def_links=["RF-123-PERSON", "RF-123-CHARITY", "RF-123-FISCAL-YEAR", "RF-123-REPORTING-PERIOD", "RF-123-FISCAL-QUARTER", "RF-123-REGISTRANT", "RF-249-1"],
    ),
    rule(
        "RF-247-2", "247(2)", "247", "applicationGate", "the Act",
        "Duration of fiscal-quarter election: a s. 247 election remains in effect until the earliest of (a) the beginning of the day a s. 246 or s. 248 election takes effect, (b) for a non-charity, the beginning of the first fiscal quarter for which (FR: 'au cours duquel') its s. 249(2) threshold amount exceeds $6,000,000, (c) for a non-charity, the beginning of the first fiscal year for which (FR: 'au cours duquel') its s. 249(1) threshold amount exceeds $6,000,000, and (d) the day a s. 247(3) revocation becomes effective.",
        quote="An election made under this section by a person shall remain in effect until the earliest of",
        amounts=[("quarterly_election_threshold_dollars", 6000000, 1)],
        def_links=["RF-123-PERSON", "RF-123-CHARITY", "RF-123-FISCAL-QUARTER", "RF-123-FISCAL-YEAR", "RF-249-1", "RF-249-2"],
    ),
    rule(
        "RF-247-3", "247(3)", "247", "permission", "a listed financial institution",
        "Revocation of fiscal-quarter election by LFI: a listed financial institution that elected under s. 247 may revoke the election, effective on the first day of a fiscal year, by filing a prescribed notice of revocation with the Minister not later than the effective date (or any later day the Minister allows).",
        quote="A listed financial institution that has made an election under this section may revoke the election, effective on the first day of a fiscal year of the financial institution, by filing in prescribed manner with the Minister a notice of revocation in prescribed form containing prescribed information not later than the day on which the revocation is to become effective or any later day that the Minister may allow.",
        def_links=["RF-123-LFI", "RF-123-FISCAL-YEAR", "RF-123-FINANCIAL-INSTITUTION", "RF-123-PRESCRIBED", "RF-123-MINISTER"],
    ),
    rule(
        "RF-248-1", "248(1)", "248", "permission", "a registrant that is a charity or has threshold amount <= $1,500,000",
        "Election for fiscal years: a registrant that is a charity on the first day of a fiscal year or whose s. 249(1) threshold amount for a fiscal year does not exceed $1,500,000 may elect fiscal-year reporting periods, effective on the first day of that fiscal year.",
        conditions=["registrant is a charity on first day of fiscal year OR s. 249(1) threshold amount for the fiscal year <= $1,500,000"],
        quote="A registrant that is a charity on the first day of a fiscal year of the registrant or whose threshold amount for a fiscal year does not exceed $1,500,000 may make an election to have reporting periods that are fiscal years of the registrant, to take effect on the first day of that fiscal year.",
        amounts=[("annual_election_threshold_dollars", 1500000, 1)],
        def_links=["RF-123-REGISTRANT", "RF-123-CHARITY", "RF-123-FISCAL-YEAR", "RF-123-REPORTING-PERIOD", "RF-249-1"],
    ),
    rule(
        "RF-248-2", "248(2)", "248", "applicationGate", "the Act",
        "Duration of fiscal-year election: a s. 248 election remains in effect until the earliest of (a) the beginning of the day a s. 246 or s. 247 election takes effect, (b) for a non-charity whose s. 249(2) threshold amount for the second or third fiscal quarter in a fiscal year exceeds $1,500,000, the beginning of the first fiscal quarter for which (FR: 'au cours duquel') it exceeds $1,500,000, and (c) for a non-charity whose s. 249(1) threshold amount for a fiscal year exceeds $1,500,000, the beginning of that fiscal year.",
        quote="An election made under this section by a person shall remain in effect until the earliest of",
        amounts=[("annual_election_threshold_dollars", 1500000, 1)],
        def_links=["RF-123-PERSON", "RF-123-CHARITY", "RF-123-FISCAL-QUARTER", "RF-123-FISCAL-YEAR", "RF-249-1", "RF-249-2"],
    ),
    rule(
        "RF-248-3", "248(3)", "248", "definition", "the Act",
        "Deemed stub reporting period on mid-year cessation of annual filing: for Part IX, if a person ceases to have fiscal-year reporting periods effective from the beginning of a fiscal month that is not the first fiscal month in that fiscal year, the period from the first day of that fiscal year until immediately before the beginning of that fiscal month is deemed to be a reporting period of the person.",
        conditions=["person ceases to have fiscal-year reporting periods effective from the beginning of a non-first fiscal month in a fiscal year"],
        overrides=[
            edge("deeming", "pre-change portion of fiscal year deemed a reporting period on mid-year cessation of annual filing",
                 "the period beginning on the first day of that fiscal year and ending immediately before the beginning of that fiscal month is deemed to be a reporting period of the person.",
                 "creates a stub reporting period when annual filing ends mid-year"),
        ],
        quote="For the purposes of this Part, if a person ceases to have reporting periods that are fiscal years with effect from the beginning of a fiscal month in a fiscal year of the person and that fiscal month is not the first fiscal month in that fiscal year, the period beginning on the first day of that fiscal year and ending immediately before the beginning of that fiscal month is deemed to be a reporting period of the person.",
        def_links=["RF-123-PERSON", "RF-123-REPORTING-PERIOD", "RF-123-FISCAL-YEAR", "RF-123-FISCAL-MONTH"],
    ),
    rule(
        "RF-249-1", "249(1)", "249", "definition", "the Act",
        "Annual threshold amount: for ss. 245, 247, and 248 (and referenced by s. 225(4.1)), the threshold amount of a particular person for a fiscal year is the total of (a) `365 × personBaseConsideration × personBaseYearDayReciprocal` (representing `A × (365/B)` where `A` is total consideration — excluding s. 167.1 goodwill, supplies of financial services, sales of real property that is capital property of the person, and supplies included in Schedule VI Part V — for taxable supplies made in Canada by the person that became due or were paid without becoming due in the immediately preceding fiscal year ('base year'), and `personBaseYearDayReciprocal = 1/B` where `B` is the number of days in the base year), plus (b) `associatesAnnualizedTotal`, which is the sum across all associates (associated under s. 127 at the end of each associate's last fiscal year ending with or in the base year) of `Cᵢ × (365/Dᵢ)` computed per associate outside Expr, where `Cᵢ` is the associate's corresponding consideration that became due or was paid without becoming due in that particular fiscal year of the associate (excluding s. 167.1 goodwill, financial services, sales of real property that is capital property of the associate, and Schedule VI Part V supplies) and `Dᵢ` is the number of days in that particular fiscal year of the associate (Expr has no summation or variable division operator). Sections 127 and 167.1 and Schedule VI Part V are outside this block.",
        conditions=[
            "personBaseYearDayReciprocal = 1 / B where B > 0 is days in the person's base year",
            "associatesAnnualizedTotal = sum over associates (associated under s. 127 at end of each associate's last fiscal year ending with or in the base year) of C_i × (365 / D_i), where C_i is the associate's Canadian taxable-supply consideration that became due or was paid without becoming due in that particular fiscal year and D_i is the number of days in that fiscal year, computed per associate outside Expr",
            "excludes s. 167.1 goodwill, supplies of financial services, sales of real property that is capital property of the person/associate, and supplies included in Part V of Schedule VI",
        ],
        quote="For the purposes of sections 245, 247 and 248, the threshold amount of a particular person for a fiscal year of the person is an amount equal to the total of",
        formula=add(
            rate("365/1", mul(var("personBaseConsideration"), var("personBaseYearDayReciprocal"))),
            var("associatesAnnualizedTotal"),
        ),
        amounts=[("annualization_days", 365, 1)],
        def_links=["RF-123-PERSON", "RF-123-FISCAL-YEAR", "RF-123-AMOUNT", "RF-123-CONSIDERATION", "RF-123-BUSINESS", "RF-123-TAXABLE-SUPPLY", "RF-123-SUPPLY", "RF-123-FINANCIAL-SERVICE", "RF-123-SALE", "RF-123-REAL-PROPERTY", "RF-123-CAPITAL-PROPERTY"],
    ),
    rule(
        "RF-249-2", "249(2)", "249", "definition", "the Act",
        "Quarterly threshold amount: for ss. 245, 247, and 248, the threshold amount of a particular person for a particular fiscal quarter in a fiscal year is `personPrecedingQuarters + associatePrecedingQuarters`, where (a) `personPrecedingQuarters` is total consideration (excluding s. 167.1 goodwill, supplies of financial services, sales of real property that is capital property of the person, and supplies included in Part V of Schedule VI) for taxable supplies made in Canada by the person that became due to the person in the preceding fiscal quarters ending in that year or that was paid to the person in those preceding fiscal quarters without having become due, and (b) `associatePrecedingQuarters` is the total across all associates (associated under s. 127 at the beginning of the particular quarter) of corresponding consideration that became due or was paid without becoming due in fiscal quarters of the associate ending in that fiscal year before the beginning of the particular fiscal quarter. Sections 127 and 167.1 and Schedule VI Part V are outside this block.",
        conditions=[
            "personPrecedingQuarters = consideration for Canadian taxable supplies of the person that became due or was paid without becoming due in preceding fiscal quarters ending in that fiscal year",
            "associatePrecedingQuarters = total across s. 127 associates (at start of particular quarter) of corresponding consideration that became due or was paid without becoming due in associate fiscal quarters ending in that fiscal year before the particular quarter",
            "excludes s. 167.1 goodwill, supplies of financial services, sales of real property that is capital property of the person/associate, and supplies included in Part V of Schedule VI",
        ],
        quote="For the purposes of sections 245, 247 and 248, the threshold amount of a particular person for a particular fiscal quarter of the person at any time in a fiscal year of the person is an amount equal to the total of",
        formula=add(var("personPrecedingQuarters"), var("associatePrecedingQuarters")),
        def_links=["RF-123-PERSON", "RF-123-FISCAL-QUARTER", "RF-123-FISCAL-YEAR", "RF-123-AMOUNT", "RF-123-CONSIDERATION", "RF-123-BUSINESS", "RF-123-TAXABLE-SUPPLY", "RF-123-SUPPLY", "RF-123-FINANCIAL-SERVICE", "RF-123-SALE", "RF-123-REAL-PROPERTY", "RF-123-CAPITAL-PROPERTY"],
    ),
    rule(
        "RF-250", "250", "250", "duty", "a person making a reporting-period election under s. 246, 247, or 248",
        "Reporting-period election form and filing deadlines: an election under s. 246, 247, or 248 shall (a) be in prescribed form with prescribed information, (b) be filed with the Minister in prescribed manner, (c) specify the first fiscal year it applies to, and (d) be filed (FR numbers these three filing deadlines as a) to c) directly): (i) if effective on registration day, at application time (or between application and later effective date), (ii) if under s. 248 when the immediately preceding reporting period is a fiscal quarter, within 3 months after the effective day, and (iii) in all other cases, within 2 months after the effective day.",
        quote="An election made under section 246, 247 or 248 by a person shall",
        amounts=[
            ("election_s248_from_quarter_months", 3, 1),
            ("election_other_months", 2, 1),
        ],
        def_links=["RF-123-PERSON", "RF-123-PRESCRIBED", "RF-123-MINISTER", "RF-123-FISCAL-YEAR", "RF-123-REGISTRANT", "RF-123-REPORTING-PERIOD", "RF-123-FISCAL-QUARTER", "RF-123-MONTH"],
    ),
    rule(
        "RF-251-1", "251(1)", "251", "definition", "the Act",
        "Separate reporting periods on becoming a registrant: for Part IX, where a person becomes a registrant on a particular day, (a) the period from the first day of the calendar month including that day to the day immediately preceding that day, and (b) the period from that day to the last day of the reporting period of the person, otherwise determined under s. 245(2), that includes that day, are each deemed to be a separate reporting period of the person.",
        conditions=["person becomes a registrant on a particular day"],
        overrides=[
            edge("deeming", "pre-registration calendar-month stub (a) deemed a separate reporting period",
                 "(a) the period beginning on the first day of the calendar month that includes the particular day and ending on the day immediately preceding the particular day, and",
                 "deems pre-registration stub period (a) a separate reporting period"),
            edge("deeming", "post-registration stub (b) deemed a separate reporting period",
                 "shall each be deemed to be a separate reporting period of the person.",
                 "deems post-registration stub period (b) (ending on last day of otherwise-determined s. 245(2) period) a separate reporting period"),
        ],
        quote="For the purposes of this Part, where a person becomes a registrant on a particular day,",
        def_links=["RF-123-PERSON", "RF-123-REGISTRANT", "RF-123-MONTH", "RF-123-REPORTING-PERIOD"],
    ),
    rule(
        "RF-251-2", "251(2)", "251", "definition", "the Act",
        "Separate reporting periods on ceasing to be a registrant: for Part IX, where a person ceases to be a registrant on a particular day, (a) the period from the first day of the reporting period of the person, otherwise determined under s. 245(2), that includes that day to the day immediately preceding that day, and (b) the period from that day to the last day of the calendar month including that day, are each deemed to be a separate reporting period of the person.",
        conditions=["person ceases to be a registrant on a particular day"],
        overrides=[
            edge("deeming", "pre-deregistration stub (a) deemed a separate reporting period",
                 "(a) the period beginning on the first day of the reporting period of the person, otherwise determined under subsection 245(2), that includes the particular day and ending on the day immediately preceding the particular day, and",
                 "deems pre-deregistration stub period (a) a separate reporting period"),
            edge("deeming", "post-deregistration calendar-month stub (b) deemed a separate reporting period",
                 "shall each be deemed to be a separate reporting period of the person.",
                 "deems post-deregistration stub period (b) a separate reporting period"),
        ],
        quote="For the purposes of this Part, where a person ceases to be a registrant on a particular day,",
        def_links=["RF-123-PERSON", "RF-123-REGISTRANT", "RF-123-REPORTING-PERIOD", "RF-123-MONTH"],
    ),
]

COMBOS = [
    ("RF-148-2", "148(1)", "notwithstanding"),
    ("RF-148-2-PSB", "148(1)", "notwithstanding"),
    ("RF-148-3", "148(1)", "exception"),
    ("RF-148-3", "148(2)", "exception"),
    ("RF-225-2", "225(1)", "exception"),
    ("RF-225-3", "225(1)", "exception"),
    ("RF-225-3.1", "225(1)", "exception"),
    ("RF-225-4A-i", "225(1)", "exception"),
    ("RF-225-4A-ii", "225(1)", "exception"),
    ("RF-225-4A-iii", "225(1)", "exception"),
    ("RF-225-4B", "225(1)", "exception"),
    ("RF-225-4C", "225(1)", "exception"),
    ("RF-225-5", "225(1)", "exception"),
    ("RF-225-6A", "225(1)", "exception"),
    ("RF-225-6B", "225(1)", "exception"),
    ("RF-228-1", "228(2.1)(a)", "exception"),
    ("RF-228-1", "228(2.3)(a)", "exception"),
    ("RF-228-2", "228(2.1)(b)", "exception"),
    ("RF-228-2", "228(2.3)(b)", "exception"),
    ("RF-228-2.1A-INT", "228(2.2)", "subjectTo"),
    ("RF-228-2.1A", "228(2.2)", "subjectTo"),
    ("RF-228-2.2", "228(2.1)(a)", "exception"),
    ("RF-228-2.3D-i", "228(3)(a)", "exception"),
    ("RF-229-2", "229(1)", "exception"),
    ("RF-229-2.1", "229(1)", "exception"),
    ("RF-238-1A-i", "251(1)", "exception"),
    ("RF-238-1A-ii", "251(1)", "exception"),
    ("RF-238-1A-iii", "251(1)", "exception"),
    ("RF-238-2.1", "238(1)(b)", "notwithstanding"),
    ("RF-238-2.1", "238(2)", "notwithstanding"),
    ("RF-238-3A", "238(1)(a)(i)", "notwithstanding"),
    ("RF-238-3A", "238(1)(a)(ii)", "notwithstanding"),
    ("RF-238-3A", "238(1)(a)(iii)", "notwithstanding"),
    ("RF-238-3A", "238(1)(b)", "notwithstanding"),
    ("RF-240-1.1", "240(1)", "notwithstanding"),
    ("RF-240-1.3D", "240(1)", "notwithstanding"),
    ("RF-240-1.3D", "240(1.1)", "notwithstanding"),
    ("RF-240-1.3D", "240(1.2)", "notwithstanding"),
    ("RF-240-1.4D", "240(1)", "notwithstanding"),
    ("RF-240-1.4D", "240(1.1)", "notwithstanding"),
    ("RF-240-1.4D", "240(1.2)", "notwithstanding"),
    ("RF-240-1.5", "240(1)", "notwithstanding"),
    ("RF-241-2", "241(1)", "exception"),
    ("RF-241-2", "242(2.1)", "exception"),
    ("RF-245-1", "251(1)", "subjectTo"),
    ("RF-245-1", "251(2)", "subjectTo"),
    ("RF-245-2", "248(3)", "subjectTo"),
    ("RF-245-2", "251(1)", "subjectTo"),
    ("RF-245-2", "251(2)", "subjectTo"),
]

EVALUATOR = r"""
/-- Whole dollars as an amount, for golden cases. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- s. 148(1) general small supplier 4-quarter threshold `$30,000 + prizes`. -/
def smallSupplierLimit4Q (prizes : Amount) : Amount :=
  evalExpr [("prizes", prizes)] (ruleFormula rule_RF_148_1)

/-- s. 148(1) public service body small supplier 4-quarter threshold `$50,000 + prizes`. -/
def smallSupplierLimit4QPsb (prizes : Amount) : Amount :=
  evalExpr [("prizes", prizes)] (ruleFormula rule_RF_148_1_PSB)

/-- s. 148(2) general single-quarter small supplier threshold `$30,000 + prizes`. -/
def smallSupplierLimit1Q (prizes : Amount) : Amount :=
  evalExpr [("prizes", prizes)] (ruleFormula rule_RF_148_2)

/-- s. 148(2) public service body single-quarter small supplier threshold `$50,000 + prizes`. -/
def smallSupplierLimit1QPsb (prizes : Amount) : Amount :=
  evalExpr [("prizes", prizes)] (ruleFormula rule_RF_148_2_PSB)

/-- s. 148.1(1) charity/public institution gross revenue `excess(gifts+grants+itaRevenue+capitalGains+otherRevenue, capitalLosses)`. -/
def charityGrossRevenue (gifts grants itaRevenue capitalGains otherRevenue capitalLosses : Amount) : Amount :=
  evalExpr [
    ("gifts", gifts),
    ("grants", grants),
    ("itaRevenue", itaRevenue),
    ("capitalGains", capitalGains),
    ("otherRevenue", otherRevenue),
    ("capitalLosses", capitalLosses)
  ] (ruleFormula rule_RF_148_1_1)

/-- s. 225(1) net tax `(taxCollectibleOrCollected + netTaxAdditions) - (itcClaimed + netTaxDeductions)` (positive or negative). -/
def netTax (taxCollectibleOrCollected netTaxAdditions itcClaimed netTaxDeductions : Amount) : Amount :=
  evalExpr [
    ("taxCollectibleOrCollected", taxCollectibleOrCollected),
    ("netTaxAdditions", netTaxAdditions),
    ("itcClaimed", itcClaimed),
    ("netTaxDeductions", netTaxDeductions)
  ] (ruleFormula rule_RF_225_1)

/-- s. 225(6)(a) bankruptcy pre-appointment return ITC/deduction cap. -/
def bankruptcyPreItcCap (preItcNetTax priorPeriodAmountsRequiredToBeRemitted priorPeriodPenaltyInterestInstalmentRepayment : Amount) : Amount :=
  evalExpr [
    ("preItcNetTax", preItcNetTax),
    ("priorPeriodAmountsRequiredToBeRemitted", priorPeriodAmountsRequiredToBeRemitted),
    ("priorPeriodPenaltyInterestInstalmentRepayment", priorPeriodPenaltyInterestInstalmentRepayment)
  ] (ruleFormula rule_RF_225_6A)

/-- s. 228(2.3)(d)(i) SLFI repayment of excess interim net tax refund `excess(absInterimNetTaxRefund, absNegativeNetTax)`. -/
def slfiExcessInterimRefund (absInterimNetTaxRefund absNegativeNetTax : Amount) : Amount :=
  evalExpr [
    ("absInterimNetTaxRefund", absInterimNetTaxRefund),
    ("absNegativeNetTax", absNegativeNetTax)
  ] (ruleFormula rule_RF_228_2_3D_i)

/-- s. 228(3)(a) SLFI final net tax refund `excess(absNegativeNetTax, absInterimNetTaxRefund)`. -/
def slfiFinalNetTaxRefund (absNegativeNetTax absInterimNetTaxRefund : Amount) : Amount :=
  evalExpr [
    ("absNegativeNetTax", absNegativeNetTax),
    ("absInterimNetTaxRefund", absInterimNetTaxRefund)
  ] (ruleFormula rule_RF_228_3A)

/-- s. 228(6) refund/rebate set-off against remittance `min(remittanceAmount, refundOrRebate)`. -/
def remittanceSetOff (remittanceAmount refundOrRebate : Amount) : Amount :=
  evalExpr [
    ("remittanceAmount", remittanceAmount),
    ("refundOrRebate", refundOrRebate)
  ] (ruleFormula rule_RF_228_6)

/-- s. 240(7) Ministerial security shortfall retention cap `excess(satisfactorySecurity, securityMaintained)`. -/
def securityShortfallCap (satisfactorySecurity securityMaintained : Amount) : Amount :=
  evalExpr [
    ("satisfactorySecurity", satisfactorySecurity),
    ("securityMaintained", securityMaintained)
  ] (ruleFormula rule_RF_240_7)

/-- s. 249(1) annualized threshold amount `365 * (personBaseConsideration * personBaseYearDayReciprocal) + associatesAnnualizedTotal`. -/
def annualThresholdAmount (personBaseConsideration personBaseYearDayReciprocal associatesAnnualizedTotal : Amount) : Amount :=
  evalExpr [
    ("personBaseConsideration", personBaseConsideration),
    ("personBaseYearDayReciprocal", personBaseYearDayReciprocal),
    ("associatesAnnualizedTotal", associatesAnnualizedTotal)
  ] (ruleFormula rule_RF_249_1)

/-- s. 249(2) cumulative quarterly threshold amount `personPrecedingQuarters + associatePrecedingQuarters`. -/
def quarterlyThresholdAmount (personPrecedingQuarters associatePrecedingQuarters : Amount) : Amount :=
  evalExpr [
    ("personPrecedingQuarters", personPrecedingQuarters),
    ("associatePrecedingQuarters", associatePrecedingQuarters)
  ] (ruleFormula rule_RF_249_2)
"""

GOLDEN = [
    ("golden_fp1_small_supplier_general_no_prizes",
     "amountEq (smallSupplierLimit4Q (d 0)) (d 30000) = true"),
    ("golden_fp2_small_supplier_psb_with_prizes",
     "amountEq (smallSupplierLimit4QPsb (d 8000)) (d 58000) = true"),
    ("golden_fp3_small_supplier_1q_general",
     "amountEq (smallSupplierLimit1Q (d 2500)) (d 32500) = true"),
    ("golden_fp4_small_supplier_1q_psb",
     "amountEq (smallSupplierLimit1QPsb (d 1000)) (d 51000) = true"),
    ("golden_fp5_charity_gross_revenue_net_of_cap_loss",
     "amountEq (charityGrossRevenue (d 100000) (d 80000) (d 40000) (d 20000) (d 15000) (d 10000)) (d 245000) = true"),
    ("golden_fp6_charity_gross_revenue_floored_at_zero",
     "amountEq (charityGrossRevenue (d 10000) (d 0) (d 0) (d 0) (d 0) (d 25000)) (d 0) = true"),
    ("golden_fp7_net_tax_positive_remittance",
     "amountEq (netTax (d 50000) (d 2000) (d 30000) (d 1000)) (d 21000) = true"),
    ("golden_fp8_net_tax_negative_refund",
     "amountEq (netTax (d 12000) (d 0) (d 19500) (d 500)) (d (-8000)) = true"),
    ("golden_fp9_bankruptcy_pre_itc_cap",
     "amountEq (bankruptcyPreItcCap (d 15000) (d 3000) (d 1500)) (d 19500) = true"),
    ("golden_fp10_slfi_excess_interim_refund_repay",
     "amountEq (slfiExcessInterimRefund (d 12000) (d 9000)) (d 3000) = true"),
    ("golden_fp11_slfi_final_refund_after_interim",
     "amountEq (slfiFinalNetTaxRefund (d 15000) (d 6000)) (d 9000) = true"),
    ("golden_fp12_remittance_setoff_capped_by_refund",
     "amountEq (remittanceSetOff (d 10000) (d 3500)) (d 3500) = true"),
    ("golden_fp13_remittance_setoff_capped_by_remittance",
     "amountEq (remittanceSetOff (d 4000) (d 9500)) (d 4000) = true"),
    ("golden_fp14_security_shortfall_cap",
     "amountEq (securityShortfallCap (d 50000) (d 20000)) (d 30000) = true"),
    ("golden_fp15_annual_threshold_full_year_plus_associates",
     "amountEq (annualThresholdAmount (d 4000000) ⟨1, 365⟩ (d 2500000)) (d 6500000) = true"),
    ("golden_fp16_annual_threshold_short_base_year_annualized",
     "amountEq (annualThresholdAmount (d 1000000) ⟨1, 182⟩ (d 0)) ⟨365000000, 182⟩ = true"),
    ("golden_fp17_quarterly_threshold_combined",
     "amountEq (quarterlyThresholdAmount (d 900000) (d 700000)) (d 1600000) = true"),
]

INTERACTIONS = [
    ("combo_net_tax_zero_when_a_equals_b",
     "amountEq (netTax (d 25000) (d 5000) (d 28000) (d 2000)) (d 0) = true"),
    ("combo_setoff_le_both_remittance_and_refund",
     "amountLe (remittanceSetOff (d 8000) (d 5000)) (d 5000) = true"),
    ("combo_slfi_repay_zero_when_counterfactual_refund_exceeds_interim",
     "amountEq (slfiExcessInterimRefund (d 6000) (d 10000)) (d 0) = true"),
    ("combo_security_shortfall_zero_when_fully_maintained",
     "amountEq (securityShortfallCap (d 25000) (d 25000)) (d 0) = true"),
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
        "-- Excise Tax Act (E-15): rules block eta-registration-filing,",
        "-- small suppliers, net tax, remittance/refunds, returns, registration/cancellation, and reporting periods.",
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
