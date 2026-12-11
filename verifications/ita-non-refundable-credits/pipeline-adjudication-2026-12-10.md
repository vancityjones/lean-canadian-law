# ita-non-refundable-credits: Layer 1 and comparator adjudication, Dec 10, 2026

Block: Non-refundable credits (Income Tax Act ss. 118 to 118.95, with the s. 117.1 indexation rule).
Source version: Income Tax Act as consolidated 2026-10-30 (lims point-in-time date 2026-06-18), from the src-data/laws-lois-xml snapshot held in the repo tree.
Claim issue: #63.

The accounting and comparator tools have no adjudication mechanism: they print every flag they find and exit 1 while any remains, and the filed artifacts keep the raw flags. The house practice (ita-sred, verifications/ita-sred/second-reading-2026-12-10.md) is to fix the encoding where a flag is a real gap and to record each remaining flag, with its reason, in the block's verification record and its registry entry. This file is that record. Artifacts: accounting-2026-12-10.json and comparators-2026-12-10.json in this folder, regenerated after the fixes below.

## Counts

| Check | Before (chunk 4) | After (chunk 5) |
| --- | --- | --- |
| Accounting, T1 | 46 | 5 |
| Accounting, T3 | 1 | 0 |
| Accounting, T4 | 2 | 0 |
| Accounting, N1 | 9 | 2 |
| Accounting, D1 | 118 | 89 |
| Accounting total | 176 | 96 (101 after second-reading fix pass B, see the last section) |
| Comparators (EN 13, FR 16) | 29 | 29 |

Rules 192 to 194; override edges 57 to 92 (37 to 38 resolved inside the block, 20 to 54 marked unencoded); typed formulas 50 to 51.

## Fixed in the encoding

- T3 and T4 on ITA-118.1-13.2. The "amount, if any" floor is stated in paragraph (b)(ii) (the gift is worth not more than the amount, if any, by which the unreduced value exceeds the reduced value), not in paragraph (a), whose reduction states no floor. The subsection is now split: ITA-118.1-13.2-A (paragraph (a), typed fmvOther - nqsFmv, no floor, as the text) and ITA-118.1-13.2-B2 (paragraph (b)(ii), typed as the excess of fmvOther over fmvOther - nqsFmv, so the stated floor is encoded), with the parent carrying the conditions and edges. The T3 gap was real: subsection (13.2)(b) operates "for the purposes of subsection (13)" and says "paragraph (13)(b) does not apply in respect of the gift"; the parent now carries deeming edges to 118.1(13) and an exception edge to 118.1(13)(b) (resolved inside the block, to ITA-118.1-13-B).
- T4 on ITA-118.1-26. The "amount, if any, by which" floor is in paragraph (c)(ii), already typed as an excess on ITA-118.1-26-C2; the parent had no formula and its statement omitted the floor words. The statement now carries them and names ITA-118.1-26-C2.
- T1 on 24 rules: every "deemed" sentence in ss. 118.1(4), (5.2), (6), (7.1), (8), (9), (10), (10.4), (13), (13)(b), (13)(c), (13.2), (13.3), (14), (15), (16), (17), (24)(a), (26) with its paragraphs (c)(i) and (c)(ii), (29) and s. 118.61(4) now has a deeming edge whose words are the statute's own and whose target is the provision whose operation the deeming changes (see T1_EDGES in tools/rules_ita-non-refundable-credits.py). Deeming edges are never resolved inside the block by the generator, so they count as marked unencoded.
- D1, definitions used inside the section that defines them (29 flags fixed). Links added where the encoded provision text uses the term: "individual" (ITA-118.04-1-INDIV) on the six s. 118.04 rules; "eligible period" on ITA-118.04-1-DWELL and -QREL; "eligible dwelling" on ITA-118.04-2; "qualifying subscription expense" on ITA-118.02-5; "eligible search and rescue organization" on ss. 118.06(2) and 118.07(2), (3) (s. 118.07(1) applies in s. 118.07 and s. 118.06); "total charitable, cultural and ecological gifts" on ss. 118.1(13), (13)(b), (13)(c), (21); "total gifts" on ITA-118.1-1-TG (to the death branch it points to); "nonqualifying security" (ITA-118.1-18) on ss. 118.1(13)(b), (13)(c), (13.1), (13.2), (13.3), (14), (14.1), (16) and (24)(a).
- N1 on ITA-117.1-2 (7 flags). The $300, $625,000, $2,500, $14,000, $1,395, $2,403 and $720 are the amounts of s. 117.1(2) paragraphs (a), (c), (n), (p), (q) and (r), which index amounts in provisions outside this block. The statement now names each as a specified amount that is not relied on and not encoded.
- ITA-118.02-1-QSE and ITA-118.04-1-DWELL now record their 1/2 in amounts (see N1 below).

