# Verification Summary: `ita-corp-basics` (filed as `second-reading`)

- **Block:** `ita-corp-basics` (`Corporate basics and rates, small business deduction`)
- **Act:** Income Tax Act (`I-3.3`), ss. 123–125.1 and definitions in ss. 2(2), 125(7), 248(1)
- **Statement hash:** `stmt-45399970`
- **Layer:** `second-reading` (independent blind bilingual verification; filed as `second-reading` because the drafter's model family is not recorded in `ita-corp-basics`'s registry entry on `main`, qualifying as `cross-family-judge` Layer 4 if `ita-corp-basics` was not drafted by Google Gemini)
- **Drafter's model family (on `main`):** Not recorded in `docs/rules-blocks.json` (`ita-corp-basics` records `holder: "richardsondx"`, a `second-reading` by `Muse family` in `verifications[0]`, and a `second-reading` by `Google Gemini` in `verifications[1]`, with no drafter model family recorded).
- **Reviewer of record:** Lawyer agent, `Google Gemini` (Gemini 4 Hydrogen High runner + isolated Gemini Pro statutory advisor for hard/borderline calls)
- **Date:** `2026-12-10`
- **Source version:** Income Tax Act (`I-3.3`), Justice Canada XML snapshot `855cdfc` (`2026-11-16`), `lims:pit-date="2026-06-18"`, `lims:lastAmendedDate="2026-06-18"`, `lims:current-date="2026-10-29"`, English and French
- **Raw verdict file:** [`verifications/ita-corp-basics/google-gemini-4-hydrogen-2026-12-10.json`](google-gemini-4-hydrogen-2026-12-10.json)

## Scope & Mechanical Layers

- **Rules judged:** 61 of 61 rules (`488` fields: `kind`, `actor`, `statement`, `conditions`, `amounts`, `formula`, `overrides`, `defLinks`), English and French.
- **Anchor verification:** Every `wrong`, `missing`, and `contestable` verdict is anchored to a verbatim substring of the rule's own official English or French section text (`0` anchor failures).
- **Mechanical pre-pass (Layers 0–2):**
  - `python3 tools/rules_ita-corp-basics.py`: `61 rules, 23 override edges, 103 definition links`; all quote, override-words, section, defLink, and formula checks pass.
  - `python3 tools/check_golden.py --committed-only`: PASSED.
  - `python3 tools/check_counts.py`: PASSED.
  - `lake env lean CaLaw/Rules/CorpBasics.lean`: clean exit 0 (21 golden theorems, 6 interaction theorems, kernel invariants).
  - `lake env lean CaLaw/Rules/CorpBasicsProperties.lean`: clean exit 0 (2 unused-variable warnings on `sbd_monotone_amtA` for `hb`, `hl`).
  - `lake env lean tests/boundary/BoundaryCorpBasics.lean`: clean exit 0 (63 boundary theorems over 20 formula rules; `tools/boundary.py` notes 2 value-inert single-node flips on `ITA-125-5.1` inner `excess` nodes).
  - `tools/accounting.py` (run without a `--vars` file): `61 rules, 156 unaccounted items` (`143 D1`, `10 T1`, `1 T4`, `2 N1`), adjudicated per rule in the JSON record (`ITA-123.3` `2/3` and `ITA-125-6.3` `1/2` `N1` flags, `T4` on prose `ITA-125-7-AAII`, `T1` conditional/external flags, and compound-term/shared-text `D1` flags separated from genuine missing `defLinks`).
  - `tools/comparators.py` (EN+FR): `20 formula rules, 5 unaccounted items`, all on `ITA-125-5.1` (`4 C1` flags on `$10,000,000` and `$50,000` inner floors + `1 EN/C2` matcher false positive on `$90,000`).

## Findings Summary

- **Rules clean on all 8 fields:** `10` of `61` (`ITA-2-2`, `ITA-248-CORP`, `ITA-248-TAXPAYER`, `ITA-248-CCPC`, `ITA-248-CANCORP`, `ITA-248-PRIVCORP`, `ITA-124-4-PROV`, `ITA-124-4-TIEP`, `ITA-125-6.3`, `ITA-125-8`)
- **Fields:** `424 ok`, `1 wrong`, `53 missing`, `10 contestable` (`488` total)

