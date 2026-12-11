# Second Reading — `ita-cca` (2026-12-10)

- **Block:** `ita-cca` (Capital Cost Allowance — Income Tax Act `I-3.3` ss. 13, 20(1)(a), 20(16)–(16.1) and Income Tax Regulations `C.R.C., c. 945` Part XI ss. 1100–1102 / Schedule II)
- **Claim issue:** #82
- **Statement hash:** `stmt-264e53ef`
- **Role / Model:** Independent blind second reading (Layer 3), separate subagent run (same-family Gemini 4 Neon, blind to `tools/rules_ita-cca.py` and drafting context; saw only `results/ita-cca-rules.json`, official XML text extracts, `docs/rule-shape.md`, and `docs/error-patterns.md`).
- **Date:** 2026-12-10

## Verdict Summary (Pre-Fix Draft)

- **Rules checked:** 33 of 33
- **Fields checked:** 264 of 264 (`kind`, `actor`, `statement`, `conditions`, `overrides`, `formula`, `amounts`, `defLinks`)
- **Counts:** 238 `ok`, 3 `wrong`, 18 `missing`, 5 `contestable`
  - `kind`: 33 ok
  - `actor`: 33 ok
  - `statement`: 28 ok, 3 wrong, 1 missing, 1 contestable
  - `conditions`: 33 ok
  - `overrides`: 29 ok, 3 missing, 1 contestable
  - `formula`: 31 ok, 2 contestable (all 16 typed formulas verified `ok`)
  - `amounts`: 30 ok, 2 missing, 1 contestable
  - `defLinks`: 21 ok, 12 missing

## Fixes Applied

All 3 `wrong` findings, all 18 `missing` findings, and 2 of 5 `contestable` findings were fixed in the fix cycle:

1. **`ITA-13-4` (`statement` `wrong`, `overrides` `missing`, `amounts` `missing`):** Replaced incorrect "reduction to replacement property's capital cost" with paragraph `13(4)(d)`'s deemed disposition of a separate property of the replacement class; added `exception` edge to `13(21)` and `deeming` edge for `13(4)(d)`; added `24 months` and `12 months` deadlines to `amounts`.
2. **`ITA-13-7` (`statement` `missing`, `overrides` `missing`, `defLinks` `missing`, `amounts` `contestable`):** Added paragraph `(c)` (mixed-use property) and `2 × s. 110.6` adjustment in `(b)(ii)(B)(III)` (plus `2/1` in `amounts`); added 3 `deeming` edges for `(c)` (both) and `(d)(i)`; added `"ITA-13-21-DP"` to `defLinks`.
3. **`ITA-13-26` (`defLinks` `missing`):** Added `"ITA-13-27"` and `"ITA-13-28"` to `defLinks`.
4. **`ITA-13-27` (`statement` `wrong`):** Corrected `(e)-(g)` summary to air/water pollution (`(e)`), public-corporation GAAP depreciation (`(f)`), farming/fishing (`(g)`), and `(h)+` summarized/named gaps.
5. **`ITR-1100-1-A` and all 8 class rules (`ITR-1100-1-A-I` through `-XL`) (`defLinks` `missing`):** Added `"ITA-13-21-UCC"` and `"ITR-1100-2"` to `defLinks`.
6. **`ITR-1100-2` (`defLinks` `missing`, `statement` `contestable`):** Added `"ITA-13-21-UCC"` to `defLinks` and updated `"paragraphs (a)-(d)"` to `"paragraphs (a)-(g) (for A) and corresponding paragraphs for A.1"`.
7. **`ITR-1100-3` (`overrides` `missing`):** Added `exception` override edge targeting `"1100(1)(a)"` (`targetEncoded: true`).
8. **`ITR-1102-1` (`statement` `wrong`, `amounts` `missing`):** Updated `"paragraphs (f)-(j)"` to `"paragraphs (f)-(l)"` and added `$5,000` historical passenger automobile threshold in `(h)`.
9. **Recorded without change (3 contestable):** `ITA-13-4` and `ITA-13-29` remain prose elections (noted in statements); `ITA-13-21-DP` counterfactual `"without reference to subsection 13(26)"` is not treated as an override edge.

## Comparator Accounting Adjudication (`tools/comparators.py`)

- **ITA rules (EN/FR `I-3.3.xml`):** 4 formula rules, 2 `en/C3` flags (`ITA-13-1`, `ITA-20-16`). Adjudicated: both provisions state conditional excesses (`"If ... exceeds ..., the excess"`), so `excess` (floored at zero when not triggered) faithfully encodes the statutory rule.
- **ITR rules (EN `C.R.C.,_c._945.xml` / FR `C.R.C.,_ch._945.xml`):** 12 formula rules, 0 EN flags, 2 `fr/C3` flags (`ITR-1100-11`, `ITR-1100-15`). Adjudicated: English explicitly states `"exceed the amount, if any, by which"`, and French states the equivalent non-negative cap using wording outside the fixed French floor regex.

## Not Checked

- **French statutory text** (beyond automated EN/FR `comparators.py` on all 16 typed formulas).
- **Layer 4 cross-family judging** (awaits independent model family).
- **Case law and CRA administrative guidance** (e.g., fair market value, capital vs. current outlays).
- **Provisions outside the block closure** (specialized Schedule II classes beyond the 8 core declining-balance classes, straight-line classes 13/14, detailed Reg 1100(2) AIIP phase-out tables, ITA ss. 13(4.1)–(4.3), (5)–(6), (7.4)–(20), (21.1)–(21.2), (30)–(33), (35)–(43), s. 257).
