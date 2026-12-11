# ita-non-refundable-credits: verification record, Dec 10, 2026

Block: Non-refundable credits (Income Tax Act ss. 118 to 118.95, with the s. 117.1 indexation rule).
Source version: Income Tax Act, Justice Canada XML (I-3.3, English and French), lims point-in-time date (pit-date) 2026-06-18, lims current-date 2026-10-29, from the src-data/laws-lois-xml snapshot held in the repo tree.
Claim issue: #63. Statement hash: stmt-9d9d4f57.

## Layer 0 to 2 pipeline (after fix pass E)

- Block checker (python3 tools/rules_ita-non-refundable-credits.py): "I-3.3 ita-non-refundable-credits: 194 rules (135 definitions), 134 override edges (62 resolved inside the block, 72 marked unencoded), 39 combination theorems" and "all quote, override-words and section checks pass".
- lake build CaLaw: "Build completed successfully (30 jobs)". The slice, the properties file (29 theorems) and the boundary suite each compile clean under lake env lean.
- Slice theorems: 150, all proved by decide: 6 structural (ids, sections, provisions, quotes, overrides, definition links), 39 combination theorems on override edges, 85 golden cases, 20 amount-interaction theorems (combo_ names).
- Layer 1 accounting (tools/accounting.py, EN XML): "accounting: 194 rules, 101 unaccounted items", all adjudicated in pipeline-adjudication-2026-12-10.md (95 D1 on the term "individual", defined for s. 118.04 only; 1 D1 marginal-note artifact; 3 T1 ordinary phrases and references; 2 N1 fraction limitations). Artifact: accounting-2026-12-10.json (regenerated after pass D; unchanged in content).
- Comparator accounting (tools/comparators.py, EN and FR XML): "comparator accounting: 53 formula rules, 29 unaccounted items" (13 EN, 16 FR), all adjudicated with directions hand-verified in both languages. Artifact: comparators-2026-12-10.json.
- Boundary suite (tools/boundary.py): "boundary suite: 159 theorems over 53 formula rules", evaluates clean. The generator prints 6 notes: 4 comparator nodes no generated case discriminates (ITA-118-1.1 sub 12298 at two nodes, ITA-118.04-3 sub 1000, ITA-118.2-2-L7 lesser 5000: suite gaps, reported not hidden) and 2 flips value-inert on its random sample (ITA-118.1-3 and ITA-118.1-3-TRUST excess 200).
- Properties (CaLaw/Rules/NonRefundableCreditsProperties.lean): proved over the full input range, as in the registry note; the s. 118.2, 118.1 and gift-credit claims are checked at golden points and not lifted.
- check_golden.py --committed-only: "GOLDEN CHECK PASSED (committed-only)". check_counts.py: "COUNTS CHECK PASSED". grep for sorry and native_decide under CaLaw/: no hits.

## Layer 3: first reading (6 sittings, fresh readers, draft data only)

All 194 rules read, 1940 fields judged (10 per rule: id/provision, kind, actor, statement, conditions, overrides, quote, formula, amounts, defLinks). Counts by sitting, from the sittings' per-rule lines and summaries (rules, fields, ok, wrong / missing / contestable):

| Sitting | Rules | Fields | ok | wrong | missing | contestable |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 33 | 330 | 310 | 1 | 11 | 8 |
| 2 | 33 | 330 | 319 | 0 | 7 | 4 (5 listed, see below) |
| 3 | 33 | 330 | 300 | 4 | 10 | 16 |
| 4 | 33 | 330 | 291 | 17 | 9 | 13 |
| 5 | 33 | 330 | 304 | 4 | 14 | 8 |
| 6 | 29 | 290 | 269 | 3 | 14 | 4 |
| Total | 194 | 1940 | 1793 | 29 | 65 | 54 |

147 fields carry a non-ok verdict (29 + 65 + 54 = 148 entries: ITA-118.2-2-L defLinks is listed by sitting 2 as both missing and contestable). Two internal slips in the filed sittings, corrected here: sitting 5's summary says 32 rules, 320 fields, 294 ok, but the file reads 33 rules with 304 ok and 26 non-ok (its own wrong, missing and contestable counts, 4, 14 and 8, are right); sitting 2's contestable list names 5 items, one of which is the L defLinks entry also counted as missing.

The substance, by class: sitting 4's 15 wrong actor verdicts on definition-kind rules were one convention point (descriptive actors on definition-kind rules against "the Act"), and its 7 contestable scope statements in s. 118.4(1) another; defLinks was the largest weakness in sittings 2 and 3 (missing "prolonged" and cross-referenced paragraph links, surplus links); dropped operative phrases (error-pattern 16) in conditions and statements across ss. 118.1, 118.5 and 118.91 to 118.95; missing override edges on gates and deemings (pattern 18). Every wrong and missing verdict was fixed or adjudicated against the statute text.