| Field | `ok` | `wrong` | `missing` | `contestable` |
| --- | ---: | ---: | ---: | ---: |
| `kind` | 60 | 1 | 0 | 0 |
| `actor` | 61 | 0 | 0 | 0 |
| `statement` | 61 | 0 | 0 | 0 |
| `conditions` | 54 | 0 | 4 | 3 |
| `amounts` | 60 | 0 | 1 | 0 |
| `formula` | 60 | 0 | 0 | 1 |
| `overrides` | 53 | 0 | 2 | 6 |
| `defLinks` | 15 | 0 | 46 | 0 |

### Substantive Defects & Escalations

1. **`ITA-125-4` (`kind` `wrong`, `conditions` `missing`, `amounts` `missing`, `overrides` `contestable`, `defLinks` `missing`):**
   - `kind`: `"the Minister shall, for the purpose of this section, allocate an amount ... The total amount so allocated must equal..."` is a mandatory statutory **`duty`**, not a permissive `power`.
   - `conditions` / `amounts`: leaves `conditions: []` and `amounts: []`, omitting the 30-day written-notice failure-to-file precondition, `"30 days"` deadline, and mandatory aggregate ceiling.
   - `overrides`: `contestable` on counterfactual `"if none of the corporations were associated ... and if this Act were read without reference to subsections (5) and (5.1)"`.
2. **`ITA-125-5B` (`overrides` `missing`):**
   - Subsection `125(5)`'s opening chapeau `"Notwithstanding subsections (2), (3) and (4)"` governs paragraph `(b)` as well as `(a)` (including unassociated short-year CCPCs); `ITA-125-5B` carries `overrides: []` and omits all three `notwithstanding` edges to `125(2)`, `125(3)`, and `125(4)` (flagged by Layer 1 `T1`).
3. **`ITA-125.1-5` (`overrides` `missing`, bilingual `diverge-shared-meaning`):**
   - Carries the two `deeming` edges, but omits the mandatory `subjectTo` edge for `"subject to paragraph (l) of the definition manufacturing or processing in subsection (3)"` (and notes external `"(other than section 5201 of those Regulations)"`).
4. **`ITA-125-3`, `ITA-125-5A`, `ITA-125-9` (`conditions` `missing`), plus `ITA-123.4-1A`, `ITA-123.4-1C`, `ITA-125.1-1` (`conditions` `contestable`):**
   - `ITA-125-3` types branch `(a)` (`500000 * pct`) unconditionally while leaving `conditions: []` (omitting agreement filing, `<= 100%` ceiling, and `(b)` nil fallback).
   - `ITA-125-5A` types `lesser(blFirst, blPart)` while leaving `conditions: []` (omitting the multi-year/association preconditions).
   - `ITA-125-9` omits its two-part anti-avoidance trigger from `conditions: []`.
   - `ITA-123.4-1A`, `ITA-123.4-1C`, and `ITA-125.1-1` leave formula-branch / CCPC-only triggers out of `conditions`.
