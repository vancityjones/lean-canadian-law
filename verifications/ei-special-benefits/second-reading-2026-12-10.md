# Second Reading Verification — `ei-special-benefits`

- **Block:** `ei-special-benefits` (`E-5.6`, Employment Insurance Act — Part I special benefits `ss. 12(3)–(4.1), 21–24` and Part VIII.1 `s. 153.1`)
- **Date:** 2026-12-10
- **Claim issue:** `#111` (`djennings016`)
- **Statement hash:** `stmt-c065f679`
- **Source snapshot:** `laws-lois-xml` commit `855cdfc` (`lims:pit-date` `2026-06-18`), **English and French** (`eng/acts/E-5.6.xml` and `fra/lois/E-5.6.xml`)
- **Methodology:** Independent blind **bilingual (EN/FR)** second reading by a separate `research` subagent that read only `results/ei-special-benefits-rules.json`, the untruncated official English and French statutory text extracted from Justice Canada XML `E-5.6.xml`, `docs/rule-shape.md`, and `docs/error-patterns.md` (without reading `tools/rules_ei-special-benefits.py`, `CaLaw/Rules/EiSpecialBenefits.lean`, or `CaLaw/Rules/EiSpecialBenefitsProperties.lean`).

## Summary Counts

- **Rules checked:** 35 / 35 (English & French; `s. 23.1(1)` repealed in 2017 and excluded)
- **Fields checked:** 280 (35 rules × 8 dimensions)
- **Findings raised:** 18 (6 Errors, 5 Gaps + `EIA-24-1` note, 7 Minor)
- **Findings sustained and fixed before commit:** 18 / 18
- **Typed formulas verified:** 5 / 5 exact across both EN and FR (`EIA-23-4-STD`, `EIA-23-4-EXT`, `EIA-23.1-8`, `EIA-23.2-8`, `EIA-23.3-6`)

## Sustained Findings & Fixes Applied

### Errors (6/6 fixed)
1. **`EIA-12-4-1` (`overrides`):** Added `notwithstanding` edges (`"Even if more than one claim is made under this Act, at least one of which is made under section 23.1"`) targeting `"23.1(2)"` (encoded) and `"152.06"` (unencoded).
2. **`EIA-23.1-5` (`overrides`):** Added `subjectTo` edges targeting `"23.1(2)"` and `"23.1(4)"` (both encoded).
3. **`EIA-23.1-4` (`amounts`):** Added `52`-week benefit window (`subpara. (4)(b)(iii)`).
4. **`EIA-23.2-3` (`amounts`):** Added `52`-week benefit window (`subpara. (3)(b)(iii)`).
5. **`EIA-23.3-3` (`amounts`):** Added `52`-week benefit window (`subpara. (3)(b)(iii)`).
6. **`EIA-23.2-6` (`conditions`, `statement`, `gaps`):** Added disjunctive branch para. `(c)` (prescribed requirements, EI Regulations named gap) and timing qualifiers in paras. `(a)` and `(b)`.

### Gaps (5/5 + `EIA-24-1` note fixed)
7. **`EIA-22-1`, `EIA-23-1`, `EIA-23.1-2`, `EIA-23.2-1`, `EIA-23.3-1` (`overrides`):** Expanded `"subject to this section"` to emit one intra-slice `subjectTo` edge per encoded sibling subsection.
8. **`EIA-22-2`, `EIA-23-2`, `EIA-23.1-4` (`overrides`):** Expanded `"Subject to section 12"` to target `12(4)` (`EIA-22-2`), `12(4)` + `12(4.01)` (`EIA-23-2`), and `12(4.1)` (`EIA-23.1-4`).
9. **`EIA-23-4-STD` & `EIA-23-4-EXT` (`statement`, `gaps`):** Added prescribed disagreement-division rule and named `ss. 152.05, 152.14` (`ei-self-employed-fishing`) as gaps.
10. **`EIA-23.3-8` (`overrides`, `statement`):** Added unencoded `exception` edge targeting `"152.06"` and named `s. 152.062(3)` as a gap.
11. **`EIA-23.1-8`, `EIA-23.2-8`, `EIA-23.3-6` (`formula`, `gaps`) & `EIA-24-1`:** Recorded `"2-claimant formula projection; 3+ claimant sharing is a named modeling limit"` on all three caregiver sharing rules, and marked paras. `(e)–(i)` as partial coverage on `EIA-24-1`.

### Minor (7/7 fixed)
12. **`EIA-22-1`, `EIA-23-1`, `EIA-23.1-2`, `EIA-23.2-1`, `EIA-23.3-1` (`overrides`):** Widened `target` from `"18(1)"` to `"18"`.
13. **`EIA-12-4-01` (`conditions`):** Populated combined Part I / `s. 152.05` claim trigger.
14. **`EIA-21-1` (`conditions`):** Added ongoing incapacity condition (`"while unable to work for that reason"`).
15. **`EIA-23-FIRST` (`actor`):** Broadened `actor` to `"both claimants (or the claimant and the Part VII.1 individual) claiming parental benefits for the same child(ren)"`.
16. **`EIA-23.2-6` (`actor`):** Broadened `actor` to `"a claimant claiming critically ill child benefits under section 23.2"`.
17. **`EIA-23.1-2` (`gaps`):** Noted subparas. `(a)(i)–(iii)` partial coverage and `s. 10(4)/(5)` (`ei-regular-benefits`) as a named gap.
18. **`EIA-153.1-1` (`conditions`, `statement`):** Added `"Governor in Council approves the regulations"` and marked paras. `(a)–(b)` partial coverage.

## Comparator Audit (`tools/comparators.py`) Adjudication

`tools/comparators.py` ran against both English (`eng/acts/E-5.6.xml`) and French (`fra/lois/E-5.6.xml`) official XML over the 5 formula rules and emitted 14 `C1` findings (`40, 35, 69, 61, 26, 35, 15` weeks, EN & FR). All 14 are adjudicated as non-defect duration-cap false positives: the statutory text states week-count caps (*"up to a maximum of 40/69/26/35/15 weeks"* / *"jusqu'à concurrence de 40/69/26/35/15 semaines"*), whereas `comparators.py` scans dollar-amount comparator phrases.

## Bilingual Audit Notes (EN/FR)

- Full substantive parity across all 35 rules and all 5 typed formulas.
- Notable drafting nuances documented: (1) retroactive certification onset phrasing in `23.1(2)(a)(ii)`, `23.1(4)(a)(ii)`, `23.2(3)(a)(ii)`, `23.3(3)(a)(ii)` (EN *"day from which"* vs FR *"jour où"*); (2) medical practitioner scope in `23.2(2)`/`23.3(2)` (EN *"medical practitioners"* vs FR *"spécialistes de la santé"*); (3) `21(1)` cessation trigger explicitly mentions incapacity in FR; (4) `12(4)/(4.01)/(4.1)` use maximum framing in EN vs prohibitive framing in FR.

## Not Checked

- Unencoded subsections in `ss. 12, 22, 23, 23.1, 23.2, 23.3, 24, 153.1` (`s. 23.1(1)` repealed).
- Cross-block provisions: `ei-regular-benefits`, `ei-premiums-earnings`, `ei-self-employed-fishing`.
- *Employment Insurance Regulations* (SOR/96-332) and case law.