## Layer 3: fix passes A to D

Each fix pass re-read the statute (English; French where the verdict turned on it) before deciding S (sustained, encoding changed) or A (adjudicated, not changed, one-line statute-grounded reason). Logs: sr/fixlog-A.md to fixlog-D.md in the run record.

| Pass | Inputs | Verdicts | Sustained | Adjudicated | Notes |
| --- | --- | --- | --- | --- | --- |
| A | sittings 1 to 3 | 62 raw findings | 47 | 19 | 66 log lines; 4 splits of one verdict into a sustained and an adjudicated part |
| B | sittings 4 to 6 | 86 | 67 | 17 | plus 2 split (ITA-118.91-B2 and ITA-118.95-B overrides: edges to 118.3 sustained, 118(10) direction adjudicated) |
| C | re-reading 1 (83 rules) | 36 | 26 | 9 | plus 1 split (ITA-118.1-11 kind) |
| D | re-reading 2 (23 rules) | 15 | 11 | 4 | see below |
| E | re-reading 3 (7 rules and the patient link table) | 9 (5 missing fields, 2 contestable, 2 unlinked rules) | 7 | 2 | see below |

Pass A and B together cover the 148 first-reading entries (62 + 86). Pass D, in brief: the TCUL surplus link to total charitable gifts removed and "at the time the gift is made" restored; "from the qualified donee" restored in ITA-118.1-22; "to the individual immediately before the particular time" restored in ITA-118.1-24-A; five of the seven ITA-118.1-7.1 deeming edges retargeted from 118.1(7) to subject matters in words; the surplus links on ITA-118.1-5.1 removed; the designator wording of ITA-118.6-1-DEI corrected; the French divergence of 118.2(2)(l)(I) recorded; "patient" linked to ITA-118.2-2-A from every paragraph of 118.2(2) that uses it (36 rules, links only); ITA-118.2-2.1 moved from exemption to definition (decision below). Adjudicated in pass D: ITA-118.4-1-C1 and ITA-118.6-1-DEI conditions (English followed, French recorded, shared meaning escalated), ITA-118.1-11 kind (duty kept, French "peut" recorded), ITA-118.1-13 overrides (the (5) interplay is carried by the subjectTo edge on ITA-118.1-5; "but for this subsection" is not an override trigger).

