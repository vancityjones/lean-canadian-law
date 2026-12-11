# pilot-cc, Anthropic Claude (claude-opus-5-5), 2026-12-09

- **Block:** pilot-cc (Rules pilot slice, Criminal Code), 32 rules from results/f6-rules.json
- **Statement hash:** stmt-6334193b
- **Run:** lawyer agent per docs/lawyer-agent.md, three blind sittings of 12, 11 and 9 rules, run in parallel. Each sitting saw only its packets, the provision texts and the three docs (lawyer-agent, rule-shape, error-patterns). None saw another sitting's verdicts or any earlier record of this block.
- **Model family and version:** Anthropic Claude, claude-opus-5-5
- **Same family as the drafter?** Unknown. The registry records the pilot's writer as "project maintainers (F6 pilot)" with no model family. This run is filed as layer second-reading for that reason, as the pilot-ita run was.
- **Source version:** Criminal Code (C-46), Justice Canada XML snapshot 855cdfc (Laws Site Update 2026-11-16), lims current-date 2026-07-21, point-in-time date 2026-07-18, English and French.

## Scope

32 rules × 8 fields = 256 field verdicts (kind, actor, statement, conditions, amounts, formula, overrides, defLinks). The pilot's record shape has no amounts, formula or defLinks fields. For those fields, a rule was judged "missing" only where its own encoded scope needs the field.

## Mechanical layers

