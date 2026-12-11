# Second Reading Verification — `ita-international`

- **Block:** `ita-international` (`I-3.3`, Income Tax Act — Part XIII withholding `ss. 212–218.3` and foreign affiliate rules `ss. 90–95, 113`)
- **Date:** 2026-12-10
- **Claim issue:** `#97` (`djennings016`)
- **Statement hash:** `stmt-db3056e9`
- **Source snapshot:** `laws-lois-xml` commit `855cdfc` (`lims:pit-date` `2026-06-18`), **English and French** (`eng/acts/I-3.3.xml` and `fra/lois/I-3.3.xml`)
- **Methodology:** Independent blind **bilingual (EN/FR)** second reading by a separate `research` subagent that read only `results/ita-international-rules.json`, the untruncated official English and French statutory text extracted from Justice Canada XML, `docs/rule-shape.md`, and `docs/error-patterns.md` (without reading `tools/rules_ita-international.py`, `CaLaw/Rules/International.lean`, or `CaLaw/Rules/InternationalProperties.lean`).

## Summary Counts

- **Rules checked:** 32 / 32 (English & French)
- **Fields checked:** 256 (32 rules × 8 dimensions: `kind`, `actor`, `conditions`, `statement`/`consequence`, `overrides`, `gaps`, `formula`/`amounts`, `bilingual`/`quote`/`defLinks`)
- **Findings raised:** 10 (4 Errors, 3 Gaps, 3 Minor)
- **Findings sustained and fixed before commit:** 10 / 10
- **Typed formulas verified:** 11 / 11 clean across both EN and FR (`ITA-212-1`, `ITA-212-2`, `ITA-212-5`, `ITA-212-5-1`, `ITA-212.1-1-1`, `ITA-218.3-2`, `ITA-91-4`, `ITA-91-5`, `ITA-113-1-A1`, `ITA-113-1-B`, `ITA-113-1-C`).

## Sustained Findings & Fixes Applied

### Errors (4/4 fixed)
1. **`ITA-212-1` (`overrides`):** Added encoded `exception` edge targeting `212(5)` (`"an amount to which subsection (5) would apply"`) for subpara. `212(1)(d)(xii)`.
2. **`ITA-212-13-1` (`overrides`):** Added the missing third `deeming` edge for para. `212(13.1)(a.1)` (`"is deemed in respect of the amount to be a person"`).
3. **`ITA-216-1` (`overrides` / `statement`):** Added `exception` (saving) edge for `"without affecting the liability of the non-resident person for tax otherwise payable under Part I"` and noted the saving in `statement`.
4. **`ITA-93-1` (`overrides`):** Added the missing para. `93(1)(b)` `deeming` edge (`"deemed to be equal to the amount, if any, by which"`) and `exception` edge targeting `53(1)(a)` (`"except for the purposes of paragraph 53(1)(a)"`).

### Gaps (3/3 fixed)
5. **`ITA-214-3` (`statement`):** Corrected inaccurate `"paras. (e)-(q)"` to `"paras. (b)-(l) (including the 90-day timing rule in subpara. (f)(i)(B))"` as partial coverage.
6. **`ITA-212-5` (`conditions`):** Added payer Canadian-residency condition and the `"to the extent that the amount relates to that Canadian use or reproduction"` extent limit.
7. **`ITA-92-1` (`overrides`):** Added unencoded `exception` edge targeting `95(2)(f.11)(ii)(D)`.

### Minor (3/3 fixed)
8. **`ITA-91-1` (`statement`):** Widened `"the CFA's foreign accrual property income"` to `"any CFA's foreign accrual property income"` (capturing lower-tier CFAs).
9. **`ITA-95-1-FAPI` (`defLinks`):** Added `"ITA-95-1-CFA"` alongside `"ITA-95-1-FA"`.
10. **`ITA-113-1-A1` (`statement`):** Added `"non-business-income tax definition in s. 126(7)"` to the named gaps.

## Bilingual Audit Notes (EN/FR)

- Full substantive parity confirmed across all 32 rules and all 11 typed formulas (rates, offsets, thresholds, deadlines, comparators, and floor semantics match identically between EN and FR).
- Notable official Justice Canada XML EN/FR divergences observed (none affecting the 11 typed formulas):
  1. `ITA 212(1)(r)(i)`: EN cites `paragraph 56(1)(q)` (RESP), whereas FR prints `l’alinéa 56(1)g)`.
  2. `ITA 92(1)(a)`: FR attaches `"par l’effet de l’application de la division 95(2)f.11)(ii)(D)"` to the counterfactual baseline rather than the cause of the excess.
  3. Unencoded prose sub-formulas in `212.1(1.1)(b)`, `93(1)(b)`, and `95(1) FAPI F.1(b)` use `"the amount, if any, by which"` in EN vs bare `"l’excédent"` in FR (relying on s. 257).
  4. `ITA 95(4) direct equity percentage`: EN writes `"the proportion of 100"` while FR writes `"le pourcentage"` without printing `100` (substantively identical).

## Comparator Audit (`tools/comparators.py`) Adjudication

`tools/comparators.py` ran against both English (`eng/acts/I-3.3.xml`) and French (`fra/lois/I-3.3.xml`) official XML over the 11 formula rules and emitted 4 `C1` findings, all adjudicated as non-defect false positives where the statute writes fractional/integer words rather than dollar figures:
- **`ITA-113-1-A1` (`en/C1`, `fr/C1` on `1/2`):** Statutory text states *"exceeds one-half"* / *"l'excédent ... sur ... une demie"* (`rtf - 1/2`), written in words rather than a dollar literal.
- **`ITA-113-1-B` (`en/C1`, `fr/C1` on `1`):** Statutory text states *"exceeds one"* / *"l'excédent ... sur ... l'unité"* (`rtf - 1`), written in words rather than a dollar literal.

## Not Checked

- Unencoded ITA cross-references (`ss. 15, 18.2, 18.21, 18.4, 21, 40, 53, 56, 74.1–75, 80, 80.4, 81, 88, 89(1), 90(7)–(15), 91(2)–(3), 93.1, 94, 94.1, 95(1) unencoded defs, 95(2), 96, 102, 104, 112, 123, 123.4, 126(7), 130.1, 131, 132.1, 133, 143.1, 146–149, 150, 186, 212(13), 214(13)(c), 214(15), 216(4), 216.1, 217(1)/(3)–(6), 218.3(1), 248(1), 251, 257`).
- Income Tax Regulations Part LIX (`Regs. 5900–5911`) and para. `214(13)(c)` regulations.
- Bilateral income tax treaties and the MLI.
- Case law (*de jure* control, factual non-arm's length, residency, beneficial ownership).
