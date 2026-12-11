# Verification Run: `pilot-cc` (Google Gemini 4 Hydrogen, 2026-12-10)

## Run Header

- **Block:** `pilot-cc` — *Rules pilot slice, Criminal Code* (`Criminal Code`, R.S.C. 1985, c. C-46)
- **Statement hash:** `stmt-6334193b` (from `https://law.nshipyard.com/b/pilot-cc/agent.txt`; no repo generator recomputes this hash)
- **Agent role:** Independent lawyer agent (blind bilingual verification run; runner + isolated `pro` advisor for escalated statutory and rule-shape calls)
- **Layer:** `second-reading` (pilot registry `holder` is `project maintainers (F6 pilot)` and `docs/judgement-queue.json` records `writerFamily: null`, so whether this run is cross-family cannot be established from the registry alone; if the F6 pilot was not drafted by Google Gemini, this is a `cross-family-judge` Layer 4 run)
- **Model family and version:** Google Gemini (`Gemini 4 Hydrogen`, High runner; `Gemini Pro` isolated advisor on 8 escalated statutory/rule-shape questions)
- **Date:** `2026-12-10`
- **Source version:** *Criminal Code* (`C-46`) as consolidated `2026-07-22` (`lims:pit-date="2026-07-18"`, `lims:current-date="2026-07-21"`, `lims:lastAmendedDate="2026-07-18"`), from `justicecanada/laws-lois-xml` snapshot `855cdfc` (`2026-11-16`), English (`src-data/laws-lois-xml/eng/acts/C-46.xml`) and French (`src-data/laws-lois-xml/fra/lois/C-46.xml`).
- **Scope:** 32 of 32 rules, 256 of 256 fields (`kind`, `actor`, `statement`, `conditions`, `amounts`, `formula`, `overrides`, `defLinks`), full English and French bilingual pass (*R. v. Daoust*), blind to prior runs' raw verdicts until ours were written.
- **Raw verdicts artifact:** [google-gemini-4-hydrogen-2026-12-10.json](google-gemini-4-hydrogen-2026-12-10.json)
- **No rules modified:** `tools/rules_pilot.py`, `Rules/CriminalCode.lean`, and all earlier verification artifacts remain untouched.

## Mechanical Layers (Layers 0–2)

- `python3 tools/check_golden.py --committed-only`: `GOLDEN CHECK PASSED (committed-only): every committed-file golden expectation reproduced (0 fault(s) moved to the table class, listed above)`
- `python3 tools/check_counts.py`: `COUNTS CHECK PASSED: counts.json agrees with every recountable CSV`
- `python3 tools/rules_pilot.py`: `C-46: 32 rules, 14 override edges, rendered CriminalCode.lean; all quote, override-words and section checks pass` (working tree restored after verifying fresh render only differs in `sectionLabels`)
- `lake env lean Rules/CriminalCode.lean`: exits `0` (verified clean, no `sorry` or `native_decide`)
- `tools/accounting.py` (C-46 rules extracted from `results/f6-rules.json`): `accounting: 32 rules, 2 unaccounted items` (exit `1`), both `defLinks/D1`:
  - `CC-22-1` -> `CC-22-3` (`defined term 'counsel' is used in the provision text but its definition (CC-22-3) is not linked`)
  - `CC-380-11` -> `CC-2-IND` (`defined term 'indictment' is used in the provision text but its definition (CC-2-IND) is not linked`)
- `tools/comparators.py` (EN & FR): `comparator accounting: 0 formula rules, 0 unaccounted items`
- `tools/boundary.py` / `CaLaw/Rules/Properties.lean`: `not-applicable` (`0` typed formulas in `pilot-cc`)
- Mechanical anchor verification on our raw JSON: `0` anchor failures across all 256 fields.

## Verdict Summary & Defect Counts

