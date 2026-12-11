# Second Reading Verification — `cpp-disability`

- **Block:** `cpp-disability` (`C-8`, Canada Pension Plan — Part II disability benefits `ss. 42(2), 44, 56, 59, 59.2, 69–70.1, 74–76`)
- **Date:** 2026-12-10
- **Claim issue:** `#115` (`djennings016`)
- **Statement hash:** `stmt-207a56b5`
- **Source snapshot:** `laws-lois-xml` commit `855cdfc` (`lims:pit-date` `2026-06-18`), **English and French** (`eng/acts/C-8.xml` and `fra/lois/C-8.xml`)
- **Methodology:** Independent blind **bilingual (EN/FR)** second reading by a separate `research` subagent that read only `results/cpp-disability-rules.json`, the untruncated official English and French statutory text extracted from Justice Canada XML `C-8.xml`, `docs/rule-shape.md`, and `docs/error-patterns.md` (without reading `tools/rules_cpp-disability.py`, `CaLaw/Rules/CppDisability.lean`, or `CaLaw/Rules/CppDisabilityProperties.lean`).

## Summary Counts

- **Rules checked:** 26 / 26 (English & French)
- **Fields checked:** 208 (26 rules × 8 dimensions)
- **Findings raised:** 19 (10 Errors, 6 Gaps, 3 Minor)
- **Findings sustained and fixed before commit:** 19 / 19 (`s. 75(2)` rebuttable 20%-parenting-time presumption intentionally deferred and explicitly noted as a named gap)
- **Typed formulas verified:** 7 / 7 algebraically and numerically exact across both EN and FR (`CPP-44-2-1`, `CPP-56-1`, `CPP-56-2`, `CPP-56-3`, `CPP-59-1`, `CPP-59-2`, `CPP-59p2`)
- **Comparator audit (`tools/comparators.py`, EN & FR):** 7 formula rules, **0 unaccounted items** (`comparators: "run-clean"`).

## Sustained Findings & Fixes Applied

### Errors (10/10 fixed)
1. **`CPP-42-2` (`overrides`, `statement`):** Added the missing first `deeming` edge (positive onset/cessation deeming date) and updated `statement` to include cessation of disability and explicit coverage of `44(1)(b)(ii)` late applicants.
2. **`CPP-44-1-DIS` (`statement`, `conditions`):** Rewrote `statement` and `conditions` to track all three pathways (`(i)` MQP, `(ii)` late app, `(iii)` `s. 55/55.1` credit-split) for `(b)`, `(e)`, and `(h)`, corrected `(e)` to `disabled contributor`, and added the post-2018 cutoff for `(h)(i)`.
3. **`CPP-44-2` (`statement`):** Corrected `(i.1)` to require **base contributions for ≥ 25 calendar years** (≥ 3 in last 6), added `< 6 years` branch of `(a)(i)`, and added post-cessation pathway `(a)(ii)`.
4. **`CPP-44-2-2` (`statement`, `conditions`):** Corrected para. `(c)` to the actual prior-year counterfactual onset test under `44(1)(b)(ii)`.
5. **`CPP-44-4` (`statement`):** Corrected `(b)` to require base contributions for ≥ 25 calendar years, added post-cessation pathway `(c)`, and noted applicability to `44(1)(e)` where PRDB is payable.
6. **`CPP-69` (`overrides`, `statement`):** Added encoded `exception` edge targeting `42(2)` (`15 months` → `12 months` for repeat disability within 5 years) and updated `statement`.
7. **`CPP-69` (`amounts`):** Added `12` months reduced lookback cap.
8. **`CPP-70p01` (`overrides`, `statement`):** Added encoded `exception` edge targeting `42(2)` (`15 months` → `12 months`) and updated `statement`.
9. **`CPP-70p01` (`amounts`):** Added `12` months reduced lookback cap.
10. **`CPP-74-2` (`statement`, `amounts`):** Added the binding 12th-month-preceding-month-following-receipt retroactivity ceiling to `statement` and `12` to `amounts`.

### Gaps (6/6 addressed)
11. **`defLinks` across 9 rules (`CPP-44-1-DIS`, `CPP-44-2`, `CPP-44-2-1`, `CPP-44-2-2`, `CPP-56-5`, `CPP-69`, `CPP-70-1`, `CPP-70p01`, `CPP-70p02`):** Wired missing intra-slice `CPP-42-2`, `CPP-44-2`, `CPP-44-2-2`, and `CPP-44-4` links.
12. **`CPP-44-1-DIS` (`overrides`):** Added in-slice `subjectTo` edges to `59(1)`, `59.2`, `70(3)`, `74(2)` and an unencoded `subjectTo` edge for out-of-slice Part II provisions (e.g., `s. 60(1)`).
13. **`CPP-44-2`, `CPP-44-2-2`, `CPP-44-4` (`overrides`):** Added unencoded `exception` edges targeting `"20(2)"` (`"calculated without regard to subsection 20(2)"`).
14. **`CPP-70p1-2` (`overrides`):** Added unencoded `subjectTo` edge targeting `"60(2), (4), (5) and (8) to (12)"`.
15. **`CPP-75-1` (`s. 75(2)`):** Kept `s. 75(2)` decision-making responsibility presumption explicitly noted as a deferred named gap.
16. **`CPP-44-1-DIS`, `CPP-44-2-2`, `CPP-56-4` (`gaps`):** Added explicit named-gap tags for `ss. 55/55.1`, `s. 42(1)` definitions, `s. 20(2)`, and `ss. 50–51`.

### Minor (3/3 fixed)
17. **`CPP-56-4` (`overrides`):** Split `"48(2) and (4)"` into two separate `subjectTo` edges (`"48(2)"` and `"48(4)"`).
18. **`CPP-44-2` (`amounts`):** Added `18` minimum age starting contributory period (para. `(b)`).
19. **`CPP-70-3` (`statement`):** Rephrased `"cancellation within 6 months"` to `"cancellation within the prescribed period under s. 66.1, cpp-retirement / CPP Regulations"`.

## Bilingual Audit Notes (EN/FR)

- Full substantive parity on all 7 typed formulas, rates, dollar amounts, age thresholds, and waiting periods.
- Notable official XML EN/FR drafting nuances recorded:
  1. `s. 59(1)(b)` (1992 historical child's benefit): EN multiplies `$113.14 × ratio + $35`, whereas FR writes `"majoré du montant fixé aux termes du sous-alinéa c)(ii) plus trente-cinq dollars"` (post-1992 typed formula in `(c)` is identical in EN and FR).
  2. `s. 70.01(a)` (repeat PRDB commencement): EN places `"after December 2018"` on onset month vs FR placing `"postérieur à décembre 2018"` on payable month.
  3. `s. 70.1(2)`: FR uses explicit subordination `"est assujettie ... aux paragraphes 60(2), (4), (5) et (8) à (12)"`.

## Not Checked

- Unencoded CPP provisions (`s. 42(1)` defs, `ss. 56(3.1)–(3.2)`, `ss. 70.1(3)–(10)`, `s. 75(2)`), sibling blocks (`cpp-contributions`, `cpp-retirement`, `cpp-survivor-death`, `cpp-adjustments-admin`), CPP Regulations, and case law (*Villani* / *Inclima*).
