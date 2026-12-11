#!/usr/bin/env python3
"""F6 rules-layer pilot: hand-encoded typed rules for a bounded
slice of the Criminal Code (C-46) and the Income Tax Act (I-3.3).

The encodings below are the hand work of this unit: each rule was
read in the official XML (src-data/laws-lois-xml/eng/acts/) and
encoded as data (kind, actor, statement in our words, conditions,
override edges, verbatim quote). This tool is the checker and the
renderer, not the encoder:

- it verifies, for every rule, that the rule's section exists in
  the structural layer (the parse cache's body section labels for
  the chapter);
- it verifies that every quote, and every override's quoted
  words, is a verbatim substring of the provision's text in the
  official XML (text layer normalised the same way as the F1/F3
  tools: tags stripped, whitespace collapsed; marginal notes
  interleave in that layer, so quotes are taken from runs of
  operative text that do not cross a marginal note);
- it computes each override edge's targetEncoded flag (the
  target is the provision of another encoded rule in the same
  Act's slice);
- it renders Rules/CriminalCode.lean and Rules/IncomeTaxAct.lean
  (hand-encoded data files, checked like the Gen/ shards with
  `lake env lean`), whose theorems kernel-prove the internal
  checks of CaLaw/Rules.lean over the rendered data;
- it writes results/f6-rules.json (the full rule data, for the
  second-reading sample and the pilot report).

Run: python3 tools/rules_pilot.py
Then: lake build CaLaw && lake env lean Rules/CriminalCode.lean
      && lake env lean Rules/IncomeTaxAct.lean
"""

import json
import os
import re
import html
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "src-data", "cache.json")
XML_DIR = os.path.join(ROOT, "src-data", "laws-lois-xml", "eng", "acts")

# ----------------------------------------------------------------
# Hand-encoded rules: Criminal Code (C-46)
# Slice: ss. 2 (3 definitions), 8, 9, 19, 21, 22, 25, 34, 46, 47,
# 235, 264, 380, 718. Chosen to cover every rule kind and every
# override kind in the typology, including the three override
# forms the brief names (subject-to at s. 25(3), notwithstanding
# at s. 9 and s. 46(3), for-greater-certainty at s. 264(6)).
# ----------------------------------------------------------------

