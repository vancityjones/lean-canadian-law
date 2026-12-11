#!/usr/bin/env python3
"""Rules layer: Old Age Security Act (O-9), block oas-general-recovery:
Part IV (ss. 26.1 to 47) — general provisions, administration,
reconsideration, appeals, incapacity, estates, presumption of death,
remedial action, information sharing, regulations, non-assignability,
overpayment recovery and remission, international agreements, offences,
administrative penalties, and inspection powers — closed over the live
definitions in s. 2 that Part IV uses.

Encoded by the house method: a drafted first pass, a separate blind
second reading against the full official XML text (English and French),
a fix cycle, and post-fix re-judgment. Definition closure and golden
cases were fixed before drafting.

No arithmetic benefit formula is encoded in this block: Part IV carries
procedural, administrative, recovery, and enforcement rules (the OAS
recovery tax on higher-income pensioners is imposed by ITA s. 180.2 and
stays in the Income Tax Act family). Statutory caps, thresholds,
deadlines, and quorum counts are recorded in `amounts` and `conditions`.

Run: python3 tools/rules_oas-general-recovery.py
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
CHAPTER = "O-9"
BLOCK = "oas-general-recovery"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "OasGeneralRecovery.lean")
NAMESPACE = "CaLaw.Rules.OasGeneralRecovery"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

KINDS = {
    "duty", "prohibition", "permission", "power", "definition",
    "penalty", "exemption", "applicationGate", "saving",
}
OKINDS = {
    "subjectTo", "notwithstanding", "forGreaterCertainty",
    "exception", "deeming",
}


def edge(kind, target, words, note=""):
    return {
        "kind": kind,
        "target": target,
        "targetEncoded": False,
        "words": words,
        "note": note,
    }


def rule(rid, provision, section, kind, actor, statement,
         conditions=None, overrides=None, quote="",
         amounts=None, def_links=None):
    return {
        "id": rid,
        "provision": provision,
        "section": section,
        "kind": kind,
        "actor": actor,
        "statement": statement,
        "conditions": conditions or [],
        "overrides": overrides or [],
        "quote": quote,
        "formula": None,
        "amounts": amounts or [],
        "defLinks": def_links or [],
    }


DATA = [
    # =====================================================================
    # Section 2: 15 live definitions used in Part IV
    # =====================================================================
    rule(
        "OGR-2-ALLOWANCE", "2", "2", "definition", "the Act",
        "“allowance” means the allowance authorized to be paid under Part III. Part III itself (ss. 19-26, block oas-allowance) is not encoded in this block.",
        quote="allowance means the allowance authorized to be paid under Part III;",
    ),
    rule(
        "OGR-2-APPLICANT", "2", "2", "definition", "the Act",
        "“applicant” means a person who has applied, or is deemed to have applied, for a benefit, or with respect to whom an application for a benefit has been waived.",
        quote="applicant means a person who has applied, or is deemed to have applied, for a benefit, or with respect to whom an application for a benefit has been waived;",
        def_links=["OGR-2-BENEFIT", "OGR-2-APPLICATION"],
    ),
    rule(
        "OGR-2-APPLICATION", "2", "2", "definition", "the Act",
        "“application” means an application for a benefit.",
        quote="application means an application for a benefit;",
        def_links=["OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-2-BENEFICIARY", "2", "2", "definition", "the Act",
        "“beneficiary” means a person to whom payment of a benefit has been approved.",
        quote="beneficiary means a person to whom payment of a benefit has been approved;",
        def_links=["OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-2-BENEFIT", "2", "2", "definition", "the Act",
        "“benefit” means a pension, supplement or allowance.",
        quote="benefit means a pension, supplement or allowance;",
        def_links=["OGR-2-PENSION", "OGR-2-SUPPLEMENT", "OGR-2-ALLOWANCE"],
    ),
    rule(
        "OGR-2-CHEQUE", "2", "2", "definition", "the Act",
        "“cheque” means any instrument issued in payment of a benefit.",
        quote="cheque means any instrument issued in payment of a benefit;",
        def_links=["OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-2-COMMON-LAW-PARTNER", "2", "2", "definition", "the Act",
        "“common-law partner”, in relation to an individual, means a person cohabiting with the individual in a conjugal relationship at the relevant time after continuous cohabitation for at least one year; for greater certainty, in the case of death, the relevant time is the time of death.",
        conditions=[
            "cohabiting with the individual in a conjugal relationship at the relevant time",
            "has so cohabited for a continuous period of at least one year",
        ],
        overrides=[
            edge(
                "forGreaterCertainty",
                "the relevant time in the case of an individual's death",
                "For greater certainty, in the case of an individual’s death, the “relevant time” means the time of the individual’s death",
                "clarifies that 'relevant time' means the time of death when the individual has died",
            ),
        ],
        quote="common-law partner , in relation to an individual, means a person who is cohabiting with the individual in a conjugal relationship at the relevant time, having so cohabited with the individual for a continuous period of at least one year. For greater certainty, in the case of an individual’s death, the “relevant time” means the time of the individual’s death;",
        amounts=[("cohabitation_years", 1, 1)],
    ),
    rule(
        "OGR-2-CPI", "2", "2", "definition", "the Act",
        "“Consumer Price Index”, with respect to any adjustment quarter, means the average for that adjustment quarter of the Consumer Price Index for Canada as published by Statistics Canada under the Statistics Act for each month in that quarter. Statistics Act machinery and the s. 2 definitions of first/second adjustment quarter (and payment quarter/period, encoded in oas-gis) are outside this block.",
        quote="Consumer Price Index , with respect to any adjustment quarter, means the average for that adjustment quarter of the Consumer Price Index for Canada, as published by Statistics Canada under the authority of the Statistics Act , for each month in that adjustment quarter;",
    ),
    rule(
        "OGR-2-INCOME", "2", "2", "definition", "the Act",
        "“income” of a person for a calendar year means income computed in accordance with the Income Tax Act, subject to the statutory deductions and inclusions in paragraphs (a) to (e). The detailed paragraph (a)-(e) formula rules are encoded in block oas-gis; this rule provides the Part IV definition anchor for ss. 28(2), 34(d), and 44.1(1)(c).",
        overrides=[
            edge("exception", "Income Tax Act computation of income", "except that",
                 "modifies Income Tax Act income by paragraphs (a) to (e), encoded in full in oas-gis"),
        ],
        quote="income of a person for a calendar year means the person’s income for the year, computed in accordance with the Income Tax Act , except that",
        def_links=["OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-2-MINISTER", "2", "2", "definition", "the Act",
        "“Minister” means the Minister of Employment and Social Development.",
        quote="Minister means the Minister of Employment and Social Development;",
    ),
    rule(
        "OGR-2-PENSION", "2", "2", "definition", "the Act",
        "“pension” means a monthly pension authorized to be paid under Part I. Part I itself (ss. 3-9, block oas-pension) is not encoded in this block.",
        quote="pension means a monthly pension authorized to be paid under Part I;",
    ),
    rule(
        "OGR-2-PENSIONER", "2", "2", "definition", "the Act",
        "“pensioner” means a person whose application for a pension has been approved.",
        quote="pensioner means a person whose application for a pension has been approved;",
        def_links=["OGR-2-APPLICATION", "OGR-2-PENSION"],
    ),
    rule(
        "OGR-2-PRESCRIBED", "2", "2", "definition", "the Act",
        "“prescribed” means prescribed by the regulations. The Old Age Security Regulations themselves are not encoded in this block.",
        quote="prescribed means prescribed by the regulations;",
    ),
    rule(
        "OGR-2-SUPPLEMENT", "2", "2", "definition", "the Act",
        "“supplement” means a monthly guaranteed income supplement authorized to be paid under Part II. Part II itself (ss. 10-18.2) is encoded in block oas-gis.",
        quote="supplement means a monthly guaranteed income supplement authorized to be paid under Part II;",
    ),
    rule(
        "OGR-2-SURVIVOR", "2", "2", "definition", "the Act",
        "“survivor” means a person whose spouse or common-law partner has died and who has not thereafter become the spouse or common-law partner of another person.",
        conditions=[
            "the person's spouse or common-law partner has died",
            "the person has not thereafter become the spouse or common-law partner of another person",
        ],
        quote="survivor means a person whose spouse or common-law partner has died and who has not thereafter become the spouse or common-law partner of another person.",
        def_links=["OGR-2-COMMON-LAW-PARTNER"],
    ),

    # =====================================================================
    # Sections 26.1 to 27: Waived application deeming, invitations, CPI rebase
    # =====================================================================
    rule(
        "OGR-26.1A", "26.1", "26.1", "definition", "the Act",
        "When the Minister waives the requirement for an application for a benefit under this Act, the application is deemed to have been made by the applicant on the day on which the requirement is waived.",
        conditions=[
            "the requirement for an application for a benefit is waived by the Minister under this Act",
        ],
        overrides=[
            edge("deeming", "the date a waived benefit application is made",
                 "the application is deemed to have been made by the applicant on the day on which the requirement is waived",
                 "fixes the deemed application date as the day of Ministerial waiver"),
        ],
        quote="When the requirement for an application for a benefit is waived by the Minister under this Act, the application is deemed to have been made by the applicant on the day on which the requirement is waived",
        def_links=["OGR-2-APPLICATION", "OGR-2-BENEFIT", "OGR-2-MINISTER", "OGR-2-APPLICANT"],
    ),
    rule(
        "OGR-26.1B", "26.1", "26.1", "prohibition", "the Crown",
        "For greater certainty, where the requirement for an application for a benefit is waived under s. 26.1, the applicant shall not be paid that benefit for any month that is more than 11 months before the month in which the application is deemed to have been made.",
        conditions=[
            "the requirement for an application for a benefit has been waived by the Minister under this Act",
            "the month is more than 11 months before the month in which the application is deemed to have been made",
        ],
        overrides=[
            edge("forGreaterCertainty", "11-month retroactive payment limit on waived applications",
                 "for greater certainty, the applicant shall not be paid that benefit for any month that is more than 11 months before the month in which the application is deemed to have been made",
                 "confirms the 11-month retroactivity ceiling applies from the deemed application month"),
        ],
        quote="for greater certainty, the applicant shall not be paid that benefit for any month that is more than 11 months before the month in which the application is deemed to have been made.",
        amounts=[("max_retroactive_months", 11, 1)],
        def_links=["OGR-2-APPLICANT", "OGR-2-BENEFIT", "OGR-2-APPLICATION"],
    ),
    rule(
        "OGR-26.2", "26.2", "26.2", "power", "the Minister",
        "The Minister may invite persons to apply for benefits under this Act and, for that purpose, may collect personal information and make available or use personal information available to the Minister under this Act.",
        quote="The Minister may invite persons to make an application for benefits under this Act and may, for that purpose, collect personal information and make available or use personal information available to him or her under this Act.",
        def_links=["OGR-2-MINISTER", "OGR-2-APPLICATION", "OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-27", "27", "27", "definition", "the Act",
        "Where Statistics Canada adjusts the Consumer Price Index for Canada under the Statistics Act to reflect a new time basis or new content basis, a corresponding adjustment shall be made in the Consumer Price Index for any adjustment quarter used to calculate any benefit payable under this Act. Statistics Act machinery and the s. 2 definitions of first/second adjustment quarter (encoded in oas-gis) are outside this block.",
        conditions=[
            "the Consumer Price Index for Canada published by Statistics Canada under the Statistics Act is adjusted to reflect a new time basis or a new content basis",
        ],
        quote="Where at any time the Consumer Price Index for Canada, as published by Statistics Canada under the authority of the Statistics Act , is adjusted to reflect a new time basis or a new content basis, a corresponding adjustment shall be made in the Consumer Price Index with respect to any adjustment quarter that is used for the purpose of calculating the amount of any benefit that may be paid under this Act.",
        def_links=["OGR-2-CPI", "OGR-2-BENEFIT"],
    ),

    # =====================================================================
    # Sections 27.1 and 28: Reconsideration, SST Appeal, Tax Court Referral, Stay
    # =====================================================================
    rule(
        "OGR-27.1-1", "27.1(1)", "27.1", "permission", "a person dissatisfied with a benefit decision or determination",
        "A person dissatisfied with a decision or determination that no benefit may be paid or respecting the amount of a benefit may request reconsideration by the Minister in the prescribed form and manner within 90 days after written notification, or within any longer period the Minister allows before or after those 90 days.",
        conditions=[
            "dissatisfied with a decision or determination under this Act that no benefit may be paid or respecting the amount of a benefit",
            "made in the prescribed form and manner",
            "made within 90 days after the day of written notification, OR within any longer period allowed by the Minister either before or after expiry of those 90 days",
        ],
        quote="A person who is dissatisfied with a decision or determination made under this Act that no benefit may be paid to the person, or respecting the amount of a benefit that may be paid to the person, may, within ninety days after the day on which the person is notified in writing of the decision or determination, or within any longer period that the Minister may, either before or after the expiration of those ninety days, allow, make a request to the Minister in the prescribed form and manner for a reconsideration of that decision or determination.",
        amounts=[("reconsideration_window_days", 90, 1)],
        def_links=["OGR-2-BENEFIT", "OGR-2-MINISTER", "OGR-2-PRESCRIBED"],
    ),
    rule(
        "OGR-27.1-1.1", "27.1(1.1)", "27.1", "permission", "a person assessed a penalty under section 44.1 or a person on their behalf",
        "A person assessed a penalty under section 44.1 (or, subject to the regulations, someone on their behalf) who is dissatisfied with the imposition or amount of the penalty may request reconsideration by the Minister in the prescribed form and manner within 90 days after written notification, or any longer period the Minister allows before or after those 90 days.",
        conditions=[
            "a penalty has been assessed against the person under s. 44.1",
            "dissatisfied with the decision to impose the penalty or its amount",
            "made in the prescribed form and manner within 90 days after written notification, OR within any longer period allowed by the Minister before or after expiry",
        ],
        overrides=[
            edge("subjectTo", "the regulations", "subject to the regulations",
                 "governs who may request reconsideration on behalf of a penalized person"),
        ],
        quote="A person against whom a penalty has been assessed under section 44.1 or, subject to the regulations, any person on their behalf, who is dissatisfied with the decision to impose a penalty or with the amount of the penalty may, within ninety days after the day on which the person is notified in writing of the decision or determination, or within any longer period that the Minister may, either before or after the expiration of those ninety days, allow, request the Minister in the prescribed form and manner to reconsider the decision or determination.",
        amounts=[("reconsideration_window_days", 90, 1)],
        def_links=["OGR-2-MINISTER", "OGR-2-PRESCRIBED"],
    ),
    rule(
        "OGR-27.1-2", "27.1(2)", "27.1", "duty", "the Minister",
        "Without delay after receiving a reconsideration request under subsection 27.1(1) or (1.1), the Minister shall reconsider the decision or determination, may confirm or vary it and approve, fix, or deny a benefit, and shall without delay notify the requester in writing of the decision and reasons.",
        conditions=[
            "a request under s. 27.1(1) or (1.1) has been received by the Minister",
        ],
        quote="The Minister shall, without delay after receiving a request referred to in subsection (1) or (1.1), reconsider the decision or determination, as the case may be, and may confirm or vary it and may approve payment of a benefit, determine the amount of a benefit or determine that no benefit is payable, and shall without delay notify, in writing, the person who made the request of the Minister’s decision and of the reasons for it.",
        def_links=["OGR-2-MINISTER", "OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-28-1", "28(1)", "28", "permission", "a person dissatisfied with a section 27.1 reconsideration decision or a person on their behalf",
        "A person dissatisfied with a Minister's decision under section 27.1 (including a decision regarding further time to request reconsideration), or subject to the regulations someone on their behalf, may appeal to the Social Security Tribunal established under section 44 of the Department of Employment and Social Development Act (DESDA, outside this block).",
        conditions=[
            "dissatisfied with a decision of the Minister made under s. 27.1 (including a further-time decision)",
        ],
        overrides=[
            edge("subjectTo", "the regulations", "subject to the regulations",
                 "governs who may appeal to the Social Security Tribunal on behalf of the person"),
        ],
        quote="A person who is dissatisfied with a decision of the Minister made under section 27.1, including a decision in relation to further time to make a request, or, subject to the regulations, any person on their behalf, may appeal the decision to the Social Security Tribunal established under section 44 of the Department of Employment and Social Development Act .",
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-28-2A", "28(2)", "28", "duty", "the Social Security Tribunal",
        "On an appeal to the Social Security Tribunal where a ground of appeal is that the Minister's decision as to the income (or income from a particular source or sources) of an applicant, beneficiary, or their spouse/common-law partner was incorrectly made, the appeal on that ground must be referred in accordance with the regulations to the Tax Court of Canada for decision.",
        conditions=[
            "on an appeal to the Social Security Tribunal, a ground of appeal challenges the Minister's decision as to the income (or income from a particular source or sources) of an applicant, beneficiary, or their spouse or common-law partner",
            "referral proceeds in accordance with the regulations",
        ],
        quote="If, on an appeal to the Social Security Tribunal, it is a ground of the appeal that the decision made by the Minister as to the income or income from a particular source or sources of an applicant or beneficiary or of the spouse or common-law partner of the applicant or beneficiary was incorrectly made, the appeal on that ground must, in accordance with the regulations, be referred for decision to the Tax Court of Canada,",
        def_links=["OGR-2-MINISTER", "OGR-2-INCOME", "OGR-2-APPLICANT", "OGR-2-BENEFICIARY", "OGR-2-COMMON-LAW-PARTNER"],
    ),
    rule(
        "OGR-28-2B", "28(2)", "28", "definition", "the Act",
        "The Tax Court of Canada's decision on a subsection 28(2) income referral is final and binding for all purposes of the appeal to the Social Security Tribunal, subject only to variation by that Court in accordance with any decision on an appeal under the Tax Court of Canada Act relevant to the appeal to the Social Security Tribunal, and except in accordance with the Federal Courts Act. External court statutes are outside this block.",
        conditions=[
            "the appeal on the income ground has been referred to and decided by the Tax Court of Canada under s. 28(2)",
        ],
        overrides=[
            edge("subjectTo", "variation by the Tax Court of Canada in accordance with any decision on an appeal under the Tax Court of Canada Act relevant to the SST appeal",
                 "subject only to variation by that Court in accordance with any decision on an appeal under the Tax Court of Canada Act relevant to the appeal to the Social Security Tribunal",
                 "limits alteration of the Tax Court's referred income decision"),
            edge("exception", "judicial review or appeal under the Federal Courts Act",
                 "except in accordance with the Federal Courts Act",
                 "preserves Federal Courts Act recourse against the Tax Court's binding income determination"),
        ],
        quote="whose decision, subject only to variation by that Court in accordance with any decision on an appeal under the Tax Court of Canada Act relevant to the appeal to the Social Security Tribunal, is final and binding for all purposes of the appeal to the Social Security Tribunal except in accordance with the Federal Courts Act .",
    ),
    rule(
        "OGR-28-3", "28(3)", "28", "power", "the Minister",
        "If the Social Security Tribunal makes a decision respecting a benefit, the Minister may stay payment of the benefit until the later of (a) expiry of the period for applying for judicial review under the Federal Courts Act, and (b) where Her Majesty applies for judicial review, the month in which all judicial review proceedings are completed.",
        conditions=[
            "a decision is made by the Social Security Tribunal in respect of a benefit",
            "stay lasts until the later of expiry of the Federal Courts Act judicial review period or completion of all proceedings on a Crown judicial review application",
        ],
        quote="If a decision is made by the Social Security Tribunal in respect of a benefit, the Minister may stay payment of the benefit until the later of (a) the expiration of the period allowed for making an application under the Federal Courts Act for judicial review of the decision, and (b) where Her Majesty has made an application under the Federal Courts Act for judicial review of the decision, the month in which all proceedings in relation to the judicial review have been completed.",
        def_links=["OGR-2-BENEFIT", "OGR-2-MINISTER"],
    ),

    # =====================================================================
    # Section 28.1: Incapacity backdating
    # =====================================================================
    rule(
        "OGR-28.1-1", "28.1(1)", "28.1", "power", "the Minister",
        "Where an application for a benefit is made on behalf of a person and the Minister is satisfied on evidence provided by or on behalf of that person that the person was incapable of forming or expressing an intention to make an application on the person's own behalf on the day the application was actually made, the Minister may deem the application made in the later of the month preceding the first month the benefit could have commenced to be paid and the month that the Minister considers the person's last relevant period of incapacity to have commenced.",
        conditions=[
            "application for a benefit is made on behalf of a person",
            "Minister is satisfied on evidence provided by or on behalf of the person that the person was incapable of forming or expressing an intention to apply on the day the application was actually made",
        ],
        overrides=[
            edge("deeming", "the month an incapacitated person's benefit application was made",
                 "the Minister may deem the application to have been made in the month preceding the first month in which the relevant benefit could have commenced to be paid or in the month that the Minister considers the person’s last relevant period of incapacity to have commenced, whichever is the later.",
                 "backdates the application month for ongoing incapacity at the time of application"),
        ],
        quote="Where an application for a benefit is made on behalf of a person and the Minister is satisfied, on the basis of evidence provided by or on behalf of that person, that the person was incapable of forming or expressing an intention to make an application on the person’s own behalf on the day on which the application was actually made, the Minister may deem the application to have been made in the month preceding the first month in which the relevant benefit could have commenced to be paid or in the month that the Minister considers the person’s last relevant period of incapacity to have commenced, whichever is the later.",
        def_links=["OGR-2-APPLICATION", "OGR-2-BENEFIT", "OGR-2-MINISTER", "OGR-28.1-3"],
    ),
    rule(
        "OGR-28.1-2", "28.1(2)", "28.1", "power", "the Minister",
        "Where an application for a benefit is made by or on behalf of a person and the Minister is satisfied on evidence provided by or on behalf of that person that they were previously incapable of forming or expressing an intention to apply, ceased to be incapable before actually applying, and applied within the same number of days as the incapacity period (up to 12 months), or if fewer than 30 days then within 1 month after the month incapacity ceased, the Minister may deem the application made in the later of the month preceding the first payable month and the month that the Minister considers the person's last relevant period of incapacity to have commenced.",
        conditions=[
            "an application for a benefit is made by or on behalf of a person",
            "the Minister is satisfied, on the basis of evidence provided by or on behalf of that person, of (a), (b), and (c)",
            "(a) person was incapable of forming or expressing an intention to make an application before the actual application day",
            "(b) person ceased to be so incapable before that day",
            "(c)(i) application made within the same number of days as the incapacity period (capped at 12 months) starting on the day incapacity ceased, OR (c)(ii) if that period is fewer than 30 days, not more than 1 month after the month incapacity ceased",
        ],
        overrides=[
            edge("deeming", "the month a formerly incapacitated person's benefit application was made",
                 "the Minister may deem the application to have been made in the month preceding the first month in which the relevant benefit could have commenced to be paid or in the month that the Minister considers the person’s last relevant period of incapacity to have commenced, whichever is the later.",
                 "backdates the application month when applied promptly after regaining capacity"),
        ],
        quote="Where an application for a benefit is made by or on behalf of a person and the Minister is satisfied, on the basis of evidence provided by or on behalf of that person, that (a) the person was incapable of forming or expressing an intention to make an application before the day on which the application was actually made,",
        amounts=[
            ("max_grace_period_months", 12, 1),
            ("short_incapacity_threshold_days", 30, 1),
            ("short_incapacity_grace_months", 1, 1),
        ],
        def_links=["OGR-2-APPLICATION", "OGR-2-BENEFIT", "OGR-2-MINISTER", "OGR-28.1-3"],
    ),
    rule(
        "OGR-28.1-3", "28.1(3)", "28.1", "definition", "the Act",
        "For the purposes of subsections 28.1(1) and (2), a period of incapacity must be a continuous period, except as otherwise prescribed by the regulations.",
        overrides=[
            edge("exception", "prescribed exceptions to continuous incapacity",
                 "except as otherwise prescribed",
                 "yields to any regulatory exceptions to continuity"),
        ],
        quote="For the purposes of subsections (1) and (2), a period of incapacity must be a continuous period, except as otherwise prescribed.",
        def_links=["OGR-2-PRESCRIBED"],
    ),
    rule(
        "OGR-28.1-4", "28.1(4)", "28.1", "applicationGate", "the Act",
        "Section 28.1 applies only to persons who were incapacitated on or after January 1, 1995.",
        conditions=[
            "the person was incapacitated on or after January 1, 1995",
        ],
        overrides=[
            edge("subjectTo", "28.1(1)", "This section applies only to persons who were incapacitated on or after January 1, 1995.",
                 "gates both s. 28.1(1) and s. 28.1(2) to incapacity on or after January 1, 1995"),
            edge("subjectTo", "28.1(2)", "This section applies only to persons who were incapacitated on or after January 1, 1995.", ""),
        ],
        quote="This section applies only to persons who were incapacitated on or after January 1, 1995.",
    ),

    # =====================================================================
    # Sections 29 and 30: Post-death applications by estate or survivor
    # =====================================================================
    rule(
        "OGR-29-1", "29(1)", "29", "permission", "the estate, succession, liquidator, executor, administrator, heir, or prescribed person",
        "Despite anything in this Act, an application for a pension that would have been payable to a deceased person who would have been entitled before death on approval may be made within 1 year after death by the estate/succession, liquidator, executor, administrator, heir, or any person prescribed by regulation.",
        conditions=[
            "deceased person would have been entitled before death, on approval of an application, to payment of the pension under this Act",
            "application is made within one year after the person's death",
        ],
        overrides=[
            edge("notwithstanding", "anything in this Act", "Despite anything in this Act",
                 "allows a post-death pension application despite general lifetime-application rules"),
        ],
        quote="Despite anything in this Act, an application for a pension that would have been payable to a deceased person who, before their death, would have been entitled, on approval of an application, to payment of that pension under this Act may be made within one year after the person’s death by the estate or succession, by the liquidator, executor or administrator of the estate or succession or heir of that person or by any person that may be prescribed by regulation.",
        amounts=[("post_death_application_years", 1, 1)],
        def_links=["OGR-2-APPLICATION", "OGR-2-PENSION", "OGR-2-PRESCRIBED"],
    ),
    rule(
        "OGR-29-2", "29(2)", "29", "duty", "the Crown",
        "If an application is made under subsection 29(1), the pension that would have been payable to the deceased person shall be paid to the estate or succession or to any person prescribed by regulation.",
        conditions=[
            "an application is made under s. 29(1)",
        ],
        quote="If an application is made under subsection (1), the pension that would have been payable to a deceased person referred to in that subsection shall be paid to the estate or succession or to any person that may be prescribed by regulation.",
        def_links=["OGR-2-APPLICATION", "OGR-2-PENSION", "OGR-2-PRESCRIBED"],
    ),
    rule(
        "OGR-29-3", "29(3)", "29", "definition", "the Act",
        "Any application made under subsection 29(1) is deemed to have been received on the date of the deceased person's death.",
        overrides=[
            edge("deeming", "the date of receipt of a post-death estate pension application",
                 "is deemed to have been received on the date of the death of the person who, before their death, would have been entitled to payment of the pension",
                 "anchors retroactivity of an estate pension application to the date of death"),
        ],
        quote="Any application made under subsection (1) is deemed to have been received on the date of the death of the person who, before their death, would have been entitled to payment of the pension.",
        def_links=["OGR-2-APPLICATION", "OGR-2-PENSION"],
    ),
    rule(
        "OGR-30-1", "30(1)", "30", "permission", "a survivor",
        "Despite paragraph 19(6)(b) (Part III, unencoded), if a person dies and their survivor would have been entitled to an allowance under section 19 had they made a joint application before death, the survivor may apply for an allowance under section 19 within 1 year after the death.",
        conditions=[
            "a person dies and their survivor would have been entitled to an allowance under s. 19 had they made a joint application before the death",
            "application is made within one year after the death of the deceased person",
        ],
        overrides=[
            edge("notwithstanding", "19(6)(b)", "Despite paragraph 19(6)(b)",
                 "overrides the Part III bar in s. 19(6)(b) to allow a retroactive survivor allowance application"),
        ],
        quote="Despite paragraph 19(6)(b), if a person dies and the person’s survivor would have been entitled to an allowance under section 19 had the survivor and the deceased person made a joint application for it before the death of the deceased person, the survivor may make application for an allowance under section 19 within one year after the death of the deceased person.",
        amounts=[("survivor_application_years", 1, 1)],
        def_links=["OGR-2-SURVIVOR", "OGR-2-ALLOWANCE", "OGR-2-APPLICATION"],
    ),
    rule(
        "OGR-30-2", "30(2)", "30", "definition", "the Act",
        "An application under subsection 30(1) shall be considered and dealt with as though it had been a joint application of the survivor and the deceased person and had been received on the date of the deceased person's death. (Note: s. 30(3) is repealed.)",
        overrides=[
            edge("deeming", "a survivor's post-death allowance application treated as a joint application received on the date of death",
                 "as though it had been a joint application of the survivor and the deceased person and had been received on the date of the death of the deceased person",
                 "treats the survivor's solo post-death filing as a joint application received at death"),
        ],
        quote="An application referred to in subsection (1) shall be considered and dealt with as though it had been a joint application of the survivor and the deceased person and had been received on the date of the death of the deceased person.",
        def_links=["OGR-2-APPLICATION", "OGR-2-SURVIVOR"],
    ),

    # =====================================================================
    # Sections 31 and 32: Presumption of death & Departmental error relief
    # =====================================================================
    rule(
        "OGR-31-1", "31(1)", "31", "power", "the Minister",
        "Where an applicant or beneficiary has disappeared under circumstances that, in the Minister's opinion, raise beyond a reasonable doubt a presumption of death, the Minister may issue a certificate declaring presumed death and stating the presumed date, whereupon the person is deemed for all purposes of this Act to have died on that date.",
        conditions=[
            "applicant or beneficiary has disappeared under circumstances raising, in the Minister's opinion, a presumption of death beyond a reasonable doubt",
        ],
        overrides=[
            edge("deeming", "the death and date of death of a disappeared applicant or beneficiary",
                 "shall be deemed for all purposes of this Act to have died on the date so stated in the certificate",
                 "establishes statutory death date for all OAS Act purposes upon issuance of the certificate"),
        ],
        quote="Where an applicant or beneficiary has disappeared under circumstances that, in the opinion of the Minister, raise beyond a reasonable doubt a presumption that the applicant or beneficiary is dead, the Minister may issue a certificate declaring that the applicant or beneficiary is presumed to be dead and stating the date on which the death is presumed to have occurred, and thereupon the applicant or beneficiary shall be deemed for all purposes of this Act to have died on the date so stated in the certificate.",
        def_links=["OGR-2-APPLICANT", "OGR-2-BENEFICIARY", "OGR-2-MINISTER"],
    ),
    rule(
        "OGR-31-2", "31(2)", "31", "power", "the Minister",
        "If satisfied from new information or evidence after issuing a subsection 31(1) certificate that the date of death differs, the Minister may revoke the certificate and issue a new one with a different date, whereupon the person is deemed for all purposes of this Act to have died on the new date.",
        conditions=[
            "a certificate was issued under s. 31(1)",
            "Minister is satisfied from new information or evidence that the date of death differs from the stated date",
        ],
        overrides=[
            edge("deeming", "the revised date of death of the applicant or beneficiary",
                 "shall be deemed for all purposes of this Act to have died on the date so stated in the new certificate",
                 "replaces the deemed date of death upon issuance of a revised certificate"),
        ],
        quote="If, after issuing a certificate under subsection (1), the Minister is satisfied from new information or evidence that the date of death is different from that stated in the certificate, the Minister may revoke the certificate and issue a new certificate stating a different date, in which case the applicant or beneficiary shall be deemed for all purposes of this Act to have died on the date so stated in the new certificate.",
        def_links=["OGR-2-MINISTER", "OGR-2-APPLICANT", "OGR-2-BENEFICIARY"],
    ),
    rule(
        "OGR-31-3", "31(3)", "31", "duty", "the Minister",
        "If satisfied from new information or evidence after issuing a section 31 certificate that the named person is alive, the Minister shall forthwith revoke the certificate and cause their benefits to be reinstated effective the month following the stated presumed death date, subject to eligibility provisions of this Act.",
        conditions=[
            "a certificate was issued under s. 31",
            "Minister is satisfied from new information or evidence that the named applicant or beneficiary is alive",
        ],
        overrides=[
            edge("subjectTo", "the provisions of this Act relating to the person's eligibility to receive those benefits",
                 "subject to the provisions of this Act relating to the person’s eligibility to receive those benefits",
                 "conditions reinstatement on the person's underlying statutory eligibility"),
        ],
        quote="If, after issuing a certificate under this section, the Minister is satisfied from new information or evidence that the applicant or beneficiary named in the certificate is alive, the Minister shall forthwith revoke the certificate and cause that person’s benefits to be re-instated effective the month following the date of the person’s presumed death stated in the certificate, subject to the provisions of this Act relating to the person’s eligibility to receive those benefits.",
        def_links=["OGR-2-MINISTER", "OGR-2-APPLICANT", "OGR-2-BENEFICIARY", "OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-31-4", "31(4)", "31", "exemption", "the Minister",
        "For the purposes of section 31, the Minister is not bound by the issuance or revocation of a death certificate by any other authority.",
        overrides=[
            edge("exception", "issuance or revocation of a death certificate by any other authority",
                 "is not bound by the issuance or revocation of a death certificate by any other authority",
                 "exempts Ministerial presumption-of-death determinations under s. 31 from death certificates issued or revoked by other authorities"),
        ],
        quote="For the purposes of this section, the Minister is not bound by the issuance or revocation of a death certificate by any other authority.",
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-32", "32", "32", "duty", "the Minister",
        "Where the Minister is satisfied that due to erroneous advice or administrative error in administering this Act a person has been denied a benefit (or portion of a benefit) to which they would have been entitled, the Minister shall take such remedial action as the Minister considers appropriate to place the person in the position they would have been in absent the error.",
        conditions=[
            "Minister is satisfied that as a result of erroneous advice or administrative error in administering this Act, a person has been denied a benefit or portion of a benefit to which they would have been entitled",
        ],
        quote="Where the Minister is satisfied that, as a result of erroneous advice or administrative error in the administration of this Act, any person has been denied a benefit, or a portion of a benefit, to which that person would have been entitled under this Act, the Minister shall take such remedial action as the Minister considers appropriate to place the person in the position that the person would be in under this Act had the erroneous advice not been given or the administrative error not been made.",
        def_links=["OGR-2-MINISTER", "OGR-2-BENEFIT"],
    ),

    # =====================================================================
    # Sections 33 and 33.1: Information-sharing definitions & interagency sharing
    # (ss. 33.01-33.09 and 33.11-33.13 are repealed)
    # =====================================================================
    rule(
        "OGR-33-1-ADMIN", "33(1)", "33", "definition", "the Act",
        "In sections 33, 33.1, and 39, “administration” includes the development, operation, evaluation and enforcement of policies and programs.",
        quote="administration includes the development, operation, evaluation and enforcement of policies and programs.",
    ),
    rule(
        "OGR-33-1-FED-INST", "33(1)", "33", "definition", "the Act",
        "In sections 33, 33.1, and 39, “federal institution” means a department or any other body referred to in Schedule I, I.1, II or III to the Financial Administration Act (FAA Schedules are outside this block).",
        quote="federal institution means a department or any other body referred to in Schedule I, I.1, II or III to the Financial Administration Act .",
    ),
    rule(
        "OGR-33-1-PUB-OFF", "33(1)", "33", "definition", "the Act",
        "In sections 33, 33.1, and 39, “public officer” means an officer or employee of a federal institution, or a prescribed individual or member of a prescribed class of individuals.",
        quote="public officer means an officer or employee of a federal institution, or a prescribed individual or a member of a prescribed class of individuals.",
        def_links=["OGR-33-1-FED-INST", "OGR-2-PRESCRIBED"],
    ),
    rule(
        "OGR-33-2", "33(2)", "33", "saving", "the Act",
        "The definition of a word or expression in subsection 33(1) does not affect its interpretation in any other provision of this Act.",
        overrides=[
            edge("exception", "interpretation of terms in other provisions of this Act",
                 "The definition of a word or expression in subsection (1) does not affect its interpretation in any other provision of this Act.",
                 "saving: confines the s. 33(1) definitions strictly to ss. 33, 33.1, and 39"),
        ],
        quote="The definition of a word or expression in subsection (1) does not affect its interpretation in any other provision of this Act.",
    ),
    rule(
        "OGR-33.1", "33.1", "33.1", "power", "the Minister of National Revenue, Minister of Citizenship and Immigration (and officers/employees), and Commissioner of Corrections (and CSC staff)",
        "Despite any other Act or law, if necessary for the administration of this Act, (a) the Minister of National Revenue or a designate may make available to the Minister or a designated ESDC public officer a report providing information available to the Minister of National Revenue; (b) the Minister of Citizenship and Immigration and department officers/employees may make available to the Minister or an ESDC public officer any information obtained in the administration of the Citizenship Act or IRPA; and (c) the Commissioner of Corrections or CSC staff may make available to the Minister or an ESDC public officer any personal information obtained in the administration of the Corrections and Conditional Release Act. External statutes are outside this block.",
        conditions=[
            "the information is necessary for the administration of this Act",
        ],
        overrides=[
            edge("notwithstanding", "any other Act or law", "Despite any other Act or law",
                 "overrides external confidentiality bars (e.g., ITA s. 241, Privacy Act) for OAS administration data sharing"),
        ],
        quote="Despite any other Act or law, (a) the Minister of National Revenue or any person that he or she designates may make available to the Minister, or to a public officer of the Department of Employment and Social Development that is designated by the Minister, a report providing information that is available to the Minister of National Revenue, if the information is necessary for the administration of this Act;",
        def_links=["OGR-2-MINISTER", "OGR-33-1-PUB-OFF", "OGR-33-1-ADMIN"],
    ),

    # =====================================================================
    # Sections 34 to 35.1: Regulations, interest regulations, forms, in-person
    # (s. 34.1 and s. 34(r)-(s) are repealed)
    # =====================================================================
    rule(
        "OGR-34", "34", "34", "power", "the Governor in Council",
        "The Governor in Council may make regulations for carrying the purposes and provisions of this Act into effect, including paragraphs (a) to (q) covering application procedures, CPI averaging, defining 'pension income' for s. 14, determining cessation/loss months, pre-1952 Old Age Pensions Act deemed applications, beneficiary evidence, SIN assignment, residence/absence deeming, less-than-monthly payment (or monthly payment of the prescribed amount) for allowances below a prescribed amount not exceeding $2, suspension during eligibility investigation and reinstatement/resumption of payment, separation deeming for ss. 15 and 19, deduction/retention recovery, extended reconsideration periods (s. 27.1), Tax Court referral procedure (s. 28(2)), incapable-person trusteeship, sponsorship-bar events (ss. 11(8), 19(6.2), 21(9.1)), and anything prescribed. (Paragraphs (r)-(s) are repealed; the regulations themselves are outside this block.)",
        overrides=[
            edge("forGreaterCertainty", "generality of the Governor in Council's regulation-making power",
                 "without restricting the generality of the foregoing",
                 "preserves general regulation-making scope alongside enumerated paragraphs (a) to (q)"),
        ],
        quote="The Governor in Council may make regulations for carrying the purposes and provisions of this Act into effect and, without restricting the generality of the foregoing, may make regulations",
        amounts=[("small_allowance_max_dollars", 2, 1)],
        def_links=[
            "OGR-2-APPLICATION", "OGR-2-CPI", "OGR-2-APPLICANT",
            "OGR-2-COMMON-LAW-PARTNER", "OGR-2-INCOME", "OGR-2-PENSION",
            "OGR-2-BENEFICIARY", "OGR-2-MINISTER", "OGR-2-ALLOWANCE",
            "OGR-2-PRESCRIBED", "OGR-2-BENEFIT", "OGR-2-PENSIONER",
        ],
    ),
    rule(
        "OGR-34.2", "34.2", "34.2", "power", "the Governor in Council",
        "The Governor in Council may make regulations respecting interest on amounts owing to Her Majesty under this Act, including (a) circumstances where payable, (b) rates or calculation, (c) terms and conditions of imposition and payment, and (d) terms and conditions for the Minister to waive, reduce, or remit interest. (Note: s. 34.1 is repealed.)",
        quote="The Governor in Council may make regulations respecting the payment of interest on amounts owing to Her Majesty under this Act, including regulations prescribing (a) the circumstances in which interest is payable; (b) rates of interest or the manner of calculating rates of interest; (c) terms and conditions for the imposition and payment of interest; and (d) terms and conditions under which the Minister may waive, reduce or remit the interest payable.",
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-35", "35", "35", "duty", "any person making an application, statement, or notification under this Act",
        "Every application, statement, or notification required or permitted by this Act shall be made or given in such form as the Minister may require.",
        quote="Every application, statement or notification required or permitted by this Act shall be made or given in such form as the Minister may require.",
        def_links=["OGR-2-APPLICATION", "OGR-2-MINISTER"],
    ),
    rule(
        "OGR-35.1", "35.1", "35.1", "power", "the Minister",
        "The Minister may require an applicant, other person, or group/class of persons to attend at a suitable place and time to make an application for benefits in person or provide additional information about an application.",
        quote="The Minister may require an applicant or other person or a group or class of persons to be at a suitable place at a suitable time in order to make an application for benefits in person or to provide additional information about an application.",
        def_links=["OGR-2-MINISTER", "OGR-2-APPLICANT", "OGR-2-APPLICATION", "OGR-2-BENEFIT"],
    ),

    # =====================================================================
    # Section 36: Non-assignability, seizure exemption, & provincial/DVA set-off
    # =====================================================================
    rule(
        "OGR-36-1A", "36(1)", "36", "prohibition", "any person",
        "A benefit shall not be assigned, charged, attached, anticipated, or given as security.",
        quote="A benefit shall not be assigned, charged, attached, anticipated or given as security,",
        def_links=["OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-36-1B", "36(1)", "36", "definition", "the Act",
        "Any transaction purporting to assign, charge, attach, anticipate, or give as security a benefit is void.",
        quote="any transaction purporting to assign, charge, attach, anticipate or give as security a benefit is void.",
        def_links=["OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-36-1.1", "36(1.1)", "36", "exemption", "a beneficiary",
        "A benefit is exempt from seizure and execution, either at law or in equity.",
        quote="A benefit is exempt from seizure and execution, either at law or in equity.",
        def_links=["OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-36-2", "36(2)", "36", "power", "the Minister",
        "Despite subsections 36(1) and (1.1), if a provincial or municipal authority paid an advance, assistance, or welfare payment for a period that would not have been paid had an OAS benefit been paid, and an OAS benefit subsequently becomes payable for that period, the Minister may (subject to prescribed terms and conditions) deduct from the benefit and pay to that authority up to the amount of the advance or assistance paid.",
        conditions=[
            "a provincial or municipal authority in a province paid an advance, assistance, or welfare payment for a month or portion of a month that would not have been paid had an OAS benefit been paid for that period",
            "an OAS benefit subsequently becomes payable or payment may be made for that period",
            "deduction is in accordance with any prescribed terms and conditions and does not exceed the advance/assistance/welfare amount paid",
        ],
        overrides=[
            edge("notwithstanding", "36(1)", "Despite subsections (1) and (1.1)",
                 "permits provincial/municipal social assistance reimbursement despite benefit non-assignability and seizure exemption"),
            edge("notwithstanding", "36(1.1)", "Despite subsections (1) and (1.1)", ""),
        ],
        quote="Despite subsections (1) and (1.1), if a provincial authority or a municipal authority in a province pays a person any advance or assistance or welfare payment for a month or a portion of a month that would not be paid if a benefit under this Act had been paid for that period and subsequently a benefit becomes payable or payment of a benefit may be made under this Act to that person for that period, the Minister may, in accordance with any terms and conditions that may be prescribed, deduct from the benefit and pay to the provincial authority or municipal authority, as the case may be, an amount not more than the amount of the advance or assistance or welfare payment paid.",
        def_links=["OGR-2-BENEFIT", "OGR-2-MINISTER", "OGR-2-PRESCRIBED"],
    ),
    rule(
        "OGR-36-3", "36(3)", "36", "power", "the Minister",
        "Notwithstanding subsections 36(1) and (1.1), if a benefit administered by the Minister of Veterans Affairs was received for a period after this subsection came into force that would not have been received had an OAS benefit been paid, and an OAS benefit subsequently becomes payable for that period, the Minister may deduct and pay to the Department of Veterans Affairs up to the DVA benefit amount, provided the person consented in writing on or before receiving the DVA benefit.",
        conditions=[
            "a benefit under an Act administered by the Minister of Veterans Affairs was received for a month or portion of a month after s. 36(3) came into force that would not have been received had an OAS benefit been paid",
            "an OAS benefit subsequently becomes payable or may be paid for that period",
            "the person consented in writing on or before receiving the DVA benefit to the deduction and payment by the Minister",
            "amount deducted does not exceed the DVA benefit amount",
        ],
        overrides=[
            edge("notwithstanding", "36(1)", "Notwithstanding subsections (1) and (1.1)",
                 "permits Veterans Affairs reimbursement with prior written consent despite non-assignability and seizure exemption"),
            edge("notwithstanding", "36(1.1)", "Notwithstanding subsections (1) and (1.1)", ""),
        ],
        quote="Notwithstanding subsections (1) and (1.1), where any benefit is received for a month or any portion of a month after this subsection comes into force under any Act of Parliament that is administered by the Minister of Veterans Affairs, that would not have been received if a benefit under this Act had been paid for that period and subsequently a benefit becomes payable or payment of a benefit may be made under this Act to that person for that period, the Minister may deduct from the benefit and pay to the Department of Veterans Affairs an amount not exceeding the amount of the benefit if that person had, on or before receiving the benefit from the Department of Veterans Affairs, consented in writing to the deduction and payment by the Minister.",
        def_links=["OGR-2-BENEFIT", "OGR-2-MINISTER"],
    ),

    # =====================================================================
    # Section 37: Return of overpayments, Crown debt, set-off, certification,
    # garnishment, affidavit of service, remission, and FAA s. 155.1 carve-out
    # (s. 37(3) is repealed)
    # =====================================================================
    rule(
        "OGR-37-1", "37(1)", "37", "duty", "a person who received an unentitled or excess benefit payment",
        "A person who has received or obtained by cheque or otherwise a benefit payment to which they are not entitled, or in excess of entitlement, shall forthwith return the cheque, payment amount, or excess amount.",
        conditions=[
            "person received or obtained by cheque or otherwise a benefit payment to which they are not entitled, OR a benefit payment exceeding their entitlement",
        ],
        quote="A person who has received or obtained by cheque or otherwise a benefit payment to which the person is not entitled, or a benefit payment in excess of the amount of the benefit payment to which the person is entitled, shall forthwith return the cheque or the amount of the benefit payment, or the excess amount, as the case may be.",
        def_links=["OGR-2-CHEQUE", "OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-37-2", "37(2)", "37", "definition", "the Act",
        "An unentitled or excess benefit payment received or obtained by a person constitutes a debt due to Her Majesty and is recoverable at any time in the Federal Court, any other court of competent jurisdiction, or any other manner provided by this Act.",
        conditions=[
            "person received or obtained a benefit payment to which they are not entitled or in excess of entitlement",
        ],
        quote="If a person has received or obtained a benefit payment to which the person is not entitled, or a benefit payment in excess of the amount of the benefit payment to which the person is entitled, the amount of the benefit payment or the excess amount, as the case may be, constitutes a debt due to Her Majesty and is recoverable at any time in the Federal Court or any other court of competent jurisdiction or in any other manner provided by this Act.",
        def_links=["OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-37-2.01", "37(2.01)", "37", "definition", "the Act",
        "Interest payable under this Act constitutes a debt due to Her Majesty and is recoverable at any time in the Federal Court, any other court of competent jurisdiction, or any other manner provided by this Act.",
        quote="Interest payable under this Act constitutes a debt due to Her Majesty and is recoverable at any time in the Federal Court or any other court of competent jurisdiction or in any other manner provided by this Act.",
    ),
    rule(
        "OGR-37-2.02", "37(2.02)", "37", "definition", "the Act",
        "The amount of a penalty imposed on a person under section 44.1 constitutes a debt due to Her Majesty and is recoverable at any time in the Federal Court, any other court of competent jurisdiction, or any other manner provided by this Act.",
        quote="The amount of a penalty imposed on a person under section 44.1 constitutes a debt due to Her Majesty and is recoverable at any time in the Federal Court or any other court of competent jurisdiction or in any other manner provided by this Act.",
    ),
    rule(
        "OGR-37-2.1", "37(2.1)", "37", "power", "the Minister",
        "If any amount is or becomes payable to the debtor or to their estate or succession under this Act or any other Act or program administered by the Minister, the debt may be deducted and retained out of the payable amount in the prescribed manner.",
        conditions=[
            "an amount is or becomes payable to the person or their estate/succession under this Act or any other Act or program administered by the Minister",
            "deducted and retained in the prescribed manner",
        ],
        quote="If any amount is or becomes payable to the person or to the person’s estate or succession under this Act or any other Act or program administered by the Minister, the amount of the debt may be deducted and retained out of the amount payable in the prescribed manner.",
        def_links=["OGR-2-MINISTER", "OGR-2-PRESCRIBED"],
    ),
    rule(
        "OGR-37-2.2", "37(2.2)", "37", "power", "the Minister",
        "All or part of an unrecovered debt may be certified by the Minister (a) without delay if in the Minister's opinion the debtor is attempting to avoid payment, and (b) in any other case, upon expiry of 30 days after default.",
        conditions=[
            "all or part of the debt has not been recovered",
            "(a) without delay if in the Minister's opinion the debtor is attempting to avoid payment, OR (b) after 30 days following default",
        ],
        quote="All or part of the debt that has not been recovered may be certified by the Minister (a) without delay, if in the Minister’s opinion the person liable to pay the amount is attempting to avoid payment; and (b) in any other case, on the expiration of 30 days after the default.",
        amounts=[("certification_default_days", 30, 1)],
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-37-2.3A", "37(2.3)", "37", "duty", "the Federal Court",
        "On production to the Federal Court, a subsection 37(2.2) debt certificate shall be registered in the Court.",
        conditions=[
            "the certificate is produced to the Federal Court",
        ],
        quote="On production to the Federal Court, the certificate shall be registered in the Court.",
    ),
    rule(
        "OGR-37-2.3B", "37(2.3)", "37", "definition", "the Act",
        "When a subsection 37(2.2) certificate is registered in the Federal Court, it has the same force and effect, and all proceedings may be taken, as if it were a judgment obtained in the Federal Court for a debt of the amount specified in the certificate.",
        conditions=[
            "the certificate is registered in the Federal Court",
        ],
        overrides=[
            edge("deeming", "a registered section 37(2.2) debt certificate treated as a Federal Court judgment",
                 "as if the certificate were a judgment obtained in the Court for a debt of the amount specified in the certificate",
                 "gives a registered administrative debt certificate full Federal Court judgment force"),
        ],
        quote="When it is registered, it has the same force and effect, and all proceedings may be taken, as if the certificate were a judgment obtained in the Court for a debt of the amount specified in the certificate.",
    ),
    rule(
        "OGR-37-2.4", "37(2.4)", "37", "power", "the Minister (or the Crown; passive in text)",
        "A certificate registered under subsection 37(2.3) may also be registered in the superior court of a province as if it were a document evidencing a judgment of that court.",
        conditions=[
            "the certificate has been registered in the Federal Court under s. 37(2.3)",
        ],
        overrides=[
            edge("deeming", "a Federal Court certificate registered in a provincial superior court treated as a judgment of that court",
                 "as if it were a document evidencing a judgment of that court",
                 "enables provincial superior court registration and enforcement"),
        ],
        quote="A certificate registered under subsection (2.3) may also be registered in the superior court of a province as if it were a document evidencing a judgment of that court.",
    ),
    rule(
        "OGR-37-2.5", "37(2.5)", "37", "definition", "the Act",
        "All reasonable costs and charges for registering the certificate are recoverable in the same way as if they had been certified and the certificate registered under section 37.",
        overrides=[
            edge("deeming", "reasonable certificate-registration costs treated as certified and registered debt",
                 "as if they had been certified and the certificate registered under this section",
                 "allows recovery of registration costs alongside the certified debt"),
        ],
        quote="All reasonable costs and charges for the registration of the certificate are recoverable in the same way as if they had been certified and the certificate registered under this section.",
    ),
    rule(
        "OGR-37-2.6", "37(2.6)", "37", "power", "the Minister (or the Crown; passive in text)",
        "A document issued by the Federal Court or a provincial superior court evidencing a certificate registered under subsection 37(2.3) or (2.4) may be recorded to create security, a charge, a lien, or a legal hypothec on land (or an interest in land) held or owned by the debtor in a province, in the same manner as a provincial superior court judgment document under provincial law.",
        conditions=[
            "a document has been issued by the Federal Court or a provincial superior court evidencing a certificate registered under s. 37(2.3) or (2.4)",
            "recorded in accordance with the law of the province in the same manner as a provincial superior court judgment document",
        ],
        quote="A document issued by the Federal Court or by a superior court of a province evidencing a certificate in respect of a debtor registered under subsection (2.3) or (2.4) may be recorded for the purpose of creating security, or a charge, lien or legal hypothec, on land in a province, or on an interest in land in a province, held or owned by the debtor, in the same manner as a document evidencing a judgment of the superior court of the province against a person for a debt owing by the person may be recorded in accordance with the law of the province to create security, or a charge, lien or legal hypothec, on land, or an interest in land, held or owned by the person.",
    ),
    rule(
        "OGR-37-2.7", "37(2.7)", "37", "power", "the Minister",
        "If the Minister knows or suspects that a person is or is about to become indebted or liable to make a payment to an OAS debtor, the Minister may by notice served personally or by confirmed delivery service require that third party to pay all or part of that money to the Receiver General on account of the debtor's liability (third-party garnishment).",
        conditions=[
            "Minister knows or suspects a person is or is about to become indebted or liable to make a payment to a person liable to pay Her Majesty under this Act",
            "notice is served personally or by confirmed delivery service",
        ],
        quote="If the Minister knows or suspects that a person is or is about to become indebted or liable to make a payment to a person liable to make a payment to Her Majesty under this Act, the Minister may, by a notice served personally or by confirmed delivery service, require the first person to pay the money otherwise payable to the second person in whole or in part to the Receiver General on account of the second person’s liability.",
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-37-2.8", "37(2.8)", "37", "definition", "the Act",
        "An amount not paid as required by a third-party garnishment notice under subsection 37(2.7) is a debt due to Her Majesty.",
        quote="An amount not paid as required by a notice under subsection (2.7) is a debt due to Her Majesty.",
    ),
    rule(
        "OGR-37-2.9", "37(2.9)", "37", "definition", "the Act",
        "Where this Act or the regulations provide for personal service of a request for information, notice, or demand, an affidavit of the server stating (a) charge of appropriate records and knowledge of the facts, (b) personal service on a named day on the addressee, and (c) identification of an attached true copy as an exhibit is evidence of personal service and of the request, notice, or demand.",
        conditions=[
            "this Act or the regulations provide for personal service of a request for information, notice, or demand",
            "(a) server states charge of appropriate records and knowledge of the facts",
            "(b) server states personal service on a named day on the addressee",
            "(c) server identifies an attached true copy as an exhibit",
        ],
        quote="If provision is made by this Act or the regulations for personal service of a request for information or a notice or demand, an affidavit of the person effecting service stating that (a) the person has charge of the appropriate records and has knowledge of the facts in the particular case, (b) such a request, notice or demand was served personally on a named day on the person to whom it was directed, and (c) the person identifies as an exhibit attached to the affidavit a true copy of the request, notice or demand, is evidence of the personal service and of the request, notice or demand.",
    ),
    rule(
        "OGR-37-4", "37(4)", "37", "power", "the Minister",
        "Notwithstanding subsections 37(1), (2), and (3) (note: s. 37(3) is repealed), the Minister may remit all or any portion of an unentitled or excess benefit payment if satisfied that (a) it cannot be collected within the reasonably foreseeable future, (b) collection costs are likely to equal or exceed the amount, (c) repayment would cause undue hardship, or (d) it resulted from erroneous advice or administrative error — unless the person was convicted of an OAS Act or Criminal Code offence in connection with obtaining the payment.",
        conditions=[
            "person received or obtained an unentitled or excess benefit payment",
            "(a) cannot be collected within reasonably foreseeable future, OR (b) administrative collection costs likely equal or exceed amount, OR (c) repayment would cause undue hardship, OR (d) resulted from erroneous advice or administrative error in administering this Act",
            "person has not been convicted of an offence under this Act or the Criminal Code in connection with obtaining the benefit payment",
        ],
        overrides=[
            edge("notwithstanding", "37(1)", "Notwithstanding subsections (1), (2) and (3)",
                 "authorizes debt remission despite the duty to return (37(1)), Crown debt (37(2)), and repealed s. 37(3)"),
            edge("notwithstanding", "37(2)", "Notwithstanding subsections (1), (2) and (3)", ""),
            edge("notwithstanding", "37(3)", "Notwithstanding subsections (1), (2) and (3)", ""),
            edge("exception", "a person convicted of an OAS Act or Criminal Code offence in obtaining the payment",
                 "unless that person has been convicted of an offence under any provision of this Act or of the Criminal Code in connection with the obtaining of the benefit payment",
                 "bars remission where the overpayment was obtained via a convicted offence"),
        ],
        quote="Notwithstanding subsections (1), (2) and (3), where a person has received or obtained a benefit payment to which that person is not entitled or a benefit payment in excess of the amount of the benefit payment to which that person is entitled and the Minister is satisfied that",
        def_links=["OGR-2-BENEFIT", "OGR-2-MINISTER"],
    ),
    rule(
        "OGR-37-5", "37(5)", "37", "applicationGate", "the Act",
        "Section 155.1 of the Financial Administration Act (general Crown interest/administrative charges, outside this block) does not apply in relation to amounts owing to Her Majesty under this Act.",
        overrides=[
            edge("exception", "section 155.1 of the Financial Administration Act",
                 "Section 155.1 of the Financial Administration Act does not apply in relation to amounts owing to Her Majesty under this Act.",
                 "disapplies general FAA s. 155.1 Crown interest rules in favour of OAS Act s. 34.2 regulations"),
        ],
        quote="Section 155.1 of the Financial Administration Act does not apply in relation to amounts owing to Her Majesty under this Act.",
    ),

    # =====================================================================
    # Sections 38 to 43: Commissioners for oaths, provincial agreements,
    # international reciprocal agreements, and Parliamentary negative resolution
    # =====================================================================
    rule(
        "OGR-38-1", "38(1)", "38", "power", "an officer or employee of Her Majesty authorized by the Minister",
        "Any officer or employee of Her Majesty authorized by the Minister may, in the course of employment and subject to any other federal or provincial Act, administer oaths and take affidavits, declarations, and solemn affirmations, with all the powers of a commissioner for taking affidavits.",
        conditions=[
            "authorized by the Minister for the purpose",
            "acting in the course of their employment",
        ],
        overrides=[
            edge("subjectTo", "any other Act of Parliament or any Act of the legislature of a province",
                 "subject to any other Act of Parliament or any Act of the legislature of a province",
                 "subordinates Ministerial oath-commissioning authority to other federal or provincial legislation"),
        ],
        quote="Any officer or employee of Her Majesty who is authorized by the Minister for the purpose may, in the course of their employment and subject to any other Act of Parliament or any Act of the legislature of a province, administer oaths and take and receive affidavits, declarations and solemn affirmations and every person so authorized has, with respect to any such oath, affidavit, declaration or affirmation, all the powers of a commissioner for taking affidavits.",
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-38-2", "38(2)", "38", "power", "the Minister",
        "For administering this Act or the regulations, the Minister may accept any oath, affidavit, declaration, or solemn affirmation administered or taken by an officer or employee of a federal department/body in Schedule I, IV, or V to the Financial Administration Act or of a provincial government department who has all the powers of a commissioner for taking affidavits.",
        quote="The Minister may accept, for the purposes of the administration of this Act or the regulations, any oath administered or affidavit, declaration or solemn affirmation given by any officer or employee of any department in, or other portion of, the federal public administration specified in Schedule I, IV or V to the Financial Administration Act or of any department of the government of a province who has all the powers of a commissioner for taking affidavits.",
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-39-1", "39(1)", "39", "power", "the Minister",
        "Where a province provides benefits similar or supplemental to OAS benefits for a pensioner or their spouse/common-law partner within that province, the Minister may, with Governor in Council approval, enter into an agreement with the provincial government whereby the provincial benefit may be included with the OAS benefit and paid on behalf of the provincial government in such manner as the agreement may provide.",
        conditions=[
            "province provides benefits similar to or as a supplement to OAS benefits for a pensioner or their spouse or common-law partner within that province",
            "approved by the Governor in Council",
        ],
        quote="Where a province provides benefits similar to or as a supplement to benefits payable under this Act for a pensioner or a pensioner’s spouse or common-law partner within that province, the Minister may, with the approval of the Governor in Council, enter into an agreement with the government of that province whereby the provincial benefit that is payable to a pensioner or a pensioner’s spouse or common-law partner may be included with the amount of the benefit under this Act and paid on behalf of the government of that province in such manner as the agreement may provide.",
        def_links=["OGR-2-BENEFIT", "OGR-2-PENSIONER", "OGR-2-COMMON-LAW-PARTNER", "OGR-2-MINISTER"],
    ),
    rule(
        "OGR-39-1.1", "39(1.1)", "39", "power", "the Minister and the provincial government",
        "A section 39(1) agreement may provide for the Minister to administer the provincial benefits on behalf of the provincial government in accordance with the agreement's terms and conditions.",
        quote="The agreement may provide for the Minister to administer the provincial benefits on behalf of the government of that province in accordance with the terms and conditions set out in the agreement.",
        def_links=["OGR-2-MINISTER", "OGR-33-1-ADMIN"],
    ),
    rule(
        "OGR-39-2", "39(2)", "39", "duty", "the Minister (mandatory term of any s. 39 agreement) and the contracting provincial government",
        "It shall be a term of a section 39 agreement that the provincial government reimburse the Minister for expenses incurred under the agreement.",
        quote="It shall be a term of the agreement that the government of the province that is a party to the agreement shall reimburse the Minister for the expenses incurred by the Minister under that agreement.",
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-40-1", "40(1)", "40", "power", "the Minister",
        "Where a foreign country's law provides old age, survivors', disability, or other benefits, the Minister may on behalf of the Government of Canada, on Governor in Council-approved terms, enter into a reciprocal social security agreement covering (a) information exchange, (b)-(c) administration/extension/adjustment of benefits for residents/workers in either country, (d) totalization of residence and contribution periods, and (e) prorated benefit payments.",
        conditions=[
            "a country other than Canada provides by law for old age or other benefits including survivors' or disability benefits",
            "terms and conditions are approved by the Governor in Council",
        ],
        overrides=[
            edge("forGreaterCertainty", "generality of reciprocal agreement scope under s. 40(1)",
                 "without restricting the generality of the foregoing",
                 "preserves general scope of reciprocal arrangements alongside paragraphs (a) to (e)"),
        ],
        quote="Where, under any law of a country other than Canada, provision is made for the payment of old age or other benefits including survivors’ or disability benefits, the Minister may, on behalf of the Government of Canada, on such terms and conditions as may be approved by the Governor in Council, enter into an agreement with the government of that country for the making of reciprocal arrangements relating to the administration or operation of that law and of this Act,",
        def_links=["OGR-2-BENEFIT", "OGR-2-MINISTER"],
    ),
    rule(
        "OGR-40-2", "40(2)", "40", "power", "the Governor in Council",
        "To give effect to a subsection 40(1) agreement, the Governor in Council may make regulations adapting and applying this Act to affected cases, including financial adjustments credited or charged to the Consolidated Revenue Fund.",
        quote="For the purpose of giving effect to any agreement entered into under subsection (1), the Governor in Council may make such regulations respecting the manner in which this Act shall apply to any case or class of cases affected by the agreement, and for adapting this Act thereto, as appear to the Governor in Council to be necessary for that purpose, and any regulations so made may provide therein for the making of any financial adjustments required under the agreement and for the crediting or charging of the amount of any such adjustments to the Consolidated Revenue Fund.",
    ),
    rule(
        "OGR-41-1", "41(1)", "41", "power", "the Governor in Council",
        "The Governor in Council may by order declare any section 40 agreement to be in force, and when the order comes into force the agreement has the force of law in Canada while it remains in force.",
        quote="The Governor in Council may, by order, declare any agreement entered into under section 40 to be in force and, when any such order comes into force, the agreement to which it relates has the force of law in Canada during such period as by the terms of the agreement it remains in force.",
    ),
    rule(
        "OGR-41-2", "41(2)", "41", "duty", "the Governor in Council",
        "Notice of the day a section 40 agreement comes into force and ceases to be in force shall be given by proclamation of the Governor in Council published with the agreement's text in the Canada Gazette.",
        quote="Notice of the day an agreement entered into under section 40 comes into force and of the day it ceases to be in force shall be given by proclamation of the Governor in Council published, with the text of the agreement, in the Canada Gazette .",
    ),
    rule(
        "OGR-42-1", "42(1)", "42", "duty", "the Government of Canada",
        "An order under section 41 shall be laid before each House of Parliament within the first 15 sitting days of that House after the order is made.",
        quote="An order under section 41 shall be laid before each House of Parliament within the first 15 days on which that House is sitting after the order is made.",
        amounts=[("tabling_sitting_days", 15, 1)],
    ),
    rule(
        "OGR-42-2", "42(2)", "42", "definition", "the Act",
        "A tabled section 41 order comes into force on the 30th sitting day after tabling unless before the 20th sitting day a revocation motion signed by at least 50 MPs (Commons) or 20 Senators (Senate) is filed with the appropriate Speaker.",
        conditions=[
            "order has been laid before Parliament under s. 42(1)",
            "no qualifying revocation motion is filed before the 20th sitting day",
        ],
        overrides=[
            edge("exception", "filing of a qualifying revocation motion before the 20th sitting day",
                 "unless before the twentieth sitting day after the order has been laid before Parliament a motion for the consideration of either House, to the effect that the order be revoked, signed by not less than fifty members of the House of Commons in the case of a motion for the consideration of that House and by not less than twenty members of the Senate in the case of a motion for the consideration of the Senate, is filed with the Speaker of the appropriate House.",
                 "suspends automatic coming into force on the 30th sitting day and triggers the ss. 42(3)-(8) revocation procedure"),
        ],
        quote="An order referred to in subsection (1) shall come into force on the thirtieth sitting day after it has been laid before Parliament pursuant to that subsection unless before the twentieth sitting day after the order has been laid before Parliament a motion for the consideration of either House, to the effect that the order be revoked, signed by not less than fifty members of the House of Commons in the case of a motion for the consideration of that House and by not less than twenty members of the Senate in the case of a motion for the consideration of the Senate, is filed with the Speaker of the appropriate House.",
        amounts=[
            ("coming_into_force_sitting_days", 30, 1),
            ("revocation_motion_deadline_sitting_days", 20, 1),
            ("commons_motion_min_members", 50, 1),
            ("senate_motion_min_members", 20, 1),
        ],
        def_links=["OGR-42-9"],
    ),
    rule(
        "OGR-42-3", "42(3)", "42", "duty", "the House of Commons or the Senate",
        "Where a revocation motion is filed under subsection 42(2), that House shall take up and consider it in accordance with the rules of that House not later than its 6th sitting day after filing, unless a motion to the like effect was earlier taken up and considered in the other House.",
        conditions=[
            "a motion for consideration is filed under s. 42(2)",
            "considered in accordance with the rules of that House",
            "no motion to the like effect has earlier been taken up and considered in the other House",
        ],
        overrides=[
            edge("exception", "prior consideration of a like motion in the other House",
                 "unless a motion to the like effect has earlier been taken up and considered in the other House",
                 "avoids duplicative consideration if the other House already took up a like motion"),
        ],
        quote="Where a motion for the consideration of the House of Commons or Senate is filed as provided in subsection (2) with respect to a particular order referred to in subsection (1), that House shall, not later than the sixth sitting day of that House following the filing of the motion, in accordance with the rules of that House, unless a motion to the like effect has earlier been taken up and considered in the other House, take up and consider the motion.",
        amounts=[("consideration_deadline_sitting_days", 6, 1)],
    ),
    rule(
        "OGR-42-4", "42(4)", "42", "duty", "the House of Commons or the Senate and its Speaker",
        "A motion taken up under subsection 42(3) shall be debated without interruption for not more than 5 hours, and on the conclusion of the debate or at the expiration of the fifth hour, the Speaker shall forthwith put every question necessary to dispose of it without further debate or amendment.",
        conditions=[
            "a motion has been taken up and considered in accordance with s. 42(3)",
            "for putting the question: on the conclusion of the debate or at the expiration of the fifth hour",
        ],
        quote="A motion taken up and considered in accordance with subsection (3) shall be debated without interruption for not more than five hours and, on the conclusion of the debate or at the expiration of the fifth such hour, the Speaker of the House of Commons or the Senate, as the case may be, shall forthwith put, without further debate or amendment, every question necessary for the disposal of the motion.",
        amounts=[("max_debate_hours", 5, 1)],
    ),
    rule(
        "OGR-42-5", "42(5)", "42", "duty", "the House adopting the revocation motion",
        "If a revocation motion under subsection 42(3) is adopted (with or without amendments), that House shall send a message to the other House requesting concurrence.",
        conditions=[
            "motion taken up under s. 42(3) is adopted, with or without amendments",
        ],
        quote="If a motion taken up and considered in accordance with subsection (3) is adopted, with or without amendments, a message shall be sent from the House adopting the motion informing the other House that the motion has been so adopted and requesting that the motion be concurred in by that other House.",
    ),
    rule(
        "OGR-42-6", "42(6)", "42", "duty", "the House receiving a concurrence request and its Speaker",
        "Within its first 15 sitting days after receiving a subsection 42(5) concurrence request, the receiving House shall, in accordance with its rules, take up and consider the motion and debate all questions in connection therewith without interruption for not more than 5 hours; on the conclusion of the debate or at the expiration of the fifth hour, its Speaker shall forthwith put every question necessary to determine concurrence without further debate or amendment.",
        conditions=[
            "a request for concurrence has been received under s. 42(5)",
        ],
        quote="Within the first fifteen days next after receipt by it of a request pursuant to subsection (5) that the House receiving the request is sitting, that House shall, in accordance with the rules thereof, take up and consider the motion that is the subject of the request and all questions in connection therewith shall be debated without interruption for not more than five hours and, on the conclusion of the debate or at the expiration of the fifth such hour, the Speaker of the House of Commons or the Senate, as the case may be, shall forthwith put, without further debate or amendment, every question necessary to determine whether or not the motion in question is concurred in.",
        amounts=[("concurrence_sitting_days", 15, 1), ("max_debate_hours", 5, 1)],
    ),
    rule(
        "OGR-42-7", "42(7)", "42", "definition", "the Act",
        "Where a revocation motion is adopted by the introducing House and concurred in by the other House, the section 41 order stands revoked, without prejudice to making a further order to implement a subsequent agreement with that country.",
        conditions=[
            "revocation motion is adopted by the introducing House and concurred in by the other House",
        ],
        overrides=[
            edge("exception", "41(1)",
                 "without prejudice to the making of a further order of a like nature to implement a subsequent agreement between the Government of Canada and the government of the country that was a party to the agreement to which the order related",
                 "saving: preserves s. 41(1) order-making power for a subsequent agreement with the same country"),
        ],
        quote="Where a motion taken up and considered in accordance with this section is adopted by the House in which it was introduced and is concurred in by the other House, the particular order to which the motion relates shall stand revoked but without prejudice to the making of a further order of a like nature to implement a subsequent agreement between the Government of Canada and the government of the country that was a party to the agreement to which the order related.",
    ),
    rule(
        "OGR-42-8", "42(8)", "42", "definition", "the Act",
        "Where a revocation motion is not adopted by the introducing House, or is adopted there but not concurred in by the other House, the section 41 order comes into force immediately upon that failure.",
        conditions=[
            "revocation motion is not adopted by the introducing House, OR is adopted there but not concurred in by the other House",
        ],
        quote="Where a motion taken up and considered in accordance with this section is not adopted by the House in which it was introduced or is adopted, with or without amendments, by that House but is not concurred in by the other House, the particular order to which the motion relates comes into force immediately on the failure to adopt the motion or concur therein, as the case may be.",
    ),
    rule(
        "OGR-42-9", "42(9)", "42", "definition", "the Act",
        "For the purposes of subsection 42(2), a day on which either House of Parliament sits is deemed to be a sitting day.",
        overrides=[
            edge("deeming", "what counts as a sitting day under subsection 42(2)",
                 "a day on which either House of Parliament sits shall be deemed to be a sitting day",
                 "counts days when either Commons or Senate sits toward the 20-day and 30-day clocks"),
        ],
        quote="For the purposes of subsection (2), a day on which either House of Parliament sits shall be deemed to be a sitting day.",
    ),
    rule(
        "OGR-43", "43", "43", "applicationGate", "the Act",
        "When each House of Parliament enacts rules for negative-resolution review under section 39 of the Interpretation Act (outside this block), section 42 is thereupon repealed and subsequent section 41 orders become subject to negative resolution of Parliament under section 39 of the Interpretation Act.",
        conditions=[
            "each House of Parliament enacts rules whereby regulations subject to negative resolution within s. 39 of the Interpretation Act may be subject to a resolution of both Houses",
        ],
        overrides=[
            edge("exception", "42(1)", "section 42 of this Act is thereupon repealed",
                 "conditionally repeals all of s. 42 (ss. 42(1)-(9)) once both Houses enact Interpretation Act s. 39 negative-resolution rules"),
            edge("exception", "42(2)", "section 42 of this Act is thereupon repealed", ""),
            edge("exception", "42(3)", "section 42 of this Act is thereupon repealed", ""),
            edge("exception", "42(4)", "section 42 of this Act is thereupon repealed", ""),
            edge("exception", "42(5)", "section 42 of this Act is thereupon repealed", ""),
            edge("exception", "42(6)", "section 42 of this Act is thereupon repealed", ""),
            edge("exception", "42(7)", "section 42 of this Act is thereupon repealed", ""),
            edge("exception", "42(8)", "section 42 of this Act is thereupon repealed", ""),
            edge("exception", "42(9)", "section 42 of this Act is thereupon repealed", ""),
            edge("subjectTo", "section 39 of the Interpretation Act",
                 "subject to negative resolution of Parliament within the meaning of section 39 of the Interpretation Act",
                 "places subsequent s. 41 orders under Interpretation Act s. 39 negative-resolution review"),
        ],
        quote="When each House of Parliament enacts rules whereby any regulation made subject to negative resolution of Parliament within the meaning of section 39 of the Interpretation Act may be made the subject of a resolution of both Houses of Parliament introduced and passed in accordance with the rules of those Houses, section 42 of this Act is thereupon repealed and an order made thereafter under section 41 is an order made subject to negative resolution of Parliament within the meaning of section 39 of the Interpretation Act .",
    ),

    # =====================================================================
    # Section 44: Offences, limitation, and double-jeopardy bar with s. 44.1
    # (s. 44(1)(c) is repealed)
    # =====================================================================
    rule(
        "OGR-44-1", "44(1)", "44", "penalty", "every person",
        "Every person who (a) knowingly makes a false or misleading statement in an application/statement, makes one false or misleading by non-disclosure, or obtains a benefit payment by false pretences, or (b) as payee negotiates or attempts to negotiate an unentitled cheque, is guilty of an offence punishable on summary conviction. (Paragraph (c) is repealed; summary conviction sentencing lives in the Criminal Code, outside this block.)",
        conditions=[
            "(a) knowingly makes a false or misleading statement in a required/permitted application or statement, OR makes one false/misleading by non-disclosure of facts, OR obtains any benefit payment by false pretences; OR (b) being payee, negotiates or attempts to negotiate a cheque to which they are not entitled",
        ],
        quote="Every person who (a) knowingly makes a false or misleading statement in any application or statement required or permitted by this Act or makes any such application or statement that by reason of any non-disclosure of facts is false or misleading or obtains any benefit payment by false pretences, or (b) being the payee thereof, negotiates or attempts to negotiate any cheque to which that person is not entitled,",
        def_links=["OGR-2-APPLICATION", "OGR-2-BENEFIT", "OGR-2-CHEQUE"],
    ),
    rule(
        "OGR-44-2", "44(2)", "44", "definition", "the Act",
        "No information or complaint for an offence under this Act is open to objection on the ground that it covers more than one matter of complaint or relates to more than one offence.",
        quote="No information or complaint for an offence under this Act is open to objection on the ground that the information or complaint is for more than one matter of complaint or that it relates to more than one offence.",
    ),
    rule(
        "OGR-44-3A", "44(3)", "44", "permission", "the Crown",
        "Proceedings under this Act in respect of an offence may be commenced at any time within 5 years after the Minister becomes aware of the subject-matter of the proceedings.",
        conditions=[
            "commenced within 5 years after the Minister becomes aware of the subject-matter of the proceedings",
        ],
        quote="Any proceedings under this Act in respect of an offence may be commenced at any time within, but not later than, five years after the Minister becomes aware of the subject-matter of the proceedings.",
        amounts=[("prosecution_limitation_years", 5, 1)],
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-44-3B", "44(3)", "44", "prohibition", "the Crown",
        "No proceedings under this Act in respect of an offence may be commenced later than 5 years after the Minister becomes aware of the subject-matter of the proceedings.",
        conditions=[
            "more than 5 years have elapsed after the Minister becomes aware of the subject-matter of the proceedings",
        ],
        quote="Any proceedings under this Act in respect of an offence may be commenced at any time within, but not later than, five years after the Minister becomes aware of the subject-matter of the proceedings.",
        amounts=[("prosecution_limitation_years", 5, 1)],
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-44-4", "44(4)", "44", "prohibition", "the Crown",
        "No proceeding shall be commenced under section 44 or the Criminal Code for an act or omission if a penalty for that act or omission has been imposed under section 44.1.",
        conditions=[
            "a penalty for that act or omission has been imposed under s. 44.1",
        ],
        overrides=[
            edge("exception", "44(1)", "No proceeding shall be commenced under this section or the Criminal Code for an act or omission if a penalty for that act or omission has been imposed under section 44.1.",
                 "mutual-exclusivity bar: prevents criminal prosecution once an administrative penalty is imposed under s. 44.1"),
            edge("exception", "proceedings under the Criminal Code", "No proceeding shall be commenced under this section or the Criminal Code for an act or omission if a penalty for that act or omission has been imposed under section 44.1.", ""),
        ],
        quote="No proceeding shall be commenced under this section or the Criminal Code for an act or omission if a penalty for that act or omission has been imposed under section 44.1.",
    ),

    # =====================================================================
    # Section 44.1: Administrative monetary penalties
    # =====================================================================
    rule(
        "OGR-44.1-1", "44.1(1)", "44.1", "power", "the Minister",
        "The Minister may impose an administrative penalty on a person for each of the following acts or omissions if facts establish in the Minister's opinion that the person: (a) made a statement or declaration in an application or otherwise that they knew was false or misleading; (a.1) knowingly failed to correct any inaccuracies in information provided by the Minister as required by ss. 5(6), 11(3.3), 15(2.4), 19(4.05), or 21(4.3); (b) made a statement or declaration in an application or otherwise that they knew was false or misleading because of the non-disclosure of facts; (c) knowingly failed to declare to the Minister all or some of the person's income; (d) received or obtained by cheque or otherwise an unentitled or excess benefit payment knowing so and did not return the cheque, payment, or excess amount without delay; or (e) participated in, assented to, or acquiesced in any act or omission in (a)-(d). (Penalty ceiling of $10,000 is set by s. 44.1(2).)",
        conditions=[
            "Minister becomes aware of facts that in the Minister's opinion establish one of paragraphs (a), (a.1), (b), (c), (d), or (e)",
        ],
        quote="The Minister may impose on a person a penalty for each of the following acts or omissions if the Minister becomes aware of facts that in the Minister’s opinion establish that the person has",
        def_links=["OGR-2-MINISTER", "OGR-2-APPLICATION", "OGR-2-INCOME", "OGR-2-CHEQUE", "OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-44.1-1.1", "44.1(1.1)", "44.1", "definition", "the Act",
        "The purpose of a section 44.1 penalty is to promote compliance with this Act and not to punish.",
        quote="The purpose of the penalty is to promote compliance with this Act and not to punish.",
    ),
    rule(
        "OGR-44.1-2", "44.1(2)", "44.1", "penalty", "a person subject to a section 44.1 penalty (amount set by the Minister)",
        "The Minister may set the amount of a section 44.1 penalty for each act or omission at not more than $10,000.",
        conditions=[
            "not more than $10,000 for each act or omission",
        ],
        quote="The Minister may set the amount of the penalty for each act or omission at not more than $10,000.",
        amounts=[("max_penalty_dollars", 10000, 1)],
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-44.1-3", "44.1(3)", "44.1", "prohibition", "the Minister",
        "A penalty shall not be imposed under subsection 44.1(1) if (a) a prosecution for the act or omission has been initiated against the person, or (b) 5 years have passed since the day the Minister became aware of the act or omission.",
        conditions=[
            "(a) a prosecution for the act or omission has been initiated against the person, OR (b) 5 years have passed since the day the Minister became aware of the act or omission",
        ],
        overrides=[
            edge("exception", "44.1(1)", "A penalty shall not be imposed on a person under subsection (1) if (a) a prosecution for the act or omission has been initiated against the person; or (b) five years have passed since the day on which the Minister became aware of the act or omission.",
                 "bars administrative penalty upon prosecution or after 5-year limitation"),
        ],
        quote="A penalty shall not be imposed on a person under subsection (1) if (a) a prosecution for the act or omission has been initiated against the person; or (b) five years have passed since the day on which the Minister became aware of the act or omission.",
        amounts=[("penalty_limitation_years", 5, 1)],
        def_links=["OGR-2-MINISTER"],
    ),
    rule(
        "OGR-44.1-4", "44.1(4)", "44.1", "power", "the Minister",
        "The Minister may rescind or reduce a subsection 44.1(1) penalty (a) on presentation of new facts, (b) if imposed without knowledge of or by mistake as to a material fact, (c) if uncollectible within the reasonably foreseeable future, or (d) if payment would cause undue hardship.",
        conditions=[
            "(a) presentation of new facts, OR (b) imposed without knowledge of or on a mistake as to a material fact, OR (c) cannot be collected within reasonably foreseeable future, OR (d) payment would cause undue hardship to the debtor",
        ],
        quote="The Minister may rescind the imposition of a penalty under subsection (1), or reduce the penalty, (a) on the presentation of new facts; (b) on being satisfied that the penalty was imposed without knowledge of, or on the basis of a mistake as to, some material fact; (c) on being satisfied that the penalty cannot be collected within the reasonably foreseeable future; or (d) on being satisfied that payment of the penalty would cause undue hardship to the debtor.",
        def_links=["OGR-2-MINISTER"],
    ),

    # =====================================================================
    # Section 44.2: Inspection powers, dwelling-house warrants, third-party
    # demands, judicial authorization/review, certified copies & obstruction
    # =====================================================================
    rule(
        "OGR-44.2-1-DOC", "44.2(1)", "44.2", "definition", "the Act",
        "In section 44.2, “document” includes moneys, securities, books, records, letters, accounts, statements, correspondence, memoranda, film, microform, videotape, photographs, machine-readable records, other documentary material regardless of form, and any copy or printout of them.",
        quote="document includes moneys, securities, books, records, letters, accounts, statements (financial or otherwise), correspondence, memoranda, film, microform, videotape, photographs, machine-readable records and other documentary material, regardless of form or characteristics, and any copy or printout of any of them.",
    ),
    rule(
        "OGR-44.2-1-DWELLING", "44.2(1)", "44.2", "definition", "the Act",
        "In section 44.2, “dwelling-house” means the whole or part of a building or structure kept or occupied as a permanent or temporary residence, including (a) a building in its yard connected by a doorway or covered enclosed passageway, and (b) a mobile unit designed and used as a permanent or temporary residence.",
        quote="dwelling-house means the whole or a part of a building or structure that is kept or occupied as a permanent or temporary residence and includes (a) a building within the yard of a dwelling-house that is connected to it by a doorway or by a covered and enclosed passageway; and (b) a unit that is designed to be mobile and to be used as a permanent or temporary residence and that is being used as such a residence.",
    ),
    rule(
        "OGR-44.2-1-JUDGE", "44.2(1)", "44.2", "definition", "the Act",
        "In section 44.2, “judge” means a judge of a superior court having jurisdiction in the province where the matter arises or a judge of the Federal Court.",
        quote="judge means a judge of a superior court having jurisdiction in the province where the matter arises or a judge of the Federal Court.",
    ),
    rule(
        "OGR-44.2-2", "44.2(2)", "44.2", "power", "the Minister",
        "At any reasonable time for administering or enforcing this Act, the Minister may examine any document relating to benefit entitlement or amount, and for that purpose may (a) subject to subsection 44.2(3), enter premises where the Minister believes such a document is or should be kept, and (b) require the owner, occupant, or person in charge to give reasonable assistance, answer proper questions, and attend at the premises.",
        conditions=[
            "at any reasonable time",
            "for a purpose relating to the administration or enforcement of this Act",
        ],
        overrides=[
            edge("subjectTo", "44.2(3)", "subject to subsection (3)",
                 "subordinates premises entry to the dwelling-house consent/warrant gate in s. 44.2(3)"),
        ],
        quote="The Minister may, at any reasonable time, for any purpose relating to the administration or enforcement of this Act, examine any document that relates or may relate to the entitlement of a person to a benefit or the amount of a benefit and, for that purpose, the Minister may (a) subject to subsection (3), enter any premises or place where the Minister believes a document relating to the entitlement of a person to a benefit or the amount of that benefit is or should be kept;",
        def_links=["OGR-2-MINISTER", "OGR-44.2-1-DOC", "OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-44.2-3", "44.2(3)", "44.2", "prohibition", "the Minister",
        "If premises referred to in subsection 44.2(2) are a dwelling-house, the Minister may not enter without the occupant's consent except under a warrant issued under subsection 44.2(4).",
        conditions=[
            "the premises or place is a dwelling-house",
            "no consent of the occupant has been given",
        ],
        overrides=[
            edge("exception", "44.2(4)", "except under the authority of a warrant issued under subsection (4)",
                 "permits non-consensual dwelling-house entry only under a judicial warrant under s. 44.2(4)"),
        ],
        quote="If the premises or place referred to in subsection (2) is a dwelling-house, the Minister may not enter that dwelling-house without the consent of the occupant except under the authority of a warrant issued under subsection (4).",
        def_links=["OGR-44.2-1-DWELLING", "OGR-2-MINISTER"],
    ),
    rule(
        "OGR-44.2-4", "44.2(4)", "44.2", "power", "a judge",
        "On ex parte application by the Minister, a judge may issue a warrant (with conditions) authorizing entry into a dwelling-house if satisfied by information on oath that (a) reasonable grounds exist that it is a s. 44.2(2) place, (b) entry is necessary for administering or enforcing this Act, and (c) entry has been or will reasonably be refused.",
        conditions=[
            "ex parte application by the Minister supported by information on oath",
            "(a) reasonable grounds to believe the dwelling-house is a s. 44.2(2) premises/place",
            "(b) entry is necessary for administering or enforcing this Act",
            "(c) entry has been refused or reasonable grounds exist to believe it will be refused",
        ],
        quote="On ex parte application by the Minister, a judge may issue a warrant authorizing the Minister to enter a dwelling-house subject to the conditions that may be specified in the warrant, if the judge is satisfied by information on oath that (a) there are reasonable grounds to believe that the dwelling-house is a premises or place referred to in subsection (2); (b) entry into the dwelling-house is necessary for a purpose relating to the administration or enforcement of this Act; and (c) entry into the dwelling-house has been refused or that there are reasonable grounds to believe that entry will be refused.",
        def_links=["OGR-2-MINISTER", "OGR-44.2-1-JUDGE", "OGR-44.2-1-DWELLING"],
    ),
    rule(
        "OGR-44.2-5", "44.2(5)", "44.2", "power", "a judge",
        "If not satisfied that dwelling-house entry is necessary but satisfied that access to a document kept there has been or may be refused, the judge may (a) order the occupant to provide the Minister reasonable access to the document, and (b) make any other appropriate order to carry out this Act's purposes.",
        conditions=[
            "judge is not satisfied entry into the dwelling-house is necessary for administering or enforcing this Act",
            "judge is satisfied that access to a document that is or should be kept there has been or may be expected to be refused",
        ],
        quote="If the judge is not satisfied that entry into that dwelling-house is necessary for a purpose relating to the administration or enforcement of this Act but is satisfied that access to a document that is or should be kept in the dwelling-house has been or may be expected to be refused, the judge may (a) order the occupant of the dwelling-house to provide the Minister with reasonable access to the document; and (b) make any other order that is appropriate in the circumstances to carry out the purposes of this Act.",
        def_links=["OGR-44.2-1-JUDGE", "OGR-44.2-1-DWELLING", "OGR-44.2-1-DOC", "OGR-2-MINISTER"],
    ),
    rule(
        "OGR-44.2-6", "44.2(6)", "44.2", "power", "the Minister",
        "Despite any other provision of this Act, subject to subsection 44.2(7), the Minister may by notice served personally or by confirmed delivery service require any person to provide information or documents within a stipulated reasonable time for administering or enforcing this Act.",
        conditions=[
            "for a purpose relating to the administration or enforcement of this Act",
            "notice served personally or by confirmed delivery service stipulating a reasonable time",
        ],
        overrides=[
            edge("notwithstanding", "any other provision of this Act", "Despite any other provision of this Act",
                 "authorizes production demands notwithstanding other Act provisions"),
            edge("subjectTo", "44.2(7)", "subject to subsection (7)",
                 "subordinates unnamed-person third-party demands to judicial authorization under s. 44.2(7)-(8)"),
        ],
        quote="Despite any other provision of this Act, the Minister may, subject to subsection (7), for any purpose relating to the administration or enforcement of this Act, by notice served personally or by confirmed delivery service, require that any person provide, within the reasonable time that is stipulated in the notice, any information or additional information or any document.",
        def_links=["OGR-2-MINISTER", "OGR-44.2-1-DOC"],
    ),
    rule(
        "OGR-44.2-7-THIRD-PARTY", "44.2(7)", "44.2", "definition", "the Act",
        "In section 44.2, “third party” refers to a person on whom the Minister imposes a requirement under subsection 44.2(6) to provide information or a document relating to one or more unnamed persons (inline definition in s. 44.2(7)).",
        quote="a person, in this section referred to as a “third party”, a requirement under subsection (6) to provide information or a document relating to one or more unnamed persons",
        def_links=["OGR-44.2-1-DOC"],
    ),
    rule(
        "OGR-44.2-7", "44.2(7)", "44.2", "prohibition", "the Minister",
        "The Minister shall not impose on a person (defined inline in s. 44.2(7) as a “third party”) a subsection 44.2(6) requirement relating to one or more unnamed persons unless the Minister first obtains judicial authorization under subsection 44.2(8).",
        conditions=[
            "requirement under s. 44.2(6) is imposed on a third party and relates to one or more unnamed persons",
        ],
        overrides=[
            edge("exception", "44.2(8)", "unless the Minister first obtains the authorization of a judge under subsection (8)",
                 "lifts the unnamed-person third-party demand bar once judicial authorization is granted under s. 44.2(8)"),
        ],
        quote="The Minister shall not impose on a person, in this section referred to as a “third party”, a requirement under subsection (6) to provide information or a document relating to one or more unnamed persons unless the Minister first obtains the authorization of a judge under subsection (8).",
        def_links=["OGR-2-MINISTER", "OGR-44.2-1-DOC", "OGR-44.2-1-JUDGE", "OGR-44.2-7-THIRD-PARTY"],
    ),
    rule(
        "OGR-44.2-8-GROUP", "44.2(8)", "44.2", "definition", "the Act",
        "In section 44.2, “group” refers to one or more unnamed persons to whom a third-party requirement under subsection 44.2(6) relates (inline definition in s. 44.2(8)).",
        quote="one or more unnamed persons, in this section referred to as the “group”",
    ),
    rule(
        "OGR-44.2-8", "44.2(8)", "44.2", "power", "a judge",
        "On ex parte application by the Minister, a judge may (subject to appropriate conditions) authorize a subsection 44.2(6) third-party requirement relating to unnamed persons (defined inline as the “group”) if satisfied on oath that (a) the person or group is ascertainable and (b) the requirement is made to verify compliance with a duty or obligation under this Act.",
        conditions=[
            "ex parte application by the Minister supported by information on oath",
            "(a) the person or group is ascertainable",
            "(b) the requirement is made to verify compliance by the person or persons in the group with a duty or obligation under this Act",
        ],
        quote="On ex parte application by the Minister, a judge may, subject to the conditions that the judge considers appropriate, authorize the Minister to impose on a third party a requirement under subsection (6) relating to one or more unnamed persons, in this section referred to as the “group”, where the judge is satisfied by information on oath that (a) the person or group is ascertainable; and (b) the requirement is made to verify compliance by the person or persons in the group with a duty or obligation under this Act.",
        def_links=["OGR-2-MINISTER", "OGR-44.2-1-JUDGE", "OGR-44.2-7-THIRD-PARTY", "OGR-44.2-8-GROUP"],
    ),
    rule(
        "OGR-44.2-9", "44.2(9)", "44.2", "duty", "the Minister (implicit from s. 44.2(6))",
        "If an authorization is granted under subsection 44.2(8), it shall be served together with the subsection 44.2(6) notice.",
        conditions=[
            "an authorization is granted under s. 44.2(8)",
        ],
        quote="If an authorization is granted under subsection (8), the authorization shall be served together with the notice referred to in subsection (6).",
    ),
    rule(
        "OGR-44.2-10", "44.2(10)", "44.2", "permission", "a third party served with a subsection 44.2(6) notice under a subsection 44.2(8) authorization",
        "Within 15 days after service of the notice, a third party may apply to the authorizing judge (or, if unable to act, another judge of the same court) for review of the subsection 44.2(8) authorization.",
        conditions=[
            "authorization was granted under s. 44.2(8) and notice served under s. 44.2(6)",
            "application made not later than 15 days after service of the notice",
        ],
        quote="If an authorization is granted under subsection (8), a third party on whom a notice is served under subsection (6) may, not later than 15 days after the service of the notice, apply to the judge who granted the authorization or, if that judge is unable to act, to another judge of the same court, for a review of the authorization.",
        amounts=[("third_party_review_days", 15, 1)],
        def_links=["OGR-44.2-1-JUDGE", "OGR-44.2-7-THIRD-PARTY"],
    ),
    rule(
        "OGR-44.2-11", "44.2(11)", "44.2", "power", "a judge",
        "On hearing a subsection 44.2(10) review application, a judge may cancel the authorization if not satisfied that the conditions in paragraphs 44.2(8)(a) to (d) have been met, or confirm or vary it if satisfied they have been met. (Statutory drafting note: s. 44.2(8) in force contains only paragraphs (a) and (b); the reference to '(a) to (d)' is a residual drafting artifact from prior repeal of (c)-(d).)",
        conditions=[
            "hearing a review application under s. 44.2(10)",
        ],
        quote="On hearing an application under subsection (10), a judge may cancel the authorization previously granted if the judge is not then satisfied that the conditions in paragraphs (8)(a) to (d) have been met, and the judge may confirm or vary the authorization if the judge is satisfied that those conditions have been met.",
        def_links=["OGR-44.2-1-JUDGE"],
    ),
    rule(
        "OGR-44.2-12A", "44.2(12)", "44.2", "permission", "a person inspecting, examining, or receiving a document under section 44.2",
        "When a document is inspected, examined, or provided in accordance with section 44.2, the person inspecting, examining, or receiving it may make or cause to be made one or more certified copies of it.",
        conditions=[
            "a document is inspected, examined, or provided in accordance with s. 44.2",
        ],
        quote="When a document is inspected, examined or provided in accordance with this section, the person by whom it is inspected or examined or to whom it is provided may make, or cause to be made, one or more certified copies of it",
        def_links=["OGR-44.2-1-DOC"],
    ),
    rule(
        "OGR-44.2-12B", "44.2(12)", "44.2", "definition", "the Act",
        "Any certified copy made under subsection 44.2(12) is evidence of the nature and content of the original document and has the same probative force as the original document would have if it were proven in the ordinary way.",
        conditions=[
            "the copy is a certified copy made under s. 44.2(12)",
        ],
        quote="any such copy is evidence of the nature and content of the original document and has the same probative force as the original document would have if it were proven in the ordinary way.",
        def_links=["OGR-44.2-1-DOC"],
    ),
    rule(
        "OGR-44.2-13", "44.2(13)", "44.2", "prohibition", "any person",
        "No person shall interfere with any person doing anything authorized under section 44.2, or prevent or attempt to prevent them from doing so.",
        quote="No person shall interfere with any person doing anything that the person is authorized under this section to do or prevent or attempt to prevent any person from doing any such thing.",
    ),

    # =====================================================================
    # Sections 45 to 47: Consolidated Revenue Fund, Administration, Annual Report
    # (s. 46.1 is repealed)
    # =====================================================================
    rule(
        "OGR-45", "45", "45", "duty", "the Crown",
        "All benefits payable under this Act shall be paid out of the Consolidated Revenue Fund.",
        quote="All benefits payable under this Act shall be paid out of the Consolidated Revenue Fund.",
        def_links=["OGR-2-BENEFIT"],
    ),
    rule(
        "OGR-46", "46", "46", "duty", "the Minister of Employment and Social Development",
        "This Act shall be administered by the Minister of Employment and Social Development. (Note: s. 46.1 is repealed.)",
        quote="This Act shall be administered by the Minister of Employment and Social Development.",
    ),
    rule(
        "OGR-47", "47", "47", "duty", "the Minister",
        "The Minister shall submit to Parliament annually, as soon as possible after the termination of each fiscal year if Parliament is then in session (or, if not, as soon as possible after the commencement of the next session of Parliament), a report covering the administration of this Act and including an account of receipts and disbursements during the previous fiscal year.",
        conditions=[
            "as soon as possible after the termination of each fiscal year if Parliament is then in session, OR if not in session, as soon as possible after the commencement of the next session of Parliament",
        ],
        quote="The Minister shall submit to Parliament annually, as soon as possible after the termination of each fiscal year, if Parliament is then in session or, if not, as soon as possible after the commencement of the next session of Parliament, a report covering the administration of this Act and including an account of receipts and disbursements during the previous fiscal year.",
        def_links=["OGR-2-MINISTER"],
    ),
]

# Load-bearing combination edges proved over the encoding by `edgeExists`.
COMBOS = [
    ("OGR-26.1A", "the date a waived benefit application is made", "deeming"),
    ("OGR-28.1-4", "28.1(1)", "subjectTo"),
    ("OGR-28.1-4", "28.1(2)", "subjectTo"),
    ("OGR-29-1", "anything in this Act", "notwithstanding"),
    ("OGR-30-1", "19(6)(b)", "notwithstanding"),
    ("OGR-33.1", "any other Act or law", "notwithstanding"),
    ("OGR-36-2", "36(1)", "notwithstanding"),
    ("OGR-36-2", "36(1.1)", "notwithstanding"),
    ("OGR-36-3", "36(1)", "notwithstanding"),
    ("OGR-36-3", "36(1.1)", "notwithstanding"),
    ("OGR-37-4", "37(1)", "notwithstanding"),
    ("OGR-37-4", "37(2)", "notwithstanding"),
    ("OGR-37-5", "section 155.1 of the Financial Administration Act", "exception"),
    ("OGR-42-2", "filing of a qualifying revocation motion before the 20th sitting day", "exception"),
    ("OGR-42-7", "41(1)", "exception"),
    ("OGR-43", "42(1)", "exception"),
    ("OGR-43", "section 39 of the Interpretation Act", "subjectTo"),
    ("OGR-44-4", "44(1)", "exception"),
    ("OGR-44.1-3", "44.1(1)", "exception"),
    ("OGR-44.2-2", "44.2(3)", "subjectTo"),
    ("OGR-44.2-3", "44.2(4)", "exception"),
    ("OGR-44.2-6", "44.2(7)", "subjectTo"),
    ("OGR-44.2-7", "44.2(8)", "exception"),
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


def render(rules, labels, definition_ids, combos, path):
    lines = [
        f"-- Generated by tools/rules_{BLOCK}.py from its encoded rule data. Do not edit by hand.",
        "-- Old Age Security Act (O-9): rules block oas-general-recovery, Part IV (ss. 26.1 to 47)",
        "-- administration, appeals, and repayment, closed over the live s. 2 definitions they use.",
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
    lines += ["", f"end {NAMESPACE}", ""]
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
        if r["formula"] is not None:
            failures.append(f"{r['id']}: no formula is encoded in this block")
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