## Adjudicated, no change

Accounting, T1 (5 left after chunk 5; 3 after fix pass B):

- ITA-118.4-1-E, "in the absence of": a counterfactual inside a limit on the time counted for feeding oneself (the time that would not have been necessary absent a dietary restriction or regime). It displaces no other provision.
- ITA-118.1-5.1, "deemed by subsection (5.2)": a reference, in the gate's own condition, to the deeming made by s. 118.1(5.2); that deeming is encoded on ITA-118.1-5.2 with its edge.
- ITA-118.1-10.5, the last certificate "is deemed to replace" the preceding ones: the certificates are those issued under the subsection itself, so no other provision is displaced (the matching rule in (10.4), which replaces determinations made under (10.3), has its edge).
- ITA-118.1-19, "if subparagraph (i) does not apply": the branch selector between subparagraphs (c)(i) and (c)(ii) of the excepted-gift test; a condition, not an override.
- ITA-118.5-1.2, "amount, if any, deemed to have been paid ... under subsection 122.91(1)": the deeming belongs to s. 122.91(1), outside the block; here it only describes the variable b.

Accounting, N1 (2 left): the 1/2 in ITA-118.02-1-QSE (half the amount actually paid) and the 1/2 hectare in ITA-118.04-1-DWELL. Both are recorded in the rules' amounts and conditions. The tool reads an amounts entry as two integers and a prose "1/2" as two integers, so it cannot match the fraction 1/2; the same limitation was adjudicated on ita-sred (s. 37(8) and paragraph 127(9)(e.2)).

Accounting, D1 (89 left after chunk 5; 96 after fix pass B):

- 88 flags (95 after fix pass B) on the defined term "individual". Its only definition in the block, ITA-118.04-1-INDIV, comes from s. 118.04(1), which opens "The following definitions apply in this section": "individual does not include a trust" applies in s. 118.04 alone. The 88 flagged rules are in other sections (ss. 118, 118.02, 118.05, 118.06, 118.07, 118.1, 118.2, 118.3, 118.4, 118.5, 118.6, 118.61, 118.62, 118.91, 118.94, 118.95), where that definition does not apply, so linking it would widen it beyond the scope the statute gives it. Neither tool has a scoped-definition mechanism: the term list is built from every DefinedTermEn in the block with no scope test. The house practice for a term whose scope the tool cannot see is adjudication, recorded here. A maintainer fix would be for extract_terms to read the opening words of the enclosing subsection ("apply in this section") and match the term only inside that section.
- 1 flag, ITA-118.02-2, on "digital news subscription": the match is the section's marginal note ("digital news subscription tax credit"), which is not enacted text; the body uses "qualifying subscription expense", which the rule links.

Comparators (29, all direction-checked by hand against the English and French text):

- ITA-118-1.1 (EN and FR): 12,298 is a plain subtraction (F - G, where G is the value of A), not an excess; 1 is the "lesser of 1 and (H - I)/J", a non-dollar amount the tool does not match; 177,882 is the "first dollar amount" of paragraph 117(2)(d) by reference, and the excess node encodes the nil branch of E.
- ITA-118.04-3 (EN and FR): the text is a x (b - $1,000), a plain subtraction with no "amount, if any" language; the encoded sub is right. A negative result is floored by s. 257, not by this subsection.
- ITA-118.2-2-B1, -B1-DEATH, -L5 (EN C1 and C2, FR): "to the extent that the total of amounts so paid does not exceed $10,000 (or $20,000 if the individual dies in the year)" and "does not exceed $2,000" state limits; the tool reads "exceed" as an excess base. They are encoded as caps (lesser). The $20,000 sits in a parenthetical alternative, and the French text uses "ne dépasse pas", which the FR tables do not recognise.
- ITA-118.3-1-U18 (EN and FR): "the amount, if any, by which (A) the total ... exceeds (B) $2,050"; the paragraph label (B) sits between "exceeds" and the amount, so the matcher misses it. The encoding is excess($3,500, excess(careAmt, $2,050)), as the text nests it.
- ITA-118.1-3 (EN 253,414; FR 200, 253,414) and ITA-118.1-3-TRUST (FR 200): 253,414 is the "first dollar amount ... referred to in paragraph 117(2)(e)" by reference, with the excess of the amount taxable over it as the text states. The French cap and excess phrases ("le moins élevé de 200 $ et", "l'excédent éventuel ... sur 200 $") are not in the FR phrase tables; each reads as the formula does.
- ITA-118-2 (FR) 25,921: "l'excédent éventuel du revenu ... sur 25 921 $"; text separated from the phrase by a clause the matcher does not skip.
- ITA-118.2-1 and -F (FR) 1,813: "1 813 $ ou, si elle est moins élevée, ..." is the lesser of $1,813 and 3 percent of income, as encoded.
- ITA-118.5-1-C (C2) 100: "if those fees exceeds $100" is a condition for the whole of the fees, not an amount above $100; the formula (14 percent of the fees) takes the fees and the threshold is a recorded condition and amount.
- ITA-118.1-23 (C3): the text says "the amount by which the property's fair market value exceeds the total", without "if any"; the excess node floors at nil, the natural reading of "the amount by which X exceeds Y".