CC = [
    dict(id="CC-2-MD", provision="2", section="2", kind="definition",
         actor="the Act",
         statement="In the Criminal Code, “mental disorder” means a disease of the mind.",
         conditions=[],
         overrides=[],
         quote="mental disorder means a disease of the mind"),
    dict(id="CC-2-MV", provision="2", section="2", kind="definition",
         actor="the Act",
         statement="In the Criminal Code, “motor vehicle” means a vehicle drawn, propelled or driven by any means other than muscular power, and does not include railway equipment.",
         conditions=["railway equipment is excluded from the definition"],
         overrides=[],
         quote="motor vehicle means a vehicle that is drawn, propelled or driven by any means other than muscular power, but does not include railway equipment"),
    dict(id="CC-2-IND", provision="2", section="2", kind="definition",
         actor="the Act",
         statement="In the Criminal Code, “indictment” includes an information or a count in one, a plea, replication or other pleading, and any record.",
         conditions=[],
         overrides=[],
         quote="indictment includes (a) information or a count therein, (b) a plea, replication or other pleading, and (c) any record"),
    dict(id="CC-8-1", provision="8(1)", section="8", kind="definition",
         actor="the Act",
         statement="The provisions of the Criminal Code apply throughout Canada, except in Yukon, the Northwest Territories and Nunavut to the extent that they are inconsistent with that territory's organic Act.",
         conditions=[],
         overrides=[
             dict(kind="exception", target="Yukon Act",
                  words="in so far as they are inconsistent with the Yukon Act",
                  note="The exception is an inconsistency limit, one per territory; the organic Acts are federal Acts outside this slice."),
             dict(kind="exception", target="Northwest Territories Act",
                  words="in so far as they are inconsistent with the Northwest Territories Act",
                  note=""),
             dict(kind="exception", target="Nunavut Act",
                  words="in so far as they are inconsistent with the Nunavut Act",
                  note=""),
         ],
         quote="The provisions of this Act apply throughout Canada except (a) in Yukon, in so far as they are inconsistent with the Yukon Act ; (b) in the Northwest Territories, in so far as they are inconsistent with the Northwest Territories Act ; and (c) in Nunavut, in so far as they are inconsistent with the Nunavut Act ."),
    dict(id="CC-8-2", provision="8(2)", section="8", kind="definition",
         actor="the Act",
         statement="The criminal law of England that was in force in a province immediately before April 1, 1955 continues in force in the province, except as altered, varied, modified or affected by the Criminal Code or any other Act of Parliament.",
         conditions=[],
         overrides=[
             dict(kind="exception", target="this Act or any other Act of the Parliament of Canada",
                  words="except as altered, varied, modified or affected by this Act or any other Act of the Parliament of Canada",
                  note="A general limit aimed at all federal legislation, not at one provision."),
         ],
         quote="The criminal law of England that was in force in a province immediately before April 1, 1955 continues in force in the province except as altered, varied, modified or affected by this Act or any other Act of the Parliament of Canada."),
    dict(id="CC-8-3", provision="8(3)", section="8", kind="permission",
         actor="a person whose act or defence the common law covers",
         statement="Every rule and principle of the common law that renders a circumstance a justification or excuse for an act, or a defence to a charge, continues in force for proceedings for an offence under the Criminal Code or any other Act of Parliament, except in so far as the rule is altered by, or is inconsistent with, such an Act.",
         conditions=[],
         overrides=[
             dict(kind="exception", target="this Act or any other Act of Parliament",
                  words="except in so far as they are altered by or are inconsistent with this Act or any other Act of Parliament",
                  note="A general inconsistency limit, as at s. 8(2)."),
         ],
         quote="Every rule and principle of the common law that renders any circumstance a justification or excuse for an act or a defence to a charge continues in force and applies in respect of proceedings for an offence under this Act or any other Act of Parliament except in so far as they are altered by or are inconsistent with this Act or any other Act of Parliament."),
    dict(id="CC-9", provision="9", section="9", kind="prohibition",
         actor="a court",
         statement="No person may be convicted of, or discharged under s. 730 for, an offence at common law, an offence under an Act of the Parliament of England, of Great Britain, or of the United Kingdom of Great Britain and Ireland, or an offence under a law in force in a province, territory or place before it became a province of Canada; this holds notwithstanding anything in the Criminal Code or any other Act. The section also provides that it does not affect the power, jurisdiction or authority to impose punishment for contempt of court as it stood immediately before April 1, 1955.",
         conditions=[],
         overrides=[
             dict(kind="notwithstanding", target="this Act or any other Act",
                  words="Notwithstanding anything in this Act or any other Act",
                  note="The override aims at every other enactment, so no single encoded target exists."),
             dict(kind="exception", target="the power to impose punishment for contempt of court",
                  words="but nothing in this section affects the power, jurisdiction or authority that a court, judge, justice or provincial court judge had, immediately before April 1, 1955, to impose punishment for contempt of court",
                  note="A saving, recorded as an exception edge in the second fix cycle: the section preserves the contempt power from its own prohibition. The target is a power, not a provision. The first encoding carried this only as a condition, which the second reading judged wrong on both fields."),
         ],
         quote="Notwithstanding anything in this Act or any other Act, no person shall be convicted or discharged under section 730"),
    dict(id="CC-19", provision="19", section="19", kind="prohibition",
         actor="a person who commits an offence",
         statement="Ignorance of the law is not an excuse for committing an offence; the prohibition is on relying on that excuse.",
         conditions=[],
         overrides=[],
         quote="Ignorance of the law by a person who commits an offence is not an excuse for committing that offence."),
    dict(id="CC-21-1", provision="21(1)", section="21", kind="definition",
         actor="the Act",
         statement="A person is a party to an offence if the person actually commits it, does or omits anything in order to aid another person to commit it, or abets another person in committing it.",
         conditions=[],
         overrides=[],
         quote="Every one is a party to an offence who (a) actually commits it; (b) does or omits to do anything for the purpose of aiding any person to commit it; or (c) abets any person in committing it."),
    dict(id="CC-21-2", provision="21(2)", section="21", kind="definition",
         actor="the Act",
         statement="Where two or more persons form a common intention to carry out an unlawful purpose and to assist each other in it, each of them who knew or ought to have known that an offence committed by one of them in carrying out the purpose would be a probable consequence is a party to that offence.",
         conditions=["a common intention to carry out an unlawful purpose and to assist each other in it",
                     "the person knew or ought to have known the offence would be a probable consequence of carrying out the common purpose"],
         overrides=[],
         quote="Where two or more persons form an intention in common to carry out an unlawful purpose and to assist each other therein and any one of them, in carrying out the common purpose, commits an offence, each of them who knew or ought to have known that the commission of the offence would be a probable consequence of carrying out the common purpose is a party to that offence."),
    dict(id="CC-22-1", provision="22(1)", section="22", kind="definition",
         actor="the Act",
         statement="A person who counsels another person to be a party to an offence, where that other person is afterwards a party to it, is a party to the offence, even if the offence was committed in a different way from the way counselled.",
         conditions=["the person counselled is afterwards a party to the offence"],
         overrides=[
             dict(kind="notwithstanding", target="the manner of commission that was counselled",
                  words="notwithstanding that the offence was committed in a way different from that which was counselled",
                  note="This notwithstanding overrides a fact (the difference between the offence as counselled and as committed), not a provision. The typology records it as an edge with no encoded target."),
         ],
         quote="Where a person counsels another person to be a party to an offence and that other person is afterwards a party to that offence, the person who counselled is a party to that offence, notwithstanding that the offence was committed in a way different from that which was counselled."),
    dict(id="CC-22-3", provision="22(3)", section="22", kind="definition",
         actor="the Act",
         statement="For the purposes of the Criminal Code, “counsel” includes procure, solicit or incite.",
         conditions=[],
         overrides=[],
         quote="For the purposes of this Act, counsel includes procure, solicit or incite."),
    dict(id="CC-25-1", provision="25(1)", section="25", kind="permission",
         actor="a person required or authorized by law to do anything in the administration or enforcement of the law",
         statement="A person required or authorized by law to do anything in the administration or enforcement of the law (as a private person, a peace officer or public officer, in aid of one, or by virtue of office) is justified, if the person acts on reasonable grounds, in doing what they are required or authorized to do and in using as much force as is necessary for that purpose.",
         conditions=["the person acts on reasonable grounds",
                     "the force used is no more than is necessary for that purpose"],
         overrides=[],
         quote="is, if he acts on reasonable grounds, justified in doing what he is required or authorized to do and in using as much force as is necessary for that purpose"),
    dict(id="CC-25-3", provision="25(3)", section="25", kind="prohibition",
         actor="a person acting under s. 25(1)",
         statement="A person is not justified under s. 25(1) in using force intended or likely to cause death or grievous bodily harm, unless the person believes on reasonable grounds that it is necessary for their self-preservation or for the preservation of a person under their protection from death or grievous bodily harm. This limit is subject to subsections (4) and (5).",
         conditions=["unless the person believes on reasonable grounds that the force is necessary for self-preservation, or for the preservation of a person under their protection, from death or grievous bodily harm"],
         overrides=[
             dict(kind="subjectTo", target="25(4)",
                  words="Subject to subsections (4) and (5)",
                  note="One quoted phrase carries both edges, to (4) and to (5)."),
             dict(kind="subjectTo", target="25(5)",
                  words="Subject to subsections (4) and (5)",
                  note=""),
         ],
         quote="Subject to subsections (4) and (5), a person is not justified for the purposes of subsection (1) in using force that is intended or is likely to cause death or grievous bodily harm unless the person believes on reasonable grounds that it is necessary for the self-preservation of the person or the preservation of any one under that person’s protection from death or grievous bodily harm."),
    dict(id="CC-25-4", provision="25(4)", section="25", kind="permission",
         actor="a peace officer, and every person lawfully assisting the peace officer",
         statement="A peace officer, and every person lawfully assisting the officer, is justified in using force intended or likely to cause death or grievous bodily harm to a person to be arrested, where the five conditions in the provision all hold.",
         conditions=["the peace officer is proceeding lawfully to arrest, with or without warrant",
                     "the offence is one for which the person may be arrested without warrant",
                     "the person to be arrested takes flight to avoid arrest",
                     "the officer or assistant believes on reasonable grounds that the force is necessary to protect the officer, the assistant or any other person from imminent or future death or grievous bodily harm",
                     "the flight cannot be prevented by reasonable means in a less violent manner"],
         overrides=[],
         quote="A peace officer, and every person lawfully assisting the peace officer, is justified in using force that is intended or is likely to cause death or grievous bodily harm to a person to be arrested, if (a) the peace officer is proceeding lawfully to arrest, with or without warrant, the person to be arrested;"),
    dict(id="CC-25-5", provision="25(5)", section="25", kind="permission",
         actor="a peace officer",
         statement="A peace officer is justified in using force intended or likely to cause death or grievous bodily harm against an inmate escaping from a penitentiary, where the officer believes on reasonable grounds that an inmate poses a threat of death or grievous bodily harm and the escape cannot be prevented by reasonable means in a less violent manner.",
         conditions=["the officer believes on reasonable grounds that any of the inmates poses a threat of death or grievous bodily harm to the officer or any other person",
                     "the escape cannot be prevented by reasonable means in a less violent manner"],
         overrides=[],
         quote="A peace officer is justified in using force that is intended or is likely to cause death or grievous bodily harm against an inmate who is escaping from a penitentiary within the meaning of subsection 2(1) of the Corrections and Conditional Release Act, if (a) the peace officer believes on reasonable grounds that any of the inmates of the penitentiary poses a threat of death or grievous bodily harm to the peace officer or any other person;"),
    dict(id="CC-34-1", provision="34(1)", section="34", kind="exemption",
         actor="a person charged with an offence",
         statement="A person is not guilty of an offence if they believe on reasonable grounds that force is being used, or threatened, against them or another person, the act is done to defend or protect against that force or threat, and the act is reasonable in the circumstances. The exemption is the self-defence defence; s. 34(2)'s factor list goes to the third condition and is not separately encoded.",
         conditions=["belief on reasonable grounds that force is being used against them or another person, or that a threat of force is being made",
                     "the act is committed to defend or protect themselves or the other person from that use or threat of force",
                     "the act committed is reasonable in the circumstances"],
         overrides=[],
         quote="A person is not guilty of an offence if (a) they believe on reasonable grounds that force is being used against them or another person or that a threat of force is being made against them or another person; (b) the act that constitutes the offence is committed for the purpose of defending or protecting themselves or the other person from that use or threat of force; and (c) the act committed is reasonable in the circumstances."),
    dict(id="CC-34-3", provision="34(3)", section="34", kind="prohibition",
         actor="a person charged with an offence",
         statement="The s. 34(1) defence does not apply where the force or threat comes from a person doing something they are required or authorized by law to do in the administration or enforcement of the law, unless the accused believes on reasonable grounds that the other person is acting unlawfully.",
         conditions=["the force is used or threatened by another person for the purpose of doing something that they are required or authorized by law to do in the administration or enforcement of the law",
                     "unless the accused believes on reasonable grounds that the other person is acting unlawfully"],
         overrides=[
             dict(kind="exception", target="34(1)",
                  words="Subsection (1) does not apply if",
                  note="The exception removes the defence in the stated case; the encoded target is the defence itself."),
         ],
         quote="Subsection (1) does not apply if the force is used or threatened by another person for the purpose of doing something that they are required or authorized by law to do in the administration or enforcement of the law, unless the person who commits the act that constitutes the offence believes on reasonable grounds that the other person is acting unlawfully."),
    dict(id="CC-46-1", provision="46(1)", section="46", kind="prohibition",
         actor="every one",
         statement="Every one commits high treason who, in Canada, kills or attempts to kill Her Majesty or does her bodily harm tending to death or destruction, maims, wounds, imprisons or restrains her, levies war against Canada or does an act preparatory to it, or assists an enemy at war with Canada or armed forces against whom Canadian Forces are engaged in hostilities.",
         conditions=["the act is done in Canada"],
         overrides=[],
         quote="Every one commits high treason who, in Canada, (a) kills or attempts to kill Her Majesty, or does her any bodily harm tending to death or destruction, maims or wounds her, or imprisons or restrains her; (b) levies war against Canada or does any act preparatory thereto; or (c) assists an enemy at war with Canada, or any armed forces against whom Canadian Forces are engaged in hostilities, whether or not a state of war exists between Canada and the country whose forces they are."),
    dict(id="CC-46-2", provision="46(2)", section="46", kind="prohibition",
         actor="every one",
         statement="Every one commits treason who, in Canada, uses force or violence to overthrow the government of Canada or a province, passes military or scientific information to a foreign agent without lawful authority, conspires to commit high treason or the force offence, or forms and manifests by an overt act an intention to do those things. The quote carries the chapeau and paragraph (a); paragraphs (b) to (e) are summarised in this statement.",
         conditions=["the act is done in Canada"],
         overrides=[],
         quote="Every one commits treason who, in Canada, (a) uses force or violence for the purpose of overthrowing the government of Canada or a province;"),
    dict(id="CC-46-3", provision="46(3)", section="46", kind="prohibition",
         actor="the Act",
         statement="Notwithstanding subsections (1) and (2), a Canadian citizen or a person who owes allegiance to Her Majesty in right of Canada commits high treason, or treason, by doing anything mentioned in subsection (1) or (2) while in or out of Canada. Encoded as a prohibition, the same operative kind as ss. 46(1) and (2) with the in-Canada limit displaced: the first encoding carried it as a definition of the offences' reach, and the second reading judged that this hid an operative rule.",
         conditions=["the person is a Canadian citizen or owes allegiance to Her Majesty in right of Canada"],
         overrides=[
             dict(kind="notwithstanding", target="46(1)",
                  words="Notwithstanding subsection (1) or (2)",
                  note="One quoted phrase carries both edges, to (1) and to (2). The override displaces the in-Canada limit of the two offence provisions for the stated class of persons."),
             dict(kind="notwithstanding", target="46(2)",
                  words="Notwithstanding subsection (1) or (2)",
                  note=""),
         ],
         quote="Notwithstanding subsection (1) or (2), a Canadian citizen or a person who owes allegiance to Her Majesty in right of Canada, (a) commits high treason if, while in or out of Canada, he does anything mentioned in subsection (1); or (b) commits treason if, while in or out of Canada, he does anything mentioned in subsection (2)."),
    dict(id="CC-47-1", provision="47(1)", section="47", kind="penalty",
         actor="a court sentencing a person who commits high treason",
         statement="Every one who commits high treason is guilty of an indictable offence and shall be sentenced to imprisonment for life.",
         conditions=[],
         overrides=[],
         quote="Every one who commits high treason is guilty of an indictable offence and shall be sentenced to imprisonment for life."),
    dict(id="CC-47-3", provision="47(3)", section="47", kind="prohibition",
         actor="a court",
         statement="No person may be convicted of high treason or treason on the evidence of only one witness, unless that witness's evidence is corroborated in a material particular by evidence that implicates the accused.",
         conditions=["unless the one witness's evidence is corroborated in a material particular by evidence that implicates the accused"],
         overrides=[],
         quote="No person shall be convicted of high treason or treason on the evidence of only one witness, unless the evidence of that witness is corroborated in a material particular by evidence that implicates the accused."),
    dict(id="CC-235-1", provision="235(1)", section="235", kind="penalty",
         actor="a court sentencing a person who commits murder",
         statement="Every one who commits first degree murder or second degree murder is guilty of an indictable offence and shall be sentenced to imprisonment for life.",
         conditions=[],
         overrides=[],
         quote="Every one who commits first degree murder or second degree murder is guilty of an indictable offence and shall be sentenced to imprisonment for life."),
    dict(id="CC-264-1", provision="264(1)", section="264", kind="prohibition",
         actor="everyone",
         statement="Everyone commits the offence of criminal harassment who, with intent to harass another person, or knowing or being reckless as to whether they are harassing them, engages without lawful authority in conduct listed in subsection (2) that could reasonably be expected to cause that other person to believe that their safety, or the safety of a person known to them, is threatened.",
         conditions=["intent to harass, or knowledge or recklessness as to whether the other person is harassed",
                     "without lawful authority",
                     "conduct referred to in subsection (2) (repeated following, monitoring, repeated communication, besetting or watching, threatening conduct)",
                     "the conduct could reasonably be expected to cause the other person to believe that their safety, or the safety of anyone known to them, is threatened"],
         overrides=[],
         quote="Everyone commits an offence who, with intent to harass another person or knowing that, or being reckless as to whether, they would be harassing another person, engages without lawful authority in conduct referred to in subsection (2) if, in all the circumstances, the conduct could reasonably be expected to cause that other person to believe that the other person’s safety, or the safety of anyone known to the other person, is threatened."),
    dict(id="CC-264-3", provision="264(3)", section="264", kind="penalty",
         actor="a court sentencing a person who commits criminal harassment",
         statement="Every person who commits criminal harassment is guilty of an indictable offence and liable to imprisonment for not more than 10 years, or guilty of an offence punishable on summary conviction.",
         conditions=[],
         overrides=[],
         quote="Every person who commits an offence under this section is (a) guilty of an indictable offence and liable to imprisonment for a term of not more than 10 years; or (b) guilty of an offence punishable on summary conviction."),
    dict(id="CC-264-6", provision="264(6)", section="264", kind="definition",
         actor="the Act",
         statement="For the purposes of s. 264, and for greater certainty, a person's safety includes their psychological safety.",
         conditions=[],
         overrides=[
             dict(kind="forGreaterCertainty", target="264",
                  words="For the purposes of this section, and for greater certainty",
                  note="The clause clarifies the whole section, not one encoded provision, so the target is the section itself and is not marked encoded."),
         ],
         quote="For the purposes of this section, and for greater certainty, a person’s safety includes their psychological safety."),
    dict(id="CC-380-1", provision="380(1)", section="380", kind="prohibition",
         actor="every one",
         statement="Every one who, by deceit, falsehood or other fraudulent means, defrauds the public or any person of any property, money or valuable security or any service commits the offence of fraud; the penalty tiers are in paragraphs (1)(a) and (b), encoded separately.",
         conditions=["by deceit, falsehood or other fraudulent means",
                     "the subject-matter is property, money, a valuable security or a service"],
         overrides=[],
         quote="Every one who, by deceit, falsehood or other fraudulent means, whether or not it is a false pretence within the meaning of this Act, defrauds the public or any person, whether ascertained or not, of any property, money or valuable security or any service"),
    dict(id="CC-380-1A", provision="380(1)(a)", section="380", kind="penalty",
         actor="a court sentencing a person convicted of fraud under s. 380(1)",
         statement="Where the subject-matter of the fraud is a testamentary instrument or its value exceeds five thousand dollars, the offender is guilty of an indictable offence and liable to imprisonment for a term not exceeding fourteen years.",
         conditions=["the subject-matter is a testamentary instrument, or its value exceeds five thousand dollars"],
         overrides=[],
         quote="is guilty of an indictable offence and liable to a term of imprisonment not exceeding fourteen years, where the subject-matter of the offence is a testamentary instrument or the value of the subject-matter of the offence exceeds five thousand dollars"),
    dict(id="CC-380-1B", provision="380(1)(b)", section="380", kind="penalty",
         actor="a court sentencing a person convicted of fraud under s. 380(1)",
         statement="Where the value of the subject-matter of the fraud does not exceed five thousand dollars, the offender is guilty of an indictable offence and liable to imprisonment for a term not exceeding two years, or guilty of an offence punishable on summary conviction.",
         conditions=["the value of the subject-matter does not exceed five thousand dollars"],
         overrides=[],
         quote="(b) is guilty (i) of an indictable offence and is liable to imprisonment for a term not exceeding two years, or (ii) of an offence punishable on summary conviction, where the value of the subject-matter of the offence does not exceed five thousand dollars."),
    dict(id="CC-380-11", provision="380(1.1)", section="380", kind="penalty",
         actor="a court sentencing a person convicted on indictment of fraud under s. 380(1)",
         statement="Where a person is prosecuted on indictment and convicted of one or more s. 380(1) offences whose total subject-matter value exceeds one million dollars, the court shall impose a minimum punishment of imprisonment for a term of two years.",
         conditions=["prosecution on indictment",
                     "the total value of the subject-matter of the offences exceeds one million dollars"],
         overrides=[],
         quote="When a person is prosecuted on indictment and convicted of one or more offences referred to in subsection (1), the court that imposes the sentence shall impose a minimum punishment of imprisonment for a term of two years if the total value of the subject-matter of the offences exceeds one million dollars."),
    dict(id="CC-718", provision="718", section="718", kind="definition",
         actor="the Act",
         statement="The fundamental purpose of sentencing is to protect society and to contribute, along with crime prevention initiatives, to respect for the law and the maintenance of a just, peaceful and safe society by imposing just sanctions that have one or more of the objectives listed in paragraphs (a) to (f) (denunciation, deterrence, separation, rehabilitation, reparation, and promoting responsibility). This is a principle statement carried as a definition of the purpose; the pilot report records the strain on the typology.",
         conditions=[],
         overrides=[],
         quote="The fundamental purpose of sentencing is to protect society and to contribute, along with crime prevention initiatives, to respect for the law and the maintenance of a just, peaceful and safe society by imposing just sanctions"),
]

