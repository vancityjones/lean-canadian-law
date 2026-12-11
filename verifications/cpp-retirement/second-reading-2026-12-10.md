# Second Reading Verification — `cpp-retirement`

- **Block:** `cpp-retirement` (`C-8`, Canada Pension Plan — Part II retirement pension `ss. 44–68`)
- **Date:** 2026-12-10
- **Claim issue:** `#113` (`djennings016`)
- **Statement hash:** `stmt-1b40487f`
- **Source snapshot:** `laws-lois-xml` commit `855cdfc` (`lims:pit-date` `2026-06-18`), **English and French** (`eng/acts/C-8.xml` and `fra/lois/C-8.xml`)
- **Methodology:** Independent blind **bilingual (EN/FR)** second reading by a separate `research` subagent that read only `results/cpp-retirement-rules.json`, the untruncated official English and French statutory text extracted from Justice Canada XML `C-8.xml`, `docs/rule-shape.md`, and `docs/error-patterns.md` (without reading `tools/rules_cpp-retirement.py`, `CaLaw/Rules/CppRetirement.lean`, or `CaLaw/Rules/CppRetirementProperties.lean`).

## Summary Counts

- **Rules checked:** 32 / 32 (English & French)
- **Fields checked:** 256 (32 rules × 8 dimensions)
- **Findings raised:** 21 (5 Errors, 10 Gaps, 6 Minor)
- **Findings sustained and fixed before commit:** 21 / 21
- **Typed formulas verified:** 6 / 6 mathematically exact across both EN and FR (`CPP-45-2`, `CPP-46-1`, `CPP-46-3-1`, `CPP-48p1`, `CPP-48p2`, `CPP-51-1`)
- **Comparator audit (`tools/comparators.py`, EN & FR):** 6 formula rules, **0 unaccounted items** (`comparators: "run-clean"`).

## Sustained Findings & Fixes Applied

### Errors (5/5 fixed)
1. **`CPP-46-3` (`overrides`):** Added `deeming` edge for `"the time interval is deemed never to exceed five years"`.
2. **`CPP-46-3` (`amounts`):** Added `5 years maximum deemed actuarial interval (60 months)`.
3. **`CPP-67-4` (`statement`, `overrides`):** Fixed off-by-one-month error: changed `"age-60 month"` to `"the month before the month in which the contributor reached age 60"` (so commencement in the following month under `s. 67(3.1)(b)` lands at age 60).
4. **`CPP-67-4` (`amounts`):** Added `60` age threshold to `amounts`.
5. **`CPP-46-2` (`defLinks`):** Added `"CPP-49"` (contributory period).

### Gaps (10/10 fixed)
6. **`CPP-46-2` (`overrides`):** Added `subjectTo` edges to `46(3)`, `46(4)`, `46(5)`, and `46(6)`.
7. **`CPP-46-3`, `CPP-46-3-1`, `CPP-46-4` (`defLinks`):** Added `"CPP-46-2"`.
8. **`CPP-46-6` (`overrides`):** Added `exception` displacement edges targeting `46(3)` and `46(3.1)`.
9. **`CPP-44-1` (`statement`, `gaps`):** Extended partial-coverage summary from paras. `(b)-(f)` to `(b)-(h)` (adding post-retirement and post-retirement disability benefits).
10. **`CPP-48-2` (`conditions`, `statement`):** Added minimum-months floor (cannot reduce contributory period below basic number of contributory months, subject to subparas. `(i)-(ii)` exceptions).
11. **`CPP-48-2` (`defLinks`):** Added `"CPP-50"` and `"CPP-51-1"`.
12. **`CPP-51-1` (`statement`, `gaps`):** Marked disability drop-in branches (`ss. 51.1/51.2`), post-age-60 disability branch `B(a)`, and `s. 43.1` (MPEA) as partial coverage / named gaps.
13. **`CPP-67-1`, `CPP-67-2`, `CPP-67-3-1` (`conditions`):** Populated explicit statutory prerequisites and prose-condition debt markers.
14. **`CPP-67-2` (`amounts`, `statement`):** Added `12` (`12th month preceding month following application = 11 months retroactive`) and aligned phrasing to statute.
15. **`CPP-67-3-1` (`statement`):** Added the age-65 floor (`"but in no case earlier than the month of reaching age 65"`).

### Minor (6/6 fixed)
16. **`CPP-67-3-1` (`bilingual`, `statement`):** Recorded the EN/FR divergence (`"when they applied"` vs `"au moment de la réception"` / `"avant la réception"`) and removed the erroneous `"(para. (d) partial coverage)"` tag.
17. **`CPP-46-1` (`overrides`, `defLinks`):** Added `subjectTo -> 46(5)` and `"CPP-47"`.
18. **`CPP-48p1`, `CPP-48p2` (`defLinks`):** Added `"CPP-51-1"`.
19. **`CPP-47`, `CPP-48-1` (`conditions`):** Surfaced pre-1976 / post-1975 temporal conditions.
20. **`CPP-60-2` (`conditions`, `gaps`):** Added non-death-benefit / pre-death entitlement condition and named CPP Regulations as a gap.
21. **`CPP-45-2`, `CPP-46-4`, `CPP-48-2`, `CPP-49` (`gaps`):** Tagged remaining external references (`CPP Regulations`, `s. 55/55.1`, `F2` cap of 1, `s. 42(1)` definitions, `basic exemption`).

## Bilingual Audit Notes (EN/FR)

- Full substantive parity on 30 of 32 provisions and 6 of 6 typed formulas.
- Notable EN/FR statutory divergences documented:
  1. **`CPP 67(3.1)(b)–(c)` (Substantive divergence):** EN tests age 65 **`"when they applied"`**, whereas FR tests **`"au moment de la réception"`** (`(b)`) and **`"avant la réception"`** (`(c)`).
  2. **`CPP 51(1)` `B(a)` `C`:** EN says `"a benefit"` whereas FR specifies `"une pension d’invalidité"` (functionally equivalent in context).

## Not Checked

- Unencoded CPP provisions (`ss. 42(1), 43, 43.1, 46(5), 48(3)–(4), 51.1–52.2, 55–55.1, 60(2.1)–(2.2), 62, 65(2)–(3), 65.1, 66.1(1.1)–(2), 114(1)`).
- Sibling blocks (`cpp-contributions`, `cpp-disability`, `cpp-survivor-death`, `cpp-adjustments-admin`).
- *Canada Pension Plan Regulations* (C.R.C., c. 385), QPP, and SST / Federal Court case law.
