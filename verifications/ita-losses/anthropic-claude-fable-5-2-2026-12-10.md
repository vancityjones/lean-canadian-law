# Verification Run — `ita-losses` (Anthropic Claude Fable 5.2, Cross-Family Bilingual, 2026-12-10)

- **Block:** `ita-losses` (Losses and carryovers, *Income Tax Act*, I-3.3, ss. 111, 111.1, 251.2(2)–(3), 256(7)–(8))
- **Statement hash:** `stmt-0c79a26d`
- **Layer:** `cross-family-judge` (Independent cross-family blind bilingual verification: block was drafted and previously second-read only by same-family Google Gemini 4 Neon (claim issue #85, PR #88); this run uses Anthropic Claude Fable 5.2 (claude-fable-5-2) against both English and French I-3.3.xml.)
- **Model:** Anthropic Claude Fable 5.2 (`claude-fable-5-2`; 1 blind sitting: all 27 rules; contributed run by `muzammilrahimi`)
- **Date:** 2026-12-10
- **Source version:** Income Tax Act (I-3.3), lims pit-date 2026-06-18, src-data/laws-lois-xml snapshot 855cdfc, English and French
- **Raw verdicts:** `verifications/ita-losses/anthropic-claude-fable-5-2-2026-12-10.json`
- **No rules were modified by this run.**

## Aggregate Counts

- **Rules judged:** 27 of 27 (8 right on all 8 fields)
- **Fields judged:** 216 (`ok`: 188, `wrong`: 1, `missing`: 3, `contestable`: 24)
- **Anchor verification:** 0 failures (all 28 non-`ok` anchors mechanically verified as verbatim substrings of the official EN or FR XML packet)
- **Bilingual pass (*R. v. Daoust*):** 14 agree, 12 diverge-shared-meaning, 1 diverge-escalate (all 27 of 27 rules checked bilingually)

| Field | `ok` | `wrong` | `missing` | `contestable` |
| --- | ---: | ---: | ---: | ---: |
| `kind` | 23 | 0 | 0 | 4 |
| `actor` | 22 | 0 | 0 | 5 |
| `statement` | 19 | 1 | 0 | 7 |
| `conditions` | 24 | 0 | 1 | 2 |
| `amounts` | 26 | 0 | 0 | 1 |
| `formula` | 24 | 0 | 0 | 3 |
| `overrides` | 25 | 0 | 0 | 2 |
| `defLinks` | 25 | 0 | 2 | 0 |

## `wrong` Findings (1 fields)

- **`ITA-111-8-ER` (`111(8)`) — `statement` (`wrong`):** The statement says 'immediately preceding business day'. Both texts say the day immediately before, with no requirement that it be a business day, and only where the day in question is not a business day. Anchor: `"on the day that immediately precedes that day"`

## `missing` Findings (3 fields)

- **`ITA-111-2` (`111(2)`) — `conditions` (`missing`):** The read-as para (1.1)(b) ends with its own carve-out for the year of death, tied to the prior-year excess of subpara (i) over subpara (ii). Neither the conditions nor the statement carries it. Anchor: `"except to the extent that, where the particular year is the year in which the taxpayer died"`
- **`ITA-111-4` (`111(4)`) — `defLinks` (`missing`):** Subsection 111(12) deems, for the purposes of subsection (4), a property with an ACB and FMV that para (4)(c) then consumes. ITA-111-12 is an in-block target and is not linked (error pattern 17, deemed quantity consumed without a link). Anchor: `"For the purposes of subsection (4), if at any time a taxpayer owes a foreign currency debt"`
- **`ITA-251.2-2` (`251.2(2)`) — `defLinks` (`missing`):** Para (a) turns on control being acquired, and s. 256(7) deems control acquired or not acquired for the purposes of this very paragraph (s. 256(8) likewise). ITA-256-7 and ITA-256-8 are in-block targets and neither is linked (error pattern 17). Anchor: `"110.1(1.2) and 111(5.4) and paragraph 251.2(2)(a)"`

## `contestable` Findings (24 fields)

- **`ITA-111-1-A` (`111(1)(a)`) — `conditions` (`contestable`):** The 20-year window is stated for every taxpayer, but s. 111(7.3) disapplies para (1)(a) to an employee life and health trust, which gets a 7-year carryforward under (7.4) and a bar under (7.5). Subsections (7.3)-(7.5) are not encoded and the gap is not named in the statement or conditions (rule-shape, Marked gaps). Anchor: `"Paragraph (1)(a) does not apply in computing the taxable income of a trust for a taxation year if the trust is, in the year, an employee life and health trust."`
- **`ITA-111-1-E` (`111(1)(e)`) — `statement` (`contestable`):** Subparagraph (ii) is reduced to 'specified deductions'. The text subtracts three named things: partnership tax-credit additions, the taxpayer's share of partnership losses for the period, and the share of resource expenses. The statement says the cap is 'carried in prose' but the prose does not carry these, and only s. 96(2.2) is named as a gap. Anchor: `"(B) the taxpayer’s share of any losses of the partnership for that fiscal period from a business or property"`
- **`ITA-111-1-E` (`111(1)(e)`) — `formula` (`contestable`):** The cap is an excess-over-total limit of the same shape as paras (a.1) and (c), which carry typed lesser(...) formulas. lesser(claim, excess(atRisk, total)) is statable in the Expr type, so leaving it null is inconsistent with the rule-shape direction that new blocks type what the expression type can state. Anchor: `"except to the extent of the amount by which"`
- **`ITA-111-1-1` (`111(1.1)`) — `statement` (`contestable`):** Para (b)(iii) is described as 'the unclaimed portion of paragraph (a)'. The text measures the amount claimed under 111(1)(b) in excess of the claims needed to produce the para (a) amount, which is a claimed, not an unclaimed, amount. Para (c) also drops the listed subsections the Minister must consider. Anchor: `"would be required to be claimed under paragraph 111(1)(b) for the particular year to produce the amount determined under paragraph 111(1.1)(a) for the particular year"`
- **`ITA-111-2` (`111(2)`) — `actor` (`contestable`):** Kind is definition, and rule-shape says definition rules carry 'the Act'. The actor names the deceased taxpayer instead. Anchor: `"the following rules apply:"`
- **`ITA-111-4` (`111(4)`) — `formula` (`contestable`):** Para (c) is an 'amount, if any, by which ACB exceeds FMV' and para (e)(i) sets proceeds at the lesser of FMV and the greater of ACB and the designated amount. Both are statable in the Expr type (the sibling 111(5.1) rule types its excess). The statement says they are 'carried in prose', but the lesser/greater structure of the proceeds appears nowhere in the statement or conditions. Anchor: `"for proceeds of disposition equal to the lesser of"`
- **`ITA-111-5` (`111(5)`) — `statement` (`contestable`):** Para (b) is called 'symmetric'. It is not: it covers non-capital and farm losses only (no restricted interest and financing expense), and its continuity test runs throughout the loss year and in the carryback year, where para (a) tests only the later year. Anchor: `"only if throughout the taxation year and in the particular year that business was carried on by the taxpayer for profit or with a reasonable expectation of profit"`
- **`ITA-111-5-1` (`111(5.1)`) — `actor` (`contestable`):** Kind is definition, and rule-shape says definition rules carry 'the Act'. The actor names the taxpayer. Anchor: `"the excess is to be deducted in computing the taxpayer’s income for the taxation year that ended immediately before that time"`
- **`ITA-111-5-3` (`111(5.3)`) — `kind` (`contestable`):** Para (a) is a flat prohibition ('no amount may be deducted') and para (b)(i)(B) a mandatory deduction, yet the rule is kind definition with a taxpayer actor. Either the kind should follow the lead prohibition or the actor should be 'the Act'. Anchor: `"no amount may be deducted under paragraph 20(1)(l)"`
- **`ITA-111-5-5` (`111(5.5)`) — `kind` (`contestable`):** 'applicationGate' is not one of the seven kinds in rule-shape, which says a gate is carried as definition until a proposal adds the kind. Error pattern 13 says the opposite (must be applicationGate). The two documents conflict; the kind cannot be confirmed against both. Anchor: `"do not apply to the taxpayer in respect of the loss restriction event"`
- **`ITA-111-8-NCL` (`111(8)`) — `statement` (`contestable`):** C is described as 'expired 10th-preceding-year ABILs'. The text makes C the least of three amounts, the third of which sets C to nil after a loss restriction event. That zeroing is not stated or named as a gap, although the LRE definition is linked. Anchor: `"if the taxpayer was subject to a loss restriction event before the end of the year and after the end of the taxpayer’s tenth preceding taxation year, nil"`
- **`ITA-111-8-NONCL` (`111(8)`) — `statement` (`contestable`):** The subtracted components are listed as 'farm loss, s. 80 reductions, and specified deductions' for D, D.1, D.2. In the text D.1 is the s. 111(10) fuel tax rebate deduction and D.2 is the s. 80 reduction. B is also left as 'additional inclusions/adjustments' without naming s. 110.5 and s. 115(1)(a)(vii). Anchor: `"D.1 is the total of all amounts deducted under subsection 111(10) in respect of the taxpayer for the year"`
- **`ITA-111-8-NONCL` (`111(8)`) — `formula` (`contestable`):** A is its own formula, E − F. The typed form is a bare (nonclE − nonclF), which goes negative whenever F exceeds E and then eats into B. The statement names the s. 257 nil floor as a gap, but excess(E, F) is statable in the Expr type, so the kernel evaluates a number the Act does not produce (error pattern 16 in substance). Anchor: `"A is the amount determined by the formula E - F"`
- **`ITA-111-9` (`111(9)`) — `actor` (`contestable`):** Kind is definition, and rule-shape says definition rules carry 'the Act'. The actor names the non-resident taxpayer. Anchor: `"shall be determined as if"`
- **`ITA-111-12` (`111(12)`) — `actor` (`contestable`):** Kind is definition, and rule-shape says definition rules carry 'the Act'. The actor names the debtor taxpayer. Anchor: `"the taxpayer is deemed to own at the time"`
- **`ITA-111.1-1-ORD` (`111.1(1)`) — `kind` (`contestable`):** The provision is an impersonal ordering rule for a computation, which rule-shape carries as definition. Neither text places an obligation on the individual; the FR is plainly descriptive. Anchor: `"the provisions of this Division shall be applied in the following order"`
- **`ITA-251.2-3` (`251.2(3)`) — `kind` (`contestable`):** 'applicationGate' is not one of the seven kinds in rule-shape, and this provision is a deeming rule, which rule-shape carries as an ordinary rule (usually definition) with deeming edges. Anchor: `"a person is deemed not to become a majority-interest beneficiary"`
- **`ITA-251.2-3` (`251.2(3)`) — `statement` (`contestable`):** Says estate acquisitions 'by related persons'. The text test is affiliation (s. 251.1), a different relationship from related (s. 251). Paras (b) and (e) (trust variations, pre-March 21, 2013 agreements) are also not named. Anchor: `"the individual was affiliated with the particular person immediately before the death"`
- **`ITA-251.2-3` (`251.2(3)`) — `conditions` (`contestable`):** The single condition restates the provision number and encodes nothing. The operative limit, that the deeming applies only where the change arises 'solely because of' a listed event, is absent. Anchor: `"of a particular trust solely because of"`
- **`ITA-251.2-3` (`251.2(3)`) — `overrides` (`contestable`):** Both deemings are present. The third edge reuses the deeming sentence as an 'exception' to 251.2(2); the words are purpose words, not 'except' or 'does not apply', and rule-shape gives a gate a subjectTo edge. Anchor: `"For the purposes of paragraph (2)(b), a person is deemed not to become a majority-interest beneficiary"`
- **`ITA-256-7` (`256(7)`) — `amounts` (`contestable`):** The 50% and 95% figures are recorded as bare thresholds. The text attaches three different comparators (more than 50% in (c.1)(i), (c.2)(i) and (g); not more than 50% in (c.1)(ii)(B) and (c.2)(ii)(B); not less than 95% in (e)), and none is stated in the amounts, statement or conditions. Anchor: `"having a fair market value of not more than 50% of the fair market value"`
- **`ITA-256-7` (`256(7)`) — `overrides` (`contestable`):** All 14 deemings are present with verbatim words. Two points: the purpose clause is carried as an 'exception' to 251.2(2) though para (b), (c) and (h) deem control acquired, and the internal priority of para (a) over (c), (c.1) and (c.2) is neither an edge nor in the statement. Anchor: `"subject to paragraph 256(7)(a)"`
- **`ITA-256-8` (`256(8)`) — `actor` (`contestable`):** Kind is definition, and rule-shape says definition rules carry 'the Act'. The actor names the acquiring taxpayer. Anchor: `"the taxpayer is deemed to be in the same position in relation to the control of the corporation"`
- **`ITA-256-8` (`256(8)`) — `statement` (`contestable`):** Only the 'whether control has been acquired' limb is stated. The deeming also applies in determining whether a corporation is controlled for s. 251.1, the investment fund definition and paras 251.2(3)(c) and (d). Para (e) is 'to affect' s. 80, not to avoid it. Anchor: `"whether a corporation is controlled by any other person or group of persons"`

## Bilingual Escalations (`diverge-escalate`: 1)

- **`ITA-256-8` (`256(8)`):** The closing list differs. EN ends 'paragraphs 251.2(3)(c) and (d) and 256(7)(i)'; FR ends 'des alinéas 251.2(3)c) et d)' with no 256(7)i). The scope of the 'controlled' limb is wider in English. The encoded fields do not reach this limb, but the texts cannot both be right.

## Bilingual Divergences Resolved by Shared Meaning (`diverge-shared-meaning`: 12)

- **`ITA-111-1-A` (`111(1)(a)`):** EN chapeau 'such portion as the taxpayer may claim' vs FR 'les sommes appropriées suivantes' (no express claim wording); windows agree (20 preceding / 3 following; FR omits 'immediately' but 'les 20 années précédentes' carries it).
- **`ITA-111-1-A-1` (`111(1)(a.1)`):** EN chapeau 'such portion as the taxpayer may claim' vs FR 'les sommes appropriées suivantes' (no express claim wording); cap agrees: 'except to the extent of' A + B / 'ne peut excéder' A + B; preceding years only in both.
- **`ITA-111-1-B` (`111(1)(b)`):** EN chapeau 'such portion as the taxpayer may claim' vs FR 'les sommes appropriées suivantes' (no express claim wording); windows agree: all preceding years and 'three' / 'trois' following years.
- **`ITA-111-1-C` (`111(1)(c)`):** EN chapeau 'such portion as the taxpayer may claim' vs FR 'les sommes appropriées suivantes' (no express claim wording); windows (20/3) and the farming-income cap agree ('except to the extent of' / 'ne peut excéder').
- **`ITA-111-1-D` (`111(1)(d)`):** EN chapeau 'such portion as the taxpayer may claim' vs FR 'les sommes appropriées suivantes' (no express claim wording); windows agree (20 preceding / 3 following).
- **`ITA-111-1-E` (`111(1)(e)`):** EN chapeau 'such portion as the taxpayer may claim' vs FR 'les sommes appropriées suivantes' (no express claim wording); cap agrees: excess of (i) at-risk amount over (ii) total / 'excédent du montant visé au sous-alinéa (i) sur le total visé au sous-alinéa (ii)'.
- **`ITA-111-1-1` (`111(1.1)`):** (a)(i) EN 'the amount, if any, determined under paragraph 3(b)' vs FR 'l’excédent calculé selon l’alinéa 3b)'; (c) EN 'the amount, if any' vs FR 'la somme'. Lesser/least, $2,000 and A × B/C agree.
- **`ITA-111-5` (`111(5)`):** FR (a)(ii) and (b)(ii) read 'concurrence du total' / 'concurrence du revenu', dropping 'qu’à'; EN 'only to the extent of' fixes the meaning. Otherwise agree.
- **`ITA-111-8-NONCL` (`111(8)`):** F: EN 'the amount determined under paragraph 3(c)' vs FR 'la fraction calculée selon l’alinéa 3c)'; B: EN 'the amount, if any' vs FR 'le montant'. Formula and eleventh-year cutoff agree.
- **`ITA-111.1-2-NODUP` (`111.1(2)`):** EN 'to the extent that the portion ... has been deducted' vs FR 'si celle-ci a déjà été déduite'. Both operate on a portion of the gain, so the result is the same.
- **`ITA-251.2-3` (`251.2(3)`):** FR para (f) reads 'capitaux de la fiducie' where EN has 'equity' ('capitaux propres' elsewhere) and drops the 'de' that the chapeau requires. Drafting slips; EN fixes the meaning.
- **`ITA-256-7` (`256(7)`):** (a)(i)(D): EN 'immediately before the death' vs FR 'avant le décès'. (b)(i): EN 'deemed not to have been acquired ... unless' vs FR 'n’est réputé avoir été acquis ... que s’il est réputé'. Thresholds agree (more than 50%, not more than 50%, not less than 95% / au moins 95 %).

## Not Checked

- Case law (e.g., 'same or similar business' under s. 111(5)(a), de jure/de facto control under s. 256)
- CRA administrative guidance
- Provisions outside the closure (e.g., ss. 111(7.3)–(7.5) ELHT 7-year loss window, s. 80 debt forgiveness, s. 111(10), s. 257, Income Tax Regulations)
- Versions after the pinned consolidation date
