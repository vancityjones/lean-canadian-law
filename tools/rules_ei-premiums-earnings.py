#!/usr/bin/env python3
"""Private draft: Employment Insurance Act (E-5.6) premiums and earnings.

Initial slice for claim #55 only. Uses the project's checked-rule renderer
pattern from rules_ita-ccb.py. No publication or full coverage claim.
"""

import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "src-data", "cache.json")
XML_DIR = os.path.join(ROOT, "src-data", "laws-lois-xml", "eng", "acts")
CHAPTER = "E-5.6"
BLOCK = "ei-premiums-earnings"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "EiPremiumsEarnings.lean")
NAMESPACE = "CaLaw.Rules.EiPremiumsEarnings"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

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


VARS = {"insurableEarnings", "applicablePremiumRate", "requiredEmployeePremiums", "employerPremiumReduction", "requiredRemittance", "itemDeduction", "actualAnnualDeductionsForInsuredPerson", "annualDeductionsForInsuredPersonWithoutExcess", "amountsOwed", "distributedPropertyValue", "estimatedDeductedInsurableEarnings", "deductedEmployeePremiums", "insuredEarningsForRefund", "totalEmploymentAndSelfEmploymentEarnings", "combinedEmployeeAndSelfEmploymentPremiums", "priorEmployerPremium", "laterEmployerPremium", "laterQualifyingEarnings", "baseQualifyingEarnings", "currentRefundYearRate", "daysOfNoncompliance", "daysOfDefaultForSummaryFine"}
DATA = [
    rule('EI-2-IE', '2(1)', '2', 'definition', 'the Act', "Insurable earnings are an insured person's total earnings from insurable employment, determined under Part IV.",
         quote=('insurable earnings means the total amount of the earnings, as determined in accordance with Part IV, that '
          'an insured person has from insurable employment;'),
         def_links=['EI-2-INSURED', 'EI-2-EMPLOYMENT']),
    rule('EI-2-INSURED', '2(1)', '2', 'definition', 'the Act', 'An insured person is a person who is or has been employed in insurable employment.',
         quote='insured person means a person who is or has been employed in insurable employment;',
         def_links=['EI-2-EMPLOYMENT']),
    rule('EI-2-EMPLOYMENT', '2(1)', '2', 'definition', 'the Act', 'Insurable employment means employment falling under section 5; the substantive section 5 criteria are outside this initial slice.',
         quote='insurable employment has the meaning assigned by section 5;'),
    rule('EI-2-EMPLOYER', '2(1)', '2', 'definition', 'the Act', 'Employer includes a former employer and, for remuneration of the project sponsor or co-ordinator identified in paragraph 5(1)(e), that individual. The paragraph 5(1)(e) employment rule is outside this initial slice.',
         quote=('employer includes a person who has been an employer and, in respect of remuneration of an individual '
          'referred to as sponsor or co-ordinator of a project in paragraph 5(1)(e), it includes that individual;')),
    rule('EI-2-WP', '2(1)', '2', 'definition', 'the Act', "Employee's premium means the premium payable under section 67 by a person employed in insurable employment.",
         quote=('employee’s premium means the premium that a person employed in insurable employment is required to pay '
          'under section 67;'),
         def_links=['EI-2-EMPLOYMENT']),
    rule('EI-2-EP', '2(1)', '2', 'definition', 'the Act', "Employer's premium means the premium payable under section 68 by an employer of an insured person.",
         quote=('employer’s premium means the premium that an employer of an insured person is required to pay under '
          'section 68;'),
         def_links=['EI-2-EMPLOYER', 'EI-2-INSURED']),
    rule('EI-2-PRESCRIBED', '2(1)', '2', 'definition', 'the Act', 'Prescribed, in the English version, means prescribed by regulation or determined under a rule prescribed by regulation. Individual prescribed amounts, times and methods are outside this initial slice.',
         quote=('prescribed means prescribed by the regulations or determined in accordance with rules prescribed by the '
          'regulations;')),
    rule('EI-2-YEAR', '2(1)', '2', 'definition', 'the Act', 'A year is a calendar year.',
         quote='year means a calendar year.'),
    rule('EI-67', '67', '67', 'duty', 'a person in insurable employment', 'Pay by deduction under subsection 82(1) a premium equal to insurable earnings multiplied by the applicable premium rate set under section 66 or 66.32. Section 70 governs earnings paid after the year of employment.',
         conditions=['subject to section 70', 'use the rate set by section 66 or 66.32 as applicable'],
         overrides=[{'kind': 'subjectTo', 'target': '70', 'words': 'Subject to section 70', 'note': ''}],
         quote=('a person employed in insurable employment shall pay, by deduction as provided in subsection 82(1), a '
          'premium equal to their insurable earnings multiplied by the premium rate set under section 66 or 66.32, as '
          'the case may be.'),
         formula={'mul': [{'var': 'insurableEarnings'}, {'var': 'applicablePremiumRate'}]},
         def_links=['EI-2-EMPLOYMENT', 'EI-2-IE', 'EI-2-WP']),
    rule('EI-68', '68', '68', 'duty', 'an employer', "Pay 1.4 times the employees' premiums the employer is required to deduct under subsection 82(1), subject to the reductions under section 69 and the timing rule in section 70.",
         conditions=['subject to sections 69 and 70'],
         overrides=[{'kind': 'subjectTo', 'target': '69(1)', 'words': 'Subject to sections 69 and 70', 'note': ''},
          {'kind': 'subjectTo', 'target': '69(2)', 'words': 'Subject to sections 69 and 70', 'note': ''},
          {'kind': 'subjectTo', 'target': '70', 'words': 'Subject to sections 69 and 70', 'note': ''}],
         quote=('an employer shall pay a premium equal to 1.4 times the employees’ premiums that the employer is required '
          'to deduct under subsection 82(1).'),
         formula={'mul': [{'lit': '7/5'}, {'var': 'requiredEmployeePremiums'}]},
         amounts=[('employer_multiplier', 7, 5)],
         def_links=['EI-2-EMPLOYER', 'EI-2-WP', 'EI-2-EP']),
    rule('EI-70', '70', '70', 'definition', 'the Act', 'When insurable earnings are paid after the calendar year in which the employment took place, treat the insurable employment as occurring in the payment year, only for determining insurable earnings and premiums payable.',
         conditions=['earnings are paid after the employment year',
          'only for determining insurable earnings and premiums payable'],
         overrides=[{'kind': 'deeming',
           'target': 'employment occurred in the payment year',
           'words': 'deemed to have occurred in the year in which the insurable earnings are paid',
           'note': ''}],
         quote=('for the purposes of determining insurable earnings and premiums payable, deemed to have occurred in the '
          'year in which the insurable earnings are paid.'),
         def_links=['EI-2-IE', 'EI-2-EMPLOYMENT', 'EI-2-YEAR']),
    rule('EI-82-1A', '82(1)(a)', '82', 'duty', 'an employer paying remuneration for insurable employment', "Deduct the prescribed amount from the remuneration as or on account of the insured person's employee premium under section 67 for the period paid. The prescribed amounts and the rest of section 82 are not fully encoded in this initial slice.",
         conditions=['employer pays remuneration to a person it employs in insurable employment',
          'apply the subsection 82(2) ceiling'],
         quote=('deduct the prescribed amount from the remuneration as or on account of the employee’s premium payable by '
          'that insured person under section 67 for any period for which the remuneration is paid; and'),
         def_links=['EI-2-EMPLOYER', 'EI-2-EMPLOYMENT', 'EI-2-PRESCRIBED', 'EI-2-WP', 'EI-2-INSURED']),
    rule('EI-82-1B', '82(1)(b)', '82', 'duty', 'an employer paying remuneration for insurable employment', 'Remit the deducted amount and the employer premium under section 68 for the period to the Receiver General at the prescribed time and in the prescribed manner. The prescribed schedule and manner are outside this initial slice.',
         conditions=['employer pays remuneration to a person it employs in insurable employment'],
         quote=('remit the amount, together with the employer’s premium payable by the employer under section 68 for that '
          'period, to the Receiver General at the prescribed time and in the prescribed manner.'),
         def_links=['EI-2-EMPLOYER', 'EI-2-EMPLOYMENT', 'EI-2-PRESCRIBED', 'EI-2-EP']),
    rule('EI-82-2', '82(2)', '82', 'prohibition', "the employer that pays the person's insurable earnings", "Do not make any deduction as or on account of the person's premium for the year once the insurable earnings that this employer paid that person in the year have reached the maximum yearly insurable earnings. The section 4 maximum is supplied as an input, not encoded in this initial slice.",
         conditions=["this employer's insurable earnings paid to this person that year have reached the maximum yearly insurable "
          'earnings'],
         quote=('The employer shall not make any deduction as or on account of the person’s premium for a year if in that '
          'year the insurable earnings paid by the employer to the person have reached the maximum yearly insurable '
          'earnings.'),
         def_links=['EI-2-EMPLOYER', 'EI-2-IE', 'EI-2-YEAR']),
    rule('EI-69-1', '69(1)', '69', 'duty', 'the Commission with Governor in Council approval', 'Make regulations for an employer premium reduction if a qualifying employer plan would reduce insured employees’ special benefits and the insured employees receive at least five twelfths of the reduction.',
         conditions=['plan covers insured persons employed by the employer', 'plan is not established under provincial law',
          'qualifying payments concern illness, injury, quarantine, pregnancy, child care, compassionate care, or a '
          'child’s or adult’s critical illness',
          'payments would reduce special benefits payable to the insured persons',
          'insured persons benefit by at least 5/12 of the reduction'],
         quote=('the insured persons will benefit from the reduction of the employer’s premium in an amount at least equal '
          'to 5/12 of the reduction.'),
         formula={'mul': [{'lit': '5/12'}, {'var': 'employerPremiumReduction'}]},
         amounts=[('minimum_insured_share', 5, 12)],
         def_links=['EI-2-EMPLOYER', 'EI-2-INSURED', 'EI-2-EP', 'EI-2-COMMISSION', 'EI-2-PROVLAW', 'EI-2-SPECIAL', 'EI-69-6',
          'EI-69-7', 'EI-69-8']),
    rule('EI-69-2', '69(2)', '69', 'duty', 'the Commission with Governor in Council approval', 'Make regulations for reductions in employee and employer premiums, Part VII.1 premiums, or both, when qualifying payments under provincial law would reduce or eliminate the corresponding benefits for insured or self-employed persons. The calculation and Part VII.1 rules are not encoded here.',
         conditions=['payments concern illness, injury, quarantine, pregnancy, child care, compassionate care, or a child’s or '
          'adult’s critical illness',
          'payments under provincial law reduce or eliminate the persons’ corresponding benefits'],
         quote=('The Commission shall, with the approval of the Governor in Council, make regulations to provide a system '
          'for reducing the employer’s and employee’s premiums, the premiums under Part VII.1 or all those premiums, '
          'when the payment of any allowances, money or other benefits because of illness, injury, quarantine, '
          'pregnancy, child care, compassionate care, a child’s critical illness or an adult’s critical illness under '
          'a provincial law to insured persons, or to self-employed persons, as the case may be, would have the '
          'effect of reducing or eliminating the special benefits payable to those insured persons or the benefits '
          'payable to those self-employed persons.'),
         def_links=['EI-2-INSURED', 'EI-2-WP', 'EI-2-EP', 'EI-2-COMMISSION', 'EI-2-EMPLOYER', 'EI-2-PROVLAW', 'EI-2-SPECIAL',
          'EI-69-6', 'EI-69-7', 'EI-69-8', 'EI-2-BENEFITS']),
    rule('EI-69-3-A', '69(3)(a)', '69', 'power', 'the Commission under the regulation-making scheme approved by the Governor in Council', 'Regulations may prescribe how and when to apply for a reduction.',
         conditions=['the regulation forms part of the scheme under subsections (1) or (2) and requires Governor in Council '
          'approval'],
         quote='prescribing the manner and time for making an application for a premium reduction;',
         def_links=['EI-2-PRESCRIBED', 'EI-2-COMMISSION']),
    rule('EI-69-3-B', '69(3)(b)', '69', 'power', 'the Commission under the regulation-making scheme approved by the Governor in Council', 'Regulations may prescribe qualifying plan standards and the time during which the plan must be in effect.',
         conditions=['the regulation forms part of the scheme under subsections (1) or (2) and requires Governor in Council '
          'approval'],
         quote=('prescribing the standards that must be met by a plan to qualify for a premium reduction and the time '
          'during which the plan must be in effect;'),
         def_links=['EI-2-PRESCRIBED', 'EI-2-COMMISSION']),
    rule('EI-69-3-C', '69(3)(c)', '69', 'power', 'the Commission under the regulation-making scheme approved by the Governor in Council', 'The regulations may prescribe the method for calculating the reduction for qualifying plans and how actuarial calculations and estimates are used.',
         conditions=['the regulation forms part of the scheme under subsections (1) or (2) and requires Governor in Council '
          'approval'],
         quote=('prescribing the method for determining the amount of reduction for plans that meet the prescribed '
          'standards and the use to be made of actuarial calculations and estimates;'),
         def_links=['EI-2-PRESCRIBED', 'EI-2-COMMISSION']),
    rule('EI-69-3-D', '69(3)(d)', '69', 'power', 'the Commission under the regulation-making scheme approved by the Governor in Council', 'Regulations may prescribe how insured persons benefit from the reduction.',
         conditions=['the regulation forms part of the scheme under subsections (1) or (2) and requires Governor in Council '
          'approval'],
         quote='prescribing the manner in which insured persons are to benefit from the premium reduction;',
         def_links=['EI-2-PRESCRIBED', 'EI-2-INSURED', 'EI-2-COMMISSION']),
    rule('EI-69-3-E', '69(3)(e)', '69', 'power', 'the Commission under the regulation-making scheme approved by the Governor in Council', 'Regulations may provide for reduction decisions and appeals in disputes.',
         conditions=['the regulation forms part of the scheme under subsections (1) or (2) and requires Governor in Council '
          'approval'],
         quote='providing for the making of decisions relating to premium reduction and appeals in cases of dispute;',
         def_links=['EI-2-COMMISSION']),
    rule('EI-69-3-F', '69(3)(f)', '69', 'power', 'the Commission under the regulation-making scheme approved by the Governor in Council', 'Regulations may prescribe how employers report insured earnings of insured persons to the Canada Revenue Agency.',
         conditions=['the regulation forms part of the scheme under subsections (1) or (2) and requires Governor in Council '
          'approval'],
         quote=('prescribing how the insured earnings of insured persons will be reported by employers to the Canada '
          'Revenue Agency; and'),
         def_links=['EI-2-PRESCRIBED', 'EI-2-INSURED', 'EI-2-EMPLOYER', 'EI-2-COMMISSION']),
    rule('EI-69-3-G', '69(3)(g)', '69', 'power', 'the Commission under the regulation-making scheme approved by the Governor in Council', 'Regulations may provide for other matters necessary to carry out subsections (1) and (2).',
         conditions=['the regulation forms part of the scheme under subsections (1) or (2) and requires Governor in Council '
          'approval'],
         quote=('generally, providing for any other matters necessary for carrying out the purposes and provisions of '
          'subsections (1) and (2).'),
         def_links=['EI-2-COMMISSION']),
    rule('EI-69-4', '69(4)', '69', 'power', 'the Commission', 'May treat a late employer-premium reduction application as timely if filed within 36 months after the prescribed time and the applicant shows good cause throughout the delay, subject to prescribed conditions.',
         conditions=['filed within 36 months after the prescribed time',
          'good cause from the prescribed time through the filing date', 'subject to prescribed conditions'],
         overrides=[{'kind': 'subjectTo',
           'target': 'conditions prescribed by regulation',
           'words': 'subject to prescribed conditions',
           'note': 'textual scope or condition'}],
         quote=('If an application for an employer’s premium reduction is made within 36 months after the time prescribed '
          'for making it, the Commission may, subject to prescribed conditions, regard the application as having been '
          'made at the prescribed time if the applicant shows that there was good cause for the delay throughout the '
          'period beginning at the prescribed time and ending on the day when the application was made.'),
         amounts=[('late_filing_window_months', 36, 1)],
         def_links=['EI-2-PRESCRIBED', 'EI-2-EP', 'EI-2-COMMISSION', 'EI-2-EMPLOYER']),
    rule('EI-69-5', '69(5)', '69', 'power', 'the Commission', 'May reconsider an employer-premium reduction decision within 36 months after the decision date; a new decision takes the place of the reconsidered decision.',
         conditions=['within 36 months after the decision date'],
         quote=('The Commission may reconsider any decision relating to an employer’s premium reduction within 36 months '
          'after the date of the decision and any new decision that it makes shall apply in place of the reconsidered '
          'decision.'),
         amounts=[('reconsideration_window_months', 36, 1)],
         def_links=['EI-2-EP', 'EI-2-COMMISSION', 'EI-2-EMPLOYER']),
    rule('EI-69-6', '69(6)', '69', 'definition', 'the Act', 'For subsections 69(1) and (2), payments for compassionate care are payments for the same or substantially the same reasons as benefits under section 23.1, which is not encoded here. Bilingual scope point: the French definition refers to payments to insured persons; English does not express that qualifier and subsection (2) separately mentions the self-employed. Application of this local definition to the self-employed is not resolved here.',
         quote=('The reference to the payment of allowances, money or other benefits because of compassionate care in '
          'subsections (1) and (2) means the payment of allowances, money or other benefits for the same or '
          'substantially the same reasons for which benefits are payable under section 23.1.'),
         def_links=['EI-2-BENEFITS']),
    rule('EI-69-7', '69(7)', '69', 'definition', 'the Act', 'For subsections 69(1) and (2), payments for a child’s critical illness are payments for the same or substantially the same reasons as benefits under section 23.2, which is not encoded here. Bilingual scope point: the French definition refers to payments to insured persons; English does not express that qualifier and subsection (2) separately mentions the self-employed. Application of this local definition to the self-employed is not resolved here.',
         quote=('The reference to the payment of allowances, money or other benefits because of a child’s critical illness '
          'in subsections (1) and (2) means the payment of allowances, money or other benefits for the same or '
          'substantially the same reasons for which benefits are payable under section 23.2.'),
         def_links=['EI-2-BENEFITS']),
    rule('EI-69-8', '69(8)', '69', 'definition', 'the Act', 'For subsections 69(1) and (2), payments for an adult’s critical illness are payments for the same or substantially the same reasons as benefits under section 23.3, which is not encoded here. Bilingual scope point: the French definition refers to payments to insured persons; English does not express that qualifier and subsection (2) separately mentions the self-employed. Application of this local definition to the self-employed is not resolved here.',
         quote=('The reference to the payment of allowances, money or other benefits because of an adult’s critical illness '
          'in subsections (1) and (2) means the payment of allowances, money or other benefits for the same or '
          'substantially the same reasons for which benefits are payable under section 23.3.'),
         def_links=['EI-2-BENEFITS']),
    rule('EI-70-2', '70.2', '70.2', 'definition', 'the Act', 'Establishes the Employment Insurance Operating Account in the accounts of Canada.',
         quote=('There is established in the accounts of Canada an account to be known as the Employment Insurance '
          'Operating Account.')),
    rule('EI-81-AP', '81', '81', 'definition', 'the Act', 'For Part IV only, an authorized person is someone the Minister authorizes for Part IV.',
         quote='authorized person means a person authorized by the Minister for the purposes of this Part;',
         def_links=['EI-81-MIN']),
    rule('EI-81-JUDGE', '81', '81', 'definition', 'the Act', 'For Part IV only, judge means a judge of the superior court with jurisdiction in the province where the matter arises or a Federal Court judge.',
         quote=('judge means a judge of a superior court having jurisdiction in the province where the matter arises or a '
          'judge of the Federal Court;')),
    rule('EI-81-MIN', '81', '81', 'definition', 'the Act', 'For Part IV only, Minister means the Minister of National Revenue.',
         quote='Minister means the Minister of National Revenue.'),
    rule('EI-82-3', '82(3)', '82', 'duty', 'the employer', 'A prescribed employer at the prescribed time must use the Receiver General’s account at a financial institution. Use Income Tax Act s. 190(1) disregarding paragraphs (d) and (e); that external definition and prescribed settings are not encoded.',
         conditions=['employer is a prescribed person at the prescribed time'],
         quote=('If the employer is a prescribed person at the prescribed time, the remittance shall be made to the account '
          'of the Receiver General at a financial institution, within the meaning that would be assigned by the '
          'definition financial institution in subsection 190(1) of the Income Tax Act if it were read without '
          'reference to paragraphs (d) and (e) of that subsection.'),
         def_links=['EI-2-PRESCRIBED', 'EI-2-EMPLOYER']),
    rule('EI-82-31', '82(3.1)', '82', 'definition', 'the Act', 'For subsection (3), a prescribed employer remitting to the Receiver General at least one day early is deemed to have remitted to the Receiver General’s account at the referenced financial institution.',
         conditions=['applies only for subsection (3)', 'remitted at least one day before due date'],
         overrides=[{'kind': 'deeming',
           'target': 'remittance to the Receiver General’s account at the qualifying financial institution for '
                     'subsection 82(3)',
           'words': 'is deemed to have remitted an amount to the account of the Receiver General at a financial '
                    'institution',
           'note': ''}],
         quote=('For the purpose of subsection (3), a prescribed person referred to in that subsection is deemed to have '
          'remitted an amount to the account of the Receiver General at a financial institution referred to in that '
          'subsection if the prescribed person has remitted the amount to the Receiver General at least one day '
          'before the day on which the amount is due.'),
         amounts=[('minimum_days_early', 1, 1)],
         def_links=['EI-2-PRESCRIBED']),
    rule('EI-82-4', '82(4)', '82', 'duty', 'the employer', 'Subject to subsection (5), an employer who fails to deduct and remit as required by subsection (1) owes the Crown the whole amount from the time it should have been deducted.',
         overrides=[{'kind': 'subjectTo', 'target': '82(5)', 'words': 'Subject to subsection (5)', 'note': ''}],
         quote=('Subject to subsection (5), an employer who fails to deduct and remit an amount from the remuneration of an '
          'insured person as and when required under subsection (1) is liable to pay to Her Majesty the whole amount '
          'that should have been deducted and remitted from the time it should have been deducted.'),
         def_links=['EI-2-EMPLOYER', 'EI-2-INSURED']),
    rule('EI-82-5A', '82(5)', '82', 'exemption', 'the employer', 'No liability for the missing deduction where a written s. 90 ruling said no deduction was required, it did not rely on materially incorrect information the employer gave the Minister, and a later s. 91 or 103 decision says the deduction was required. The exemption does not remove the duty in the concluding words of subsection (5) when that decision is communicated.',
         conditions=['written section 90 ruling advising that deduction is not required',
          'ruling not based on materially incorrect information employer gave Minister',
          'later section 91 or 103 decision that deduction was required'],
         overrides=[{'kind': 'exception',
           'target': '82(4)',
           'words': 'An employer is not liable for failing to make a deduction',
           'note': ''}],
         quote=('An employer is not liable for failing to make a deduction from the remuneration of an insured person or '
          'for any amount that should have been deducted if'),
         def_links=['EI-2-EMPLOYER', 'EI-2-INSURED', 'EI-81-MIN']),
    rule('EI-82-5B', '82(5)', '82', 'duty', 'the employer', 'Once the section 91 or 103 decision is communicated, the employer owes its premium for the insured person without interest or penalties under this Act.',
         conditions=['written section 90 ruling said no deduction was required',
          'ruling did not rely on materially inaccurate employer information to the Minister',
          'later section 91 or 103 reversal decided deduction should have been made',
          'that reversal is communicated to the employer'],
         quote=('but once the decision under section 91 or 103 is communicated to the employer, the employer is liable '
          'without interest or penalties under this Act to pay the premium required to be paid by the employer with '
          'respect to the insured person.'),
         def_links=['EI-2-EMPLOYER', 'EI-2-EP', 'EI-2-INSURED', 'EI-81-MIN']),
    rule('EI-82-6A', '82(6)', '82', 'permission', 'the employer', 'An employer may recover an employee premium it failed to deduct under subsection (1) from subsequent remuneration paid to the same insured person within 12 months after the missed deduction payment.',
         conditions=['later payment to same insured person within 12 months of original payment'],
         quote=('An employer who fails to deduct the employee’s premium as required by subsection (1) from a payment of '
          'remuneration to an insured person may deduct an amount equal to it from any subsequent payment of '
          'remuneration made to the insured person within 12 months after making the payment from which the deduction '
          'was required, but the employer may not deduct, in addition to the premium required by subsection (1), more '
          'than one other such premium that the employer previously failed to deduct.'),
         amounts=[('catch_up_months', 12, 1)],
         def_links=['EI-2-EMPLOYER', 'EI-2-WP', 'EI-2-INSURED']),
    rule('EI-82-6B', '82(6)', '82', 'prohibition', 'the employer', 'An employer taking a current premium may not deduct more than one previously missed premium from that payment.',
         quote=('the employer may not deduct, in addition to the premium required by subsection (1), more than one other '
          'such premium that the employer previously failed to deduct.'),
         amounts=[('maximum_extra_premiums', 1, 1)],
         def_links=['EI-2-EMPLOYER', 'EI-2-WP', 'EI-2-INSURED']),
    rule('EI-82-7', '82(7)', '82', 'definition', 'the Act', 'An amount deducted under subsection (1) is deemed received at the time of deduction by the insured person owed the remuneration, for all purposes.',
         overrides=[{'kind': 'deeming',
           'target': 'receipt by insured person at time of deduction',
           'words': 'it is deemed for all purposes to have been received at that time',
           'note': ''}],
         quote=('If an amount has been deducted under subsection (1), it is deemed for all purposes to have been received '
          'at that time by the insured person to whom the remuneration was payable.'),
         def_links=['EI-2-INSURED']),
    rule('EI-82-8', '82(8)', '82', 'duty', 'the employer', 'An employer who fails to remit on time pays the Receiver General interest at the prescribed rate from the due day to the remittance day. The prescribed rate itself is not encoded.',
         conditions=['amount not remitted at the required time'],
         quote=('If an employer has failed to remit to the Receiver General an amount that the employer was required to '
          'remit at the time when it was required, the employer shall pay to the Receiver General interest on that '
          'amount at the prescribed rate computed from the day on which the employer was so required to remit the '
          'amount to the day of remittance of the amount to the Receiver General.'),
         def_links=['EI-2-EMPLOYER', 'EI-2-PRESCRIBED']),
    rule('EI-82-9AI', '82(9)(a)(i)', '82', 'penalty', 'the employer', 'For failure to remit a required amount when required, the penalty is 3% of that amount if amount received by due day but not paid in the required manner. Paragraph (b) takes precedence.',
         conditions=['amount received by due day but not paid in the required manner'],
         overrides=[{'kind': 'subjectTo', 'target': '82(9)(b)', 'words': 'subject to paragraph (b)', 'note': ''}],
         quote=('the Receiver General receives that amount on or before the day it was due, but that amount is not paid in '
          'the manner required, 3% of that amount,'),
         formula={'rate': ['3/100', {'var': 'requiredRemittance'}]},
         amounts=[('remittance_penalty_rate', 3, 100)],
         def_links=['EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-82-9AIIA', '82(9)(a)(ii)(A)', '82', 'penalty', 'the employer', 'For failure to remit a required amount when required, the penalty is 3% of that amount if amount received after due day but no more than three days late. Paragraph (b) takes precedence.',
         conditions=['amount received after due day but no more than three days late'],
         overrides=[{'kind': 'subjectTo', 'target': '82(9)(b)', 'words': 'subject to paragraph (b)', 'note': ''}],
         quote='no more than three days after it was due, 3% of that amount,',
         formula={'rate': ['3/100', {'var': 'requiredRemittance'}]},
         amounts=[('remittance_penalty_rate', 3, 100), ('max_days', 3, 1)],
         def_links=['EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-82-9AIIB', '82(9)(a)(ii)(B)', '82', 'penalty', 'the employer', 'For failure to remit a required amount when required, the penalty is 5% of that amount if amount received more than three and no more than five days late. Paragraph (b) takes precedence.',
         conditions=['amount received more than three and no more than five days late'],
         overrides=[{'kind': 'subjectTo', 'target': '82(9)(b)', 'words': 'subject to paragraph (b)', 'note': ''}],
         quote='more than three days and no more than five days after it was due, 5% of that amount, or',
         formula={'rate': ['5/100', {'var': 'requiredRemittance'}]},
         amounts=[('remittance_penalty_rate', 5, 100), ('lower_days_exclusive', 3, 1), ('max_days', 5, 1)],
         def_links=['EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-82-9AIIC', '82(9)(a)(ii)(C)', '82', 'penalty', 'the employer', 'For failure to remit a required amount when required, the penalty is 7% of that amount if amount received more than five and no more than seven days late. Paragraph (b) takes precedence.',
         conditions=['amount received more than five and no more than seven days late'],
         overrides=[{'kind': 'subjectTo', 'target': '82(9)(b)', 'words': 'subject to paragraph (b)', 'note': ''}],
         quote='more than five days and no more than seven days after it was due, 7% of that amount, or',
         formula={'rate': ['7/100', {'var': 'requiredRemittance'}]},
         amounts=[('remittance_penalty_rate', 7, 100), ('lower_days_exclusive', 5, 1), ('max_days', 7, 1)],
         def_links=['EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-82-9AIII', '82(9)(a)(iii)', '82', 'penalty', 'the employer', 'For failure to remit a required amount when required, the penalty is 10% of that amount if amount not paid or remitted on or before the seventh day after due day. Paragraph (b) takes precedence.',
         conditions=['amount not paid or remitted on or before the seventh day after due day'],
         overrides=[{'kind': 'subjectTo', 'target': '82(9)(b)', 'words': 'subject to paragraph (b)', 'note': ''}],
         quote='that amount is not paid or remitted on or before the seventh day after it was due, 10% of that amount; or',
         formula={'rate': ['10/100', {'var': 'requiredRemittance'}]},
         amounts=[('remittance_penalty_rate', 10, 100), ('deadline_days', 7, 1)],
         def_links=['EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-82-9B', '82(9)(b)', '82', 'penalty', 'the employer', 'For failure to remit a required amount when required, the penalty is 20% of that amount if a penalty under this subsection was already payable at the time of failure for an amount required to be remitted during the year, and the failure was knowing or grossly negligent.',
         conditions=['a penalty under this subsection was already payable at the time of failure for an amount required to be '
          'remitted during the year, and the failure was knowing or grossly negligent'],
         quote=('20% of the amount if at the time of the failure a penalty under this subsection was payable by the '
          'employer for an amount that the employer was required to remit during the year and the failure was made '
          'knowingly or under circumstances amounting to gross negligence.'),
         formula={'rate': ['20/100', {'var': 'requiredRemittance'}]},
         amounts=[('remittance_penalty_rate', 20, 100)],
         def_links=['EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-82-01-1', '82.01(1)', '82.01', 'definition', 'the Act', 'Subject to subsection (2), deem the deduction not made for the Act if it was made under subsection 82(1) for a year after 2015 on an excess pay error, and the statutory election, repayment and return conditions are met.',
         conditions=['excess remuneration to insured person arose from clerical, administrative or system error',
          'employer elects and insured person repays or arranges repayment before end of third year after calendar '
          'year of deduction',
          'no correcting information return filed before election', 'additional Minister conditions met if specified'],
         overrides=[{'kind': 'subjectTo', 'target': '82.01(2)', 'words': 'Subject to subsection (2)', 'note': ''},
          {'kind': 'deeming',
           'target': 'no deduction for purposes of the Act',
           'words': 'is deemed not to have been deducted for the purposes of this Act',
           'note': ''}],
         quote=('Subject to subsection (2), an amount deducted by an employer under subsection 82(1) for a year after 2015 '
          'in respect of an excess payment that was paid — as a result of a clerical, administrative or system error '
          '— as remuneration to an insured person is deemed not to have been deducted for the purposes of this Act if'),
         amounts=[('first_excluded_year', 2015, 1), ('election_window_years', 3, 1)],
         def_links=['EI-2-EMPLOYER', 'EI-2-INSURED', 'EI-2-YEAR', 'EI-81-MIN']),
    rule('EI-82-01-2', '82.01(2)', '82.01', 'definition', 'the Act', 'For subsection (1), deem not deducted the lesser of the actual item deduction and A minus B. A is the aggregate employee premiums this employer deducted for this insured person in the year; B is what this employer would have deducted for the same person and year without that person’s excess remuneration in subsection (1).',
         quote=('For the purposes of subsection (1), the amount that is deemed not to have been deducted is the amount that '
          'was deducted by the employer or, if the amount determined by the following formula is less than the amount '
          'that was deducted by the employer, the amount determined by the formula'),
         formula={'lesser': [{'var': 'itemDeduction'},
                     {'sub': [{'var': 'actualAnnualDeductionsForInsuredPerson'},
                              {'var': 'annualDeductionsForInsuredPersonWithoutExcess'}]}]},
         def_links=['EI-2-EMPLOYER', 'EI-2-WP', 'EI-2-YEAR', 'EI-2-INSURED']),
    rule('EI-82-1-SUCCESSOR', '82.1', '82.1', 'permission', 'the successor employer', 'For section 82 only, a qualifying immediate successor may count the former employer’s deductions, remittances and payments for the employee during the year as its own.',
         conditions=['year after 2003',
          'immediate succession because of corporate formation or dissolution or acquisition of all or part of the '
          'former undertaking or business with the former employer’s agreement or by operation of law'],
         quote=('the successor employer may, for the application of section 82, take into account the amounts deducted, '
          'remitted or paid under this Act by the former employer in respect of the year in relation to the '
          'employment of the employee as if they had been deducted, remitted or paid by the successor employer.'),
         amounts=[('first_excluded_year', 2003, 1)],
         def_links=['EI-2-EMPLOYER', 'EI-2-YEAR', 'EI-2-WP', 'EI-2-EP']),
    rule('EI-82-1-MATCH', '82.1', '82.1', 'duty', 'the successor employer', 'If the successor takes those amounts into account for its premium, it must also take them into account for the employee premium.',
         quote=('If the employer takes those amounts into account with respect to the employer’s premium, the employer '
          'shall also take them into account with respect to the employee’s premium.'),
         def_links=['EI-2-EMPLOYER', 'EI-2-EP', 'EI-2-WP', 'EI-2-YEAR']),
    rule('EI-83-1', '83(1)', '83', 'duty', 'the corporate employer and its directors at the time of failure', 'The directors at the time of a corporate employer’s failure to deduct or remit under subsection 82(1) are liable with the corporation, jointly and severally or solidarily, for the amount and related interest or penalties.',
         conditions=['employer is a corporation that failed to deduct or remit as required by subsection 82(1)'],
         quote=('If an employer who fails to deduct or remit an amount as and when required under subsection 82(1) is a '
          'corporation, the persons who were the directors of the corporation at the time when the failure occurred '
          'are jointly and severally, or solidarily, liable, together with the corporation, to pay Her Majesty that '
          'amount and any related interest or penalties.'),
         def_links=['EI-2-EMPLOYER']),
    rule('EI-83-2', '83(2)', '83', 'definition', 'the Act', 'Applies Income Tax Act subsections 227.1(2) through (7) to the corporate director, with necessary adaptations. Those external provisions are not encoded here.',
         quote=('Subsections 227.1(2) to (7) of the Income Tax Act apply, with such modifications as the circumstances '
          'require, to a director of the corporation.')),
    rule('EI-83-3', '83(3)', '83', 'definition', 'the Act', 'Part IV assessment provisions and the assessed employer’s rights and obligations apply to an amount payable by the director under subsection (1), as if the director were the employer, to the same extent.',
         quote=('The provisions of this Part respecting the assessment of an employer for an amount payable under this Act '
          'and respecting the rights and obligations of an employer so assessed apply to a director of the '
          'corporation in respect of an amount payable by the director under subsection (1) in the same manner and to '
          'the same extent as if the director were the employer mentioned in those provisions.'),
         def_links=['EI-2-EMPLOYER']),
    rule('EI-84', '84', '84', 'prohibition', 'the employer', 'An employer may not recover its own premium from the insured person by withholding wages or otherwise, despite any contrary contract.',
         overrides=[{'kind': 'notwithstanding',
           'target': 'any contract to the contrary',
           'words': 'Despite any contract to the contrary',
           'note': ''}],
         quote=('Despite any contract to the contrary, an employer is not entitled to recover from an insured person the '
          'employer’s premium payable by the employer either by withholding the amount of the premium from the '
          'person’s wages or otherwise.'),
         def_links=['EI-2-EMPLOYER', 'EI-2-EP', 'EI-2-INSURED']),
    rule('EI-85-1A', '85(1)', '85', 'power', 'the Minister of National Revenue', 'May assess an employer for an amount payable under the Act, reassess it, or make additional assessments as circumstances require.',
         quote=('The Minister may assess an employer for an amount payable by the employer under this Act, or may reassess '
          'the employer or make such additional assessments as the circumstances require, and the expression '
          '“assessment” when used in this Act with reference to any action so taken by the Minister under this '
          'section includes a reassessment or an additional assessment.'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-85-1B', '85(1)', '85', 'definition', 'the Act', 'Throughout this Act, assessment referring to the Minister’s action under section 85 includes reassessment and additional assessments.',
         quote=('the expression “assessment” when used in this Act with reference to any action so taken by the Minister '
          'under this section includes a reassessment or an additional assessment.'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-85-2A', '85(2)', '85', 'duty', 'the Minister of National Revenue', 'After assessing an employer for an amount payable under the Act, the Minister must send the notice of assessment to that assessed employer.',
         quote='the Minister shall send the employer a notice of assessment',
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-85-2B', '85(2)', '85', 'definition', 'the Act', 'When the Minister sends the notice to the assessed employer, the assessment is valid and binding unless vacated or varied on appeal under this Act.',
         overrides=[{'kind': 'subjectTo',
           'target': 'vacated or varied on appeal under this Act',
           'words': 'subject to being vacated or varied on appeal under this Act',
           'note': ''}],
         quote=('when the notice is sent the assessment is valid and binding subject to being vacated or varied on appeal '
          'under this Act'),
         def_links=['EI-2-EMPLOYER', 'EI-81-MIN']),
    rule('EI-85-2C', '85(2)', '85', 'duty', 'the employer', 'Once the notice is sent, pay the assessed amount to the Crown without delay.',
         quote='the employer is liable to pay the amount to Her Majesty without delay.',
         def_links=['EI-2-EMPLOYER', 'EI-81-MIN']),
    rule('EI-85-3', '85(3)', '85', 'prohibition', 'the Minister of National Revenue', 'No assessment, reassessment or additional assessment after three years have elapsed following the end of the year in which the associated premium should have been paid, unless the employer made a misrepresentation or committed fraud in filing the return or supplying information about it under Part IV.',
         conditions=['more than three years have elapsed after the end of the relevant premium year',
          'exception for employer misrepresentation or fraud in filing a return or supplying information about it '
          'under Part IV'],
         quote=('No assessment, reassessment or additional assessment of an amount payable by an employer under this Act '
          'may be made by the Minister under this section after three years have elapsed after the end of the year in '
          'which any premium in relation to which that amount is payable should have been paid, unless the employer '
          'has made a misrepresentation or committed fraud in filing a return or in supplying information about the '
          'return under this Part.'),
         amounts=[('limitation_years', 3, 1)],
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-85-4', '85(4)', '85', 'definition', 'the Act', 'Absent contrary evidence and unless challenged by the Minister or a person acting for the Minister or Crown, the date on the assessment notice is deemed the day it was mailed or sent.',
         overrides=[{'kind': 'deeming',
           'target': 'assessment notice sent on date appearing on notice',
           'words': 'deemed to be the day appearing from the notice to be the date of the notice',
           'note': ''}],
         quote=('The day of mailing or sending, as the case may be, of a notice of assessment described in subsection (2) '
          'is, in the absence of any evidence to the contrary, deemed to be the day appearing from the notice to be '
          'the date of the notice unless called into question by the Minister or by a person acting for the Minister '
          'or for Her Majesty.'),
         def_links=['EI-81-MIN']),
    rule('EI-85-5A', '85(5)', '85', 'definition', 'the Act', 'For this Act a readable electronic notice or other communication respecting a person or partnership is presumed sent to and received by them on the date an electronic alert about information requiring immediate attention in their secure electronic account is sent to the electronic address they most recently supplied to the Minister before that date for this purpose. The availability and authorization conditions in subsection (5) also apply.',
         quote=('the notice or other communication is presumed to be sent to the person or partnership and received by the '
          'person or partnership on the date that an electronic message is sent'),
         def_links=['EI-81-MIN']),
    rule('EI-85-5B', '85(5)', '85', 'definition', 'the Act', 'A notice or communication is made available when the Minister posts it in the secure account and the person or partnership authorized electronic availability without revoking authorization before that date in the specified manner.',
         quote=('A notice or other communication is considered to be made available if it is posted by the Minister in the '
          'person or partnership’s secure electronic account'),
         def_links=['EI-81-MIN']),
    rule('EI-87-1', '87(1)', '87', 'duty', 'the employer', 'An employer paying remuneration for insurable employment must keep records and books at its Canadian place of business or residence or another place designated by the Minister. Their form and contents must identify each insured person’s Social Insurance Number and permit determination of premiums payable and amounts that should have been deducted or paid, including omissions.',
         conditions=['employer pays remuneration to a person it employs in insurable employment'],
         quote=('An employer paying remuneration to a person they employ in insurable employment shall keep records and '
          'books of account at the employer’s place of business or residence in Canada, or at such other place as may '
          'be designated by the Minister, in such form and containing such information, including the Social '
          'Insurance Number of each insured person, as will enable the determination of any premiums payable under '
          'this Act or any premiums or other amounts that should have been deducted or paid.'),
         def_links=['EI-2-EMPLOYER', 'EI-81-MIN', 'EI-2-INSURED', 'EI-2-EMPLOYMENT']),
    rule('EI-87-2A', '87(2)', '87', 'power', 'the Minister of National Revenue', 'If the employer has failed to keep adequate records or books, the Minister may specify and require adequate records or books.',
         quote=('If the employer has failed to keep adequate records and books of account, the Minister may require the '
          'employer to keep such records and books of account as the Minister may specify, and the employer shall '
          'keep the required records and books of account.'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-87-2B', '87(2)', '87', 'duty', 'the employer', 'Keep the records and books required by the Minister when a requirement under subsection (2) is imposed.',
         quote='the employer shall keep the required records and books of account.',
         def_links=['EI-2-EMPLOYER', 'EI-81-MIN']),
    rule('EI-87-3', '87(3)', '87', 'duty', 'the employer', 'Retain the records and books and all verifying accounts and vouchers for six years after the year they were kept for, unless the Minister gives written permission to dispose of them sooner.',
         conditions=['include all records, books and verifying accounts and vouchers',
          'no earlier disposal without written Minister permission'],
         quote=('The employer shall retain the records and books of account and every account and voucher necessary to '
          'verify the information contained in them for six years after the year for which they are kept, or until '
          'written permission for their prior disposal is given by the Minister.'),
         amounts=[('retention_years', 6, 1)],
         def_links=['EI-2-EMPLOYER', 'EI-81-MIN', 'EI-2-YEAR']),
    rule('EI-87-31', '87(3.1)', '87', 'duty', 'the employer', 'An employer keeping records electronically under this section must keep them electronically readable for the subsection (3) retention period.',
         conditions=['employer required to keep records under section 87 and does so electronically'],
         quote=('Every employer required by this section to keep records who does so electronically shall retain them in an '
          'electronically readable format for the retention period referred to in subsection (3).'),
         def_links=['EI-2-EMPLOYER']),
    rule('EI-87-32', '87(3.2)', '87', 'power', 'the Minister of National Revenue', 'May exempt an employer or class of employers from the electronically readable retention requirement in subsection (3.1), on terms acceptable to the Minister.',
         overrides=[{'kind': 'exception',
           'target': '87(3.1)',
           'words': 'exempt an employer or a class of employers from the requirement in subsection (3.1)',
           'note': ''}],
         quote=('The Minister may, on such terms and conditions as are acceptable to the Minister, exempt an employer or a '
          'class of employers from the requirement in subsection (3.1).'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-87-4', '87(4)', '87', 'duty', 'the employer', 'If the employer or an employee is subject to a ruling or has appealed to the Minister, retain the records, books, accounts and vouchers needed until the ruling or appeal is disposed of and any further appeal is disposed of or its filing time expires.',
         conditions=['ruling under section 90 or appeal to Minister under section 91'],
         quote=('If the employer or one of their employees is subject to a ruling under section 90 or has made an appeal to '
          'the Minister under section 91, the employer shall retain every record, book of account, account and '
          'voucher necessary for dealing with the ruling or the appeal until the ruling is made or the appeal is '
          'disposed of and any further appeal is disposed of or the time for filing a further appeal has expired.'),
         def_links=['EI-2-EMPLOYER', 'EI-81-MIN']),
    rule('EI-89-1', '89(1)', '89', 'prohibition', 'a person bringing an action', 'No action lies against anyone for a deduction made in compliance or intended compliance with the Act.',
         quote=('No action lies against any person for deducting a sum of money in compliance or intended compliance with '
          'this Act.')),
    rule('EI-89-2', '89(2)', '89', 'definition', 'the Act', 'The Minister’s receipt for a required deduction discharges the debtor’s liability to the creditor for that deduction up to the amount on the receipt.',
         quote=('The Minister’s receipt for an amount deducted by a person as required by or under this Act is a good and '
          'sufficient discharge of the liability of any debtor to their creditor with respect to the deduction to the '
          'extent of the amount mentioned in the receipt.'),
         def_links=['EI-81-MIN']),
    rule('EI-90-1A', '90(1)(a)', '90', 'permission', 'the employer, employee, claimant to either status, or Commission', 'May request a ruling by a Canada Revenue Agency officer authorized by the Minister on whether employment is insurable.',
         quote='whether an employment is insurable;',
         def_links=['EI-81-MIN', 'EI-2-EMPLOYMENT', 'EI-2-COMMISSION', 'EI-2-EMPLOYER']),
    rule('EI-90-1B', '90(1)(b)', '90', 'permission', 'the employer, employee, claimant to either status, or Commission', 'May request a ruling by a Canada Revenue Agency officer authorized by the Minister on how long insurable employment lasts and its start and end dates.',
         quote='how long an insurable employment lasts, including the dates on which it begins and ends;',
         def_links=['EI-81-MIN', 'EI-2-EMPLOYMENT', 'EI-2-COMMISSION', 'EI-2-EMPLOYER']),
    rule('EI-90-1C', '90(1)(c)', '90', 'permission', 'the employer, employee, claimant to either status, or Commission', 'May request a ruling by a Canada Revenue Agency officer authorized by the Minister on the amount of insurable earnings.',
         quote='what is the amount of any insurable earnings;',
         def_links=['EI-81-MIN', 'EI-2-IE', 'EI-2-COMMISSION', 'EI-2-EMPLOYER']),
    rule('EI-90-1D', '90(1)(d)', '90', 'permission', 'the employer, employee, claimant to either status, or Commission', 'May request a ruling by a Canada Revenue Agency officer authorized by the Minister on the insured person’s hours in insurable employment.',
         quote='how many hours an insured person has had in insurable employment;',
         def_links=['EI-81-MIN', 'EI-2-INSURED', 'EI-2-EMPLOYMENT', 'EI-2-COMMISSION', 'EI-2-EMPLOYER']),
    rule('EI-90-1E', '90(1)(e)', '90', 'permission', 'the employer, employee, claimant to either status, or Commission', 'May request a ruling by a Canada Revenue Agency officer authorized by the Minister on whether a premium is payable.',
         quote='whether a premium is payable;',
         def_links=['EI-81-MIN', 'EI-2-COMMISSION', 'EI-2-EMPLOYER']),
    rule('EI-90-1F', '90(1)(f)', '90', 'permission', 'the employer, employee, claimant to either status, or Commission', 'May request a ruling by a Canada Revenue Agency officer authorized by the Minister on the amount of a payable premium.',
         quote='what is the amount of a premium payable;',
         def_links=['EI-81-MIN', 'EI-2-COMMISSION', 'EI-2-EMPLOYER']),
    rule('EI-90-1G', '90(1)(g)', '90', 'permission', 'the employer, employee, claimant to either status, or Commission', 'May request a ruling by a Canada Revenue Agency officer authorized by the Minister on the identity of the insured person’s employer.',
         quote='who is the employer of an insured person;',
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-INSURED', 'EI-2-COMMISSION']),
    rule('EI-90-1H', '90(1)(h)', '90', 'permission', 'the employer, employee, claimant to either status, or Commission', 'May request a ruling by a Canada Revenue Agency officer authorized by the Minister on whether specified employers are associated.',
         quote='whether employers are associated employers; and',
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-COMMISSION']),
    rule('EI-90-1I', '90(1)(i)', '90', 'permission', 'the employer, employee, claimant to either status, or Commission', 'May request a ruling by a Canada Revenue Agency officer authorized by the Minister on the refundable amount under subsections 96(4) to (10).',
         quote='what amount shall be refunded under subsections 96(4) to (10).',
         def_links=['EI-81-MIN', 'EI-2-COMMISSION', 'EI-2-EMPLOYER']),
    rule('EI-90-2A', '90(2)', '90', 'permission', 'the Commission', 'May request a ruling at any time.',
         quote='The Commission may request a ruling at any time',
         def_links=['EI-2-COMMISSION']),
    rule('EI-90-2B', '90(2)', '90', 'applicationGate', 'a requester other than the Commission', 'A person other than the Commission who chooses to request a ruling must make the request before June 30 following the relevant year. June 30 itself is outside the window; no one is required to request a ruling.',
         conditions=['requester is not the Commission', 'request is made before June 30 following the year at issue'],
         quote=('a request by any other person must be made before the June 30 following the year to which the question '
          'relates.'),
         def_links=['EI-2-YEAR', 'EI-2-COMMISSION']),
    rule('EI-90-3', '90(3)', '90', 'duty', 'the authorized Canada Revenue Agency officer', 'Must make a ruling within a reasonable time of receiving the request.',
         quote='The authorized officer shall make the ruling within a reasonable time after receiving the request.'),
    rule('EI-90-4A', '90(4)(a)', '90', 'definition', 'the Act', 'Without a ruling request about the insured person, a premium deducted from their remuneration or paid by the employer is deemed deducted or paid in accordance with the Act.',
         conditions=['no ruling request made about the insured person'],
         overrides=[{'kind': 'deeming',
           'target': 'premium compliant with the Act',
           'words': 'is deemed to have been deducted or paid in accordance with this Act',
           'note': ''}],
         quote=('an amount deducted from the remuneration of the person or paid by an employer as a premium for the person '
          'is deemed to have been deducted or paid in accordance with this Act; or'),
         def_links=['EI-2-EMPLOYER', 'EI-2-INSURED']),
    rule('EI-90-4B', '90(4)(b)', '90', 'definition', 'the Act', 'Without a ruling request about the insured person, a premium not deducted or paid is deemed not required to have been deducted or paid under the Act.',
         conditions=['no ruling request made about the insured person'],
         overrides=[{'kind': 'deeming',
           'target': 'deduction or payment not required',
           'words': 'is deemed not to have been required to be deducted or paid in accordance with this Act',
           'note': ''}],
         quote=('an amount that has not been so deducted or paid is deemed not to have been required to be deducted or paid '
          'in accordance with this Act.'),
         def_links=['EI-2-INSURED']),
    rule('EI-90-01', '90.1', '90.1', 'duty', 'the authorized Canada Revenue Agency officer', 'When a section 90 question arises while considering a claim for benefits, the authorized officer must make a ruling under that section.',
         quote=('If a question specified in section 90 arises in the consideration of a claim for benefits, a ruling must '
          'be made by an authorized officer of the Canada Revenue Agency, as set out in that section.'),
         def_links=['EI-2-BENEFITS']),
    rule('EI-91-A', '91', '91', 'permission', 'the Commission', 'May appeal a ruling to the Minister at any time.',
         quote=('An appeal to the Minister from a ruling may be made by the Commission at any time and by any other person '
          'concerned within 90 days after the person is notified of the ruling.'),
         def_links=['EI-81-MIN', 'EI-2-COMMISSION']),
    rule('EI-91-B', '91', '91', 'permission', 'a concerned person other than the Commission', 'May appeal a ruling to the Minister within 90 days after notice of the ruling.',
         conditions=['within 90 days after notification'],
         quote=('An appeal to the Minister from a ruling may be made by the Commission at any time and by any other person '
          'concerned within 90 days after the person is notified of the ruling.'),
         amounts=[('appeal_days', 90, 1)],
         def_links=['EI-81-MIN', 'EI-2-COMMISSION']),
    rule('EI-92', '92', '92', 'permission', 'an employer assessed under section 85', 'May appeal to the Minister within 90 days of notice to reconsider whether there should have been an assessment or the amount.',
         conditions=['within 90 days after notice of assessment'],
         quote=('An employer who has been assessed under section 85 may appeal to the Minister for a reconsideration of the '
          'assessment, either as to whether an amount should be assessed as payable or as to the amount assessed, '
          'within 90 days after being notified of the assessment.'),
         amounts=[('appeal_days', 90, 1)],
         def_links=['EI-2-EMPLOYER', 'EI-81-MIN', 'EI-85-1B']),
    rule('EI-93-1', '93(1)', '93', 'duty', 'the Minister of National Revenue', 'Notify people potentially affected by the intended appeal decision, including the Commission for a ruling appeal, and give them a chance to provide information and representations as appropriate.',
         quote=('The Minister shall notify any person who may be affected by an appeal of the Minister’s intention to '
          'decide the appeal, including the Commission in the case of an appeal of a ruling, and shall give them an '
          'opportunity to provide information and to make representations to protect their interests, as the '
          'circumstances require.'),
         def_links=['EI-81-MIN', 'EI-2-COMMISSION']),
    rule('EI-93-2', '93(2)', '93', 'duty', 'the appellant', 'Address the appeal to the Assistant Director of Appeals in a CRA Tax Services Office and mail or deliver it to that office.',
         quote=('An appeal shall be addressed to the Assistant Director of Appeals in a Tax Services Office of the Canada '
          'Revenue Agency and delivered or mailed to that office.')),
    rule('EI-93-3', '93(3)', '93', 'duty', 'the Minister of National Revenue', 'Decide the appeal within a reasonable time after receipt and notify affected people.',
         quote=('The Minister shall decide the appeal within a reasonable time after receiving it and shall notify the '
          'affected persons of the decision.'),
         def_links=['EI-81-MIN']),
    rule('EI-93-4', '93(4)', '93', 'power', 'the Minister of National Revenue', 'May notify people affected or potentially affected by an appeal in a manner the Minister considers adequate where notification is required.',
         quote=('If the Minister is required to notify a person who may be or is affected by an appeal, the Minister may '
          'have the person notified in such manner as the Minister considers adequate.'),
         def_links=['EI-81-MIN']),
    rule('EI-86-1', '86(1)', '86', 'definition', 'the Act', 'Premiums, interest, penalties and other amounts payable by an employer under this Act are Crown debts recoverable in Federal Court, another competent court, or a manner this Act provides.',
         quote=('All premiums, interest, penalties and other amounts payable by an employer under this Act are debts due to '
          'Her Majesty and are recoverable in the Federal Court or any other court of competent jurisdiction or in '
          'any other manner provided for by this Act.'),
         def_links=['EI-2-EMPLOYER']),
    rule('EI-86-2', '86(2)', '86', 'definition', 'the Act', 'An employee premium amount deducted but not remitted is deemed held separately from the employer’s property and property its secured creditor holds that otherwise would belong to the employer, in trust for the Crown for statutory payment. The Income Tax Act security-interest and secured-creditor definitions are external; prescribed interests are excluded by subsection (2.2).',
         conditions=['employer deducted employee premium from an insured person’s remuneration but has not remitted it to the '
          'Receiver General'],
         overrides=[{'kind': 'notwithstanding',
           'target': 'any security interest in the amount deducted',
           'words': 'notwithstanding any security interest',
           'note': ''},
          {'kind': 'deeming',
           'target': 'amount held separately in trust for the Crown',
           'words': 'the employer is deemed',
           'note': ''}],
         quote=('in trust for Her Majesty and for payment to Her Majesty in the manner and at the time provided under this '
          'Act.'),
         def_links=['EI-2-EMPLOYER', 'EI-2-INSURED', 'EI-2-WP', 'EI-86-22']),
    rule('EI-86-21A', '86(2.1)(a)', '86', 'definition', 'the Act', 'Property equal in value to the subsection (2) deemed trust amount is deemed held separately in Crown trust since deduction, whether secured or not. This includes employer property and secured-creditor property that otherwise would be the employer’s. The French chapeau expressly requires default when and as required; the English XML chapeau is elliptical, so the timing qualification is recorded explicitly.',
         conditions=['subsection (2) applies', 'property equal in value to the deemed trust amount',
          'Bankruptcy and Insolvency Act ss. 81.1 and 81.2 are excepted from the priority override',
          'the amount deemed held under subsection (2) was not remitted to the Crown in the required manner and at '
          'the required time'],
         overrides=[{'kind': 'notwithstanding',
           'target': 'Bankruptcy and Insolvency Act except ss. 81.1 and 81.2, other enactments and other law',
           'words': 'Notwithstanding the Bankruptcy and Insolvency Act (except sections 81.1 and 81.2 of that Act)',
           'note': ''},
          {'kind': 'deeming',
           'target': 'equal-value property held separately in Crown trust from deduction',
           'words': 'is deemed',
           'note': 'Section 86(2.1) chapeau controls both consequences'}],
         quote=('to be held, from the time the amount was deducted by the employer, separate and apart from the property of '
          'the employer, in trust for Her Majesty whether or not the property is subject to such a security interest, '
          'and'),
         def_links=['EI-2-EMPLOYER', 'EI-86-22']),
    rule('EI-86-21B', '86(2.1)(b)', '86', 'definition', 'the Act', 'The equal-value deemed trust property is deemed outside the employer estate or property since deduction, even if never segregated and whether secured or not. The French chapeau expressly requires default when and as required; the English XML chapeau is elliptical, so the timing qualification is recorded explicitly.',
         conditions=['the subsection (2.1) deemed trust applies',
          'the subsection 86(2.1) insolvency override excepts Bankruptcy and Insolvency Act sections 81.1 and 81.2',
          'the amount deemed held under subsection (2) was not remitted to the Crown in the required manner and at '
          'the required time'],
         overrides=[{'kind': 'deeming',
           'target': 'equal-value property excluded from the employer estate from deduction',
           'words': 'is deemed',
           'note': 'Section 86(2.1) chapeau controls both consequences'}],
         quote=('to form no part of the estate or property of the employer from the time the amount was so deducted, '
          'whether or not the property has in fact been kept separate and apart from the estate or property of the '
          'employer and whether or not the property is subject to such a security interest'),
         def_links=['EI-2-EMPLOYER', 'EI-86-22']),
    rule('EI-86-21C', '86(2.1)', '86', 'definition', 'the Act', 'The equal-value deemed trust property is beneficially owned by the Crown despite a security interest in that property or proceeds. The French chapeau expressly requires default when and as required; the English XML chapeau is elliptical, so the timing qualification is recorded explicitly.',
         conditions=['the amount deemed held under subsection (2) was not remitted to the Crown in the required manner and at '
          'the required time'],
         overrides=[{'kind': 'notwithstanding',
           'target': 'security interests in property or proceeds',
           'words': 'notwithstanding any security interest in such property or in the proceeds thereof',
           'note': ''}],
         quote=('is property beneficially owned by Her Majesty notwithstanding any security interest in such property or in '
          'the proceeds thereof'),
         def_links=['EI-86-22', 'EI-2-EMPLOYER']),
    rule('EI-86-21D', '86(2.1)', '86', 'duty', 'the person paying the proceeds', 'Pay the proceeds of the deemed trust property to the Receiver General in priority to the security interests described in this provision. The French chapeau expressly requires default when and as required; the English XML chapeau is elliptical, so the timing qualification is recorded explicitly.',
         conditions=['the amount deemed held under subsection (2) was not remitted to the Crown in the required manner and at '
          'the required time'],
         quote=('the proceeds of such property shall be paid to the Receiver General in priority to all such security '
          'interests.'),
         def_links=['EI-86-22', 'EI-2-EMPLOYER']),
    rule('EI-86-22', '86(2.2)', '86', 'definition', 'the Act', 'For subsections (2) and (2.1), security interest excludes a prescribed security interest. The prescribed category is not encoded here.',
         quote=('For the purposes of subsections (2) and (2.1), a security interest does not include a prescribed security '
          'interest.'),
         def_links=['EI-2-PRESCRIBED']),
    rule('EI-86-3', '86(3)', '86', 'duty', 'the responsible representative', 'Before distributing controlled property in that capacity, obtain the Minister’s certificate for amounts the employer owes through the distribution date and for which the representative is or could reasonably become liable in that capacity. The certificate covers payment or security accepted by the Minister.',
         conditions=['both paragraph (a) and paragraph (b) describe the certified amounts'],
         quote=('Before distributing any property over which a responsible representative has control in that capacity, the '
          'responsible representative shall obtain a certificate from the Minister certifying the payment, or '
          'acceptance by the Minister of security for payment, of all amounts'),
         def_links=['EI-86-7', 'EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-86-4A', '86(4)', '86', 'duty', 'the responsible representative', 'If the representative distributes property controlled in that capacity without the certificate, they are personally liable for the relevant amounts, capped by the distributed property value.',
         conditions=['a responsible representative distributes controlled property to one or more persons without the '
          'certificate'],
         quote=('If the responsible representative distributes to one or more persons property over which the responsible '
          'representative has control in that capacity, without obtaining the certificate, the responsible '
          'representative is personally liable for the payment of the amounts to the extent of the value of the '
          'property distributed and the Minister may assess the responsible representative for the amounts in the '
          'same manner and with the same effect as an assessment made under section 85.'),
         formula={'lesser': [{'var': 'amountsOwed'}, {'var': 'distributedPropertyValue'}]},
         def_links=['EI-86-7', 'EI-81-MIN']),
    rule('EI-86-4B', '86(4)', '86', 'power', 'the Minister of National Revenue', 'If the responsible representative distributed property controlled in that capacity without obtaining the certificate, the Minister may assess the representative in the same manner and with the same effect as under s. 85, for personal liability limited to the distributed property value.',
         conditions=['distribution of property controlled in the representative capacity without obtaining the certificate',
          'amount assessed cannot exceed the representative’s liability up to the value distributed'],
         quote=('the Minister may assess the responsible representative for the amounts in the same manner and with the '
          'same effect as an assessment made under section 85.'),
         def_links=['EI-86-7', 'EI-81-MIN', 'EI-85-1B']),
    rule('EI-86-5', '86(5)', '86', 'power', 'the Minister of National Revenue', 'When advisable in a particular case, may accept a mortgage, hypothec or other charge on property of the employer or another person, or another person’s guarantee, as security for premiums.',
         quote=('If the Minister considers it advisable in a particular case, the Minister may accept security for payment '
          'of premiums by way of mortgage, hypothec or other charge of any kind whatever on property of the employer '
          'or any other person or by way of guarantee from other persons.'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-86-6', '86(6)', '86', 'definition', 'the Act', 'When the employer becomes bankrupt, the bankruptcy trustee is deemed the bankrupt’s agent for this Act.',
         overrides=[{'kind': 'deeming',
           'target': 'bankruptcy trustee treated as bankrupt’s agent',
           'words': 'is deemed to be the agent of the bankrupt',
           'note': ''}],
         quote=('If an employer has become bankrupt, the trustee in bankruptcy is deemed to be the agent of the bankrupt '
          'for the purposes of this Act.'),
         def_links=['EI-2-EMPLOYER']),
    rule('EI-86-7', '86(7)', '86', 'definition', 'the Act', 'For section 86, responsible representative means a person other than a bankruptcy trustee who is an assignee, liquidator, receiver, receiver-manager, administrator, executor, liquidator of the succession, or another like person administering, winding up, controlling or otherwise dealing with another person’s property, business or estate.',
         quote=('For the purposes of this section, responsible representative means a person, other than a trustee in '
          'bankruptcy, who is an assignee, liquidator, receiver, receiver-manager, administrator, executor, '
          'liquidator of the succession or any other like person administering, winding up, controlling or otherwise '
          'dealing with a property, business or estate of another person.')),
    rule('EI-88-1', '88(1)', '88', 'power', 'an authorized person', 'At a reasonable time for administration or enforcement of this Act, may inspect, audit or examine documents potentially related to information that is or should be in records or books, or to premiums payable.',
         quote=('An authorized person may, at any reasonable time, for any purpose relating to the administration or '
          'enforcement of this Act, inspect, audit or examine any document that relates or may relate to the '
          'information that is or should be contained in the records or books of account or to the amount of any '
          'premium payable under this Act and, for those purposes, the authorized person may'),
         def_links=['EI-81-AP', 'EI-2-DOCUMENTS']),
    rule('EI-88-1A', '88(1)(a)', '88', 'power', 'an authorized person', 'For those purposes may enter a place where records or books are or should be kept, subject to the dwelling-house restrictions in subsection (2).',
         overrides=[{'kind': 'subjectTo', 'target': '88(2)', 'words': 'subject to subsection (2)', 'note': ''}],
         quote=('subject to subsection (2), enter any premises or place where any records or books of account are or should '
          'be kept; and'),
         def_links=['EI-81-AP']),
    rule('EI-88-1B', '88(1)(b)', '88', 'power', 'an authorized person', 'May require the owner, occupant or person in charge to provide reasonable assistance and answer proper questions for administration or enforcement of the Act, and for that purpose to attend with the authorized person at the premises or place.',
         quote=('require the owner, occupant or person in charge of the premises or place to give the authorized person all '
          'reasonable assistance and to answer all proper questions relating to the administration or enforcement of '
          'this Act and, for that purpose, require the owner, occupant or person in charge to attend at the premises '
          'or place with the authorized person.'),
         def_links=['EI-81-AP']),
    rule('EI-88-2', '88(2)', '88', 'prohibition', 'an authorized person', 'Do not enter a dwelling-house without occupant consent or a warrant under subsection (3).',
         quote=('If the premises or place is a dwelling-house, an authorized person may only enter with the consent of the '
          'occupant or under the authority of a warrant issued under subsection (3).'),
         def_links=['EI-81-AP', 'EI-2-DWELLING']),
    rule('EI-88-3', '88(3)', '88', 'power', 'the judge', 'On the Minister’s ex parte application, the judge may issue a warrant for authorized entry to a dwelling-house, with any specified conditions, when satisfied by information on oath of reasonable grounds it is a subsection (1) place, necessity of entry, and refusal or reasonable grounds for expecting refusal.',
         conditions=['Minister applies ex parte', 'information on oath establishes the three statutory conditions'],
         overrides=[{'kind': 'subjectTo',
           'target': 'conditions specified in the warrant',
           'words': 'subject to such conditions as may be specified in the warrant',
           'note': 'textual scope or condition'}],
         quote=('the judge may issue a warrant authorizing an authorized person to enter the dwelling-house subject to such '
          'conditions as may be specified in the warrant.'),
         def_links=['EI-81-JUDGE', 'EI-81-MIN', 'EI-81-AP', 'EI-2-DWELLING']),
    rule('EI-88-4A', '88(4)(a)', '88', 'power', 'the judge', 'If not satisfied entry is necessary, may order the occupant to give an authorized person reasonable access to documents that are or should be kept in the dwelling, limited to expected or actual refusal of access and documents kept or expected to be kept there.',
         quote=('order the occupant of the dwelling-house to provide an authorized person with reasonable access to any '
          'document that is or should be kept in the dwelling-house, and'),
         def_links=['EI-81-JUDGE', 'EI-81-AP', 'EI-2-DOCUMENTS', 'EI-2-DWELLING']),
    rule('EI-88-4B', '88(4)(b)', '88', 'power', 'the judge', 'If not satisfied entry is necessary, may make another appropriate order to carry out the Act, limited to expected or actual refusal of access and documents kept or expected to be kept there.',
         quote='make such other order as is appropriate in the circumstances to carry out the purposes of this Act,',
         def_links=['EI-81-JUDGE', 'EI-81-AP']),
    rule('EI-88-5A', '88(5)(a)', '88', 'power', 'the Minister of National Revenue', 'For administration or enforcement of Part IV may require information or additional information, including an information or supplementary return within the reasonable period stated in a personally served or confirmed-delivery notice, notwithstanding other Act provisions but subject to subsection (6).',
         overrides=[{'kind': 'notwithstanding',
           'target': 'any other provision of this Act',
           'words': 'Notwithstanding any other provision of this Act',
           'note': ''},
          {'kind': 'subjectTo', 'target': '88(6)', 'words': 'subject to subsection (6)', 'note': ''}],
         quote='any information or additional information, including any information return or supplementary return; or',
         def_links=['EI-81-MIN', 'EI-2-DELIVERY']),
    rule('EI-88-5B', '88(5)(b)', '88', 'power', 'the Minister of National Revenue', 'For administration or enforcement of Part IV may require any document within the reasonable period stated in a personally served or confirmed-delivery notice, notwithstanding other Act provisions but subject to subsection (6).',
         overrides=[{'kind': 'notwithstanding',
           'target': 'any other provision of this Act',
           'words': 'Notwithstanding any other provision of this Act',
           'note': ''},
          {'kind': 'subjectTo', 'target': '88(6)', 'words': 'subject to subsection (6)', 'note': ''}],
         quote='any document.',
         def_links=['EI-81-MIN', 'EI-2-DOCUMENTS', 'EI-2-DELIVERY']),
    rule('EI-88-6', '88(6)', '88', 'prohibition', 'the Minister of National Revenue', 'Do not require a third party under subsection (5) to provide documents or information about unnamed persons without first obtaining judicial authorization under subsection (7).',
         quote=('The Minister shall not impose on any person, in this section referred to as a “third party”, a requirement '
          'under subsection (5) to provide information or any document relating to one or more unnamed persons unless '
          'the Minister first obtains the authorization of a judge under subsection (7).'),
         def_links=['EI-81-MIN', 'EI-81-JUDGE', 'EI-2-DOCUMENTS', 'EI-88-6-THIRD-PARTY']),
    rule('EI-88-7', '88(7)', '88', 'power', 'the judge', 'On the Minister’s ex parte application, may authorize a subsection (5) requirement on a third party about unnamed persons, with appropriate conditions, if satisfied by information on oath as to all four statutory safeguards.',
         conditions=['Minister applies ex parte; the judge is satisfied by information on oath',
          'the target unnamed person or group is ascertainable',
          'the requirement verifies compliance with Part IV by that person or members of that group',
          'reasonable grounds indicate that the target person or a group member may have failed or may be likely to '
          'fail to provide the information or otherwise comply; evidence about other persons may support that '
          'inference',
          'information or document is not otherwise more readily available',
          'subject to conditions the judge considers appropriate'],
         overrides=[{'kind': 'subjectTo',
           'target': 'conditions imposed by the judge',
           'words': 'subject to such conditions as the judge considers appropriate',
           'note': 'textual scope or condition'}],
         quote=('On ex parte application by the Minister, a judge may, subject to such conditions as the judge considers '
          'appropriate, authorize the Minister to impose on a third party a requirement under subsection (5) relating '
          'to an unnamed person or more than one unnamed person, in this section referred to as the “group”, if the '
          'judge is satisfied by information on oath that'),
         def_links=['EI-81-JUDGE', 'EI-81-MIN', 'EI-2-DOCUMENTS', 'EI-88-6-THIRD-PARTY', 'EI-88-7-GROUP']),
    rule('EI-88-8', '88(8)', '88', 'duty', 'the person serving notice', 'Serve a granted authorization together with the subsection (5) notice.',
         quote='If the authorization is granted, it shall be served together with the notice mentioned in subsection (5).'),
    rule('EI-88-9', '88(9)', '88', 'permission', 'the third party to whom the authorization is served in English or to whom the notice is served or sent in French', 'An affected third party may apply to the judge who issued the authorization, or if unable to act to another judge of the same court, for review within 15 days. English runs that time from service of the authorization; French runs it from service or sending of the notice. Subsection (8) separately requires serving authorization with the subsection (5) notice. If sending and service differ, the combined effect is left open, rather than requiring completed service in both language branches.',
         conditions=['English: the authorization is served on the third party, then apply within 15 days of service',
          'French: the notice is served or sent to the third party, then apply within 15 days of the applicable '
          'service or sending date',
          'concurrent service under subsection (8) is the server’s obligation, not a universal completed-service '
          'eligibility predicate'],
         quote=('If the authorization is granted, a third party on whom it is served may, within 15 days after it is '
          'served, apply for a review of the authorization to the judge who granted it or, if the judge is unable to '
          'act, to another judge of the same court.'),
         amounts=[('review_days', 15, 1)],
         def_links=['EI-81-JUDGE', 'EI-88-6-THIRD-PARTY']),
    rule('EI-88-10A', '88(10)', '88', 'power', 'the judge', 'On hearing the review, may cancel if no longer satisfied the four subsection (7) conditions are met.',
         quote=('On hearing the application, a judge may cancel the authorization previously granted if the judge is not '
          'then satisfied that the conditions in paragraphs (7)(a) to (d) have been met and the judge may confirm or '
          'vary the authorization if satisfied that those conditions have been met.'),
         def_links=['EI-81-JUDGE']),
    rule('EI-88-10B', '88(10)', '88', 'power', 'the judge', 'On hearing the review, may confirm or vary the authorization if satisfied the four subsection (7) conditions are met.',
         quote='the judge may confirm or vary the authorization if satisfied that those conditions have been met.',
         def_links=['EI-81-JUDGE']),
    rule('EI-88-11', '88(11)', '88', 'power', 'the court', 'If a person is found guilty under subsection 106(2) of failure to comply with a subsection (5) requirement, the court may make a proper order to enforce compliance.',
         quote=('If a person is found guilty of an offence under subsection 106(2) for failing to comply with a requirement '
          'under subsection (5), the court may make such order as it considers proper in order to enforce compliance '
          'with the requirement.')),
    rule('EI-88-12A', '88(12)(a)', '88', 'power', 'the person inspecting, auditing, examining or receiving the document, or a CRA officer', 'May make or cause copies of a document inspected, audited, examined or provided under this section.',
         conditions=['document was inspected, audited, examined or provided under section 88'],
         quote=('the person by whom it is inspected, audited, or examined or to whom it is provided, or any officer of the '
          'Canada Revenue Agency, may make one or more copies, or have them made; and'),
         def_links=['EI-2-DOCUMENTS']),
    rule('EI-88-12B', '88(12)(b)', '88', 'definition', 'the Act', 'A document appearing to be certified by the Minister or an authorized person as a copy made under subsection (12) is evidence of the original’s nature and contents and has the same probative force as the original would have if proved in the ordinary way.',
         quote=('any document appearing to be certified by the Minister or an authorized person to be a copy made under '
          'this subsection is evidence of the nature and content of the original document and has the same probative '
          'force as the original document would have if it were proven in the ordinary way.'),
         def_links=['EI-81-MIN', 'EI-81-AP', 'EI-2-DOCUMENTS']),
    rule('EI-88-13A', '88(13)', '88', 'prohibition', 'every person', 'Do not hinder, molest or interfere with an authorized action under this section, or prevent or attempt to prevent it.',
         quote=('No person shall hinder, molest or interfere with any person doing anything that the person is authorized '
          'to do by or under this section or prevent or attempt to prevent any person from doing any such thing')),
    rule('EI-88-13B', '88(13)', '88', 'duty', 'every person', 'Do everything required under this section unless unable to do so, notwithstanding other Acts or law.',
         overrides=[{'kind': 'notwithstanding',
           'target': 'any other Act or law',
           'words': 'notwithstanding any other Act or law',
           'note': ''}],
         quote='every person shall, unless the person is unable to do so, do everything required by or under this section.'),
    rule('EI-2-COMMISSION', '2(1)', '2', 'definition', 'the Act', 'Commission is the Canada Employment Insurance Commission.',
         quote='Commission means the Canada Employment Insurance Commission;'),
    rule('EI-2-MIN', '2(1)', '2', 'definition', 'the Act', 'Minister generally means the Minister of Employment and Social Development, but not in Parts IV or VII. The Part IV definition is in section 81.',
         quote='Minister means the Minister of Employment and Social Development, except in Parts IV and VII;'),
    rule('EI-2-PROVLAW', '2(1)', '2', 'definition', 'the Act', 'Provincial law means provisions of a provincial Act authorizing or entitling someone to benefits under a plan made by or under that Act.',
         quote=('provincial law means the provisions of any Act of the legislature of a province authorizing, or entitling '
          'a person to, the payment of benefits under a plan established by or under that Act;')),
    rule('EI-2-SPECIAL', '2(1)', '2', 'definition', 'the Act', 'Special benefits are benefits paid for the reasons in subsections 12(3) or 152.14(1); those substantive reasons are outside this slice.',
         quote='special benefits means benefits paid for any reason mentioned in subsection 12(3) or 152.14(1);',
         def_links=['EI-2-BENEFITS']),
    rule('EI-65-21', '65.21', '65.21', 'definition', 'the Act', 'For Part III, the actuary is the Fellow of the Canadian Institute of Actuaries whom the Commission engages under subsection 28(4) of the Department of Employment and Social Development Act, an external provision.',
         quote=('the Fellow of the Canadian Institute of Actuaries whose services are engaged by the Commission under '
          'subsection 28(4) of the Department of Employment and Social Development Act'),
         def_links=['EI-2-COMMISSION']),
    rule('EI-66-1', '66(1)', '66', 'duty', 'the Canada Employment Insurance Commission', 'Set the annual premium rate to generate just enough revenue that all credits and charges to the EI Operating Account after December 31, 2008 balance by the end of seven years beginning with that year, subject to the annual change cap and the Governor in Council’s alternate setting powers. This actuarial target is stated, not a typed forecast calculation.',
         overrides=[{'kind': 'subjectTo', 'target': '66(7)', 'words': 'Subject to subsection (7) and section 66.32', 'note': ''},
          {'kind': 'subjectTo',
           'target': '66.32(1)(a)',
           'words': 'Subject to subsection (7) and section 66.32',
           'note': ''},
          {'kind': 'subjectTo',
           'target': '66.32(1)(b)',
           'words': 'Subject to subsection (7) and section 66.32',
           'note': ''}],
         quote=('Subject to subsection (7) and section 66.32, the Commission shall set the premium rate for each year in '
          'order to generate just enough premium revenue to ensure that, at the end of the seven-year period that '
          'commences at the beginning of that year, the total of the amounts credited to the Employment Insurance '
          'Operating Account after December 31, 2008 is equal to the total of the amounts charged to that Account '
          'after that date.'),
         amounts=[('forecast_horizon_years', 7, 1)],
         def_links=['EI-2-COMMISSION', 'EI-2-YEAR']),
    rule('EI-66-2A', '66(2)(a)', '66', 'duty', 'the Canada Employment Insurance Commission', 'Base the premium rate on the information supplied under sections 66.1 and 66.2.',
         quote='the information provided under sections 66.1 and 66.2;',
         def_links=['EI-2-COMMISSION']),
    rule('EI-66-2B', '66(2)(b)', '66', 'duty', 'the Canada Employment Insurance Commission', 'Base the premium rate on the actuary’s report under section 66.3 for that year.',
         quote='the actuary’s report provided under section 66.3 for that year;',
         def_links=['EI-2-COMMISSION', 'EI-65-21', 'EI-2-YEAR']),
    rule('EI-66-2D', '66(2)(d)', '66', 'duty', 'the Canada Employment Insurance Commission', 'Base the premium rate on regulations under section 69.',
         quote='any regulations made under section 69;',
         def_links=['EI-2-COMMISSION']),
    rule('EI-66-2E', '66(2)(e)', '66', 'duty', 'the Canada Employment Insurance Commission', 'Base the premium rate on changes the Minister announced by July 22 in a year to payments under paragraphs 77(1)(a), (b) or (c) for the following year.',
         quote=('any changes, announced by the Minister on or before July 22 in a year, to payments to be made under '
          'paragraph 77(1)(a), (b) or (c) during the following year; and'),
         def_links=['EI-2-COMMISSION', 'EI-2-MIN', 'EI-2-YEAR']),
    rule('EI-66-2F', '66(2)(f)', '66', 'duty', 'the Canada Employment Insurance Commission', 'Base the premium rate on any other information the Commission considers relevant.',
         quote='any other information that the Commission considers relevant.',
         def_links=['EI-2-COMMISSION']),
    rule('EI-66-7', '66(7)', '66', 'prohibition', 'the Canada Employment Insurance Commission', 'Do not change the Commission’s premium rate by more than 0.05 percentage points from one year to the next unless the permitted maximum is changed under subsection (8). Subsection 66.32(2) excludes Governor in Council rate setting under 66.32(1).',
         quote=('The premium rate may not be increased or decreased by more than five one-hundredths of one per cent '
          '(0.05%) from one year to the next.'),
         amounts=[('maximum_change_as_decimal_fraction', 1, 2000)],
         def_links=['EI-2-YEAR', 'EI-2-COMMISSION']),
    rule('EI-66-8', '66(8)', '66', 'power', 'the Governor in Council', 'On the joint recommendation of the Minister and Minister of Finance, may change the maximum year-to-year rate change in subsection (7) if considered in the public interest.',
         conditions=['joint recommendation', 'Governor in Council considers the change in the public interest'],
         quote=('On the joint recommendation of the Minister and the Minister of Finance, the Governor in Council may '
          'change the maximum percentage referred to in subsection (7) by which the premium rate may be increased or '
          'decreased from one year to the next, if the Governor in Council considers it to be in the public interest.'),
         def_links=['EI-2-MIN', 'EI-2-YEAR']),
    rule('EI-66-9', '66(9)', '66', 'duty', 'the Canada Employment Insurance Commission', 'Set the next year’s premium rate no later than September 14.',
         quote='On or before September 14 in a year, the Commission shall set the premium rate for the following year.',
         def_links=['EI-2-COMMISSION', 'EI-2-YEAR']),
    rule('EI-66-1-1A', '66.1(1)(a)', '66.1', 'duty', 'the Minister of Employment and Social Development', 'Provide the actuary and Commission by July 22 with where a paragraph 66(2)(e) announcement was made, the forecast change to relevant paragraph 77(1)(a), (b) or (c) payments for each of the following seven years.',
         quote=('if the Minister has made an announcement referred to in paragraph 66(2)(e), the forecast change in the '
          'amount of the payments to be made during each of the following seven years under paragraph 77(1)(a), (b) '
          'or (c), as the case may be;'),
         amounts=[('forecast_horizon_years', 7, 1)],
         def_links=['EI-2-MIN', 'EI-65-21', 'EI-2-COMMISSION', 'EI-2-YEAR']),
    rule('EI-66-1-1B', '66.1(1)(b)', '66.1', 'duty', 'the Minister of Employment and Social Development', 'Provide the actuary and Commission by July 22 with the forecast costs under paragraphs 77(1)(d), (d.1) and (g) for each of the following seven years, including any forecast change caused by changes in paragraph (a) payments.',
         quote=('the forecast costs to be paid under paragraphs 77(1)(d), (d.1) and (g) during each of the following seven '
          'years, including any forecast change in those costs resulting from any change to the payments referred to '
          'in paragraph (a);'),
         amounts=[('forecast_horizon_years', 7, 1)],
         def_links=['EI-2-MIN', 'EI-65-21', 'EI-2-COMMISSION', 'EI-2-YEAR']),
    rule('EI-66-1-1C', '66.1(1)(c)', '66.1', 'duty', 'the Minister of Employment and Social Development', 'Provide the actuary and Commission by July 22 with the total Employment Insurance Operating Account charges as of the last day of the most recent month whose total the Minister knows.',
         quote=('the total of the amounts charged to the Employment Insurance Operating Account as of the last day of the '
          'most recent month for which that total is known by the Minister; and'),
         def_links=['EI-2-MIN', 'EI-65-21', 'EI-2-COMMISSION']),
    rule('EI-66-1-1D', '66.1(1)(d)', '66.1', 'duty', 'the Minister of Employment and Social Development', 'Provide the actuary and Commission by July 22 with any prescribed information.',
         quote='any prescribed information.',
         def_links=['EI-2-MIN', 'EI-65-21', 'EI-2-COMMISSION', 'EI-2-PRESCRIBED']),
    rule('EI-66-1-2', '66.1(2)', '66.1', 'power', 'the Governor in Council', 'On the Minister’s recommendation, may make regulations prescribing the information in paragraph (1)(d).',
         quote=('On the recommendation of the Minister, the Governor in Council may make regulations prescribing '
          'information referred to in paragraph (1)(d).'),
         def_links=['EI-2-MIN', 'EI-2-PRESCRIBED']),
    rule('EI-66-2-1A', '66.2(1)(a)', '66.2', 'duty', 'the Minister of Finance', 'Provide the actuary and Commission by July 22 with the latest available forecasts of economic variables relevant to next year’s rate under section 66.',
         quote=('the most current available forecast values of the economic variables that are relevant to the '
          'determination under section 66 of a premium rate for the following year;'),
         def_links=['EI-65-21', 'EI-2-COMMISSION', 'EI-2-YEAR']),
    rule('EI-66-2-1B', '66.2(1)(b)', '66.2', 'duty', 'the Minister of Finance', 'Provide the actuary and Commission by July 22 with the forecasts under subparagraphs 77.1(a)(i) and (ii) and the estimate under subparagraph 77.1(a)(iii).',
         quote=('the amounts forecast under subparagraphs 77.1(a)(i) and (ii) and the total estimated under subparagraph '
          '77.1(a)(iii); and'),
         def_links=['EI-65-21', 'EI-2-COMMISSION']),
    rule('EI-66-2-1C', '66.2(1)(c)', '66.2', 'duty', 'the Minister of Finance', 'Provide the actuary and Commission by July 22 with any prescribed information.',
         quote='any prescribed information.',
         def_links=['EI-65-21', 'EI-2-COMMISSION', 'EI-2-PRESCRIBED']),
    rule('EI-66-2-2', '66.2(2)', '66.2', 'power', 'the Governor in Council', 'On the Minister of Finance’s recommendation, may make regulations prescribing the information in paragraph (1)(c).',
         quote=('On the recommendation of the Minister of Finance, the Governor in Council may make regulations prescribing '
          'information referred to in paragraph (1)(c).'),
         def_links=['EI-2-PRESCRIBED']),
    rule('EI-66-3', '66.3', '66.3', 'duty', 'the Part III actuary', 'Prepare forecasts and estimates for sections 4, 66 and 69 and give the Commission the required report by August 22.',
         quote=('The actuary shall prepare actuarial forecasts and estimates for the purposes of sections 4, 66 and 69 and '
          'shall, on or before August 22 in a year, provide the Commission with a report that sets out'),
         def_links=['EI-65-21', 'EI-2-COMMISSION', 'EI-2-YEAR']),
    rule('EI-66-3A', '66.3(a)', '66.3', 'duty', 'the Part III actuary', 'Include next year’s forecast premium rate and detailed supporting analysis in the report.',
         quote='the forecast premium rate for the following year and a detailed analysis in support of the forecast;',
         def_links=['EI-65-21', 'EI-2-YEAR']),
    rule('EI-66-3B', '66.3(b)', '66.3', 'duty', 'the Part III actuary', 'Include the calculations under sections 4 and 69 in the report.',
         quote='the calculations performed for the purposes of sections 4 and 69;',
         def_links=['EI-65-21']),
    rule('EI-66-3C', '66.3(c)', '66.3', 'duty', 'the Part III actuary', 'Include the information provided under section 66.1 in the report.',
         quote='the information provided under section 66.1; and',
         def_links=['EI-65-21']),
    rule('EI-66-3D', '66.3(d)', '66.3', 'duty', 'the Part III actuary', 'Include the source data, actuarial and economic assumptions and methodology in the report.',
         quote='the source of the data, the actuarial and economic assumptions and the actuarial methodology used.',
         def_links=['EI-65-21']),
    rule('EI-66-31-1', '66.31(1)', '66.31', 'duty', 'the Canada Employment Insurance Commission', 'By August 31 provide the Minister and Minister of Finance the actuary’s section 66.3 report and a summary.',
         quote=('The Commission shall, on or before August 31 in a year, provide the Minister and the Minister of Finance '
          'with the report referred to in section 66.3 and a summary of that report.'),
         def_links=['EI-2-COMMISSION', 'EI-2-MIN', 'EI-2-YEAR', 'EI-65-21']),
    rule('EI-66-31-2', '66.31(2)', '66.31', 'duty', 'the Canada Employment Insurance Commission', 'Make the report and its summary available to the public on the day a premium rate is set under section 66 or 66.32.',
         quote=('The Commission shall, on the day on which a premium rate is set under section 66 or 66.32, make available '
          'to the public the report and its summary.'),
         def_links=['EI-2-COMMISSION']),
    rule('EI-66-31-3', '66.31(3)', '66.31', 'duty', 'the Minister of Employment and Social Development', 'After rate setting, cause the report and summary to be laid before each House within that House’s next 10 sitting days.',
         quote=('After a premium rate is set, the Minister shall cause the report and its summary to be laid before each '
          'House of Parliament on any of the next 10 days during which that House is sitting.'),
         amounts=[('parliament_sitting_days', 10, 1)],
         def_links=['EI-2-MIN']),
    rule('EI-66-32-1A', '66.32(1)(a)', '66.32', 'power', 'the Governor in Council', 'On the ministers’ joint recommendation, by September 30 may substitute a different rate for the next year if considered in the public interest.',
         conditions=['joint recommendation of the Minister and Minister of Finance', 'by September 30',
          'Governor in Council considers substitution in public interest', 'Commission has set a section 66 rate'],
         quote=('if the Governor in Council considers it to be in the public interest, substitute a premium rate for the '
          'following year that is different from the one set by the Commission under section 66; or'),
         def_links=['EI-2-MIN', 'EI-2-YEAR', 'EI-2-COMMISSION']),
    rule('EI-66-32-1B', '66.32(1)(b)', '66.32', 'power', 'the Governor in Council', 'On the ministers’ joint recommendation, by September 30 may set next year’s rate if the Commission did not set it under section 66 by September 14.',
         conditions=['joint recommendation of the Minister and Minister of Finance', 'by September 30',
          'section 66 rate not set by September 14'],
         quote=('if the Commission has not set a premium rate under that section by September 14 in the year, set one for '
          'the following year.'),
         def_links=['EI-2-MIN', 'EI-2-COMMISSION', 'EI-2-YEAR']),
    rule('EI-66-32-2', '66.32(2)', '66.32', 'exemption', 'the Act', 'The section 66(7) maximum rate change does not apply to Governor in Council rate setting under subsection (1).',
         overrides=[{'kind': 'exception', 'target': '66(7)', 'words': 'Subsection 66(7) does not apply', 'note': ''}],
         quote='Subsection 66(7) does not apply to the setting of the premium rate under subsection (1).'),
    rule('EI-66-4', '66.4', '66.4', 'definition', 'the Act', 'Round a calculated fractional-percent rate under section 66 or 66.32 to the nearest one hundredth of one percent, with ties rounded up. The rounding rule is recorded in prose because Expr does not support rounding.',
         quote=('If the calculation of a premium rate under section 66 or 66.32 results in a rate that includes a fraction '
          'of one per cent, the resulting percentage is to be rounded to the nearest one hundredth of one per cent '
          'or, if the resulting percentage is equidistant from two one-hundredths of one percent, to the higher of '
          'them.'),
         amounts=[('rounding_step_as_decimal_fraction', 1, 10000)]),
    rule('EI-66-5', '66.5', '66.5', 'duty', 'the Canada Employment Insurance Commission', 'Publish the premium rate in Part I of the Canada Gazette as soon as possible after it is set under section 66 or 66.32.',
         quote=('As soon as possible after a premium rate is set under section 66 or 66.32, the Commission shall publish it '
          'in Part I of the'),
         def_links=['EI-2-COMMISSION']),
    rule('EI-66-6', '66.6', '66.6', 'exemption', 'the Act', 'For greater certainty, the Service Fees Act does not apply to premium rates under sections 66 and 66.32 or premiums under sections 67 and 68.',
         overrides=[{'kind': 'forGreaterCertainty', 'target': 'Service Fees Act', 'words': 'For greater certainty', 'note': ''},
          {'kind': 'exception',
           'target': 'Service Fees Act',
           'words': 'the Service Fees Act does not apply',
           'note': ''}],
         quote=('For greater certainty, the Service Fees Act does not apply in respect of the premium rate set under '
          'section 66 or 66.32 or the premiums determined under sections 67 and 68.')),
    rule('EI-72-A', '72(a)', '72', 'duty', 'the authority administering the funds', 'Pay into the Consolidated Revenue Fund amounts received under Parts I and III to IX on account of premiums, fines, penalties, interest, repayment of overpaid benefits or benefit repayments.',
         quote=('all amounts received under Parts I and III to IX, as or on account of premiums, fines, penalties, '
          'interest, repayment of overpaid benefits and benefit repayment;'),
         def_links=['EI-2-OVERPAY']),
    rule('EI-72-B', '72(b)', '72', 'duty', 'the authority administering the funds', 'Pay into the Consolidated Revenue Fund amounts the Commission collects for services to other government departments or agencies or the public.',
         quote=('all amounts collected by the Commission for services rendered to other government departments or agencies '
          'or to the public; and'),
         def_links=['EI-2-COMMISSION']),
    rule('EI-72-C', '72(c)', '72', 'duty', 'the authority administering the funds', 'Pay into the Consolidated Revenue Fund amounts received for principal or interest on Commission Part II loans or repayments of its overpayments under that Part.',
         quote=('all amounts received on account of principal or interest on loans made by the Commission under Part II or '
          'as repayment of overpayments made by the Commission under that Part.'),
         def_links=['EI-2-COMMISSION']),
    rule('EI-73-A', '73(a)', '73', 'duty', 'the authority administering the funds', 'Credit the Employment Insurance Operating Account and charge the Consolidated Revenue Fund each year an amount equal to premiums receivable for that year.',
         quote=('an amount in each year equal to the amount receivable as or on account of premiums payable for that year '
          'under this Act;'),
         def_links=['EI-2-YEAR']),
    rule('EI-73-B', '73(b)', '73', 'duty', 'the authority administering the funds', 'Credit the Employment Insurance Operating Account and charge the Consolidated Revenue Fund other amounts Parliament appropriated from the Consolidated Revenue Fund for a purpose related to employment insurance and administered by the Commission.',
         quote=('any other amounts provided out of the Consolidated Revenue Fund appropriated by Parliament for any purpose '
          'related to employment insurance and administered by the Commission; and'),
         def_links=['EI-2-COMMISSION']),
    rule('EI-73-C', '73(c)', '73', 'duty', 'the authority administering the funds', 'Credit the Employment Insurance Operating Account and charge the Consolidated Revenue Fund an amount equal to benefit repayments receivable under Part VII.',
         quote='an amount equal to all benefit repayments receivable under Part VII.'),
    rule('EI-73-1', '73.1', '73.1', 'duty', 'the authority administering the funds', 'On August 1, 2010 credit the Employment Insurance Operating Account with the amount the Minister of Finance determines corresponds to the cost of the benefit enhancements in the January 27, 2009 budget. The budget estimated $2.9 billion; that estimate is not itself the credit.',
         quote=('There shall be credited to the Employment Insurance Operating Account on August 1, 2010 the amount '
          'determined by the Minister of Finance that corresponds to the cost of the benefit enhancement measures '
          'under this Act, provided for in the budget tabled in Parliament on January 27, 2009 in which the cost is '
          'estimated to be $2,900,000,000.'),
         amounts=[('budget_cost_estimate_dollars', 2900000000, 1)]),
    rule('EI-74', '74', '74', 'duty', 'the authority administering the funds', 'Credit the Employment Insurance Operating Account and charge the Consolidated Revenue Fund an amount equal to the federal Crown’s employer premiums for persons it employs in insurable employment.',
         quote=('There shall be credited to the Employment Insurance Operating Account and charged to the Consolidated '
          'Revenue Fund an amount equal to the premiums required to be paid by Her Majesty in right of Canada as '
          'employer’s premiums for persons employed in insurable employment by Her Majesty in right of Canada.'),
         def_links=['EI-2-EP', 'EI-2-EMPLOYMENT', 'EI-2-EMPLOYER']),
    rule('EI-75-A', '75(a)', '75', 'duty', 'the authority administering the funds', 'Credit the Employment Insurance Operating Account with Consolidated Revenue Fund receipts for penalties imposed under sections 38, 39 or 65.1 and repayments of overpaid benefits, except interest and penalties on benefit repayment.',
         quote=('received as or on account of penalties imposed under section 38, 39 or 65.1 and repayments of overpaid '
          'benefits, except interest and penalties on benefit repayment;'),
         def_links=['EI-2-OVERPAY']),
    rule('EI-75-B', '75(b)', '75', 'duty', 'the authority administering the funds', 'Credit the Employment Insurance Operating Account with Consolidated Revenue Fund receipts for Commission receipts for services to other departments or agencies or the public.',
         quote=('collected by the Commission for services rendered to other government departments or agencies or to the '
          'public;'),
         def_links=['EI-2-COMMISSION']),
    rule('EI-75-C', '75(c)', '75', 'duty', 'the authority administering the funds', 'Credit the Employment Insurance Operating Account with Consolidated Revenue Fund receipts for principal or interest receipts for Commission loans under Part II.',
         quote='received on account of principal or interest on loans made by the Commission under Part II;',
         def_links=['EI-2-COMMISSION']),
    rule('EI-75-D', '75(d)', '75', 'duty', 'the authority administering the funds', 'Credit the Employment Insurance Operating Account with Consolidated Revenue Fund receipts for repayments of Commission overpayments under section 61 for employment support measures under Part II.',
         quote=('received as repayments of overpayments by the Commission under section 61 for employment support measures '
          'authorized by Part II;'),
         def_links=['EI-2-COMMISSION', 'EI-2-SUPPORT']),
    rule('EI-75-E', '75(e)', '75', 'duty', 'the authority administering the funds', 'Credit the Employment Insurance Operating Account with Consolidated Revenue Fund receipts for repayments of Commission overpayments under section 63 agreements.',
         quote='received as repayments of overpayments by the Commission under agreements entered into under section 63; or',
         def_links=['EI-2-COMMISSION']),
    rule('EI-75-F', '75(f)', '75', 'duty', 'the authority administering the funds', 'Credit the Employment Insurance Operating Account with Consolidated Revenue Fund receipts for interest received under section 80.1.',
         quote='received as interest under section 80.1.'),
    rule('EI-77-1A', '77(1)(a)', '77', 'duty', 'the authority administering the funds', 'Pay out of the Consolidated Revenue Fund and charge to the Employment Insurance Operating Account amounts paid as or on account of benefits under this Act.',
         quote='all amounts paid as or on account of benefits under this Act;',
         def_links=['EI-2-BENEFITS']),
    rule('EI-77-1B', '77(1)(b)', '77', 'duty', 'the authority administering the funds', 'Pay out of the Consolidated Revenue Fund and charge to the Employment Insurance Operating Account section 61 employment support payments.',
         quote='all amounts paid under section 61 for employment support measures;',
         def_links=['EI-2-SUPPORT']),
    rule('EI-77-1C', '77(1)(c)', '77', 'duty', 'the authority administering the funds', 'Pay out of the Consolidated Revenue Fund and charge to the Employment Insurance Operating Account payments under paragraph 63(1)(a).',
         quote='all amounts paid under paragraph 63(1)(a);'),
    rule('EI-77-1D', '77(1)(d)', '77', 'duty', 'the authority administering the funds', 'Pay out of the Consolidated Revenue Fund and charge to the Employment Insurance Operating Account costs of administering this Act, including administration fees or costs paid under section 62 or paragraph 63(1)(b).',
         quote=('the costs of administering this Act, including administration fees or costs paid under section 62 or '
          'paragraph 63(1)(b);')),
    rule('EI-77-1D-1', '77(1)(d.1)', '77', 'duty', 'the authority administering the funds', 'Pay out of the Consolidated Revenue Fund and charge to the Employment Insurance Operating Account costs of administering Department of Employment and Social Development Act sections 28.1 and 28.2.',
         quote='the costs of administering sections 28.1 and 28.2 of the Department of Employment and Social Development Act'),
    rule('EI-77-1G', '77(1)(g)', '77', 'duty', 'the authority administering the funds', 'Pay out of the Consolidated Revenue Fund and charge to the Employment Insurance Operating Account the costs of administering Part 5 of the Department of Employment and Social Development Act for appeals concerning this Act.',
         quote=('the costs of administering Part 5 of the Department of Employment and Social Development Act in respect of '
          'appeals respecting this Act.')),
    rule('EI-77-2A', '77(2)', '77', 'duty', 'the Commission issuing and paying special warrants', 'Despite the Financial Administration Act, amounts under paragraph 77(1)(a) must be paid by special warrants drawn on the Receiver General and issued by the Commission electronically or bearing printed signatures of its Chairperson and Vice-Chairperson.',
         overrides=[{'kind': 'notwithstanding',
           'target': 'Financial Administration Act',
           'words': 'Notwithstanding the Financial Administration Act',
           'note': ''}],
         quote='amounts mentioned in paragraph (1)(a) shall be paid by special warrants drawn on the Receiver General',
         def_links=['EI-2-COMMISSION']),
    rule('EI-77-2B', '77(2)', '77', 'permission', 'the Commission issuing and paying special warrants', 'Amounts under paragraphs 77(1)(b) and (c) may be paid by the special warrants described in subsection (2).',
         overrides=[{'kind': 'notwithstanding',
           'target': 'Financial Administration Act',
           'words': 'Notwithstanding the Financial Administration Act',
           'note': 'textual scope or condition'}],
         quote='amounts mentioned in paragraphs (1)(b) and (c) may be paid by the special warrants.',
         def_links=['EI-2-COMMISSION']),
    rule('EI-77-3', '77(3)', '77', 'definition', 'the Act', 'Special warrants are negotiable without charge at any financial institution in Canada.',
         quote='The special warrants are negotiable without charge at any financial institution in Canada.'),
    rule('EI-77-1AI', '77.1(a)(i)', '77.1', 'duty', 'the Minister of Finance', 'By July 22, forecast the credits to the Employment Insurance Operating Account under sections 73 to 75 during the year.',
         quote=('forecast the amount to be credited to the Employment Insurance Operating Account under sections 73 to 75 '
          'during the year,'),
         def_links=['EI-2-YEAR']),
    rule('EI-77-1AII', '77.1(a)(ii)', '77.1', 'duty', 'the Minister of Finance', 'By July 22, forecast the charges to that Account under subsection 77(1) during the year using, among other things, the Minister’s information.',
         quote=('forecast the amount to be charged, during the year, to that Account under subsection 77(1) based on, among '
          'other things, information provided by the Minister, and'),
         def_links=['EI-2-YEAR', 'EI-2-MIN']),
    rule('EI-77-1AIII', '77.1(a)(iii)', '77.1', 'duty', 'the Minister of Finance', 'By July 22, estimate the Account’s total credits as at December 31 of the immediately preceding year.',
         quote=('estimate the total, at December 31 of the immediately preceding year, of the amounts credited to that '
          'Account; and'),
         def_links=['EI-2-YEAR']),
    rule('EI-77-01B', '77.1(b)', '77.1', 'duty', 'the Minister of Employment and Social Development', 'By July 22, estimate the Account’s total charges as at December 31 of the immediately preceding year.',
         quote=('the Minister shall estimate the total, at December 31 of the immediately preceding year, of the amounts '
          'charged to that Account.'),
         def_links=['EI-2-MIN', 'EI-2-YEAR']),
    rule('EI-78', '78', '78', 'prohibition', 'the Commission', 'Total fiscal-year payments under section 61 and paragraph 63(1)(a) charged to the Employment Insurance Operating Account under Part III must not exceed 0.8% of insurable earnings on which a prescribed subsection 82(1) employee-premium deduction is made that year, as estimated by the Commission and stated in the Main Estimates.',
         conditions=['combine section 61 and paragraph 63(1)(a) payments charged under this Part',
          'base is qualifying insurable earnings as estimated by the Commission and in the Main Estimates'],
         quote=('The total amount that may be paid out by the Commission under section 61 and paragraph 63(1)(a) and '
          'charged to the Employment Insurance Operating Account under this Part in a fiscal year must not exceed '
          '0.8% of the insurable earnings of all insured persons from which the prescribed amount is deducted under '
          'subsection 82(1) in that year as or on account of employee’s premiums, as estimated by the Commission and '
          'set out in the Main Estimates tabled in Parliament.'),
         formula={'rate': ['8/1000', {'var': 'estimatedDeductedInsurableEarnings'}]},
         amounts=[('fiscal_year_ceiling_rate', 8, 1000)],
         def_links=['EI-2-COMMISSION', 'EI-2-IE', 'EI-2-INSURED', 'EI-2-PRESCRIBED', 'EI-2-WP']),
    rule('EI-79-A', '79(a)', '79', 'duty', 'the Minister of Employment and Social Development', 'With the Finance Minister’s concurrence, submit for Treasury Board approval a plan estimating Part II payments for each fiscal year.',
         quote=('submit to the Treasury Board for approval a plan for each fiscal year estimating the amounts to be paid '
          'for that year under Part II; and'),
         def_links=['EI-2-MIN']),
    rule('EI-79-B', '79(b)', '79', 'duty', 'the Minister of Employment and Social Development', 'With the Finance Minister’s concurrence, have the plan included in the fiscal year’s Main Estimates tabled in Parliament.',
         quote='have the plan included in the Main Estimates tabled in Parliament for the fiscal year.',
         def_links=['EI-2-MIN']),
    rule('EI-80-1-1A', '80.1(1)(a)', '80.1', 'power', 'the Commission', 'With Governor in Council approval, may prescribe interest rates or their calculation for interest on amounts owed to the Crown under this Act, other than Parts IV and VII.',
         quote='rates of interest, or the manner of calculating rates of interest, payable;',
         def_links=['EI-2-COMMISSION', 'EI-2-PRESCRIBED']),
    rule('EI-80-1-1B', '80.1(1)(b)', '80.1', 'power', 'the Commission', 'With Governor in Council approval, may prescribe conditions for imposition and payment of interest for interest on amounts owed to the Crown under this Act, other than Parts IV and VII.',
         quote='terms and conditions for the imposition and payment of interest; and',
         def_links=['EI-2-COMMISSION', 'EI-2-PRESCRIBED']),
    rule('EI-80-1-1C', '80.1(1)(c)', '80.1', 'power', 'the Commission', 'With Governor in Council approval, may prescribe conditions under which the Commission may waive, reduce or write off the interest for interest on amounts owed to the Crown under this Act, other than Parts IV and VII.',
         quote='terms and conditions under which the Commission may waive, reduce or write off the interest payable.',
         def_links=['EI-2-COMMISSION', 'EI-2-PRESCRIBED']),
    rule('EI-80-1-2', '80.1(2)', '80.1', 'definition', 'the Act', 'Interest under section 80.1 is a Crown debt recoverable in Federal Court, another competent court or an authorized manner, including the recovery procedures that subsection 47(2) and section 126 provide for amounts owing under Part I. The reference imports the method, not a requirement that this interest itself be a Part I debt.',
         quote=('Interest payable under this section is a debt due to Her Majesty and may be recovered in the Federal Court '
          'or any other court of competent jurisdiction or in any other manner provided by this Act, including the '
          'manner in which an amount owing under Part I may be recovered under subsection 47(2) or section 126.')),
    rule('EI-80-1-3', '80.1(3)', '80.1', 'prohibition', 'a person recovering interest', 'Do not recover section 80.1 interest more than 72 months after the day liability arose.',
         quote=('No interest due under this section may be recovered more than 72 months after the day on which the '
          'liability to pay it arose.'),
         amounts=[('recovery_limit_months', 72, 1)]),
    rule('EI-80-1-4', '80.1(4)', '80.1', 'exemption', 'the Act', 'Financial Administration Act section 155.1 does not apply to Crown debts under this Act other than Parts IV and VII.',
         overrides=[{'kind': 'exception',
           'target': 'Financial Administration Act section 155.1',
           'words': 'does not apply in relation to amounts owing to Her Majesty under this Act',
           'note': ''}],
         quote='does not apply in relation to amounts owing to Her Majesty under this Act, other than Parts IV and VII.'),
    rule('EI-94', '94', '94', 'saving', 'the Act', 'Sections 90 to 93 do not restrict the Minister’s own-initiative decisions under Part IV or VII or assessments after the date in subsection 90(2). This preserves those powers, not an exemption from other assessment limits.',
         overrides=[{'kind': 'exception',
           'target': 'Minister’s own-initiative decisions and assessments',
           'words': 'Nothing in sections 90 to 93 restricts the authority of the Minister',
           'note': 'saving of specified own-initiative authority'}],
         quote=('Nothing in sections 90 to 93 restricts the authority of the Minister to make a decision under this Part or '
          'Part VII on the Minister’s own initiative or to make an assessment after the date mentioned in subsection '
          '90(2).'),
         def_links=['EI-81-MIN', 'EI-85-1B']),
    rule('EI-95', '95', '95', 'definition', 'the Act', 'An employee’s overpayment is the total employee premiums deducted during a year on the person’s insurable earnings above the maximum yearly insurable earnings. This defines the overpayment, not the refund procedure.',
         quote=('The total amount of any employee’s premiums deducted during a year from the insurable earnings of a person '
          'in excess of the maximum yearly insurable earnings is an overpayment made by the person.'),
         def_links=['EI-2-WP', 'EI-2-IE', 'EI-2-YEAR']),
    rule('EI-97-1A', '97(1)', '97', 'duty', 'the Minister of National Revenue', 'Administer Part IV, s. 5, ss. 152.01(2) and (3), ss. 152.21 to 152.3, and regulations under ss. 5, 55, 152.26 and 152.28.',
         quote=('The Minister shall administer this Part, section 5, subsections 152.01(2) and (3) and sections 152.21 to '
          '152.3 and any regulations made under sections 5, 55, 152.26 and 152.28'),
         def_links=['EI-81-MIN']),
    rule('EI-97-1B', '97(1)', '97', 'power', 'the Commissioner of Revenue', 'May exercise all the Minister’s powers and perform all the Minister’s duties under Parts IV and VII.1.',
         quote=('the Commissioner of Revenue may exercise all the powers and perform all the duties of the Minister under '
          'this Part and Part VII.1.'),
         def_links=['EI-81-MIN']),
    rule('EI-97-2', '97(2)', '97', 'power', 'a designated officer or employee', 'In the course of the specified employment, a Minister-designated officer or employee may administer oaths and take or receive affidavits, declarations and solemn affirmations for administration or enforcement of the Act or regulations, with the matching commissioner powers.',
         conditions=['designated for the purpose by the Minister',
          'employment concerns Part IV, s. 5, ss. 152.01(2) or (3), ss. 152.21 to 152.3, or regulations under ss. 5, '
          '55, 152.26 or 152.28',
          'act in the course of that employment for the specified statutory purposes'],
         quote='administer oaths and take and receive affidavits, declarations and solemn affirmations',
         def_links=['EI-81-MIN', 'EI-2-AFFIDAVIT']),
    rule('EI-98-1', '98(1)', '98', 'definition', 'the Act', 'Apply Income Tax Act section 223 with necessary modifications to unpaid amounts or unpaid portions of amounts payable under Part IV; its procedures are external and not encoded.',
         quote=('in relation to amounts payable under this Part that have not been paid and to any parts of amounts payable '
          'under this Part that have not been paid.')),
    rule('EI-98-2A', '98(2)(a)', '98', 'applicationGate', 'the Act', 'Subject to subsection (3), subsection (1) applies to certificates the Minister of National Revenue makes under subsection (1) and certificates under section 79 of the Unemployment Insurance Act, 1971. French expressly attaches the date after January 1, 1972 to the historical certificates made by that Minister; the coordinated English wording leaves timing for the first branch open.',
         conditions=['certificate made by the Minister of National Revenue under subsection (1), or is a historical section 79 '
          'certificate under the Unemployment Insurance Act, 1971',
          'the French after-January-1-1972 date qualification applies to the historical branch, while its effect on '
          'the first branch in English is left open'],
         overrides=[{'kind': 'subjectTo', 'target': '98(3)', 'words': 'Subject to subsection (3)', 'note': ''}],
         quote='certificates made by the Minister of National Revenue under subsection (1)',
         def_links=['EI-81-MIN']),
    rule('EI-98-2B', '98(2)(b)', '98', 'applicationGate', 'the Act', 'Subsection (1) applies to Federal Court documents evidencing those certificates filed, registered or otherwise recorded under provincial law after 1977, subject to the transitional rule in subsection (3).',
         overrides=[{'kind': 'subjectTo', 'target': '98(3)', 'words': 'Subject to subsection (3)', 'note': ''}],
         quote='that were filed, registered or otherwise recorded after 1977 under the laws of a province.',
         def_links=['EI-2-DOCUMENTS']),
    rule('EI-98-3', '98(3)', '98', 'saving', 'the Act', 'For a certificate or document that was the subject of a court action pending on February 10, 1988 or of a court decision on or before that date, former Unemployment Insurance Act, 1971 section 79 as in force immediately before September 13, 1988 continues to apply, displacing the modern certificate regime in this case.',
         conditions=['action was pending in a court on February 10, 1988 or a court decision was given on or before that date'],
         overrides=[{'kind': 'exception',
           'target': 'historical Unemployment Insurance Act, 1971 s. 79 as read immediately before September 13, 1988',
           'words': 'continues to apply with respect to that certificate or document',
           'note': 'saving of the external historical rule; subsection 98(1) is displaced'}],
         quote=('as it read immediately before September 13, 1988, continues to apply with respect to that certificate or '
          'document.'),
         def_links=['EI-2-DOCUMENTS']),
    rule('EI-99', '99', '99', 'definition', 'the Act', 'Apply Income Tax Act ss. 160, 161(11), 220(3.1), 221.1, 224–224.3, 227(9.1), 227(10), 248(7) and 248(11) to all specified premiums, interest, penalties and other amounts under Parts IV and VII.1, with necessary modifications; their operative details are external.',
         quote=('apply to all premiums, interest, penalties and other amounts payable by a person under this Part and Part '
          'VII.1, with the modifications that the circumstances require'),
         def_links=['EI-2-WP', 'EI-2-EMPLOYER', 'EI-2-EP']),
    rule('EI-99-A', '99(a)', '99', 'definition', 'the Act', 'For s. 99, read the reference in Income Tax Act subsection 224(1.2) to subsection 227(10.1) or a similar provision instead as EI Act section 85 or 152.24, as applicable.',
         quote='“subsection 227(10.1) or a similar provision” is to be read as a reference to'),
    rule('EI-99-B', '99(b)', '99', 'definition', 'the Act', 'Income Tax Act subsection 224(1.2) applies to employer, employee and Part VII.1 premiums and related interest, penalties and other amounts, subject to Bankruptcy and Insolvency Act subsections 69(1) and 69.1(1) and Companies’ Creditors Arrangement Act section 11.09.',
         overrides=[{'kind': 'subjectTo',
           'target': 'Bankruptcy and Insolvency Act ss. 69(1), 69.1(1) and Companies’ Creditors Arrangement Act s. '
                     '11.09',
           'words': 'subject to subsections 69(1) and 69.1(1)',
           'note': ''}],
         quote=('applies to employer’s premiums, employee’s premiums, and premiums under Part VII.1, and related interest, '
          'penalties or other amounts'),
         def_links=['EI-2-EP', 'EI-2-WP', 'EI-2-EMPLOYER']),
    rule('EI-100', '100', '100', 'duty', 'a financial institution', 'Accept for deposit, without discount or commission fees, a cheque payable to the Receiver General for Part IV premiums, interest or penalties, whether drawn on the receiving institution or any other Canadian financial institution.',
         quote=('A financial institution shall receive for deposit, without charge for discount or commission, a cheque '
          'made payable to the Receiver General in payment of premiums, interest or penalties imposed by this Part, '
          'whether drawn on the financial institution receiving the cheque or on any other financial institution in '
          'Canada.')),
    rule('EI-101', '101', '101', 'duty', 'a corporation making a Part IV or regulatory document', 'Have the return, certificate or other relevant document signed by the president, secretary or treasurer or another person duly authorized by the board or governing body.',
         quote=('A return, certificate or other document made by a corporation under this Part or the regulations shall be '
          'signed for it by the president, secretary or treasurer of the corporation or by any other officer or '
          'person duly authorized by the board of directors or other governing body of the corporation.'),
         def_links=['EI-2-DOCUMENTS']),
    rule('EI-103-1', '103(1)', '103', 'permission', 'the Commission or a person affected by the Minister’s appeal decision', 'May appeal a s. 91 or 92 decision to the Tax Court within 90 days after communication, or later if the Court grants an extension on an application within a further 90 days after expiry. Tax Court Act and procedural rules apply outside this slice.',
         quote=('within 90 days after the decision is communicated to the Commission or the person, or within such longer '
          'time as the Court allows on application made to it within 90 days after the expiration of those 90 days.'),
         amounts=[('appeal_days', 90, 1), ('extension_application_days_after_expiry', 90, 1)],
         def_links=['EI-81-MIN', 'EI-2-COMMISSION']),
    rule('EI-103-11', '103(1.1)', '103', 'definition', 'the Act', 'Apply Income Tax Act s. 167, excluding paragraph 167(5)(a), with necessary modifications to subsection (1) applications.',
         quote=('applies, with such modifications as the circumstances require, in respect of applications made under '
          'subsection (1).')),
    rule('EI-103-2', '103(2)', '103', 'definition', 'the Act', 'Determine time of communication of a s. 91 or 92 appeal decision according to any rule under Tax Court of Canada Act paragraph 20(1.1)(h.1); that external rule is not encoded.',
         quote='shall be made in accordance with the rule, if any, made under paragraph 20(1.1)(h.1)',
         def_links=['EI-81-MIN', 'EI-2-COMMISSION']),
    rule('EI-103-3A', '103(3)(a)', '103', 'power', 'the Tax Court of Canada', 'May vacate, confirm or vary a section 91 appeal decision or a section 92 appealed assessment.',
         quote=('may vacate, confirm or vary a decision on an appeal under section 91 or an assessment that is the subject '
          'of an appeal under section 92;')),
    rule('EI-103-3B', '103(3)(b)', '103', 'power', 'the Tax Court of Canada', 'On a section 92 appeal, may refer the matter to the Minister for reconsideration and reassessment.',
         quote=('in the case of an appeal under section 92, may refer the matter back to the Minister for reconsideration '
          'and reassessment;'),
         def_links=['EI-81-MIN']),
    rule('EI-103-3C', '103(3)(c)', '103', 'duty', 'the Tax Court of Canada', 'Notify the parties in writing of the appeal decision.',
         quote='shall notify in writing the parties to the appeal of its decision; and'),
    rule('EI-103-3D', '103(3)(d)', '103', 'duty', 'the Tax Court of Canada', 'Give reasons for the decision; reasons need not be written unless the Court considers writing advisable in the case.',
         quote=('give reasons for its decision but, except where the Court deems it advisable in a particular case to give '
          'reasons in writing, the reasons given by it need not be in writing.')),
    rule('EI-104-1', '104(1)', '104', 'power', 'the Tax Court of Canada or the Minister as applicable', 'May decide questions of fact or law necessary for appeals under ss. 91 or 103 or assessment reconsideration under s. 92, and whether someone may be or is affected.',
         quote=('The Tax Court of Canada and the Minister have authority to decide any question of fact or law necessary to '
          'be decided in the course of an appeal under section 91 or 103 or to reconsider an assessment under section '
          '92 and to decide whether a person may be or is affected by the decision or assessment.'),
         def_links=['EI-81-MIN', 'EI-85-1B']),
    rule('EI-104-2', '104(2)', '104', 'definition', 'the Act', 'Tax Court and Minister decisions and authorized s. 90 rulings are final and binding for all purposes of the Act except where it provides otherwise.',
         overrides=[{'kind': 'exception',
           'target': 'exceptions elsewhere in this Act',
           'words': 'Except as otherwise provided in this Act',
           'note': ''}],
         quote=('Except as otherwise provided in this Act, a decision of the Tax Court of Canada or the Minister and a '
          'ruling of an authorized officer under section 90 are final and binding for all purposes of this Act.'),
         def_links=['EI-81-MIN']),
    rule('EI-104-3', '104(3)', '104', 'duty', 'the entity responsible for paying attendance allowances', 'Pay an affected person attending before the Tax Court at its request on an appeal from a Minister decision the Treasury Board-approved travel and other allowances, including lost remunerative time.',
         quote=('If, on an appeal to the Tax Court of Canada from a decision of the Minister, a person affected by the '
          'decision is requested by the Court to attend before it on the consideration of the appeal and so attends, '
          'the person shall be paid such travel and other allowances, including compensation for loss of remunerative '
          'time, as are approved by the Treasury Board.'),
         def_links=['EI-81-MIN']),
    rule('EI-105', '105', '105', 'prohibition', 'a party seeking further appeal or review', 'The Tax Court’s s. 103 decision is final and cannot be appealed or reviewed in any court except for an appeal under the Federal Courts Act, whose procedure is outside this slice.',
         overrides=[{'kind': 'exception',
           'target': 'Federal Courts Act appeal',
           'words': 'except for an appeal under the Federal Courts Act',
           'note': ''}],
         quote='is final and, except for an appeal under the Federal Courts Act'),
    rule('EI-96-1', '96(1)', '96', 'duty', 'the Minister of National Revenue', 'Refund the employee-premium overpayment or premiums paid in a year without insurable employment if the person applies to the Minister in writing within three years after that year.',
         conditions=['employee-premium overpayment or payment in a year without insurable employment',
          'written application within three years after end of year'],
         quote=('If a person has made an overpayment on account of their employee’s premiums, or has made a payment of '
          'employee’s premiums during a year when the person was not employed in insurable employment, the Minister '
          'shall refund to the person the amount of the overpayment or payment if the person applies in writing to '
          'the Minister within three years after the end of that year.'),
         amounts=[('application_years', 3, 1)],
         def_links=['EI-81-MIN', 'EI-2-WP', 'EI-2-YEAR', 'EI-2-EMPLOYMENT', 'EI-95']),
    rule('EI-96-2', '96(2)', '96', 'duty', 'the Minister of National Revenue', 'Refund the excess or unnecessary deduction or payment to the person or employer when an appeal under sections 91, 92 or 103 decides it was excessive or unnecessary and that applicant applies in writing within 30 days after communication.',
         conditions=['appeal decision under section 91, 92 or 103',
          'written application by the person or employer within 30 days after communication to them'],
         quote=('If an amount on account of a premium has been deducted from the remuneration of a person during a year, or '
          'has been paid by an employer with respect to a person employed by the employer during a year, and by a '
          'decision on an appeal under section 91, 92 or 103 it is decided that the amount so deducted or paid '
          'exceeds the amount required to be deducted or paid, or should not have been deducted or paid, the Minister '
          'shall refund the excess amount or the amount that should not have been deducted or paid if the person or '
          'the employer applies in writing to the Minister within 30 days after the decision is communicated to the '
          'person or employer, as the case may be.'),
         amounts=[('application_days_from_decision', 30, 1)],
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-96-3', '96(3)', '96', 'power', 'the Minister of National Revenue', 'Despite Part IV, may refund the excess or unnecessary premium to a person or employer who applies within three years after the year ends and satisfies the Minister that the amount deducted or paid was excessive or unnecessary.',
         conditions=['application within three years after year end',
          'applicant satisfies Minister of excess or unnecessary amount'],
         overrides=[{'kind': 'notwithstanding',
           'target': 'this Part',
           'words': 'Notwithstanding anything in this Part',
           'note': ''}],
         quote=('Notwithstanding anything in this Part, if a person or employer applies to and satisfies the Minister that, '
          'for any year, the amount deducted from the remuneration of the person, or paid by the employer with '
          'respect to a person, as the case may be, is in excess of the amount required to be deducted or paid for '
          'the year, or should not have been deducted or paid, the Minister may refund the excess amount or the '
          'amount that should not have been deducted or paid if the application is made within three years after the '
          'end of that year.'),
         amounts=[('application_years', 3, 1)],
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-96-3-1', '96(3.1)', '96', 'power', 'the Minister of National Revenue', 'May refund the employer an amount remitted but deemed not deducted under section 82.01 if the employer applies within three years after the end of the year it was remitted for.',
         conditions=['amount deemed not deducted under s. 82.01', 'application within three years after end of remittance year'],
         quote=('If an amount remitted by an employer is deemed under section 82.01 not to have been deducted, the Minister '
          'may refund that amount to the employer if the employer applies to the Minister for the refund within three '
          'years after the end of the year for which the amount was remitted.'),
         amounts=[('application_years', 3, 1)],
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-96-4', '96(4)', '96', 'duty', 'the Minister of National Revenue', 'Refund all employee premiums properly deducted by one or more employers for the year if the person’s insurable earnings do not exceed $2,000, subject to the self-employment exception and application rules.',
         conditions=['yearly insurable earnings at most $2,000'],
         quote=('If a person has insurable earnings of not more than $2,000 in a year, the Minister shall refund to the '
          'person the aggregate of all amounts deducted as required from the insurable earnings, whether by one or '
          'more employers, on account of the person’s employee’s premiums for that year.'),
         formula={'var': 'deductedEmployeePremiums'},
         amounts=[('insurable_earnings_ceiling', 2000, 1)],
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-IE', 'EI-2-WP', 'EI-2-YEAR']),
    rule('EI-96-4-1', '96(4.1)', '96', 'prohibition', 'the Minister of National Revenue', 'Do not pay a subsection (4) refund to a person also subject to Part VII.1 as self-employed whose total employment and self-employment earnings under that Part exceed $2,000.',
         conditions=['person is also self-employed under Part VII.1', 'total earnings more than $2,000'],
         overrides=[{'kind': 'exception',
           'target': '96(4)',
           'words': 'No refund shall be made to a person under subsection (4)',
           'note': ''}],
         quote=('No refund shall be made to a person under subsection (4) if the person is also a self-employed person to '
          'whom Part VII.1 applies and the person’s total earnings from insurable employment and from self-employment '
          'calculated in accordance with that Part are more than $2,000 in a year.'),
         amounts=[('combined_earnings_threshold', 2000, 1)],
         def_links=['EI-81-MIN', 'EI-2-YEAR', 'EI-2-EMPLOYMENT']),
    rule('EI-96-5', '96(5)', '96', 'duty', 'the Minister of National Revenue', 'Refund $2,000 less the difference between insurable earnings and aggregate subsection (4) deductions if the person is not self-employed under Part VII.1, insurable earnings are over $2,000 but net earnings are below $2,000, and the resulting refund exceeds $1.',
         conditions=['not self-employed under Part VII.1', 'insurable earnings > $2,000',
          'insurable earnings less subsection (4) deductions < $2,000', 'computed refund > $1'],
         quote=('If a person who is not a self-employed person to whom Part VII.1 applies has insurable earnings of more '
          'than $2,000 in a year, but the insurable earnings minus the aggregate of all deducted amounts mentioned in '
          'subsection (4) are less than $2,000, the Minister shall refund to the person an amount calculated in '
          'accordance with the following formula if that amount is more than $1:'),
         formula={'sub': [{'lit': '2000'},
                  {'sub': [{'var': 'insuredEarningsForRefund'}, {'var': 'deductedEmployeePremiums'}]}]},
         amounts=[('earnings_threshold', 2000, 1), ('strict_refund_floor', 1, 1)],
         def_links=['EI-81-MIN', 'EI-2-IE', 'EI-2-YEAR']),
    rule('EI-96-5-1', '96(5.1)', '96', 'duty', 'the Minister of National Revenue', 'Refund the lesser of employee-premium deductions and $2,000 minus total earnings net of employee deductions and section 152.21 premiums, if the resulting amount exceeds $1. The person must have insurable earnings and Part VII.1 self-employment, with total earnings above $2,000 but net total below $2,000.',
         conditions=['insured earnings and Part VII.1 self-employment', 'total earnings > $2,000',
          'total earnings less all specified premiums < $2,000', 'lesser computed amount > $1'],
         quote=('If a person has insurable earnings and is also a self-employed person to whom Part VII.1 applies and the '
          'person’s total earnings from insurable employment and from self-employment calculated under that Part are '
          'more than $2,000 in a year, but the total earnings minus the aggregate of all deducted amounts mentioned '
          'in subsection (4) and the premiums payable under section 152.21 are less than $2,000, the Minister shall '
          'refund to the person the lesser of the following amounts if that amount is more than $1:'),
         formula={'lesser': [{'var': 'deductedEmployeePremiums'},
                     {'sub': [{'lit': '2000'},
                              {'sub': [{'var': 'totalEmploymentAndSelfEmploymentEarnings'},
                                       {'var': 'combinedEmployeeAndSelfEmploymentPremiums'}]}]}]},
         amounts=[('earnings_threshold', 2000, 1), ('strict_refund_floor', 1, 1)],
         def_links=['EI-81-MIN', 'EI-2-IE', 'EI-2-YEAR', 'EI-2-EMPLOYMENT']),
    rule('EI-96-6', '96(6)', '96', 'duty', 'the Minister of National Revenue', 'For 1997, refund the stated premium difference after the $250 adjustment, if the 1996 employer premium is below $60,000 and the calculated amount exceeds $1. The 1996 zero and historical inclusion rules and subsection (8) caps apply.',
         conditions=['1996 employer premium < $60,000', 'computed amount > $1', 'apply subsection (8) cap'],
         quote=('If an employer’s premium is less than $60,000 during 1996, the Minister shall refund to the employer a '
          'portion of the premium for 1997 determined by the following formula if that amount is more than $1:'),
         formula={'sub': [{'var': 'laterEmployerPremium'}, {'add': [{'var': 'priorEmployerPremium'}, {'lit': '250'}]}]},
         amounts=[('base_year', 1996, 1), ('refund_year', 1997, 1), ('premium_threshold', 60000, 1), ('adjustment', 250, 1),
          ('strict_refund_floor', 1, 1)],
         def_links=['EI-81-MIN', 'EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-7', '96(7)', '96', 'duty', 'the Minister of National Revenue', 'For 1998, refund the stated premium difference after the $250 adjustment divided by four, if the 1996 employer premium is below $60,000 and the calculated amount exceeds $1. The 1996 zero and historical inclusion rules and subsection (8) caps apply.',
         conditions=['1996 employer premium < $60,000', 'computed amount > $1', 'apply subsection (8) cap'],
         quote=('If an employer’s premium is less than $60,000 during 1996, the Minister shall refund to the employer a '
          'portion of the premium for 1998 determined by the following formula if that amount is more than $1:'),
         formula={'rate': ['1/4',
                   {'sub': [{'var': 'laterEmployerPremium'},
                            {'add': [{'var': 'priorEmployerPremium'}, {'lit': '250'}]}]}]},
         amounts=[('base_year', 1996, 1), ('refund_year', 1998, 1), ('premium_threshold', 60000, 1), ('adjustment', 250, 1),
          ('strict_refund_floor', 1, 1), ('fraction_of_difference', 1, 4)],
         def_links=['EI-81-MIN', 'EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-7-1', '96(7.1)', '96', 'definition', 'the Act', 'For subsections (6) and (7), treat the 1996 premium input P1 as zero if the person was not required to pay a 1996 employer premium.',
         quote=('For the purposes of subsections (6) and (7), P1 is equal to zero where a person was not required to pay an '
          'employer’s premium in 1996.'),
         formula={'lit': '0'},
         amounts=[('base_year', 1996, 1)],
         def_links=['EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-8A', '96(8)(a)', '96', 'prohibition', 'the Minister of National Revenue', 'Do not pay a subsection (6) or (7) refund above the cap for the applicable 1996 employer-premium band.',
         conditions=['1996 premium < $50,000'],
         quote='$10,000, if the amount of the employer’s premium in 1996 is less than $50,000; and',
         formula={'lit': '10000'},
         amounts=[('band_threshold', 50000, 1), ('cap_formula_constant', 10000, 1), ('base_year', 1996, 1)],
         def_links=['EI-81-MIN', 'EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-8B', '96(8)(b)', '96', 'prohibition', 'the Minister of National Revenue', 'Do not pay a subsection (6) or (7) refund above the cap for the applicable 1996 employer-premium band.',
         conditions=['$50,000 ≤ 1996 premium < $60,000'],
         quote=('$60,000 minus the amount of the employer’s premium in 1996, if that amount is $50,000 or more, but less '
          'than $60,000.'),
         formula={'sub': [{'lit': '60000'}, {'var': 'priorEmployerPremium'}]},
         amounts=[('band_threshold', 50000, 1), ('cap_formula_constant', 60000, 1), ('base_year', 1996, 1)],
         def_links=['EI-81-MIN', 'EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-8-1', '96(8.1)', '96', 'definition', 'the Act', 'For subsections (6) to (8), the 1996 employer premium includes what was required that year under the Unemployment Insurance Act, not separately encoded.',
         quote='a reference to an employer’s premium in 1996 includes the employer’s premium required to be paid that year',
         amounts=[('base_year', 1996, 1)],
         def_links=['EI-2-EP', 'EI-2-EMPLOYER', 'EI-2-YEAR']),
    rule('EI-96-8-2', '96(8.2)', '96', 'duty', 'the Minister of National Revenue', 'For 1999, refund the difference between qualifying 1999 and 1998 insurable earnings multiplied by 1.4 times the 1999 premium rate, if the amount exceeds $1. Each earnings figure uses deductible earnings the employer paid to workers age 18 through 24 at any time in the respective year.',
         conditions=['deductible premium earnings paid in the respective year',
          'employee is at least 18 and under 25 at any time in the relevant year', 'computed refund > $1'],
         quote=('With respect to 1999, the Minister shall refund to the employer the amount determined by the following '
          'formula if that amount is more than $1:'),
         formula={'mul': [{'sub': [{'var': 'laterQualifyingEarnings'}, {'var': 'baseQualifyingEarnings'}]},
                  {'rate': ['7/5', {'var': 'currentRefundYearRate'}]}]},
         amounts=[('base_year', 1998, 1), ('refund_year', 1999, 1), ('min_age_inclusive', 18, 1), ('max_age_exclusive', 25, 1),
          ('strict_refund_floor', 1, 1), ('rate_multiplier', 7, 5)],
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-IE', 'EI-2-EP', 'EI-2-YEAR']),
    rule('EI-96-8-3', '96(8.3)', '96', 'duty', 'the Minister of National Revenue', 'For 2000, refund the difference between qualifying 2000 and 1998 insurable earnings multiplied by 1.4 times the 2000 premium rate, if the amount exceeds $1. Each earnings figure uses deductible earnings the employer paid to workers age 18 through 24 at any time in the respective year.',
         conditions=['deductible premium earnings paid in the respective year',
          'employee is at least 18 and under 25 at any time in the relevant year', 'computed refund > $1'],
         quote=('With respect to 2000, the Minister shall refund to the employer the amount determined by the following '
          'formula if that amount is more than $1:'),
         formula={'mul': [{'sub': [{'var': 'laterQualifyingEarnings'}, {'var': 'baseQualifyingEarnings'}]},
                  {'rate': ['7/5', {'var': 'currentRefundYearRate'}]}]},
         amounts=[('base_year', 1998, 1), ('refund_year', 2000, 1), ('min_age_inclusive', 18, 1), ('max_age_exclusive', 25, 1),
          ('strict_refund_floor', 1, 1), ('rate_multiplier', 7, 5)],
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-IE', 'EI-2-EP', 'EI-2-YEAR']),
    rule('EI-96-8-4', '96(8.4)', '96', 'duty', 'the Minister of National Revenue', 'Eliminate a refund under subsection (8.2) or (8.3), or reduce it by the sum considered appropriate, when it is determined an employer applying for or receiving it unduly terminated or changed conditions of an employee’s employment to obtain or increase the refund.',
         quote=('Where it is determined that an employer who has applied for or received a refund under subsection (8.2) or '
          '(8.3) has unduly terminated the employment of an employee or changed the conditions of employment of an '
          'employee in order to obtain or to increase the refund that would otherwise be payable to the employer, the '
          'Minister shall eliminate the refund, or reduce it by the sum the Minister considers appropriate in the '
          'circumstances.'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-96-8-5', '96(8.5)', '96', 'duty', 'the Minister of National Revenue', 'Notify the employer as if issuing an assessment notice if the Minister eliminates or reduces the refund under subsection (8.4); state non-entitlement or the specified reduction.',
         quote=('If the Minister eliminates or reduces a refund under subsection (8.4), the Minister shall notify the '
          'employer, as if the Minister were issuing a notice of assessment, that the employer is not entitled to the '
          'refund or that the refund has been reduced by the sum specified in the notice.'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-85-1B']),
    rule('EI-96-8-6', '96(8.6)', '96', 'definition', 'the Act', 'For subsection (8.4), determine the employer unduly terminated or changed conditions to obtain or increase the refund if a competent body so establishes by order, decision or ruling.',
         quote=('For the purpose of subsection (8.4), an employer shall be determined to have unduly terminated the '
          'employment of an employee or changed the conditions of employment of an employee in order to obtain or to '
          'increase the refund that would otherwise be payable to the employer if an order, decision or ruling of any '
          'competent body has so established.'),
         def_links=['EI-2-EMPLOYER']),
    rule('EI-96-8-7', '96(8.7)', '96', 'duty', 'the Minister of National Revenue', 'For 2011, compute the gross difference between the 2011 employer premium and the 2010 employer premium. If the 2010 premium is at most $10,000 and the gross difference exceeds $2, refund the qualifying amount up to $1,000 under 96(8.9); the ceiling limits payment, not eligibility.',
         conditions=['2010 premium at most $10,000', 'gross difference exceeds $2 before applying payment cap'],
         quote=('If an employer’s premium is $10,000 or less for 2010, the Minister shall refund to the employer a portion '
          'of the premium for 2011 determined by the following formula if that amount is more than $2:'),
         formula={'lesser': [{'lit': '1000'}, {'sub': [{'var': 'laterEmployerPremium'}, {'var': 'priorEmployerPremium'}]}]},
         amounts=[('base_year', 2010, 1), ('refund_year', 2011, 1), ('premium_ceiling', 10000, 1),
          ('strict_refund_floor', 2, 1), ('payment_cap_dollars', 1000, 1)],
         def_links=['EI-81-MIN', 'EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-8-8', '96(8.8)', '96', 'definition', 'the Act', 'For subsection (8.7), P1 is zero if no 2010 employer premium was required.',
         quote=('For the purposes of subsection (8.7), P1 is equal to zero if a person was not required to pay an '
          'employer’s premium in 2010.'),
         formula={'lit': '0'},
         amounts=[('base_year', 2010, 1)],
         def_links=['EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-8-9', '96(8.9)', '96', 'prohibition', 'the Minister of National Revenue', 'Cap the subsection (8.7) refund at $1,000.',
         quote='A refund under subsection (8.7) shall not exceed $1,000.',
         formula={'lit': '1000'},
         amounts=[('refund_ceiling', 1000, 1)],
         def_links=['EI-81-MIN']),
    rule('EI-96-8-91', '96(8.91)', '96', 'duty', 'the Minister of National Revenue', 'For 2012, compute the gross difference between the 2012 employer premium and the 2011 employer premium. If the 2011 premium is at most $10,000 and the gross difference exceeds $2, refund the qualifying amount up to $1,000 under 96(8.93); the ceiling limits payment, not eligibility.',
         conditions=['2011 premium at most $10,000', 'gross difference exceeds $2 before applying payment cap'],
         quote=('If an employer’s premium is $10,000 or less for 2011, the Minister shall refund to the employer a portion '
          'of the premium for 2012 determined by the following formula if that amount is more than $2:'),
         formula={'lesser': [{'lit': '1000'}, {'sub': [{'var': 'laterEmployerPremium'}, {'var': 'priorEmployerPremium'}]}]},
         amounts=[('base_year', 2011, 1), ('refund_year', 2012, 1), ('premium_ceiling', 10000, 1),
          ('strict_refund_floor', 2, 1), ('payment_cap_dollars', 1000, 1)],
         def_links=['EI-81-MIN', 'EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-8-92', '96(8.92)', '96', 'definition', 'the Act', 'For subsection (8.91), P1 is zero if no 2011 employer premium was required.',
         quote=('For the purposes of subsection (8.91), P1 is equal to zero if a person was not required to pay an '
          'employer’s premium in 2011.'),
         formula={'lit': '0'},
         amounts=[('base_year', 2011, 1)],
         def_links=['EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-8-93', '96(8.93)', '96', 'prohibition', 'the Minister of National Revenue', 'Cap the subsection (8.91) refund at $1,000.',
         quote='A refund under subsection (8.91) shall not exceed $1,000.',
         formula={'lit': '1000'},
         amounts=[('refund_ceiling', 1000, 1)],
         def_links=['EI-81-MIN']),
    rule('EI-96-8-94', '96(8.94)', '96', 'duty', 'the Minister of National Revenue', 'For 2013, compute the gross difference between the 2013 employer premium and the 2012 employer premium. If the 2012 premium is at most $15,000 and the gross difference exceeds $2, refund the qualifying amount up to $1,000 under 96(8.96); the ceiling limits payment, not eligibility.',
         conditions=['2012 premium at most $15,000', 'gross difference exceeds $2 before applying payment cap'],
         quote=('If an employer’s premium is $15,000 or less for 2012, the Minister shall refund to the employer a portion '
          'of the premium for 2013 determined by the following formula if that amount is more than $2:'),
         formula={'lesser': [{'lit': '1000'}, {'sub': [{'var': 'laterEmployerPremium'}, {'var': 'priorEmployerPremium'}]}]},
         amounts=[('base_year', 2012, 1), ('refund_year', 2013, 1), ('premium_ceiling', 15000, 1),
          ('strict_refund_floor', 2, 1), ('payment_cap_dollars', 1000, 1)],
         def_links=['EI-81-MIN', 'EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-8-95', '96(8.95)', '96', 'definition', 'the Act', 'For subsection (8.94), P1 is zero if no 2012 employer premium was required.',
         quote=('For the purposes of subsection (8.94), P1 is equal to zero if a person was not required to pay an '
          'employer’s premium in 2012.'),
         formula={'lit': '0'},
         amounts=[('base_year', 2012, 1)],
         def_links=['EI-2-EP', 'EI-2-EMPLOYER']),
    rule('EI-96-8-96', '96(8.96)', '96', 'prohibition', 'the Minister of National Revenue', 'Cap the subsection (8.94) refund at $1,000.',
         quote='A refund under subsection (8.94) shall not exceed $1,000.',
         formula={'lit': '1000'},
         amounts=[('refund_ceiling', 1000, 1)],
         def_links=['EI-81-MIN']),
    rule('EI-96-8-97', '96(8.97)', '96', 'duty', 'the Minister of National Revenue', 'For 2015, if the employer premium is at most $15,000 and the calculated refund exceeds $2, refund 0.28% multiplied by 1.4 multiplied by insurable earnings that employer paid in the year for which premiums were deductible.',
         conditions=['employer premium at most $15,000', 'premiums deductible on earnings', 'computed refund > $2'],
         quote=('If an employer’s premium is $15,000 or less for 2015, the Minister shall refund to the employer a portion '
          'of the premium for 2015 determined by the following formula if that amount is more than $2:'),
         formula={'rate': ['7/5', {'rate': ['28/10000', {'var': 'insuredEarningsForRefund'}]}]},
         amounts=[('refund_year', 2015, 1), ('premium_ceiling', 15000, 1), ('strict_refund_floor', 2, 1),
          ('refund_rate', 28, 10000), ('multiplier', 7, 5)],
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-EP', 'EI-2-IE']),
    rule('EI-96-8-98', '96(8.98)', '96', 'duty', 'the Minister of National Revenue', 'For 2016, if the employer premium is at most $15,000 and the calculated refund exceeds $2, refund 0.28% multiplied by 1.4 multiplied by insurable earnings that employer paid in the year for which premiums were deductible.',
         conditions=['employer premium at most $15,000', 'premiums deductible on earnings', 'computed refund > $2'],
         quote=('If an employer’s premium is $15,000 or less for 2016, the Minister shall refund to the employer a portion '
          'of the premium for 2016 determined by the following formula if that amount is more than $2:'),
         formula={'rate': ['7/5', {'rate': ['28/10000', {'var': 'insuredEarningsForRefund'}]}]},
         amounts=[('refund_year', 2016, 1), ('premium_ceiling', 15000, 1), ('strict_refund_floor', 2, 1),
          ('refund_rate', 28, 10000), ('multiplier', 7, 5)],
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-EP', 'EI-2-IE']),
    rule('EI-96-9', '96(9)', '96', 'definition', 'the Act', 'If two or more employers are associated by regulation at any time in the refund year, they are treated as one employer only for subsections (6) through (8.4). The regulation defining association is outside this slice.',
         overrides=[{'kind': 'deeming',
           'target': 'associated employers treated as one employer under subsections 96(6) through (8.4)',
           'words': 'they shall be considered a single employer',
           'note': ''}],
         quote=('If at any time during a year for which a refund is sought two or more employers are associated, as defined '
          'by the regulations, they shall be considered a single employer for the purposes of subsections (6) to '
          '(8.4) and any refund shall be allocated to them in the prescribed manner.'),
         def_links=['EI-2-EMPLOYER', 'EI-2-YEAR', 'EI-2-PRESCRIBED']),
    rule('EI-96-10', '96(10)', '96', 'applicationGate', 'the Act', 'A section 96 refund is payable only if the application is made in writing to the Minister within three years after the end of the year for which premiums were deducted or required. Any particular application deadline stated elsewhere in section 96 still needs to be checked.',
         conditions=['written application to Minister', 'within three years after end of relevant year'],
         quote=('A refund under this section is payable only if an application is made in writing to the Minister within '
          'three years after the end of the year for which the premiums were deducted or required to be paid.'),
         amounts=[('application_years', 3, 1)],
         def_links=['EI-81-MIN', 'EI-2-YEAR']),
    rule('EI-96-11', '96(11)', '96', 'power', 'the Crown', 'The Crown may recover at any time as a debt any excess amount the Minister refunded to an applicant or applied to their Crown liability, whether or not the application contained incorrect or incomplete information. French frames the excess in terms of information from the application or other sources and deductions for a person’s premiums; whether an error unrelated to that information is covered remains a bilingual scope point.',
         quote='the excess amount may be recovered at any time from the person as a debt due to Her Majesty.',
         def_links=['EI-81-MIN']),
    rule('EI-96-12', '96(12)', '96', 'power', 'the Minister of National Revenue', 'If a person owes or is about to owe a payment to the federal Crown, may apply a refund otherwise payable under this section to that liability and notify the person instead of paying the refund.',
         quote=('If a person is liable or about to become liable to make a payment to Her Majesty in right of Canada and a '
          'refund under this section is otherwise payable to the person, the Minister may apply the amount of the '
          'refund to that liability and notify the person of that action instead of making the refund.'),
         def_links=['EI-81-MIN']),
    rule('EI-96-13', '96(13)', '96', 'duty', 'the authority paying or applying interest', 'On an overpayment refunded or applied to another liability, pay or apply interest at the prescribed annual rate in the prescribed circumstances and periods, except when the interest is below $1. The prescribed rate and periods are outside this slice.',
         conditions=['interest below $1 excluded', 'subject to subsection (13.1) exclusions'],
         quote=('If an amount for an overpayment is refunded or applied under this Act to any other liability, interest '
          'shall be paid or applied on the amount at a prescribed annual rate under the circumstances and for the '
          'period or periods determined as prescribed, except that no interest shall be paid or applied if the amount '
          'of the interest is less than $1.'),
         amounts=[('minimum_interest', 1, 1)],
         def_links=['EI-2-PRESCRIBED']),
    rule('EI-96-13-1', '96(13.1)', '96', 'prohibition', 'the authority paying or applying interest', 'Despite subsection (13), no interest on refunds under subsections (3.1), (8.7), (8.91), (8.94), (8.97) or (8.98), including those applied to another liability.',
         overrides=[{'kind': 'notwithstanding', 'target': '96(13)', 'words': 'Despite subsection (13)', 'note': ''}],
         quote=('Despite subsection (13), no interest shall be paid on a refund payable under subsection (3.1), (8.7), '
          '(8.91), (8.94), (8.97) or (8.98) or on the amount of a refund payable under any of those subsections that '
          'is applied under this Act to any other liability.')),
    rule('EI-2-AFFIDAVIT', '2(1)', '2', 'definition', 'the Act', 'An affidavit is one sworn or affirmed before a commissioner of oaths or another person authorized to take affidavits.',
         quote=('affidavit means an affidavit sworn or affirmed before a commissioner of oaths or any other person '
          'authorized to take affidavits;')),
    rule('EI-2-DELIVERY', '2(1)', '2', 'definition', 'the Act', 'Confirmed delivery service means certified mail, registered mail, or another delivery service providing proof of delivery.',
         quote=('confirmed delivery service means certified or registered mail or any other delivery service that provides '
          'proof of delivery;')),
    rule('EI-2-DOCUMENTS', '2(1)', '2', 'definition', 'the Act', 'Documents includes money, securities, books, records, letters, telegrams, vouchers, invoices, accounts and financial or other statements.',
         quote=('documents includes money, securities, books, records, letters, telegrams, vouchers, invoices, accounts and '
          'statements (financial or otherwise);')),
    rule('EI-2-DWELLING', '2(1)', '2', 'definition', 'the Act', 'A dwelling-house is all or part of a building or structure kept or occupied as a permanent or temporary residence. Includes a yard building connected by doorway or covered enclosed passage and a mobile unit designed and currently used as a permanent or temporary residence.',
         quote=('dwelling-house means the whole or any part of a building or structure that is kept or occupied as a '
          'permanent or temporary residence')),
    rule('EI-102-1A', '102(1)', '102', 'permission', 'a CRA officer, RCMP member or authorized person', 'May lay an information or make a complaint under Part IV.',
         quote=('An information or complaint under this Part may be laid or made by an officer of the Canada Revenue '
          'Agency, by a member of the Royal Canadian Mounted Police or by an authorized person'),
         def_links=['EI-81-AP', 'EI-81-MIN']),
    rule('EI-102-1B', '102(1)', '102', 'definition', 'the Act', 'If an information or complaint appears laid or made under Part IV, it is deemed laid or made by an authorized person and lack of authority may be raised only by the Minister or a person acting for the Minister or Crown.',
         overrides=[{'kind': 'deeming',
           'target': 'treated as laid by an authorized person',
           'words': 'it is deemed to have been laid or made by an authorized person',
           'note': ''}],
         quote=('it is deemed to have been laid or made by an authorized person and shall not be called into question for '
          'lack of authority of the informant or complainant'),
         def_links=['EI-81-AP', 'EI-81-MIN']),
    rule('EI-102-2', '102(2)', '102', 'definition', 'the Act', 'An information or complaint may address multiple Part IV offences, and multiplicity alone does not render a prosecution document or proceeding objectionable or insufficient.',
         quote=('An information or complaint about an offence under this Part may be for one or more offences and no '
          'information, complaint, warrant, conviction or other proceeding in a prosecution under this Part is '
          'objectionable or insufficient because it relates to two or more offences.')),
    rule('EI-102-3', '102(3)', '102', 'power', 'a provincial court judge within the meaning of Criminal Code section 2', 'May handle the Part IV offence even if its facts arose elsewhere when the accused resides, carries on business, is found, is apprehended or is in custody within the judge’s territory. The external Criminal Code definition is not encoded.',
         quote=('if the accused is resident, carrying on business, found, apprehended or in custody within the judge’s '
          'territorial jurisdiction')),
    rule('EI-102-4', '102(4)', '102', 'permission', 'a person authorized to lay an information or make a complaint', 'May lay or make it for a Part IV offence within five years after its subject matter arose.',
         conditions=['within five years after subject matter arose'],
         quote=('An information or complaint for an offence under this Part may be laid or made within five years after the '
          'subject-matter of the information or complaint arose.'),
         amounts=[('limitation_years', 5, 1)],
         def_links=['EI-81-AP', 'EI-2-YEAR']),
    rule('EI-102-5', '102(5)', '102', 'definition', 'the Act', 'A CRA affidavit is evidence of a request, notice or demand and of its mailing when the Part or regulations provide for mailing and the required affidavit facts and exhibits are supplied.',
         conditions=['officer attests to having charge of the appropriate records and knows facts',
          'states registered mailing to addressee on named day and gives address',
          'exhibits registration certificate or relevant true copy and a true copy of request, notice or demand'],
         quote='is evidence of the request, notice or demand and of its being sent.',
         def_links=['EI-2-AFFIDAVIT']),
    rule('EI-102-6', '102(6)', '102', 'definition', 'the Act', 'A CRA affidavit is evidence of a request, notice or demand and personal service when the Part or regulations provide for personal service and the affidavit has the required facts and exhibit.',
         conditions=['officer attests to having charge of the appropriate records and knows facts',
          'states personal service on named day to the intended person',
          'exhibits true copy of the request, notice or demand'],
         quote='is evidence of the request, notice or demand and of its personal service.',
         def_links=['EI-2-AFFIDAVIT']),
    rule('EI-102-7', '102(7)', '102', 'definition', 'the Act', 'A qualifying CRA affidavit is evidence that a required return, statement, answer or certificate was not filed or made.',
         conditions=['Part or regulations require document', 'CRA officer attests to having charge of the appropriate records',
          'careful examination and search found no filing or making by the person in that case'],
         quote='is evidence that the person did not do so in that case.',
         def_links=['EI-2-AFFIDAVIT']),
    rule('EI-102-8', '102(8)', '102', 'definition', 'the Act', 'A qualifying CRA affidavit is evidence that a required return, statement, answer or certificate was filed or made on the particular day and not before.',
         conditions=['Part or regulations require document', 'CRA officer attests to having charge of the appropriate records',
          'careful examination shows the particular filing or making day'],
         quote='is evidence that it was filed or made on that day and not before.',
         def_links=['EI-2-AFFIDAVIT']),
    rule('EI-102-9', '102(9)', '102', 'definition', 'the Act', 'A qualifying CRA affidavit is admissible evidence of the nature and contents of the annexed document and has the same probative force as the original if proved in the ordinary way. This is not conclusive proof.',
         conditions=['officer attests to having charge of the appropriate records',
          'annexed document is a document or true copy made by or for an employer, the Minister or a person '
          'exercising Minister powers'],
         quote='is evidence of the nature and contents of the document and is admissible in evidence',
         def_links=['EI-2-AFFIDAVIT', 'EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-DOCUMENTS']),
    rule('EI-102-10', '102(10)', '102', 'definition', 'the Act', 'A qualifying CRA affidavit is evidence of its statements about communication of an assessment and absence of a timely appeal.',
         conditions=['officer attests to having charge of the appropriate records and knows Agency practice',
          'examination shows the assessment notice for a particular year was mailed or otherwise communicated to the '
          'employer on a particular day',
          'careful examination and search found no appeal notice received within the allowed time'],
         quote='is evidence of the statements contained in it.',
         def_links=['EI-2-AFFIDAVIT', 'EI-2-EMPLOYER', 'EI-85-1B', 'EI-2-YEAR']),
    rule('EI-102-18', '102(18)', '102', 'definition', 'the Act', 'In an Act prosecution, a qualifying CRA affidavit is evidence of its statements about a required premium remittance not received.',
         conditions=['officer attests to having charge of the appropriate records',
          'examination shows Receiver General did not receive an amount required under Act as premiums'],
         quote='is evidence of the statements contained in the affidavit.',
         def_links=['EI-2-AFFIDAVIT']),
    rule('EI-102-11A', '102(11)(a)', '102', 'exemption', 'the Act', 'When an affidavit under this section appears to be made by a CRA officer, proof is unnecessary of the affidavit maker’s signature.',
         quote='the person’s signature;',
         def_links=['EI-2-AFFIDAVIT']),
    rule('EI-102-11B', '102(11)(b)', '102', 'exemption', 'the Act', 'When an affidavit under this section appears to be made by a CRA officer, proof is unnecessary of that the maker is a CRA officer.',
         quote='that the person is such an officer; or',
         def_links=['EI-2-AFFIDAVIT']),
    rule('EI-102-11C', '102(11)(c)', '102', 'exemption', 'the Act', 'When an affidavit under this section appears to be made by a CRA officer, proof is unnecessary of the signature or official character of the person before whom it was sworn.',
         quote='the signature or official character of the person before whom the affidavit was sworn.',
         def_links=['EI-2-AFFIDAVIT']),
    rule('EI-102-12', '102(12)', '102', 'duty', 'the adjudicator', 'Take judicial notice of all Part IV orders without requiring special pleading or proof.',
         quote=('Judicial notice shall be taken of all orders made under this Part without the orders being specially '
          'pleaded or proven.')),
    rule('EI-102-13', '102(13)', '102', 'definition', 'the Act', 'A qualifying Part IV document appearing executed in the written name of the Minister, Deputy Minister of National Revenue, Commissioner of Customs and Revenue, Commissioner of Revenue, or an officer authorized to exercise Part IV Minister powers or duties is deemed signed, made and issued by that named person unless the Minister or a person acting for the Minister or Crown calls it into question.',
         overrides=[{'kind': 'deeming',
           'target': 'document authenticated by the named person',
           'words': 'is deemed to be a document signed, made and issued',
           'note': ''}],
         quote='is deemed to be a document signed, made and issued by the Minister',
         def_links=['EI-81-MIN', 'EI-2-DOCUMENTS']),
    rule('EI-102-14', '102(14)', '102', 'definition', 'the Act', 'When the Minister sends the required assessment notice, the assessment is deemed made on the sending day.',
         overrides=[{'kind': 'deeming',
           'target': 'assessment made on the sending day',
           'words': 'the assessment is deemed to have been made on the day on which the notice is sent',
           'note': ''}],
         quote=('If a notice of assessment has been sent by the Minister as required by this Part, the assessment is deemed '
          'to have been made on the day on which the notice is sent.'),
         def_links=['EI-81-MIN', 'EI-85-1B']),
    rule('EI-102-15', '102(15)', '102', 'definition', 'the Act', 'An apparently Minister-authorized form is deemed so authorized under Part IV unless the Minister or someone acting for the Minister or Crown calls it into question.',
         overrides=[{'kind': 'deeming',
           'target': 'form authorized by the Minister',
           'words': 'is deemed to be a form authorized by the Minister',
           'note': ''}],
         quote=('A form that appears to be authorized by the Minister is deemed to be a form authorized by the Minister '
          'under this Part unless called into question by the Minister or by a person acting for the Minister or for '
          'Her Majesty.'),
         def_links=['EI-81-MIN']),
    rule('EI-102-16', '102(16)', '102', 'definition', 'the Act', 'In a prosecution for a Part IV offence, production of the required return, certificate, statement or answer apparently filed, delivered, made or signed by or for the person charged proves that act absent contrary evidence.',
         conditions=['unless contrary evidence is produced'],
         quote=('in the absence of evidence to the contrary, proof that the return, certificate, statement or answer was '
          'filed or delivered')),
    rule('EI-102-17', '102(17)', '102', 'definition', 'the Act', 'In proceedings before the Minister or Tax Court under section 104, production of the required return, certificate, statement or answer apparently filed, delivered, made or signed by or for the employer proves that act absent contrary evidence.',
         conditions=['unless contrary evidence is produced'],
         quote=('in the absence of evidence to the contrary, proof that the return, certificate, statement or answer was '
          'filed or delivered'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-102-19A', '102(19)(a)', '102', 'definition', 'the Act', 'For Part IV, read the firm name of a partnership in a notice or other document as all of its members.',
         quote=('a reference in a notice or other document to the firm name of a partnership shall be read as a reference '
          'to all its members; and'),
         def_links=['EI-2-DOCUMENTS']),
    rule('EI-102-19B', '102(19)(b)', '102', 'definition', 'the Act', 'For Part IV, deem a notice or other document provided to each partnership member when mailed, served or otherwise sent to the partnership at its latest known address or place of business, or at the latest known address of an unlimited-liability member if a limited partnership, otherwise any member.',
         overrides=[{'kind': 'deeming',
           'target': 'provision to each partner',
           'words': 'is deemed to have been provided to each member of a partnership',
           'note': ''}],
         quote=('a notice or other document is deemed to have been provided to each member of a partnership if it is mailed '
          'to, served on or otherwise sent to the partnership'),
         def_links=['EI-2-DOCUMENTS']),
    rule('EI-106-1A', '106(1)(a)', '106', 'penalty', 'the employer', 'An employer contravening subsection 82(1) or 86(2) is guilty of an offence and, on summary conviction, liable in addition to other penalties to a fine of no more than $5,000.',
         quote='a fine of not more than $5,000; or',
         amounts=[('fine_cap_dollars', 5000, 1)],
         def_links=['EI-2-EMPLOYER']),
    rule('EI-106-1B', '106(1)(b)', '106', 'penalty', 'the employer', 'On summary conviction for an employer offence under subsection (1), the court may instead impose the fine plus imprisonment of no more than six months.',
         quote='both the fine and imprisonment for a term of not more than six months.',
         amounts=[('custody_cap_months', 6, 1)],
         def_links=['EI-2-EMPLOYER']),
    rule('EI-106-2', '106(2)', '106', 'penalty', 'a person contravening section 87 or 88', 'Contravention of section 87 or 88 is an offence punishable on summary conviction.',
         quote='Every person who contravenes section 87 or 88 is guilty of an offence punishable on summary conviction.'),
    rule('EI-106-3', '106(3)', '106', 'penalty', 'a person contravening regulations under 108(1)(a) or (b)', 'A person who contravenes a regulation made under paragraph 108(1)(a) or (b) is guilty of an offence. On summary conviction, the fine is additional to any other penalty. The stated minimum is $25 per default day, limited by the $1,000 aggregate ceiling; the typed expression is only this capped minimum, not the court’s chosen fine.',
         conditions=['a regulation under paragraph 108(1)(a) or (b) was contravened', 'fine applies on summary conviction'],
         quote=('Every person who contravenes regulations made under paragraph 108(1)(a) or (b) is guilty of an offence '
          'and, in addition to any penalty otherwise provided, is liable on summary conviction to a fine of not less '
          'than $25 a day for each day of default, but not more than $1,000 in all.'),
         formula={'lesser': [{'lit': '1000'}, {'mul': [{'lit': '25'}, {'var': 'daysOfDefaultForSummaryFine'}]}]},
         amounts=[('minimum_daily_fine_dollars', 25, 1), ('aggregate_fine_cap_dollars', 1000, 1)]),
    rule('EI-106-4A', '106(4)(a)', '106', 'prohibition', 'every person', 'It is an offence to make, participate in, assent to or acquiesce in making a false or deceptive statement in a return, certificate, statement or answer actually filed or made as required by or under Part IV or VII.1 or the regulations. An unfiled working draft is not by itself the specified record.',
         quote=('makes, or participates in, assents to or acquiesces in the making of, false or deceptive statements in a '
          'return, certificate, statement or answer filed or made as required by or under this Part or Part VII.1 or '
          'the regulations;')),
    rule('EI-106-4B', '106(4)(b)', '106', 'prohibition', 'every person', 'Destroying, altering, mutilating, secreting or otherwise disposing of employer records or books to evade an Act premium is an offence.',
         quote=('to evade payment of a premium imposed by this Act, destroys, alters, mutilates, secretes or otherwise '
          'disposes of the records or books of account of an employer;'),
         def_links=['EI-2-EMPLOYER']),
    rule('EI-106-4C', '106(4)(c)', '106', 'prohibition', 'every person', 'Making false or deceptive entries or omitting material particulars in employer records or books, or assenting to or acquiescing in those acts, is an offence.',
         quote=('makes false or deceptive entries in records or books of account of an employer, omits to enter a material '
          'particular in the records or books of account or assents to or acquiesces in the making or omission of the '
          'entries;'),
         def_links=['EI-2-EMPLOYER']),
    rule('EI-106-4D', '106(4)(d)', '106', 'prohibition', 'every person', 'Wilfully evading or attempting to evade compliance with the Act or payment of its premiums is an offence.',
         quote=('wilfully, in any manner, evades or attempts to evade compliance with this Act or payment of premiums '
          'imposed by this Act; or')),
    rule('EI-106-4E', '106(4)(e)', '106', 'prohibition', 'every person', 'Conspiring to commit an offence in paragraphs (a) to (d) is an offence.',
         quote='conspires with any person to commit an offence described in paragraphs (a) to (d).'),
    rule('EI-106-5A', '106(5)(a)', '106', 'penalty', 'a person guilty of an offence in subsection (4)', 'On summary conviction, in addition to other penalties, liable to a fine from $25 to $5,000 plus, where appropriate, up to twice the premium that should have been shown as payable or that was sought to be evaded.',
         quote=('a fine of not less than $25 and not more than $5,000 plus, in an appropriate case, not more than double '
          'the amount of the premium that should have been shown to be payable or that was sought to be evaded; or'),
         amounts=[('fine_floor_dollars', 25, 1), ('fine_cap_dollars', 5000, 1), ('premium_multiple_cap', 2, 1)]),
    rule('EI-106-5B', '106(5)(b)', '106', 'penalty', 'a person guilty of an offence in subsection (4)', 'On summary conviction, in addition to other penalties, the fine may be combined with imprisonment of no more than six months.',
         quote='both the fine and imprisonment for a term of not more than six months.',
         amounts=[('custody_cap_months', 6, 1)]),
    rule('EI-106-6', '106(6)', '106', 'exemption', 'a convicted person', 'A person convicted under Part IV for contravening subsection 82(1) or regulations under 108(1)(a) or (b) owes no section 82 or section 108-regulation penalty for the same conduct unless assessed or demanded before the initiating information or complaint.',
         conditions=['conviction for specified contravention', 'same contravention',
          'exception if penalty assessed or demanded before information or complaint'],
         overrides=[{'kind': 'exception',
           'target': 'section 82 or section 108 regulatory penalty for same conduct',
           'words': 'the person is not liable to pay a penalty imposed under section 82',
           'note': ''}],
         quote=('If a person has been convicted under this Part for contravening subsection 82(1) or regulations made under '
          'paragraph 108(1)(a) or (b), the person is not liable to pay a penalty imposed under section 82 or under '
          'any regulation made under section 108 for the same contravention unless the person was assessed for that '
          'penalty or it was demanded from them before the information or complaint giving rise to the conviction was '
          'laid or made.'),
         def_links=['EI-85-1B']),
    rule('EI-107', '107', '107', 'penalty', 'a participating corporate officer, director or agent', 'When a corporation commits a Part IV offence, an officer, director or agent who directed, authorized, assented to, acquiesced in or participated is guilty as a party and liable to the offence punishment upon conviction even if the corporation was not prosecuted or convicted.',
         quote=('If a corporation commits an offence under this Part, any officer, director or agent of the corporation who '
          'directed, authorized, assented to, acquiesced in or participated in the commission of the offence is a '
          'party to and guilty of the offence and is liable on conviction to the punishment provided for the offence, '
          'whether or not the corporation has been prosecuted or convicted.')),
    rule('EI-108-1A', '108(1)(a)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations requiring specified classes to file information returns about premiums, including categorizing employee premium information by province of employment.',
         quote=('requiring any class of persons to file information returns respecting any class of information required in '
          'connection with premiums under this Act, including information respecting premiums of persons employed by '
          'any of those persons identified by the province in which those persons were employed;'),
         def_links=['EI-81-MIN']),
    rule('EI-108-1B', '108(1)(b)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations requiring filers under paragraph (a) to give a copy or prescribed portion to people whose premiums it concerns.',
         quote=('requiring a person who is, by regulations made under paragraph (a), required to file an information return '
          'to supply a copy of the return or a prescribed portion of it to the person or persons in respect of whose '
          'premiums the return or portion relates;'),
         def_links=['EI-81-MIN', 'EI-2-PRESCRIBED']),
    rule('EI-108-1D', '108(1)(d)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, the Minister may make regulations respecting how a provision that applies or extends to the employer of an insured person applies or extends to a person who pays all or part of that insured person’s remuneration for insurable employment, and to that payer’s employer.',
         quote=('respecting the manner in which any provision of this Act that applies or extends to an employer of an '
          'insured person shall apply or extend to'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-INSURED', 'EI-2-EMPLOYMENT']),
    rule('EI-108-1E', '108(1)(e)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, the Minister may make regulations permitting employers to deduct premiums paid on behalf of insured persons otherwise than from the remuneration for the period for which those premiums were payable.',
         quote=('for permitting an employer to deduct premiums paid on behalf of insured persons otherwise than from the '
          'remuneration for the period for which the premiums were payable;'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-INSURED']),
    rule('EI-108-1F', '108(1)(f)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations treating another person as an additional employer for premiums when the specified control, supervision, payment or licensed-premises situations apply, and providing for payment and recovery. The French recovery limb refers to duplicative premiums; scope of recovery beyond that is not resolved here.',
         conditions=['insured persons work under the other person’s general control or direct supervision, or are paid by that '
          'person; or with that person’s concurrence work on premises or property in which that person has licence, '
          'permit or agreement rights',
          'deeming is for premium payment, in addition to the actual employer'],
         overrides=[{'kind': 'deeming',
           'target': 'additional employer for purposes of paying premiums',
           'words': 'deemed to be the employer of the insured persons in addition to the actual employer',
           'note': 'textual scope or condition'}],
         quote='providing that, in any case or class of cases where insured persons work',
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-INSURED']),
    rule('EI-108-1G', '108(1)(g)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations defining or determining earnings, pay periods, insurable earnings amounts and allocating earnings to insurable employment periods.',
         quote=('for defining and determining earnings, pay periods and the amount of insurable earnings of insured persons '
          'and for allocating their earnings to any period of insurable employment;'),
         def_links=['EI-81-MIN', 'EI-2-IE', 'EI-2-EMPLOYMENT', 'EI-2-INSURED']),
    rule('EI-108-1H', '108(1)(h)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations determining premiums payable.',
         quote='for determining the amount of premiums payable;',
         def_links=['EI-81-MIN']),
    rule('EI-108-1I', '108(1)(i)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations prescribing or regulating manner, conditions and times of payment and recording.',
         quote='for prescribing and regulating the manner, conditions and times for paying and recording premiums;',
         def_links=['EI-81-MIN']),
    rule('EI-108-1J', '108(1)(j)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations determining insured workers’ earnings and premiums when the employer did not keep required records, books or accounts.',
         quote=('for determining the earnings and premiums paid or payable for one or more insured persons employed by an '
          'employer who has failed to keep books, records or accounts as required under this Act;'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-INSURED']),
    rule('EI-108-1K', '108(1)(k)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations regulating possession, custody or control of documents or things used in administering the Act.',
         quote=('for regulating the possession, custody or control of documents or things used in the administration of '
          'this Act;'),
         def_links=['EI-81-MIN', 'EI-2-DOCUMENTS']),
    rule('EI-108-1L', '108(1)(l)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations registering employers.',
         quote='for the registration of employers;',
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-108-1M', '108(1)(m)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations allocating employer premium payments to particular insured persons.',
         quote='for allocating to particular insured persons payments of premiums made by an employer;',
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-INSURED']),
    rule('EI-108-1N', '108(1)(n)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations regulating the procedure for rulings or appeals under sections 90 through 92.',
         quote='regulating the procedure to be followed in making rulings or deciding appeals under sections 90 to 92;',
         def_links=['EI-81-MIN']),
    rule('EI-108-1O', '108(1)(o)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations defining or determining associated employers and allocation of refunds under section 96.',
         quote=('for defining and determining whether employers are associated and determining how any refund under section '
          '96 is to be allocated to them; and'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER']),
    rule('EI-108-1P', '108(1)(p)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval, may make regulations prescribing or providing for matters Part IV directs to regulations.',
         quote=('prescribing or providing for anything that, by this Part, is to be prescribed or is to be provided for by '
          'regulations.'),
         def_links=['EI-81-MIN', 'EI-2-PRESCRIBED']),
    rule('EI-108-1C', '108(1)(c)', '108', 'power', 'the Minister of National Revenue', 'With Governor in Council approval may prescribe a penalty for non-compliance with regulations under paragraph (a) or (b): $25 per day of non-compliance, at least $100 and at most $2,500.',
         quote=('prescribing a penalty for non-compliance with regulations made under paragraph (a) or (b) equal to the '
          'greater of $100 and the product obtained when $25 is multiplied by the number of days during which the '
          'non-compliance occurs, to a maximum of $2,500;'),
         formula={'lesser': [{'lit': '2500'},
                     {'greater': [{'lit': '100'}, {'mul': [{'lit': '25'}, {'var': 'daysOfNoncompliance'}]}]}]},
         amounts=[('daily_amount_dollars', 25, 1), ('minimum_dollars', 100, 1), ('maximum_dollars', 2500, 1)],
         def_links=['EI-81-MIN', 'EI-2-PRESCRIBED']),
    rule('EI-108-11', '108(1.1)', '108', 'power', 'the Minister of National Revenue', 'May authorize an officer or class of officers to exercise Minister powers or perform Minister duties under Part IV.',
         quote=('The Minister may authorize an officer or a class of officers to exercise powers or perform duties of the '
          'Minister under this Part.'),
         def_links=['EI-81-MIN']),
    rule('EI-108-2', '108(2)', '108', 'power', 'the Minister of National Revenue', 'If the Minister considers that applying a regulation is not possible, the Minister may on their own initiative or at an employer’s request approve alternative methods for defining and determining insurable earnings and for determining the premiums payable on those earnings.',
         conditions=['Minister considers it impossible to apply the regulation',
          'Minister acts on own initiative or on an employer’s request'],
         quote=('If the Minister considers that it is not possible to apply any of the regulations, the Minister may, on '
          'his or her own initiative or on the request of an employer, approve another method or methods of defining '
          'and determining insurable earnings and determining the premiums payable for them.'),
         def_links=['EI-81-MIN', 'EI-2-EMPLOYER', 'EI-2-IE']),
    rule('EI-108-3', '108(3)', '108', 'power', 'the Minister of National Revenue', 'May alter or rescind an approved method at any time subject to any conditions considered appropriate.',
         overrides=[{'kind': 'subjectTo',
           'target': 'conditions the Minister considers appropriate',
           'words': 'subject to such conditions, if any, as the Minister considers appropriate',
           'note': 'textual scope or condition'}],
         quote=('The Minister may at any time alter or rescind the approved method, subject to such conditions, if any, as '
          'the Minister considers appropriate.'),
         def_links=['EI-81-MIN']),
    rule('EI-108-4', '108(4)', '108', 'definition', 'the Act', 'Paragraph (1)(p) regulations prescribing or providing for a subsection 82(1) matter take effect when published in the Canada Gazette, or a later or earlier day specified in the regulation.',
         quote=('take effect on the day they are published in the Canada Gazette or on any later or earlier day specified '
          'in the regulations.'),
         def_links=['EI-2-PRESCRIBED']),
    rule('EI-96-9B', '96(9)', '96', 'duty', 'the authority allocating the refund', 'Allocate the refund among the associated employers in the prescribed manner; the details of that manner are not encoded.',
         conditions=['associated employers under this subsection'],
         quote='any refund shall be allocated to them in the prescribed manner.',
         def_links=['EI-2-EMPLOYER', 'EI-2-PRESCRIBED']),
    rule('EI-2-SUPPORT', '2(1)', '2', 'definition', 'the Act', 'An employment support measure is a measure established under section 59; the substantive section 59 grant is outside this slice.',
         quote='employment support measure means a measure established under section 59;'),
    rule('EI-2-OVERPAY', '2(1)', '2', 'definition', 'the Act', 'Overpayment of benefits excludes a Part VII benefit repayment.',
         quote='overpayment of benefits does not include a benefit repayment as described in Part VII;'),
    rule('EI-2-BENEFITS', '2(1)', '2', 'definition', 'the Act', 'Benefits means unemployment benefits payable under Part I, VII.1 or VIII.',
         quote='benefits means unemployment benefits payable under Part I, VII.1 or VIII;'),
    rule('EI-80-1-1', '80.1(1)', '80.1', 'power', 'the Commission with Governor in Council approval', 'May make regulations respecting payment of interest on amounts owing to the Crown under this Act, except under Parts IV and VII. Paragraphs (a) to (c) are illustrative, not exhaustive.',
         conditions=['Governor in Council approval', 'amount owing under this Act, other than Parts IV and VII'],
         quote=('may, with the approval of the Governor in Council, make regulations respecting the payment of interest on '
          'amounts owing to Her Majesty under this Act, other than Parts IV and VII, including regulations '
          'prescribing'),
         def_links=['EI-2-COMMISSION']),
    rule('EI-88-6-THIRD-PARTY', '88(6)', '88', 'definition', 'the Act', 'For section 88, third party means the person on whom the Minister proposes to impose a subsection (5) requirement about one or more unnamed persons.',
         quote='in this section referred to as a “third party”',
         def_links=['EI-81-MIN']),
    rule('EI-88-7-GROUP', '88(7)', '88', 'definition', 'the Act', 'For section 88, group refers to more than one unnamed person to whom a proposed subsection (5) requirement relates.',
         quote='more than one unnamed person, in this section referred to as the “group”'),
]
COMBOS = [
    ("EI-67", "70", "subjectTo"),
    ("EI-68", "70", "subjectTo"),
    ("EI-68", "69(1)", "subjectTo"),
    ("EI-68", "69(2)", "subjectTo"),
    ("EI-82-4", "82(5)", "subjectTo"),
    ("EI-82-01-1", "82.01(2)", "subjectTo"),
    ("EI-82-9AI", "82(9)(b)", "subjectTo"),
    ("EI-88-1A", "88(2)", "subjectTo"),
    ("EI-88-5A", "88(6)", "subjectTo"),
    ("EI-66-1", "66(7)", "subjectTo"),
    ("EI-66-32-2", "66(7)", "exception"),
]
EVALUATOR = """
/-- Compute the base employee premium using an externally supplied applicable fraction.
    This expression does not itself select rates or apply deduction restrictions. -/
def employeePremium (applicablePremiumRate insurableEarnings : Amount) : Amount :=
  evalExpr [("applicablePremiumRate", applicablePremiumRate), ("insurableEarnings", insurableEarnings)]
    (rule_EI_67.formula.getD (.lit (Amount.ofInt 0)))

/-- Compute the base employer premium before section 69 reductions. -/
def employerPremium (requiredEmployeePremiums : Amount) : Amount :=
  evalExpr [("requiredEmployeePremiums", requiredEmployeePremiums)]
    (rule_EI_68.formula.getD (.lit (Amount.ofInt 0)))

/-- Test only the condition in subsection 82(2); the caller supplies the section 4 maximum. -/
def deductionBarReached (earningsPaidByThisEmployer maximumYearlyInsurableEarnings : Amount) : Bool :=
  amountLe maximumYearlyInsurableEarnings earningsPaidByThisEmployer

/-- Test only the minimum employee-share condition in section 69(1). -/
def meetsMinimumEmployeeShare (employeeBenefit employerPremiumReduction : Amount) : Bool :=
  amountLe
    (evalExpr [("employerPremiumReduction", employerPremiumReduction)]
      (rule_EI_69_1.formula.getD (.lit (Amount.ofInt 0))))
    employeeBenefit

/-- Compute only the amount defined by subsection 82.01(2), not eligibility. -/
def excessPaymentDeduction (itemDeduction actualAnnualDeductions annualDeductionsWithoutExcess : Amount) : Amount :=
  evalExpr [("itemDeduction", itemDeduction), ("actualAnnualDeductionsForInsuredPerson", actualAnnualDeductions),
            ("annualDeductionsForInsuredPersonWithoutExcess", annualDeductionsWithoutExcess)]
    (rule_EI_82_01_2.formula.getD (.lit (Amount.ofInt 0)))

/-- The extent of liability under subsection 86(4), assuming a distribution without the certificate. -/
def representativeLiability (amountsOwed distributedPropertyValue : Amount) : Amount :=
  evalExpr [("amountsOwed", amountsOwed), ("distributedPropertyValue", distributedPropertyValue)]
    (rule_EI_86_4A.formula.getD (.lit (Amount.ofInt 0)))

/-- Test only the default symmetric limit under subsection 66(7).
    The convention is 1 = 100%; 0.05 percentage points is 1/2000. -/
def withinDefaultRateChange (prior next : Amount) : Bool :=
  match rule_EI_66_7.amounts with
  | (_, cap) :: _ =>
      amountLe next (amountAdd prior cap) && amountLe prior (amountAdd next cap)
  | [] => false

/-- Compute the annual ceiling in section 78 for the specified estimated base. -/
def partTwoPaymentCeiling (estimatedDeductedInsurableEarnings : Amount) : Amount :=
  evalExpr [("estimatedDeductedInsurableEarnings", estimatedDeductedInsurableEarnings)]
    (rule_EI_78.formula.getD (.lit (Amount.ofInt 0)))

/-- Compute s. 96(5) arithmetic before the statutory eligibility and payment tests. -/
def employeeThresholdRefund (insuredEarningsForRefund deductedEmployeePremiums : Amount) : Amount :=
  evalExpr [("insuredEarningsForRefund", insuredEarningsForRefund), ("deductedEmployeePremiums", deductedEmployeePremiums)]
    (rule_EI_96_5.formula.getD (.lit (Amount.ofInt 0)))

/-- Compute s. 96(5.1) arithmetic before the statutory eligibility and payment tests. -/
def combinedThresholdRefund (totalEmploymentAndSelfEmploymentEarnings combinedEmployeeAndSelfEmploymentPremiums deductedEmployeePremiums : Amount) : Amount :=
  evalExpr [("totalEmploymentAndSelfEmploymentEarnings", totalEmploymentAndSelfEmploymentEarnings),
            ("combinedEmployeeAndSelfEmploymentPremiums", combinedEmployeeAndSelfEmploymentPremiums),
            ("deductedEmployeePremiums", deductedEmployeePremiums)]
    (rule_EI_96_5_1.formula.getD (.lit (Amount.ofInt 0)))

/-- Section 108(1)(c) prescribed penalty amount after meeting the non-compliance predicate. -/
def regulatoryNoncomplianceAmount (daysOfNoncompliance : Amount) : Amount :=
  evalExpr [("daysOfNoncompliance", daysOfNoncompliance)]
    (rule_EI_108_1C.formula.getD (.lit (Amount.ofInt 0)))

/-- Payment amount, after the separate eligibility checks for s. 96(8.7). -/
def cappedHistoricalRefund (priorEmployerPremium laterEmployerPremium : Amount) : Amount :=
  evalExpr [("priorEmployerPremium", priorEmployerPremium), ("laterEmployerPremium", laterEmployerPremium)]
    (rule_EI_96_8_7.formula.getD (.lit (Amount.ofInt 0)))

/-- The statutory minimum under section 106(3), limited by its aggregate ceiling. -/
def summaryFineMinimum (daysOfDefaultForSummaryFine : Amount) : Amount :=
  evalExpr [("daysOfDefaultForSummaryFine", daysOfDefaultForSummaryFine)]
    (rule_EI_106_3.formula.getD (.lit (Amount.ofInt 0)))
"""
GOLDEN = []
INTERACTIONS = []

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


def render_id_certificate(rules):
    """Keep Lean's kernel uniqueness theorem, with smaller decidable proof goals."""
    lines = [
        "/-- A duplicate-free list is unchanged by the repository's deduplicator. -/",
        "private theorem dedupOfNodup (xs : List String) (h : xs.Nodup) : xs.eraseDups = xs := by",
        "  induction xs with",
        "  | nil => rfl",
        "  | cons a tail ih =>",
        "    obtain ⟨ha, ht⟩ := List.nodup_cons.mp h",
        "    have hf : tail.filter (fun b => !(b == a)) = tail := by",
        "      apply List.filter_eq_self.mpr",
        "      intro b hb",
        "      have hba : b ≠ a := fun e => ha (e ▸ hb)",
        "      rw [beq_false_of_ne hba]",
        "      rfl",
        "    rw [List.eraseDups_cons, hf, ih ht]",
        "",
        f"private def idTail{len(rules)} : List String := []",
        f"private theorem nodupTail{len(rules)} : idTail{len(rules)}.Nodup := List.nodup_nil",
    ]
    for i in reversed(range(len(rules))):
        lines.extend([
            f"private def idTail{i} : List String := {lean_str(rules[i]['id'])} :: idTail{i+1}",
            f"private theorem nodupTail{i} : idTail{i}.Nodup :=",
            f"  List.nodup_cons.mpr ⟨by decide, nodupTail{i+1}⟩",
        ])
    return lines + [
        "",
        "theorem ids_unique : idsUnique rules = true := by",
        "  have h : (rules.map Rule.id).Nodup := nodupTail0",
        "  unfold idsUnique",
        "  rw [dedupOfNodup _ h, List.length_map]",
        "  exact BEq.rfl",
        "",
    ]


def render(rules, labels, definition_ids, combos, path):
    lines = [
        f"-- Generated by tools/rules_{BLOCK}.py from its encoded rule data. Do not edit by hand.",
        "-- Income Tax Act (I-3.3): rules block ita-ccb, Canada Child Benefit",
        "-- (Subdivision a.1, ss. 122.6 to 122.64 [122.64 repealed], closed over s. 122.6 and s. 252).",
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
    lines += render_id_certificate(rules)
    lines += [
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