Across **32 rules (256 fields)**:
- **13 of 32 rules** are `ok` on all 8 fields (`CC-2-MD`, `CC-2-MV`, `CC-2-IND`, `CC-8-1`, `CC-8-2`, `CC-19`, `CC-21-1`, `CC-25-1`, `CC-25-4`, `CC-34-1`, `CC-47-1`, `CC-235-1`, `CC-264-6`).
- **Totals:** `227 ok`, **`10 wrong`**, **`13 missing`**, **`6 contestable`** (`29` non-`ok` fields total, `11.3%`).

| Field | `ok` | `wrong` | `missing` | `contestable` | Non-`ok` rules |
| --- | ---: | ---: | ---: | ---: | --- |
| `kind` | 29 | 2 | 0 | 1 | `wrong`: `CC-8-3`, `CC-34-3`; `contestable`: `CC-25-3` |
| `actor` | 29 | 2 | 0 | 1 | `wrong`: `CC-8-3`, `CC-46-3`; `contestable`: `CC-34-3` |
| `statement` | 23 | 5 | 1 | 3 | `wrong`: `CC-9`, `CC-46-1`, `CC-46-2`, `CC-264-1`, `CC-380-1`; `missing`: `CC-25-5`; `contestable`: `CC-22-3`, `CC-47-3`, `CC-718` |
| `conditions` | 27 | 0 | 4 | 1 | `missing`: `CC-21-2`, `CC-46-2`, `CC-264-1`, `CC-380-1`; `contestable`: `CC-25-5` |
| `amounts` | 28 | 0 | 4 | 0 | `missing` (Stage 1 pilot debt): `CC-264-3`, `CC-380-1A`, `CC-380-1B`, `CC-380-11` |
| `formula` | 32 | 0 | 0 | 0 | — |
| `overrides` | 30 | 1 | 1 | 0 | `wrong`: `CC-22-1`; `missing`: `CC-25-3` |
| `defLinks` | 29 | 0 | 3 | 0 | `missing`: `CC-22-1` (D1), `CC-264-1` (`CC-264-6`), `CC-380-11` (D1) |

### Key Substantive Defects & Findings

1. **Rule-kind and actor misclassification (`kind` / `actor`):**
   - `CC-8-3`: Encoded as `permission` with invented actor `"a person whose act or defence the common law covers"`; s. 8(3) preserves and applies common-law justifications, excuses, and defences (`"continues in force and applies in respect of proceedings"`), so under F6 7-kind conventions it belongs under `definition` with `actor = "the Act"` (like `CC-8-1` and `CC-8-2`), or `saving` post-Stage 1.
   - `CC-34-3`: Encoded as `prohibition` with `actor = "a person charged with an offence"`; `"Subsection (1) does not apply if"` is an application gate restricting `34(1)` (Error Pattern 13: `definition` under F6 7-kind convention, `applicationGate` post-Stage 1; `actor` is `contestable`).
   - `CC-25-3`: Encoded as `prohibition` (`contestable`); `"is not justified for the purposes of subsection (1)"` gates `25(1)` rather than creating an independent prohibition, though its conduct-framed disallowance syntax makes it borderline.
   - `CC-46-3`: `actor` still reads `"the Act"` after the F6 re-kinding from `definition` to `prohibition`; text names `"a Canadian citizen or a person who owes allegiance to Her Majesty in right of Canada"`.

