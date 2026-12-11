# Second Reading Verification — `ei-regular-benefits`

- **Block:** `ei-regular-benefits` (`E-5.6`, Employment Insurance Act — Part I `ss. 6–55` regular-benefit core)
- **Date:** 2026-12-10
- **Claim issue:** `#103` (`djennings016`)
- **Statement hash:** `stmt-8499d340`
- **Source snapshot:** `laws-lois-xml` commit `855cdfc` (`lims:pit-date` `2026-06-18`), **English and French** (`eng/acts/E-5.6.xml` and `fra/lois/E-5.6.xml`)
- **Methodology:** Independent blind **bilingual (EN/FR)** second reading by a separate `research` subagent that read only `results/ei-regular-benefits-rules.json`, the untruncated official English and French statutory text extracted from Justice Canada XML `E-5.6.xml`, `docs/rule-shape.md`, and `docs/error-patterns.md` (without reading `tools/rules_ei-regular-benefits.py`, `CaLaw/Rules/EiRegularBenefits.lean`, or `CaLaw/Rules/EiRegularBenefitsProperties.lean`).

## Summary Counts

- **Rules checked:** 46 / 46 (English & French)
- **Fields checked:** 368 (46 rules × 8 dimensions)
- **Findings raised:** 18 (5 Errors, 8 Gaps, 5 Minor)
- **Findings sustained and fixed before commit:** 18 / 18
- **Typed formulas verified:** 6 / 6 mathematically exact across both EN and FR (`EIA-14-1`, `EIA-14-1-1`, `EIA-16-4`, `EIA-17`, `EIA-19-2`, `EIA-20-1`)
- **Comparator audit (`tools/comparators.py`, EN & FR):** 6 formula rules, **0 unaccounted items** (`comparators: "run-clean"`).

## Sustained Findings & Fixes Applied

### Errors (5/5 fixed)
1. **`EIA-7-6` (`kind`):** Changed `"exemption"` to `"prohibition"` (disqualifies rather than exempts from a duty).
2. **`EIA-8-2` (`kind`, `actor`):** Changed `"permission"` to `"definition"` with `actor: "the Act"` (automatic statutory period calculation once proved).
3. **`EIA-10-10` (`kind`, `actor`):** Changed `"permission"` to `"definition"` with `actor: "the Act"`.
4. **`EIA-25-1` (`overrides`):** Added `deeming` override edge for Commission-referred training/employment activity.
5. **`EIA-26` (`overrides`):** Added `deeming` override edge for negative statutory deeming (`"are not earnings from employment"` / `"ne sont pas considérées comme rémunération provenant d’un emploi"`).

### Gaps (8/8 fixed)
6. **`EIA-19-1` (`bilingual`, `gaps`):** Recorded substantive EN/FR divergence (`shall ... be deducted` mandatory vs `peut ... être déduite` permissive; `during their waiting period` vs `à l’égard d’une période comprise dans le délai de carence`) in `statement`.
7. **`EIA-29` (`statement`, `overrides`):** Added subpara. `(b.1)(iii)` (business-transfer refusal), deemed leaving dates, `"or taking leave"` in para. `(c)`, and `deeming` edges for `(b)` and `(b.1)`.
8. **`EIA-8-7` (`overrides`):** Added unencoded `exception` edge targeting `"8(4)"`.
9. **`EIA-12-1` (`overrides`):** Added unencoded `subjectTo` edge targeting `"12(3) to (6)"`.
10. **`EIA-12-2` (`kind`, `overrides`):** Changed `"applicationGate"` to `"definition"` and added unencoded `exception` edge targeting `"12(3)"`.
11. **`EIA-16-4` (`overrides`):** Added encoded `exception` edge targeting `"16(1)"` and unencoded `exception` edge targeting `"prescribed percentage (EI Regulations)"`.
12. **Intra-slice `defLinks`:** Wired `EIA-11-1` (`EIA-9`, `EIA-12-1`, `EIA-13`, `EIA-19-2`, `EIA-49-1`), `EIA-14-2` (`EIA-14-1`, `EIA-16-4`, `EIA-19-2`), `EIA-14-4` (`EIA-14-2`), and `EIA-29` (`EIA-30-1`, `EIA-31`, `EIA-32-1`, `EIA-33-1`).
13. **`EIA-7-2`, `EIA-7.1-1`, `EIA-14-2` (`amounts`):** Added `525` lower bound to `EIA-7.1-1` and explicitly recorded intermediate statutory table rows as prose-table debt.

### Minor (5/5 fixed)
14. **`EIA-8-7` (`actor`):** Changed `"the Act"` to `"the Commission"`.
15. **`EIA-31` (`statement`):** Added `"after the suspension begins"` to clause `(c)`.
16. **`EIA-32-1` (`statement`, `conditions`):** Added `"before or after the leave begins"`.
17. **`EIA-28-1` (`gaps`):** Tagged `s. 27(1.1)` as `(unencoded)`.
18. **`EIA-7-6`, `EIA-8-2`, `EIA-12-2`, `EIA-30-1`, `EIA-48-1` (`gaps`):** Consistently tagged external dependencies (`1942 Canada-U.S. Agreement`, `insurable employment`, `s. 59(c)/(d)`, `regional rate`, `ss. 50(2)-(10)`) as named gaps.

## Bilingual Audit Notes (EN/FR)

- High substantive parity across all 46 rules and 100% parity across all 6 typed formulas.
- Notable EN/FR statutory divergences recorded:
  1. **`EIA 19(1)`:** EN `"shall, as prescribed, be deducted"` (mandatory) vs FR `"peut, ainsi qu’il est prévu par règlement, être déduite"` (permissive).
  2. **`EIA 42(1)`:** EN lists 5 prohibited acts (`assigned, charged, attached, anticipated or given as security`); FR lists 4 (omits `"anticipated"`).
  3. **`EIA 26`:** EN includes `"while employed"`; FR says `"dans le cadre d’une mesure de soutien à l’emploi"`.
  4. **`EIA 8(2)`:** EN says `"throughout the week"`; FR says `"pendant une ou plusieurs semaines"`.

## Not Checked

- Unencoded EIA provisions (`s. 2(1)`, `7.1(4)–(7)`, `8(3)–(6)`, `10(3)–(9)/(11)–(15)`, `11(2)–(4)`, `12(3)–(6)`, `14(1.2)/(3)`, `16(2)–(3)`, `19(3)–(4)`, `27(1.1)`, `32(2)`, `33(2)`, `36(2)–(5)`, `42(2)–(3)`, `50(2)–(10)`, `59`, `63`, `Schedule I` cells, and Part I enforcement/overpayments `ss. 38–41.1, 43–47, 51–55`).
- Adjacent blocks (`ei-premiums-earnings`, `ei-special-benefits`).
- *Employment Insurance Regulations* (SOR/96-332), 1942 Canada-U.S. Agreement, and case-law standards.
