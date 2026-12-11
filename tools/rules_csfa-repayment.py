#!/usr/bin/env python3
"""Stage 1 rules layer: Canada Student Financial Assistance Act
repayment block (S-22.7 ss. 7 to 9.4 and 20.1, closed over the
definitions in s. 2 that those provisions use).

The rule data below is the fixed encoding. This tool is the
checker and the renderer, not a second encoder:

- it verifies, for every rule, that the rule's section exists
  in the structural layer (the parse cache's body section
  labels for S-22.7);
- it verifies that every quote, and every override's quoted
  words, is a verbatim substring of the provision's text in
  the official XML (tags stripped, HTML unescaped, whitespace
  collapsed);
- it checks every defLink names an encoded definition rule;
- it computes each override edge's targetEncoded flag (true
  only when the override target equals some rule's provision);
- it renders CaLaw/Rules/CsfaRepayment.lean, whose theorems
  kernel-prove the internal checks of CaLaw/Rules.lean over
  the rendered data;
- it writes results/csfa-repayment-rules.json.

No formula is encoded: the Act states dates and conditions,
not a computed amount. There are no golden evaluation theorems
and no combination theorems.

Run: python3 tools/rules_csfa-repayment.py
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

DATA = [
    {
        'id': 'CSFA-D-MINISTER',
        'provision': '2(1)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': 'Minister means such member of the Queen’s Privy Council for Canada as may be designated by the Governor in Council as the Minister for the purposes of this Act.',
        'conditions': [
            'the person is a member of the Queen’s Privy Council for Canada',
            'the Governor in Council designates that member as the Minister for the purposes of this Act',
        ],
        'overrides': [],
        'quote': 'Minister means such member of the Queen’s Privy Council for Canada as may be designated by the Governor in Council as the Minister for the purposes of this Act;',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-LENDER',
        'provision': '2(1)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': 'Lender means a financial institution within the meaning of the Bank Act, or another corporation, that is a party to an agreement with the Minister entered into under section 5. Section 5 and the Bank Act definition of financial institution are not encoded in this block.',
        'conditions': [
            'the person is a financial institution within the meaning of the Bank Act, or another corporation',
            'the person is a party to an agreement with the Minister entered into under section 5',
        ],
        'overrides': [],
        'quote': 'lender means a financial institution within the meaning of the Bank Act or other corporation that is a party to an agreement with the Minister entered into under section 5;',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-MINISTER'],
    },
    {
        'id': 'CSFA-D-PRESCRIBED',
        'provision': '2(1)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': 'Prescribed, in the case of a form or the information to be given on a form, means prescribed by the Minister, and in any other case means prescribed by the regulations. The regulations that do the prescribing are not encoded in this block.',
        'conditions': [
            'for a form, or for information to be given on a form, prescribed means prescribed by the Minister',
            'in any other case, prescribed means prescribed by the regulations',
        ],
        'overrides': [],
        'quote': 'prescribed , in the case of a form or the information to be given on a form, means prescribed by the Minister and, in any other case, means prescribed by the regulations;',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-MINISTER'],
    },
    {
        'id': 'CSFA-D-BORROWER',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "borrower has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used throughout sections 7 to 9.4 and 20.1.",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-STUDENT-LOAN',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "student loan has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used throughout sections 7 to 9.4 and 20.1.",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-FT-STUDENT',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "full-time student has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsections 7(2), 8(1) and 20.1(1).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-PT-STUDENT',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "part-time student has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsections 7(2), 8(2) and 20.1(2).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-LOAN-YEAR',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "loan year has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Subsection 2(3) uses the term.",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-FAMILY-PHYSICIAN',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "family physician has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (a).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-NURSE',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "nurse has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. The word is distinct in the assigning list from nurse practitioner. Used by subsection 9.2(1) paragraph (b).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-NURSE-PRACTITIONER',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "nurse practitioner has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (c).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-ECE',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "early childhood educator has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (d).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-DENTIST',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "dentist has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (e).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-DENTAL-HYGIENIST',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "dental hygienist has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (f).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-PHARMACIST',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "pharmacist has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (g).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-MIDWIFE',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "midwife has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (h).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-TEACHER',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "teacher has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (i).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-SOCIAL-WORKER',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "social worker has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (j).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-PSYCHOLOGIST',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "psychologist has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (k).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-PSW',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "personal support worker has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (l).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-PHYSIOTHERAPIST',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "physiotherapist has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) paragraph (m).",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-D-URRC',
        'provision': '2(2)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': "underserved rural or remote community has the meaning assigned by the regulations. The regulatory text is not encoded in this block; this rule records only the Act's assigning words. Used by subsection 9.2(1) as the place where the listed work begins.",
        'conditions': [
            'The meaning is the meaning assigned by the regulations',
            'The regulatory text itself is a named gap',
        ],
        'overrides': [],
        'quote': 'In this Act, the words and expressions “borrower”, “consolidated student loan agreement”, “course”, “dental hygienist”, “dentist”, “early childhood educator”, “family income”, “family physician”, “financial assistance”, “full-time student”, “loan year”, “midwife”, “nurse”, “nurse practitioner”, “part-time student”, “period of studies”, “personal support worker”, “pharmacist”, “physiotherapist”, “post-secondary school level”, “program of studies”, “psychologist”, “severe permanent disability”, “social worker”, “student loan”, “student loan agreement”, “teacher” and “underserved rural or remote community” have the meanings assigned by the regulations.',
        'formula': None,
        'amounts': [],
        'defLinks': [],
    },
    {
        'id': 'CSFA-2-3',
        'provision': '2(3)',
        'section': '2',
        'kind': 'definition',
        'actor': 'the Act',
        'statement': 'Words and expressions used in this Act have, when used in respect of a loan year before the loan year in which section 2 comes into force, the meanings assigned to them by the Canada Student Loans Act. Those Canada Student Loans Act meanings are not encoded in this block. The subsection does not itself state what the meanings are in the loan year in which section 2 comes into force, or in a later loan year.',
        'conditions': [
            'the words or expressions are used in respect of a loan year before the loan year in which section 2 comes into force',
            'the assigned meanings are the meanings in the Canada Student Loans Act',
        ],
        'overrides': [],
        'quote': 'Words and expressions used in this Act have, when used in respect of a loan year before the loan year in which this section comes into force, the meanings assigned to them by the Canada Student Loans Act .',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-LOAN-YEAR'],
    },
    {
        'id': 'CSFA-7-1',
        'provision': '7(1)',
        'section': '7',
        'kind': 'exemption',
        'actor': 'a borrower on a student loan',
        'statement': 'Beginning on April 1, 2023, no interest is payable by a borrower on a student loan. Subsection 7(1.1) preserves liability for interest that accrued before that day; this subsection does not itself state that saving.',
        'conditions': [
            'the day is on or after April 1, 2023',
            'the amount would otherwise be interest payable by a borrower on a student loan',
        ],
        'overrides': [],
        'quote': 'Beginning on April 1, 2023, no interest is payable by a borrower on a student loan.',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-BORROWER', 'CSFA-D-STUDENT-LOAN'],
    },
    {
        'id': 'CSFA-7-1.1',
        'provision': '7(1.1)',
        'section': '7',
        'kind': 'saving',
        'actor': 'a borrower liable for interest that accrued before April 1, 2023 on a student loan',
        'statement': 'For greater certainty, nothing in section 7 relieves a borrower from liability for interest that accrued before April 1, 2023 on a student loan. This is a saving of that pre-April 1, 2023 interest liability from the effect of subsection 7(1). The saved liability is not itself a provision of the current consolidation.',
        'conditions': [
            'the interest accrued before April 1, 2023',
            'the interest accrued on a student loan',
            'the borrower is the person who would otherwise be treated as relieved by section 7',
        ],
        'overrides': [
            {
                'kind': 'forGreaterCertainty',
                'target': 'interest that accrued before April 1, 2023 on a student loan',
                'words': 'For greater certainty',
                'note': 'The preserved liability is a subject matter, not an encoded provision.',
            },
            {
                'kind': 'exception',
                'target': 'interest that accrued before April 1, 2023 on a student loan',
                'words': 'nothing in this section relieves a borrower from liability for interest that accrued before April 1, 2023',
                'note': 'This saves that liability from section 7, including subsection 7(1), and the target is not a provision.',
            },
        ],
        'quote': 'For greater certainty, nothing in this section relieves a borrower from liability for interest that accrued before April 1, 2023 on a student loan.',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-BORROWER', 'CSFA-D-STUDENT-LOAN'],
    },
    {
        'id': 'CSFA-7-2',
        'provision': '7(2)',
        'section': '7',
        'kind': 'prohibition',
        'actor': 'any person who would charge a fee to a borrower on a student loan',
        'statement': 'No fee of any kind may be charged to a borrower on a student loan in respect of any period of studies during which the borrower is a full-time or part-time student, or in respect of any subsequent period ending on the last day of the sixth month after the month in which the borrower ceases to be a full-time student, where the student loan is made to a full-time student, or ceases to be a student, whether a part-time or full-time student, where the student loan is made to a part-time student.',
        'conditions': [
            'the charge would be a fee of any kind charged to a borrower on a student loan',
            'the fee is in respect of a period of studies during which the borrower is a full-time or part-time student, or in respect of a subsequent period ending on the last day of the sixth month after the month in which the borrower ceases to be a full-time student, in the case of a student loan made to a full-time student',
            'or the fee is in respect of that subsequent period ending on the last day of the sixth month after the month in which the borrower ceases to be a student, whether a part-time or full-time student, in the case of a student loan made to a part-time student',
        ],
        'overrides': [],
        'quote': 'No fee of any kind may be charged to a borrower on a student loan in respect of any period of studies during which the borrower is a full-time or part-time student or in respect of any subsequent period ending on (a) in the case of a student loan that is made to a full-time student, the last day of the sixth month after the month in which the borrower ceases to be a full-time student; and (b) in the case of a student loan that is made to a part-time student, the last day of the sixth month after the month in which the borrower ceases to be a student, whether a part-time or full-time student.',
        'formula': None,
        'amounts': [['full-time fee-free months', 6, 1], ['part-time fee-free months', 6, 1]],
        'defLinks': ['CSFA-D-BORROWER', 'CSFA-D-STUDENT-LOAN', 'CSFA-D-FT-STUDENT', 'CSFA-D-PT-STUDENT'],
    },
    {
        'id': 'CSFA-8-1',
        'provision': '8(1)',
        'section': '8',
        'kind': 'exemption',
        'actor': 'a borrower of a student loan made to a full-time student and prescribed by regulations under paragraph 15(1)(j)',
        'statement': 'Subject to the regulations, no amount on account of principal or interest in respect of a student loan prescribed by regulations made under paragraph 15(1)(j) that is made to a full-time student is required to be paid by the borrower until the last day of the seventh month after the month in which the borrower ceases to be a full-time student. The regulations and paragraph 15(1)(j) are not encoded in this block.',
        'conditions': [
            'the student loan is prescribed by regulations made under paragraph 15(1)(j)',
            'the student loan is made to a full-time student',
            'the amount would otherwise be payable on account of principal or interest',
            'the day is not later than the last day of the seventh month after the month in which the borrower ceases to be a full-time student',
        ],
        'overrides': [
            {
                'kind': 'subjectTo',
                'target': 'the regulations',
                'words': 'Subject to the regulations',
                'note': 'The deferral is subject to the regulations, which are not encoded in this block.',
            },
        ],
        'quote': 'Subject to the regulations, no amount on account of principal or interest in respect of a student loan prescribed by regulations made under paragraph 15(1)(j) that is made to a full-time student is required to be paid by the borrower until the last day of the seventh month after the month in which the borrower ceases to be a full-time student.',
        'formula': None,
        'amounts': [['full-time deferral months', 7, 1]],
        'defLinks': ['CSFA-D-BORROWER', 'CSFA-D-STUDENT-LOAN', 'CSFA-D-FT-STUDENT', 'CSFA-D-PRESCRIBED'],
    },
    {
        'id': 'CSFA-8-2',
        'provision': '8(2)',
        'section': '8',
        'kind': 'exemption',
        'actor': 'a borrower of a student loan made to a part-time student',
        'statement': 'Subject to the regulations, no amount on account of principal or interest in respect of a student loan that is made to a part-time student is required to be paid by the borrower until the last day of the seventh month after the month in which the borrower ceases to be a student, whether a part-time or full-time student. Unlike subsection 8(1), this subsection does not limit itself to loans prescribed under paragraph 15(1)(j).',
        'conditions': [
            'the student loan is made to a part-time student',
            'the amount would otherwise be payable on account of principal or interest',
            'the day is not later than the last day of the seventh month after the month in which the borrower ceases to be a student, whether a part-time or full-time student',
        ],
        'overrides': [
            {
                'kind': 'subjectTo',
                'target': 'the regulations',
                'words': 'Subject to the regulations',
                'note': 'The deferral is subject to the regulations, which are not encoded in this block.',
            },
        ],
        'quote': 'Subject to the regulations, no amount on account of principal or interest in respect of a student loan that is made to a part-time student is required to be paid by the borrower until the last day of the seventh month after the month in which the borrower ceases to be a student, whether a part-time or full-time student.',
        'formula': None,
        'amounts': [['part-time deferral months', 7, 1]],
        'defLinks': ['CSFA-D-BORROWER', 'CSFA-D-STUDENT-LOAN', 'CSFA-D-PT-STUDENT', 'CSFA-D-FT-STUDENT'],
    },
    {
        'id': 'CSFA-9-1',
        'provision': '9(1)',
        'section': '9',
        'kind': 'power',
        'actor': 'the Minister',
        'statement': 'The Minister may enter into an agreement with a lender respecting the payment of interest, or a province respecting the payment of interest on provincial student loans, by borrowers who are referred to in a regulation that is made under paragraph 15(1)(k.2). The marginal note says reservists and the operative text does not, so the rule follows the operative text. Paragraph 15(1)(k.2) is not encoded in this block.',
        'conditions': [
            'the agreement is with a lender respecting the payment of interest, or with a province respecting the payment of interest on provincial student loans',
            'the borrowers are referred to in a regulation that is made under paragraph 15(1)(k.2)',
        ],
        'overrides': [],
        'quote': 'The Minister may enter into an agreement with a lender respecting the payment of interest, or a province respecting the payment of interest on provincial student loans, by borrowers who are referred to in a regulation that is made under paragraph 15(1)(k.2).',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-MINISTER', 'CSFA-D-LENDER', 'CSFA-D-BORROWER'],
    },
    {
        'id': 'CSFA-9-2',
        'provision': '9(2)',
        'section': '9',
        'kind': 'power',
        'actor': 'the Minister',
        'statement': 'If there is no agreement under subsection 9(1), the Minister may pay the interest on behalf of those borrowers. This is a condition, not an override.',
        'conditions': [
            'there is no agreement under subsection 9(1)',
            'the interest is interest the Minister may pay on behalf of those borrowers',
        ],
        'overrides': [],
        'quote': 'If there is no agreement, the Minister may pay the interest on behalf of those borrowers.',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-MINISTER', 'CSFA-D-BORROWER'],
    },
    {
        'id': 'CSFA-9.1',
        'provision': '9.1',
        'section': '9.1',
        'kind': 'duty',
        'actor': 'a government institution that has control of personal information, as those terms are defined in section 3 of the Privacy Act',
        'statement': 'Personal information, as defined in section 3 of the Privacy Act, that is under the control of a government institution, as defined in that section, shall, on request, be made available to the Minister for the purposes of a regulation that is made under paragraph 15(1)(k.1), (k.2) or (k.3). The Privacy Act section 3 definitions, and the regulations under paragraphs 15(1)(k.1), (k.2) and (k.3), are not encoded in this block.',
        'conditions': [
            'the information is personal information as defined in section 3 of the Privacy Act',
            'the information is under the control of a government institution as defined in section 3 of the Privacy Act',
            'The information is requested; the text says on request and does not name who makes the request',
            'the making available is for the purposes of a regulation that is made under paragraph 15(1)(k.1), (k.2) or (k.3)',
        ],
        'overrides': [],
        'quote': 'Personal information , as defined in section 3 of the Privacy Act , that is under the control of a government institution , as defined in that section, shall, on request, be made available to the Minister for the purposes of a regulation that is made under paragraph 15(1)(k.1), (k.2) or (k.3).',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-MINISTER'],
    },
    {
        'id': 'CSFA-9.2-1',
        'provision': '9.2(1)',
        'section': '9.2',
        'kind': 'power',
        'actor': 'the Minister',
        'statement': 'The Minister may forgive an amount in respect of a student loan to a borrower who meets the prescribed conditions and begins to work in an underserved rural or remote community in one of the thirteen occupations listed in paragraphs (a) to (m). The prescribed conditions are set by the Regulations and are not encoded; the provision does not fix the amount that may be forgiven, and no amount is encoded.',
        'conditions': [
            'the amount forgiven is in respect of a student loan',
            'the borrower meets the prescribed conditions',
            'the borrower begins to work in an underserved rural or remote community',
            'the work is as a family physician, nurse, nurse practitioner, early childhood educator, dentist, dental hygienist, pharmacist, midwife, teacher, social worker, psychologist, personal support worker or physiotherapist (paragraphs (a) to (m))',
        ],
        'overrides': [],
        'quote': 'The Minister may forgive an amount in respect of a student loan to a borrower who meets the prescribed conditions and begins to work in an underserved rural or remote community as a (a) family physician; (b) nurse; (c) nurse practitioner; (d) early childhood educator; (e) dentist; (f) dental hygienist; (g) pharmacist; (h) midwife; (i) teacher; (j) social worker; (k) psychologist; (l) personal support worker; or (m) physiotherapist.',
        'formula': None,
        'amounts': [],
        'defLinks': [
            'CSFA-D-MINISTER',
            'CSFA-D-BORROWER',
            'CSFA-D-STUDENT-LOAN',
            'CSFA-D-PRESCRIBED',
            'CSFA-D-URRC',
            'CSFA-D-FAMILY-PHYSICIAN',
            'CSFA-D-NURSE',
            'CSFA-D-NURSE-PRACTITIONER',
            'CSFA-D-ECE',
            'CSFA-D-DENTIST',
            'CSFA-D-DENTAL-HYGIENIST',
            'CSFA-D-PHARMACIST',
            'CSFA-D-MIDWIFE',
            'CSFA-D-TEACHER',
            'CSFA-D-SOCIAL-WORKER',
            'CSFA-D-PSYCHOLOGIST',
            'CSFA-D-PSW',
            'CSFA-D-PHYSIOTHERAPIST',
        ],
    },
    {
        'id': 'CSFA-9.2-2',
        'provision': '9.2(2)',
        'section': '9.2',
        'kind': 'applicationGate',
        'actor': 'the Act',
        'statement': 'A forgiveness granted under subsection 9.2(1) takes effect on the prescribed day. Carried as an application gate on subsection 9.2(1): the provision fixes when the forgiveness takes effect. The prescribed day is set by the Regulations and is not encoded.',
        'conditions': [
            'the forgiveness is one granted under subsection 9.2(1)',
            'the effective day is the prescribed day',
        ],
        'overrides': [],
        'quote': 'The forgiveness takes effect on the prescribed day.',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-PRESCRIBED'],
    },
    {
        'id': 'CSFA-9.2-3',
        'provision': '9.2(3)',
        'section': '9.2',
        'kind': 'power',
        'actor': 'the Minister',
        'statement': 'For the purposes of a forgiveness under subsection 9.2(1), the Minister may enter into an agreement with a lender to purchase a student loan that the lender made.',
        'conditions': [
            'the agreement is for the purposes of subsection 9.2(1)',
            'the counterparty is a lender',
            'the agreement is for the purchase of a student loan made by that lender',
        ],
        'overrides': [],
        'quote': 'For the purposes of subsection (1), the Minister may enter into an agreement with a lender for the purchase of a student loan made by the lender.',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-MINISTER', 'CSFA-D-LENDER', 'CSFA-D-STUDENT-LOAN'],
    },
    {
        'id': 'CSFA-9.3-A',
        'provision': '9.3(a)',
        'section': '9.3',
        'kind': 'exemption',
        'actor': 'a borrower on a student loan prescribed by regulations made under paragraph 15(1)(j)',
        'statement': 'During the period that begins on March 30, 2020 and ends on September 30, 2020, no interest is payable by a borrower on a student loan prescribed by regulations made under paragraph 15(1)(j). This is a closed historical suspension, not subsection 7(1). Paragraph 15(1)(j) and the regulations under it are not encoded in this block.',
        'conditions': [
            'the day falls in the period that begins on March 30, 2020 and ends on September 30, 2020',
            'the amount would otherwise be interest payable by a borrower on a student loan prescribed by regulations made under paragraph 15(1)(j)',
        ],
        'overrides': [],
        'quote': 'During the period that begins on March 30, 2020 and ends on September 30, 2020, (a) no interest is payable by a borrower on a student loan prescribed by regulations made under paragraph 15(1)(j);',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-BORROWER', 'CSFA-D-STUDENT-LOAN', 'CSFA-D-PRESCRIBED'],
    },
    {
        'id': 'CSFA-9.3-B',
        'provision': '9.3(b)',
        'section': '9.3',
        'kind': 'exemption',
        'actor': 'a borrower on a student loan prescribed by regulations made under paragraph 15(1)(j)',
        'statement': 'During the period that begins on March 30, 2020 and ends on September 30, 2020, no amount on account of principal and interest in respect of a student loan prescribed by regulations made under paragraph 15(1)(j) is required to be paid by the borrower. Paragraph 15(1)(j) and the regulations under it are not encoded in this block.',
        'conditions': [
            'the day falls in the period that begins on March 30, 2020 and ends on September 30, 2020',
            'the amount would otherwise be payable on account of principal and interest in respect of a student loan prescribed by regulations made under paragraph 15(1)(j)',
        ],
        'overrides': [],
        'quote': '(b) no amount on account of principal and interest in respect of a student loan prescribed by regulations made under paragraph 15(1)(j) is required to be paid by the borrower.',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-BORROWER', 'CSFA-D-STUDENT-LOAN', 'CSFA-D-PRESCRIBED'],
    },
    {
        'id': 'CSFA-9.4',
        'provision': '9.4',
        'section': '9.4',
        'kind': 'exemption',
        'actor': 'a borrower on a student loan',
        'statement': 'During the period that begins on April 1, 2021 and ends on March 31, 2023, no interest is payable by a borrower on a student loan.',
        'conditions': [
            'the day falls in the period that begins on April 1, 2021 and ends on March 31, 2023',
            'the amount would otherwise be interest payable by a borrower on a student loan',
        ],
        'overrides': [],
        'quote': 'During the period that begins on April 1, 2021 and ends on March 31, 2023, no interest is payable by a borrower on a student loan.',
        'formula': None,
        'amounts': [],
        'defLinks': ['CSFA-D-BORROWER', 'CSFA-D-STUDENT-LOAN'],
    },
    {
        'id': 'CSFA-20.1-1',
        'provision': '20.1(1)',
        'section': '20.1',
        'kind': 'exemption',
        'actor': 'a borrower who ceased to be a full-time student during the six months before section 325 of the Budget Implementation Act, 2019, No. 1 comes into force',
        'statement': 'If a borrower ceased to be a full-time student at any time during the six months before the day on which section 325 of the Budget Implementation Act, 2019, No. 1 comes into force, no interest is payable by them on a student loan referred to in paragraph 7(1)(a), as it read on November 1, 2019, for the period that begins on that day and ends on the last day of the sixth month after the month in which the borrower ceased to be a full-time student. The text of paragraph 7(1)(a) as it read on November 1, 2019 is not in the current consolidation and is not encoded. The coming-into-force day of section 325 of the Budget Implementation Act, 2019, No. 1 is not stated in this Act.',
        'conditions': [
            'the borrower ceased to be a full-time student at any time during the six months before the day on which section 325 of the Budget Implementation Act, 2019, No. 1 comes into force',
            'the student loan is one referred to in paragraph 7(1)(a) as it read on November 1, 2019',
            'the interest-free period begins on that coming-into-force day and ends on the last day of the sixth month after the month in which the borrower ceased to be a full-time student',
        ],
        'overrides': [],
        'quote': 'If a borrower ceased to be a full-time student at any time during the six months before the day on which section 325 of the Budget Implementation Act, 2019, No. 1 comes into force, no interest is payable by them on a student loan referred to in paragraph 7(1)(a), as it read on November 1, 2019, for the period that begins on that day and ends on the last day of the sixth month after the month in which the borrower ceased to be a full-time student.',
        'formula': None,
        'amounts': [['look-back months', 6, 1], ['interest-free months', 6, 1]],
        'defLinks': ['CSFA-D-BORROWER', 'CSFA-D-STUDENT-LOAN', 'CSFA-D-FT-STUDENT'],
    },
    {
        'id': 'CSFA-20.1-2',
        'provision': '20.1(2)',
        'section': '20.1',
        'kind': 'exemption',
        'actor': 'a borrower who ceased to be a student, whether a part-time or full-time student, during the six months before section 325 of the Budget Implementation Act, 2019, No. 1 comes into force',
        'statement': 'If a borrower ceased to be a student, whether a part-time or full-time student, at any time during the six months before the day on which section 325 of the Budget Implementation Act, 2019, No. 1 comes into force, no interest is payable by them on a student loan referred to in paragraph 7(1)(b), as it read on November 1, 2019, for the period that begins on that day and ends on the last day of the sixth month after the month in which the borrower ceased to be a student, whether a part-time or full-time student. The text of paragraph 7(1)(b) as it read on November 1, 2019 is not in the current consolidation and is not encoded. The coming-into-force day of section 325 of the Budget Implementation Act, 2019, No. 1 is not stated in this Act.',
        'conditions': [
            'the borrower ceased to be a student, whether a part-time or full-time student, at any time during the six months before the day on which section 325 of the Budget Implementation Act, 2019, No. 1 comes into force',
            'the student loan is one referred to in paragraph 7(1)(b) as it read on November 1, 2019',
            'the interest-free period begins on that coming-into-force day and ends on the last day of the sixth month after the month in which the borrower ceased to be a student, whether a part-time or full-time student',
        ],
        'overrides': [],
        'quote': 'If a borrower ceased to be a student, whether a part-time or full-time student, at any time during the six months before the day on which section 325 of the Budget Implementation Act, 2019, No. 1 comes into force, no interest is payable by them on a student loan referred to in paragraph 7(1)(b), as it read on November 1, 2019, for the period that begins on that day and ends on the last day of the sixth month after the month in which the borrower ceased to be a student, whether a part-time or full-time student.',
        'formula': None,
        'amounts': [['look-back months', 6, 1], ['interest-free months', 6, 1]],
        'defLinks': ['CSFA-D-BORROWER', 'CSFA-D-STUDENT-LOAN', 'CSFA-D-PT-STUDENT', 'CSFA-D-FT-STUDENT'],
    },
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


def lean_name(rid):
    """Dots become _d before hyphens become _, so CSFA-9-1 and
    CSFA-9.1 do not collide."""
    return "rule_" + rid.replace(".", "_d").replace("-", "_")


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_csfa-repayment.py from its encoded "
                 "rule data. Do not edit by hand.")
    lines.append("-- Canada Student Financial Assistance Act (S-22.7): "
                 "repayment block")
    lines.append("-- (ss. 7 to 9.4 and 20.1, and the s. 2 definitions "
                 "they use).")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("namespace CaLaw.Rules.CsfaRepayment")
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
                    f"targetEncoded := "
                    f"{'true' if o['targetEncoded'] else 'false'}, "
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
    lines.append("")
    lines.append("end CaLaw.Rules.CsfaRepayment")
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return len(lines)


def main():
    cache = json.load(open(CACHE))
    acts = {inst["chapter"]: inst for inst in cache["en-acts"]}
    inst = acts["S-22.7"]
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
            failures.append(f"{r['id']}: formula is not encoded in this block")
        if r["section"] not in labels:
            failures.append(
                f"{r['id']}: section {r['section']} not in the "
                f"structural layer for S-22.7")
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
            # Computed, not handwritten: true only when the target
            # equals some rule's provision.
            o["targetEncoded"] = o["target"] in provisions
        for link in r["defLinks"]:
            if link not in definition_ids:
                failures.append(
                    f"{r['id']}: defLink {link} is not an encoded "
                    f"definition rule")
        for a in r["amounts"]:
            if len(a) != 3 or not isinstance(a[1], int) \
                    or not isinstance(a[2], int) or a[2] <= 0:
                failures.append(f"{r['id']}: bad amounts entry {a!r}")
    path = os.path.join(ROOT, "CaLaw", "Rules", "CsfaRepayment.lean")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    render(rules, labels, definition_ids, path)
    with open(os.path.join(ROOT, "results", "csfa-repayment-rules.json"),
              "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=1, ensure_ascii=False)
        f.write("\n")
    edges = [o for r in rules for o in r["overrides"]]
    resolved = sum(1 for o in edges if o.get("targetEncoded"))
    unenc = len(edges) - resolved
    # CSFA-2-3 records the s. 2(3) pointer. It is a definition
    # rule and not a defined term. CSFA-9.2-2 is an application
    # gate, matching the merged forgiveness block.
    defined_terms = [i for i in definition_ids if i != "CSFA-2-3"]
    print(f"S-22.7 csfa-repayment: {len(rules)} rules, "
          f"{len(defined_terms)} defined terms, "
          f"{len(edges)} override edges "
          f"({resolved} resolved inside the block, "
          f"{unenc} marked unencoded)")
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words and section checks pass")


if __name__ == "__main__":
    main()
