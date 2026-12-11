#!/usr/bin/env python3
"""Rules layer: Canada Student Financial Assistance Act (S-22.7),
block csfa-forgiveness-recovery: loan forgiveness in underserved
rural or remote communities (s. 9.2), termination on the
borrower's death or severe permanent disability (ss. 10 to 11.1),
and recovery, waiver and remedial action (ss. 16.01 to 16.03),
closed over the s. 2 definitions those provisions use.

The rule data below is the fixed encoding: a drafted first pass,
corrected after a full independent second reading run separately
from the drafting run (the counts are in the block's pull request
and registry entry). This tool is the checker and the renderer,
not a second encoder:

- it verifies, for every rule, that the rule's section exists in
  the structural layer (the parse cache's body section labels for
  S-22.7);
- it verifies that every quote, and every override's quoted
  words, is a verbatim substring of the provision's section text
  in the official XML (tags stripped, HTML unescaped, whitespace
  collapsed, the same text layer as tools/rules_pilot.py);
- it checks every defLink names an encoded definition rule;
- it computes each override edge's targetEncoded flag (true only
  when the target equals the provision of a rule in the slice;
  a deeming edge's target is a subject matter and never is);
- it renders CaLaw/Rules/CsfaForgivenessRecovery.lean, whose
  theorems kernel-prove the internal checks of CaLaw/Rules.lean
  over the rendered data and the recorded combination facts;
- it writes results/csfa-forgiveness-recovery-rules.json.

No formula is encoded: no provision in the block computes an
amount. The amounts the Minister pays under ss. 10(1) and 11 are
fixed by s. 5(a)(iii), outside the block.

Run: python3 tools/rules_csfa-forgiveness-recovery.py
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
CHAPTER = "S-22.7"
BLOCK = "csfa-forgiveness-recovery"
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "CsfaForgivenessRecovery.lean")
NAMESPACE = "CaLaw.Rules.CsfaForgivenessRecovery"
EXPORT = os.path.join(ROOT, "results", f"{BLOCK}-rules.json")

# s. 2(2): the terms whose meaning the Act hands to the Regulations.
# One sentence carries all of them, so every such definition rule
# quotes that sentence whole.
S2_2_QUOTE = (
    "In this Act, the words and expressions “borrower”, “consolidated "
    "student loan agreement”, “course”, “dental hygienist”, “dentist”, "
    "“early childhood educator”, “family income”, “family physician”, "
    "“financial assistance”, “full-time student”, “loan year”, "
    "“midwife”, “nurse”, “nurse practitioner”, “part-time student”, "
    "“period of studies”, “personal support worker”, “pharmacist”, "
    "“physiotherapist”, “post-secondary school level”, “program of "
    "studies”, “psychologist”, “severe permanent disability”, “social "
    "worker”, “student loan”, “student loan agreement”, “teacher” and "
    "“underserved rural or remote community” have the meanings "
    "assigned by the regulations."
)


def regs_term(rid, term, used_in):
    """A definition by cross-reference to the Regulations (s. 2(2)).
    The reference is recorded in the statement, not as an override
    edge: nothing is overridden (rule-shape.md, the pilot's
    ITA-248-TCG)."""
    return {
        "id": rid,
        "provision": "2(2)",
        "section": "2",
        "kind": "definition",
        "actor": "the Act",
        "statement": (
            f"In this Act, “{term}” has the meaning assigned by the "
            f"regulations made under this Act (s. 2(2)). A definition by "
            f"cross-reference: the regulatory definition itself is not "
            f"encoded in this block, and this rule records only the Act's "
            f"assignment of the meaning. Used in {used_in}."
        ),
        "conditions": [],
        "overrides": [],
        "quote": S2_2_QUOTE,
        "formula": None,
        "amounts": [],
        "defLinks": [],
    }


OCCUPATIONS = [
    ("CSFA-2-FAMILY-PHYSICIAN", "family physician", "9.2(1)(a)"),
    ("CSFA-2-NURSE", "nurse", "9.2(1)(b)"),
    ("CSFA-2-NURSE-PRACTITIONER", "nurse practitioner", "9.2(1)(c)"),
    ("CSFA-2-EARLY-CHILDHOOD-EDUCATOR", "early childhood educator", "9.2(1)(d)"),
    ("CSFA-2-DENTIST", "dentist", "9.2(1)(e)"),
    ("CSFA-2-DENTAL-HYGIENIST", "dental hygienist", "9.2(1)(f)"),
    ("CSFA-2-PHARMACIST", "pharmacist", "9.2(1)(g)"),
    ("CSFA-2-MIDWIFE", "midwife", "9.2(1)(h)"),
    ("CSFA-2-TEACHER", "teacher", "9.2(1)(i)"),
    ("CSFA-2-SOCIAL-WORKER", "social worker", "9.2(1)(j)"),
    ("CSFA-2-PSYCHOLOGIST", "psychologist", "9.2(1)(k)"),
    ("CSFA-2-PERSONAL-SUPPORT-WORKER", "personal support worker", "9.2(1)(l)"),
    ("CSFA-2-PHYSIOTHERAPIST", "physiotherapist", "9.2(1)(m)"),
]

DATA = [
    # ---- s. 2(1): definitions the Act states itself ----
    {
        "id": "CSFA-2-MINISTER",
        "provision": "2(1)",
        "section": "2",
        "kind": "definition",
        "actor": "the Act",
        "statement": "“Minister” means the member of the Queen’s Privy Council for Canada designated by the Governor in Council as the Minister for the purposes of this Act.",
        "conditions": [
            "the person is a member of the Queen’s Privy Council for Canada",
            "the Governor in Council has designated that member as the Minister for the purposes of this Act",
        ],
        "overrides": [],
        "quote": "Minister means such member of the Queen’s Privy Council for Canada as may be designated by the Governor in Council as the Minister for the purposes of this Act;",
        "formula": None,
        "amounts": [],
        "defLinks": [],
    },
    {
        "id": "CSFA-2-LENDER",
        "provision": "2(1)",
        "section": "2",
        "kind": "definition",
        "actor": "the Act",
        "statement": "“Lender” means a financial institution within the meaning of the Bank Act, or another corporation, that is a party to an agreement with the Minister entered into under section 5. Section 5 and the Bank Act's definition of a financial institution are not encoded in this block.",
        "conditions": [
            "the person is a financial institution within the meaning of the Bank Act, or another corporation",
            "the person is a party to an agreement with the Minister entered into under section 5",
        ],
        "overrides": [],
        "quote": "lender means a financial institution within the meaning of the Bank Act or other corporation that is a party to an agreement with the Minister entered into under section 5;",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-MINISTER"],
    },
    {
        "id": "CSFA-2-PRESCRIBED",
        "provision": "2(1)",
        "section": "2",
        "kind": "definition",
        "actor": "the Act",
        "statement": "“Prescribed” means, for a form or the information to be given on a form, prescribed by the Minister, and in any other case prescribed by the regulations. The prescribing regulations (the prescribed conditions and day of s. 9.2) are not encoded in this block.",
        "conditions": [
            "for a form, or the information to be given on a form: prescribed by the Minister",
            "in any other case: prescribed by the regulations",
        ],
        "overrides": [],
        "quote": "prescribed , in the case of a form or the information to be given on a form, means prescribed by the Minister and, in any other case, means prescribed by the regulations;",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-MINISTER"],
    },
    {
        "id": "CSFA-2-QUALIFYING-STUDENT",
        "provision": "2(1)",
        "section": "2",
        "kind": "definition",
        "actor": "the Act",
        "statement": "A “qualifying student” is a person who meets all three of paragraphs (a) to (c): a status test (citizen, registered Indian, permanent resident or protected person), an enrolment test (qualified for enrolment or enrolled at a designated educational institution as a full-time or part-time student for a period of studies at a post-secondary school level), and an intention test (intends to attend such an institution for such a period of studies if it is financially possible). The Indian Act and the Immigration and Refugee Protection Act definitions the status test points to are not encoded.",
        "conditions": [
            "(a) the person is a Canadian citizen, a person registered as an Indian under the Indian Act, a permanent resident as defined in subsection 2(1) of the Immigration and Refugee Protection Act, or a protected person within the meaning of subsection 95(2) of that Act",
            "(b) the person is qualified for enrolment or is enrolled at a designated educational institution as a full-time student or part-time student for a period of studies at a post-secondary school level",
            "(c) the person intends to attend a designated educational institution as a full-time student or part-time student for a period of studies described in paragraph (b), if it is financially possible for that person to do so",
        ],
        "overrides": [],
        "quote": "qualifying student means a person (a) who is a Canadian citizen, a person registered as an Indian under the Indian Act , a permanent resident as defined in subsection 2(1) of the Immigration and Refugee Protection Act or a protected person within the meaning of subsection 95(2) of that Act, (b) who is qualified for enrolment or is enrolled at a designated educational institution as a full-time student or part-time student for a period of studies at a post-secondary school level, and (c) who intends to attend a designated educational institution as a full-time student or part-time student for a period of studies described in paragraph (b) if it is financially possible for that person to do so.",
        "formula": None,
        "amounts": [],
        "defLinks": [
            "CSFA-2-DESIGNATED-EDUCATIONAL-INSTITUTION",
            "CSFA-2-FULL-TIME-STUDENT",
            "CSFA-2-PART-TIME-STUDENT",
            "CSFA-2-PERIOD-OF-STUDIES",
            "CSFA-2-POST-SECONDARY-SCHOOL-LEVEL",
        ],
    },
    {
        "id": "CSFA-2-DESIGNATED-EDUCATIONAL-INSTITUTION",
        "provision": "2(1)",
        "section": "2",
        "kind": "definition",
        "actor": "the Act",
        "statement": "A “designated educational institution” is an institution of learning designated under subsection 3(1), and includes a specified educational institution within the meaning of the Canada Student Loans Act. Subsection 3(1) and the Canada Student Loans Act definition are not encoded in this block.",
        "conditions": [
            "the institution of learning is designated pursuant to subsection 3(1), or",
            "it is a specified educational institution within the meaning of the Canada Student Loans Act",
        ],
        "overrides": [],
        "quote": "designated educational institution means an institution of learning designated pursuant to subsection 3(1), and includes a specified educational institution within the meaning of the Canada Student Loans Act ;",
        "formula": None,
        "amounts": [],
        "defLinks": [],
    },
    # ---- s. 2(2): definitions assigned to the Regulations ----
    regs_term("CSFA-2-BORROWER", "borrower", "ss. 9.2(1), 10, 10.1, 11, 11.1, 16.01 and 16.02"),
    regs_term("CSFA-2-STUDENT-LOAN", "student loan", "ss. 9.2(1) and (3), 10, 11 and 16.01"),
    regs_term("CSFA-2-FINANCIAL-ASSISTANCE", "financial assistance", "s. 16.03"),
    regs_term("CSFA-2-SEVERE-PERMANENT-DISABILITY", "severe permanent disability", "ss. 11 and 11.1"),
    regs_term("CSFA-2-UNDERSERVED-COMMUNITY", "underserved rural or remote community", "s. 9.2(1)"),
] + [
    regs_term(rid, term, f"s. {para}") for rid, term, para in OCCUPATIONS
] + [
    regs_term("CSFA-2-FULL-TIME-STUDENT", "full-time student", "the definition of qualifying student"),
    regs_term("CSFA-2-PART-TIME-STUDENT", "part-time student", "the definition of qualifying student"),
    regs_term("CSFA-2-PERIOD-OF-STUDIES", "period of studies", "the definition of qualifying student"),
    regs_term("CSFA-2-POST-SECONDARY-SCHOOL-LEVEL", "post-secondary school level", "the definition of qualifying student"),
] + [
    # ---- s. 9.2: forgiveness for work in underserved communities ----
    {
        "id": "CSFA-9.2-1",
        "provision": "9.2(1)",
        "section": "9.2",
        "kind": "power",
        "actor": "the Minister",
        "statement": "The Minister may forgive an amount in respect of a student loan to a borrower who meets the prescribed conditions and begins to work in an underserved rural or remote community in one of the thirteen occupations listed in paragraphs (a) to (m). The prescribed conditions are set by the Regulations and are not encoded; the provision does not fix the amount that may be forgiven, and no amount is encoded.",
        "conditions": [
            "the amount forgiven is in respect of a student loan",
            "the borrower meets the prescribed conditions",
            "the borrower begins to work in an underserved rural or remote community",
            "the work is as a family physician, nurse, nurse practitioner, early childhood educator, dentist, dental hygienist, pharmacist, midwife, teacher, social worker, psychologist, personal support worker or physiotherapist (paragraphs (a) to (m))",
        ],
        "overrides": [],
        "quote": "The Minister may forgive an amount in respect of a student loan to a borrower who meets the prescribed conditions and begins to work in an underserved rural or remote community as a (a) family physician; (b) nurse; (c) nurse practitioner; (d) early childhood educator; (e) dentist; (f) dental hygienist; (g) pharmacist; (h) midwife; (i) teacher; (j) social worker; (k) psychologist; (l) personal support worker; or (m) physiotherapist.",
        "formula": None,
        "amounts": [],
        "defLinks": [
            "CSFA-2-MINISTER", "CSFA-2-STUDENT-LOAN", "CSFA-2-BORROWER",
            "CSFA-2-PRESCRIBED", "CSFA-2-UNDERSERVED-COMMUNITY",
        ] + [rid for rid, _, _ in OCCUPATIONS],
    },
    {
        "id": "CSFA-9.2-2",
        "provision": "9.2(2)",
        "section": "9.2",
        "kind": "applicationGate",
        "actor": "the Act",
        "statement": "A forgiveness granted under subsection 9.2(1) takes effect on the prescribed day. Carried as an application gate on subsection 9.2(1): the provision fixes when the forgiveness takes effect. The prescribed day is set by the Regulations and is not encoded.",
        "conditions": [
            "the forgiveness is one granted under subsection 9.2(1)",
            "the effective day is the prescribed day",
        ],
        "overrides": [],
        "quote": "The forgiveness takes effect on the prescribed day.",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-PRESCRIBED"],
    },
    {
        "id": "CSFA-9.2-3",
        "provision": "9.2(3)",
        "section": "9.2",
        "kind": "power",
        "actor": "the Minister",
        "statement": "For the purposes of a forgiveness under subsection 9.2(1), the Minister may enter into an agreement with a lender to purchase a student loan that the lender made.",
        "conditions": [
            "the agreement is for the purposes of subsection 9.2(1)",
            "the counterparty is a lender",
            "the agreement is for the purchase of a student loan made by that lender",
        ],
        "overrides": [],
        "quote": "For the purposes of subsection (1), the Minister may enter into an agreement with a lender for the purchase of a student loan made by the lender.",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-MINISTER", "CSFA-2-LENDER", "CSFA-2-STUDENT-LOAN"],
    },
    # ---- s. 10: death of the borrower (student loan) ----
    {
        "id": "CSFA-10-1A",
        "provision": "10(1)",
        "section": "10",
        "kind": "exemption",
        "actor": "a borrower of a student loan prescribed by regulations made under paragraph 15(1)(j)",
        "statement": "All of a borrower's obligations in respect of a student loan prescribed by regulations made under paragraph 15(1)(j) terminate if the borrower dies. The regulations that prescribe the loans are not encoded.",
        "conditions": [
            "the loan is a student loan prescribed by regulations made under paragraph 15(1)(j)",
            "the borrower dies",
        ],
        "overrides": [],
        "quote": "All obligations of a borrower in respect of a student loan prescribed by regulations made under paragraph 15(1)(j) terminate if the borrower dies",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-BORROWER", "CSFA-2-STUDENT-LOAN", "CSFA-2-PRESCRIBED"],
    },
    {
        "id": "CSFA-10-1B",
        "provision": "10(1)",
        "section": "10",
        "kind": "duty",
        "actor": "the Minister",
        "statement": "When a borrower's obligations terminate on death under subsection 10(1), the Minister must pay the lender the amounts referred to in subparagraph 5(a)(iii). Subparagraph 5(a)(iii), which fixes those amounts, is outside this block and not encoded.",
        "conditions": [
            "the borrower's obligations have terminated on death under subsection 10(1)",
            "the payment is of the amounts referred to in subparagraph 5(a)(iii)",
        ],
        "overrides": [],
        "quote": "in that event the Minister shall pay to the lender the amounts referred to in subparagraph 5(a)(iii)",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-MINISTER", "CSFA-2-LENDER", "CSFA-2-BORROWER", "CSFA-2-STUDENT-LOAN", "CSFA-2-PRESCRIBED"],
    },
    {
        "id": "CSFA-10-2",
        "provision": "10(2)",
        "section": "10",
        "kind": "exemption",
        "actor": "a borrower who died before subsection 10(2) came into force",
        "statement": "If a borrower died before subsection 10(2) came into force, all of that borrower's obligations in respect of such a student loan (one prescribed by regulations made under paragraph 15(1)(j)) terminate on the day subsection 10(2) came into force, not on the day of death. The coming-into-force day is not stated in the provision's text and is not encoded, nor are paragraph 15(1)(j) and the regulations made under it.",
        "conditions": [
            "the borrower died before subsection 10(2) came into force",
            "the loan is such a student loan as subsection 10(1) describes",
            "termination takes effect on the day subsection 10(2) comes into force",
        ],
        "overrides": [],
        "quote": "If a borrower dies before this subsection comes into force, then all obligations of that borrower in respect of such a student loan terminate on the day on which this subsection comes into force.",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-BORROWER", "CSFA-2-STUDENT-LOAN", "CSFA-2-PRESCRIBED"],
    },
    # ---- s. 10.1: death of the borrower (section 6.1 loan) ----
    {
        "id": "CSFA-10.1-1",
        "provision": "10.1(1)",
        "section": "10.1",
        "kind": "exemption",
        "actor": "a borrower of a loan made under an agreement entered into under section 6.1",
        "statement": "All of a borrower's obligations in respect of a loan made under an agreement entered into under section 6.1 terminate if the borrower dies. Section 6.1 is outside this block and not encoded.",
        "conditions": [
            "the loan was made under an agreement entered into under section 6.1",
            "the borrower dies",
        ],
        "overrides": [],
        "quote": "All obligations of a borrower in respect of a loan made under an agreement entered into under section 6.1 terminate if the borrower dies.",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-BORROWER"],
    },
    {
        "id": "CSFA-10.1-2",
        "provision": "10.1(2)",
        "section": "10.1",
        "kind": "exemption",
        "actor": "a borrower who died before section 10.1 came into force",
        "statement": "If a borrower died before section 10.1 came into force, all of that borrower's obligations in respect of such a loan (one made under a section 6.1 agreement) terminate on the day section 10.1 came into force. The coming-into-force day is not stated in the provision's text and is not encoded, nor is section 6.1.",
        "conditions": [
            "the borrower died before section 10.1 came into force",
            "the loan is such a loan as subsection 10.1(1) describes",
            "termination takes effect on the day section 10.1 comes into force",
        ],
        "overrides": [],
        "quote": "If a borrower dies before this section comes into force, then all obligations of that borrower in respect of such a loan terminate on the day on which this section comes into force.",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-BORROWER"],
    },
    # ---- s. 11: severe permanent disability (student loan) ----
    {
        "id": "CSFA-11-A",
        "provision": "11",
        "section": "11",
        "kind": "exemption",
        "actor": "a borrower of a student loan prescribed by regulations made under paragraph 15(1)(j)",
        "statement": "All of the lender's rights against a borrower in respect of a student loan prescribed by regulations made under paragraph 15(1)(j) terminate if the Minister is satisfied, on information the Minister specifies and the borrower or someone on the borrower's behalf provides, that because of a severe permanent disability the borrower is unable to repay the loan and will never be able to repay it. The section terminates the lender's rights against the borrower; it does not itself state that the borrower's other obligations terminate. Paragraph 15(1)(j) and the regulations made under it are outside this block and not encoded.",
        "conditions": [
            "the loan is a student loan prescribed by regulations made under paragraph 15(1)(j)",
            "the Minister is satisfied, on the basis of information specified by the Minister and provided by or on behalf of the borrower, that the borrower, by reason of the borrower's severe permanent disability, is unable to repay the student loan and will never be able to repay it",
        ],
        "overrides": [],
        "quote": "All rights of the lender against a borrower in respect of a student loan prescribed by regulations made under paragraph 15(1)(j) terminate if the Minister is satisfied, on the basis of information specified by the Minister and provided by or on behalf of the borrower, that the borrower, by reason of the borrower’s severe permanent disability, is unable to repay the student loan and will never be able to repay it",
        "formula": None,
        "amounts": [],
        "defLinks": [
            "CSFA-2-LENDER", "CSFA-2-BORROWER", "CSFA-2-STUDENT-LOAN",
            "CSFA-2-MINISTER", "CSFA-2-SEVERE-PERMANENT-DISABILITY",
            "CSFA-2-PRESCRIBED",
        ],
    },
    {
        "id": "CSFA-11-B",
        "provision": "11",
        "section": "11",
        "kind": "duty",
        "actor": "the Minister",
        "statement": "When the lender's rights against a borrower terminate under section 11, the Minister must pay the lender the amounts referred to in subparagraph 5(a)(iii). Subparagraph 5(a)(iii), which fixes those amounts, is outside this block and not encoded.",
        "conditions": [
            "the lender's rights against the borrower have terminated under section 11",
            "the payment is of the amounts referred to in subparagraph 5(a)(iii)",
        ],
        "overrides": [],
        "quote": "in that event the Minister shall pay to the lender the amounts referred to in subparagraph 5(a)(iii)",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-MINISTER", "CSFA-2-LENDER", "CSFA-2-BORROWER", "CSFA-2-STUDENT-LOAN", "CSFA-2-PRESCRIBED"],
    },
    # ---- s. 11.1: severe permanent disability (section 6.1 loan) ----
    {
        "id": "CSFA-11.1",
        "provision": "11.1",
        "section": "11.1",
        "kind": "exemption",
        "actor": "a borrower of a loan made under an agreement entered into under section 6.1",
        "statement": "All of a borrower's obligations in respect of a loan made under a section 6.1 agreement terminate if the Minister is satisfied, on information the Minister specifies and the borrower or someone on the borrower's behalf provides, that because of a severe permanent disability the borrower is unable to repay the loan and will never be able to repay it. Section 6.1 is outside this block and not encoded.",
        "conditions": [
            "the loan was made under an agreement entered into under section 6.1",
            "the Minister is satisfied, on the basis of information specified by the Minister and provided by or on behalf of the borrower, that the borrower, by reason of the borrower's severe permanent disability, is unable to repay the loan and will never be able to repay it",
        ],
        "overrides": [],
        "quote": "All obligations of a borrower in respect of a loan made under an agreement entered into under section 6.1 terminate if the Minister is satisfied, on the basis of information specified by the Minister and provided by or on behalf of the borrower, that the borrower, by reason of the borrower’s severe permanent disability, is unable to repay the loan and will never be able to repay it.",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-BORROWER", "CSFA-2-MINISTER", "CSFA-2-SEVERE-PERMANENT-DISABILITY"],
    },
    # ---- ss. 16.01 to 16.03: recovery, waiver, remedial action ----
    {
        "id": "CSFA-16.01",
        "provision": "16.01",
        "section": "16.01",
        "kind": "power",
        "actor": "the Minister",
        "statement": "The Minister may recover from the borrower a student loan made under a section 6.1 agreement to a borrower who was not of full age, and the interest on it, as though the borrower had been of full age when the agreement was entered into. “Full age” is not defined in the Act (the age of majority is set by provincial law), and the rule of law the fiction displaces is not named in the text; both are gaps. Section 6.1 is outside this block and not encoded.",
        "conditions": [
            "the student loan was made under an agreement entered into under section 6.1",
            "the borrower was not of full age when the loan was made under that agreement",
            "recovery extends to the loan and the interest on it",
        ],
        "overrides": [
            {
                "kind": "deeming",
                "target": "the borrower's age at the time the section 6.1 agreement was entered into",
                "targetEncoded": False,
                "words": "as though the borrower had been of full age at the time the agreement was entered into",
                "note": "Statutory fiction: for recovery of the loan and interest, the borrower is treated as having been of full age when the section 6.1 agreement was entered into. The target is a subject matter, not a provision, so the edge is never encoded.",
            },
        ],
        "quote": "A student loan that is made to a borrower who is not of full age under an agreement entered into under section 6.1, and interest on the loan, is recoverable by the Minister from the borrower as though the borrower had been of full age at the time the agreement was entered into.",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-STUDENT-LOAN", "CSFA-2-BORROWER", "CSFA-2-MINISTER"],
    },
    {
        "id": "CSFA-16.02",
        "provision": "16.02",
        "section": "16.02",
        "kind": "power",
        "actor": "the Minister",
        "statement": "On application by a qualifying student or a borrower, the Minister may waive, to avoid undue hardship to that person, either (a) a regulatory time limit for submitting the person's confirmation of enrolment or certificate of eligibility, or (b) a regulatory requirement, or one the Minister determined or approved, about the form or manner in which information about the person is to be provided. The regulations and the Minister's requirements that may be waived are not encoded.",
        "conditions": [
            "a qualifying student or a borrower applies",
            "the waiver is to avoid undue hardship to the student or borrower",
            "(a) the requirement waived is a requirement of the regulations about the times within which the student's or borrower's confirmation of enrolment or certificate of eligibility is to be submitted, or",
            "(b) the requirement waived is a requirement of the regulations, or one determined or approved by the Minister, about the form or manner in which information about the student or borrower is to be provided",
        ],
        "overrides": [],
        "quote": "On application by a qualifying student or a borrower, the Minister may, to avoid undue hardship to the student or borrower, waive (a) a requirement of the regulations with respect to the times within which the student or borrower’s confirmation of enrolment or certificate of eligibility is to be submitted; or (b) a requirement of the regulations, or a requirement determined or approved by the Minister, with respect to the form or manner in which information in respect of the student or borrower is to be provided.",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-QUALIFYING-STUDENT", "CSFA-2-BORROWER", "CSFA-2-MINISTER"],
    },
    {
        "id": "CSFA-16.03",
        "provision": "16.03",
        "section": "16.03",
        "kind": "power",
        "actor": "the Minister",
        "statement": "If the Minister is satisfied that a person was denied financial assistance they would have been entitled to, because of an error in administering this Act or the regulations, the Minister may take remedial action to put the person in the position they would have been in under this Act had the error not been made.",
        "conditions": [
            "the Minister is satisfied that the person was denied financial assistance to which the person would have been entitled, as a result of an error made in the administration of this Act or the regulations",
            "the remedial action is to place the person in the position the person would have been in under this Act had the error not been made",
        ],
        "overrides": [],
        "quote": "If the Minister is satisfied that a person was denied financial assistance to which the person would have been entitled as a result of an error made in the administration of this Act or the regulations, the Minister may take remedial action to place the person in the position that he or she would have been in under this Act had the error not been made.",
        "formula": None,
        "amounts": [],
        "defLinks": ["CSFA-2-MINISTER", "CSFA-2-FINANCIAL-ASSISTANCE"],
    },
]

# Combination facts: the block's load-bearing edges, proved over
# the encoding by `edgeExists` (facts about the encoding, not legal
# conclusions). (rule id, target, override kind)
COMBOS = [
    ("CSFA-16.01",
     "the borrower's age at the time the section 6.1 agreement was entered into",
     "deeming"),
]

KINDS = {"duty", "prohibition", "permission", "power", "definition",
         "penalty", "exemption", "applicationGate", "saving"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty",
          "exception", "deeming"}


def strip_tags(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def section_texts(path):
    """First Section element per label, in document order (the body
    section; schedules come later in the file)."""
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
    """Dots become _d before hyphens become _, so CSFA-10-1 and
    CSFA-10.1 cannot collide."""
    return "rule_" + rid.replace(".", "_d").replace("-", "_")


def render(rules, labels, definition_ids, combos, path):
    lines = [
        f"-- Generated by tools/rules_{BLOCK}.py from its encoded rule data. "
        "Do not edit by hand.",
        "-- Canada Student Financial Assistance Act (S-22.7): forgiveness, "
        "death and disability, and recovery",
        "-- (ss. 9.2, 10, 10.1, 11, 11.1, 16.01 to 16.03, and the s. 2 "
        "definitions they use).",
        "import CaLaw.Rules",
        "",
        "set_option maxRecDepth 8192",
        "set_option maxHeartbeats 0",
        "",
        f"namespace {NAMESPACE}",
        "",
        "open CaLaw.Rules",
        "",
        "def sectionLabels : List String := "
        f"[{', '.join(lean_str(x) for x in labels)}]",
        "",
        "def definitionIds : List String := "
        f"[{', '.join(lean_str(x) for x in definition_ids)}]",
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
        lines.append("    amounts := [],")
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
            f"theorem combo_{i + 1} : edgeExists rules {lean_str(rid)} "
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
        if r["formula"] is not None or r["amounts"]:
            failures.append(f"{r['id']}: no formula or amount is encoded in this block")
        if r["section"] not in labels:
            failures.append(f"{r['id']}: section {r['section']} not in the "
                            f"structural layer for {CHAPTER}")
        if not (r["provision"] == r["section"]
                or r["provision"].startswith(r["section"] + "(")):
            failures.append(f"{r['id']}: provision {r['provision']} does not "
                            f"match section {r['section']}")
        text = texts.get(r["section"])
        if text is None:
            failures.append(f"{r['id']}: no XML text for section {r['section']}")
            continue
        if not r["quote"] or r["quote"] not in text:
            failures.append(f"{r['id']}: quote is not a verbatim substring of "
                            f"s. {r['section']} text")
        for o in r["overrides"]:
            if o["kind"] not in OKINDS:
                failures.append(f"{r['id']}: bad override kind {o['kind']}")
            if o["words"] not in text:
                failures.append(f"{r['id']}: override words for target "
                                f"{o['target']} not a verbatim substring of "
                                f"s. {r['section']} text")
            # Computed, not hand-tuned: a deeming edge's target is a
            # subject matter and is never encoded.
            o["targetEncoded"] = (o["kind"] != "deeming"
                                  and o["target"] in provisions)
        for link in r["defLinks"]:
            if link not in definition_ids:
                failures.append(f"{r['id']}: defLink {link} is not an encoded "
                                f"definition rule")
    for rid, target, kind in COMBOS:
        if not any(r["id"] == rid and any(o["target"] == target and o["kind"] == kind
                                          for o in r["overrides"]) for r in rules):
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
    print(f"{CHAPTER} {BLOCK}: {len(rules)} rules "
          f"({len(definition_ids)} definitions), {len(edges)} override edges "
          f"({resolved} resolved inside the block, {len(edges) - resolved} "
          f"marked unencoded), {len(COMBOS)} combination theorems")
    print("all quote, override-words and section checks pass")


if __name__ == "__main__":
    main()
