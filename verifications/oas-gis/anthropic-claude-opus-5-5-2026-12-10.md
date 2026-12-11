# oas-gis, Anthropic Claude (claude-opus-5-5), 2026-12-10

- **Block:** oas-gis (Guaranteed Income Supplement — Old Age Security Act, O-9, Part II ss. 10–18.2 + s. 2/2.1 closure), 104 rules from `results/oas-gis-rules.json`
- **Statement hash:** stmt-ec42e752
- **Run:** lawyer agent per `docs/lawyer-agent.md`, four blind sittings of 26 rules each (Sittings A, B, C, D) run in parallel via Claude Code CLI (`claude-opus-5-5`; contributed run, muzammilrahimi). Each sitting saw only its 26 packets, the English and French provision texts, and the three docs (`lawyer-agent.md`, `rule-shape.md`, `error-patterns.md`). No sitting saw another sitting's verdicts or any earlier record of this block.
- **Model family and version:** Anthropic Claude, `claude-opus-5-5`
- **Same family as the drafter?** No. The registry records the drafter and stage 1 second reader as Google Gemini (Antigravity, holder: `muzammilrahimi`, claim issue #32). This run is by Anthropic Claude and is filed as Layer 4 (`cross-family-judge`).
- **Source version:** Old Age Security Act (O-9), Justice Canada XML snapshot `855cdfc` (Laws Site Update 2026-11-16), `lims:current-date` 2025-10-14, `lims:pit-date` 2025-10-01, English and French.

## Scope

104 rules × 8 fields = 832 field verdicts (`kind`, `actor`, `statement`, `conditions`, `amounts`, `formula`, `overrides`, `defLinks`). Every rule received a full bilingual pass (English and French). Every `wrong` and `contestable` verdict carries a verbatim anchor verified mechanically as a whitespace- and punctuation-normalized substring of the rule's own English or French section text in `src-data/laws-lois-xml` (0 anchor failures; 0 operative-phrase failures).

## Mechanical layers

- `python3 tools/rules_oas-gis.py`: `O-9 oas-gis: 104 rules (55 definitions), 57 override edges (26 resolved inside the block, 31 marked unencoded), 17 combination theorems` and `all quote, override-words and section checks pass`. Zero regeneration drift against committed files.
- `lake env lean CaLaw/Rules/OasGis.lean`, `lake env lean CaLaw/Rules/OasGisProperties.lean`, and `lake env lean tests/boundary/BoundaryOasGis.lean`: all exit clean.
- No `sorry` or `native_decide` in `CaLaw/`, `Rules/`, or `tests/boundary/BoundaryOasGis.lean`.
- `python3 tools/check_golden.py --committed-only` and `python3 tools/check_counts.py`: pass.
- `python3 tools/accounting.py --rules results/oas-gis-rules.json --xml src-data/laws-lois-xml/eng/acts/O-9.xml`: 51 unaccounted items at commit `a6b550d` (48 at packet-build time prior to PR #22; see Packet note below). All 48 flags carried in the packets were reviewed by the judges and adjudicated as known tool false positives (substring matches such as `"income"` inside `"guaranteed income supplement"` / `"monthly base income"`, sibling-branch shared text, contrary-intention `"pension income"` / `"allowance"`, or cross-reference `"deemed"`).
- `python3 tools/comparators.py --rules results/oas-gis-rules.json --xml-en src-data/laws-lois-xml/eng/acts/O-9.xml --xml-fr src-data/laws-lois-xml/fra/lois/O-9.xml`: `20 formula rules, 4 unaccounted items` — 0 EN flags; all 4 are `fr/C1` spelled-out-number flags on s. 2 `"income"` (`OAS-2-INCOME-A1A` `$500`, `OAS-2-INCOME-A1B` `$3,500`, `OAS-2-INCOME-B1` `$5,000` cap and `$5,000` excess-base) where French writes `"cinq cents dollars"`, `"trois mille cinq cents dollars"`, `"cinq mille dollars"` in words.

## Findings

Rules right on every field: **79 of 104** (76.0%).

Field verdicts across 832 fields: **803 ok, 6 wrong, 13 missing, 10 contestable** (29 non-ok verdicts across 25 rules; 3.49% raw non-ok rate; 19 `wrong`/`missing` defects = 2.28%).

| Field | ok | wrong | missing | contestable |
|---|---|---|---|---|
| kind | 102 | 2 | | |
| actor | 103 | 1 | | |
| statement | 101 | | | 3 |
| conditions | 98 | | 3 | 3 |
| amounts | 104 | | | |
| formula | 92 | 3 | 5 | 4 |
| overrides | 100 | | 4 | |
| defLinks | 103 | | 1 | |

### Formula defects (3 wrong, 5 missing, 4 contestable)

- **OAS-12-1-SINGLE, OAS-12-1-COUPLE, OAS-12-5.1 (`formula`, wrong ×3):** Top operation is a bare `sub` rather than floored `excess` (`subFloor`). The French text frames all three amounts as an excess (*"l’excédent sur"* / *"l’excédent du montant visé à l’alinéa a) sur le total visé à l’alinéa b)"*), and a negative payable supplement has no meaning in either language; under *R. v. Daoust*, the shared meaning is floored subtraction.
- **OAS-2-SQF, OAS-12-2, OAS-12-3, OAS-13, OAS-18 (`formula`, missing ×5):** Five provisions compute or compare amounts without carrying a typed `Expr` (and, except `OAS-12-2`, without stating in prose why `Expr` cannot express them): `OAS-2-SQF` (`rate(1/10, years)`), `OAS-12-2` (CPI ratio can be passed as a precomputed input alongside `mbiRounded`, with `excess` matching French), `OAS-12-3` (`"shall be not less than"` comparator), `OAS-13` (para. (a)(i) `"the lesser of five hundred dollars and one fifth"`), and `OAS-18` (`"any amount by which"` excess over two supplement inputs).
- **OAS-12.1-1A, OAS-12.1-1B, OAS-12.1-2A, OAS-12.1-2B (`formula`, contestable ×4):** The typed formulas hard-code `A` as literal `$50` / `$35` (valid only for the July–September 2011 quarter) rather than taking an indexed `topupA` input updated by ss. 12.1(2.1) and 12.1(3) (noting `OAS-12.1-2.1` already consumes a `topupA` variable no rule produces). Marked `contestable` because the statements record the quarterly indexation gap and the literals follow the text's `"A is"` wording.

### Override and definition-link defects (4 missing overrides, 1 missing defLink)

- **OAS-12.1-2.1 (`overrides` missing, `defLinks` missing):** s. 12.1(2.1) replaces the `A` amount of ss. 12.1(1) and 12.1(2)(a) for the July–September 2016 quarter without carrying replacement override edges to `12.1(1)` / `12.1(2)` (error pattern 18), and its formula consumes `topupA` without a `defLinks` reference to the rule(s) fixing/indexing `A` (error pattern 17).
- **OAS-12.1-3 (`overrides` missing):** Carries `subjectTo` to `12.1(2.1)` accurately, but lacks replacement override edges pointing to `12.1(1)` and `12.1(2)` whose `A` values it replaces every quarter after September 30, 2011 (error pattern 18).
- **OAS-14-1.01 (`overrides` missing):** Carries the deeming edge, but lacks a displacement edge pointing to `14(1)` whose duty the waiver displaces (error pattern 18).
- **OAS-15-2.1 (`overrides` missing):** Lacks a displacement edge pointing to `15(1)` whose spousal-information duty the waiver displaces (error pattern 18).

### Conditions and classification defects (3 missing conditions, 2 wrong kinds, 1 wrong actor)

- **OAS-2-INCOME-D (`conditions`, missing):** Names ITA s. 126(7) for `"tax for the year otherwise payable under this Part"` but drops the qualifier `"for the purposes of paragraph 126(1)(b)"`.
- **OAS-2-INCOME (`conditions`, missing):** Glosses para. (c)(iii) as `"qualifying social assistance"`, dropping the means/needs/income test, registered-charity or statutory-program source, and the two carve-outs (ITA-prescribed programs and programs paying subpara. (i) amounts).
- **OAS-17 (`conditions`, missing):** The late-approval trigger (*"approved after the end of the month for which the first payment of the supplement may be made"*) sits in `statement` and a self-targeting exception edge rather than in `conditions`.
- **OAS-11-2 (`kind` wrong, `actor` wrong):** Encoded as `applicationGate` with actor `"the Act"`, whereas the operative words bar payment (`"No supplement may be paid..."`), matching `prohibition` with actor `"the Crown"` (as in `OAS-11-7`). Note also that `docs/rule-shape.md` still lists 7 rule kinds without `applicationGate`.
- **OAS-15-8 (`kind` wrong):** Encoded as `saving`; `docs/rule-shape.md` states a `saving` kind does not exist yet in the documented 7-kind set and routes saving clauses through exception edges on an existing kind.

### Contestable bilingual readings (3 statement, 3 conditions — all paired with escalations)

- **OAS-11-7 (`conditions`, contestable):** EN `"six months before the beginning of that month"` vs FR *"tout mois complet de non-résidence au Canada suivant la période de six mois consécutive à la cessation de résidence"*.
- **OAS-13 (`statement`, contestable):** EN mandatory `"there shall be deducted"` vs FR permissive *"peuvent être déduites"* / *"peuvent être déduits"* on (b) and (c), plus FR *"y auraient été incorporés"* vs EN *"have been included"*.
- **OAS-14-6 (`conditions`, contestable):** EN allows an estimated-income statement on pension-income loss in (a)/(b) circumstances without requiring cessation of activity; FR *"Si la cessation d’une activité a eu lieu..."* adds a cessation-of-activity precondition.
- **OAS-15-2 (`conditions`, contestable):** EN triggers on actual spousal status (*"has or had a spouse or common-law partner"*); FR triggers on declared status (*"la personne qui déclare avoir un époux ou conjoint de fait"*).
- **OAS-16-2 (`statement`, contestable):** EN requires notice `"forthwith in writing"`; FR *"Le ministre notifie, motifs à l’appui, sa décision de refus"* states neither `"forthwith"` nor `"in writing"`.
- **OAS-18 (`statement`, contestable):** EN para. (b) literally says `"if the actual income had been equal to the shown income"` (which equals what was already paid, yielding nil), whereas FR *"le moins-perçu est versé au demandeur"* and symmetry with para. (a) yield the underpayment shortfall. The rule silently adopts the FR/purposive reading.

## Escalations (7)

All 7 escalations are genuine English/French statutory divergences requiring adjudication (full structured readings and quoted bases in the companion JSON):

1. **OAS-11-7 (s. 11(7)(d)):** Does the non-residence bar cover only the month exactly six months after cessation (literal EN), or every full month of non-residence after the six-month period following cessation (FR *Daoust* shared meaning)?
2. **OAS-12-1-COUPLE (s. 12(1)(b)):** For the April–June 2005 seed quarter, does the couple amount start in the first month a pension *may be paid* to the spouse (EN: entitlement) or when the spouse *commence à recevoir la pension* (FR: receipt)?
3. **OAS-13 (s. 13(b)–(c)):** Are the pre-July 1999 deductions mandatory (EN: *"there shall be deducted"*) or permissive (FR: *"peuvent être déduites / déduits"*)?
4. **OAS-14-6 (s. 14(6)):** Does s. 14(6) require a cessation of office, employment, or business in addition to a pension-income loss (FR narrower shared meaning) or not (EN)?
5. **OAS-15-2 (s. 15(2)):** Is the s. 15(2) gate triggered by actual spousal status (EN) or declared spousal status (FR narrower shared meaning)?
6. **OAS-16-2 (s. 16(2)):** Do `"forthwith"` and `"in writing"` bind (EN reconcilable detail) or drop out under the shared-meaning rule (FR silent on both)?
7. **OAS-18 (s. 18(b)):** Does s. 18(b) pay the underpayment shortfall (FR *"le moins-perçu est versé au demandeur"* + symmetry with para. (a)) or nil under the literal EN counterfactual (*"if the actual income had been equal to the shown income"*)?

## Gap calls

47 gap calls across the 104 rules (full list in the companion JSON), primarily covering OAS Act Part I (ss. 3–9, `oas-pension`), Part III (ss. 19–26, `oas-allowance`), Part IV (ss. 26.1–47, `oas-general-recovery`), OAS Regulations, and external statutes (*Income Tax Act*, *Canada Pension Plan*, *Employment Insurance Act*, *Immigration and Refugee Protection Act*, *Statistics Act*, *Corrections and Conditional Release Act*, *Family Allowances Act*, *Veterans Well-being Act*).

## Bilingual pass

Run on all 104 rules across all 4 sittings. Seven substantive divergences are escalated above; three further French wording nuances (*"l’excédent sur"* in ss. 12(1) and 12(5.1)) drove the three `wrong` formula verdicts for missing floors.

## Packet note

The packets for Sittings A–D were built just before PR #22 landed on `main` (which refined `tools/accounting.py` D1 matching) and carried the 48 pre-PR #22 accounting flags. Re-running `tools/accounting.py` at `upstream/main` (`a6b550d`) produces 51 items (adding 3 D1 flags for `"applicant"` on `OAS-15-4.2`, `OAS-15-7.1`, `OAS-15-7.2` and adding `OAS-2.1-2` alongside `OAS-2-PENSION` on `"pension"` hits). No verdict rests on that 3-flag delta, and the 51 current flags are recorded verbatim in the JSON `accounting` section.

## Against prior runs

No prior verification run is recorded for `oas-gis`. The registry notes record a stage 1 same-family blind second reading by Google Gemini that caught and fixed 60 field-level defects prior to merge. This cross-family Anthropic Claude (`claude-opus-5-5`) run independently confirms 79/104 rules clean on every field and surfaces 19 concrete defects (`6 wrong`, `13 missing`), 10 design/bilingual `contestable` calls, and 7 bilingual escalations that survived the same-family review.

## Not checked

- Case law
- Guidance divergence
- Provisions outside the closure
- Versions after the pinned date

## Bottom line

Three-quarters of `oas-gis` (79 of 104 rules; 803 of 832 fields) hold up under independent cross-family Anthropic Claude review, with 104/104 amounts right and strong overall statutory fidelity. The highest-value findings for a follow-up fix PR are: (1) switching the top-level bare subtraction on `OAS-12-1-SINGLE`, `OAS-12-1-COUPLE`, and `OAS-12-5.1` to floored `excess` to match French *"l’excédent sur"*; (2) adding the 4 missing replacement/displacement override edges (`OAS-12.1-2.1`, `OAS-12.1-3`, `OAS-14-1.01`, `OAS-15-2.1`) and `topupA` link on `OAS-12.1-2.1`; (3) tightening `OAS-2-INCOME-D`, `OAS-2-INCOME` (c)(iii), and `OAS-17` conditions; and (4) either typing or explicitly documenting prose status for `OAS-2-SQF`, `OAS-12-2`, `OAS-12-3`, `OAS-13`, and `OAS-18`. Seven genuine English/French divergences — most notably the literal drafting inversion in English s. 18(b) — are escalated for adjudication. No rules were changed by this run; fixes belong in a separate PR.