- `python3 tools/rules_pilot.py`: "C-46: 32 rules, 14 override edges" and "all quote, override-words and section checks pass".
- `lake build CaLaw` succeeds; `lake env lean Rules/CriminalCode.lean` exits clean.
- No `sorry` or `native_decide` in CaLaw/ or Rules/.
- `python3 tools/check_golden.py --committed-only` and `tools/check_counts.py`: pass.
- `tools/accounting.py` over the 32 rules: 1 unaccounted item. CC-380-11 uses "indictment" without linking CC-2-IND (D1). It is a definition link, not arithmetic, so the run went on. It is reported as an accounting-layer finding on that rule and was not re-decided.
- Comparator accounting and boundary suites do not apply: no rule in this block carries a typed formula.
- The judges found one accounting blind spot. The tool knows only the three s. 2 terms, so it cannot see links to definitions encoded elsewhere in the block: "counsels" (CC-22-3, from CC-22-1) and "safety" (CC-264-6, from CC-264-1).
- Regeneration drift, as in the pilot-ita run: tools/rules_pilot.py rewrites the generated Rules/*.lean files against today's source. This run did not commit them.

## Findings

Rules right on every field: 16 of 32. They are CC-2-MD, CC-2-MV, CC-2-IND, CC-8-1, CC-8-2, CC-9, CC-21-1, CC-25-1, CC-25-4, CC-34-1, CC-47-1, CC-235-1, CC-264-3, CC-264-6, CC-380-1A and CC-380-1B.

| Field | ok | wrong | missing | contestable |
|---|---|---|---|---|
| kind | 29 | 3 | | |
| actor | 29 | 2 | | 1 |
| statement | 25 | 5 | | 2 |
| conditions | 29 | 2 | 1 | |
| amounts | 32 | | | |
| formula | 32 | | | |
| overrides | 31 | | 1 | |
| defLinks | 28 | | 4 | |

Defects in substance (text dropped or misdescribed):

- **CC-46-1** statement: paragraph (c) loses "whether or not a state of war exists between Canada and the country whose forces they are".
- **CC-46-2** statement and conditions: (b) loses "any sketch, plan, model, article, note or document", and (e) loses its conspiring-to-do-(b) limb. The fault element of (b), "knows or ought to know may be used by that state for a purpose prejudicial to the safety or defence of Canada", is carried nowhere.
- **CC-264-1** conditions: the objective test drops "in all the circumstances" (French: "compte tenu du contexte"). Its defLinks miss CC-264-6, which defines the "safety" the offence turns on.
- **CC-380-1** statement: drops "whether or not it is a false pretence within the meaning of this Act" and "whether ascertained or not".
- **CC-718** statement: the labels for (a) to (f) drop "where necessary" on separating offenders, and drop the acknowledgment of the harm in (f).
- **CC-21-2** conditions: the triggering fact "any one of them, in carrying out the common purpose, commits an offence" is in the statement but not in the conditions list.
- **CC-19** statement: adds "the prohibition is on relying on that excuse". The text only says ignorance "is not an excuse".
- **CC-25-5** defLinks: "penitentiary within the meaning of subsection 2(1) of the Corrections and Conditional Release Act" is neither linked nor marked as a gap.
- **CC-22-1** defLinks: no link to CC-22-3 ("counsels") or to CC-21-1/CC-21-2 ("party to an offence"). This is error pattern 17.
- **CC-380-11** defLinks: Layer 1's D1 flag on "indictment". The judge adds that the link should note that "prosecuted on indictment" names the mode of prosecution, so the s. 2 wording "includes an information" does not extend the minimum to summary proceedings.

Defects of classification (kind and actor conventions in docs/rule-shape.md):

- **CC-25-3** and **CC-34-3** kind: "is not justified for the purposes of subsection (1)" and "Subsection (1) does not apply if" fix the reach of another rule; they forbid nothing. Under the gate convention they are not prohibitions. CC-25-3 also lacks the exception edge to 25(1) that CC-34-3 carries to 34(1). These are the calls a reader who treats a withdrawn defence as a prohibition would contest.
- **CC-8-3** kind and actor: s. 8(3) continues the common-law defences in force and permits nothing, so it is not a permission. Its actor "a person whose act or defence the common law covers" is not in the text.
- **CC-46-3** actor: "the Act" is left over from a definition encoding. The norm binds "a Canadian citizen or a person who owes allegiance to Her Majesty in right of Canada".
- **CC-19** actor (contestable): the offender is the subject of the ignorance, not the bearer of the norm. For consistency with CC-9 the actor would be the court.

## Escalations (3)

1. **CC-47-3, English and French diverge.** The English reads "No person shall be convicted of high treason or treason on the evidence of only one witness". The French reads "Nul ne peut être déclaré coupable de haute trahison sur la déposition d’un seul témoin" and does not mention treason.
   - Reading A: the English is express, and the French omission is a drafting slip.
   - Reading B: the shared meaning is the narrower French one, so the requirement covers high treason only.
   - What turns on it: whether someone can be convicted of treason on one uncorroborated witness.
2. **CC-22-3, meaning of "counsel".** The English is inclusive: "counsel includes procure, solicit or incite". The French is exhaustive with two verbs: "conseiller s’entend d’amener et d’inciter".
   - Reading A: counselling keeps its ordinary meaning (advise, recommend) plus the three verbs.
   - Reading B: counselling is limited to encouragement aimed at procuring or inciting.
   - What turns on it: the reach of s. 22(1), s. 22(2) and s. 464.
3. **CC-380-1B, which tier governs a testamentary instrument worth $5,000 or less.** The value of such an instrument meets the words of both (a) and (b).
   - Reading A: (a) governs alone, as the specific trigger.
   - Reading B: both tiers are available as written.
   - What turns on it: whether (b) needs a carve-out, and whether the maximum is 14 years or a hybrid 2 years.

## Gap calls

32 in all, each with what is missing, where it lives and which fields it limits (raw file). The main ones:

- provisions not encoded in the slice: s. 22(2), s. 25(2), s. 34(2) factors, s. 46(4) deeming, s. 47(2) penalties, s. 47(4) and s. 235(2) minimum-punishment rules, s. 264(2), (4) and (5);
- s. 2 definitions the pilot does not encode: "peace officer", "public officer", "valuable security", "false pretence", "testamentary instrument";
- the summary-conviction maximum (s. 787);
- the classification of murder (s. 231).

## Bilingual pass

Run on every rule. On 30 rules the English and French versions agree or share one meaning. Two divergences are escalated: CC-47-3 and CC-22-3. One wording difference was resolved without escalation: s. 34(1)(c) "the act committed is reasonable" against "agit de façon raisonnable dans les circonstances".

## Packet note

The packet builder listed incoming edges by provision prefix. As a result, the three s. 2 packets also showed CC-25-3's edges to 25(4) and 25(5) and CC-264-6's edge to s. 264. Sitting A noticed this and recorded it in a guidance note. No verdict rests on it.

## Against prior runs

No prior verification run is recorded for this block.

## Not checked

- Case law
- Guidance divergence
- Provisions outside the closure
- Versions after the pinned date

## Bottom line

Half the pilot's Criminal Code rules are right on every field, and its override edges hold up apart from one missing exception edge. The defects are:
- statements that drop qualifying words (s. 46, s. 264, s. 380, s. 718);
- three kind calls that read gates as prohibitions or permissions;
- links to definitions encoded elsewhere in the block, which the accounting tool cannot see.

The English and French versions of s. 47(3) disagree on whether treason is covered. That question is for adjudication, not for a fix PR. A cross-family run is still needed if the pilot's writer was a Claude model.