# ----------------------------------------------------------------
# Hand-encoded rules: Income Tax Act (I-3.3)
# Slice: ss. 2, 4, 8(1) chapeau, 9, 18(1)(a)/(b)/(h), 20(1)
# chapeau, 38(a), 104(2), 117(2), 152(1), 153(1), 163, 230(1),
# 231.1, 241, 245, 248(1) (2 terms). The s. 20(1) chapeau is the
# slice's showcase combination: a permission whose notwithstanding
# clause overrides the three encoded s. 18(1) prohibitions.
# ----------------------------------------------------------------

ITA = [
    dict(id="ITA-2-1", provision="2(1)", section="2", kind="duty",
         actor="every person resident in Canada at any time in the year",
         statement="An income tax shall be paid, as required by the Income Tax Act, on the taxable income for each taxation year of every person resident in Canada at any time in the year.",
         conditions=[],
         overrides=[],
         quote="An income tax shall be paid, as required by this Act, on the taxable income for each taxation year of every person resident in Canada at any time in the year."),
    dict(id="ITA-2-2", provision="2(2)", section="2", kind="definition",
         actor="the Act",
         statement="A taxpayer's taxable income for a taxation year is the taxpayer's income for the year plus the additions and minus the deductions permitted by Division C. A computation provision carried as a definition of the computed amount.",
         conditions=[],
         overrides=[],
         quote="The taxable income of a taxpayer for a taxation year is the taxpayer’s income for the year plus the additions and minus the deductions permitted by Division C."),
    dict(id="ITA-2-3", provision="2(3)", section="2", kind="duty",
         actor="a person who is not taxable under s. 2(1) for the year",
         statement="Where a person who is not taxable under s. 2(1) was employed in Canada, carried on a business in Canada, or disposed of a taxable Canadian property, at any time in the year or a previous year, an income tax shall be paid on the person's taxable income earned in Canada for the year, determined under Division D.",
         conditions=["the person was employed in Canada, carried on a business in Canada, or disposed of a taxable Canadian property, at any time in the year or a previous year"],
         overrides=[],
         quote="an income tax shall be paid, as required by this Act, on the person’s taxable income earned in Canada for the year determined in accordance with Division D"),
    dict(id="ITA-4-1", provision="4(1)", section="4", kind="definition",
         actor="the Act",
         statement="For the purposes of the Act, a taxpayer's income or loss for a year from a particular source, or from sources in a particular place, is computed on the assumption that the taxpayer had no income or loss except from that source or those sources, and was allowed no deductions except those reasonably regarded as wholly applicable to that source and the applicable part of other deductions. The quote carries paragraph (a)'s assumption; paragraph (b) applies the same reading where a business or an office is carried on partly in one place and partly in another.",
         conditions=["the computation assumes no income or loss except from the one source or the sources in the one place",
                     "only deductions reasonably regarded as wholly applicable to that source, and the applicable part of other deductions, are allowed in the assumption"],
         overrides=[],
         quote="a taxpayer’s income or loss for a taxation year from an office, employment, business, property or other source, or from sources in a particular place, is the taxpayer’s income or loss, as the case may be, computed in accordance with this Act on the assumption that the taxpayer had during the taxation year no income or loss except from that source or no income or loss except from those sources, as the case may be"),
    dict(id="ITA-8-1", provision="8(1)", section="8", kind="permission",
         actor="a taxpayer with income from an office or employment",
         statement="In computing a taxpayer's income for a year from an office or employment, the amounts listed in s. 8(1) may be deducted, to the extent they are wholly applicable to that source or may reasonably be regarded as applicable to it. Only the chapeau is encoded; the listed amounts (paragraphs (b) to (t); paragraph (a) is repealed) are not.",
         conditions=["the amount is listed in s. 8(1)",
                     "the amount is wholly applicable to the source, or the part deducted may reasonably be regarded as applicable to it"],
         overrides=[],
         quote="In computing a taxpayer’s income for a taxation year from an office or employment, there may be deducted such of the following amounts as are wholly applicable to that source or such part of the following amounts as may reasonably be regarded as applicable thereto"),
    dict(id="ITA-9-1", provision="9(1)", section="9", kind="definition",
         actor="the Act",
         statement="Subject to Part I, a taxpayer's income for a taxation year from a business or property is the taxpayer's profit from that business or property for the year.",
         conditions=[],
         overrides=[
             dict(kind="subjectTo", target="this Part",
                  words="Subject to this Part",
                  note="The limit aims at the whole of Part I, not at one provision."),
         ],
         quote="Subject to this Part, a taxpayer’s income for a taxation year from a business or property is the taxpayer’s profit from that business or property for the year."),
    dict(id="ITA-9-2", provision="9(2)", section="9", kind="definition",
         actor="the Act",
         statement="Subject to s. 31, a taxpayer's loss for a taxation year from a business or property is the taxpayer's loss, if any, from that source, computed by applying the Act's income-computation provisions for the source with the modifications the circumstances require.",
         conditions=[],
         overrides=[
             dict(kind="subjectTo", target="31",
                  words="Subject to section 31",
                  note="Section 31 (the restricted farm loss rule) is outside this slice, so the target is not encoded."),
         ],
         quote="Subject to section 31, a taxpayer’s loss for a taxation year from a business or property is the amount of the taxpayer’s loss, if any, for the taxation year from that source computed by applying the provisions of this Act respecting computation of income from that source with such modifications as the circumstances require."),
    dict(id="ITA-18-1A", provision="18(1)(a)", section="18", kind="prohibition",
         actor="a taxpayer computing income from a business or property",
         statement="In computing a taxpayer's income from a business or property, no deduction may be made for an outlay or expense except to the extent that it was made or incurred for the purpose of gaining or producing income from the business or property.",
         conditions=["the extent to which the outlay or expense was made or incurred to gain or produce income from the business or property remains deductible"],
         overrides=[],
         quote="an outlay or expense except to the extent that it was made or incurred by the taxpayer for the purpose of gaining or producing income from the business or property"),
    dict(id="ITA-18-1B", provision="18(1)(b)", section="18", kind="prohibition",
         actor="a taxpayer computing income from a business or property",
         statement="In computing a taxpayer's income from a business or property, no deduction may be made for an outlay, loss or replacement of capital, a payment on account of capital, or an allowance for depreciation, obsolescence or depletion, except as expressly permitted by Part I.",
         conditions=[],
         overrides=[
             dict(kind="exception", target="this Part",
                  words="except as expressly permitted by this Part",
                  note="The exception aims at every express permission in Part I; s. 20(1) is the encoded instance that overrides this prohibition by name."),
         ],
         quote="an outlay, loss or replacement of capital, a payment on account of capital or an allowance in respect of depreciation, obsolescence or depletion except as expressly permitted by this Part"),
    dict(id="ITA-18-1H", provision="18(1)(h)", section="18", kind="prohibition",
         actor="a taxpayer computing income from a business or property",
         statement="In computing a taxpayer's income from a business or property, no deduction may be made for personal or living expenses of the taxpayer, other than travel expenses incurred while away from home in the course of carrying on the business.",
         conditions=["travel expenses incurred while away from home in the course of carrying on the business are outside the prohibition"],
         overrides=[],
         quote="personal or living expenses of the taxpayer, other than travel expenses incurred by the taxpayer while away from home in the course of carrying on the taxpayer’s business"),
    dict(id="ITA-20-1", provision="20(1)", section="20", kind="permission",
         actor="a taxpayer computing income from a business or property",
         statement="Notwithstanding paragraphs 18(1)(a), (b) and (h), in computing a taxpayer's income for a year from a business or property, the amounts listed in s. 20(1) may be deducted, to the extent they are wholly applicable to that source or may reasonably be regarded as applicable to it. Only the chapeau is encoded; the listed amounts are not.",
         conditions=["the amount is listed in s. 20(1)",
                     "the amount is wholly applicable to the source, or the part deducted may reasonably be regarded as applicable to it"],
         overrides=[
             dict(kind="notwithstanding", target="18(1)(a)",
                  words="Notwithstanding paragraphs 18(1)(a), 18(1)(b) and 18(1)(h)",
                  note="One quoted phrase carries all three edges, to (a), (b) and (h)."),
             dict(kind="notwithstanding", target="18(1)(b)",
                  words="Notwithstanding paragraphs 18(1)(a), 18(1)(b) and 18(1)(h)",
                  note=""),
             dict(kind="notwithstanding", target="18(1)(h)",
                  words="Notwithstanding paragraphs 18(1)(a), 18(1)(b) and 18(1)(h)",
                  note=""),
         ],
         quote="Notwithstanding paragraphs 18(1)(a), 18(1)(b) and 18(1)(h), in computing a taxpayer’s income for a taxation year from a business or property, there may be deducted such of the following amounts as are wholly applicable to that source"),
    dict(id="ITA-38-A", provision="38(a)", section="38", kind="definition",
         actor="the Act",
         statement="Subject to paragraphs 38(a.1) to (a.3), a taxpayer's taxable capital gain for a taxation year from the disposition of any property is one half of the taxpayer's capital gain for the year from the disposition of the property.",
         conditions=[],
         overrides=[
             dict(kind="subjectTo", target="(a.1) to (a.3)",
                  words="subject to paragraphs (a.1) to (a.3)",
                  note="The zero-gain cases in paragraphs (a.1) to (a.3) are outside this slice, so the target is not encoded."),
         ],
         quote="subject to paragraphs (a.1) to (a.3), a taxpayer’s taxable capital gain for a taxation year from the disposition of any property is ½ of the taxpayer’s capital gain for the year from the disposition of the property"),
    dict(id="ITA-104-2", provision="104(2)", section="104", kind="definition",
         actor="the Act",
         statement="For the purposes of the Act, a trust is deemed to be an individual in respect of the trust property, without affecting the liability of the trustee or legal representative for their own income tax. Where there is more than one trust, substantially all of the property of the various trusts was received from one person, and the various trusts are conditioned so that the income accrues or will ultimately accrue to the same beneficiary, or group or class of beneficiaries, such of the trustees as the Minister may designate are deemed to be in respect of all the trusts an individual whose property is the property of all the trusts and whose income is the income of all the trusts. A deeming provision: the definition kind carries it, and the deeming edges record what is deemed what. The first encoding covered only the single-trust deeming; the second reading caught the omission.",
         conditions=["the deeming is in respect of the trust property",
                     "the trustee's or legal representative's own tax liability is not affected",
                     "for the multi-trust deeming: there is more than one trust, and substantially all of the property of the various trusts was received from one person",
                     "for the multi-trust deeming: the various trusts are conditioned so that the income accrues or will ultimately accrue to the same beneficiary, or group or class of beneficiaries",
                     "for the multi-trust deeming: the trustees are those the Minister designates"],
         overrides=[
             dict(kind="deeming", target="a trust, deemed an individual in respect of the trust property",
                  words="be deemed to be in respect of the trust property an individual",
                  note="A deeming edge aims at a subject matter, not at a provision, so it is never marked encoded."),
             dict(kind="deeming", target="trustees designated by the Minister, deemed a single individual in respect of all the trusts",
                  words="such of the trustees as the Minister may designate shall, for the purposes of this Act, be deemed to be in respect of all the trusts an individual whose property is the property of all the trusts and whose income is the income of all the trusts",
                  note="The subsection's second deeming: an aggregation rule for related trusts, added in the fix cycle."),
         ],
         quote="A trust shall, for the purposes of this Act, and without affecting the liability of the trustee or legal representative for that person’s own income tax, be deemed to be in respect of the trust property an individual, but where there is more than one trust and (a) substantially all of the property of the various trusts has been received from one person, and (b) the various trusts are conditioned so that the income thereof accrues or will ultimately accrue to the same beneficiary, or group or class of beneficiaries, such of the trustees as the Minister may designate shall, for the purposes of this Act, be deemed to be in respect of all the trusts an individual whose property is the property of all the trusts and whose income is the income of all the trusts."),
    dict(id="ITA-117-2", provision="117(2)", section="117", kind="definition",
         actor="the Act",
         statement="The tax payable under Part I by an individual on the amount taxable for a taxation year is computed in brackets: 14 percent of the amount taxable where it does not exceed $57,375, then 20.5 percent, 26 percent, 29 percent and 33 percent on the successive slices above the stated thresholds. A rate schedule carried as a definition of the computed tax; the quote carries the first bracket.",
         conditions=["the amounts are those determined for the taxation year in respect of the stated thresholds"],
         overrides=[],
         quote="(a) 14% of the amount taxable, if the amount taxable is equal to or less than the amount determined for the taxation year in respect of $57,375;"),
    dict(id="ITA-152-1", provision="152(1)", section="152", kind="duty",
         actor="the Minister",
         statement="The Minister shall, with all due dispatch, examine a taxpayer's return of income for a taxation year, assess the tax for the year and the interest and penalties payable, if any, and determine the amount of refund, or of tax deemed paid on account of tax payable, as the provision's paragraphs set out.",
         conditions=["with all due dispatch"],
         overrides=[],
         quote="The Minister shall, with all due dispatch, examine a taxpayer’s return of income for a taxation year, assess the tax for the year, the interest and penalties, if any, payable and determine"),
    dict(id="ITA-153-1", provision="153(1)", section="153", kind="duty",
         actor="every person paying an amount listed in s. 153(1) (salary or wages, pension benefits, retiring allowances, and the other listed payments)",
         statement="Every person paying an amount listed in s. 153(1) must deduct or withhold from the payment the amount determined in accordance with prescribed rules, and must remit that amount to the Receiver General at the prescribed time on account of the payee's tax for the year under Part I or Part XI.3, as the case may be; where at that prescribed time the person is a prescribed person, the remittance must be made to the account of the Receiver General at or through a designated financial institution. The quote carries the operative tail of the subsection; the long payment list is summarised in the actor.",
         conditions=["the amount withheld is the amount determined in accordance with prescribed rules",
                     "remittance is at the prescribed time, to the Receiver General",
                     "where the person is a prescribed person at that time, the remittance is to the account of the Receiver General at or through a designated financial institution"],
         overrides=[],
         quote="must deduct or withhold from the payment the amount determined in accordance with prescribed rules and must, at the prescribed time, remit that amount to the Receiver General on account of the payee’s tax for the year under this Part or Part XI.3, as the case may be, and, where at that prescribed time the person is a prescribed person, the remittance must be made to the account of the Receiver General at or through a designated financial institution."),
    dict(id="ITA-163-1", provision="163(1)", section="163", kind="penalty",
         actor="a person who repeatedly fails to report income",
         statement="A person is liable to a penalty where the person fails to report an amount of $500 or more required to be included in computing income in a s. 150 return for a year, had failed to report such an amount in a return for any of the three preceding years, and is not liable to a s. 163(2) penalty for the same amount; the penalty amount is set by subsection (1.1), which is not encoded.",
         conditions=["an unreported amount equal to or greater than $500 in the year's return",
                     "a failure to report an amount of $500 or more in a return for any of the three preceding taxation years",
                     "no liability to a penalty under s. 163(2) for the unreported amount"],
         overrides=[],
         quote="Every person is liable to a penalty who (a) fails to report an amount, equal to or greater than $500, required to be included in computing the person’s income in a return filed under section 150 for a taxation year"),
    dict(id="ITA-163-2", provision="163(2)", section="163", kind="penalty",
         actor="every person who makes a false statement or omission in a return",
         statement="Every person who, knowingly or under circumstances amounting to gross negligence, made or participated in, assented to or acquiesced in a false statement or omission in a return filed or made for a taxation year is liable to a penalty of the greater of $100 and 50 percent of the total of the amounts computed under paragraphs (2)(a) to (i), which measure the tax and benefit understatements attributable to the false statement or omission.",
         conditions=["the false statement or omission was made knowingly, or under circumstances amounting to gross negligence",
                     "the penalty is the greater of $100 and 50 percent of the paragraph (2)(a) to (i) total"],
         overrides=[],
         quote="is liable to a penalty of the greater of $100 and 50% of the total of"),
    dict(id="ITA-230-1", provision="230(1)", section="230", kind="duty",
         actor="every person carrying on business, and every person required by or under the Act to pay or collect taxes or other amounts",
         statement="Every person carrying on business, and every person required by or under the Act to pay or collect taxes or other amounts, shall keep records and books of account, including an annual inventory kept in the prescribed manner, at their place of business or residence in Canada or at a place designated by the Minister, in the form and with the information that will enable the taxes payable, and the amounts that should have been deducted, withheld or collected, to be determined.",
         conditions=["records are kept at the person's place of business or residence in Canada, or at a place the Minister designates",
                     "in the form and with the information that enables the taxes and amounts to be determined"],
         overrides=[],
         quote="Every person carrying on business and every person who is required, by or pursuant to this Act, to pay or collect taxes or other amounts shall keep records and books of account"),
    dict(id="ITA-231-1", provision="231.1(1)", section="231.1", kind="power",
         actor="an authorized person",
         statement="An authorized person may, at all reasonable times, for any purpose related to the administration or enforcement of the Act, inspect, audit or examine documents of a taxpayer or any other person that may be relevant to obligations or entitlements under the Act, examine property and processes, enter premises (subject to the dwelling-house limit encoded at 231.1(1)(c)), and require assistance and answers, as paragraphs (a) to (e) set out. The quote carries paragraph (a).",
         conditions=["at all reasonable times",
                     "for a purpose related to the administration or enforcement of the Act"],
         overrides=[],
         quote="An authorized person may, at all reasonable times, for any purpose related to the administration or enforcement of this Act, (a) inspect, audit or examine any document, including books and records, of a taxpayer or any other person that may be relevant in determining the obligations or entitlements of the taxpayer or any other person under this Act;"),
    dict(id="ITA-231-1C", provision="231.1(1)(c)", section="231.1", kind="prohibition",
         actor="an authorized person",
         statement="Where the premises or place is a dwelling-house, an authorized person may enter it without the occupant's consent only under the authority of a warrant under s. 231.1(3). The prohibition limits the entry power in the same paragraph that grants it.",
         conditions=["entry without the occupant's consent only under a s. 231.1(3) warrant"],
         overrides=[
             dict(kind="exception", target="231.1(1)",
                  words="except that, if the premises or place is a dwelling-house",
                  note="The exception is written inside paragraph (1)(c) itself; the edge points at the parent power rule."),
         ],
         quote="except that, if the premises or place is a dwelling-house, the authorized person may enter the dwelling-house without the consent of the occupant only under the authority of a warrant under subsection (3)"),
    dict(id="ITA-241-1", provision="241(1)", section="241", kind="prohibition",
         actor="an official or other representative of a government entity",
         statement="Except as authorized by s. 241, no official or other representative of a government entity may knowingly provide or allow access to taxpayer information, or knowingly use it otherwise than in the course of the administration or enforcement of the Income Tax Act, the Canada Pension Plan or the Employment Insurance Act, or for the purpose for which it was provided under s. 241.",
         conditions=["knowingly, in each branch of the prohibition"],
         overrides=[
             dict(kind="exception", target="241(3)",
                  words="Except as authorized by this section",
                  note="The authorizing words aim at the whole section; several subsections authorize communications. Subsection (3) is the encoded instance; the others are outside this slice."),
         ],
         quote="Except as authorized by this section, no official or other representative of a government entity shall (a) knowingly provide, or knowingly allow to be provided, to any person any taxpayer information;"),
    dict(id="ITA-241-2", provision="241(2)", section="241", kind="prohibition",
         actor="an official or other representative of a government entity",
         statement="Notwithstanding any other Act of Parliament or other law, no official or other representative of a government entity may be required, in connection with any legal proceedings, to give or produce evidence relating to taxpayer information.",
         conditions=[],
         overrides=[
             dict(kind="notwithstanding", target="any other Act of Parliament or other law",
                  words="Notwithstanding any other Act of Parliament or other law",
                  note="The override aims at every other law, so no single encoded target exists."),
         ],
         quote="Notwithstanding any other Act of Parliament or other law, no official or other representative of a government entity shall be required, in connection with any legal proceedings, to give or produce evidence relating to any taxpayer information."),
    dict(id="ITA-241-3", provision="241(3)", section="241", kind="exemption",
         actor="the Act",
         statement="Subsections 241(1) and 241(2) do not apply in respect of criminal proceedings commenced under an Act of Parliament, or legal proceedings relating to the administration or enforcement of the Income Tax Act, the Canada Pension Plan, the Employment Insurance Act, or any other Act of Parliament or law of a province that provides for the imposition or collection of a tax or duty.",
         conditions=["criminal proceedings commenced by the laying of an information or the preferring of an indictment under an Act of Parliament, or legal proceedings relating to the administration or enforcement of the Income Tax Act, the Canada Pension Plan, the Employment Insurance Act, or any other Act of Parliament or law of a province that provides for the imposition or collection of a tax or duty"],
         overrides=[
             dict(kind="exception", target="241(1)",
                  words="Subsections 241(1) and 241(2) do not apply",
                  note="One quoted phrase carries both edges, to (1) and to (2)."),
             dict(kind="exception", target="241(2)",
                  words="Subsections 241(1) and 241(2) do not apply",
                  note=""),
         ],
         quote="Subsections 241(1) and 241(2) do not apply in respect of (a) criminal proceedings, either by indictment or on summary conviction, that have been commenced by the laying of an information or the preferring of an indictment, under an Act of Parliament; or (b) any legal proceedings relating to the administration or enforcement of this Act, the Canada Pension Plan or the Employment Insurance Act"),
    dict(id="ITA-245-1TB", provision="245(1)", section="245", kind="definition",
         actor="the Act",
         statement="In s. 245, “tax benefit” means a reduction, avoidance or deferral of tax or another amount payable under the Act (including by reason of a tax treaty), an increase in a refund, or a change to an amount that could later produce such an effect. The quote carries paragraph (a).",
         conditions=[],
         overrides=[],
         quote="tax benefit means (a) a reduction, avoidance or deferral of tax or other amount payable under this Act"),
    dict(id="ITA-245-1TR", provision="245(1)", section="245", kind="definition",
         actor="the Act",
         statement="In s. 245, “transaction” includes an arrangement or event.",
         conditions=[],
         overrides=[],
         quote="transaction includes an arrangement or event"),
    dict(id="ITA-245-2", provision="245(2)", section="245", kind="duty",
         actor="the person determining tax consequences under the Act (in practice, the Minister and the courts)",
         statement="Where a transaction is an avoidance transaction, the tax consequences to a person shall be determined as is reasonable in the circumstances in order to deny a tax benefit that, but for s. 245, would result directly or indirectly from the transaction or from a series of transactions that includes it. The duty is the general anti-avoidance rule's operative direction; its application is gated by s. 245(4), and the gate edge is encoded on ITA-245-4, where its words are. The provision does not use a notwithstanding formula: its override of the benefit the other provisions would give is functional, and the encoding records only the gate the text states.",
         conditions=["the transaction is an avoidance transaction within s. 245(3)",
                     "the s. 245(4) misuse-or-abuse gate is satisfied"],
         overrides=[],
         quote="Where a transaction is an avoidance transaction, the tax consequences to a person shall be determined as is reasonable in the circumstances in order to deny a tax benefit that, but for this section, would result, directly or indirectly, from that transaction or from a series of transactions that includes that transaction."),
    dict(id="ITA-245-3", provision="245(3)", section="245", kind="definition",
         actor="the Act",
         statement="A transaction is an avoidance transaction if, but for s. 245, it would result directly or indirectly in a tax benefit, or it is part of a series of transactions that would; this is so unless it may reasonably be considered that obtaining the tax benefit is not one of the main purposes of the transaction.",
         conditions=["unless it may reasonably be considered that obtaining the tax benefit is not one of the main purposes of undertaking or arranging the transaction"],
         overrides=[],
         quote="Unless it may reasonably be considered that obtaining the tax benefit is not one of the main purposes for undertaking or arranging a transaction, the transaction is an avoidance transaction if the transaction (a) but for this section, would result, directly or indirectly, in a tax benefit; or (b) is part of a series of transactions, which series, but for this section, would result, directly or indirectly, in a tax benefit"),
    dict(id="ITA-245-4", provision="245(4)", section="245", kind="definition",
         actor="the Act",
         statement="Subsection 245(2) applies to a transaction only if it may reasonably be considered that the transaction would, if the Act were read without reference to s. 245, result directly or indirectly in a misuse of the provisions of any one or more of the Income Tax Act, the Income Tax Regulations, the Income Tax Application Rules, a tax treaty, or any other enactment relevant in computing tax or another amount under the Act, or would result directly or indirectly in an abuse having regard to those provisions, other than s. 245 itself, read as a whole. This is the application gate for the general anti-avoidance rule. The seven-kind typology has no gate kind: the first encoding carried the provision as an exemption, which invented an exempt class, and the second reading caught that. It is carried here as a definition, of the reach of s. 245(2), by the same convention as the scope provisions at CC-8-1 and CC-8-2; the strain is recorded in the pilot report.",
         conditions=["a misuse of one or more of the listed provisions, or an abuse of those provisions, other than s. 245 itself, read as a whole, may reasonably be considered to result"],
         overrides=[
             dict(kind="subjectTo", target="245(2)",
                  words="Subsection (2) applies to a transaction only if",
                  note="The gate edge sits on the provision whose words state it: s. 245(4) makes the operation of s. 245(2) conditional. The first encoding put this edge on ITA-245-2 with these same words, where they do not appear; the second reading caught the mis-siting."),
         ],
         quote="Subsection (2) applies to a transaction only if it may reasonably be considered that the transaction (a) would, if this Act were read without reference to this section, result directly or indirectly in a misuse of the provisions of any one or more of (i) this Act, (ii) the Income Tax Regulations , (iii) the Income Tax Application Rules , (iv) a tax treaty, or (v) any other enactment that is relevant in computing tax or any other amount payable by or refundable to a person under this Act or in determining any amount that is relevant for the purposes of that computation; or (b) would result directly or indirectly in an abuse having regard to those provisions, other than this section, read as a whole."),
    dict(id="ITA-248-TP", provision="248(1)", section="248", kind="definition",
         actor="the Act",
         statement="In the Income Tax Act, “taxpayer” includes any person whether or not liable to pay tax.",
         conditions=[],
         overrides=[],
         quote="taxpayer includes any person whether or not liable to pay tax"),
    dict(id="ITA-248-TCG", provision="248(1)", section="248", kind="definition",
         actor="the Act",
         statement="In the Income Tax Act, “taxable capital gain” has the meaning assigned by s. 38, encoded at ITA-38-A: one half of the capital gain, subject to the zero-gain cases. A definition by cross-reference; the encoding records the reference in this statement rather than as an override edge, since nothing is overridden.",
         conditions=[],
         overrides=[],
         quote="taxable capital gain has the meaning assigned by section 38"),
]

