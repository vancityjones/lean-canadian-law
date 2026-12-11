# Verification run: pilot-cc, anthropic/claude-fable-5-2, 2026-12-09

Raw verdicts: [anthropic-claude-fable-5-2-2026-12-09.json](anthropic-claude-fable-5-2-2026-12-09.json)

## Run

- **Block:** pilot-cc (Rules pilot slice, Criminal Code). Statement hash stmt-6334193b. Repo at fb9d8ec.
- **Role:** lawyer agent, independent verification run. It judged; it did not draft and did not fix.
- **Layer:** second-reading. The registry does not record which model family drafted this block, so the run cannot be shown to be cross-family and is labelled accordingly. If the drafter was not an Anthropic model, this is a cross-family judging.
- **Model family and version:** Anthropic, anthropic/claude-fable-5-2, via Claude Code, one agent, one sitting.
- **Date:** 2026-12-09.
- **Source version:** Criminal Code (C-46) as consolidated to 2026-07-18 (lims:pit-date 2026-07-18, lims:current-date 2026-07-21), English and French, from the justicecanada/laws-lois-xml snapshot 855cdfc (2026-11-16). The block's registry entry records no source version, so there was nothing to match against; the pin is this run's. All 32 quotes and all 14 edge-word strings verify against this text.
- **Scope:** 32 of 32 rules, 256 of 256 fields, each judged against the full provision text in English and French. The pilot record has no amounts, formula or defLinks field; those three were judged against what docs/rule-shape.md and docs/lawyer-agent.md ask of a prose rule (amounts carried in the statement or conditions; definitions linked or named as gaps).

## Mechanical layers

Layer 0, re-run, clean:

```
python3 tools/rules_pilot.py
  C-46: 32 rules, 14 override edges, rendered CriminalCode.lean
  all quote, override-words and section checks pass
lake build CaLaw
  Build completed successfully (10 jobs).
lake env lean Rules/CriminalCode.lean
  (exit 0, no output)
grep -rnE '\bsorry\b|native_decide' CaLaw Rules --include='*.lean'
  (no match)
python3 tools/check_golden.py --committed-only
  GOLDEN CHECK PASSED (committed-only)
python3 tools/check_counts.py
  COUNTS CHECK PASSED
```

Override edges: 14 total, 5 resolved inside the block, 9 marked unencoded.

One staleness note. The committed Rules/CriminalCode.lean is not what tools/rules_pilot.py renders today. The rule data is identical; only the sectionLabels list differs: the committed file carries 7 combined labels ("157 and 158", "594 to 596", "614 to 619", "636 and 637", "668 and 669", "672.65 and 672.66", "796 and 797") where a fresh render carries the 19 split labels. Rules/IncomeTaxAct.lean carries a stray label "“85" in the same way. No slice section is affected and the kernel theorems pass on both forms. The re-rendered files are not part of this change.

Layer 1, accounting: no artifact of record for this block. It has no accounting vars file and its registry entry records no accounting run. An exploratory tools/accounting.py run over a scratch copy of the 32 rules raised one item:

```
CC-380-11 [defLinks/D1] defined term 'indictment' is used in the provision text but its definition (CC-2-IND) is not linked
accounting: 32 rules, 1 unaccounted items
```

It is returned as raised, under CC-380-11 defLinks, and not re-decided. docs/lawyer-agent.md step 2 says to stop on unaccounted items; docs/judge-prompt.md step 3 says to include them as accounting-layer findings and judge. The item comes from a field the pilot record does not have, on a block with no Layer 1 of record, so this run followed the judge prompt. A reader who holds to step 2 should treat the verdicts as provisional on that item.

Layer 2, goldens: no golden fact pattern touches a pilot-cc rule, and the block has no formulas. The only numeric thresholds are the s. 380 value tiers, checked by hand at the boundary (exactly 5,000 dollars falls to paragraph (b); exactly 1,000,000 dollars does not trigger the s. 380(1.1) minimum; the encoding has both right).

## Findings

231 ok, 3 wrong, 17 missing, 5 contestable of 256 fields (9.8 percent raw, nothing adjudicated). 21 of 32 rules carry at least one non-ok field; 10 carry one outside defLinks. All 41 anchor quotes were checked mechanically as verbatim substrings of the official text.

| Field | ok | wrong | missing | contestable |
|---|---|---|---|---|
| kind | 30 | 0 | 0 | 2 |
| actor | 31 | 1 | 0 | 0 |
| statement | 28 | 2 | 0 | 2 |
| conditions | 31 | 0 | 1 | 0 |
| amounts | 32 | 0 | 0 | 0 |
| formula | 32 | 0 | 0 | 0 |
| overrides | 30 | 0 | 1 | 1 |
| defLinks | 17 | 0 | 15 | 0 |

### Defects outside defLinks (5 fields)

- **CC-46-2 statement, wrong (omitted limit, omitted branch).** The statement says it summarises paragraphs (b) to (e). It drops the limit that confines paragraph (b), "that he knows or ought to know may be used by that state for a purpose prejudicial to the safety or defence of Canada", and no condition carries it. It also drops paragraph (e)'s conspiracy branch, "conspires with any person to do anything mentioned in paragraph (b)".
- **CC-25-3 overrides, missing (pattern 18).** No edge from s. 25(3) to s. 25(1), though the limiting words sit in s. 25(3) and name it: "a person is not justified for the purposes of subsection (1) in using force that is intended or is likely to cause death or grievous bodily harm". CC-25-1 is encoded, so the edge would resolve. The block draws this edge for the parallel carve-out in s. 34(3).
- **CC-21-2 conditions, missing (missing main condition).** The conditions omit the triggering event: "any one of them, in carrying out the common purpose, commits an offence".
- **CC-46-3 actor, wrong.** The actor is still "the Act", the definition-rule convention, after the fix cycle moved the kind to prohibition. The text names who bears the rule: "a Canadian citizen or a person who owes allegiance to Her Majesty in right of Canada".
- **CC-9 statement, wrong (over-compressed paraphrase, low severity).** Paragraph (c) is given as an offence under "a law"; the text says "an Act or ordinance".

