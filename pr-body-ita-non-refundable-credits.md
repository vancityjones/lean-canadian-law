# Rules block ita-non-refundable-credits: non-refundable credits (ITA ss. 118 to 118.95)

Closes #63.

## Block

- Block ID: ita-non-refundable-credits
- Steward run record: none (a single drafting run with separate reader agents; the reading record is verifications/ita-non-refundable-credits/second-reading-2026-12-10.md)
- Claim issue: #63 (statement hash stmt-9d9d4f57)
- Act and provisions covered: Income Tax Act (I-3.3) ss. 118(1)(a), (b), (c), (1.1), (2), (10), (11), 118.02 to 118.07 (not 118.041), 118.1 (gifts), 118.2 (medical expenses), 118.3 (disability amount, supplement, transfer), 118.4, 118.5 (tuition, textbook, education), 118.6, 118.61, 118.62, 118.91 to 118.95 (part-year residents, ordering, separate returns, non-residents, bankruptcy), and the s. 117.1 indexation rule
- Slice file and data file: CaLaw/Rules/NonRefundableCredits.lean and tools/rules_ita-non-refundable-credits.py (with CaLaw/Rules/NonRefundableCreditsProperties.lean and tests/boundary/BoundaryNonRefundableCredits.lean)
- Source version: Income Tax Act, Justice Canada XML, lims point-in-time date 2026-06-18, current-date 2026-10-29, English and French

## Evidence fields

- Block ID: ita-non-refundable-credits
- Claim issue: #63
- Rules count: 194
- Defined terms encoded as their own rules: 135 definition-kind rules (this includes the computation, deeming and scope provisions the block carries as definition, for example ITA-118.2-2.1, (2.2) and (2.21))
- Override edges: 134 total / 62 resolved inside the block / 72 marked unencoded
- Typed formulas: 53; combination theorems: 39
- Second reading corrections, by field: see "Second reading" below
- Golden case results: 85 golden theorems and 20 amount-interaction theorems in the slice, all proved by decide; boundary suite 159 theorems over 53 formula rules, passing; properties file 29 theorems
- Checker and kernel output lines: see "Checks" below
- Definition closure size: 40 closure rows named at stage 1; 15 encoded in the block, 2 in earlier slices, 23 named as gaps (list below)
- Statement hash: stmt-9d9d4f57

## Counts

- Rules encoded: 194
- Defined terms encoded as their own rules: 135 definition-kind rules
- Override edges: total 134 / resolved inside the block 62 / marked unencoded 72 (the unencoded edges are deemings, edges to provisions outside the block, and edges to subject matter in words)
- Combination theorems in the slice: 39

## Definition closure

- Terms the block's provisions use (count): 40 closure rows, from the stage 1 table (docs/drafts/ita-non-refundable-credits-stage1.md, local draft, not committed); the rule count has since grown, and the Layer 1 accounting re-checks the closure on the final text.
- Of those, encoded in this block / encoded in an earlier slice / named here as gaps: 15 / 2 (amount taxable in ITA-117-2; child in ITA-252-1-CHILD) / 23.
- Gaps (terms used but not encoded, and anything else knowingly left out, with the reason):
  - Defined in the Act, not encoded here (12): appropriate percentage, highest individual percentage, spouse or common-law partner, common-law partner and partnership, individual (the s. 248(1) definition; the s. 118.04(1) definition applies in that section only and is encoded), self-contained domestic establishment, resident in Canada (s. 250), related (s. 251), taxation year (s. 249), bankrupt, qualified donee, eligible amount (s. 248(1) and 248(31)). Their meaning is outside the slice; the rules name them and the closure accounting records the unlinked uses.
  - Not defined in the Act or defined outside it (10): first dollar amount (a reference to paragraphs 117(2)(d) and (e), carried as an input), gift, medical practitioner and hospital and nursing home and attendant (ordinary meaning), qualifying home (s. 146.01(1)), educational institution in Canada, student loan, the Canadian Cultural Property Export Review Board and the designation under s. 32(2) of the Cultural Property Export and Import Act, the Minister of Employment and Social Development, the Canada Student Loans Act and the Canada Student Financial Assistance Act, and dependent by reason of infirmity, married person, income for the year and fees for tuition (ordinary meaning).
  - Held by claim #60 (ita-seniors-families), named cross-block gaps, not re-encoded: dependant (s. 118(6)); 118(1)(b.1), (d), (e), the infirm-dependant supplements in 118(1)(a)(ii) and (b)(iv), 118(3), (4), (5), (5.1), (6), (7), (8), (8.1), (9.1), 118.01, 118.041, 118.7, 118.8, 118.81, 118.9, s. 60.03.
  - Left out for want of spec machinery: the s. 118.92 ordering (an ordered condition list, no sequencing model); the apportionment tests of ss. 118.91 and 118.95 and the all-or-substantially-all test of s. 118.94 (judgments, typed only as caps where the statute states one); Consumer Price Index rounding in s. 117.1(3) and the indexation of s. 117(2) amounts (cpiFactor is an input); aggregation over a variable set of gifts and dependants (inputs). No spec machinery was invented.