# ----------------------------------------------------------------
# Checker and renderer
# ----------------------------------------------------------------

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


KINDS = {"duty", "prohibition", "permission", "power", "definition",
         "penalty", "exemption"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty",
          "exception", "deeming"}

COMBOS = {
    "C-46": [
        ("CC-25-3", "25(4)", "subjectTo"),
        ("CC-25-3", "25(5)", "subjectTo"),
        ("CC-34-3", "34(1)", "exception"),
        ("CC-46-3", "46(1)", "notwithstanding"),
        ("CC-46-3", "46(2)", "notwithstanding"),
    ],
    "I-3.3": [
        ("ITA-20-1", "18(1)(a)", "notwithstanding"),
        ("ITA-20-1", "18(1)(b)", "notwithstanding"),
        ("ITA-20-1", "18(1)(h)", "notwithstanding"),
        ("ITA-241-3", "241(1)", "exception"),
        ("ITA-241-3", "241(2)", "exception"),
        ("ITA-245-4", "245(2)", "subjectTo"),
        ("ITA-231-1C", "231.1(1)", "exception"),
    ],
}


def render(chapter, rules, labels, combos, path, title):
    lines = []
    lines.append("-- Generated by tools/rules_pilot.py from its "
                 "hand-encoded rule data. Do not edit by hand.")
    lines.append(f"-- {title}: F6 rules-layer pilot slice.")
    lines.append("import CaLaw.Rules")
    lines.append("")
    lines.append("set_option maxRecDepth 8192")
    lines.append("set_option maxHeartbeats 0")
    lines.append("")
    lines.append("open CaLaw.Rules")
    lines.append("")
    lines.append(f"def sectionLabels : List String := "
                 f"[{', '.join(lean_str(x) for x in labels)}]")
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
        lines.append(f"    quote := {lean_str(r['quote'])} }}")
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
    for i, (rid, target, kind) in enumerate(combos):
        lines.append(f"theorem combo_{i + 1} : edgeExists rules "
                     f"{lean_str(rid)} {lean_str(target)} .{kind} "
                     f"= true := by decide")
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return len(lines)