2. **Operative-phrase omissions and paraphrases (`statement` / `conditions`):**
   - `CC-9`: `statement` paraphrases `"an Act or ordinance"` as `"a law"` (blurring statutory vs unwritten law barred in 9(a)) and silently drops `"that a court, judge, justice or provincial court judge had"` from the contempt-power saving.
   - `CC-21-2`: `conditions` omits the essential actus reus element `"and any one of them, in carrying out the common purpose, commits an offence"`.
   - `CC-25-5`: `statement` (`missing`) and `conditions` (`contestable`) drop `"within the meaning of subsection 2(1) of the Corrections and Conditional Release Act"`, omitting the statutory restriction of `"penitentiary"` to federal CCRA facilities.
   - `CC-46-1`: `statement` drops paragraph (c)'s extent clause `"whether or not a state of war exists between Canada and the country whose forces they are"`.
   - `CC-46-2`: `statement` and `conditions` drop `"or makes available"`, `"or any sketch, plan, model, article, note or document of a military or scientific character"`, `"that he knows or ought to know may be used by that state for a purpose prejudicial to the safety or defence of Canada"`, and paragraph (e) entirely.
   - `CC-264-1`: `statement` and `conditions` drop `"if, in all the circumstances"` (FR: `"compte tenu du contexte"`).
   - `CC-380-1`: `statement` and `conditions` drop `"whether or not it is a false pretence within the meaning of this Act"` and `"whether ascertained or not"`.
   - `CC-718`: `statement` (`contestable`) compresses `(c)` to `"separation"`, dropping `"where necessary"` (`"au besoin"`), and compresses `(f)` to `"promoting responsibility"`, dropping `"acknowledgment of the harm done to victims or to the community"`.

3. **Override and definition-link defects (`overrides` / `defLinks`):**
   - `CC-22-1` (`overrides` `wrong`): Encodes `"notwithstanding that the offence was committed in a way different from that which was counselled"` (FR: `"même si l’infraction a été commise d’une manière différente de celle qui avait été conseillée"`) as a `notwithstanding` override edge targeting a non-statutory fact; the French `"même si"` confirms this is a factual concessive clause.
   - `CC-25-3` (`overrides` `missing`): Lacks an `exception` edge to `"25(1)"` anchored to `"is not justified for the purposes of subsection (1)"` (Error Pattern 18).
   - `defLinks` (`missing` ×3): `CC-22-1` -> `CC-22-3` (and `CC-21-1`), `CC-380-11` -> `CC-2-IND` (both flagged by `tools/accounting.py` D1), and `CC-264-1` -> `CC-264-6` (`"safety"` includes psychological safety).
   - `amounts` (`missing` ×4, Stage 1 pilot debt): `CC-264-3` (10 years), `CC-380-1A` ($5,000; 14 years), `CC-380-1B` ($5,000; 2 years), `CC-380-11` ($1,000,000; 2 years).

## Bilingual Pass (*R. v. Daoust*), Gap Calls & Escalations

- **Bilingual pass (32 of 32 rules):** 29 agree (including `CC-2-MD` `"a disease of the mind"` / `"Toute maladie mentale"`, `CC-2-IND` `"any record"` / `"tout procès-verbal ou dossier"`, `CC-21-1` `"abets"` / `"encourage"`, `CC-25-5` `"escaping"` / `"qui tente de s’évader"`, and `CC-380-1A` `"testamentary instrument"` / `"titre testamentaire"` vs s. 2 `"acte testamentaire"`); **1 non-override confirmation** (`CC-22-1` `"notwithstanding that"` / `"même si"`); **2 `diverge-escalate`** (`CC-22-3`, `CC-47-3`).
- **Escalations (4):**
  1. `CC-22-3` (Bilingual): EN `"counsel includes procure, solicit or incite"` (open, 3 verbs) vs FR `"conseiller s’entend d’amener et d’inciter, et conseil s’entend de l’encouragement visant à amener ou à inciter"` (exhaustive, 2 verbs, separately defines noun `"conseil"`).
  2. `CC-47-3` (Bilingual): EN `"high treason or treason"` vs FR `"haute trahison"` only.
  3. `CC-25-3` (`kind`): `prohibition` vs `definition`/`applicationGate` on `25(1)`.
  4. `CC-380-1B` (Statutory overlap): A testamentary instrument valued `<= $5,000` satisfies both `380(1)(a)` (`"is a testamentary instrument"`) and `380(1)(b)` (`"does not exceed five thousand dollars"`).
