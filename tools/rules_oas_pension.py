#!/usr/bin/env python3
"""Rules layer block oas-pension: Old Age Security Act (O-9), Part I
(ss. 3 to 9.3), closed over the definitions in ss. 2 and 2.1 that
those provisions use.

Adapted from tools/rules_cwb.py (same checks, same rendering, same
typed-formula machinery). Claim: richardsondx/lean-canadian-law#5,
statement hash stmt-cbe338fd.

This tool is the checker and the renderer, not the encoder:

- it verifies, for every rule, that the rule's section exists in
  the structural layer (the parse cache's body section labels for
  O-9);
- it verifies that every quote, and every override's quoted words,
  is a verbatim substring of the provision's text in the official
  XML;
- it checks every defLink names an encoded definition rule, and
  every formula is well-formed;
- it computes each override edge's targetEncoded flag;
- it renders CaLaw/Rules/OldAgeSecurityPension.lean, whose theorems
  kernel-prove the internal checks of CaLaw/Rules.lean over the
  rendered data, evaluate the encoded formulas against the golden
  fact patterns (computed by hand from the statute before
  drafting), and prove the recorded combination facts;
- it writes results/oas-pension-rules.json.

Run: python3 tools/rules_oas_pension.py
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

# Rule data for oas-pension (Old Age Security Act O-9, Part I, ss. 3-9.3,
# closed over the definitions in ss. 2 and 2.1 they use).

def R(id, provision, section, kind, actor, statement, conditions, quote,
      overrides=(), formula=None, amounts=(), defLinks=()):
    return {"id": id, "provision": provision, "section": section, "kind": kind,
            "actor": actor, "statement": statement, "conditions": list(conditions),
            "overrides": [dict(kind=o[0], target=o[1], words=o[2], note=o[3]) for o in overrides],
            "quote": quote, "formula": formula,
            "amounts": [list(a) for a in amounts], "defLinks": list(defLinks)}

def v(n): return {"var": n}
def lit(s): return {"lit": s}

DATA = [
 # ---------------- definitions (s. 2, s. 2.1)
 R("OAS-D-ALLOWANCE", "2", "2", "definition", "the Act",
   "Allowance means the allowance authorized to be paid under Part III.",
   [], "allowance means the allowance authorized to be paid under Part III;"),
 R("OAS-D-APPLICANT", "2", "2", "definition", "the Act",
   "Applicant means a person who has applied, or is deemed to have applied, for a benefit, or with respect to whom an application for a benefit has been waived.",
   ["Includes a person deemed to have applied", "Includes a person for whom the application has been waived"],
   "applicant means a person who has applied, or is deemed to have applied, for a benefit, or with respect to whom an application for a benefit has been waived;",
   defLinks=["OAS-D-BENEFIT", "OAS-D-APPLICATION"]),
 R("OAS-D-APPLICATION", "2", "2", "definition", "the Act",
   "Application means an application for a benefit.", [],
   "application means an application for a benefit;", defLinks=["OAS-D-BENEFIT"]),
 R("OAS-D-BENEFIT", "2", "2", "definition", "the Act",
   "Benefit means a pension, supplement or allowance.", [],
   "benefit means a pension, supplement or allowance;",
   defLinks=["OAS-D-PENSION", "OAS-D-SUPPLEMENT", "OAS-D-ALLOWANCE"]),
 R("OAS-D-CPI", "2", "2", "definition", "the Act",
   "Consumer Price Index, with respect to any adjustment quarter, means the average for that adjustment quarter of the Consumer Price Index for Canada, as published by Statistics Canada under the authority of the Statistics Act, for each month in that adjustment quarter. The published monthly index itself lives outside the statute book.",
   ["Average of the monthly Consumer Price Index for Canada for each month in the adjustment quarter", "As published by Statistics Canada under the authority of the Statistics Act"],
   "Consumer Price Index , with respect to any adjustment quarter, means the average for that adjustment quarter of the Consumer Price Index for Canada, as published by Statistics Canada under the authority of the Statistics Act , for each month in that adjustment quarter;"),
 R("OAS-D-FAQ", "2", "2", "definition", "the Act",
   "First adjustment quarter, in relation to a payment quarter, means the three months commencing on the first day of November, February, May or August immediately before a payment quarter that commences on the first day of April, July, October or January respectively.",
   ["Payment quarter commencing April 1: three months commencing the preceding November 1", "Payment quarter commencing July 1: three months commencing the preceding February 1", "Payment quarter commencing October 1: three months commencing the preceding May 1", "Payment quarter commencing January 1: three months commencing the preceding August 1"],
   "first adjustment quarter , in relation to a payment quarter, means,",
   defLinks=["OAS-D-PAYQ", "OAS-D-PAYPERIOD"]),
 R("OAS-D-SAQ", "2", "2", "definition", "the Act",
   "Second adjustment quarter, in relation to a payment quarter, means the three months commencing on the first day of August, November, February or May immediately before a payment quarter that commences on the first day of April, July, October or January respectively.",
   ["Payment quarter commencing April 1: three months commencing the preceding August 1", "Payment quarter commencing July 1: three months commencing the preceding November 1", "Payment quarter commencing October 1: three months commencing the preceding February 1", "Payment quarter commencing January 1: three months commencing the preceding May 1"],
   "second adjustment quarter , in relation to a payment quarter, means,",
   defLinks=["OAS-D-PAYQ", "OAS-D-PAYPERIOD"]),
 R("OAS-D-MINISTER", "2", "2", "definition", "the Act",
   "Minister means the Minister of Employment and Social Development.", [],
   "Minister means the Minister of Employment and Social Development;"),
 R("OAS-D-PAYPERIOD", "2", "2", "definition", "the Act",
   "Payment period, in relation to a month, means (a) the fiscal year that includes the month, where the month is before April 1998; (b) the period from April 1, 1998 to June 30, 1999, where that period includes the month; and (c) after June 30, 1999, the period from July 1 of one year to June 30 of the next year that includes the month.",
   ["Branch (a): months before April 1998", "Branch (b): April 1, 1998 to June 30, 1999", "Branch (c): July 1 to June 30 periods after June 30, 1999"],
   "payment period , in relation to a month, means"),
 R("OAS-D-PAYQ", "2", "2", "definition", "the Act",
   "Payment quarter means a period of three months commencing on the first day of April, July, October or January in a payment period.", [],
   "payment quarter means a period of three months commencing on the first day of April, July, October or January in a payment period;",
   defLinks=["OAS-D-PAYPERIOD"]),
 R("OAS-D-PENSION", "2", "2", "definition", "the Act",
   "Pension means a monthly pension authorized to be paid under Part I.", [],
   "pension means a monthly pension authorized to be paid under Part I;"),
 R("OAS-D-PENSIONER", "2", "2", "definition", "the Act",
   "Pensioner means a person whose application for a pension has been approved.", [],
   "pensioner means a person whose application for a pension has been approved;",
   defLinks=["OAS-D-APPLICATION", "OAS-D-PENSION"]),
 R("OAS-D-PRESCRIBED", "2", "2", "definition", "the Act",
   "Prescribed means prescribed by the regulations. The regulations themselves (Old Age Security Regulations) are not encoded.", [],
   "prescribed means prescribed by the regulations;"),
 R("OAS-D-RELEASE", "2", "2", "definition", "the Act",
   "Release, in relation to a person who has been incarcerated, means release from custody on earned remission, at the expiry of a sentence, or on parole or statutory release that has not been terminated or revoked.",
   ["Parole or statutory release counts only if not terminated or revoked"],
   "release , in relation to a person who has been incarcerated, means release from custody on earned remission, at the expiry of a sentence, or on parole or statutory release that has not been terminated or revoked."),
 R("OAS-D-SUPPLEMENT", "2", "2", "definition", "the Act",
   "Supplement means a monthly guaranteed income supplement authorized to be paid under Part II.", [],
   "supplement means a monthly guaranteed income supplement authorized to be paid under Part II;"),
 R("OAS-D-FULLAMT", "2.1(1)", "2.1", "definition", "the Act",
   "In this Act, a reference to the amount of a full monthly pension means the amount of a full monthly pension as calculated in accordance with section 7 that has not been increased under subsection 7.1(1) or (2).",
   ["The amount is the section 7 amount", "Excludes any increase under subsection 7.1(1) or (2)"],
   "In this Act, a reference to the amount of a full monthly pension means the amount of a full monthly pension, as it is calculated in accordance with section 7, that has not been increased under subsection 7.1(1) or (2).",
   defLinks=["OAS-7-1", "OAS-7-2", "OAS-7-3", "OAS-7-5", "OAS-7.1-1", "OAS-7.1-2", "OAS-D-PENSION"]),
 # ---------------- s. 3
 R("OAS-3-1a", "3(1)(a)", "3", "permission", "the Minister, paying a full monthly pension",
   "Subject to this Act and the regulations, a full monthly pension may be paid to every person who was a pensioner on July 1, 1977.",
   ["The person was a pensioner on July 1, 1977"],
   "every person who was a pensioner on July 1, 1977;",
   overrides=[("subjectTo", "this Act and the regulations", "Subject to this Act and the regulations", "The chapeau of s. 3(1) governs paragraphs (a), (b) and (c).")],
   defLinks=["OAS-D-PENSIONER", "OAS-D-PENSION"]),
 R("OAS-3-1b", "3(1)(b)", "3", "permission", "the Minister, paying a full monthly pension",
   "Subject to this Act and the regulations, a full monthly pension may be paid to every person who on July 1, 1977 was not a pensioner but had attained 25 years of age and resided in Canada (or, if not residing in Canada, had resided in Canada for any period after attaining 18 years of age or possessed a valid immigration visa), who has attained 65 years of age, and who has resided in Canada for the ten years immediately preceding approval of the application or, failing that, was present in Canada after 18 and before those ten years for an aggregate period at least three times the aggregate absences during those ten years and has resided in Canada for at least one year immediately preceding approval.",
   ["On July 1, 1977: not a pensioner, had attained 25 years of age, and resided in Canada, or if not resident had resided in Canada for any period after 18 or possessed a valid immigration visa",
    "Has attained 65 years of age",
    "Resided in Canada for the ten years immediately preceding the day the application is approved; or, if not, after 18 was present in Canada before those ten years for an aggregate period at least three times the aggregate absences during those ten years, and resided in Canada for at least one year immediately preceding approval"],
   "has resided in Canada for the ten years immediately preceding the day on which that person’s application is approved or, if that person has not so resided, has, after attaining eighteen years of age, been present in Canada prior to those ten years for an aggregate period at least equal to three times the aggregate periods of absence from Canada during those ten years, and has resided in Canada for at least one year immediately preceding the day on which that person’s application is approved; and",
   overrides=[("subjectTo", "this Act and the regulations", "Subject to this Act and the regulations", "")],
   amounts=[("age on July 1, 1977", 25, 1), ("adult residence age", 18, 1), ("pension age", 65, 1), ("residence period preceding approval in years", 10, 1), ("presence multiple of absences", 3, 1), ("minimum residence immediately preceding approval in years", 1, 1)],
   defLinks=["OAS-D-PENSIONER", "OAS-D-APPLICATION", "OAS-D-PENSION"]),
 R("OAS-3-1c", "3(1)(c)", "3", "permission", "the Minister, paying a full monthly pension",
   "Subject to this Act and the regulations, a full monthly pension may be paid to every person who was not a pensioner on July 1, 1977, has attained 65 years of age, and has resided in Canada after attaining 18 years of age and before the day the application is approved for an aggregate period of at least forty years.",
   ["Was not a pensioner on July 1, 1977", "Has attained 65 years of age", "Resided in Canada after attaining 18 and before the day the application is approved for an aggregate period of at least 40 years"],
   "has resided in Canada after attaining eighteen years of age and prior to the day on which that person’s application is approved for an aggregate period of at least forty years.",
   overrides=[("subjectTo", "this Act and the regulations", "Subject to this Act and the regulations", "")],
   amounts=[("pension age", 65, 1), ("adult residence age", 18, 1), ("full pension residence years", 40, 1)],
   defLinks=["OAS-D-PENSIONER", "OAS-D-APPLICATION", "OAS-D-PENSION"]),
 R("OAS-3-2", "3(2)", "3", "permission", "the Minister, paying a partial monthly pension",
   "Subject to this Act and the regulations, a partial monthly pension may be paid for any month in a payment quarter to every person who is not eligible for a full monthly pension under subsection 3(1), has attained 65 years of age, and has resided in Canada after attaining 18 years of age and before the day the application is approved for an aggregate of at least ten but less than forty years; where that aggregate period is less than twenty years, the person must also have been resident in Canada on the day preceding the day the application is approved.",
   ["Not eligible for a full monthly pension under subsection 3(1)", "Has attained 65 years of age", "Resided in Canada after attaining 18 and before approval for an aggregate period of at least 10 years but less than 40 years", "Where that aggregate period is less than 20 years, resident in Canada on the day preceding the day the application is approved", "Paid for any month in a payment quarter"],
   "a partial monthly pension may be paid for any month in a payment quarter to every person who is not eligible for a full monthly pension under subsection (1) and",
   overrides=[("subjectTo", "this Act and the regulations", "Subject to this Act and the regulations", "")],
   amounts=[("pension age", 65, 1), ("adult residence age", 18, 1), ("minimum residence years", 10, 1), ("full pension residence years", 40, 1), ("residence years below which residence at approval is required", 20, 1)],
   defLinks=["OAS-D-PAYQ", "OAS-D-APPLICATION", "OAS-D-PENSION"]),
 R("OAS-3-3", "3(3)", "3", "definition", "the Act, for the s. 3(3) computation",
   "Subject to subsection 7.1(3), the amount of a partial monthly pension for any month is the amount of the full monthly pension for that month multiplied by the aggregate period the applicant has resided in Canada after attaining 18 years of age and before the day the application is approved, determined under subsection 3(4), divided by 40 years. Formula: full x years / 40, where years is the rounded aggregate period.",
   ["The aggregate period is residence after attaining 18 years of age and before the day the application is approved", "The aggregate period is determined in accordance with subsection 3(4)", "The full monthly pension amount is the s. 2.1(1) amount"],
   "the amount of a partial monthly pension, for any month, shall bear the same relation to the amount of the full monthly pension for that month as the aggregate period that the applicant has resided in Canada after attaining 18 years of age and before the day on which the application is approved, determined in accordance with subsection (4), bears to 40 years.",
   overrides=[("subjectTo", "7.1(3)", "Subject to subsection 7.1(3)", "The greatest-amount rule of s. 7.1(3) can displace the s. 3(3) amount.")],
   formula={"mul": [v("full"), {"rate": ["1/40", v("years")]}]},
   amounts=[("adult residence age", 18, 1), ("denominator in years", 40, 1)],
   defLinks=["OAS-D-FULLAMT", "OAS-3-4", "OAS-D-APPLICANT", "OAS-D-APPLICATION", "OAS-D-PENSION"]),
 R("OAS-3-4", "3(4)", "3", "definition", "the Act, for the s. 3(3) calculation",
   "For calculating a partial monthly pension under subsection 3(3), the aggregate residence period is rounded down to the lower multiple of a year when it is not a whole number of years. The rounding is carried here in words; the s. 3(3) formula takes the already-rounded number of years as its input, because the expression type has no rounding operation.",
   ["Applies only for calculating a partial monthly pension under subsection 3(3)", "Rounded to the lower multiple of a year when not a multiple of a year"],
   "the aggregate period described in that subsection shall be rounded to the lower multiple of a year when it is not a multiple of a year.",
   defLinks=["OAS-D-PENSION"]),
 R("OAS-3-5", "3(5)", "3", "prohibition", "the Minister, in respect of a partial pensioner",
   "Once a person's application for a partial monthly pension has been approved, the amount of monthly pension payable under Part I may not be increased on the basis of subsequent periods of residence in Canada.",
   ["The application for a partial monthly pension has been approved", "The increase would be based on periods of residence after approval"],
   "Once a person’s application for a partial monthly pension has been approved, the amount of monthly pension payable to that person under this Part may not be increased on the basis of subsequent periods of residence in Canada.",
   defLinks=["OAS-D-APPLICATION", "OAS-D-PENSION", "OAS-D-PENSIONER"]),
 # ---------------- s. 4, 4.1
 R("OAS-4-1", "4(1)", "4", "applicationGate", "a person who was not a pensioner on July 1, 1977",
   "A person who was not a pensioner on July 1, 1977 is eligible for a pension under Part I only if, on the day before the application is approved, the person is a Canadian citizen or legally resident in Canada, or, on the day before the person ceased to reside in Canada, the person was a Canadian citizen or legally resident in Canada. Legal residence is given meaning by regulations under s. 4(2), which are not encoded.",
   ["Applies to a person who was not a pensioner on July 1, 1977", "Branch (a): on the day preceding approval, a Canadian citizen or legally resident in Canada", "Branch (b): on the day preceding the day the person ceased to reside in Canada, a Canadian citizen or legally resident in Canada", "Either branch suffices"],
   "A person who was not a pensioner on July 1, 1977 is eligible for a pension under this Part only if",
   overrides=[("subjectTo", "3(1)(b)", "is eligible for a pension under this Part only if", "Gates the eligibility rules for persons who were not pensioners on July 1, 1977: ss. 3(1)(b), 3(1)(c) and 3(2)."),
              ("subjectTo", "3(1)(c)", "is eligible for a pension under this Part only if", ""),
              ("subjectTo", "3(2)", "is eligible for a pension under this Part only if", "")],
   defLinks=["OAS-D-PENSIONER", "OAS-D-PENSION", "OAS-D-APPLICATION"]),
 R("OAS-4-2", "4(2)", "4", "power", "the Governor in Council",
   "The Governor in Council may make regulations respecting the meaning of legal residence for the purposes of subsection 4(1).", [],
   "The Governor in Council may make regulations respecting the meaning of legal residence for the purposes of subsection (1)."),
 R("OAS-4.1-PRES", "4.1", "4.1", "definition", "the Act",
   "If the Minister intends to waive the requirement for an application under subsection 5(4) and the information available to the Minister includes the prescribed information, the person is presumed, in the absence of evidence to the contrary, to have met the residence requirements of subparagraph 3(1)(b)(iii) or (c)(iii) or paragraph 3(2)(b), or the legal residence requirements of paragraph 4(1)(a) or (b).",
   ["The Minister intends to waive the application requirement under subsection 5(4)", "The information available to the Minister under this Act includes the prescribed information", "The presumption yields to evidence to the contrary"],
   "the person is presumed, in the absence of evidence to the contrary, to have met the requirements of",
   overrides=[("deeming", "residence requirements of subparagraph 3(1)(b)(iii) or (c)(iii) or paragraph 3(2)(b), or paragraph 4(1)(a) or (b)", "the person is presumed, in the absence of evidence to the contrary, to have met the requirements of", "A rebuttable presumption, carried as a deeming edge; the presumed requirements are parts of encoded rules, named in words.")],
   defLinks=["OAS-D-MINISTER", "OAS-D-PRESCRIBED", "OAS-D-APPLICATION"]),
 # ---------------- s. 5, 5.1, 6
 R("OAS-5-1", "5(1)", "5", "prohibition", "the Minister",
   "No pension may be paid to any person unless the person is qualified under subsection 3(1) or (2), an application has been made by or on behalf of the person, and the application has been approved; and, except as provided in this Act, no pension may be paid in respect of any period before the day the application is approved.",
   ["The person is qualified under subsection 3(1) or (2)", "An application has been made by or on behalf of the person", "The application has been approved", "Except as provided in this Act, no payment for a period before the day of approval"],
   "No pension may be paid to any person unless that person is qualified under subsection 3(1) or (2), an application therefor has been made by or on behalf of that person and the application has been approved,",
   overrides=[("exception", "this Act", "except as provided in this Act", "Retroactive approval under s. 8(1)-(2) is one such provision.")],
   defLinks=["OAS-D-PENSION", "OAS-D-APPLICATION"]),
 R("OAS-5-2", "5(2)", "5", "power", "the Minister",
   "Where an allowance ceases to be payable to a person because the person reached 65 years of age, the Minister may deem an application under subsection 5(1) to have been made by that person and approved on the day the person reached that age.",
   ["An allowance ceases to be payable to the person by reason of reaching 65 years of age"],
   "the Minister may deem an application under subsection (1) to have been made by that person and approved, on the day on which the person reached that age.",
   overrides=[("deeming", "an application under subsection 5(1) made and approved", "the Minister may deem an application under subsection (1) to have been made by that person and approved", "")],
   amounts=[("age at which the allowance ceases", 65, 1)],
   defLinks=["OAS-D-ALLOWANCE", "OAS-D-APPLICATION", "OAS-D-MINISTER"]),
 R("OAS-5-3", "5(3)", "5", "prohibition", "the Minister, in respect of an incarcerated person",
   "No pension may be paid for a period of incarceration, other than its first month, to a person subject to a sentence of imprisonment to be served in a penitentiary under an Act of Parliament, or a sentence exceeding 90 days to be served in a prison as defined in subsection 2(1) of the Prisons and Reformatories Act where the province has an agreement under section 41 of the Department of Employment and Social Development Act.",
   ["The first month of the period of incarceration is excluded", "Branch (a): sentence to be served in a penitentiary by virtue of any Act of Parliament", "Branch (b): sentence exceeding 90 days to be served in a prison as defined in subsection 2(1) of the Prisons and Reformatories Act, where the province has entered into an agreement under section 41 of the Department of Employment and Social Development Act"],
   "No pension may be paid in respect of a period of incarceration — exclusive of the first month of that period — to a person who is subject to a sentence of imprisonment",
   amounts=[("minimum sentence length for provincial prisons in days", 90, 1)],
   defLinks=["OAS-D-PENSION"]),
 R("OAS-5-4", "5(4)", "5", "power", "the Minister",
   "The Minister may, on the day a person attains 65 years of age, waive the application requirement in subsection 5(1) if satisfied, based on information available under this Act, that the person is qualified under subsection 3(1) or (2) for payment of a pension.",
   ["Exercised on the day the person attains 65 years of age", "The Minister is satisfied, on information available under this Act, that the person is qualified under subsection 3(1) or (2)"],
   "The Minister may, on the day on which a person attains 65 years of age, waive the requirement referred to in subsection (1) for an application",
   overrides=[("exception", "5(1)", "waive the requirement referred to in subsection (1) for an application", "The waiver disapplies the application condition of s. 5(1).")],
   amounts=[("waiver age", 65, 1)], defLinks=["OAS-D-MINISTER", "OAS-D-APPLICATION", "OAS-D-PENSION"]),
 R("OAS-5-5", "5(5)", "5", "duty", "the Minister",
   "If the Minister intends to waive the application requirement for a person, the Minister must notify the person in writing of that intention and provide the information on which the Minister intends to rely to approve payment of a pension.",
   ["The Minister intends to waive the requirement for an application", "Notice is in writing"],
   "the Minister shall notify the person in writing of that intention and provide them with the information on which the Minister intends to rely to approve the payment of a pension.",
   defLinks=["OAS-D-MINISTER", "OAS-D-APPLICATION", "OAS-D-PENSION"]),
 R("OAS-5-6", "5(6)", "5", "duty", "a person notified under subsection 5(5)",
   "The person must, before the day they attain 65 years of age, file with the Minister a statement correcting any inaccuracies in the information provided by the Minister under subsection 5(5).",
   ["Filed before the day the person attains 65 years of age"],
   "The person shall, before the day on which they attain 65 years of age, file with the Minister a statement in which the person corrects any inaccuracies in the information provided by the Minister under subsection (5).",
   amounts=[("age deadline", 65, 1)], defLinks=["OAS-D-MINISTER"]),
 R("OAS-5-7", "5(7)", "5", "permission", "a person notified under subsection 5(5)",
   "The person may, before the day they attain 65 years of age, decline a waiver of the application requirement by notifying the Minister in writing.",
   ["Before the day the person attains 65 years of age", "Notice in writing to the Minister"],
   "The person may, before the day on which they attain 65 years of age, decline a waiver of the requirement for an application by notifying the Minister in writing of their decision to do so.",
   amounts=[("age deadline", 65, 1)], defLinks=["OAS-D-MINISTER", "OAS-D-APPLICATION"]),
 R("OAS-5-8", "5(8)", "5", "power", "the Minister",
   "Even if the application requirement is intended to be waived under subsection 5(4), the Minister may, before the day the person attains 65 years of age, require the person to make an application, and must then notify the person in writing of that requirement.",
   ["Before the day the person attains 65 years of age", "The requirement for an application is intended to be waived in respect of the person under subsection 5(4)"],
   "the Minister may, before the day on which the person attains 65 years of age, require that the person make an application for payment of a pension",
   overrides=[("notwithstanding", "5(4)", "Even if the requirement for an application is intended to be waived in respect of a person under subsection (4)", "")],
   amounts=[("age deadline", 65, 1)], defLinks=["OAS-D-MINISTER", "OAS-D-APPLICATION", "OAS-D-PENSION"]),
 R("OAS-5.1-1", "5.1(1)", "5.1", "permission", "an applicant for a pension",
   "An applicant may withdraw an application for a pension by written notice to the Minister at any time before payment of the pension commences.",
   ["Written notice to the Minister", "Before payment of the pension commences"],
   "An applicant may withdraw an application for a pension by giving a written notice of their withdrawal to the Minister at any time before payment of the pension commences.",
   defLinks=["OAS-D-APPLICANT", "OAS-D-APPLICATION", "OAS-D-MINISTER", "OAS-D-PENSION"]),
 R("OAS-5.1-2", "5.1(2)", "5.1", "prohibition", "the Minister",
   "An application withdrawn under subsection 5.1(1) must not afterwards be used to determine the applicant's eligibility for a pension.", ["The application for a pension has been withdrawn under subsection 5.1(1)"],
   "the withdrawn application shall not after that time be used for the purpose of determining the applicant’s eligibility for a pension.",
   defLinks=["OAS-D-APPLICATION", "OAS-D-APPLICANT", "OAS-D-PENSION"]),
 R("OAS-6", "6", "6", "power", "the Minister",
   "Subject to the conditions specified in the regulations, the Minister is entitled, to ascertain the age of a pensioner or applicant, to obtain from Statistics Canada on request any information about their age contained in census returns taken more than thirty years before the request.",
   ["For the purpose of ascertaining the age of a pensioner or applicant", "Only census returns taken more than thirty years before the date of the request"],
   "the Minister is entitled, for the purpose of ascertaining the age of any pensioner or any applicant for a pension, to obtain from Statistics Canada, on request, any information respecting the age of a pensioner or applicant that is contained in the returns of any census taken more than thirty years before the date of the request.",
   overrides=[("subjectTo", "the regulations", "Subject to the conditions specified in the regulations", "")],
   amounts=[("census age in years", 30, 1)], defLinks=["OAS-D-MINISTER", "OAS-D-PENSIONER", "OAS-D-APPLICANT", "OAS-D-PENSION"]),
 # ---------------- s. 7
 R("OAS-7-1", "7(1)", "7", "definition", "the Act",
   "The amount of the full monthly pension for a month in the payment quarter commencing January 1, 1985 is $273.80. This is the base from which s. 7(2) indexes.",
   ["Applies to the payment quarter commencing on January 1, 1985"],
   "The amount of the full monthly pension that may be paid to any person for a month in the payment quarter commencing on January 1, 1985 is two hundred and seventy-three dollars and eighty cents.",
   formula=lit("27380/100"), amounts=[("base full monthly pension", 27380, 100)],
   defLinks=["OAS-D-PAYQ", "OAS-D-PENSION"]),
 R("OAS-7-2", "7(2)", "7", "definition", "the Act, for a person authorized to be paid a full monthly pension",
   "The full monthly pension is adjusted quarterly, in the manner prescribed by regulation, so that the amount for a month in any payment quarter commencing after March 31, 1985 is the amount that might have been paid for a month in the preceding three months multiplied by the ratio of the Consumer Price Index for the first adjustment quarter to that for the second adjustment quarter relating to that payment quarter. Formula: prev x cpiRatio, where cpiRatio is that ratio supplied as an input (the expression type has no division of variables).",
   ["A full monthly pension has been authorized to be paid to the person", "Payment quarters commencing after March 31, 1985", "The manner of adjustment is prescribed by regulation"],
   "the amount of the pension shall be adjusted quarterly, in such manner as may be prescribed by regulation, so that the amount that may be paid to that person for a month in any payment quarter commencing after March 31, 1985 is the amount obtained by multiplying",
   formula={"mul": [v("prev"), v("cpiRatio")]},
   defLinks=["OAS-D-CPI", "OAS-D-FAQ", "OAS-D-SAQ", "OAS-D-PAYQ", "OAS-D-PRESCRIBED"]),
 R("OAS-7-3", "7(3)", "7", "definition", "the Act",
   "Notwithstanding subsection 7(2), the full monthly pension for any month in a payment quarter is not less than the full monthly pension for any month in the three months immediately before that payment quarter. Formula: the greater of the s. 7(2) adjusted amount and the previous amount.",
   ["Compared with the three month period immediately before the payment quarter"],
   "the amount of a full monthly pension that may be paid to a pensioner for any month in a payment quarter shall be not less than the amount of the full monthly pension that was or may be paid to a pensioner for any month in the three month period immediately before that payment quarter.",
   overrides=[("notwithstanding", "7(2)", "Notwithstanding subsection (2)", "The no-decrease floor overrides the CPI multiplication.")],
   formula={"greater": [v("adjusted"), v("prev")]}, defLinks=["OAS-D-PAYQ", "OAS-D-PENSIONER", "OAS-D-PENSION"]),
 R("OAS-7-4", "7(4)", "7", "prohibition", "the Act, in adjusting the full monthly pension",
   "Where the Consumer Price Index for the first adjustment quarter is lower than for the second adjustment quarter relating to a payment quarter, no adjustment is made under subsection 7(2) for that payment quarter, nor for any later payment quarter until the first adjustment quarter index for a later payment quarter is higher than the second adjustment quarter index of the payment quarter that triggered the stop; that earlier second adjustment quarter is then deemed to be the second adjustment quarter for the later payment quarter.",
   ["Triggered where the first adjustment quarter index is lower than the second adjustment quarter index", "Paragraph (a): no adjustment for that payment quarter", "Paragraph (b): no adjustment for subsequent payment quarters until the first adjustment quarter index exceeds the triggering payment quarter's second adjustment quarter index"],
   "no pension adjustment shall be made pursuant to subsection (2) in respect of that payment quarter; and",
   overrides=[("exception", "7(2)", "no pension adjustment shall be made pursuant to subsection (2) in respect of that payment quarter; and", "Suspends the s. 7(2) indexation when the CPI falls."),
              ("exception", "7(2)", "no pension adjustment shall be made pursuant to that subsection in respect of any subsequent payment quarter until", "Paragraph (b) carries the suspension forward to later payment quarters."),
              ("deeming", "the second adjustment quarter relating to the subsequent payment quarter", "shall be deemed to be the second adjustment quarter that relates to that subsequent payment quarter", "The base quarter carries forward so indexation resumes from the pre-decline index.")],
   defLinks=["OAS-D-CPI", "OAS-D-FAQ", "OAS-D-SAQ", "OAS-D-PAYQ", "OAS-D-PENSION"]),
 R("OAS-7-5", "7(5)", "7", "definition", "the Act, for a person who has attained 75 years of age",
   "Beginning in the payment quarter commencing July 1, 2022, for the period beginning in the month after the month a person attains 75 years of age, the full monthly pension as calculated under subsections 7(1) to (4) is increased by 10%. Formula: full + 10/100 x full.",
   ["Beginning in the payment quarter commencing on July 1, 2022", "For the period beginning in the month after the month the person attains 75 years of age", "Applies to the amount calculated under subsections 7(1) to (4)"],
   "for the period that begins in the month after the month in which a person attains 75 years of age, the amount of the full monthly pension, as it is calculated in accordance with subsections (1) to (4), is increased by 10%.",
   formula={"add": [v("full"), {"rate": ["10/100", v("full")]}]},
   amounts=[("age", 75, 1), ("increase rate", 10, 100)], defLinks=["OAS-D-PAYQ", "OAS-7-1", "OAS-7-2", "OAS-7-3", "OAS-D-PENSION"]),
 # ---------------- s. 7.1
 R("OAS-7.1-1", "7.1(1)", "7.1", "definition", "the Act, for a person who applies after becoming qualified for a full monthly pension",
   "If a person applies after becoming qualified for a full monthly pension, the pension as calculated under subsections 7(1) to (4) is increased by 0.6% for each month from the month after the month the person becomes qualified to the month the application is approved. Formula: full x (1 + 0.6/100 x months), where months is the count of deferral months after the s. 7.1(4) limits.",
   ["The person applies after becoming qualified to receive a full monthly pension", "Months counted begin in the month after qualification and end in the month of approval", "Applies to the amount calculated under subsections 7(1) to (4)"],
   "If a person applies for their pension after they become qualified to receive a full monthly pension, the amount of that pension, as it is calculated in accordance with subsections 7(1) to (4), is increased by 0.6% for each month in the period that begins in the month after the month in which the person becomes qualified for that pension and that ends in the month in which the person’s application is approved.",
   formula={"mul": [v("full"), {"add": [lit("1"), {"rate": ["6/1000", v("months")]}]}]},
   amounts=[("monthly deferral increase", 6, 1000)], defLinks=["OAS-D-APPLICATION", "OAS-7-1", "OAS-7-2", "OAS-7-3"]),
 R("OAS-7.1-2", "7.1(2)", "7.1", "definition", "the Act, for a person who applies after becoming qualified for a partial monthly pension",
   "If a person applies after becoming qualified for a partial monthly pension, the pension as calculated under subsection 3(3), without regard to subsection 7(5), at the time the person becomes qualified, is increased by 0.6% for each month from the month after that time to the month the application is approved. Formula: partialAtQual x (1 + 0.6/100 x months).",
   ["The person applies after becoming qualified to receive a partial monthly pension", "The base amount is the s. 3(3) amount at the time the person becomes qualified, without regard to subsection 7(5)", "Months counted begin in the month after qualification and end in the month of approval"],
   "the amount of that pension, as it is calculated in accordance with subsection 3(3) without regard to subsection 7(5), at the time that they become qualified for that pension, is increased by 0.6% for each month in the period that begins in the month after that time and that ends in the month in which the person’s application is approved.",
   formula={"mul": [v("partialAtQual"), {"add": [lit("1"), {"rate": ["6/1000", v("months")]}]}]},
   amounts=[("monthly deferral increase", 6, 1000)], defLinks=["OAS-3-3", "OAS-D-APPLICATION", "OAS-7-5"]),
 R("OAS-7.1-3", "7.1(3)", "7.1", "definition", "the Act, for a person qualified to receive a monthly pension",
   "A person qualified to receive a monthly pension receives, unless they decide otherwise, the greatest of (a) the full monthly pension increased under s. 7.1(1), if qualified for a full pension, (b) the partial monthly pension increased under s. 7.1(2), and (c) the partial monthly pension calculated under s. 3(3) at the time the application is approved. Formula: greatest of fullDeferred, partialDeferred and partialAtApproval; an amount that does not apply to the person is supplied as zero.",
   ["Unless the person decides otherwise", "Amount (a) applies only if the person is qualified to receive a full monthly pension"],
   "A person who is qualified to receive a monthly pension shall, unless they decide otherwise, receive the greatest of the following amounts:",
   formula={"greater": [{"greater": [v("fullDeferred"), v("partialDeferred")]}, v("partialAtApproval")]},
   defLinks=["OAS-7.1-1", "OAS-7.1-2", "OAS-3-3", "OAS-D-APPLICATION"]),
 R("OAS-7.1-4", "7.1(4)", "7.1", "prohibition", "the Act, in computing a deferral increase",
   "Despite subsections 7.1(1) and (2), a pension is not increased for any month before July 2013, after the month in which the person attains 70 years of age, or in which the pension would not be paid under subsection 5(3), or would be suspended under subsection 9(1) or (3), if the person were a pensioner. The months variable of the s. 7.1(1) and (2) formulas counts only months that survive these limits, so at most 60 months count after 65.",
   ["Paragraph (a): no increase for a month before July 2013", "Paragraph (b): no increase for a month after the month the person attains 70 years of age", "Paragraph (c): no increase for a month in which the pension would not be paid under subsection 5(3) or would be suspended under subsection 9(1) or (3), if the person were a pensioner"],
   "the amount of a pension is not increased for any month",
   overrides=[("notwithstanding", "7.1(1)", "Despite subsections (1) and (2)", "Limits the deferral months counted under s. 7.1(1)."),
              ("notwithstanding", "7.1(2)", "Despite subsections (1) and (2)", "")],
   amounts=[("age after which no increase accrues", 70, 1)], defLinks=["OAS-D-PENSIONER", "OAS-D-PENSION"]),
 R("OAS-7.1-5", "7.1(5)", "7.1", "definition", "the Act, for a person who has attained 75 years of age",
   "Beginning in the payment quarter commencing July 1, 2022, for the period beginning in the month after the month a person attains 75 years of age, the full monthly pension as increased under s. 7.1(1) is increased by 10%. Formula: fullDeferred + 10/100 x fullDeferred.",
   ["Beginning in the payment quarter commencing on July 1, 2022", "For the period beginning in the month after the month the person attains 75 years of age", "Applies to the full monthly pension as increased under subsection 7.1(1)"],
   "the amount of the full monthly pension, as it is increased under subsection (1), is increased by 10%.",
   formula={"add": [v("fullDeferred"), {"rate": ["10/100", v("fullDeferred")]}]},
   amounts=[("age", 75, 1), ("increase rate", 10, 100)], defLinks=["OAS-7.1-1", "OAS-D-PAYQ", "OAS-D-PENSION"]),
 R("OAS-7.1-6", "7.1(6)", "7.1", "definition", "the Act, for a person who has attained 75 years of age",
   "Beginning in the payment quarter commencing July 1, 2022, for the period beginning in the month after the month a person attains 75 years of age, the partial monthly pension as increased under s. 7.1(2) is increased by 10%. Formula: partialDeferred + 10/100 x partialDeferred.",
   ["Beginning in the payment quarter commencing on July 1, 2022", "For the period beginning in the month after the month the person attains 75 years of age", "Applies to the partial monthly pension as increased under subsection 7.1(2)"],
   "the amount of the partial monthly pension, as it is increased under subsection (2), is increased by 10%.",
   formula={"add": [v("partialDeferred"), {"rate": ["10/100", v("partialDeferred")]}]},
   amounts=[("age", 75, 1), ("increase rate", 10, 100)], defLinks=["OAS-7.1-2", "OAS-D-PAYQ", "OAS-D-PENSION"]),
 # ---------------- s. 8
 R("OAS-8-1", "8(1)", "8", "duty", "the Minister",
   "Payment of a pension commences in the first month after the application has been approved; where an application is approved after the last day of the month in which it was received, the approval may be effective from a prescribed earlier date, not before the day the application was received.",
   ["Retroactive effect only where approval is after the last day of the month of receipt", "The earlier effective date is prescribed by regulation and not before the day of receipt"],
   "Payment of pension to any person shall commence in the first month after the application therefor has been approved,",
   defLinks=["OAS-D-APPLICATION", "OAS-D-PRESCRIBED", "OAS-D-PENSION"]),
 R("OAS-8-2", "8(2)", "8", "permission", "the Minister, approving an application",
   "Notwithstanding subsection 8(1), where an applicant attained 65 years of age before the day the application was received, approval may be effective from a prescribed earlier day, not before the later of one year before the day the application was received and the day the applicant attained 65 years of age.",
   ["The applicant attained 65 years of age before the day the application was received", "The earlier day is prescribed by regulation", "Not before the later of one year before receipt and the day the applicant attained 65"],
   "where a person who has applied to receive a pension attained the age of sixty-five years before the day on which the application was received, the approval of the application may be effective as of such earlier day, not before the later of",
   overrides=[("notwithstanding", "8(1)", "Notwithstanding subsection (1)", "Allows up to one year of retroactivity after age 65.")],
   amounts=[("pension age", 65, 1), ("maximum retroactivity in years", 1, 1)], defLinks=["OAS-D-APPLICATION", "OAS-D-PRESCRIBED", "OAS-D-APPLICANT", "OAS-D-PENSION"]),
 R("OAS-8-2.1", "8(2.1)", "8", "duty", "the Minister, for a person approved while incarcerated",
   "Despite subsection 8(1), if the application of a person described in subsection 5(3) is approved while the person is incarcerated, payment commences in respect of the month of release, but only after the person notifies the Minister in writing, before or after release.",
   ["The person is described in subsection 5(3)", "The application is approved while the person is incarcerated", "The person notifies the Minister in writing before or after release"],
   "if the application by a person described in subsection 5(3) is approved while that person is incarcerated, payment of their pension shall commence in respect of the month in which they are released but only after they notify the Minister in writing before or after their release.",
   overrides=[("notwithstanding", "8(1)", "Despite subsection (1)", "")],
   defLinks=["OAS-D-RELEASE", "OAS-D-MINISTER", "OAS-D-APPLICATION", "OAS-D-PENSION"]),
 R("OAS-8-3", "8(3)", "8", "duty", "the Minister",
   "Subject to this Act, the pension continues to be paid during the pensioner's lifetime and ceases with the payment for the month in which the pensioner dies.", [],
   "the pension shall continue to be paid during the lifetime of the pensioner and shall cease with the payment for the month in which the pensioner dies.",
   overrides=[("subjectTo", "this Act", "Subject to this Act", "Suspensions in s. 9 and cessation in s. 9.1 interrupt the duty.")],
   defLinks=["OAS-D-PENSIONER", "OAS-D-PENSION"]),
 # ---------------- s. 9
 R("OAS-9-1", "9(1)", "9", "prohibition", "the Minister, in respect of a pensioner outside Canada",
   "Where a pensioner has remained outside Canada after becoming a pensioner for six consecutive months, excluding the month of leaving, payment of the pension is suspended for any further period of absence, and may resume with the month the pensioner returns to Canada.",
   ["The pensioner left Canada before or after becoming a pensioner", "Remained outside Canada after becoming a pensioner for six consecutive months, exclusive of the month of leaving"],
   "payment of the pension for any period the pensioner continues to be absent from Canada after those six months shall be suspended, but payment may be resumed with the month in which the pensioner returns to Canada.",
   amounts=[("consecutive months outside Canada", 6, 1)], defLinks=["OAS-D-PENSIONER", "OAS-D-PENSION"]),
 R("OAS-9-2", "9(2)", "9", "permission", "the Minister, in respect of a pensioner outside Canada",
   "In the circumstances of subsection 9(1), payment may continue without suspension for any period outside Canada if the pensioner establishes that, when leaving Canada, the pensioner had resided in Canada for at least twenty years after attaining 18 years of age.",
   ["The pensioner establishes at least twenty years of residence in Canada after attaining 18, measured at the time of leaving"],
   "payment of the pension may be continued without suspension for any period the pensioner remains outside Canada if the pensioner establishes that at the time the pensioner left Canada the pensioner had resided in Canada for at least twenty years after attaining the age of eighteen years.",
   overrides=[("exception", "9(1)", "In the circumstances described in subsection (1), payment of the pension may be continued without suspension", "Twenty years' adult residence exempts the pensioner from the absence suspension.")],
   amounts=[("residence years", 20, 1), ("adult residence age", 18, 1)], defLinks=["OAS-D-PENSIONER", "OAS-D-PENSION"]),
 R("OAS-9-3", "9(3)", "9", "prohibition", "the Minister, in respect of a pensioner who ceases to reside in Canada",
   "Where a pensioner ceases to reside in Canada, before or after becoming a pensioner, payment is suspended six months after the end of the month in which residence ceased, and may resume with the month the pensioner resumes residence in Canada.",
   ["Ceasing to reside may occur before or after becoming a pensioner", "Suspension starts six months after the end of the month residence ceased"],
   "payment of the pension shall be suspended six months after the end of the month in which the pensioner ceased to reside in Canada, but payment may be resumed with the month in which the pensioner resumes residence in Canada.",
   amounts=[("months after ceasing residence", 6, 1)], defLinks=["OAS-D-PENSIONER", "OAS-D-PENSION"]),
 R("OAS-9-4", "9(4)", "9", "permission", "the Minister, in respect of a pensioner who ceases to reside in Canada",
   "In the circumstances of subsection 9(3), payment may continue without suspension if the pensioner establishes that, when ceasing to reside in Canada, the pensioner had resided in Canada for at least twenty years after attaining 18 years of age.",
   ["The pensioner establishes at least twenty years of residence in Canada after attaining 18, measured at the time residence ceased"],
   "payment of the pension may be continued without suspension if the pensioner establishes that at the time the pensioner ceased to reside in Canada the pensioner had resided in Canada for at least twenty years after attaining the age of eighteen years.",
   overrides=[("exception", "9(3)", "In the circumstances described in subsection (3), payment of the pension may be continued without suspension", "")],
   amounts=[("residence years", 20, 1), ("adult residence age", 18, 1)], defLinks=["OAS-D-PENSIONER", "OAS-D-PENSION"]),
 R("OAS-9-5", "9(5)", "9", "power", "the Minister",
   "Where a pensioner fails to comply with any provision of this Act or the regulations, payment of the pension may be suspended, and resumed when the pensioner has complied.",
   ["The pensioner fails to comply with any provision of this Act or the regulations", "Payment may be resumed once the pensioner has complied"],
   "Where a pensioner fails to comply with any of the provisions of this Act or the regulations, payment of the pension may be suspended, and where a pension is so suspended, payment may be resumed when the pensioner has complied with those provisions.",
   defLinks=["OAS-D-PENSIONER", "OAS-D-PENSION"]),
 # ---------------- s. 9.1, 9.2, 9.3
 R("OAS-9.1-1", "9.1(1)", "9.1", "permission", "a pensioner",
   "Any pensioner may request the Minister in writing that their pension cease to be payable.", ["The request is in writing"],
   "Any pensioner may make a request to the Minister in writing that their pension cease to be payable.",
   defLinks=["OAS-D-PENSIONER", "OAS-D-MINISTER", "OAS-D-PENSION"]),
 R("OAS-9.1-2", "9.1(2)", "9.1", "definition", "the Act",
   "A pension ceases to be payable on the last day of the month in which the Minister approves a request under subsection 9.1(1).", ["The Minister approves the request"],
   "A pension shall cease to be payable on the last day of the month in which the Minister approves a request under subsection (1).",
   defLinks=["OAS-D-MINISTER", "OAS-D-PENSION"]),
 R("OAS-9.1-3", "9.1(3)", "9.1", "permission", "a pensioner whose pension ceased under subsection 9.1(2)",
   "A pensioner whose pension ceased to be payable under subsection 9.1(2) may request the Minister in writing to reinstate it.", ["The request is in writing"],
   "A pensioner whose pension has ceased to be payable under subsection (2) may make a request in writing to the Minister that their pension be reinstated.",
   defLinks=["OAS-9.1-2", "OAS-D-PENSIONER", "OAS-D-MINISTER", "OAS-D-PENSION"]),
 R("OAS-9.1-4", "9.1(4)", "9.1", "duty", "the Minister",
   "A pension must be reinstated, with payment commencing in the later of the month after the Minister receives the reinstatement request and the month the pensioner chooses in the request.",
   ["Payment commences in the later of the month following receipt of the request and the month chosen in the request"],
   "A pension shall be reinstated and payment shall commence in the month following the month in which the Minister receives a request under subsection (3) or in the month chosen by the pensioner in the request, whichever is later.",
   defLinks=["OAS-D-MINISTER", "OAS-D-PENSION", "OAS-D-PENSIONER"]),
 R("OAS-9.2-RES", "9.2", "9.2", "duty", "the Minister",
   "Payment of a pension suspended under subsection 5(3) resumes in respect of the month the pensioner is released, but only after the pensioner notifies the Minister in writing before or after release.",
   ["The pension was suspended by virtue of subsection 5(3)", "The pensioner notifies the Minister in writing before or after release"],
   "Payment of a pension that is suspended by virtue of subsection 5(3) shall resume in respect of the month in which a pensioner is released but only after they notify the Minister in writing before or after their release.",
   defLinks=["OAS-D-RELEASE", "OAS-D-MINISTER", "OAS-D-PENSIONER", "OAS-D-PENSION"]),
 R("OAS-9.3-1", "9.3(1)", "9.3", "permission", "a pensioner",
   "A pensioner may, in the prescribed manner and within the prescribed time after payment has commenced, request cancellation of the pension.",
   ["In the prescribed manner", "Within the prescribed time after payment has commenced"],
   "A pensioner may, in the prescribed manner and within the prescribed time after payment of a pension has commenced, request cancellation of that pension.",
   defLinks=["OAS-D-PENSIONER", "OAS-D-PRESCRIBED", "OAS-D-PENSION"]),
 R("OAS-9.3-2", "9.3(2)", "9.3", "definition", "the Act, for a granted cancellation",
   "If a cancellation request is granted and every amount of pension and related supplement and allowance is repaid within the prescribed time, the application is deemed never to have been made and the pension is deemed for the purposes of this Act not to have been payable during the period in question.",
   ["The request is granted", "Every amount of pension and related supplement and allowance is repaid within the prescribed time"],
   "If the request is granted and the amount of any pension and related supplement and allowance is repaid within the prescribed time,",
   overrides=[("deeming", "the application for the pension", "the application for that pension is deemed never to have been made; and", "First deeming: the application is treated as never made."),
              ("deeming", "payability of the pension for the period", "the pension is deemed for the purposes of this Act not to have been payable during the period in question.", "Second deeming: the pension was never payable in the period.")],
   defLinks=["OAS-D-SUPPLEMENT", "OAS-D-ALLOWANCE", "OAS-D-PRESCRIBED", "OAS-D-APPLICATION", "OAS-D-PENSION"]),
]

KINDS = {"duty", "prohibition", "permission", "power", "definition",
         "penalty", "exemption", "applicationGate", "saving"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty",
          "exception", "deeming"}
VARS = {"full", "years", "prev", "cpiRatio", "adjusted", "months",
        "partialAtQual", "fullDeferred", "partialDeferred",
        "partialAtApproval"}

# Edge-existence combination theorems (rule id, target, kind).
COMBOS = [
    ("OAS-3-3", "7.1(3)", "subjectTo"),
    ("OAS-7-3", "7(2)", "notwithstanding"),
    ("OAS-7-4", "7(2)", "exception"),
    ("OAS-7.1-4", "7.1(1)", "notwithstanding"),
    ("OAS-7.1-4", "7.1(2)", "notwithstanding"),
    ("OAS-8-2", "8(1)", "notwithstanding"),
    ("OAS-8-2.1", "8(1)", "notwithstanding"),
    ("OAS-9-2", "9(1)", "exception"),
    ("OAS-9-4", "9(3)", "exception"),
    ("OAS-5-8", "5(4)", "notwithstanding"),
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


def render_amount(pair):
    return f"⟨{pair[0]}, {pair[1]}⟩"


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

/-- s. 3(3): the partial monthly pension from the full monthly
    pension and the rounded years of residence (s. 3(4)). -/
def partial33 (full years : Amount) : Amount :=
  evalExpr [("full", full), ("years", years)] (ruleFormula rule_OAS_3_3)

/-- s. 7(2): the quarterly CPI adjustment. -/
def cpiAdjusted (prev ratio : Amount) : Amount :=
  evalExpr [("prev", prev), ("cpiRatio", ratio)] (ruleFormula rule_OAS_7_2)

/-- s. 7(3): the no-decrease floor over the s. 7(2) amount. -/
def noDecrease (adjusted prev : Amount) : Amount :=
  evalExpr [("adjusted", adjusted), ("prev", prev)] (ruleFormula rule_OAS_7_3)

/-- s. 7(5): the age-75 increase of the full monthly pension. -/
def full75 (full : Amount) : Amount :=
  evalExpr [("full", full)] (ruleFormula rule_OAS_7_5)

/-- s. 7.1(1): the deferral increase of a full monthly pension. -/
def fullDeferred (full months : Amount) : Amount :=
  evalExpr [("full", full), ("months", months)] (ruleFormula rule_OAS_7_1_1)

/-- s. 7.1(2): the deferral increase of a partial monthly pension. -/
def partialDeferred (partialAtQual months : Amount) : Amount :=
  evalExpr [("partialAtQual", partialAtQual), ("months", months)] (ruleFormula rule_OAS_7_1_2)

/-- s. 7.1(3): the greatest of the three amounts. -/
def greatest713 (fd pd pa : Amount) : Amount :=
  evalExpr [("fullDeferred", fd), ("partialDeferred", pd), ("partialAtApproval", pa)] (ruleFormula rule_OAS_7_1_3)

/-- s. 7.1(5): the age-75 increase of a deferred full pension. -/
def fullDeferred75 (fd : Amount) : Amount :=
  evalExpr [("fullDeferred", fd)] (ruleFormula rule_OAS_7_1_5)
'''

GOLDEN = [
    ("golden_7_1_base_amount",
     "amountEq (evalExpr [] (ruleFormula rule_OAS_7_1)) ⟨27380, 100⟩ = true"),
    ("golden_F1_partial_27_years",
     "amountEq (partial33 (d 700) (d 27)) ⟨47250, 100⟩ = true"),
    ("golden_F2_full_deferred_24",
     "amountEq (fullDeferred (d 700) (d 24)) ⟨80080, 100⟩ = true"),
    ("golden_F3_full_deferred_60",
     "amountEq (fullDeferred (d 700) (d 60)) (d 952) = true"),
    ("golden_F4_full_age_75",
     "amountEq (full75 (d 700)) (d 770) = true"),
    ("golden_F4_deferred_age_75",
     "amountEq (fullDeferred75 (fullDeferred (d 700) (d 60))) ⟨104720, 100⟩ = true"),
    ("golden_F5_partial_deferred",
     "amountEq (partialDeferred (partial33 (d 700) (d 20)) (d 36)) ⟨42560, 100⟩ = true"),
    ("golden_F5_partial_at_approval",
     "amountEq (partial33 (d 700) (d 23)) ⟨40250, 100⟩ = true"),
    ("golden_F5_greatest",
     "amountEq (greatest713 (d 0) (partialDeferred (partial33 (d 700) (d 20)) (d 36)) (partial33 (d 700) (d 23))) ⟨42560, 100⟩ = true"),
    ("golden_F6_cpi_up",
     "amountEq (noDecrease (cpiAdjusted (d 700) ⟨1012, 1000⟩) (d 700)) ⟨70840, 100⟩ = true"),
    # Published figures, canada.ca (Oct-Dec 2026 quarter, checked
    # 2026-12-10): maximum OAS $762.50 at 65-74, $838.75 at 75+;
    # deferral table 7.2% a year up to 36% at 70; 14 months = 8.4%.
    ("golden_canada_ca_age75",
     "amountEq (full75 ⟨76250, 100⟩) ⟨83875, 100⟩ = true"),
    ("golden_canada_ca_defer_12",
     "amountEq (fullDeferred ⟨76250, 100⟩ (d 12)) ⟨81740, 100⟩ = true"),
    ("golden_canada_ca_defer_24",
     "amountEq (fullDeferred ⟨76250, 100⟩ (d 24)) ⟨87230, 100⟩ = true"),
    ("golden_canada_ca_defer_36",
     "amountEq (fullDeferred ⟨76250, 100⟩ (d 36)) ⟨92720, 100⟩ = true"),
    ("golden_canada_ca_defer_48",
     "amountEq (fullDeferred ⟨76250, 100⟩ (d 48)) ⟨98210, 100⟩ = true"),
    ("golden_canada_ca_defer_60",
     "amountEq (fullDeferred ⟨76250, 100⟩ (d 60)) ⟨103700, 100⟩ = true"),
    ("golden_canada_ca_defer_14_months",
     "amountEq (fullDeferred ⟨76250, 100⟩ (d 14)) ⟨82655, 100⟩ = true"),
    ("golden_canada_ca_partial_20_years",
     "amountEq (partial33 ⟨76250, 100⟩ (d 20)) ⟨38125, 100⟩ = true"),
    ("golden_F6_cpi_down_floor",
     "amountEq (noDecrease (cpiAdjusted (d 700) ⟨99, 100⟩) (d 700)) (d 700) = true"),
]

INTERACTIONS = [
    ("combo_partial_40_years_is_full",
     "amountEq (partial33 (d 700) (d 40)) (d 700) = true"),
    ("combo_no_deferral_is_identity",
     "amountEq (fullDeferred (d 700) (d 0)) (d 700) = true"),
    ("edge_partial_10_years_minimum",
     "amountEq (partial33 (d 700) (d 10)) (d 175) = true"),
    ("edge_partial_39_years",
     "amountEq (partial33 (d 700) (d 39)) ⟨1365, 2⟩ = true"),
    ("edge_defer_14_months_is_8_4_percent",
     "amountEq (fullDeferred (d 1000) (d 14)) (d 1084) = true"),
    ("edge_age75_on_max_deferral",
     "amountEq (fullDeferred75 (fullDeferred ⟨76250, 100⟩ (d 60))) ⟨114070, 100⟩ = true"),
    ("edge_greatest_picks_partial_at_approval",
     "amountEq (greatest713 (d 0) (partialDeferred (partial33 (d 700) (d 20)) (d 6)) (partial33 (d 700) (d 25))) ⟨875, 2⟩ = true"),
    ("edge_greatest_full_only",
     "amountEq (greatest713 ⟨103700, 100⟩ (d 0) (d 0)) ⟨103700, 100⟩ = true"),
    ("combo_greatest_dominates_partial",
     "amountLe (partial33 (d 700) (d 23)) (greatest713 (d 0) (partialDeferred (partial33 (d 700) (d 20)) (d 36)) (partial33 (d 700) (d 23))) = true"),
]


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_oas_pension.py from its encoded "
                 "rule data. Do not edit by hand.")
    lines.append("-- Old Age Security Act (O-9): rules slice oas-pension, "
                 "Part I, the pension")
    lines.append("-- (ss. 3 to 9.3 and the definitions in ss. 2 and 2.1 "
                 "they use).")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("open CaLaw.Rules")
    lines.append("")
    lines.append("namespace CaLaw.Rules.OldAgeSecurityPension")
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
    lines.append("end CaLaw.Rules.OldAgeSecurityPension")
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return len(lines)


def main():
    cache = json.load(open(CACHE))
    acts = {inst["chapter"]: inst for inst in cache["en-acts"]}
    inst = acts["O-9"]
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
                f"structural layer for O-9")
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
    path = os.path.join(ROOT, "CaLaw", "Rules",
                        "OldAgeSecurityPension.lean")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    render(rules, labels, definition_ids, path)
    with open(os.path.join(ROOT, "results", "oas-pension-rules.json"),
              "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=1, ensure_ascii=False)
    print(f"O-9 oas-pension block: {len(rules)} rules, "
          f"{sum(len(r['overrides']) for r in rules)} override edges, "
          f"{sum(len(r['defLinks']) for r in rules)} definition links, "
          f"rendered OldAgeSecurityPension.lean")
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words, section, defLink and formula "
          "checks pass")


if __name__ == "__main__":
    main()
