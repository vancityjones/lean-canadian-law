#!/usr/bin/env python3
"""Rules block bia-claims-priorities: Bankruptcy and Insolvency Act
(B-3), Part V, Administration of Estates, ss. 102 to 157 (meetings of
creditors, inspectors, proof of claims, the trustee's examination and
disallowance, the scheme of distribution and its priorities, the
postponed claims, dividends, and the trustee's administration).

Repealed: s. 138 and s. 137(2) carry no rule.

This tool is the checker and the renderer, not the encoder. Same
checks and rendering as tools/rules_bia-discharge.py. It
renders CaLaw/Rules/BiaClaimsPriorities.lean and writes
results/bia-claims-priorities-rules.json.

Statement hash: stmt-1f2803e5. Claim issue: #81.

Run: python3 tools/rules_bia-claims-priorities.py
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
SLICE = os.path.join(ROOT, "CaLaw", "Rules", "BiaClaimsPriorities.lean")
JSON_OUT = os.path.join(ROOT, "results", "bia-claims-priorities-rules.json")

def E(kind, target, words, note=""):
    """An override edge; targetEncoded is computed by main()."""
    return {"kind": kind, "target": target, "targetEncoded": False,
            "words": words, "note": note}


def R(id, provision, section, kind, actor, statement, conditions, quote,
      overrides=(), amounts=(), defLinks=(), formula=None):
    return {"id": id, "provision": provision, "section": section,
            "kind": kind, "actor": actor, "statement": statement,
            "conditions": list(conditions), "overrides": list(overrides),
            "quote": quote, "formula": formula,
            "amounts": [list(a) for a in amounts],
            "defLinks": list(defLinks)}




DIBE = " The date of the initial bankruptcy event (s. 2) is not encoded."
ARM = " Arm's length and related persons (s. 4) are not encoded."
PRESC = " What is prescribed (General Rules) is not encoded."

DATA = []

# ==== DATA CHUNKS (inserted above KINDS) ====

# ---------------- ss. 102 to 104: meetings of creditors ----------------
DATA += [
    R("BIA-102-1", "102(1)", "102", "duty", "the trustee",
      "Subject to 102(1.1), the trustee must inquire into the names and "
      "addresses of the bankrupt's creditors and, within five days after "
      "appointment, send the bankrupt, every known creditor and the "
      "Superintendent notice of the bankruptcy and of the first meeting of "
      "creditors, to be held within 21 days after the appointment at the "
      "office of the official receiver in the bankrupt's locality (or "
      "another place the official receiver authorizes)." + PRESC,
      ["Within five days after the trustee's appointment",
       "The first meeting is held within the 21-day period following the "
       "appointment"],
      "it is the duty of the trustee to inquire as to the names and "
      "addresses of the creditors of a bankrupt",
      [E("subjectTo", "102(1.1)", "Subject to subsection (1.1)",
         "The official receiver may extend the 21-day period.")],
      amounts=[("days to send notice", 5, 1),
               ("days to hold the first meeting", 21, 1)]),
    R("BIA-102-1-OR", "102(1)", "102", "power", "the official receiver",
      "The official receiver may, when it deems it expedient, authorize "
      "the first meeting to be held at the office of another official "
      "receiver or at another place it fixes.",
      ["The official receiver deems it expedient"],
      "the official receiver may, when the official receiver deems it "
      "expedient, authorize the meeting to be held at the office of any "
      "other official receiver"),
    R("BIA-102-1.1", "102(1.1)", "102", "power", "the official receiver",
      "The official receiver in the bankrupt's locality may extend the "
      "period for the first meeting by ten days, or by up to thirty days "
      "if special circumstances exist, if satisfied the extension will not "
      "be detrimental to the creditors and is in the general interests of "
      "the administration of the estate.",
      ["Satisfied the extension is not detrimental to the creditors",
       "Satisfied it is in the general interests of the administration",
       "Up to thirty days only where special circumstances exist"],
      "may extend the period during which the first meeting of creditors "
      "must be held",
      amounts=[("days, ordinary extension", 10, 1),
               ("days, extension in special circumstances", 30, 1)]),
    R("BIA-102-2", "102(2)", "102", "duty", "the trustee",
      "With the 102(1) notice the trustee must include a list of creditors "
      "with claims of $25 or more and their amounts, with a proof of claim "
      "and a proxy in the prescribed form; no name may be inserted in the "
      "proxy before it is sent." + PRESC,
      ["The list covers creditors with claims of $25 or more"],
      "a list of the creditors with claims amounting to twenty-five "
      "dollars or more and the amounts of their claims",
      amounts=[("claim threshold for the list, dollars", 25, 1)]),
    R("BIA-102-3", "102(3)", "102", "duty", "the trustee",
      "In the bankruptcy of an individual, the trustee must set out in the "
      "notice information on the bankrupt's financial situation and any "
      "obligation to make s. 68 payments to the estate. Section 68 is "
      "encoded by block bia-surplus-income." + PRESC,
      ["The bankrupt is an individual"],
      "information concerning the financial situation of the bankrupt and "
      "the obligation of the bankrupt, if any, to make payments required "
      "under section 68 to the estate of the bankrupt"),
    R("BIA-102-4", "102(4)", "102", "duty", "the trustee",
      "The trustee must publish a notice in a local newspaper as soon as "
      "possible after the bankruptcy and at least five days before the "
      "first meeting." + PRESC,
      ["Published not later than five days before the first meeting"],
      "be published in a local newspaper by the trustee",
      amounts=[("days before the first meeting, at least", 5, 1)]),
    R("BIA-102-5", "102(5)", "102", "definition", "the Act",
      "The purpose of the first meeting is to consider the bankrupt's "
      "affairs, affirm the trustee's appointment or substitute another, "
      "appoint inspectors and give the trustee directions on the "
      "administration of the estate.",
      [],
      "The purpose of the first meeting of creditors shall be to consider "
      "the affairs of the bankrupt"),
    R("BIA-103-1", "103(1)", "103", "duty", "the trustee",
      "The trustee may call a meeting of creditors at any time, and must "
      "when directed by the court, or when requested in writing by a "
      "majority of the inspectors or by 25 per cent in number of the "
      "creditors holding 25 per cent in value of the proved claims.",
      ["Directed by the court, or",
       "Requested in writing by a majority of the inspectors, or",
       "Requested in writing by 25% in number of the creditors holding 25% "
       "in value of the proved claims"],
      "The trustee may at any time call a meeting of creditors and he "
      "shall do so when directed by the court",
      amounts=[("per cent of creditors in number", 25, 1),
               ("per cent of proved claims in value", 25, 1)]),
    R("BIA-103-2", "103(2)", "103", "power", "a majority of the inspectors",
      "A majority of the inspectors may convene a meeting of creditors "
      "when no trustee is available to call one, or the trustee neglected "
      "or failed to do so when the inspectors directed it.",
      ["No trustee is available to call a meeting, or the trustee "
       "neglected or failed to call one when directed by the inspectors"],
      "A meeting of the creditors may be convened by a majority of the "
      "inspectors at any time"),
    R("BIA-104-1", "104(1)", "104", "duty", "the person calling the meeting (the trustee, or the inspectors under 103(2))",
      "Meetings other than the first are called by sending each creditor, "
      "at the address in its proof of claim, notice of the time and place "
      "with an agenda and a reasonable explanation of each item, at least "
      "five days before the meeting. The provision is in the passive; the "
      "person calling the meeting carries the duty.",
      ["The meeting is not the first meeting",
       "Sent not less than five days before the meeting"],
      "Meetings of creditors other than the first shall be called by "
      "sending a notice of the time and place of the meeting together with "
      "an agenda",
      amounts=[("days before the meeting, at least", 5, 1)]),
    R("BIA-104-2", "104(2)", "104", "exemption", "the trustee",
      "After the first meeting, notice of a meeting or proceeding need be "
      "given only to creditors who have proved their claims.",
      ["After the first meeting of creditors",
       "The creditor has not proved its claim"],
      "notice of any meeting or of any proceeding need not be given to any "
      "creditors other than those who have proved their claims",
      [E("exception", "104(1)", "need not be given to any creditors other "
         "than those who have proved their claims",
         "Narrows who must receive the 104(1) notice.")]),
]

# ---------------- ss. 105 to 115.1: conduct of meetings and voting ----------------
DATA += [
    R("BIA-105-1", "105(1)", "105", "power", "the official receiver or its nominee",
      "The official receiver or its nominee chairs the first meeting and "
      "decides questions and disputes arising at it; any creditor may "
      "appeal a decision to the court.",
      ["At the first meeting of creditors"],
      "shall be the chair at the first meeting of creditors and shall "
      "decide any questions or disputes arising at the meeting"),
    R("BIA-105-2", "105(2)", "105", "definition", "the Act",
      "At meetings other than the first, the trustee is the chair unless "
      "the meeting appoints another person by resolution.",
      ["The meeting is not the first meeting",
       "No other person is appointed by resolution"],
      "the trustee shall be the chair unless by resolution at the meeting "
      "some other person is appointed"),
    R("BIA-105-3", "105(3)", "105", "power", "the chair",
      "The chair of a meeting of creditors has a second or casting vote in "
      "case of a tie.",
      ["The vote is tied"],
      "shall, in the case of a tie, have a second or casting vote"),
    R("BIA-105-4", "105(4)", "105", "duty", "the chair",
      "The chair must, within a reasonable time after each meeting, have "
      "minutes prepared, signed by the chair or the chair of the next "
      "meeting and kept with the s. 26 records of the estate. Section 26 is "
      "outside the block.",
      ["Within a reasonable time after the meeting"],
      "cause minutes of the proceedings at the meeting to be prepared"),
    R("BIA-105-5", "105(5)", "105", "saving", "the Act",
      "Proceedings and resolutions at a meeting of creditors are valid even "
      "though some creditors did not receive notice, unless the court "
      "orders otherwise.",
      ["Some creditors had not received notice",
       "The court has not ordered otherwise"],
      "are valid, notwithstanding that some creditors had not received "
      "notice",
      [E("notwithstanding", "104(1)", "notwithstanding that some creditors "
         "had not received notice", "A saving: the meeting stands despite "
         "a failure of the notice duty."),
       E("notwithstanding", "102(1)", "notwithstanding that some creditors "
         "had not received notice", "Also the first meeting's notice.")]),
    R("BIA-106-1", "106(1)", "106", "definition", "the Act",
      "One creditor entitled to vote, or its representative, is a quorum "
      "for a meeting of creditors.",
      [],
      "One creditor entitled to vote, or the representative of such a "
      "creditor, constitutes a quorum for a meeting of creditors.",
      amounts=[("creditors for a quorum", 1, 1)]),
    R("BIA-106-2-a", "106(2)(a)", "106", "definition", "the Act",
      "If there is no quorum at the first meeting, the trustee's "
      "appointment is deemed confirmed.",
      ["No quorum at the first meeting of creditors"],
      "the appointment of the trustee shall be deemed to be confirmed",
      [E("deeming", "the trustee's appointment, as confirmed",
         "the appointment of the trustee shall be deemed to be confirmed",
         "")]),
    R("BIA-106-2-b", "106(2)(b)", "106", "duty", "the chair",
      "If there is no quorum at the first meeting, the chair must adjourn "
      "it, to a time and place the chair fixes or without fixing one.",
      ["No quorum at the first meeting of creditors"],
      "the chair shall adjourn the meeting"),
    R("BIA-106-2.1", "106(2.1)", "106", "duty", "the chair",
      "If there is no quorum at a meeting other than the first, the chair "
      "must adjourn it to a time and place the chair fixes.",
      ["No quorum", "The meeting is not the first meeting"],
      "the chair shall adjourn the meeting to such time and place as the "
      "chair fixes"),
    R("BIA-106-3", "106(3)", "106", "power", "the chair",
      "The chair may, with the meeting's consent, adjourn it from time to "
      "time.",
      ["The meeting consents"],
      "may with the consent of the meeting adjourn the meeting from time "
      "to time"),
    R("BIA-107", "107", "107", "power", "the court",
      "Every class of creditors may express its views separately; in a "
      "dispute, and subject to the Act, the effect given to them is in the "
      "court's discretion.",
      ["There is a dispute"],
      "be in the discretion of the court",
      [E("subjectTo", "the Act", "subject to this Act",
         "The court's discretion yields to the rest of the Act.")]),
    R("BIA-108-1", "108(1)", "108", "power", "the chair",
      "The chair may admit or reject a proof of claim for voting, subject "
      "to appeal to the court.",
      ["For the purpose of voting only"],
      "has power to admit or reject a proof of claim for the purpose of "
      "voting"),
    R("BIA-108-2", "108(2)", "108", "power", "the chair",
      "Despite anything in the Act, the chair may, for voting, accept a "
      "letter or printed matter sent by telecommunication as proof of a "
      "creditor's claim.",
      ["For the purpose of voting only"],
      "accept any letter or printed matter transmitted by any form or mode "
      "of telecommunication as proof of the claim of a creditor",
      [E("notwithstanding", "124(2)", "Notwithstanding anything in this Act",
         "Overrides the prescribed form of proof in 124(2) for voting; "
         "the words reach the whole Act.")]),
    R("BIA-108-3", "108(3)", "108", "duty", "the chair",
      "When in doubt whether to admit a proof, the chair must mark it "
      "objected to and let the creditor vote, the vote to be declared "
      "invalid if the objection is sustained.",
      ["The chair is in doubt whether the proof should be admitted"],
      "he shall mark the proof as objected to and allow the creditor to "
      "vote"),
    R("BIA-109-1", "109(1)", "109", "prohibition", "a person",
      "A person may not vote as a creditor unless it has duly proved a "
      "claim provable in bankruptcy and filed the proof with the trustee "
      "before the time set for the meeting.",
      ["The person has not duly proved a claim provable in bankruptcy, or",
       "The proof was not filed with the trustee before the time set for "
       "the meeting"],
      "A person is not entitled to vote as a creditor at any meeting of "
      "creditors unless the person has duly proved a claim provable in "
      "bankruptcy",
      defLinks=["BIA-121-1"]),
    R("BIA-109-2", "109(2)", "109", "permission", "a creditor",
      "A creditor may vote in person or by proxy.",
      [],
      "A creditor may vote either in person or by proxy."),
    R("BIA-109-3", "109(3)", "109", "saving", "the Act",
      "A proxy is not invalid merely because it is a letter or printed "
      "matter sent by telecommunication.",
      ["The proxy is a letter or printed matter sent by telecommunication"],
      "A proxy is not invalid merely because it is in the form of a letter "
      "or printed matter"),
    R("BIA-109-4", "109(4)", "109", "prohibition", "a debtor",
      "A debtor may not be appointed proxyholder at a meeting of its own "
      "creditors.",
      [],
      "A debtor may not be appointed a proxyholder to vote at any meeting "
      "of the debtor’s creditors."),
    R("BIA-109-5", "109(5)", "109", "permission", "a corporation",
      "A corporation may vote by an authorized proxyholder.",
      [],
      "A corporation may vote by an authorized proxyholder at meetings of "
      "creditors."),
    R("BIA-109-6", "109(6)", "109", "duty", "the chair",
      "If the chair thinks the outcome of a vote was decided by a creditor "
      "not at arm's length with the debtor at any time from one year "
      "before the date of the initial bankruptcy event to the date of the "
      "bankruptcy, the chair must redetermine the outcome without that "
      "vote; the redetermined outcome stands unless the court, on "
      "application within 10 days, includes the vote and determines "
      "another outcome." + ARM + DIBE,
      ["The chair is of the opinion the outcome was determined by the vote "
       "of a creditor not at arm's length with the debtor",
       "Not at arm's length at any time from one year before the date of "
       "the initial bankruptcy event to the date of the bankruptcy",
       "No court order on an application made within 10 days"],
      "the chair shall redetermine the outcome by excluding the creditor’s "
      "vote",
      amounts=[("years before the initial bankruptcy event", 1, 1),
               ("days to apply to the court", 10, 1)]),
    R("BIA-109-6-C", "109(6)", "109", "power", "the court",
      "On an application made within 10 days after the chair redetermined "
      "the outcome under 109(6), the court may, if it considers it "
      "appropriate, include the creditor's vote and determine another "
      "outcome.",
      ["Application made within 10 days after the redetermination",
       "The court considers it appropriate"],
      "considers it appropriate to include the creditor’s vote and "
      "determines another outcome",
      amounts=[("days to apply to the court", 10, 1)]),
    R("BIA-110-1", "110(1)", "110", "prohibition", "a person",
      "No one may vote on a claim acquired after the date of the "
      "bankruptcy unless the entire claim is acquired.",
      ["The claim was acquired after the date of the bankruptcy",
       "Only part of the claim was acquired"],
      "No person is entitled to vote on a claim acquired after the date of "
      "bankruptcy in respect of a debtor unless the entire claim is "
      "acquired."),
    R("BIA-110-2", "110(2)", "110", "exemption", "a person",
      "110(1) does not apply to persons acquiring notes, bills or other "
      "securities on which they are liable.",
      ["The person acquired notes, bills or other securities on which it "
       "is liable"],
      "Subsection (1) does not apply to persons acquiring notes, bills or "
      "other securities on which they are liable.",
      [E("exception", "110(1)", "Subsection (1) does not apply")]),
    R("BIA-111", "111", "111", "prohibition", "a creditor",
      "A creditor may not vote on a claim on or secured by a current bill "
      "of exchange or promissory note it holds unless it treats the "
      "liability of each prior party who is not bankrupt as security, "
      "values it and deducts it from its claim for voting (not for "
      "dividend).",
      ["The claim is on or secured by a current bill of exchange or "
       "promissory note held by the creditor",
       "The creditor is not willing to treat prior parties' liability as "
       "security, value it and deduct it for voting"],
      "A creditor shall not vote in respect of any claim on or secured by "
      "a current bill of exchange or promissory note held by him"),
    R("BIA-112", "112", "112", "duty", "a secured creditor",
      "For voting, a secured creditor who does not surrender its security "
      "must state in its proof the particulars, date and assessed value of "
      "the security, and votes only on the balance due after deducting "
      "that value.",
      ["The secured creditor has not surrendered its security"],
      "he is entitled to vote only in respect of the balance, if any, due "
      "to him, after deducting the value of his security",
      formula={"excess": [{"var": "securedClaim"},
                          {"var": "assessedValue"}]}),
    R("BIA-113-1", "113(1)", "113", "permission", "the trustee",
      "A trustee who is proxyholder for a creditor may vote as a creditor.",
      ["The trustee is a proxyholder for a creditor"],
      "the trustee may vote as a creditor at any meeting of creditors"),
    R("BIA-113-2", "113(2)", "113", "prohibition", "the trustee",
      "The vote of the trustee, or of its partner, clerk or legal counsel "
      "or the counsel's clerk, as proxyholder, is not counted on a "
      "resolution affecting the trustee's remuneration or conduct.",
      ["The resolution affects the remuneration or conduct of the "
       "trustee"],
      "shall not be counted in respect of any resolution affecting the "
      "remuneration or conduct of the trustee",
      [E("exception", "113(1)", "shall not be counted in respect of any "
         "resolution affecting the remuneration or conduct of the trustee")]),
    R("BIA-113-3", "113(3)", "113", "prohibition", "relatives, officers, directors and employees of the bankrupt",
      "The bankrupt's listed relatives and spouse or common-law partner, "
      "and, for a corporate bankrupt, its officers, directors and "
      "employees and any wholly owned subsidiary and its officers, "
      "directors and employees, may not vote on the appointment of a "
      "trustee, nor on the appointment of inspectors except with the "
      "court's permission and on its conditions.",
      ["The voter is a person listed in 113(3)(a), (b) or (c)",
       "For inspectors only: no court permission"],
      "persons are not entitled to vote on the appointment of a trustee"),
    R("BIA-114-1", "114(1)", "114", "definition", "the Act",
      "A minute of a meeting signed at that or the next meeting by a "
      "person describing itself as or appearing to be its chair is "
      "admitted in evidence without further proof.",
      [],
      "shall be admitted in evidence without further proof"),
    R("BIA-114-2", "114(2)", "114", "definition", "the Act",
      "Until the contrary is proved, a meeting whose minute the chair "
      "signed is deemed duly convened and held, and its resolutions and "
      "proceedings duly passed or had.",
      ["A minute was signed by the chair", "The contrary is not proved"],
      "shall be deemed to have been duly convened and held",
      [E("deeming", "the meeting, as duly convened and held",
         "shall be deemed to have been duly convened and held", ""),
       E("deeming", "its resolutions and proceedings, as duly passed or had",
         "to have been duly passed or had", "")]),
    R("BIA-115", "115", "115", "definition", "the Act",
      "Subject to the Act, questions at meetings of creditors are decided "
      "by a majority of votes, counting one vote for each dollar of each "
      "claim that is not disallowed.",
      [],
      "the votes of a creditor shall be calculated by counting one vote "
      "for each dollar of every claim of the creditor that is not "
      "disallowed",
      [E("subjectTo", "the Act", "Subject to this Act",
         "Yields to the voting limits in ss. 109 to 113.")],
      amounts=[("votes per dollar of claim", 1, 1)]),
    R("BIA-115.1", "115.1", "115.1", "power", "the court",
      "On an application to revoke or vary a decision that affects or "
      "could affect a vote's outcome, the court may make any appropriate "
      "order, including suspending the vote's effect pending the "
      "application or redetermining the outcome.",
      ["An application to revoke or vary a decision that affects or could "
       "affect the outcome of a vote"],
      "the court may make any order that it considers appropriate"),
]


# ---------------- ss. 116 to 120: inspectors ----------------
DATA += [
    R("BIA-116-1", "116(1)", "116", "duty", "the creditors",
      "At the first or a later meeting, the creditors must by resolution "
      "appoint up to five inspectors of the estate or agree not to appoint "
      "any.",
      ["At the first or a subsequent meeting of creditors"],
      "the creditors shall, by resolution, appoint up to five inspectors "
      "of the estate of the bankrupt or agree not to appoint any "
      "inspectors",
      amounts=[("inspectors, at most", 5, 1)]),
    R("BIA-116-2", "116(2)", "116", "prohibition", "a person",
      "A party to a contested action or proceeding by or against the "
      "estate may not be appointed or act as inspector.",
      ["The person is a party to a contested action or proceeding by or "
       "against the estate"],
      "No person is eligible to be appointed or to act as an inspector who "
      "is a party to any contested action or proceedings by or against the "
      "estate of the bankrupt."),
    R("BIA-116-3", "116(3)", "116", "definition", "the Act",
      "The inspectors' powers may be exercised by a majority of them.",
      [],
      "The powers of the inspectors may be exercised by a majority of "
      "them."),
    R("BIA-116-4", "116(4)", "116", "power", "the creditors or inspectors",
      "The creditors or the inspectors may at any meeting fill a vacancy "
      "on the board of inspectors.",
      ["There is a vacancy on the board of inspectors"],
      "may fill any vacancy on the board of inspectors"),
    R("BIA-116-5", "116(5)", "116", "power", "the creditors or the court",
      "The creditors at any meeting, or the court on application of the "
      "trustee or a creditor, may revoke an inspector's appointment and "
      "appoint another.",
      ["For the court: on the application of the trustee or a creditor"],
      "revoke the appointment of any inspector and appoint another in his "
      "stead"),
    R("BIA-117-1", "117(1)", "117", "duty", "the trustee",
      "The trustee may call a meeting of inspectors when it deems it "
      "advisable, and must when a majority of the inspectors requests it "
      "in writing.",
      ["Requested in writing by a majority of the inspectors (for the "
       "duty)"],
      "he shall do so when requested in writing by a majority of the "
      "inspectors"),
    R("BIA-117-1.1", "117(1.1)", "117", "permission", "an inspector",
      "With all other inspectors' consent, an inspector may take part in "
      "a meeting of inspectors by telephone or other means that let all "
      "participants communicate, and is deemed present.",
      ["All the other inspectors consent",
       "The means let all participants communicate with each other"],
      "is deemed for the purpose of this Act to be present at that "
      "meeting",
      [E("deeming", "the inspector, as present at the meeting",
         "is deemed for the purpose of this Act to be present at that "
         "meeting", "")]),
    R("BIA-117-2", "117(2)", "117", "duty", "the trustee",
      "On an equal division at a meeting of inspectors, an absent "
      "inspector's opinion must be sought; a difference that remains is "
      "resolved by the trustee, unless it concerns the trustee's personal "
      "conduct or interest, in which case the creditors or the court "
      "resolve it.",
      ["Equal division of opinion at a meeting of inspectors",
       "Not resolved by seeking an absent inspector's opinion",
       "The difference does not concern the trustee's personal conduct or "
       "interest (otherwise the creditors or the court resolve it)"],
      "it shall be resolved by the trustee, unless it concerns his "
      "personal conduct or interest"),
    R("BIA-118", "118", "118", "duty", "the trustee",
      "If the inspectors fail to exercise their powers, the trustee must "
      "call a meeting of creditors to substitute other inspectors and to "
      "take any necessary action or directions.",
      ["The inspectors fail to exercise the powers conferred on them"],
      "the trustee shall call a meeting of the creditors for the purpose "
      "of substituting other inspectors"),
    R("BIA-119-1", "119(1)", "119", "duty", "the trustee",
      "Subject to the Act, the trustee must have regard, in administering "
      "and distributing the property, to directions given by resolution of "
      "the creditors at a general meeting or by the inspectors; the "
      "creditors' directions are deemed to override the inspectors' in a "
      "conflict.",
      ["Directions given by resolution of the creditors at a general "
       "meeting or by the inspectors"],
      "shall in case of conflict be deemed to override any directions "
      "given by the inspectors",
      [E("subjectTo", "the Act", "Subject to this Act",
         "The directions yield to the Act."),
       E("deeming", "the creditors' directions, as overriding the "
         "inspectors'", "shall in case of conflict be deemed to override "
         "any directions given by the inspectors", "")]),
    R("BIA-119-2", "119(2)", "119", "power", "the court",
      "On the instance of the trustee or any interested person, the court "
      "may review the inspectors' decisions and actions, revoke or vary "
      "them, give directions, permission or authority in their place, or "
      "refer a matter back to them.",
      ["At the instance of the trustee or any interested person"],
      "the court may revoke or vary any act or decision of the inspectors"),
    R("BIA-120-1", "120(1)", "120", "prohibition", "an inspector",
      "An inspector may not, directly or indirectly, buy or acquire "
      "property of the estate for itself or another, except with the "
      "court's prior approval.",
      ["No prior approval of the court"],
      "No inspector is, directly or indirectly, capable of purchasing or "
      "acquiring for himself or for another any of the property of the "
      "estate"),
    R("BIA-120-2", "120(2)", "120", "saving", "the Act",
      "No defect or irregularity in an inspector's appointment vitiates "
      "an act the inspector did in good faith.",
      ["The act was done in good faith"],
      "No defect or irregularity in the appointment of an inspector "
      "vitiates any act done by him in good faith."),
    R("BIA-120-3", "120(3)", "120", "duty", "the inspectors",
      "The inspectors must from time to time verify the estate's bank "
      "balance, examine the trustee's accounts, inquire into the adequacy "
      "of the trustee's security and, subject to 120(4), approve the "
      "trustee's final statement of receipts and disbursements, dividend "
      "sheet and disposition of unrealized property.",
      [],
      "the inspectors shall from time to time verify the bank balance of "
      "the estate",
      [E("subjectTo", "120(4)", "subject to subsection (4)",
         "Approval of the final statement waits on the 120(4) checks.")]),
    R("BIA-120-4", "120(4)", "120", "duty", "the inspectors",
      "Before approving the trustee's final statement, the inspectors "
      "must be satisfied that all property is accounted for and the "
      "administration completed as far as reasonably possible, and decide "
      "whether disbursements and expenses are proper and authorized and "
      "fees and remuneration just and reasonable.",
      ["Before approving the final statement of receipts and "
       "disbursements"],
      "the inspectors shall satisfy themselves that all the property has "
      "been accounted for"),
    R("BIA-120-5", "120(5)", "120", "permission", "an inspector",
      "Each inspector may be repaid actual and necessary travel expenses "
      "for its duties and paid the prescribed fee per meeting." + PRESC,
      [],
      "may be repaid actual and necessary travel expenses incurred in "
      "relation to the performance of the inspector’s duties"),
    R("BIA-120-6", "120(6)", "120", "permission", "an inspector",
      "An inspector authorized by the creditors or the other inspectors to "
      "perform special services may be allowed a special fee, subject to "
      "the court's approval, which may vary it.",
      ["Duly authorized by the creditors or the other inspectors",
       "The court approves the fee"],
      "may be allowed a special fee for those services, subject to "
      "approval of the court"),
]

# ---------------- ss. 121 to 126: claims provable and proof ----------------
DATA += [
    R("BIA-121-1", "121(1)", "121", "definition", "the Act",
      "Claims provable: all debts and liabilities, present or future, to "
      "which the bankrupt is subject on the day of the bankruptcy, or may "
      "become subject before discharge because of an obligation incurred "
      "before that day, are deemed claims provable.",
      ["The debt or liability exists on the day of the bankruptcy, or",
       "It arises before discharge from an obligation incurred before the "
       "day of the bankruptcy"],
      "shall be deemed to be claims provable in proceedings under this "
      "Act",
      [E("deeming", "claims provable in bankruptcy (s. 2)",
         "shall be deemed to be claims provable in proceedings under this "
         "Act", "Fills the s. 2 definition of claim provable in "
         "bankruptcy.")]),
    R("BIA-121-2", "121(2)", "121", "definition", "the Act",
      "Whether a contingent or unliquidated claim is provable, and its "
      "value, are determined under s. 135 (the trustee, under 135(1.1), "
      "with appeal under 135(4)).",
      ["The claim is contingent or unliquidated"],
      "shall be made in accordance with section 135",
      defLinks=["BIA-121-1"]),
    R("BIA-121-3", "121(3)", "121", "permission", "a creditor",
      "A creditor may prove a debt not payable at the date of the "
      "bankruptcy and receive dividends equally with other creditors, "
      "deducting only a rebate of interest at 5 per cent a year from the "
      "declaration of a dividend to the date the debt would have become "
      "payable. Not typed: the rebate runs over a span of time.",
      ["The debt is not payable at the date of the bankruptcy"],
      "deducting only thereout a rebate of interest at the rate of five "
      "per cent per annum",
      amounts=[("rebate of interest, per cent a year", 5, 1)]),
    R("BIA-121-4", "121(4)", "121", "definition", "the Act",
      "A claim for a debt or liability in s. 178(1)(b) or (c) (support "
      "and maintenance) under an order or agreement made before the date "
      "of the initial bankruptcy event, while the spouse, former spouse, "
      "former common-law partner or child lived apart from the bankrupt, "
      "is a claim provable, for periodic or lump sum amounts. Section 178 "
      "is encoded by block bia-discharge." + DIBE,
      ["The debt or liability is one in s. 178(1)(b) or (c)",
       "Payable under an order or agreement made before the date of the "
       "initial bankruptcy event",
       "Made while the spouse, former spouse, former common-law partner or "
       "child was living apart from the bankrupt"],
      "is a claim provable under this Act",
      defLinks=["BIA-121-1"]),
    R("BIA-122-1", "122(1)", "122", "definition", "the Act",
      "If a debtor becomes bankrupt after a proposal, the proposal "
      "creditors' claims are provable for their full amount less any "
      "dividends paid under the proposal.",
      ["The debtor becomes bankrupt after a proposal"],
      "provable in the bankruptcy for the full amount of the claims less "
      "any dividends paid thereon pursuant to the proposal",
      defLinks=["BIA-121-1"],
      formula={"sub": [{"var": "claimUnderProposal"},
                       {"var": "proposalDividendsPaid"}]}),
    R("BIA-122-2", "122(2)", "122", "permission", "a creditor",
      "If interest on a debt is provable but no rate was agreed, the "
      "creditor may prove interest at up to 5 per cent a year to the date "
      "of the bankruptcy, from when the debt was payable if evidenced in "
      "writing, otherwise from notice to the debtor of the interest "
      "claimed. Not typed: the interest runs over a span of time.",
      ["Interest is provable but no rate was agreed"],
      "the creditor may prove interest at a rate not exceeding five per "
      "cent per annum to the date of the bankruptcy",
      amounts=[("interest, per cent a year, at most", 5, 1)]),
    R("BIA-123", "123", "123", "saving", "the Act",
      "That firms share members, or that a sole contractor is also a "
      "joint contractor, does not prevent proof on distinct contracts "
      "against the properties liable on them.",
      ["The bankrupt was liable on distinct contracts as a member of two "
       "or more firms, or as sole contractor and member of a firm"],
      "shall not prevent proof, in respect of the contracts, against the "
      "properties respectively liable on the contracts"),
    R("BIA-124-1", "124(1)", "124", "duty", "a creditor",
      "Every creditor must prove its claim; a creditor who does not is "
      "not entitled to share in any distribution.",
      [],
      "Every creditor shall prove his claim, and a creditor who does not "
      "prove his claim is not entitled to share in any distribution"),
    R("BIA-124-2", "124(2)", "124", "duty", "a creditor",
      "A claim is proved by delivering a proof of claim in the prescribed "
      "form to the trustee." + PRESC,
      [],
      "A claim shall be proved by delivering to the trustee a proof of "
      "claim in the prescribed form."),
    R("BIA-124-3", "124(3)", "124", "permission", "a creditor or its authorized person",
      "The proof may be made by the creditor or by a person it authorizes, "
      "who must then state its authority and means of knowledge.",
      ["If made by an authorized person, it states the authority and "
       "means of knowledge"],
      "The proof of claim may be made by the creditor himself or by a "
      "person authorized by him on behalf of the creditor"),
    R("BIA-124-4", "124(4)", "124", "duty", "a creditor",
      "The proof must contain or refer to a statement of account with the "
      "particulars of the claim and any counter-claim known to the "
      "creditor, and specify the vouchers or other evidence.",
      [],
      "The proof of claim shall contain or refer to a statement of account "
      "showing the particulars of the claim"),
    R("BIA-125", "125", "125", "power", "the court",
      "If a creditor or other person files a proof of claim with a "
      "wilfully false statement or wilful misrepresentation, the court may, "
      "besides any other penalty in the Act, disallow the claim in whole or "
      "in part.",
      ["The proof contains a wilfully false statement or wilful "
       "misrepresentation"],
      "the court may, in addition to any other penalty provided in this "
      "Act, disallow the claim in whole or in part"),
    R("BIA-126-1", "126(1)", "126", "permission", "a creditor",
      "A creditor who has filed a proof of claim may see and examine the "
      "other creditors' proofs.",
      ["The creditor has filed a proof of claim"],
      "Every creditor who has filed a proof of claim is entitled to see "
      "and examine the proofs of other creditors."),
    R("BIA-126-2", "126(2)", "126", "permission", "the bankrupt, a labour ministry, a union or a court-appointed representative",
      "Wage claims of the bankrupt's workers and other employees may be "
      "proved in one proof, with a schedule of names, addresses and "
      "amounts, by the bankrupt or someone for it, a federal or provincial "
      "labour ministry representative, a union representative or a "
      "court-appointed representative; a worker may still file a separate "
      "proof.",
      ["A schedule of names, addresses and amounts is attached"],
      "may be made in one proof by the bankrupt"),
]

# ---------------- ss. 127 to 134: proof by secured creditors ----------------
DATA += [
    R("BIA-127-1", "127(1)", "127", "permission", "a secured creditor",
      "A secured creditor who realizes its security may prove the balance "
      "due after deducting the net amount realized. Typed: "
      "excess(securedClaim, netRealized); a balance due cannot be "
      "negative.",
      ["The secured creditor realizes its security"],
      "he may prove the balance due to him after deducting the net amount "
      "realized",
      formula={"excess": [{"var": "securedClaim"},
                          {"var": "netRealized"}]}),
    R("BIA-127-2", "127(2)", "127", "permission", "a secured creditor",
      "A secured creditor who surrenders its security to the trustee for "
      "the general benefit of creditors may prove its whole claim.",
      ["The security is surrendered to the trustee for the general "
       "benefit of the creditors"],
      "he may prove his whole claim"),
    R("BIA-128-1", "128(1)", "128", "power", "the trustee",
      "If the trustee knows of property that may be subject to a "
      "security, it may by notice require any person to file a proof of "
      "security giving full particulars, the date given and the assessed "
      "value." + PRESC,
      ["The trustee has knowledge of property that may be subject to a "
       "security"],
      "require any person to file, in the prescribed form and manner, a "
      "proof of the security"),
    R("BIA-128-1.1", "128(1.1)", "128", "power", "the trustee",
      "If no proof of security is filed within thirty days after service "
      "of the 128(1) notice, the trustee may, with leave of the court, "
      "sell or dispose of the property free of the security.",
      ["No proof of security filed within thirty days after service",
       "Leave of the court"],
      "the trustee may thereupon, with leave of the court, sell or dispose "
      "of any property that was subject to the security, free of that "
      "security",
      amounts=[("days to file a proof of security", 30, 1)]),
    R("BIA-128-2", "128(2)", "128", "definition", "the Act",
      "A secured creditor receives a dividend only on the balance due "
      "after deducting the assessed value of its security. Typed: "
      "excess(securedClaim, assessedValue); a balance due cannot be "
      "negative (s. 112 says \"the balance, if any\").",
      [],
      "A creditor is entitled to receive a dividend in respect only of the "
      "balance due to him after deducting the assessed value of his "
      "security.",
      formula={"excess": [{"var": "securedClaim"},
                          {"var": "assessedValue"}]}),
    R("BIA-128-3", "128(3)", "128", "power", "the trustee",
      "The trustee may redeem a security by paying the secured creditor "
      "the debt or the value it assessed in its proof of security.",
      [],
      "The trustee may redeem a security on payment to the secured "
      "creditor of the debt or the value of the security as assessed"),
    R("BIA-129-1", "129(1)", "129", "power", "the trustee",
      "If dissatisfied with a security's assessed value, the trustee may "
      "require the property to be offered for sale on terms agreed with "
      "the creditor or, failing agreement, directed by the court.",
      ["The trustee is dissatisfied with the assessed value"],
      "the trustee may require that the property the security comprises "
      "be offered for sale"),
    R("BIA-129-2", "129(2)", "129", "permission", "the creditor or the trustee",
      "At a public auction under 129(1), the creditor, or the trustee for "
      "the estate, may bid or purchase.",
      ["The sale is by public auction"],
      "the creditor or the trustee on behalf of the estate may bid or "
      "purchase"),
    R("BIA-129-4", "129(4)", "129", "power", "the court",
      "The costs and expenses of a sale under s. 129 are in the court's "
      "discretion.",
      [],
      "The costs and expenses of a sale made under this section are in "
      "the discretion of the court."),
    R("BIA-130", "130", "130", "power", "a secured creditor",
      "Despite 128(3) and s. 129, the creditor may by written notice "
      "require the trustee to elect whether to redeem the security or have "
      "it realized; if the trustee does not elect in writing within one "
      "month (or longer time the court allows), it loses the power, the "
      "estate's interest in the property vests in the creditor, and the "
      "claim is reduced by the security's valuation.",
      ["The trustee does not elect in writing within one month after the "
       "notice, or further time the court allows (for the vesting)"],
      "the creditor may, by notice in writing, require the trustee to "
      "elect whether he will exercise the power of redeeming the security "
      "or requiring it to be realized",
      [E("notwithstanding", "128(3)", "Notwithstanding subsection 128(3) "
         "and section 129", "The creditor's notice cuts off the trustee's "
         "redemption power."),
       E("notwithstanding", "129(1)", "Notwithstanding subsection 128(3) "
         "and section 129", "And the power to require a sale.")],
      amounts=[("months to elect", 1, 1)]),
    R("BIA-131", "131", "131", "definition", "the Act",
      "If a creditor realizes its valued security, or it is realized "
      "under s. 129, the net amount realized replaces the earlier "
      "valuation and is treated as an amended valuation by the creditor.",
      ["The security is realized after valuation, by the creditor or "
       "under s. 129"],
      "shall be treated in all respects as an amended valuation made by "
      "the creditor",
      [E("deeming", "the net amount realized, as an amended valuation",
         "shall be treated in all respects as an amended valuation made by "
         "the creditor", "")]),
    R("BIA-132-1", "132(1)", "132", "permission", "a secured creditor",
      "If the trustee has not elected to acquire the security, the "
      "creditor may amend its valuation and proof on showing the trustee "
      "or court that they were made in good faith on a mistaken estimate, "
      "or that the security's value has changed.",
      ["The trustee has not elected to acquire the security",
       "Good faith mistaken estimate, or a change in value since the "
       "previous valuation, shown to the trustee or the court"],
      "a creditor may at any time amend the valuation and proof"),
    R("BIA-132-2", "132(2)", "132", "duty", "a secured creditor",
      "An amendment is made at the creditor's cost and on the court's "
      "terms, unless the trustee allows it without application to the "
      "court.",
      ["The trustee has not allowed it without application to the court"],
      "shall be made at the cost of the creditor and on such terms as the "
      "court orders"),
    R("BIA-132-3-a", "132(3)(a)", "132", "duty", "a secured creditor",
      "After an amended valuation, the creditor must forthwith repay any "
      "surplus dividend received beyond its entitlement on the amended "
      "valuation.",
      ["The valuation was amended under s. 132",
       "The creditor received more than the amended valuation entitles it "
       "to"],
      "shall forthwith repay any surplus dividend that he may have "
      "received in excess of that to which he would have been entitled on "
      "the amended valuation"),
    R("BIA-132-3-b", "132(3)(b)", "132", "permission", "a secured creditor",
      "After an amended valuation, the creditor is entitled to be paid, "
      "from money available for dividend and before any future dividend, "
      "what it failed to receive because of the original valuation, but "
      "may not disturb a dividend declared before the amendment was filed.",
      ["The valuation was amended under s. 132",
       "The creditor received less because of the original valuation",
       "Dividends declared before the amendment was filed are not "
       "disturbed"],
      "is entitled to be paid out of any money for the time being "
      "available for dividend"),
    R("BIA-133", "133", "133", "penalty", "a secured creditor",
      "A secured creditor who does not comply with ss. 127 to 132 is "
      "excluded from any dividend.",
      ["The secured creditor does not comply with ss. 127 to 132"],
      "he shall be excluded from any dividend"),
    R("BIA-134", "134", "134", "prohibition", "a creditor",
      "Subject to s. 130, no creditor receives more than one hundred cents "
      "on the dollar plus interest as the Act provides.",
      [],
      "a creditor shall in no case receive more than one hundred cents on "
      "the dollar and interest as provided by this Act",
      [E("subjectTo", "130", "Subject to section 130",
         "A creditor who takes the security under s. 130 may realize more.")]),
]

# ---------------- s. 135: the trustee's examination and disallowance ----------------
DATA += [
    R("BIA-135-1", "135(1)", "135", "duty", "the trustee",
      "The trustee must examine every proof of claim or of security and "
      "its grounds, and may require further evidence.",
      [],
      "The trustee shall examine every proof of claim or proof of security "
      "and the grounds therefor"),
    R("BIA-135-1.1", "135(1.1)", "135", "duty", "the trustee",
      "The trustee must determine whether a contingent or unliquidated "
      "claim is provable and, if so, value it; the claim is then, subject "
      "to s. 135, deemed proved to the amount of its valuation.",
      ["The claim is contingent or unliquidated"],
      "the claim is thereafter, subject to this section, deemed a proved "
      "claim to the amount of its valuation",
      [E("deeming", "the claim, as proved to the amount of its valuation",
         "deemed a proved claim to the amount of its valuation", ""),
       E("subjectTo", "135(4)", "subject to this section",
         "The valuation can be appealed (135(4))."),
       E("subjectTo", "135(5)", "subject to this section",
         "Or reduced by the court (135(5)).")],
      defLinks=["BIA-121-1"]),
    R("BIA-135-2", "135(2)", "135", "power", "the trustee",
      "The trustee may disallow, in whole or in part, any claim, any right "
      "to a priority under the Act's order of priority, or any security.",
      [],
      "The trustee may disallow, in whole or in part,"),
    R("BIA-135-3", "135(3)", "135", "duty", "the trustee",
      "After a 135(1.1) determination or a 135(2) disallowance, the "
      "trustee must forthwith give the person concerned a notice of the "
      "reasons." + PRESC,
      ["A determination under 135(1.1) or a disallowance under 135(2)"],
      "a notice in the prescribed form setting out the reasons for the "
      "determination or disallowance"),
    R("BIA-135-4", "135(4)", "135", "definition", "the Act",
      "A determination or disallowance is final and conclusive unless the "
      "person appeals to the court within thirty days after service of the "
      "notice, or further time the court allows on an application made in "
      "that period. The appeal follows the General Rules (not encoded).",
      ["No appeal within thirty days after service of the notice, or "
       "further time allowed on an application made within that period"],
      "is final and conclusive unless, within a thirty day period after "
      "the service of the notice",
      amounts=[("days to appeal", 30, 1)]),
    R("BIA-135-5", "135(5)", "135", "power", "the court",
      "On application of a creditor or the debtor, the court may expunge "
      "or reduce a proof of claim or of security if the trustee declines "
      "to interfere.",
      ["The trustee declines to interfere",
       "On the application of a creditor or the debtor"],
      "The court may expunge or reduce a proof of claim or a proof of "
      "security"),
]


# ---------------- s. 136: the scheme of distribution (typed formulas) ----------------
SECR = (" Subject to the rights of secured creditors (s. 2 secured creditor, "
        "not encoded).")
DATA += [
    R("BIA-136-1", "136(1)", "136", "duty", "the trustee",
      "Subject to the rights of secured creditors, the proceeds realized "
      "from the bankrupt's property are applied in the order of 136(1)(a) "
      "to (j), each class paid before the next. The provision is in the "
      "passive; the trustee applies the proceeds.",
      ["The proceeds are realized from the property of the bankrupt"],
      "the proceeds realized from the property of a bankrupt shall be "
      "applied in priority of payment as follows",
      [E("subjectTo", "secured creditors' rights (s. 2)",
         "Subject to the rights of secured creditors",
         "No single provision: the rights of secured creditors under their "
         "securities, with s. 2 secured creditor and s. 69.3(2).")]),
    R("BIA-136-1-a", "136(1)(a)", "136", "definition", "the Act",
      "First class: for a deceased bankrupt, the reasonable funeral and "
      "testamentary expenses incurred by the legal representative (in "
      "Quebec, the successors or heirs).",
      ["The bankrupt is deceased"],
      "the reasonable funeral and testamentary expenses incurred by the "
      "legal representative"),
    R("BIA-136-1-b", "136(1)(b)", "136", "definition", "the Act",
      "Second class: the costs of administration, in order: (i) expenses "
      "and fees of a person acting under a direction under s. 14.03(1)(a), "
      "(ii) the trustee's expenses and fees, (iii) legal costs. Section "
      "14.03 is outside the block.",
      [],
      "the costs of administration, in the following order"),
    R("BIA-136-1-c", "136(1)(c)", "136", "definition", "the Act",
      "Third class: the levy payable under s. 147.",
      [],
      "the levy payable under section 147",
      defLinks=["BIA-147-1"]),
    R("BIA-136-1-d", "136(1)(d)", "136", "definition", "the Act",
      "Fourth class: the unpaid amount of the wages, salaries, "
      "commissions, compensation or disbursements referred to in ss. 81.3 "
      "and 81.4. Those securities are encoded by block "
      "bia-property-exemptions.",
      ["The amount was not paid"],
      "the amount of any wages, salaries, commissions, compensation or "
      "disbursements referred to in sections 81.3 and 81.4 that was not "
      "paid"),
    R("BIA-136-1-d.01", "136(1)(d.01)", "136", "definition", "the Act",
      "Next: the difference between what a secured creditor would have "
      "received but for ss. 81.3 and 81.4 and what it actually received. "
      "Typed as wouldHaveReceived minus actuallyReceived (the text names a "
      "difference, with no floor words; the wage securities can only "
      "reduce what the secured creditor receives).",
      ["The secured creditor received less because of ss. 81.3 and 81.4"],
      "the amount equal to the difference a secured creditor would have "
      "received but for the operation of sections 81.3 and 81.4 and the "
      "amount actually received by the secured creditor",
      formula={"sub": [{"var": "wouldHaveReceived"},
                       {"var": "actuallyReceived"}]}),
    R("BIA-136-1-d.02", "136(1)(d.02)", "136", "definition", "the Act",
      "Next: the same difference for ss. 81.5 and 81.6 (the pension "
      "contribution securities).",
      ["The secured creditor received less because of ss. 81.5 and 81.6"],
      "the amount equal to the difference a secured creditor would have "
      "received but for the operation of sections 81.5 and 81.6 and the "
      "amount actually received by the secured creditor",
      formula={"sub": [{"var": "wouldHaveReceived"},
                       {"var": "actuallyReceived"}]}),
    R("BIA-136-1-d.1", "136(1)(d.1)", "136", "definition", "the Act",
      "Next: support claims in s. 178(1)(b) or (c), if provable under "
      "121(4), for periodic amounts accrued in the year before the date of "
      "the bankruptcy plus any lump sum payable. Not typed: the periodic "
      "part is a one-year accrual.",
      ["The claim is provable by virtue of 121(4)",
       "Periodic amounts: only those accrued in the year before the date "
       "of the bankruptcy"],
      "for periodic amounts accrued in the year before the date of the "
      "bankruptcy that are payable, plus any lump sum amount that is "
      "payable",
      defLinks=["BIA-121-4"],
      amounts=[("years of periodic amounts", 1, 1)]),
    R("BIA-136-1-e", "136(1)(e)", "136", "definition", "the Act",
      "Next: municipal taxes assessed or levied within the two years "
      "before the bankruptcy that are not a secured claim against the "
      "bankrupt's real property, but not more than the value of the "
      "bankrupt's interest in the taxed property as declared by the "
      "trustee. Typed: lesser(municipalTaxes, declaredValue).",
      ["Assessed or levied within the two years immediately preceding the "
       "bankruptcy",
       "Not a secured claim against the real property or immovables"],
      "but not exceeding the value of the interest",
      amounts=[("years before the bankruptcy", 2, 1)],
      formula={"lesser": [{"var": "municipalTaxes"},
                          {"var": "declaredValue"}]}),
    R("BIA-136-1-f", "136(1)(f)", "136", "definition", "the Act",
      "Next: the lessor, for arrears of rent for the three months before "
      "the bankruptcy and accelerated rent for up to three months after, "
      "if the lease entitles it, the total not exceeding the realization "
      "from the property on the leased premises; accelerated rent paid is "
      "credited against the trustee's occupation rent. Typed: "
      "lesser(add(arrearsRent, acceleratedRent), realizationOnPremises), "
      "where the two rents are already limited to their three-month "
      "periods.",
      ["Arrears: the three months immediately preceding the bankruptcy",
       "Accelerated rent: at most three months following the bankruptcy, "
       "and only if the lease entitles the lessor to it"],
      "but the total amount so payable shall not exceed the realization "
      "from the property on the premises under lease",
      amounts=[("months of arrears", 3, 1),
               ("months of accelerated rent, at most", 3, 1)],
      formula={"lesser": [{"add": [{"var": "arrearsRent"},
                                   {"var": "acceleratedRent"}]},
                          {"var": "realizationOnPremises"}]}),
    R("BIA-136-1-g", "136(1)(g)", "136", "definition", "the Act",
      "Next: the fees and costs in s. 70(2), only to the extent of the "
      "realization from the property exigible under them. Section 70(2) is "
      "encoded by block bia-property-exemptions. Typed: lesser(costs70_2, "
      "realizationExigible).",
      [],
      "but only to the extent of the realization from the property "
      "exigible thereunder",
      formula={"lesser": [{"var": "costs70_2"},
                          {"var": "realizationExigible"}]}),
    R("BIA-136-1-h", "136(1)(h)", "136", "definition", "the Act",
      "Next, only for a bankrupt who became bankrupt before the prescribed "
      "date: debts under workers' compensation or unemployment insurance "
      "Acts or Income Tax Act withholding obligations, rateably." + PRESC,
      ["The bankrupt became bankrupt before the prescribed date"],
      "all indebtedness of the bankrupt under any Act respecting workers’ "
      "compensation"),
    R("BIA-136-1-i", "136(1)(i)", "136", "definition", "the Act",
      "Next: claims for injuries to the bankrupt's employees not covered "
      "by workers' compensation, only to the extent of money received from "
      "persons guaranteeing the bankrupt against those damages. Typed: "
      "lesser(injuryClaims, guarantorMoneys).",
      ["Workers' compensation does not apply to the injuries"],
      "but only to the extent of moneys received from persons guaranteeing "
      "the bankrupt against damages resulting from those injuries",
      formula={"lesser": [{"var": "injuryClaims"},
                          {"var": "guarantorMoneys"}]}),
    R("BIA-136-1-j", "136(1)(j)", "136", "definition", "the Act",
      "Last, only for a bankrupt who became bankrupt before the prescribed "
      "date: Crown claims not in (a) to (i), rateably, despite any "
      "statutory preference to the contrary." + PRESC,
      ["The bankrupt became bankrupt before the prescribed date"],
      "rateably notwithstanding any statutory preference to the contrary",
      [E("notwithstanding", "statutory Crown preferences",
         "notwithstanding any statutory preference to the contrary",
         "Any statute's preference for the Crown, outside the Act.")]),
    R("BIA-136-2", "136(2)", "136", "duty", "the trustee",
      "Subject to keeping what is needed for the costs of administration "
      "or otherwise, payments under 136(1) are made as soon as funds are "
      "available.",
      ["Funds are available for the purpose",
       "Subject to retaining the sums needed for the costs of "
       "administration or otherwise"],
      "payment in accordance with subsection (1) shall be made as soon as "
      "funds are available for the purpose"),
    R("BIA-136-3", "136(3)", "136", "permission", "a creditor",
      "A creditor whose rights are restricted by s. 136 ranks as an "
      "unsecured creditor for any balance of its claim.",
      ["The creditor's rights are restricted by s. 136"],
      "is entitled to rank as an unsecured creditor for any balance of "
      "claim due him",
      [E("exception", "136(1)", "A creditor whose rights are restricted by "
         "this section", "The capped part of a 136(1) class is not lost: "
         "the balance ranks unsecured.")]),
]

# ---------------- ss. 137 to 141: postponed claims and rateable payment ----------------
DATA += [
    R("BIA-137-1", "137(1)", "137", "prohibition", "a creditor not at arm's length",
      "A creditor who, before the debtor's bankruptcy, entered into a "
      "transaction with the debtor while not at arm's length with it may "
      "not claim a dividend on a claim arising from that transaction until "
      "all other creditors' claims are satisfied, unless the trustee or "
      "the court finds it a proper transaction." + ARM,
      ["The transaction was entered into before the bankruptcy",
       "The creditor was not at arm's length with the debtor at that time",
       "Not a proper transaction in the opinion of the trustee or the "
       "court"],
      "is not entitled to claim a dividend in respect of a claim arising "
      "out of that transaction until all claims of the other creditors "
      "have been satisfied",
      [E("exception", "141", "until all claims of the other creditors have "
         "been satisfied", "Postpones the claim behind rateable payment.")]),
    R("BIA-139", "139", "139", "prohibition", "a lender",
      "A lender whose loan to a borrower in trade or business carries "
      "interest varying with profits, or a share of profits, recovers "
      "nothing on the loan until all the borrower's other creditors are "
      "satisfied, if the borrower becomes bankrupt.",
      ["The borrower is engaged or about to engage in trade or business, "
       "and the loan is under a contract with the borrower",
       "The interest varies with profits, or the lender shares in profits",
       "The borrower becomes bankrupt"],
      "the lender of the money is not entitled to recover anything in "
      "respect of the loan until the claims of all other creditors of the "
      "borrower have been satisfied",
      [E("exception", "141", "until the claims of all other creditors of "
         "the borrower have been satisfied", "Postpones the loan behind "
         "rateable payment.")]),
    R("BIA-140", "140", "140", "prohibition", "an officer or director",
      "When a corporation is bankrupt, no officer or director has its "
      "claim for wages, salary, commission or compensation preferred under "
      "s. 136.",
      ["The bankrupt is a corporation"],
      "no officer or director thereof is entitled to have his claim "
      "preferred as provided by section 136",
      [E("exception", "136(1)(d)", "no officer or director thereof is "
         "entitled to have his claim preferred as provided by section 136",
         "Takes officers and directors out of the wage class.")]),
    R("BIA-140.1", "140.1", "140.1", "prohibition", "a creditor",
      "No dividend is paid on an equity claim until all claims that are "
      "not equity claims are satisfied. Equity claim (s. 2) is not "
      "encoded.",
      ["The claim is an equity claim"],
      "A creditor is not entitled to a dividend in respect of an equity "
      "claim until all claims that are not equity claims have been "
      "satisfied.",
      [E("exception", "141", "until all claims that are not equity claims "
         "have been satisfied", "Postpones equity claims behind rateable "
         "payment.")]),
    R("BIA-141", "141", "141", "duty", "the trustee",
      "Subject to the Act, all claims proved in a bankruptcy are paid "
      "rateably.",
      [],
      "all claims proved in a bankruptcy shall be paid rateably",
      [E("subjectTo", "136(1)", "Subject to this Act",
         "The priorities come first."),
       E("subjectTo", "137(1)", "Subject to this Act"),
       E("subjectTo", "139", "Subject to this Act"),
       E("subjectTo", "140.1", "Subject to this Act")]),
]

# ---------------- ss. 142 to 147: partnerships, surplus, lessors, levy ----------------
DATA += [
    R("BIA-142-1", "142(1)", "142", "duty", "the trustee",
      "When partners are bankrupt, their joint property goes first to "
      "their joint debts and each partner's separate property first to its "
      "separate debts.",
      ["The partners are bankrupt"],
      "their joint property shall be applicable in the first instance in "
      "payment of their joint debts"),
    R("BIA-142-2", "142(2)", "142", "duty", "the trustee",
      "A surplus of the partners' separate properties is dealt with as "
      "joint property.",
      ["There is a surplus of the separate properties"],
      "it shall be dealt with as part of the joint property"),
    R("BIA-142-3", "142(3)", "142", "duty", "the trustee",
      "A surplus of the joint property is dealt with as part of the "
      "separate properties, in proportion to each partner's interest in "
      "the joint property. Not typed: the proportion divides by a "
      "variable.",
      ["There is a surplus of the joint property"],
      "in proportion to the right and interest of each partner in the "
      "joint property"),
    R("BIA-142-4", "142(4)", "142", "definition", "the Act",
      "A bankrupt owing debts individually and as partner: each claim "
      "ranks first on the estate (individual or partnership) that "
      "contracted the debt, and on the others only after their creditors "
      "are paid in full.",
      ["The bankrupt owes debts individually and as a member of one or "
       "more partnerships"],
      "shall only rank on the other estate or estates after all the "
      "creditors of the other estate or estates have been paid in full"),
    R("BIA-142-5", "142(5)", "142", "power", "the trustee",
      "If a bankrupt partnership's joint property cannot cover costs "
      "properly incurred, the trustee may pay the rest from the partners' "
      "separate property in proportions it sets, with the consent of the "
      "inspectors of those estates or, if refused, the court's approval.",
      ["The joint property is insufficient for costs properly incurred",
       "Consent of the inspectors of the paying estates, or the court's "
       "approval"],
      "the trustee may pay such costs as cannot be paid out of the joint "
      "property out of the separate property of the bankrupts"),
    R("BIA-143", "143", "143", "duty", "the trustee",
      "A surplus after the claims under ss. 136 to 142 is applied to "
      "interest from the date of the bankruptcy at 5 per cent a year on "
      "all proved claims, according to their priority. Not typed: the "
      "interest runs over a span of time.",
      ["There is a surplus after payment under ss. 136 to 142"],
      "it shall be applied in payment of interest from the date of the "
      "bankruptcy at the rate of five per cent per annum",
      amounts=[("interest, per cent a year", 5, 1)]),
    R("BIA-144", "144", "144", "permission", "the bankrupt or its legal personal representative or heirs",
      "The bankrupt, or a deceased bankrupt's legal personal "
      "representative or heirs, is entitled to any surplus left after "
      "paying the creditors in full with interest and the costs of the "
      "proceedings.",
      ["The creditors are paid in full with interest",
       "The costs, charges and expenses of the proceedings are paid"],
      "is entitled to any surplus remaining after payment in full of the "
      "bankrupt’s creditors"),
    R("BIA-145", "145", "145", "saving", "the Act",
      "Nothing in the Act affects a provincial statutory right of a person "
      "with a claim against the bankrupt for motor vehicle injury, death "
      "or property damage to have liability insurance proceeds applied to "
      "the claim.",
      ["The claim is for injury, death or property damage caused by a "
       "motor vehicle, or for injury to property carried in or on one",
       "A provincial statute gives the right"],
      "Nothing in this Act affects the right afforded by provincial "
      "statute",
      [E("exception", "the Act", "Nothing in this Act affects the right "
         "afforded by provincial statute", "A saving: the provincial "
         "insurance-proceeds right survives the scheme of distribution, "
         "including s. 136(1).")]),
    R("BIA-146", "146", "146", "definition", "the Act",
      "Subject to the s. 136 ranking, s. 73(4) and s. 84.1, lessors' "
      "rights are determined by the law of the province where the leased "
      "premises are. Provincial law is outside the encoding.",
      [],
      "the rights of lessors are to be determined according to the law of "
      "the province in which the leased premises are situated",
      [E("subjectTo", "136(1)(f)", "Subject to priority of ranking as "
         "provided by section 136", "The lessor's priority class."),
       E("subjectTo", "73(4)", "subject to subsection 73(4) and section "
         "84.1", "Encoded by block bia-property-exemptions."),
       E("subjectTo", "84.1(1)", "subject to subsection 73(4) and section "
         "84.1", "Encoded by block bia-property-exemptions.")]),
    R("BIA-147-1", "147(1)", "147", "definition", "the Act",
      "To pay for the Superintendent's supervision, a levy is payable to "
      "the Superintendent, for deposit with the Receiver General, on all "
      "payments by the trustee by way of dividend or otherwise on "
      "creditors' claims, including the Crown's, except the s. 70(2) "
      "costs.",
      ["The payment is made by the trustee on account of creditors' claims",
       "The payment is not of the s. 70(2) costs"],
      "a levy on all payments, except the costs referred to in subsection "
      "70(2)"),
    R("BIA-147-2", "147(2)", "147", "duty", "the trustee",
      "The levy is at a rate fixed by the Governor in Council, charged "
      "proportionately against all payments and deducted by the trustee "
      "before payment. Typed: rate (an input, fixed outside the Act) times "
      "the payment, where the payment is one 147(1) reaches (not the s. "
      "70(2) costs). How the Governor in Council sets the rate (it may be "
      "graduated) is not encoded.",
      [],
      "shall be charged proportionately against all payments and deducted "
      "therefrom by the trustee before payment is made",
      defLinks=["BIA-147-1"],
      formula={"mul": [{"var": "levyRate"}, {"var": "payment"}]}),
]

# ---------------- ss. 148 to 154: dividends and the final statement ----------------
DATA += [
    R("BIA-148-1", "148(1)", "148", "duty", "the trustee",
      "Subject to keeping sums needed for costs of administration or "
      "otherwise, the trustee must, as the inspectors require, declare and "
      "distribute dividends among the unsecured creditors entitled.",
      ["As required by the inspectors",
       "Subject to retaining the sums needed for the costs of "
       "administration or otherwise"],
      "the trustee shall, from time to time as required by the inspectors, "
      "declare and distribute dividends among the unsecured creditors "
      "entitled thereto"),
    R("BIA-148-2", "148(2)", "148", "duty", "the trustee",
      "If a claim's validity is not yet determined, the trustee must keep "
      "enough to pay it if it is admitted.",
      ["The validity of the claim has not been determined"],
      "the trustee shall retain sufficient funds to provide for payment "
      "thereof in the event that the claim is admitted"),
    R("BIA-148-3", "148(3)", "148", "prohibition", "a creditor",
      "No action for a dividend lies against the trustee.",
      [],
      "No action for a dividend lies against the trustee"),
    R("BIA-148-3-C", "148(3)", "148", "power", "the court",
      "If the trustee refuses or fails to pay a dividend after the "
      "inspectors direct it, the court may, on a creditor's application, "
      "order payment, with interest paid personally by the trustee for the "
      "time withheld and the costs of the application.",
      ["The inspectors directed the payment",
       "The trustee refuses or fails to pay",
       "On the application of any creditor"],
      "the court may, on the application of any creditor, order him to "
      "pay it",
      [E("exception", "148(3)", "but, if the trustee refuses or fails to "
         "pay any dividend after having been directed to do so by the "
         "inspectors", "Targets the bar rule BIA-148-3: the court route "
         "survives the bar on actions.")]),
    R("BIA-149-1", "149(1)", "149", "power", "the trustee",
      "After the first meeting, the trustee may notify every person with a "
      "known but unproved claim that, unless it proves the claim within 30 "
      "days, the trustee will declare a dividend or final dividend without "
      "regard to it." + PRESC,
      ["After the first meeting of creditors",
       "The trustee knows of the claim and it has not been proved"],
      "The trustee may, after the first meeting of the creditors, send a "
      "notice",
      amounts=[("days to prove after the notice", 30, 1)]),
    R("BIA-149-2", "149(2)", "149", "prohibition", "a person notified under 149(1)",
      "Despite anything in the Act, a notified person who does not prove "
      "within the time (or court-extended time on merits and a "
      "satisfactory explanation) is excluded from any dividend. The "
      "taxing authority's extension is BIA-149-2-T.",
      ["Not proved within the time limit or further time the court allows",
       "Not a taxing authority that gave notice within the 149(1) period"],
      "the claim of that person shall, notwithstanding anything in this "
      "Act, be excluded from all share in any dividend",
      [E("notwithstanding", "the Act", "notwithstanding anything in this "
         "Act", "The exclusion holds against any other provision.")]),
    R("BIA-149-2-T", "149(2)", "149", "permission", "a taxing authority",
      "A taxing authority may notify the trustee within the 149(1) period "
      "that it proposes to file a claim once the amount is ascertained; "
      "the time to file is then extended to three months, or more if the "
      "court allows.",
      ["Notice given to the trustee within the period in 149(1)",
       "The notice says the authority proposes to file a claim as soon as "
       "the amount has been ascertained"],
      "the time for filing the claim shall thereupon be extended to three "
      "months or such further time as the court may allow",
      [E("exception", "149(2)", "but a taxing authority may notify the "
         "trustee within the period referred to in subsection (1)",
         "Targets the exclusion rule BIA-149-2: carves the taxing authority "
         "out of it.")],
      amounts=[("months to file", 3, 1)]),
    R("BIA-149-3", "149(3)", "149", "exemption", "the Crown",
      "Despite 149(2), a claim under the Income Tax Act, the listed CPP "
      "and EI Act provisions, similar provincial legislation, the Excise "
      "Tax Act, the Excise Act, 2001, the Customs Act, the Air Travellers "
      "Security Charge Act, the Underused Housing Tax Act, the Select "
      "Luxury Items Tax Act or the Global Minimum Tax Act may be filed "
      "within the 149(2) time or within three months after the return or "
      "other evidence is filed or comes to the minister's attention. Those "
      "Acts are outside the encoding.",
      ["The amount is payable under an Act or provision listed in 149(3)"],
      "a claim may be filed for an amount payable under the following Acts "
      "or provisions within the time limit referred to in subsection (2)",
      [E("notwithstanding", "149(2)", "Despite subsection (2)")],
      amounts=[("months after the return or evidence", 3, 1)]),
    R("BIA-149-4", "149(4)", "149", "prohibition", "the trustee",
      "Unless it keeps enough for claims that may be filed under 149(3), "
      "the trustee may not declare a dividend until three months after "
      "filing all the returns it must file.",
      ["The trustee has not retained sufficient funds for possible 149(3) "
       "claims",
       "Less than three months since the trustee filed all required "
       "returns"],
      "no dividend is to be declared until the expiry of three months "
      "after the trustee has filed all returns that the trustee is "
      "required to file",
      amounts=[("months after filing returns", 3, 1)]),
    R("BIA-150", "150", "150", "permission", "a creditor",
      "A creditor who proves after a dividend is declared is paid the "
      "missed dividends out of money in the trustee's hands before any "
      "future dividend, but may not disturb a dividend already declared, "
      "except on the court's terms.",
      ["The creditor had not proved before the declaration of a dividend",
       "The creditor has now proved its claim"],
      "is entitled on proof of his claim to be paid, out of any money for "
      "the time being in the hands of the trustee"),
    R("BIA-151", "151", "151", "duty", "the trustee",
      "When the trustee has realized all the property (or all that can be "
      "realized without needlessly prolonging the administration, in its "
      "and the inspectors' joint opinion) and the claims are settled or "
      "determined, it must prepare a final statement of receipts and "
      "disbursements and a dividend sheet and, subject to the Act, divide "
      "the property among the creditors who proved.",
      ["All property realized, or all that can be without needlessly "
       "protracting the administration",
       "All claims to rank are settled or determined"],
      "he shall prepare a final statement of receipts and disbursements "
      "and dividend sheet",
      [E("subjectTo", "the Act", "subject to this Act",
         "The division follows the Act's priorities.")]),
    R("BIA-152-1", "152(1)", "152", "duty", "the trustee",
      "The final statement must give a complete account of money "
      "received, interest received, money disbursed and expenses, money "
      "paid to persons related to the trustee, and the remuneration "
      "claimed, and full particulars and value of unrealized property, "
      "why it was not realized and its disposition." + ARM,
      [],
      "The trustee’s final statement of receipts and disbursements shall "
      "contain"),
    R("BIA-152-2", "152(2)", "152", "duty", "the trustee",
      "The statement is prepared in the prescribed form, as nearly as "
      "circumstances permit, and submitted with the dividend sheet to the "
      "inspectors for approval." + PRESC,
      [],
      "together with the dividend sheet shall be submitted to the "
      "inspectors for their approval"),
    R("BIA-152-3", "152(3)", "152", "duty", "the trustee",
      "After the inspectors approve them, the trustee must send a copy of "
      "the statement and dividend sheet to the Superintendent.",
      ["The inspectors have approved them"],
      "The trustee shall forward a copy of the statement and dividend "
      "sheet to the Superintendent"),
    R("BIA-152-4", "152(4)", "152", "power", "the Superintendent",
      "The Superintendent may comment, and the trustee must put the "
      "comments before the taxing officer on the taxation of its accounts.",
      [],
      "The Superintendent may comment as he sees fit"),
    R("BIA-152-5", "152(5)", "152", "duty", "the trustee",
      "Once the Superintendent has commented or said it has none, and the "
      "accounts are taxed, the trustee must send every proved creditor, "
      "the registrar, the Superintendent and the bankrupt the final "
      "statement, the dividend sheet and notice that it will pay a final "
      "dividend 15 days after sending and apply for discharge at least 30 "
      "days after payment." + PRESC,
      ["The Superintendent has commented or advised it has no comments",
       "The trustee's accounts have been taxed"],
      "a notice, in the prescribed form, of the trustee’s intention to pay "
      "a final dividend after the expiry of 15 days",
      amounts=[("days before the final dividend", 15, 1),
               ("days after payment before applying for discharge, at least",
                30, 1)]),
    R("BIA-152-6", "152(6)", "152", "prohibition", "an interested person",
      "No one may object to the final statement and dividend sheet unless, "
      "before the 15 days expire, it files a notice of objection with "
      "reasons with the registrar and serves a copy on the trustee.",
      ["No notice of objection filed with the registrar and served on the "
       "trustee before the 15 days expire"],
      "No interested person is entitled to object to the final statement "
      "and the dividend sheet unless"),
    R("BIA-153", "153", "153", "power", "the trustee",
      "When joint and separate properties are administered, dividends may "
      "be declared together and the trustee apportions the expenses.",
      ["Joint and separate properties are being administered"],
      "the dividends may be declared together, and the expenses thereof "
      "shall be apportioned by the trustee"),
    R("BIA-154-1", "154(1)", "154", "duty", "the trustee",
      "Before discharge, the trustee must send unclaimed dividends and "
      "undistributed funds (other than those the General Rules exempt) to "
      "the Superintendent for deposit with the Receiver General, with a "
      "list of the creditors entitled, their addresses as known and the "
      "amounts." + PRESC,
      ["Before proceeding to discharge"],
      "the trustee shall forward to the Superintendent for deposit"),
    R("BIA-154-2", "154(2)", "154", "duty", "the Receiver General",
      "The Receiver General must, on application, pay any creditor its "
      "dividend as shown on the list, and the payment has effect as if the "
      "trustee made it.",
      ["On application by the creditor"],
      "such payment has effect as if made by the trustee",
      [E("deeming", "the payment, as made by the trustee",
         "such payment has effect as if made by the trustee", "")]),
]

# ---------------- ss. 155 to 157: summary administration, fees ----------------
SUMM = "In a summary administration: "
DATA += [
    R("BIA-155", "155", "155", "applicationGate", "the Act",
      "Section 155 applies its paragraphs to the summary administration of "
      "estates.",
      ["The estate is under summary administration"],
      "The following provisions apply to the summary administration of "
      "estates under this Act"),
    R("BIA-155-a", "155(a)", "155", "duty", "the trustee",
      SUMM + "proceedings are titled \"Summary Administration\".",
      ["Summary administration"],
      "all proceedings under this section shall be entitled"),
    R("BIA-155-b", "155(b)", "155", "exemption", "the trustee",
      SUMM + "the trustee's s. 16 security is not required unless the "
      "official receiver directs it. Section 16 is outside the block.",
      ["Summary administration", "The official receiver has not directed "
       "the security"],
      "the security to be deposited by a trustee under section 16 shall "
      "not be required unless directed by the official receiver",
      [E("exception", "16(1)", "shall not be required unless directed by "
         "the official receiver", "Outside the block.")]),
    R("BIA-155-c", "155(c)", "155", "exemption", "the trustee",
      SUMM + "notice of the bankruptcy is not published in a local "
      "newspaper unless the trustee deems it expedient or the court orders "
      "it.",
      ["Summary administration",
       "The trustee does not deem publication expedient and the court has "
       "not ordered it"],
      "a notice of the bankruptcy shall not be published in a local "
      "newspaper",
      [E("exception", "102(4)", "a notice of the bankruptcy shall not be "
         "published in a local newspaper", "Displaces the publication "
         "duty.")]),
    R("BIA-155-d", "155(d)", "155", "duty", "the trustee",
      SUMM + "all notices, statements and documents are sent in the "
      "prescribed manner." + PRESC,
      ["Summary administration"],
      "all notices, statements and other documents shall be sent in the "
      "prescribed manner"),
    R("BIA-155-d.1", "155(d.1)", "155", "duty", "the trustee",
      SUMM + "if the official receiver, or creditors with at least 25% in "
      "value of the proven claims, request a first meeting, the trustee "
      "must call it, to be held within 21 days after being called." + PRESC,
      ["Summary administration",
       "Requested by the official receiver, or by creditors holding in the "
       "aggregate at least 25% in value of the proven claims"],
      "the trustee shall call the meeting, in the prescribed form and "
      "manner, and it must be held within 21 days after being called",
      [E("exception", "102(1)", "if a first meeting of the creditors is "
         "requested", "A first meeting is held only on request.")],
      amounts=[("per cent of proven claims in value, at least", 25, 1),
               ("days to hold the meeting", 21, 1)]),
    R("BIA-155-e", "155(e)", "155", "permission", "the trustee",
      SUMM + "there are no inspectors unless the creditors appoint them; "
      "without inspectors and absent creditors' directions, the trustee "
      "may do anything it could ordinarily do with the inspectors' "
      "permission.",
      ["Summary administration", "No inspectors appointed",
       "No directions from the creditors"],
      "there shall be no inspectors unless the creditors decide to appoint "
      "them",
      [E("exception", "116(1)", "there shall be no inspectors unless the "
         "creditors decide to appoint them")]),
    R("BIA-155-f", "155(f)", "155", "permission", "the trustee",
      SUMM + "in circumstances the Superintendent's directives specify, "
      "estates of related individuals that could reasonably be dealt with "
      "as one may be.",
      ["Summary administration",
       "Circumstances specified in the Superintendent's directives"],
      "may be dealt with as one estate"),
    R("BIA-155-g", "155(g)", "155", "permission", "the trustee",
      SUMM + "in circumstances the directives specify, and with the "
      "Superintendent's approval, the trustee may keep all summary "
      "administration money in a single trust account.",
      ["Summary administration",
       "Circumstances specified in directives", "Superintendent's approval"],
      "the trustee may deposit all moneys relating to the summary "
      "administration of estates in a single trust account"),
    R("BIA-155-h", "155(h)", "155", "permission", "the trustee",
      SUMM + "notice of bankruptcy and notice of impending automatic "
      "discharge, or of an application for discharge, may be given in a "
      "single notice." + PRESC,
      ["Summary administration"],
      "may be given in a single notice in the prescribed form"),
    R("BIA-155-i", "155(i)", "155", "definition", "the Act",
      SUMM + "despite s. 152, the procedure for the trustee's accounts and "
      "their taxation is as prescribed." + PRESC,
      ["Summary administration"],
      "the procedure respecting the trustee’s accounts, including the "
      "taxation thereof shall be as prescribed",
      [E("notwithstanding", "152(1)", "notwithstanding section 152",
         "Replaces the final statement procedure."),
       E("notwithstanding", "152(2)", "notwithstanding section 152"),
       E("notwithstanding", "152(3)", "notwithstanding section 152"),
       E("notwithstanding", "152(4)", "notwithstanding section 152"),
       E("notwithstanding", "152(5)", "notwithstanding section 152"),
       E("notwithstanding", "152(6)", "notwithstanding section 152")]),
    R("BIA-155-j", "155(j)", "155", "definition", "the Act",
      SUMM + "despite s. 41(1), (5) and (6), the procedure for the "
      "trustee's discharge is as prescribed. Section 41 is outside the "
      "block." + PRESC,
      ["Summary administration"],
      "the procedure for the trustee’s discharge shall be as prescribed",
      [E("notwithstanding", "41(1)", "notwithstanding subsections 41(1), "
         "(5) and (6)", "Outside the block."),
       E("notwithstanding", "41(5)", "notwithstanding subsections 41(1), "
         "(5) and (6)", "Outside the block."),
       E("notwithstanding", "41(6)", "notwithstanding subsections 41(1), "
         "(5) and (6)", "Outside the block.")]),
    R("BIA-155-k", "155(k)", "155", "exemption", "the trustee",
      SUMM + "the court's s. 30(4) authorization for a sale to a person "
      "related to the bankrupt is needed only if the creditors decide it "
      "is. Section 30 is outside the block." + ARM,
      ["Summary administration",
       "The sale or disposal is to a person related to the bankrupt",
       "The creditors have not decided the authorization is required"],
      "is required only if the creditors decide that the authorization is "
      "required",
      [E("exception", "30(4)", "is required only if the creditors decide "
         "that the authorization is required", "Outside the block.")]),
    R("BIA-156", "156", "156", "permission", "the trustee",
      "The trustee receives the prescribed fees and disbursements." + PRESC,
      [],
      "The trustee shall receive such fees and disbursements as may be "
      "prescribed."),
    R("BIA-156.1", "156.1", "156.1", "permission", "an individual bankrupt",
      "A first-time individual bankrupt not required to make s. 68 "
      "payments may agree with the trustee to pay its fees and "
      "disbursements, if the total is not more than the prescribed amount "
      "and is paid within 12 months after discharge; the agreement is "
      "enforceable after discharge." + PRESC,
      ["Never before bankrupt under the laws of Canada or a prescribed "
       "jurisdiction",
       "Not required to make payments under s. 68",
       "Total not more than the prescribed amount",
       "Paid before the end of the 12 months after discharge"],
      "may enter into an agreement with the trustee to pay the trustee’s "
      "fees and disbursements",
      amounts=[("months after discharge to pay", 12, 1)]),
    R("BIA-157", "157", "157", "definition", "the Act",
      "Except as s. 155 provides, all the Act's provisions apply to "
      "summary administration as far as applicable, with the necessary "
      "modifications.",
      ["Summary administration"],
      "Except as provided in section 155, all the provisions of this Act",
      [E("exception", "155", "Except as provided in section 155",
         "Section 155's paragraphs displace the general provisions.")]),
]


KINDS = {"duty", "prohibition", "permission", "power", "definition",
         "penalty", "exemption", "applicationGate", "saving"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty",
          "exception", "deeming"}
VARS = {"claimUnderProposal", "proposalDividendsPaid", "securedClaim",
        "netRealized", "assessedValue", "wouldHaveReceived", "actuallyReceived",
        "municipalTaxes", "declaredValue", "arrearsRent", "acceleratedRent",
        "realizationOnPremises", "costs70_2", "realizationExigible",
        "injuryClaims", "guarantorMoneys", "levyRate", "payment"}

# Edge-existence combination theorems (rule id, target, kind).
COMBOS = [
    ("BIA-136-3", "136(1)", "exception"),
    ("BIA-140", "136(1)(d)", "exception"),
    ("BIA-141", "136(1)", "subjectTo"),
    ("BIA-141", "137(1)", "subjectTo"),
    ("BIA-141", "140.1", "subjectTo"),
    ("BIA-137-1", "141", "exception"),
    ("BIA-146", "136(1)(f)", "subjectTo"),
    ("BIA-149-3", "149(2)", "notwithstanding"),
    ("BIA-130", "128(3)", "notwithstanding"),
    ("BIA-134", "130", "subjectTo"),
    ("BIA-135-1.1", "135(4)", "subjectTo"),
    ("BIA-110-2", "110(1)", "exception"),
    ("BIA-155-c", "102(4)", "exception"),
    ("BIA-157", "155", "exception"),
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


EVALUATOR = r'''
/-- Whole dollars as an amount, for the worked fact patterns. -/
def d (n : Int) : Amount := Amount.ofInt n

/-- A rule's formula, or zero where the rule does not compute. -/
def ruleFormula (r : Rule) : Expr := r.formula.getD (Expr.lit (d 0))

/-- s. 136(1)(f): the lessor's priority for rent. -/
def rentPriority (arrears accelerated realization : Amount) : Amount :=
  evalExpr [("arrearsRent", arrears), ("acceleratedRent", accelerated),
            ("realizationOnPremises", realization)]
    (ruleFormula rule_BIA_136_1_f)

/-- s. 136(1)(e): the municipal tax priority. -/
def municipalPriority (taxes value : Amount) : Amount :=
  evalExpr [("municipalTaxes", taxes), ("declaredValue", value)]
    (ruleFormula rule_BIA_136_1_e)

/-- s. 136(1)(d.01): the secured creditor's shortfall from the wage
    securities. -/
def wageShortfall (would actual : Amount) : Amount :=
  evalExpr [("wouldHaveReceived", would), ("actuallyReceived", actual)]
    (ruleFormula rule_BIA_136_1_d_01)

/-- s. 136(1)(d.02): the same shortfall from the pension securities. -/
def pensionShortfall (would actual : Amount) : Amount :=
  evalExpr [("wouldHaveReceived", would), ("actuallyReceived", actual)]
    (ruleFormula rule_BIA_136_1_d_02)

/-- s. 136(1)(g): the s. 70(2) costs priority. -/
def costsPriority (costs realization : Amount) : Amount :=
  evalExpr [("costs70_2", costs), ("realizationExigible", realization)]
    (ruleFormula rule_BIA_136_1_g)

/-- s. 122(1): the provable claim after a failed proposal. -/
def afterProposal (claim dividends : Amount) : Amount :=
  evalExpr [("claimUnderProposal", claim),
            ("proposalDividendsPaid", dividends)]
    (ruleFormula rule_BIA_122_1)

/-- s. 128(2): the balance a secured creditor takes a dividend on. -/
def dividendBalance (claim assessed : Amount) : Amount :=
  evalExpr [("securedClaim", claim), ("assessedValue", assessed)]
    (ruleFormula rule_BIA_128_2)

/-- s. 147(2): the levy on a payment, at a given rate. -/
def levy (rate pay : Amount) : Amount :=
  evalExpr [("levyRate", rate), ("payment", pay)]
    (ruleFormula rule_BIA_147_2)
'''

# Worked fact patterns W1-W3 and the boundary points, computed by hand
# from s. 81.3 before drafting (notes: 02-golden.md).
# Worked fact patterns W1-W3 (notes: 02-golden.md) and edge points.
GOLDEN = [
    ("golden_w1_rent_capped_by_realization",
     "amountEq (rentPriority (d 6000) (d 6000) (d 9000)) (d 9000) = true"),
    ("golden_w1_rent_under_realization",
     "amountEq (rentPriority (d 6000) (d 6000) (d 15000)) (d 12000) = true"),
    ("golden_w2_municipal_capped_by_value",
     "amountEq (municipalPriority (d 8000) (d 5000)) (d 5000) = true"),
    ("golden_w2_municipal_under_value",
     "amountEq (municipalPriority (d 3000) (d 5000)) (d 3000) = true"),
    ("golden_w3_wage_shortfall",
     "amountEq (wageShortfall (d 50000) (d 47000)) (d 3000) = true"),
    ("golden_costs_capped_by_realization",
     "amountEq (costsPriority (d 1200) (d 800)) (d 800) = true"),
    ("golden_after_proposal",
     "amountEq (afterProposal (d 10000) (d 2500)) (d 7500) = true"),
    ("golden_dividend_on_balance",
     "amountEq (dividendBalance (d 80000) (d 50000)) (d 30000) = true"),
    ("golden_levy_five_per_cent",
     "amountEq (levy ⟨5, 100⟩ (d 10000)) (d 500) = true"),
]

INTERACTIONS = [
    # The pension shortfall computes as the wage shortfall.
    ("combo_pension_matches_wage_shortfall",
     "amountEq (pensionShortfall (d 50000) (d 47000)) "
     "(wageShortfall (d 50000) (d 47000)) = true"),
    # Rent at exactly the realization: the cap is not binding.
    ("combo_rent_at_cap",
     "amountEq (rentPriority (d 4500) (d 4500) (d 9000)) (d 9000) = true"),
]


def render(rules, labels, definition_ids, path):
    lines = []
    lines.append("-- Generated by tools/rules_bia-claims-priorities.py from its "
                 "encoded rule data. Do not edit by hand.")
    lines.append("-- Bankruptcy and Insolvency Act (B-3): rules block "
                 "bia-claims-priorities")
    lines.append("-- (Part V, ss. 102 to 157).")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("namespace CaLaw.Rules.BiaClaimsPriorities")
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
    lines.append("end CaLaw.Rules.BiaClaimsPriorities")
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
    print(f"{CHAPTER} bia-claims-priorities: {len(rules)} rules, "
          f"{sum(len(r['overrides']) for r in rules)} override edges, "
          f"{sum(len(r['defLinks']) for r in rules)} definition links, "
          f"rendered BiaClaimsPriorities.lean")
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words, section, defLink and formula "
          "checks pass")


if __name__ == "__main__":
    main()