- **Gap calls (29 rule-level gap entries):** Unencoded subsections within the 14 sections (`22(2)`, `25(2)`, `34(2)`, `46(4)`, `47(2)`, `47(4)`, `235(2)`, `264(2)`, `264(4)`, `264(5)`, `380(2)`); unencoded s. 2 terms used (`Act`, `bodily harm`, `Canadian Forces`, `every one`, `justice`, `military`, `offender`, `peace officer`, `person`, `property`, `provincial court judge`, `public officer`, `railway equipment`, `testamentary instrument`, `valuable security`); and external provisions (`ss. 16, 229–231, 361, 730`, Part XXIII, CCRA `s. 2(1)`, Yukon/NWT/Nunavut Acts).
- **Commercial / Securities intersection note:** Unencoded `s. 380(2)` (affecting the public market price of stocks, shares, merchandise, or anything offered for sale to the public) and s. 2 `"valuable security"` directly intersect with provincial Securities Acts' market-manipulation and fraud-on-the-market regimes and CBCA corporate governance/disclosure duties.

## Disagreements with Prior Runs

Compared after our raw JSON was written and locked:

- **Against `grok-bot-2026-12-09` (20 field disagreements across 160 shared fields; `grok-bot` did not judge `amounts`/`formula`/`defLinks`):**
  - `CC-8-3` (`kind`: ours `wrong`, theirs `contestable`; `actor`: ours `wrong`, theirs `ok`), `CC-9` (`statement`: ours `wrong`, theirs `ok`), `CC-21-2` (`conditions`: ours `missing`, theirs `wrong`), `CC-22-1` (`overrides`: ours `wrong`, theirs `ok`), `CC-22-3` (`statement`: ours `contestable`, theirs `ok`), `CC-25-3` (`kind`: ours `contestable`, theirs `ok`; `overrides`: ours `missing`, theirs `ok`), `CC-25-5` (`statement`: ours `missing`, theirs `ok`; `conditions`: ours `contestable`, theirs `ok`), `CC-34-3` (`kind`: ours `wrong`, theirs `contestable`; `actor`: ours `contestable`, theirs `ok`), `CC-46-1` (`statement`: ours `wrong`, theirs `ok`), `CC-46-2` (`conditions`: ours `missing`, theirs `ok`), `CC-47-3` (`statement`: ours `contestable`, theirs `ok`), `CC-264-1` (`statement`: ours `wrong`, theirs `ok`; `conditions`: ours `missing`, theirs `ok`), `CC-380-1` (`statement`: ours `wrong`, theirs `ok`; `conditions`: ours `missing`, theirs `ok`), `CC-718` (`statement`: ours `contestable`, theirs `ok`).
- **Against `anthropic-claude-opus-5-5-2026-12-09` (18 field disagreements across 256 fields):**
  - `CC-9` (`statement`: ours `wrong`, theirs `ok`), `CC-19` (`actor`: ours `ok`, theirs `contestable`; `statement`: ours `ok`, theirs `wrong`), `CC-21-2` (`conditions`: ours `missing`, theirs `wrong`), `CC-22-1` (`overrides`: ours `wrong`, theirs `ok`), `CC-25-3` (`kind`: ours `contestable`, theirs `wrong`), `CC-25-5` (`statement`: ours `missing`, theirs `ok`; `conditions`: ours `contestable`, theirs `ok`; `defLinks`: ours `ok` [gap call], theirs `missing`), `CC-34-3` (`actor`: ours `contestable`, theirs `ok`), `CC-264-1` (`statement`: ours `wrong`, theirs `ok`; `conditions`: ours `missing`, theirs `wrong`), `CC-264-3` / `CC-380-1A` / `CC-380-1B` / `CC-380-11` (`amounts`: ours `missing`, theirs `ok`), `CC-380-1` (`conditions`: ours `missing`, theirs `ok`), `CC-718` (`statement`: ours `contestable`, theirs `wrong`).
