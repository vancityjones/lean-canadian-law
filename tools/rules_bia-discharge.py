#!/usr/bin/env python3
"""Rules block bia-discharge: Bankruptcy and Insolvency Act (B-3),
Part VI discharge provisions, ss. 168.1 to 178 (automatic discharge
and its timing, oppositions, the application for discharge and the
trustee's reports, mediation, the court's powers, personal income tax
debtors, the facts that bar an absolute discharge, certificates,
conditional discharges, and the debts a discharge does not release),
closed over the s. 2 definition of the date of the bankruptcy.

s. 177 and s. 169(3) are repeal placeholders and carry no rule.

The rule data below is the encoding of record. It was drafted, then
read field by field by a separate run that saw only this data, the
official text of the provisions and docs/rule-shape.md; its sustained
corrections were applied and re-judged by the same reader. The counts
are in the pull request.

No provision in the block computes an amount. Its numbers are
durations (months, days, years) and threshold tests (s. 172.1(1):
$200,000 or more and 75% or more; ss. 173(1)(a) and 174: fifty cents
on the dollar). The expression type has no comparison, so the tests
are carried in conditions and amounts, and the statements say so; no
rule carries a typed formula. Payments under s. 68 (surplus income,
block bia-surplus-income) appear as conditions, not override edges.

Marked gaps: the s. 2 terms the block uses other than the date of the
bankruptcy (among them the date of the initial bankruptcy event, claim
provable in bankruptcy and equity claim), "prescribed" forms, manners,
procedures and jurisdictions, Income Tax Act s. 223(1), and the
student and apprentice loan statutes.

This tool is the checker and the renderer, not the encoder. Same
checks and rendering as tools/rules_cwb.py and
tools/rules_bia-surplus-income.py. It renders CaLaw/Rules/BiaDischarge.lean
and writes results/bia-discharge-rules.json.

Run: python3 tools/rules_bia-discharge.py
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
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "BiaDischarge.lean")
JSON_OUT = os.path.join(ROOT, "results", "bia-discharge-rules.json")

DOB = "BIA-2-DOB"
PITD = "BIA-172.1-8"


def E(kind, target, words, note=""):
    """An override edge; targetEncoded is computed by main()."""
    return {"kind": kind, "target": target, "targetEncoded": False,
            "words": words, "note": note}


def R(id, provision, section, kind, actor, statement, conditions, quote,
      overrides=(), amounts=(), defLinks=()):
    return {"id": id, "provision": provision, "section": section,
            "kind": kind, "actor": actor, "statement": statement,
            "conditions": list(conditions), "overrides": list(overrides),
            "quote": quote, "formula": None,
            "amounts": [list(a) for a in amounts],
            "defLinks": list(defLinks)}


DIBE = " The date of the initial bankruptcy event (s. 2) is not encoded."
AUTO = ("Automatic discharge is an effect by operation of law; no rule kind "
        "names it, so it is carried as a definition of when the discharge "
        "takes effect.")
S68 = ("Payments under section 68 are the surplus income regime (block "
       "bia-surplus-income); the reference is a condition, not an override.")

DATA = [
    # ---------------- s. 2 ----------------
    R(DOB, "2", "2", "definition", "the Act",
      "The date of the bankruptcy, in respect of a person, is the date of "
      "the granting of a bankruptcy order against the person, the filing of "
      "an assignment in respect of the person, or the event that causes an "
      "assignment by the person to be deemed.",
      ["Three alternative events: a bankruptcy order granted against the "
       "person, an assignment filed in respect of the person, or the event "
       "that causes an assignment to be deemed"],
      "date of the bankruptcy , in respect of a person, means the date of "
      "(a) the granting of a bankruptcy order against the person, (b) the "
      "filing of an assignment in respect of the person, or (c) the event "
      "that causes an assignment by the person to be deemed;"),

    # ---------------- s. 168.1 ----------------
    R("BIA-168.1-1", "168.1(1)", "168.1", "applicationGate", "the Act",
      "The automatic discharge rules in paragraphs 168.1(1)(a) and (b) apply "
      "to an individual bankrupt, other than a personal income tax debtor "
      "under subsection 172.1(1), subject to subsection 168.1(2) and "
      "subsection 157.1(3) (not encoded).",
      ["The bankrupt is an individual",
       "The bankrupt is not a bankrupt referred to in subsection 172.1(1)"],
      "Subject to subsections (2) and 157.1(3), the following provisions "
      "apply in respect of an individual bankrupt other than a bankrupt "
      "referred to in subsection 172.1(1):",
      [E("subjectTo", "168.1(2)", "Subject to subsections (2) and 157.1(3)",
         "Subsection 168.1(2) ends automatic discharge for a bankrupt who "
         "applies for a discharge; subsection 157.1(3) (counselling) is "
         "outside the block."),
       E("subjectTo", "157.1(3)", "Subject to subsections (2) and 157.1(3)"),
       E("exception", "172.1(1)",
         "other than a bankrupt referred to in subsection 172.1(1)",
         "Personal income tax debtors are taken out of automatic discharge; "
         "their discharge needs a hearing under section 172.1.")]),
    R("BIA-168.1-1-a-i", "168.1(1)(a)(i)", "168.1", "definition",
      "the Act",
      "A first-time bankrupt is automatically discharged on the expiry of 9 "
      "months after the date of bankruptcy, unless in that period an "
      "opposition to the discharge has been filed or the bankrupt has been "
      "required to make payments under section 68. " + AUTO + " " + S68,
      ["Never before bankrupt under the laws of Canada or of any prescribed "
       "jurisdiction",
       "Discharge takes effect on the expiry of 9 months after the date of bankruptcy",
       "No opposition to the discharge filed in the 9-month period",
       "Not required, in the 9-month period, to make payments under section "
       "68 to the estate"],
      "on the expiry of 9 months after the date of bankruptcy unless, in "
      "that 9-month period, an opposition to the discharge has been filed or "
      "the bankrupt has been required to make payments under section 68 to "
      "the estate of the bankrupt, or",
      amounts=[("period after the date of bankruptcy (months)", 9, 1)],
      defLinks=[DOB]),
    R("BIA-168.1-1-a-ii", "168.1(1)(a)(ii)", "168.1", "definition",
      "the Act",
      "A first-time bankrupt is otherwise automatically discharged on the "
      "expiry of 21 months after the date of bankruptcy, unless an "
      "opposition has been filed before the automatic discharge takes "
      "effect. " + AUTO,
      ["Never before bankrupt under the laws of Canada or of any prescribed "
       "jurisdiction",
       "Discharge takes effect on the expiry of 21 months after the date of bankruptcy",
       "No opposition filed before the automatic discharge takes effect"],
      "on the expiry of 21 months after the date of bankruptcy unless an "
      "opposition to the discharge has been filed before the automatic "
      "discharge takes effect; and",
      amounts=[("period after the date of bankruptcy (months)", 21, 1)],
      defLinks=[DOB]),
    R("BIA-168.1-1-b-i", "168.1(1)(b)(i)", "168.1", "definition",
      "the Act",
      "A second-time bankrupt is automatically discharged on the expiry of "
      "24 months after the date of bankruptcy, unless in that period an "
      "opposition has been filed or the bankrupt has been required to make "
      "payments under section 68. " + AUTO + " " + S68,
      ["Bankrupt one time before under the laws of Canada or of any "
       "prescribed jurisdiction",
       "Discharge takes effect on the expiry of 24 months after the date of bankruptcy",
       "No opposition to the discharge filed in the 24-month period",
       "Not required, in the 24-month period, to make payments under section "
       "68 to the estate"],
      "on the expiry of 24 months after the date of bankruptcy unless, in "
      "that 24-month period, an opposition to the discharge has been filed "
      "or the bankrupt has been required to make payments under section 68 "
      "to the estate of the bankrupt, or",
      amounts=[("period after the date of bankruptcy (months)", 24, 1)],
      defLinks=[DOB]),
    R("BIA-168.1-1-b-ii", "168.1(1)(b)(ii)", "168.1", "definition",
      "the Act",
      "A second-time bankrupt is otherwise automatically discharged on the "
      "expiry of 36 months after the date of bankruptcy, unless an "
      "opposition has been filed before the automatic discharge takes "
      "effect. " + AUTO + " A bankrupt with two or more earlier bankruptcies "
      "has no automatic discharge under subsection 168.1(1).",
      ["Bankrupt one time before under the laws of Canada or of any "
       "prescribed jurisdiction",
       "Discharge takes effect on the expiry of 36 months after the date of bankruptcy",
       "No opposition filed before the automatic discharge takes effect"],
      "on the expiry of 36 months after the date of bankruptcy unless an "
      "opposition to the discharge has been filed before the automatic "
      "discharge takes effect.",
      amounts=[("period after the date of bankruptcy (months)", 36, 1)],
      defLinks=[DOB]),
    R("BIA-168.1-2-S", "168.1(2)", "168.1", "saving",
      "an individual bankrupt",
      "Subsection 168.1(1) does not prevent a bankrupt from applying to the "
      "court for a discharge before the bankrupt would otherwise be "
      "automatically discharged.",
      ["Before the bankrupt would otherwise be automatically discharged"],
      "Nothing in subsection (1) precludes a bankrupt from applying to the "
      "court for a discharge before the bankrupt would otherwise be "
      "automatically discharged,",
      [E("exception",
         "the bankrupt’s right to apply to the court for a discharge",
         "Nothing in subsection (1) precludes a bankrupt from applying to the "
         "court for a discharge",
         "Saving: preserves the right to apply against the automatic "
         "discharge scheme of subsection 168.1(1).")]),
    R("BIA-168.1-2-C", "168.1(2)", "168.1", "applicationGate", "the Act",
      "Subsection 168.1(1) ceases to apply to a bankrupt who applies to the "
      "court for a discharge.",
      ["The bankrupt has applied to the court for a discharge before the "
       "automatic discharge"],
      "that subsection ceases to apply to a bankrupt who makes such an "
      "application.",
      [E("exception", "168.1(1)",
         "that subsection ceases to apply to a bankrupt who makes such an "
         "application")]),
    R("BIA-168.1-3", "168.1(3)", "168.1", "applicationGate", "the Act",
      "The Act's provisions on discharge apply to a first-time individual "
      "bankrupt, whether or not the bankrupt applies for a discharge, to the "
      "extent they are not inconsistent with section 168.1.",
      ["The bankrupt is an individual who has never before been bankrupt "
       "under the laws of Canada or of any prescribed jurisdiction",
       "To the extent the provisions are not inconsistent with section 168.1",
       "Whether or not the bankrupt applies for a discharge under subsection "
       "168.1(2)"],
      "The provisions of this Act concerning the discharge of bankrupts "
      "apply in respect of an individual bankrupt who has never before been "
      "bankrupt under the laws of Canada or of any prescribed jurisdiction, "
      "to the extent that those provisions are not inconsistent with this "
      "section,",
      [E("subjectTo", "the provisions of this Act concerning the discharge "
         "of bankrupts",
         "to the extent that those provisions are not inconsistent with this "
         "section",
         "Priority clause: the general discharge provisions yield to section "
         "168.1 where they are inconsistent with it.")]),
    R("BIA-168.1-4", "168.1(4)", "168.1", "duty", "the trustee",
      "At least 15 days before a bankrupt's automatic discharge, the trustee "
      "must give notice of the impending discharge, in the prescribed form, "
      "to the Superintendent, the bankrupt and every creditor who has proved "
      "a claim, at the creditor's latest known address.",
      ["Not less than 15 days before the date of the automatic discharge",
       "In the prescribed form",
       "To the Superintendent, the bankrupt and every creditor who has proved "
       "a claim"],
      "The trustee shall, not less than 15 days before the date of a "
      "bankrupt’s automatic discharge, give notice of the impending "
      "discharge, in the prescribed form, to the Superintendent, the "
      "bankrupt and every creditor who has proved a claim, at the creditor’s "
      "latest known address.",
      amounts=[("notice before automatic discharge (days)", 15, 1)]),
    R("BIA-168.1-5", "168.1(5)", "168.1", "definition", "the Act",
      "An automatic discharge is deemed, for all purposes, to be an absolute "
      "and immediate order of discharge.",
      ["For all purposes"],
      "An automatic discharge is deemed, for all purposes, to be an absolute "
      "and immediate order of discharge.",
      [E("deeming", "an automatic discharge, deemed an absolute and "
         "immediate order of discharge",
         "is deemed, for all purposes, to be an absolute and immediate order "
         "of discharge",
         "The deemed thing is a subject matter. Through the deeming, the "
         "effects of an order of discharge (s. 178) attach to an automatic "
         "discharge.")]),
    R("BIA-168.1-6", "168.1(6)", "168.1", "duty", "the trustee",
      "Without delay after an automatic discharge, the trustee must issue the "
      "discharged bankrupt a certificate, in the prescribed form, declaring "
      "that the bankrupt is discharged and released from all debts except "
      "those referred to in subsection 178(1).",
      ["Without delay after the bankrupt has been automatically discharged",
       "In the prescribed form"],
      "Without delay after a bankrupt has been automatically discharged, the "
      "trustee shall issue a certificate to the discharged bankrupt, in the "
      "prescribed form, declaring that the bankrupt is discharged and is "
      "released from all debts except those matters referred to in "
      "subsection 178(1).",
      [E("exception", "178(1)",
         "except those matters referred to in subsection 178(1)",
         "The certificate's statement of release carries the section 178(1) "
         "exceptions.")]),
    R("BIA-168.1-6-B", "168.1(6)", "168.1", "duty", "the trustee",
      "The trustee must send a copy of the certificate to the "
      "Superintendent.",
      ["A certificate has been issued under subsection 168.1(6)"],
      "The trustee shall send a copy of the certificate to the "
      "Superintendent."),

    # ---------------- s. 168.2 ----------------
    R("BIA-168.2-1-a", "168.2(1)(a)", "168.2", "duty", "the Superintendent",
      "If the Superintendent opposes an automatic discharge, the "
      "Superintendent must give notice of the opposition and its grounds to "
      "the trustee and the bankrupt before the automatic discharge would "
      "otherwise take effect.",
      ["The Superintendent opposes the automatic discharge of an individual "
       "bankrupt",
       "Before the automatic discharge would otherwise take effect",
       "Notice together with the grounds"],
      "if the Superintendent opposes the discharge, the Superintendent must "
      "give notice of the opposition, together with the grounds for it, to "
      "the trustee and to the bankrupt before the automatic discharge would "
      "otherwise take effect;"),
    R("BIA-168.2-1-b", "168.2(1)(b)", "168.2", "duty", "a creditor",
      "If a creditor opposes an automatic discharge, the creditor must give "
      "notice of the opposition and its grounds to the Superintendent, the "
      "trustee and the bankrupt before the automatic discharge would "
      "otherwise take effect.",
      ["The creditor opposes the automatic discharge of an individual "
       "bankrupt",
       "Before the automatic discharge would otherwise take effect",
       "Notice together with the grounds"],
      "if a creditor opposes the discharge, the creditor must give notice of "
      "the opposition, together with the grounds for it, to the "
      "Superintendent, to the trustee and to the bankrupt before the "
      "automatic discharge would otherwise take effect; and"),
    R("BIA-168.2-1-c", "168.2(1)(c)", "168.2", "duty", "the trustee",
      "If the trustee opposes an automatic discharge, the trustee must give "
      "notice of the opposition in the prescribed form and manner, with its "
      "grounds, to the bankrupt and the Superintendent before the automatic "
      "discharge would otherwise take effect.",
      ["The trustee opposes the automatic discharge of an individual "
       "bankrupt",
       "Before the automatic discharge would otherwise take effect",
       "In the prescribed form and manner, together with the grounds"],
      "if the trustee opposes the discharge, the trustee must give notice of "
      "the opposition in the prescribed form and manner, together with the "
      "grounds for the opposition, to the bankrupt and the Superintendent "
      "before the automatic discharge would otherwise take effect."),
    R("BIA-168.2-2", "168.2(2)", "168.2", "duty", "the trustee",
      "If the Superintendent, a creditor or the trustee opposes an automatic "
      "discharge, the trustee must, unless the matter is to be mediated "
      "under section 170.1, apply without delay to the court for an "
      "appointment for the hearing of the opposition in the manner of "
      "sections 169 to 176; the hearing must be held within 30 days after "
      "the appointment or at a later time the court fixes at the bankrupt's "
      "or trustee's request.",
      ["The Superintendent, a creditor or the trustee opposes the automatic "
       "discharge",
       "Unless the matter is to be dealt with by mediation under section "
       "170.1",
       "Without delay",
       "Hearing within 30 days after the day the appointment is made, or at a "
       "later time fixed by the court at the bankrupt's or trustee's "
       "request"],
      "the trustee shall, unless the matter is to be dealt with by mediation "
      "under section 170.1, apply without delay to the court for an "
      "appointment for the hearing of the opposition in the manner referred "
      "to in sections 169 to 176,",
      [E("exception", "170.1(1)",
         "unless the matter is to be dealt with by mediation under section "
         "170.1",
         "An opposition solely on the grounds of paragraphs 173(1)(m) or (n) "
         "goes to mediation under section 170.1 instead of a hearing.")],
      amounts=[("hearing after appointment (days)", 30, 1)]),

    # ---------------- s. 169 ----------------
    R("BIA-169-1", "169(1)", "169", "definition", "the Act",
      "A bankruptcy order against, or an assignment by, a person other than "
      "a corporation or an individual to whom subsection 168.1(1) applies "
      "operates as an application for discharge.",
      ["The person is not a corporation",
       "The person is not an individual in respect of whom subsection "
       "168.1(1) applies"],
      "The making of a bankruptcy order against, or an assignment by, a "
      "person other than a corporation or an individual in respect of whom "
      "subsection 168.1(1) applies operates as an application for "
      "discharge.",
      [E("deeming", "a bankruptcy order or assignment, operating as an "
         "application for discharge",
         "operates as an application for discharge",
         "Not worded with 'deemed', but the provision directs that the order "
         "or assignment be treated as an application."),
       E("exception", "168.1(1)",
         "other than a corporation or an individual in respect of whom "
         "subsection 168.1(1) applies")]),
    R("BIA-169-2", "169(2)", "169", "duty", "the trustee",
      "Before proceeding to the trustee's own discharge, and not earlier than "
      "three months nor later than one year after the bankruptcy of a person "
      "whose bankruptcy operates as an application for discharge, the "
      "trustee must, on five days notice to the bankrupt, apply to the court "
      "for an appointment for a hearing; the hearing must be held within 30 "
      "days after the appointment or at another time the court fixes at the "
      "bankrupt's or trustee's request.",
      ["The bankruptcy operates as an application for discharge under "
       "subsection 169(1)",
       "Before the trustee proceeds to the trustee's own discharge",
       "Not earlier than three months and not later than one year after the "
       "bankruptcy",
       "On five days notice to the bankrupt",
       "Hearing within 30 days after the appointment, or at another time "
       "fixed by the court at the bankrupt's or trustee's request"],
      "shall, on five days notice to the bankrupt, apply to the court for an "
      "appointment for a hearing of the application for the bankrupt’s "
      "discharge,",
      amounts=[("earliest application after the bankruptcy (months)", 3, 1),
               ("latest application after the bankruptcy (years)", 1, 1),
               ("notice to the bankrupt (days)", 5, 1),
               ("hearing after appointment (days)", 30, 1)]),
    R("BIA-169-4", "169(4)", "169", "prohibition", "a bankrupt corporation",
      "A bankrupt corporation may not apply for a discharge unless it has "
      "satisfied its creditors' claims in full.",
      ["Unless it has satisfied the claims of its creditors in full"],
      "A bankrupt corporation may not apply for a discharge unless it has "
      "satisfied the claims of its creditors in full."),
    R("BIA-169-5", "169(5)", "169", "power", "the court",
      "Before issuing an appointment for a discharge hearing, the court may, "
      "if the trustee requests it, require funds to be deposited with, or a "
      "guarantee given to, the trustee for the trustee's fees and "
      "disbursements on the application.",
      ["Before issuing an appointment for hearing on an application for "
       "discharge",
       "If requested by the trustee",
       "As the court deems proper"],
      "The court may, before issuing an appointment for hearing on "
      "application for discharge, if requested by the trustee, require such "
      "funds to be deposited with, or such guarantee to be given to, the "
      "trustee, as it deems proper,"),
    R("BIA-169-6", "169(6)", "169", "duty", "the trustee",
      "On obtaining or being served with an appointment for a discharge "
      "hearing, the trustee must, at least 15 days before the hearing, send "
      "notice of it in the prescribed form and manner to the Superintendent, "
      "the bankrupt and every known creditor.",
      ["The trustee has obtained or been served with an appointment for "
       "hearing an application for discharge",
       "Not less than 15 days before the day appointed for the hearing",
       "In the prescribed form and manner"],
      "The trustee, on obtaining or being served with an appointment for "
      "hearing an application for discharge, shall, not less than 15 days "
      "before the day appointed for the hearing of the application, send a "
      "notice of the hearing, in the prescribed form and manner, to the "
      "Superintendent, the bankrupt and every known creditor, at the "
      "creditor’s latest known address.",
      amounts=[("notice before the hearing (days)", 15, 1)]),
    R("BIA-169-7", "169(7)", "169", "power", "the court",
      "Where the trustee is not available to perform the trustee's duties on "
      "a bankrupt's application for discharge, the court may authorize "
      "another person to perform them and give the directions necessary to "
      "bring the application before the court.",
      ["The trustee is not available to perform the duties required of a "
       "trustee on the bankrupt's application for discharge"],
      "the court may authorize any other person to perform such duties and "
      "may give such directions as it deems necessary to enable the "
      "application of the bankrupt to be brought before the court."),

    # ---------------- s. 170 ----------------
    R("BIA-170-1", "170(1)", "170", "duty", "the trustee",
      "The trustee must, in the prescribed circumstances and at the "
      "prescribed times, prepare a report in the prescribed form on the "
      "bankrupt's affairs, the causes of the bankruptcy, how the bankrupt "
      "has performed duties and obeyed court orders, the bankrupt's conduct "
      "before and after the date of the initial bankruptcy event, any "
      "conviction for an offence under the Act, and any other fact that "
      "would justify refusing an unconditional discharge." + DIBE,
      ["In the prescribed circumstances and at the prescribed times",
       "In the prescribed form",
       "Covers paragraphs (a) to (f)"],
      "The trustee shall, in the prescribed circumstances and at the "
      "prescribed times, prepare a report, in the prescribed form, with "
      "respect to"),
    R("BIA-170-1-R", "170(1)", "170", "duty", "the inspectors",
      "The trustee's report must be accompanied by a resolution of the "
      "inspectors declaring whether they approve or disapprove of it, with "
      "reasons if they disapprove.",
      ["Reasons must be given for disapproval"],
      "the report shall be accompanied by a resolution of the inspectors "
      "declaring whether or not they approve or disapprove of the report, "
      "and in the latter case the reasons of the disapproval shall be "
      "given."),
    R("BIA-170-2-A", "170(2)", "170", "duty", "the trustee",
      "Where a bankrupt's application for discharge is pending, the trustee "
      "must file the report in court at least two days, and send a copy to "
      "the Superintendent, the bankrupt and each creditor who requested one "
      "at least ten days, before the hearing.",
      ["An application of the bankrupt for a discharge is pending",
       "File in court not less than two days before the hearing",
       "Copies not less than ten days before the hearing, to the "
       "Superintendent, the bankrupt and each creditor who requested a copy"],
      "Where an application of a bankrupt for a discharge is pending, the "
      "trustee shall file the report prepared under subsection (1) in the "
      "court not less than two days, and forward a copy thereof to the "
      "Superintendent, to the bankrupt and to each creditor who requested a "
      "copy not less than ten days, before the day appointed for hearing the "
      "application,",
      amounts=[("filing before the hearing (days)", 2, 1),
               ("copies before the hearing (days)", 10, 1)]),
    R("BIA-170-2-B", "170(2)", "170", "duty", "the trustee",
      "In all other cases, the trustee must, before proceeding to the "
      "trustee's own discharge, file the report in court and send a copy to "
      "the Superintendent.",
      ["No application for discharge is pending",
       "Before the trustee proceeds to the trustee's own discharge"],
      "in all other cases the trustee, before proceeding to the discharge, "
      "shall file the report in the court and forward a copy to the "
      "Superintendent."),
    R("BIA-170-3", "170(3)", "170", "permission", "the Superintendent",
      "The Superintendent may make any further or other report to the court "
      "on a discharge application that the Superintendent thinks expedient.",
      ["On an application referred to in subsection 170(2)"],
      "The Superintendent may make such further or other report to the court "
      "as he deems expedient or as in his opinion ought to be before the "
      "court on the application referred to in subsection (2)."),
    R("BIA-170-4", "170(4)", "170", "permission",
      "the trustee or any creditor",
      "The trustee or any creditor may attend the court and be heard in "
      "person or by counsel.",
      [],
      "The trustee or any creditor may attend the court and be heard in "
      "person or by counsel."),
    R("BIA-170-5", "170(5)", "170", "definition", "the Act",
      "On a discharge application, the trustee's report is evidence of the "
      "statements it contains.",
      ["For the purposes of the application referred to in subsection "
       "170(2)"],
      "For the purposes of the application referred to in subsection (2), "
      "the report of the trustee is evidence of the statements therein "
      "contained."),
    R("BIA-170-6", "170(6)", "170", "duty", "a bankrupt",
      "A bankrupt who intends to dispute a statement in the trustee's report "
      "must, at or before the hearing time, give the trustee written notice "
      "specifying the statements to be disputed.",
      ["The bankrupt intends to dispute a statement in the report",
       "At or before the time appointed for the hearing",
       "In writing"],
      "the bankrupt shall at or before the time appointed for hearing the "
      "application for discharge give notice in writing to the trustee "
      "specifying the statements in the report that he proposes at the "
      "hearing to dispute."),
    R("BIA-170-7", "170(7)", "170", "duty", "a creditor",
      "A creditor who intends to oppose the discharge on grounds other than "
      "those in the trustee's report must give notice of the opposition and "
      "its grounds to the trustee and the bankrupt at or before the hearing "
      "time.",
      ["The creditor intends to oppose on grounds other than those in the "
       "trustee's report",
       "At or before the time appointed for the hearing"],
      "A creditor who intends to oppose the discharge of a bankrupt on "
      "grounds other than those mentioned in the trustee’s report shall give "
      "notice of the intended opposition, stating the grounds thereof to the "
      "trustee and to the bankrupt at or before the time appointed for the "
      "hearing of the application for discharge."),

    # ---------------- s. 170.1 ----------------
    R("BIA-170.1-1", "170.1(1)", "170.1", "duty", "the trustee",
      "If a creditor or the trustee opposes an individual bankrupt's "
      "discharge solely on the grounds in paragraph 173(1)(m) or (n), or "
      "both, the trustee must send an application for mediation in the "
      "prescribed form to the official receiver within five days after the "
      "day the bankrupt would have been automatically discharged, or within "
      "any further time the official receiver allows.",
      ["The bankrupt is an individual",
       "Opposed by a creditor or the trustee",
       "Solely on grounds referred to in either or both of paragraphs "
       "173(1)(m) and (n)",
       "Within five days after the day of the would-be automatic discharge, "
       "or any further time the official receiver allows",
       "In the prescribed form"],
      "the trustee shall send an application for mediation, in the "
      "prescribed form, to the official receiver within five days after the "
      "day on which the bankrupt would have been automatically discharged "
      "had the opposition not been filed or within any further time after "
      "that day that the official receiver may allow.",
      amounts=[("application for mediation (days)", 5, 1)]),
    R("BIA-170.1-2", "170.1(2)", "170.1", "duty",
      "the parties to a mediation under s. 170.1",
      "A mediation must be conducted in accordance with the prescribed "
      "procedures, which are not encoded.",
      ["In accordance with prescribed procedures"],
      "A mediation is to be in accordance with prescribed procedures."),
    R("BIA-170.1-3", "170.1(3)", "170.1", "duty", "the trustee",
      "If mediation does not resolve the issues, or the bankrupt fails to "
      "comply with conditions set by the mediation, the trustee must apply "
      "without delay to the court for an appointment for a hearing, to be "
      "held within 30 days after the appointment or at a later time the "
      "court fixes.",
      ["The issues are not resolved by the mediation, or the bankrupt failed "
       "to comply with conditions established as a result of the mediation",
       "Without delay",
       "Hearing within 30 days after the appointment, or at a later time "
       "fixed by the court"],
      "the trustee shall without delay apply to the court for an appointment "
      "for the hearing of the matter",
      amounts=[("hearing after appointment (days)", 30, 1)]),
    R("BIA-170.1-3-G", "170.1(3)", "170.1", "applicationGate", "the Act",
      "The provisions of Part VI on discharge applications to the court "
      "apply, with any modifications the circumstances require, to an "
      "application under subsection 170.1(3).",
      ["With any modifications that the circumstances require"],
      "the provisions of this Part relating to applications to the court in "
      "relation to the discharge of a bankrupt apply, with any modifications "
      "that the circumstances require, in respect of an application to the "
      "court under this subsection"),
    R("BIA-170.1-4-a", "170.1(4)(a)", "170.1", "duty", "the trustee",
      "If the bankrupt complies with the conditions set by the mediation, "
      "the trustee must without delay issue the bankrupt a certificate of "
      "discharge in the prescribed form releasing the bankrupt from debts "
      "other than those referred to in subsection 178(1).",
      ["The bankrupt complies with the conditions established as a result of "
       "the mediation",
       "Without delay",
       "In the prescribed form"],
      "issue to the bankrupt a certificate of discharge in the prescribed "
      "form releasing the bankrupt from their debts other than those "
      "referred to in subsection 178(1); and",
      [E("exception", "178(1)",
         "other than those referred to in subsection 178(1)")]),
    R("BIA-170.1-4-b", "170.1(4)(b)", "170.1", "duty", "the trustee",
      "The trustee must without delay send a copy of the certificate of "
      "discharge to the Superintendent.",
      ["The bankrupt complies with the conditions established as a result of "
       "the mediation",
       "Without delay"],
      "send a copy of the certificate of discharge to the Superintendent."),
    R("BIA-170.1-5", "170.1(5)", "170.1", "definition", "the Act",
      "Documents in a file on the mediation of a matter form part of the "
      "records referred to in subsection 11.1(2), which is not encoded.",
      ["Documents contained in a file on the mediation of a matter"],
      "Documents contained in a file on the mediation of a matter form part "
      "of the records referred to in subsection 11.1(2)."),

    # ---------------- s. 171 ----------------
    R("BIA-171-1", "171(1)", "171", "duty", "the trustee",
      "On the Superintendent's request, the trustee must, within two months "
      "after appointment or a longer period the Superintendent allows, "
      "prepare in the prescribed form and file with the Superintendent a "
      "report setting out the debtor's name (and for a corporation, its "
      "directors and officers), where applicable the persons who in the "
      "trustee's opinion controlled the operations or were responsible for, "
      "or directed, most of the debtor's liabilities, whether the deficiency "
      "is accounted for or, if not, whether there is evidence of a "
      "substantial disappearance of property, "
      "the trustee's opinion on the probable causes of the bankruptcy from "
      "the listed causes (misfortune, inexperience, incompetence, "
      "carelessness, over-expansion, unwarranted speculation, gross "
      "negligence, fraud, other), and the facts relied on.",
      ["On a request by the Superintendent",
       "Within two months after the trustee's appointment, or a longer "
       "period the Superintendent allows",
       "In the prescribed form",
       "The causes opinion is arrived at after consultation with the "
       "inspectors and other persons"],
      "On a request therefor by the Superintendent the trustee shall, within "
      "two months after the trustee’s appointment or within such longer "
      "period as the Superintendent may allow, prepare in the prescribed "
      "form and file with the Superintendent a report setting out the "
      "following information:",
      amounts=[("report after appointment (months)", 2, 1)]),
    R("BIA-171-2", "171(2)", "171", "duty", "the trustee",
      "The trustee must immediately prepare, in the prescribed form, a "
      "separate report containing only the information under paragraphs "
      "171(1)(a) and (b), and send a copy by prepaid registered or certified "
      "mail marked private and confidential to each person named under "
      "those paragraphs.",
      ["Immediately",
       "In the prescribed form",
       "By prepaid registered or certified mail, in an envelope marked "
       "private and confidential"],
      "A separate report containing only the information to be given to the "
      "Superintendent pursuant to paragraphs (1)(a) and (b) shall be "
      "immediately prepared in the prescribed form by the trustee"),
    R("BIA-171-3", "171(3)", "171", "duty", "the trustee",
      "After two months, and not later than three months, from filing the "
      "report with the Superintendent, the trustee must file the separate "
      "report with the official receiver.",
      ["After the expiration of two months from filing the report with the "
       "Superintendent",
       "Not later than three months after that date"],
      "After the expiration of two months from the date of filing the report "
      "with the Superintendent and not later than three months after that "
      "date, the trustee shall file with the official receiver the report "
      "prepared pursuant to subsection (2).",
      amounts=[("earliest filing (months)", 2, 1),
               ("latest filing (months)", 3, 1)]),
    R("BIA-171-4", "171(4)", "171", "prohibition", "the trustee",
      "If, before filing with the official receiver, the trustee is served "
      "with a court application by a person named in the separate report to "
      "alter it or dispense with the filing, the trustee must not file the "
      "report except as the court directs.",
      ["Before the report is filed with the official receiver",
       "The trustee is served with a copy of an application by a person "
       "named under paragraphs 171(1)(a) and (b) to alter the report or to "
       "dispense with the requirements of subsection 171(3)",
       "Except as may be directed by the court"],
      "the trustee shall not file the report under subsection (3) except as "
      "may be directed by the court.",
      [E("notwithstanding", "171(3)", "Notwithstanding subsection (3)",
         "Displaces the filing duty in subsection 171(3) while the "
         "application is pending.")]),
    R("BIA-171-5", "171(5)", "171", "duty", "the trustee",
      "Where the court has directed an alteration of the report to be filed "
      "with the official receiver, the trustee must inform the "
      "Superintendent of it.",
      ["The report to be filed under subsection 171(3) has been altered on "
       "the direction of the court"],
      "the trustee shall inform the Superintendent of any alteration so "
      "made,"),
    R("BIA-171-5-B", "171(5)", "171", "duty", "the Superintendent",
      "The Superintendent must alter the trustee's report to the "
      "Superintendent accordingly.",
      ["The trustee has informed the Superintendent of a court-directed "
       "alteration"],
      "the Superintendent shall alter the report made to him by the trustee "
      "accordingly."),
    R("BIA-171-6-A", "171(6)", "171", "exemption", "the trustee",
      "The trustee is not liable for statements made or opinions expressed "
      "in good faith under section 171.",
      ["In good faith",
       "Made or purporting to be made under section 171"],
      "The trustee is not liable for any statements made or opinions "
      "expressed by him in good faith and made or purporting to be made by "
      "him pursuant to this section,"),
    R("BIA-171-6-B", "171(6)", "171", "exemption", "any person",
      "No person is liable for publishing, or referring to matters in, the "
      "trustee's report to the official receiver if done after the report is "
      "filed with the official receiver.",
      ["The publication or reference is made after the report is filed with "
       "the official receiver"],
      "nor is any person liable for publishing, or referring to any matters "
      "contained in, the report of the trustee to the official receiver if "
      "the publication or reference is made after the filing of the report "
      "with the official receiver."),

    # ---------------- s. 172 ----------------
    R("BIA-172-1", "172(1)", "172", "power", "the court",
      "On hearing a bankrupt's application for discharge, other than that of "
      "a personal income tax debtor under section 172.1, the court may grant "
      "or refuse an absolute order of discharge, suspend an absolute order "
      "for a specified time, or grant an order subject to terms or "
      "conditions about later earnings or income or after-acquired property.",
      ["On the hearing of an application of a bankrupt for a discharge",
       "Not a bankrupt referred to in section 172.1",
       "One of paragraphs (a), (b), (c)"],
      "On the hearing of an application of a bankrupt for a discharge, other "
      "than a bankrupt referred to in section 172.1, the court may",
      [E("exception", "172.1(1)",
         "other than a bankrupt referred to in section 172.1")]),
    R("BIA-172-2", "172(2)", "172", "duty", "the court",
      "On proof of any of the facts in section 173 (orally under oath, by "
      "affidavit or otherwise), the court must refuse the discharge, suspend "
      "it for a period it thinks proper, or require the bankrupt, as a "
      "condition of discharge, to perform acts, pay money, consent to "
      "judgments or comply with other terms it directs.",
      ["Proof of any of the facts referred to in section 173",
       "Proof may be given orally under oath, by affidavit or otherwise",
       "One of paragraphs (a), (b), (c)"],
      "The court shall, on proof of any of the facts referred to in section "
      "173, which proof may be given orally under oath, by affidavit or "
      "otherwise,"),
    R("BIA-172-3", "172(3)", "172", "power", "the court",
      "If, more than one year after an order under section 172, the bankrupt "
      "satisfies the court there is no reasonable probability of being able "
      "to comply with its terms, the court may modify the terms of the order "
      "or of any substituted order as it thinks fit.",
      ["At any time after one year after the date of the order",
       "The bankrupt satisfies the court there is no reasonable probability "
       "of being in a position to comply with the terms"],
      "the court may modify the terms of the order or of any substituted "
      "order, in such manner and on such conditions as it may think fit.",
      amounts=[("period after the order (years)", 1, 1)]),
    R("BIA-172-4", "172(4)", "172", "power", "the court",
      "The powers to suspend a discharge and to attach conditions to it may "
      "be exercised concurrently.",
      [],
      "The powers of suspending and of attaching conditions to the discharge "
      "of a bankrupt may be exercised concurrently."),

    # ---------------- s. 172.1 ----------------
    R("BIA-172.1-1", "172.1(1)", "172.1", "applicationGate", "the Act",
      "Section 172.1 governs the discharge of a bankrupt who has $200,000 or "
      "more of personal income tax debt that is 75% or more of the "
      "bankrupt's total unsecured proven claims: the discharge hearing may "
      "not be held before the periods in paragraphs (a) to (c). Both "
      "thresholds are inclusive; they are tests, not computations, and are "
      "carried in conditions and amounts.",
      ["Personal income tax debt of $200,000 or more",
       "Personal income tax debt of 75% or more of the bankrupt's total "
       "unsecured proven claims",
       "Both conditions together"],
      "In the case of a bankrupt who has $200,000 or more of personal income "
      "tax debt and whose personal income tax debt represents 75% or more of "
      "the bankrupt’s total unsecured proven claims, the hearing of an "
      "application for a discharge may not be held before the expiry of",
      amounts=[("personal income tax debt threshold (dollars)", 200000, 1),
               ("share of total unsecured proven claims", 75, 100)],
      defLinks=[PITD]),
    R("BIA-172.1-1-a-i", "172.1(1)(a)(i)", "172.1", "prohibition",
      "the court",
      "For a first-time bankrupt not required to make section 68 payments at "
      "any time in the first 9 months, the discharge hearing may not be held "
      "before 9 months after the date of bankruptcy. " + S68,
      ["A bankrupt referred to in subsection 172.1(1)",
       "Never before bankrupt under the laws of Canada or of any prescribed "
       "jurisdiction",
       "Not required to make payments under section 68 at any time during "
       "those 9 months",
       "Hearing not held before the expiry of 9 months after the date of bankruptcy"],
      "9 months after the date of bankruptcy if the bankrupt has not been "
      "required to make payments under section 68 to the estate of the "
      "bankrupt at any time during those 9 months, or",
      amounts=[("period after the date of bankruptcy (months)", 9, 1)],
      defLinks=[DOB, PITD]),
    R("BIA-172.1-1-a-ii", "172.1(1)(a)(ii)", "172.1", "prohibition",
      "the court",
      "For any other first-time bankrupt, the discharge hearing may not be "
      "held before 21 months after the date of bankruptcy.",
      ["A bankrupt referred to in subsection 172.1(1)",
       "Never before bankrupt under the laws of Canada or of any prescribed "
       "jurisdiction",
       "In any other case than subparagraph (a)(i)",
       "Hearing not held before the expiry of 21 months after the date of bankruptcy"],
      "21 months after the date of bankruptcy, in any other case;",
      amounts=[("period after the date of bankruptcy (months)", 21, 1)],
      defLinks=[DOB, PITD]),
    R("BIA-172.1-1-b-i", "172.1(1)(b)(i)", "172.1", "prohibition",
      "the court",
      "For a second-time bankrupt not required to make section 68 payments "
      "at any time in the first 24 months, the discharge hearing may not be "
      "held before 24 months after the date of bankruptcy. " + S68,
      ["A bankrupt referred to in subsection 172.1(1)",
       "Bankrupt one time before under the laws of Canada or of any "
       "prescribed jurisdiction",
       "Not required to make payments under section 68 at any time during "
       "those 24 months",
       "Hearing not held before the expiry of 24 months after the date of bankruptcy"],
      "24 months after the date of bankruptcy if the bankrupt has not been "
      "required to make payments under section 68 to the estate of the "
      "bankrupt at any time during those 24 months, or",
      amounts=[("period after the date of bankruptcy (months)", 24, 1)],
      defLinks=[DOB, PITD]),
    R("BIA-172.1-1-b-ii", "172.1(1)(b)(ii)", "172.1", "prohibition",
      "the court",
      "For any other second-time bankrupt, the discharge hearing may not be "
      "held before 36 months after the date of bankruptcy.",
      ["A bankrupt referred to in subsection 172.1(1)",
       "Bankrupt one time before under the laws of Canada or of any "
       "prescribed jurisdiction",
       "In any other case than subparagraph (b)(i)",
       "Hearing not held before the expiry of 36 months after the date of bankruptcy"],
      "36 months after the date of bankruptcy, in any other case; and",
      amounts=[("period after the date of bankruptcy (months)", 36, 1)],
      defLinks=[DOB, PITD]),
    R("BIA-172.1-1-c", "172.1(1)(c)", "172.1", "prohibition", "the court",
      "For any other bankrupt referred to in subsection 172.1(1), the "
      "discharge hearing may not be held before 36 months after the date of "
      "the bankruptcy.",
      ["A bankrupt referred to in subsection 172.1(1)",
       "Any bankrupt not within paragraph (a) or (b)",
       "Hearing not held before the expiry of 36 months after the date of the bankruptcy"],
      "in the case of any other bankrupt, 36 months after the date of the "
      "bankruptcy.",
      amounts=[("period after the date of the bankruptcy (months)", 36, 1)],
      defLinks=[DOB, PITD]),
    R("BIA-172.1-2", "172.1(2)", "172.1", "duty", "the trustee",
      "Before proceeding to the trustee's own discharge, and before the "
      "first day the hearing could be held, the trustee must, on five days "
      "notice to the bankrupt, apply to the court for an appointment for a "
      "hearing of a personal income tax debtor's discharge application.",
      ["The bankrupt is referred to in subsection 172.1(1)",
       "Before the trustee proceeds to the trustee's own discharge and "
       "before the first day the hearing could be held",
       "On five days notice to the bankrupt"],
      "the trustee must, on five days notice to the bankrupt, apply to the "
      "court for an appointment for a hearing of the application for the "
      "bankrupt’s discharge.",
      amounts=[("notice to the bankrupt (days)", 5, 1)],
      defLinks=[PITD]),
    R("BIA-172.1-3", "172.1(3)", "172.1", "duty", "the court",
      "On hearing a personal income tax debtor's discharge application, the "
      "court must, subject to subsection 172.1(4), refuse the discharge, "
      "suspend it for a period it thinks proper, or require the bankrupt, as "
      "a condition of discharge, to perform acts, pay money, consent to "
      "judgments or comply with other terms it directs. An absolute "
      "discharge is not among the options.",
      ["On the hearing of an application for a discharge referred to in "
       "subsection 172.1(1)",
       "One of paragraphs (a), (b), (c)"],
      "On the hearing of an application for a discharge referred to in "
      "subsection (1), the court shall, subject to subsection (4),",
      [E("subjectTo", "172.1(4)", "subject to subsection (4)",
         "The choice among the three outcomes is made taking the subsection "
         "172.1(4) factors into account.")],
      defLinks=[PITD]),
    R("BIA-172.1-4", "172.1(4)", "172.1", "duty", "the court",
      "In deciding a personal income tax debtor's discharge application, the "
      "court must take into account the bankrupt's circumstances when the "
      "debt was incurred, the efforts made to pay it, whether other debts "
      "were paid while reasonable efforts to pay it were not made, and the "
      "bankrupt's future financial prospects.",
      ["(a) the circumstances of the bankrupt when the personal income tax "
       "debt was incurred",
       "(b) the efforts, if any, made to pay the personal income tax debt",
       "(c) whether payments were made on other debts while failing to make "
       "reasonable efforts to pay the personal income tax debt",
       "(d) the bankrupt's financial prospects for the future"],
      "In making a decision in respect of the application, the court must "
      "take into account",
      defLinks=[PITD]),
    R("BIA-172.1-5", "172.1(5)", "172.1", "duty", "the court",
      "If the court suspends the discharge, the order must require the "
      "bankrupt to file monthly income and expense statements with the "
      "trustee and to file all returns of income required by law.",
      ["The court makes an order suspending the discharge"],
      "If the court makes an order suspending the discharge, the court "
      "shall, in the order, require the bankrupt to file income and expense "
      "statements with the trustee each month and to file all returns of "
      "income required by law to be filed.",
      amounts=[("income and expense statement interval (months)", 1, 1)]),
    R("BIA-172.1-6", "172.1(6)", "172.1", "power", "the court",
      "If, more than one year after an order under section 172.1, the "
      "bankrupt satisfies the court there is no reasonable probability of "
      "being able to comply with its terms, the court may modify the terms "
      "of the order or any substituted order as it thinks fit.",
      ["At any time after one year after the day the order is made",
       "The bankrupt satisfies the court there is no reasonable probability "
       "of being in a position to comply with the terms"],
      "the court may modify the terms of the order or of any substituted "
      "order, in any manner and on any conditions that it thinks fit.",
      amounts=[("period after the order (years)", 1, 1)]),
    R("BIA-172.1-7", "172.1(7)", "172.1", "power", "the court",
      "The powers to suspend a discharge and to attach conditions to it may "
      "be exercised concurrently.",
      [],
      "The powers of suspending and of attaching conditions to the discharge "
      "of a bankrupt may be exercised concurrently."),
    R(PITD, "172.1(8)", "172.1", "definition", "the Act",
      "For section 172.1, personal income tax debt is the amount payable by "
      "an individual within the meaning of Income Tax Act subsection 223(1) "
      "without reference to its paragraphs (b) to (c), plus the amount "
      "payable under provincial legislation imposing a similar income tax on "
      "individuals, including interest, penalties and fines; it excludes an "
      "amount relating to a corporation's obligation for which the "
      "individual is liable as a director. ITA s. 223(1) is not encoded.",
      ["For the purpose of section 172.1",
       "Includes interest, penalties and fines under the Income Tax Act or "
       "the provincial legislation",
       "Excludes amounts for which the individual is or was liable as a "
       "director of a corporation for the corporation's obligation"],
      "personal income tax debt means the amount payable, within the meaning "
      "of subsection 223(1) of the Income Tax Act without reference to "
      "paragraphs (b) to (c), by an individual",
      [E("forGreaterCertainty",
         "interest, penalties or fines within personal income tax debt",
         "including, for greater certainty, the amount of any interest, "
         "penalties or fines imposed under the Income Tax Act or the "
         "provincial legislation")]),

    # ---------------- s. 173 ----------------
    R("BIA-173-1-a", "173(1)(a)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt's assets are not worth fifty "
      "cents on the dollar of unsecured liabilities, unless the bankrupt "
      "satisfies the court that this arose from circumstances for which the "
      "bankrupt cannot justly be held responsible. The ratio is a test, not "
      "a computation; section 174 deems when it is met.",
      ["Assets of a value below fifty cents on the dollar on the amount of "
       "the unsecured liabilities (strict: 'not of a value equal to')",
       "Not where the bankrupt satisfies the court the shortfall arose from "
       "circumstances for which the bankrupt cannot justly be held "
       "responsible"],
      "the assets of the bankrupt are not of a value equal to fifty cents on "
      "the dollar on the amount of the bankrupt’s unsecured liabilities, "
      "unless the bankrupt satisfies the court",
      amounts=[("assets to unsecured liabilities", 50, 100)]),
    R("BIA-173-1-b", "173(1)(b)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt has omitted to keep usual and "
      "proper books of account sufficiently disclosing the business and "
      "financial position, from three years before the date of the initial "
      "bankruptcy event to the date of the bankruptcy, both included. The "
      "date of the initial bankruptcy event (s. 2) is not encoded.",
      ["Books usual and proper in the business carried on",
       "Within the period from three years before the date of the initial "
       "bankruptcy event to the date of the bankruptcy, both dates included"],
      "the bankrupt has omitted to keep such books of account as are usual "
      "and proper in the business carried on by the bankrupt",
      amounts=[("look-back before the initial bankruptcy event (years)",
                3, 1)],
      defLinks=[DOB]),
    R("BIA-173-1-c", "173(1)(c)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt continued to trade after "
      "becoming aware of being insolvent.",
      ["After becoming aware of being insolvent"],
      "the bankrupt has continued to trade after becoming aware of being "
      "insolvent;"),
    R("BIA-173-1-d", "173(1)(d)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt failed to account "
      "satisfactorily for a loss of assets or a deficiency of assets to meet "
      "liabilities.",
      [],
      "the bankrupt has failed to account satisfactorily for any loss of "
      "assets or for any deficiency of assets to meet the bankrupt’s "
      "liabilities;"),
    R("BIA-173-1-e", "173(1)(e)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt brought on or contributed to "
      "the bankruptcy by rash and hazardous speculation, unjustifiable "
      "extravagance in living, gambling, or culpable neglect of business "
      "affairs.",
      [],
      "the bankrupt has brought on, or contributed to, the bankruptcy by "
      "rash and hazardous speculations, by unjustifiable extravagance in "
      "living, by gambling or by culpable neglect of the bankrupt’s business "
      "affairs;"),
    R("BIA-173-1-f", "173(1)(f)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt put creditors to unnecessary "
      "expense by a frivolous or vexatious defence to an action properly "
      "brought.",
      [],
      "the bankrupt has put any of the bankrupt’s creditors to unnecessary "
      "expense by a frivolous or vexatious defence to any action properly "
      "brought against the bankrupt;"),
    R("BIA-173-1-g", "173(1)(g)", "173", "definition", "the Act",
      "A fact under section 172: within three months before the date of the "
      "initial bankruptcy event to the date of the bankruptcy, both "
      "included, the bankrupt incurred unjustifiable expense by bringing a "
      "frivolous or vexatious action." + DIBE,
      ["Within the period from three months before the date of the initial "
       "bankruptcy event to the date of the bankruptcy, both dates included"],
      "incurred unjustifiable expense by bringing a frivolous or vexatious "
      "action;",
      amounts=[("look-back before the initial bankruptcy event (months)",
                3, 1)],
      defLinks=[DOB]),
    R("BIA-173-1-h", "173(1)(h)", "173", "definition", "the Act",
      "A fact under section 172: within the same three-month window, when "
      "unable to pay debts as they became due, the bankrupt gave an undue "
      "preference to a creditor." + DIBE,
      ["Within the period from three months before the date of the initial "
       "bankruptcy event to the date of the bankruptcy, both dates included",
       "When unable to pay debts as they became due"],
      "when unable to pay debts as they became due, given an undue "
      "preference to any of the bankrupt’s creditors;",
      amounts=[("look-back before the initial bankruptcy event (months)",
                3, 1)],
      defLinks=[DOB]),
    R("BIA-173-1-i", "173(1)(i)", "173", "definition", "the Act",
      "A fact under section 172: within the same three-month window, the "
      "bankrupt incurred liabilities in order to make assets equal to fifty "
      "cents on the dollar of unsecured liabilities." + DIBE,
      ["Within the period from three months before the date of the initial "
       "bankruptcy event to the date of the bankruptcy, both dates included"],
      "incurred liabilities in order to make the bankrupt’s assets equal to "
      "fifty cents on the dollar on the amount of the bankrupt’s unsecured "
      "liabilities;",
      amounts=[("look-back before the initial bankruptcy event (months)",
                3, 1),
               ("assets to unsecured liabilities", 50, 100)],
      defLinks=[DOB]),
    R("BIA-173-1-j", "173(1)(j)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt has been bankrupt before or "
      "made a proposal to creditors.",
      [],
      "the bankrupt has on any previous occasion been bankrupt or made a "
      "proposal to creditors;"),
    R("BIA-173-1-k", "173(1)(k)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt has been guilty of fraud or "
      "fraudulent breach of trust.",
      [],
      "the bankrupt has been guilty of any fraud or fraudulent breach of "
      "trust;"),
    R("BIA-173-1-l", "173(1)(l)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt committed an offence under the "
      "Act or any other statute in connection with the bankrupt's property, "
      "the bankruptcy or its proceedings.",
      [],
      "the bankrupt has committed any offence under this Act or any other "
      "statute in connection with the bankrupt’s property, the bankruptcy or "
      "the proceedings thereunder;"),
    R("BIA-173-1-m", "173(1)(m)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt failed to comply with a "
      "requirement to pay imposed under section 68. " + S68,
      [],
      "the bankrupt has failed to comply with a requirement to pay imposed "
      "under section 68;"),
    R("BIA-173-1-n", "173(1)(n)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt, having been able to make a "
      "viable proposal, chose bankruptcy instead as the means of resolving "
      "the debt.",
      ["The bankrupt could have made a viable proposal"],
      "the bankrupt, if the bankrupt could have made a viable proposal, "
      "chose bankruptcy rather than a proposal to creditors as the means to "
      "resolve the indebtedness; and"),
    R("BIA-173-1-o", "173(1)(o)", "173", "definition", "the Act",
      "A fact under section 172: the bankrupt failed to perform duties under "
      "the Act or to comply with a court order.",
      [],
      "the bankrupt has failed to perform the duties imposed on the bankrupt "
      "under this Act or to comply with any order of the court."),
    R("BIA-173-2", "173(2)", "173", "exemption",
      "a bankrupt whose principal occupation was farming",
      "Paragraphs 173(1)(b) and (c) do not apply to a discharge application "
      "by a bankrupt whose principal occupation and means of livelihood on "
      "the date of the initial bankruptcy event was farming or tillage of "
      "the soil." + DIBE,
      ["Principal occupation and means of livelihood on the date of the "
       "initial bankruptcy event was farming or the tillage of the soil"],
      "Paragraphs (1)(b) and (c) do not apply in the case of an application "
      "for discharge by a bankrupt whose principal occupation and means of "
      "livelihood on the date of the initial bankruptcy event was farming or "
      "the tillage of the soil.",
      [E("exception", "173(1)(b)", "Paragraphs (1)(b) and (c) do not apply",
         "Farmers are taken out of the two facts on books of account and on "
         "trading while insolvent."),
       E("exception", "173(1)(c)", "Paragraphs (1)(b) and (c) do not apply")]),

    # ---------------- s. 174 ----------------
    R("BIA-174", "174", "174", "definition", "the Act",
      "For section 173, the bankrupt's assets are deemed worth fifty cents "
      "on the dollar of unsecured liabilities when the court is satisfied "
      "that the property has realized, is likely to realize, or with due "
      "care might have realized, that amount.",
      ["For the purposes of section 173",
       "The court is satisfied the property has realized, is likely to "
       "realize or, with due care in realization, might have realized an "
       "amount equal to fifty cents on the dollar on the unsecured "
       "liabilities"],
      "For the purposes of section 173, the assets of a bankrupt shall be "
      "deemed of a value equal to fifty cents on the dollar on the amount of "
      "his unsecured liabilities",
      [E("deeming", "the bankrupt's assets, deemed equal to fifty cents on "
         "the dollar on unsecured liabilities",
         "shall be deemed of a value equal to fifty cents on the dollar on "
         "the amount of his unsecured liabilities",
         "Operates for the purposes of section 173: the fifty-cents test in "
         "paragraphs 173(1)(a) and (i).")],
      amounts=[("assets to unsecured liabilities", 50, 100)]),

    # ---------------- s. 175 ----------------
    R("BIA-175-1", "175(1)", "175", "exemption", "a discharged bankrupt",
      "A statutory disqualification on account of bankruptcy ceases when the "
      "bankrupt obtains a discharge with a certificate that the bankruptcy "
      "was caused by misfortune without misconduct. Which disqualifications "
      "exist is set by other statutes, not encoded.",
      ["The bankrupt obtains from the court a discharge with a certificate "
       "that the bankruptcy was caused by misfortune without any misconduct "
       "on the bankrupt's part"],
      "A statutory disqualification on account of bankruptcy ceases when the "
      "bankrupt obtains from the court his discharge with a certificate to "
      "the effect that the bankruptcy was caused by misfortune without any "
      "misconduct on his part.",
      [E("exception", "a statutory disqualification on account of "
         "bankruptcy (other statutes)",
         "A statutory disqualification on account of bankruptcy ceases",
         "The disqualifications are imposed by other statutes, outside the "
         "block.")]),
    R("BIA-175-2", "175(2)", "175", "power", "the court",
      "The court may, if it thinks fit, grant the certificate mentioned in "
      "subsection 175(1).",
      ["If the court thinks fit"],
      "The court may, if it thinks fit, grant a certificate mentioned in "
      "subsection (1),"),
    R("BIA-175-2-A", "175(2)", "175", "permission", "a bankrupt",
      "A refusal to grant the certificate is subject to appeal.",
      ["The court has refused to grant the certificate"],
      "a refusal to grant such a certificate is subject to appeal."),

    # ---------------- s. 176 ----------------
    R("BIA-176-1-a", "176(1)(a)", "176", "duty", "a conditionally discharged "
      "bankrupt",
      "Where a discharge order is granted on terms or conditions or on the "
      "bankrupt consenting to judgment, the bankrupt must, until they are "
      "satisfied, give the trustee the information the trustee requires "
      "about earnings, after-acquired property and income.",
      ["The order was granted on terms or conditions or on the bankrupt "
       "consenting to judgment",
       "Until the terms, conditions or judgment is satisfied"],
      "give the trustee such information as he may require with respect to "
      "his earnings and after-acquired property and income, and"),
    R("BIA-176-1-b", "176(1)(b)", "176", "duty", "a conditionally discharged "
      "bankrupt",
      "The bankrupt must, at least once a year until the terms are "
      "satisfied, file in court and with the trustee a statement verified "
      "under oath of property and income acquired after the discharge "
      "order.",
      ["The order was granted on terms or conditions or on the bankrupt "
       "consenting to judgment",
       "Until the terms, conditions or judgment is satisfied",
       "Not less than once a year",
       "Verified under oath"],
      "not less than once a year, file in the court and with the trustee a "
      "statement verified under oath showing the particulars of any property "
      "or income he may have acquired subsequent to the order for his "
      "discharge,",
      amounts=[("filing interval (years)", 1, 1)]),
    R("BIA-176-1-b-X", "176(1)(b)", "176", "power",
      "the trustee or any creditor",
      "The trustee or any creditor may require the bankrupt to attend for "
      "examination under oath on the statement or on the bankrupt's "
      "earnings, income, after-acquired property or dealings.",
      ["The bankrupt is subject to a conditional order of discharge"],
      "the trustee or any creditor may require the bankrupt to attend for "
      "examination under oath with respect to the facts contained in the "
      "statement or with respect to his earnings, income, after-acquired "
      "property or dealings."),
    R("BIA-176-2", "176(2)", "176", "power", "the court",
      "If the bankrupt fails to give information, file a statement, attend "
      "for examination, or answer fully and accurately as required, the "
      "court may, on the application of the trustee or a creditor, revoke "
      "the order of discharge.",
      ["The bankrupt fails to give information or file a statement under "
       "subsection 176(1), to attend for examination, or to answer all "
       "questions fully and accurately",
       "On the application of the trustee or of any creditor"],
      "the court may on the application of the trustee or of any creditor "
      "revoke the order of discharge."),
    R("BIA-176-3", "176(3)", "176", "duty", "a conditionally discharged "
      "bankrupt",
      "Where a conditional discharge provides for a further dividend or sum "
      "of money, all payments on it must be made to the trustee for "
      "distribution to the creditors.",
      ["A conditional order of discharge provides for payment of a further "
       "dividend or sum of money by the bankrupt"],
      "all payments on account thereof shall be made to the trustee for "
      "distribution to the creditors."),

    # ---------------- s. 178 ----------------
    R("BIA-178-1", "178(1)", "178", "prohibition", "the Act",
      "An order of discharge does not release the bankrupt from the debts "
      "and liabilities listed in paragraphs 178(1)(a) to (h).",
      [],
      "An order of discharge does not release the bankrupt from"),
    R("BIA-178-1-a", "178(1)(a)", "178", "definition", "the Act",
      "Not released: a fine, penalty, restitution order or similar order "
      "imposed by a court for an offence, or a debt arising out of a "
      "recognizance or bail.",
      ["Imposed by a court in respect of an offence"],
      "any fine, penalty, restitution order or other order similar in nature "
      "to a fine, penalty or restitution order, imposed by a court in "
      "respect of an offence, or any debt arising out of a recognizance or "
      "bail;"),
    R("BIA-178-1-a.1", "178(1)(a.1)", "178", "definition", "the Act",
      "Not released: an award of damages by a court in civil proceedings for "
      "bodily harm intentionally inflicted, sexual assault, or wrongful death "
      "resulting from them.",
      ["Damages awarded by a court in civil proceedings"],
      "any award of damages by a court in civil proceedings in respect of"),
    R("BIA-178-1-b", "178(1)(b)", "178", "definition", "the Act",
      "Not released: a debt or liability for alimony or alimentary pension.",
      [],
      "any debt or liability for alimony or alimentary pension;"),
    R("BIA-178-1-c", "178(1)(c)", "178", "definition", "the Act",
      "Not released: a debt or liability under a judicial decision "
      "establishing affiliation or about support or maintenance, or under an "
      "agreement for maintenance and support of a spouse, former spouse, "
      "former common-law partner or child living apart from the bankrupt.",
      ["For an agreement: the spouse, former spouse, former common-law "
       "partner or child is living apart from the bankrupt"],
      "any debt or liability arising under a judicial decision establishing "
      "affiliation or respecting support or maintenance, or under an "
      "agreement for maintenance and support of a spouse, former spouse, "
      "former common-law partner or child living apart from the bankrupt;"),
    R("BIA-178-1-d", "178(1)(d)", "178", "definition", "the Act",
      "Not released: a debt or liability arising out of fraud, embezzlement, "
      "misappropriation or defalcation while acting in a fiduciary capacity "
      "or, in Quebec, as a trustee or administrator of the property of "
      "others.",
      ["While acting in a fiduciary capacity or, in Quebec, as a trustee or "
       "administrator of the property of others"],
      "any debt or liability arising out of fraud, embezzlement, "
      "misappropriation or defalcation while acting in a fiduciary capacity "
      "or, in the Province of Quebec, as a trustee or administrator of the "
      "property of others;"),
    R("BIA-178-1-e", "178(1)(e)", "178", "definition", "the Act",
      "Not released: a debt or liability resulting from obtaining property "
      "or services by false pretences or fraudulent misrepresentation, other "
      "than one arising from an equity claim (s. 2, not encoded).",
      ["Not a debt or liability that arises from an equity claim"],
      "any debt or liability resulting from obtaining property or services "
      "by false pretences or fraudulent misrepresentation, other than a debt "
      "or liability that arises from an equity claim;"),
    R("BIA-178-1-f", "178(1)(f)", "178", "definition", "the Act",
      "Not released: liability for the dividend a creditor would have "
      "received on a provable claim not disclosed to the trustee, unless the "
      "creditor had notice or knowledge of the bankruptcy and failed to take "
      "reasonable action to prove the claim.",
      ["The claim was not disclosed to the trustee",
       "Not where the creditor had notice or knowledge of the bankruptcy and "
       "failed to take reasonable action to prove the claim"],
      "liability for the dividend that a creditor would have been entitled "
      "to receive on any provable claim not disclosed to the trustee, unless "
      "the creditor had notice or knowledge of the bankruptcy and failed to "
      "take reasonable action to prove his claim;"),
    R("BIA-178-1-g", "178(1)(g)", "178", "definition", "the Act",
      "Not released: a debt or obligation for a student loan under the "
      "Canada Student Loans Act, the Canada Student Financial Assistance Act "
      "or a provincial student loan enactment, where the date of bankruptcy "
      "was before the bankrupt ceased to be a full- or part-time student, or "
      "within seven years after. The student loan statutes, including when a "
      "person ceases to be a student under them, are not encoded.",
      ["The date of bankruptcy occurred before the bankrupt ceased to be a "
       "full- or part-time student under the applicable Act or enactment, or "
       "within seven years after that date"],
      "any debt or obligation in respect of a loan made under the Canada "
      "Student Loans Act , the Canada Student Financial Assistance Act or any "
      "enactment of a province that provides for loans or guarantees of "
      "loans to students",
      amounts=[("period after ceasing to be a student (years)", 7, 1)],
      defLinks=[DOB]),
    R("BIA-178-1-g.1", "178(1)(g.1)", "178", "definition", "the Act",
      "Not released: a debt or obligation for a loan under the Apprentice "
      "Loans Act, where the date of bankruptcy was before the bankrupt "
      "ceased to be an eligible apprentice, or within seven years after. The "
      "Apprentice Loans Act, including its meaning of eligible apprentice, is "
      "not encoded.",
      ["The date of bankruptcy occurred before the bankrupt ceased to be an "
       "eligible apprentice under that Act, or within seven years after that "
       "date"],
      "any debt or obligation in respect of a loan made under the Apprentice "
      "Loans Act where the date of bankruptcy of the bankrupt occurred",
      amounts=[("period after ceasing to be an eligible apprentice (years)",
                7, 1)],
      defLinks=[DOB]),
    R("BIA-178-1-h", "178(1)(h)", "178", "definition", "the Act",
      "Not released: a debt for interest owed on an amount referred to in "
      "paragraphs 178(1)(a) to (g.1).",
      [],
      "any debt for interest owed in relation to an amount referred to in "
      "any of paragraphs (a) to (g.1)."),
    R("BIA-178-1.1", "178(1.1)", "178", "power", "the court",
      "More than five years after a bankrupt with a student or apprentice "
      "loan debt ceases to be a student or eligible apprentice, the court "
      "may, on application, order that subsection 178(1) does not apply to "
      "the debt, if satisfied that the bankrupt has acted in good faith in "
      "connection with the debt and has and will continue to experience "
      "financial difficulty to the extent of being unable to pay it. The "
      "student and apprentice loan statutes are not encoded.",
      ["At any time after five years after the bankrupt ceases to be a full- "
       "or part-time student or an eligible apprentice",
       "On application",
       "(a) the bankrupt has acted in good faith in connection with the "
       "bankrupt's liabilities under the debt; and",
       "(b) the bankrupt has and will continue to experience financial "
       "difficulty to such an extent that the bankrupt will be unable to pay "
       "the debt"],
      "the court may, on application, order that subsection (1) does not "
      "apply to the debt if the court is satisfied that",
      [E("exception", "178(1)(g)",
         "order that subsection (1) does not apply to the debt",
         "The order lifts the non-release for a student or apprentice loan "
         "debt."),
       E("exception", "178(1)(g.1)",
         "order that subsection (1) does not apply to the debt")],
      amounts=[("period after ceasing to be a student or apprentice (years)",
                5, 1)]),
    R("BIA-178-2", "178(2)", "178", "exemption", "a discharged bankrupt",
      "Subject to subsection 178(1), an order of discharge releases the "
      "bankrupt from all claims provable in bankruptcy (s. 2, not encoded).",
      [],
      "Subject to subsection (1), an order of discharge releases the "
      "bankrupt from all claims provable in bankruptcy.",
      [E("subjectTo", "178(1)", "Subject to subsection (1)",
         "The release yields to every class listed in subsection 178(1).")]),
]


KINDS = {"duty", "prohibition", "permission", "power", "definition",
         "penalty", "exemption", "applicationGate", "saving"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty",
          "exception", "deeming"}
VARS = set()

# Edge-existence combination theorems (rule id, target, kind).
COMBOS = [
    ("BIA-168.1-1", "172.1(1)", "exception"),
    ("BIA-168.1-1", "168.1(2)", "subjectTo"),
    ("BIA-168.1-2-C", "168.1(1)", "exception"),
    ("BIA-172-1", "172.1(1)", "exception"),
    ("BIA-172.1-3", "172.1(4)", "subjectTo"),
    ("BIA-173-2", "173(1)(b)", "exception"),
    ("BIA-173-2", "173(1)(c)", "exception"),
    ("BIA-171-4", "171(3)", "notwithstanding"),
    ("BIA-178-2", "178(1)", "subjectTo"),
    ("BIA-178-1.1", "178(1)(g)", "exception"),
    ("BIA-178-1.1", "178(1)(g.1)", "exception"),
    ("BIA-168.1-6", "178(1)", "exception"),
    ("BIA-168.2-2", "170.1(1)", "exception"),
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


EVALUATOR = ''

# No typed formula in this block: no evaluated fact patterns.
GOLDEN = []

INTERACTIONS = []


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_bia-discharge.py from its "
                 "encoded rule data. Do not edit by hand.")
    lines.append("-- Bankruptcy and Insolvency Act (B-3): rules block "
                 "bia-discharge")
    lines.append("-- (ss. 168.1 to 178, and the s. 2 definition of the date of "
                 "the bankruptcy).")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("namespace CaLaw.Rules.BiaDischarge")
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
    lines.append("end CaLaw.Rules.BiaDischarge")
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
    print(f"{CHAPTER} bia-discharge: {len(rules)} rules, "
          f"{sum(len(r['overrides']) for r in rules)} override edges, "
          f"{sum(len(r['defLinks']) for r in rules)} definition links, "
          f"rendered BiaDischarge.lean")
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words, section, defLink and formula "
          "checks pass")


if __name__ == "__main__":
    main()