## Second reading

The second reading ran as separate runs from the drafting run (fresh reader agents, judging only), against the full provision text in English and French, field by field. All readers were Claude Sonnet 5.5, the same family as the drafter: the reading is same-family and cannot close the block alone.

- First reading: 6 sittings, 194 of 194 rules, 1940 fields. 1793 ok; 147 non-ok fields: 29 wrong, 65 missing, 54 contestable (148 entries: one field is listed as both missing and contestable).
- Corrections by field (fix-log lines naming each field, passes A to D, sustained and adjudicated together; a line naming two fields counts for both): defLinks 43, overrides 44, conditions 42, statement 40, actor 20, kind 11, amounts 4, formula 4, quote 0. Readers' verdicts by field are in the sittings' summaries; the kind field includes 118.2(3)(b) (exemption to prohibition) and 118.2(2.1) (exemption to definition), 118.02(4) (saving to definition).
- Fix passes: A (sittings 1 to 3): 62 findings, 47 sustained, 19 adjudicated; B (sittings 4 to 6): 86, 67 sustained, 17 adjudicated, 2 split; C (re-reading 1): 36, 26 sustained, 9 adjudicated, 1 split; D (re-reading 2): 15, 11 sustained, 4 adjudicated.
- Rules right on every field before the fix cycle: counts per sitting are in the record; per rule, the sittings report 22 of 33 all-ok in sitting 2 and 15 of 33 in sitting 5; the other sittings give field counts only, so a block-wide figure is not stated here.
- Corrected rules re-judged after the fix cycle: yes for passes A and B (83 changed rules, 830 fields, 36 non-ok, then 23 rules, 230 fields, 15 non-ok, 12 rules all ok). Pass D: its 44 changed rules (7 in content, 37 in links only) were re-read (7 rules and the patient link table, 70 fields: 0 wrong, 5 missing, 2 contestable). No for pass E: its 6 changed rules (118.2(2)(l), (2.2), (3)(b), 118.1(1) total cultural gifts, 118.1(7.1), 118.1(22)) have had the checker, the kernel and the regenerated pipeline, but no independent reader.
- Golden cases (written before drafting): 85 golden theorems in the slice, each proved by decide with exact fractions, covering the credits: basic personal amount (with the phase-out), age, spouse or common-law partner and dependant amounts, employment, medical expenses (threshold, dependants, the $10,000 and $20,000 attendant caps), disability (adult, under 18, transfer), charitable gifts (first $200, the top band, total-gifts limits, options, returned property, non-qualifying securities, an ecological servitude, the top-up credit), tuition, exam, carry-forward and transfer, student loan interest, the news subscription, renovation, home buyer, firefighter, search and rescue, training, moving and van credits, the part-year, separate-return and bankruptcy caps, and the length of the s. 118.92 ordering. All pass (check_golden.py --committed-only).
- Worked fact patterns: the hand-computed stage 1 patterns G1 (income 30,000), G2 (income 215,648) and FP1 (income 40,000) are among the 85, each with the basic personal amount and the credit; all pass.
- Layer 4 cross-family judge: not run, waived (no model of a different family than the drafter was available in the drafting session; any contributor can run one per docs/verification.md).

## Checks (paste the output lines)