Pass E, in brief: 118.2(2)(l) conditions now carry the facility scope of (iii) (a school, institution or other facility that trains, in the handling of such animals, individuals so impaired) and (ii) "including food and veterinary care"; a forGreaterCertainty edge added on "excluding, for greater certainty, the provision of emotional support" (reconsidered against ITA-118.4-1-D, pass C's no-edge adjudication withdrawn); ITA-118.1-7.1 statement carries the (b) precondition (fair market value exceeds the cost amount); ITA-118.1-22 branch (c)(ii) carries "by the individual" and "to the qualified donee"; ITA-118.2-2.2 and ITA-118.2-3B linked to ITA-118.2-2-A. Adjudicated in pass E: ITA-118.1-1-TCUL link to the gate ITA-118.1-5.1 (defLinks accept definition-kind rules only; the gate is named in the statement and a condition) and the ITA-118.1-7.1 formula (the greater-of computations are stated in the rule, not typed: several distinct deemed amounts, no model of cost amount or advantage, one formula slot).

Kind decision for the 118.2(2.1), (2.2), (2.21) pair: all three are kind definition. (2.2) and (2.21) deem amounts into medical expenses; (2.1) is their mirror ("do not include"): a scope provision that fixes what the medical expenses of (2) include. It lifts no charge or duty, so it is not an exemption; it does not say "shall not be included" as 118.2(3)(b) does (a prohibition), so it is not a prohibition; the finished ita-sred block carries "expenditures ... do not include" (37(8), 37(9), 37(9.1)) as definition.

## Layer 3: re-readings of the changed rules (fresh readers)

- Re-reading 1 (after passes A and B): 83 changed rules in three sittings (28, 28, 27), 830 fields judged; 36 non-ok (5 wrong, 6 missing, 25 contestable). Pass C fixed or adjudicated all 36.
- Re-reading 2 (after pass C): 23 rules (22 rules changed in pass C plus ITA-118.2-2.1, flagged unread in the pass C log), 230 fields judged; 215 ok, 15 non-ok (1 wrong, 4 missing, 10 contestable); 12 rules all ok. Pass D fixed or adjudicated all 15.
- Re-reading 3 (after pass D): the 7 rules whose content changed in pass D (ITA-118.2-2-L, 118.2-2.1, 118.1-1-TCUL, 118.1-7.1, 118.1-22, 118.1-24-A, 118.6-1-DEI) plus a link table of every rule whose text uses "patient" against ITA-118.2-2-A: 70 fields judged; 63 ok, 0 wrong, 5 missing, 2 contestable; the 38 linked patient rules were all warranted with no surplus link, and 2 unlinked rules (ITA-118.2-2.2, ITA-118.2-3B) needed one. Pass E fixed or adjudicated all of them (fixlog-E).
- Final re-reading of the pass E changes: not run. Pass E changed 6 rules (ITA-118.2-2-L, 118.2-2.2, 118.2-3B, 118.1-1-TCUL, 118.1-7.1, 118.1-22); they were verified by the checker, the kernel and the regenerated Layer 1 and 2 artifacts, but no independent reader has judged them.

All readers were Claude Sonnet 5.5 (claude-sonnet-5-5), the same family as the drafting and fixing workers, and are labelled same-family: they cannot close the block alone.

## Escalations left open

Decided in the encoding (the reading taken is disclosed in the rule), still the user's or Layer 6's call:

1. ITA-118-1.1, 118(1.1) against 118(4)(a.2): whether "income for the year" in H is income as if no paragraph 20(1)(ww) deduction. Both readings are recorded; (a.2) is held by claim #60.
2. ITA-118.06-1, English against French: the English exclusion of a person who "serves in a paid capacity" against the narrower French "autrement qu'à titre de volontaire". English followed.
3. ITA-118.1-9, English "commuted" against French "fasse régulièrement la navette". English followed (same for ITA-118.6-1-DEI paragraph (c)).
4. ITA-118.4-1-C1, English "adaptive functioning" against French "l'apprentissage fonctionnel à l'indépendance". English followed; the list is inclusive.
5. ITA-118.1-11 kind: English "shall be made" (duty) against French "le ministre peut établir" (power). Duty kept; becomes power if the shared-meaning rule prefers the French.
6. ITA-118.6-1-DEI: the French narrowing in paragraph (c), as item 3.
7. Rule-shape against error-patterns: docs/rule-shape.md carries a gate as a definition and calls applicationGate an error, while docs/error-patterns.md (pattern on the GAAR gate) and CaLaw/Rules.lean accept the kind; the block uses applicationGate on 118.1 gates, with subjectTo edges on the gate (the ita-sred block recorded the same disagreement).
8. The accounting tool has no scoped definitions: 95 of its 101 unaccounted items are the term "individual", defined for s. 118.04 only ("The following definitions apply in this section"); the tool cannot see that, so they are adjudicated by hand.

Also recorded: ITA-118.2-2-L French (I) names only the individual (English the patient); ITA-118.2-3B(b)(ii) patient against spouse or dependant (neutral because of (iii)); ITA-118.1-1-TCUL "29(3)(b)" against French "29(3)". The actor convention for s. 118.1 definition-kind rules (descriptive actors, as the CWB and SR&ED blocks) and the gate-edge convention (seven gates edged) are conventions, not findings.

## Layer 4: cross-family judge

NOT RUN; waived. Reason: no model of a different family than the drafter was available in the drafting session. All readers were Claude Sonnet 5.5, the same family as the drafter, and are labelled same-family. Any contributor can run a cross-family judge per docs/verification.md, and a run from another family is the one the registry most needs for this block. Until then the block cannot be marked done on this record.

## Not checked

- French version: the readers compared English and French on the passages named in each sitting, and spot-read the rest; no complete per-rule shared-meaning (Daoust) pass was run. Comparator accounting did run on the French text.
- Case law (for example "all or substantially all of the time", "inordinate amount of time", "severe and prolonged").
- Guidance divergence (no CRA position consulted).
- Provisions outside the closure: s. 248(1) terms (qualified donee, eligible amount, graduated rate estate, advantage, cost amount, appropriate percentage), 248(28), 248(31), 251, 251.1, 146.01(1), 70(3), 110.1, 152, 49(3), the Cultural Property Export and Import Act, the Reimbursement Related to Assisted Human Reproduction Regulations and the other Regulations named by 118.2(2); read only for the words quoted here.
- Named cross-block gaps held by claim #60 (ita-seniors-families), not encoded: 118(1)(b.1), (d), (e), the infirm-dependant supplements in 118(1)(a)(ii) and (b)(iv), 118(3), (4), (5), (5.1), (6), (7), (8), (8.1), (9.1), 118.01, 118.041, 118.7, 118.8, 118.81, 118.9, s. 60.03.
- Versions after the pinned date (2026-06-18).
- Independent judgment of the pass E changes (no final re-reading).
- Golden cases and boundary suites were not seen by the readers; the formulas were judged against the text only, and boundary behaviour was verified by the generated suite, not by the readers.

## Reviewer of record

Roles and models, all Anthropic Claude: stage 1 notes (definition closure, golden cases): Claude Haiku 5.5; encoding and fix passes A to D: Claude Sonnet 5.5 workers; second readers and re-readers: Claude Sonnet 5.5 (claude-sonnet-5-5), same-family; orchestrator: Claude Sonnet 5.5. Date 2026-12-10. No credential is recorded in this file.