## Interpretations recorded as uncertain

- ITA-118.2-2-L5, the $2,000 moving-expense limit, is stated as "if the total of the expenses claimed ... does not exceed $2,000"; it is encoded as a cap on the claim, not as a condition that denies the whole claim above $2,000.
- ITA-118.1-23(b) is floored at nil although the text has no "if any".

## Not checked

French per-rule verdicts (comparators ran in French; accounting is English only), case law, guidance divergence, provisions outside the closure, versions after the pinned date.

## After the second reading, fix pass B (sittings 4 to 6; fix pass A is commit 7cde302)

Re-run after fix pass B (194 rules, 131 override edges, 53 typed formulas): accounting 101 unaccounted (D1 96, T1 3, N1 2), comparators 53 formula rules and 29 unaccounted, boundary suite 159 theorems.

- T1: ITA-118.1-5.1 and ITA-118.1-10.5 are no longer flagged. The first now has its gate edge; the second now has a deeming edge on "the last certificate is deemed to replace all preceding certificates". The three left are ITA-118.4-1-E, ITA-118.1-19 and ITA-118.5-1.2, adjudicated above.
- D1: seven more flags on "individual", the same adjudicated class (scope of s. 118.04(1) only). They are on ITA-118.1-1-TCG, -TCUL, -TECO, -TG, -TG-DEATH, -18 and -19, which now carry the actor "the Act" (term definitions); the tool treats a rule with that actor as a definition scope and then finds "individual" in the text. Same reason, same adjudication: s. 118.1 is outside s. 118.04, so the link is not added.
- Comparators: 53 formula rules (ITA-118.91-B1 and ITA-118.95-A now carry the s. 118.91 and s. 118.95 caps, which the statute states for both paragraphs); no new flag, 29 unaccounted unchanged.

## After the second reading, fix pass C (re-reading of the changed rules; fix pass B is commit 8ebecd7)

Re-run after fix pass C (194 rules, 133 override edges: 62 resolved inside the block, 71 marked unencoded; 53 typed formulas): accounting 101 unaccounted (D1 96, T1 3, N1 2), comparators 53 formula rules and 29 unaccounted, boundary suite 159 theorems. No formula changed, so no new boundary case and no new golden case. Two edges were added by splitting the two deemings of ss. 118.1(13)(b) (on ITA-118.1-13 and ITA-118.1-13-B) into one edge each. The accounting and comparator counts, and the adjudications above, are unchanged.

## After fix pass E (third re-reading)

Re-run after fix pass E (194 rules, 134 override edges: 62 resolved inside the block, 72 marked unencoded; 53 typed formulas): accounting 101 unaccounted, comparators 53 formula rules and 29 unaccounted, boundary suite 159 theorems, all unchanged; the accounting, comparator and boundary files regenerate with the same content. One edge was added: forGreaterCertainty on ITA-118.2-2-L ("excluding, for greater certainty, the provision of emotional support", target the specific tasks of (l)(i)(A)(I), targetEncoded false), as ITA-118.4-1-D does. No formula changed, so no new boundary case and no new golden case; the greater-of computations of 118.1(7.1) are stated in the rule and not typed. The adjudications above are unchanged. The ITA-118.2-2-L overrides adjudication of pass C (no edge) is withdrawn.