- [x] `python3 tools/rules_ita-non-refundable-credits.py`: "I-3.3 ita-non-refundable-credits: 194 rules (135 definitions), 134 override edges (62 resolved inside the block, 72 marked unencoded), 39 combination theorems" and "all quote, override-words and section checks pass"
- [x] `lake build CaLaw`: "Build completed successfully (30 jobs)"
- [x] `lake env lean CaLaw/Rules/NonRefundableCredits.lean`: exits clean (also the properties file and tests/boundary/BoundaryNonRefundableCredits.lean)
- [x] `grep -rnE 'sorry|native_decide' CaLaw/`: no hits
- [x] `python3 tools/check_golden.py --committed-only`: "GOLDEN CHECK PASSED (committed-only): every committed-file golden expectation reproduced (0 fault(s) moved to the table class, listed above)"
- [x] `python3 tools/check_counts.py`: "COUNTS CHECK PASSED: counts.json agrees with every recountable CSV (sections, subdivisions and tombstones exist only in counts.json and are unchecked here)"
- Layer 1 accounting: "accounting: 194 rules, 101 unaccounted items", all adjudicated (95 on the term individual, defined for s. 118.04 only)
- Comparator accounting: "comparator accounting: 53 formula rules, 29 unaccounted items", all adjudicated with directions hand-verified in English and French
- Boundary suite: "boundary suite: 159 theorems over 53 formula rules", passing

## Registry

- [x] docs/rules-blocks.json updated for this block (notes, definitions count 135, and the second-reading verification entry labelled same-family). Status is not changed to done: no cross-family run exists.

## Anything strained or marked

- Kinds that strained: applicationGate on the s. 118.1 gates (5.1, 22, 25 and others), each with a subjectTo edge on the gate; docs/rule-shape.md carries a gate as a definition and calls applicationGate an error while docs/error-patterns.md and CaLaw/Rules.lean accept it. ITA-118.2-2.1 ("do not include") is kind definition, with the mirror (2.2) and (2.21); 118.2(3)(b) ("shall not be included") is a prohibition.
- English and French divergences resolved by following the English and recording the French in the rule: 118.06-1 (paid capacity against "autrement qu'à titre de volontaire"), 118.1-9 and 118.6-1-DEI (commuted against regular commuting), 118.4(1)(c.1)(x) (adaptive functioning against l'apprentissage fonctionnel à l'indépendance), 118.2(2)(l)(I), 118.1-1-TCUL (29(3)(b) against 29(3)); 118.1-11 follows the English duty ("shall be made") against the French power ("peut").
- Open escalations: 118(1.1) against 118(4)(a.2) (reach of "income for the year"; held by #60); the shared-meaning questions above; the duty or power kind of 118.1(11).
- Unencoded edges: 72 of 134 are deemings or edges to provisions outside the block; none is marked resolved without a target in the block.
- Meaning outside the statute book: Consumer Price Index factors (input), certificates and designations under external Acts (inputs), and the 40-row closure list above.

## Limits (honest)

- Same-family only: every reader was Claude Sonnet 5.5, as the drafter. Same-family judges are measurably lenient (docs/verification.md); this record is evidence of consistency, not independent assurance. Layer 4 was not run.
- The fix pass E changes have not been independently re-read (6 rules: a forGreaterCertainty edge on 118.2(2)(l), the facility wording of (l)(iii), two links to ITA-118.2-2-A, the (b) precondition in 118.1(7.1), and the intention-to-the-qualified-donee wording in 118.1(22)). The 118.1(7.1) greater-of computations are stated, not typed, and the total cultural gifts definition names the gate 118.1(5.1) without a link, as defLinks accept definition-kind rules only.
- The French text was read on named passages, not as a full per-rule shared-meaning pass.
- The accounting tool cannot read scoped definitions, so 95 of its 101 items were adjudicated by hand.
- Case law and CRA guidance were not consulted; provisions outside the closure were read only for the words quoted.
- Boundary suite has four comparator nodes no generated case discriminates (ITA-118-1.1 sub 12298 at two nodes, ITA-118.04-3 sub 1000, ITA-118.2-2-L7 lesser 5000), reported by the generator; properties are proved for the caps, carry-forward, basic personal amount and tuition credits, and the gift, medical and top-up credits are checked at golden points only.
- The stage 1 closure table is a local draft (docs/drafts is not committed), so the closure counts above cannot be re-derived from the PR alone.
- Spec machinery gaps (sequencing, apportionment, CPI rounding, aggregation) are marked unencoded, not worked around.