5. **`ITA-125-5.1` (`formula` `contestable` + Escalation #1 + `gapCall` for ITA s. 257(1)):**
   - The inner subtractions `0.225% × (C – $10 million)` and `D/$500,000 × 5(E − $50,000)` lack `"if any"` floor words in `125(5.1)(a)` and `(b)`, yet are encoded as `excess` under a marked convention relying implicitly on the `"Business limit reduction"` heading and unencoded ITA s. 257(1). Marked `contestable` with an escalation and a `gapCall` for ITA s. 257(1) (corresponding to 4 of the 5 `comparators.py` `C1` flags).
6. **Other `overrides` `contestable` (5 rules, plus `ITA-125-4` above = 6 total):**
   - Counterfactual calculation instructions (`ITA-123.1-SURTAX` `"as if subsection 124(1) ... were read without reference to..."`, `ITA-125.1-2` `"if the definition ... were read without reference to paragraph (h) ... and if subsection (5) applied..."`, plus `ITA-125-4` above): contestable between `overrides: []` and non-encoded `deeming` edges (`targetEncoded: false`).
   - `ITA-123.4-1A` (`"for greater certainty..."` parenthetical), `ITA-248-BUSINESS` (`"except for the purposes of..."`), and `ITA-123-1` (`"except where otherwise provided"`).
7. **`defLinks` (`46` rules `missing`, Pattern 17):**
   - Substantive missing links to encoded definitions in the same slice: `ITA-123.3` & `ITA-123.4-1B` (`ITA-125-1A`, `ITA-125-1B`, `ITA-125-2`), `ITA-123.4-1A` (`ITA-123.4-1B`, `ITA-123.4-1C`), `ITA-124-3` (`ITA-2-2`), `ITA-125-1A` (`ITA-125-7-CCPC`, `ITA-248-BUSINESS`), `ITA-125-3` (`ITA-125-2`), `ITA-125-3.1`, `ITA-125-3.2`, `ITA-125-4`, `ITA-125-5A` (`ITA-125-3`, plus `ITA-125-5A/5B/5.1` on `ITA-125-4`), `ITA-125-7-AAII` (`ITA-125-7-SIB`, `ITA-248-PRIVCORP`), `ITA-125-7-SPBL` (`ITA-125-7-SPI`, `ITA-125-7-CCPC`), `ITA-125-7-SPI` (`ITA-125-1A`, `ITA-248-PRIVCORP`, `ITA-125-7-AB`), `ITA-125-7-SCI` (`ITA-248-PRIVCORP`, `ITA-125-7-AB`), `ITA-125-6`, `ITA-125-6.2`, `ITA-125-7-SPL`, `ITA-125-10`, `ITA-125.1-3-MP`, `ITA-125.1-4` (`ITA-125-7-AB`), and `ITA-125-7-PSB`, `ITA-125-7-SFFI` (`ITA-248-BUSINESS`); plus `ITA-248-CORP` on 43 rules that use standalone `"corporation"` outside compound defined terms.

### Bilingual Pass (*R. v. Daoust*, all 61 rules)

- **57 `agree`**, **3 `diverge-shared-meaning`**, **1 `diverge-escalate`**:
  - **`ITA-125-6` (`diverge-escalate`, Escalation #2):** EN deems each partnership's active business income nil except the greatest (`"as if all amounts ... were nil except for the greatest of those amounts"`), cleanly fixing both `L` and `K`/`G(i)` when ownership shares differ; FR deems `"le revenu total"` of all those partnerships equal to the highest single partnership's income, leaving unequal-share allocations and tied maxima across differing shares unresolved.
  - **`ITA-248-CORP` (`diverge-shared-meaning`):** EN `"includes an incorporated company"` vs FR exhaustive `"Sauf dans l’expression société de personnes , s’entend d’une personne morale, y compris une compagnie"`.
  - **`ITA-123.1-SURTAX` (`diverge-shared-meaning`):** EN `"as if subsection 124(1) ... were read without reference to..."` vs FR `"compte non tenu ... ni de la mention « dans une province » au paragraphe 124(1)"`.
  - **`ITA-125.1-5` (`diverge-shared-meaning`):** EN narrows Regulations deeming `"to that subsection other than the description of B"` vs FR `"à ce paragraphe"`; narrower EN reading governs under *R. v. Daoust*.

## Disagreements with Prior Runs

### 1. Against the Muse second-reading record (`docs/rules-blocks.json`)

Compared against the Muse second-reading record (`39 rules right on every field`, `kind 0`, `actor 0` after 26 fixes):
- **`ITA-125-4` `kind`:** Prior run accepted `power`; this run finds **`wrong`** (`duty`).
- **`ITA-125-5.1` `formula`:** Prior run accepted the inner flooring convention as `ok`; this run finds **`contestable`** with an escalation and a `gapCall` for ITA s. 257(1).
- **`ITA-125-3`, `ITA-125-4`, `ITA-125-5A`, `ITA-125-9` `conditions`:** Prior run accepted `[]`; this run finds **`missing`** (and **`contestable`** on `ITA-123.4-1A`, `ITA-123.4-1C`, `ITA-125.1-1`).
- **`ITA-125-4` `amounts`:** Prior run accepted `[]`; this run finds **`missing`** (`"30 days"`).
- **`ITA-125-5B`, `ITA-125.1-5` `overrides`:** Prior run accepted both; this run finds **`missing`** on both (shared `125(5)` `notwithstanding` chapeau on `ITA-125-5B`; `subjectTo` edge to `125.1(3)(l)` on `ITA-125.1-5`), plus **`contestable`** on `ITA-123.1-SURTAX`, `ITA-125-4`, `ITA-125.1-2`, `ITA-123.4-1A`, `ITA-248-BUSINESS` (prior run adjudicated `ok`), and `ITA-123-1` (prior run adjudicated `ok`).
- **`defLinks` (`46` rules):** Prior run accepted `defLinks` post-fix; this run finds substantive missing links (detailed above) plus standalone `ITA-248-CORP`.
- **Earlier run's not-checked items covered here:** Prior second reading did not judge the French statutory text; this run ran a full bilingual pass across all 61 rules, identifying 3 `diverge-shared-meaning` items and 1 `diverge-escalate` item (`ITA-125-6`).

### 2. Against the prior blind Google Gemini run (`verifications/ita-corp-basics/google-gemini-2026-12-10.md`, PR #99)

Both runs independently agreed on `ITA-125-4` (`kind` `wrong`, `conditions` `missing`, `amounts` `missing`, `overrides` `contestable`), `ITA-125-3` (`conditions` `missing`), `ITA-125-5A` (`conditions` `missing`), `ITA-125-5B` (`overrides` `missing`), `ITA-125-9` (`conditions` `missing`), `ITA-125.1-5` (`overrides` `missing` + EN/FR `diverge-shared-meaning`), and most missing in-block `defLinks`. Key disagreements:
- **`ITA-125-7-SPBL.statement` & `ITA-125.1-3-MP.statement`:** PR #99 judged both `wrong` (pluralization of `partnerships` in `K`/`L` and `"other than by it"` compression in `(l)(ii)`); this run noted `"other than by it"` as minor compression (`ok`) and did not flag `SPBL.statement`.
- **`ITA-125-5.1.formula`:** PR #99 judged all 20 formulas `ok` (`0` defects on `ITA-125-5.1`); this run + isolated `pro` advisor judged `ITA-125-5.1.formula` **`contestable`** with Escalation #1 and a mandatory `gapCall` for ITA s. 257(1).
- **`ITA-125-6` bilingual (`R. v. Daoust`):** PR #99 judged EN/FR `diverge-shared-meaning`; this run + isolated `pro` advisor judged it **`diverge-escalate`** (Escalation #2) because FR's aggregate total cap does not resolve `K`/`L` or `G(i)` when partnerships have unequal ownership shares or tied maxima.
- **`ITA-125.1-2.formula` & `ITA-125-2.formula`:** PR #99 judged both `contestable`; this run judged both `ok` (`sub(amtA, amtB)` matches `125.1(2)`'s `"A - B"` without `"if any"`, and `125(2)` prose is standard where `Expr` lacks boolean branching).
- **Overrides & conditions granularity:** PR #99 marked `overrides` `missing` on `ITA-248-BUSINESS`, `ITA-123-1`, `ITA-123.1-SURTAX`, `ITA-123.4-1A`, `ITA-125-3.1`, `ITA-125-9`, `ITA-125-10`, `ITA-125.1-2`, `ITA-125-7-CCPC` (`11` missing), whereas this run judged `ITA-248-BUSINESS`, `ITA-123-1`, `ITA-123.1-SURTAX`, `ITA-123.4-1A`, `ITA-125.1-2`, `ITA-125-4` `contestable` and `ITA-125-3.1`, `ITA-125-9`, `ITA-125-10`, `ITA-125-7-CCPC` `ok`. Similarly PR #99 marked `conditions` `missing` on `ITA-124-3`, `ITA-125-1A`, `ITA-125-5.2`, `ITA-125-6`, `ITA-125-6.2`, `ITA-125-6.3`, `ITA-125-10`, `ITA-125.1-4` and `amounts` `missing` on `ITA-125-5A` (`2`), `ITA-125-5B` (`51 weeks`), whereas this run kept `definition` rules' prose triggers in `statement` (`ok`, flagging only typed-formula omissions and `ITA-125-4`/`ITA-125-9`).
- **`defLinks` (`46` vs `32`):** This run applied a uniform standalone-term rule for `ITA-248-CORP` (adding `ITA-125-7-AA`, `AB`, `AAII`, `CCPC`, `DM`, `IAB`, `5.2`, `6.1`, `125.1-1`, `125.1-2`, `125-1.1-RATE`, etc.) while excluding compound-term and anaphoric-to-CCPC occurrences (`ITA-125-3`, `ITA-125-5B`), and rejected `ITA-125-5.1 -> ITA-125-5.2` / `ITA-125.1-2 -> ITA-125.1-1` (`defLinks` targets `definition` rules only).
- **Bilingual summary:** PR #99 reported `53 agree, 8 diverge-shared-meaning, 0 diverge-escalate`; this run reported `57 agree, 3 diverge-shared-meaning, 1 diverge-escalate` (`ITA-125-6`).

## Corporate, CBCA & Securities Intersections

- **`ITA-248-CORP` (`corporation` / `société`):** Incorporates corporate personality from corporate statutes such as the Canada Business Corporations Act (CBCA) and provincial corporate legislation (`"incorporated company"` / `"personne morale, y compris une compagnie"`).
- **`ITA-125-7-CCPC`, `ITA-248-CANCORP`, `ITA-248-PRIVCORP`, `ITA-248-SCCPC`:** Status depends on share-capital rights (`"a class of the shares of the capital stock"`), *de jure* / *de facto* corporate control (`"controlled, directly or indirectly in any manner whatever"`), and securities-law public-market status (`"listed on a designated stock exchange"`, `"public corporation"`), intersecting directly with CBCA share-structure/control rules and provincial Securities Acts' reporting-issuer/exchange-listing regimes.

## Not Checked

- **French version:** Checked across all 61 encoded rules (`57 agree`, `3 diverge-shared-meaning`, `1 diverge-escalate`); French texts of provisions outside the closure were not checked.
- **Case law:** Outside the packet by design (e.g., *de facto* control in s. 125(7) `CCPC`, `"pertaining to or incident to"` active business in `IAB`, and `"principal purpose"` in `SIB`).
- **Guidance divergence:** Not checked (CRA Interpretation Bulletins / Income Tax Folios outside the packet).
- **Provisions outside the closure:** 37 `gapCalls` recorded across rules (including ITA ss. 12(10.2), 18(1)(p), 18(2)(c), 34.2, 54.2, 87(2), 88(1), 89(1)/(4)–(12), 91(4), 95(1), 110.6(1)/(14)(f), 115(1), 123.2, 126, 127, 129(4)/(6), 130–131, 135(7), 136–137, 141.1, 181.2–181.4, 186(4), 249(3.1), 251, 256, 257(1), and Income Tax Regulations Parts IV, LII, LXXI, ss. 1104(9), 5201).
- **Versions after the pinned date:** Not checked (`lims:pit-date 2026-06-18`).

## Bottom Line

All mechanical Layer 0–2 checks pass on the committed slice (apart from the 5 already-adjudicated `ITA-125-5.1` comparator items and `accounting.py` items run without a `--vars` file). Field-by-field blind bilingual judging across all 61 rules (`488` fields) finds **`1` `wrong` (`ITA-125-4` `kind`), `53` `missing` (`46` `defLinks`, `4` `conditions`, `2` `overrides`, `1` `amounts`), and `10` `contestable` (`6` `overrides`, `3` `conditions`, `1` `formula`)**, plus **2 escalations** (`ITA-125-5.1` inner floors / s. 257(1); `ITA-125-6` EN vs FR partnership income deeming). No encoded rule or generated file was modified by this verification run.