def main():
    cache = json.load(open(CACHE))
    acts = {inst["chapter"]: inst for inst in cache["en-acts"]}
    failures = []
    out = {}
    for chapter, rules, fname, title in (
            ("C-46", CC, "CriminalCode.lean",
             "Criminal Code (C-46)"),
            ("I-3.3", ITA, "IncomeTaxAct.lean",
             "Income Tax Act (I-3.3)")):
        inst = acts[chapter]
        labels = [s["label"] for s in inst["sections"]
                  if s["ctx"] == "body"]
        texts = section_texts(os.path.join(XML_DIR, inst["file"]))
        provisions = {r["provision"] for r in rules}
        ids = [r["id"] for r in rules]
        if len(ids) != len(set(ids)):
            failures.append(f"{chapter}: duplicate rule ids")
        for r in rules:
            if r["kind"] not in KINDS:
                failures.append(f"{r['id']}: bad kind {r['kind']}")
            if r["section"] not in labels:
                failures.append(
                    f"{r['id']}: section {r['section']} not in the "
                    f"structural layer for {chapter}")
            text = texts.get(r["section"])
            if text is None:
                failures.append(
                    f"{r['id']}: no XML text for section "
                    f"{r['section']}")
                continue
            if r["quote"] not in text:
                failures.append(
                    f"{r['id']}: quote is not a verbatim substring "
                    f"of s. {r['section']} text")
            for o in r["overrides"]:
                if o["kind"] not in OKINDS:
                    failures.append(
                        f"{r['id']}: bad override kind {o['kind']}")
                if o["words"] not in text:
                    failures.append(
                        f"{r['id']}: override words for target "
                        f"{o['target']} not a verbatim substring of "
                        f"s. {r['section']} text")
                o["targetEncoded"] = o["target"] in provisions
        path = os.path.join(ROOT, "Rules", fname)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        render(chapter, rules, labels, COMBOS[chapter], path, title)
        out[chapter] = rules
        print(f"{chapter}: {len(rules)} rules, "
              f"{sum(len(r['overrides']) for r in rules)} override "
              f"edges, rendered {fname}")
    with open(os.path.join(ROOT, "results", "f6-rules.json"),
              "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    if failures:
        print(f"\n{len(failures)} CHECK FAILURES:")
        for x in failures:
            print(" -", x)
        sys.exit(1)
    print("all quote, override-words and section checks pass")


if __name__ == "__main__":
    main()