### Contestable (5 fields)

- **CC-47-3 statement, escalated.** English: "No person shall be convicted of high treason or treason on the evidence of only one witness". French: "Nul ne peut être déclaré coupable de haute trahison sur la déposition d’un seul témoin". The French corroboration rule does not name treason. The statement follows the English.
- **CC-22-3 statement, escalated.** English "counsel includes procure, solicit or incite" is open; French "conseiller s’entend d’amener et d’inciter, et conseil s’entend de l’encouragement visant à amener ou à inciter" is closed in form, with two verbs and a second defined term.
- **CC-22-1 overrides.** A concessive clause about facts ("notwithstanding that the offence was committed in a way different from that which was counselled"; French "même si") is carried as a notwithstanding edge. The French uses "Nonobstant" for the true overrides in ss. 9 and 46(3). Three comparable "whether or not" clauses elsewhere in the block get no edge.
- **CC-34-3 kind.** "Subsection (1) does not apply if" fixes when another provision applies. Pattern 13 and docs/rule-shape.md carry such a provision as a definition of the gated rule's reach; the block carries it as a prohibition.
- **CC-8-3 kind.** Section 8(2) ("continues in force in the province") is a definition under the scope convention; s. 8(3) ("continues in force and applies in respect of proceedings for an offence") is a permission.

### defLinks (15 fields, one class)

The pilot record has no defLinks field and the block names no definition gaps. These 15 are one structural class (pattern 17 at block level), not 15 independent errors.

- Target already encoded in the slice (3): CC-22-1 to CC-22-3 ("counsels"); CC-264-1 to CC-264-6 ("safety"); CC-380-11 to CC-2-IND ("indictment"), as raised by the accounting layer.
- Section 2 definition used, unencoded, unnamed (12): CC-2-MV (railway equipment), CC-2-IND (count), CC-9 (Act, justice, provincial court judge), CC-25-1 (peace officer, public officer), CC-25-3 (bodily harm), CC-25-4 (peace officer, bodily harm), CC-25-5 (peace officer, bodily harm, and penitentiary by reference to the Corrections and Conditional Release Act), CC-46-1 (bodily harm, Canadian Forces), CC-46-2 (military), CC-380-1 (property, valuable security), CC-380-1A (testamentary instrument), CC-718 (offender, victim).

### Block-level findings and gap calls

- **B1.** The registry entry does not show what "done" requires: an empty verifications array, no source version, no accounting or golden record. The pilot's second reading sampled 10 of the block's 32 rules on 4 fields, so 22 rules had no recorded second reading before this run.
- **B2.** The definition closure is neither encoded nor named (the defLinks class above).
- **B3.** Gap call: s. 2's "every one, person and owner, and similar expressions, include Her Majesty and an organization" reaches nearly every rule and is neither encoded nor named. Recorded once, not per rule.
- **B4.** Gap call: ss. 22(2), 25(2), 46(4), 47(2), 47(4), 235(2), 264(4), 264(5) and 380(2) sit inside the 14 listed sections and are neither encoded nor named. Inside the slice this leaves treason without a penalty rule and the two life sentences unmarked as minimum punishments.
- **B5.** Irrelevance clauses are treated two ways (CC-22-1 against CC-46-1 and CC-380-1).
- **B6.** The Layer 0 staleness note above.
- Per-rule gap calls: s. 730 (CC-9); the classification of murder (CC-235-1); the Corrections and Conditional Release Act s. 2(1) (CC-25-5); the meaning of false pretence (CC-380-1); the meaning of "province" (CC-8-2).

## Against prior runs

No run is recorded in the registry for this block. The pilot's own sampled second reading (results/f6-summary.json) reports 20 of 20 after its fix cycle, 10 of them Criminal Code rules, on kind, statement, conditions and overrides. This run disagrees on 3 of those 40 fields: CC-9 statement, CC-25-3 overrides, CC-34-3 kind. The CC-46-3 actor defect is on a sampled rule in a field that reading did not judge. Every other non-ok verdict outside defLinks is on a rule the sample did not include.

## Not checked

- Case law. The packet carries no case extracts. Mental elements, "reasonable grounds", the "ought to have known" limbs of ss. 21(2) and 46(2)(b), and the resolution of both bilingual escalations need it.
- Guidance divergence. No guidance was in the packet and none was used.
- Provisions outside the closure: s. 730; the classification of murder in Part VIII; Part XXIII; the meaning of false pretence; the Corrections and Conditional Release Act s. 2(1); the Yukon Act, Northwest Territories Act and Nunavut Act; general interpretation legislation.
- Versions after the pinned date (lims:pit-date 2026-07-18).

The French version was checked for every rule.

## Bottom line

The mechanical checks hold and most of the slice reads true against the text: 231 of 256 fields ok, and no number, comparator or quote is wrong. Five fields on five rules carry real defects outside defLinks, the heaviest being CC-46-2's statement and CC-25-3's missing edge. Five more are contestable, two of them genuine English and French divergences that need adjudication. The definition closure is absent across the block as one structural class. The block's "done" status rests on a 10-rule sample; this run is the first reading of the other 22 rules.