- **Against `anthropic-claude-fable-5-2-2026-12-09` (31 field disagreements across 256 fields):**
  - `CC-8-3` (`kind`: ours `wrong`, theirs `contestable`; `actor`: ours `wrong`, theirs `ok`), `CC-22-1` (`overrides`: ours `wrong`, theirs `contestable`), `CC-25-3` (`kind`: ours `contestable`, theirs `ok`), `CC-25-5` (`statement`: ours `missing`, theirs `ok`; `conditions`: ours `contestable`, theirs `ok`), `CC-34-3` (`kind`: ours `wrong`, theirs `contestable`; `actor`: ours `contestable`, theirs `ok`), `CC-46-1` (`statement`: ours `wrong`, theirs `ok`), `CC-46-2` (`conditions`: ours `missing`, theirs `ok`), `CC-264-1` (`statement`: ours `wrong`, theirs `ok`; `conditions`: ours `missing`, theirs `ok`), `CC-380-1` (`statement`: ours `wrong`, theirs `ok`; `conditions`: ours `missing`, theirs `ok`), `CC-718` (`statement`: ours `contestable`, theirs `ok`), `CC-264-3` / `CC-380-1A` / `CC-380-1B` / `CC-380-11` (`amounts`: ours `missing`, theirs `ok`), and 12 `defLinks` verdicts (`CC-2-MV`, `CC-2-IND`, `CC-9`, `CC-25-1`, `CC-25-3`, `CC-25-4`, `CC-25-5`, `CC-46-1`, `CC-46-2`, `CC-380-1`, `CC-380-1A`, `CC-718`: ours `ok` with explicit gapCalls because `defLinks` can only reference encoded slice definitions and s. 2 scope was 3 definitions; theirs `missing`).

## Not Checked

- **French version:** Checked in full on all 32 rules (bilingual *R. v. Daoust* pass); therefore **not** on the not-checked list.
- **Case law:** Outside the packet by design (required for `CC-2-MD`, `CC-21-2`, `CC-22-3`, `CC-34-1`, `CC-47-3`, `CC-380-1B`).
- **Guidance divergence:** Not consulted (no administrative guidance counterpart for the Criminal Code).
- **Provisions outside the closure:** Unencoded subsections (`22(2)`, `25(2)`, `34(2)`, `46(4)`, `47(2)`, `47(4)`, `235(2)`, `264(2)`, `264(4)–(5)`, `380(2)`), ~82 unencoded s. 2 definitions, and cross-referenced sections/Acts (`ss. 16, 161, 229–231, 361, 464, 730, 810–810.2`, Part XXIII, CCRA `s. 2(1)`, Yukon/NWT/Nunavut Acts).
- **Versions after the pinned date:** Not checked beyond consolidation `2026-07-22` (`lims:pit-date 2026-07-18`, snapshot `855cdfc`).
- **Cross-family status & Layer 2 goldens:** Drafter `writerFamily` is `null` in `docs/judgement-queue.json` (so cross-family status cannot be confirmed from the registry), and `pilot-cc` has no golden fact patterns or typed formulas.

## Bottom Line

`pilot-cc` passes all Layer 0 syntactic/kernel checks (`rules_pilot.py`, `lake env lean Rules/CriminalCode.lean`, `check_golden.py --committed-only`, `check_counts.py`), while Layer 1 `tools/accounting.py` flags 2 missing `defLinks` (`CC-22-1`, `CC-380-11`). Field-by-field bilingual verification across all 256 fields records **10 `wrong`**, **13 `missing`** (including 4 `amounts` pilot debt and 3 `defLinks`), and **6 `contestable`**, plus **4 escalations** (including 2 bilingual *Daoust* divergences in `CC-22-3` and `CC-47-3`, and a newly flagged omission of the CCRA s. 2(1) `"penitentiary"` cross-reference in `CC-25-5`). Per project rules, no encoded rules were modified in this verification run.
