# pilot-ita, Anthropic Claude (claude-opus-5-5), 2026-12-09

- **Block:** pilot-ita (Rules pilot slice, Income Tax Act), 31 rules from results/f6-rules.json
- **Run:** lawyer agent per docs/lawyer-agent.md, three blind sittings of about ten rules each, run in parallel. Each sitting saw only its packets, the provision texts and the three docs (lawyer-agent, rule-shape, error-patterns); none saw another sitting's verdicts or any earlier record of this block.
- **Model family and version:** Anthropic Claude, claude-opus-5-5
- **Same family as the drafter?** Unknown. The registry records the pilot's writer as "project maintainers (F6 pilot)" with no model family. If the pilot was drafted by a Claude model, this run is a same-family second reading, not a cross-family judgement, and it does not take the block off the judgement queue. It is filed as layer second-reading for that reason.
- **Source version:** Income Tax Act as consolidated 2026-10-30 (lims current-date 2026-10-29, point-in-time date 2026-06-18), Justice Canada XML snapshot 855cdfc (Laws Site Update 2026-11-16), English and French.

## Scope

31 rules × 8 fields = 248 field verdicts (kind, actor, statement, conditions, amounts, formula, overrides, defLinks). The pilot's record shape has no amounts, formula or defLinks fields; for those, a rule was judged "missing" only where its own encoded scope needs the field.

## Mechanical layers

- `python3 tools/rules_pilot.py`: "all quote, override-words and section checks pass".
- `lake env lean Rules/IncomeTaxAct.lean`: exits clean.
- `python3 tools/check_golden.py --committed-only` and `tools/check_counts.py`: pass.
- `tools/accounting.py` over the 31 rules: 52 unaccounted items (D1 19, N1 16, T1 15, T4 2). Most sit in paragraphs that chapeau-only rules (ITA-8-1, ITA-20-1) mark as not encoded, or flag the missing "taxpayer" link. They are copied into each rule's verdict as accounting-layer findings and not re-decided. The judges found two probable accounting blind spots: ITA-18-1B and ITA-245-4 use defined terms the tool did not flag, and the tool's term list lacks "avoidance transaction".
- Regeneration drift, outside the rules: running tools/rules_pilot.py against today's source rewrites `sectionLabels` in Rules/IncomeTaxAct.lean and Rules/CriminalCode.lean. The committed I-3.3 list carries a stray label `“85` between "142.7" and "143" that a fresh parse does not produce. This run did not commit the regenerated files.

## Findings

Rules right on every field: 5 of 31 (ITA-163-1, ITA-230-1, ITA-231-1C, ITA-245-1TR, ITA-248-TP).

| Field | ok | wrong | missing | contestable |
|---|---|---|---|---|
| kind | 31 | | | |
| actor | 30 | 1 | | |
| statement | 23 | 8 | | |
| conditions | 27 | 2 | 1 | 1 |
| amounts | 30 | | 1 | |
| formula | 28 | | 3 | |
| overrides | 30 | | | 1 |
| defLinks | 7 | | 24 | |

Most defLinks verdicts are the class the pilot's shape could not carry (pattern: unlinked "taxpayer", ITA-248-TP). Read apart from that class, the substantive defects in fields the pilot did carry are 11 wrong, 1 missing and 2 contestable:

- **ITA-163-2** statement and conditions: the penalty base is 50% of paragraphs (2)(a) to (i), not (a) to (g); "(h) the amount, if any, by which" and "(i)" follow. The (a)-to-(g) range is s. 163(1.1)'s. Formula missing: every paragraph is a floored difference ("the amount, if any, by which"), carried nowhere.
- **ITA-8-1** statement: the marked gap says paragraphs "(b) to (s)" are not encoded; s. 8(1) runs to "(t) if the taxpayer is an eligible tradesperson".
- **ITA-117-2** statement: the year limit "For taxation years after 2024" is taken from the marginal note, which is not enacted text; the thresholds $114,750, $177,882 and $253,414 are not carried (amounts and formula missing).
- **ITA-18-1A** conditions: the income-earning part "remains deductible"; paragraph (a) only lifts its own prohibition and permits nothing.
- **ITA-153-1** conditions missing: the carve-outs written into the payment list ((a)(i) s. 212(5.1) amounts, (a)(ii) qualifying non-resident employer payments, the (g) exclusions, the FHSA condition) are neither stated nor marked as omitted.
- **ITA-241-1** statement: drops paragraph (a)'s "knowingly allow to be provided", and s. 241(11), which reads "this Act" to include the Federal-Provincial Fiscal Arrangements Act. **ITA-241-3** statement: the same s. 241(11) omission.
- **ITA-241-2** actor: the official is the protected party ("no official ... shall be required"); the norm binds whoever would compel the evidence.
- **ITA-245-1TB** statement: "a change to an amount" drops "preservation" from paragraph (c), the joint test in (c) and the treaty inclusion in (b).
- **ITA-245-4** statement: subparagraph (v) loses "or in determining any amount that is relevant for the purposes of that computation".
- **ITA-248-TCG** statement: calls s. 38(a.1) to (a.3) "the zero-gain cases"; (a.3) is a cap ("is equal to the lesser of").

## Escalations (2)

1. **ITA-231-1 conditions:** the English purpose is "for any purpose related to the administration or enforcement of this Act"; the French chapeau reads "pour l’application et l’exécution de la présente loi". Is the shared meaning narrower than the encoded condition?
2. **ITA-241-1 overrides:** is s. 241(3) the right target of "Except as authorized by this section"? Reading A: (3) lifts the prohibition for listed proceedings, so it is an authorization. Reading B: the words aim at the "may provide" subsections ((3.1), (3.2), (4) onward); (3) is a disapplication that ITA-241-3's own edge carries, so the target should be "this section", marked not encoded.

## Gap calls

48 in all, each with what is missing, where it lives and which fields it limits (raw file). The main ones: s. 241(10) definitions and s. 241(11); s. 9(3); s. 104(1) "trust"; s. 153(6) definitions; s. 163(1.1), (2.1), (3), (4); s. 117(2.1) and s. 117.1 indexation; s. 245(4.1) to (8); ss. 4(2), 4(3), 8(2); "tax treaty", "tax consequences", "series of transactions" (s. 248(10)).

## Bilingual pass

Run on every rule. English and French agree, or share one meaning, on 30 rules; one divergence is escalated (ITA-231-1). Wording differences resolved without escalation: s. 2(2) (the French makes plain both the additions and deductions come from Division C), s. 9(2), s. 104(2) ("substantially all" / "dans l’ensemble, tous"), s. 153(1), s. 245(1) "arrangement", s. 245(4) "abus".

## Against prior runs

No prior verification run is recorded for this block.

## Not checked

- Case law
- Guidance divergence
- Provisions outside the closure
- Versions after the pinned date

## Bottom line

The pilot's kinds and override edges hold up; the defects are in statements and conditions that narrow or misdescribe the text (a paragraph range, a marginal note read as law, dropped branches), plus the definition links its shape could not carry. A cross-family run is still needed if the pilot's writer was a Claude model.
