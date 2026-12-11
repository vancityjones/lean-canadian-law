# Second Reading — `ita-anti-avoidance` (2026-12-10)

- **Block:** `ita-anti-avoidance` (Income Tax Act, I-3.3: Part XVI ss. 245–246 in full, s. 248(10), and Part I specific anti-avoidance rules ss. 56(4.1)–(4.3), 67, 68, 69(1)/(1.1)/(1.2)/(4)/(5)/(11)–(14), 74.1–74.5, 103)
- **Claim issue:** #64
- **Statement hash:** `stmt-320fd34e`
- **Role / Model:** Independent blind second reading (Layer 3), separate subagent run (same-family Gemini 4 Neon, blind to `tools/rules_ita-anti-avoidance.py` and drafting context; saw only `results/ita-anti-avoidance-rules.json`, the official Justice Canada XML text extract, `docs/rule-shape.md`, and `docs/error-patterns.md`).
- **Date:** 2026-12-10

## Verdict Summary (Pre-Fix Draft)

- **Rules checked:** 62 of 62
- **Fields checked:** 496 of 496 (`kind`, `actor`, `statement`, `conditions`, `overrides`, `formula`, `amounts`, `defLinks`)
- **Counts:** 489 `ok`, 3 `wrong`, 0 `missing`, 4 `contestable`
  - `kind`: 62 ok
  - `actor`: 62 ok
  - `statement`: 60 ok, 1 wrong, 1 contestable
  - `conditions`: 61 ok, 1 contestable
  - `overrides`: 58 ok, 2 wrong, 2 contestable
  - `formula`: 62 ok (all 3 typed formulas — `ITA-245-5-1`, `ITA-69-1-2`, `ITA-74.4-2` — verified)
  - `amounts`: 62 ok
  - `defLinks`: 62 ok

## Sustained Findings & Fixes Applied

All 3 `wrong` findings and all 4 `contestable` findings were fixed in the fix cycle:

1. **`ITA-68` (`overrides`, `wrong`, Pattern 15):** Split the 3 merged deeming edges into 6 distinct `deeming` edges — one for the transferor/provider/grantor and one for the transferee/recipient/grantee in each of paragraphs 68(a), 68(b), and 68(c).
2. **`ITA-56-4-1` (`overrides`, `wrong`):** Expanded both `"target": "74.1"` (`targetEncoded: false`) exception edges into `"74.1(1)"` and `"74.1(2)"` (`targetEncoded: true`), connecting `56(4.1)` to the encoded section 74.1 subsections inside the slice.
3. **`ITA-74.2-1` (`statement`, `wrong`):** Added `"or a person who has since become one"` to cover pre-marriage / pre-common-law transfers, matching s. 74.2(1) verbatim.
4. **`ITA-74.2-1` (`conditions`, `contestable`):** Added `"or a person who has since become one"` to condition 1 (and aligned `ITA-74.1-1` condition 1 and `ITA-74.5-3` statement).
5. **`ITA-56-4-1` (`statement`, `contestable`):** Added the full `(c)(ii)` parenthetical (`"except where (c)(i) applies, s. 74.1 applies or would apply but for s. 74.5(3), or s. 75(2) applies otherwise than because of paragraph 56(4.1)(d)"`).
6. **`ITA-245-5` (`overrides`, `contestable`):** Added a `forGreaterCertainty` edge targeting `"245(2)"` (`targetEncoded: true`) for `"Without restricting the generality of subsection (2)"`.
7. **`ITA-74.5-13` (`overrides`, `contestable`):** Added the fifth `exception` edge (`targetEncoded: false`) targeting `"section 74 of the Income Tax Act, chapter 148 of the Revised Statutes of Canada, 1952"`.

## Layer 1 Accounting Notes

- `tools/comparators.py` (English and French): 3 formula rules, **0 unaccounted items**.
- `tools/accounting.py`: 2 initial genuine flags (`ITA-245-0-1` missing `ITA-245-1-TR` defLink; `ITA-74.3-1` missing floor words `"the amount, if any"` in statement) were fixed prior to second reading. The remaining 7 flags are documented false positives:
  - 2 `overrides/T1` flags on `ITA-245-5-1` (references to amounts "deemed to be paid" by other Part I refundable credit provisions, not deemings enacted by s. 245(5.1)).
  - 4 `defLinks/D1` flags on `ITA-246-2`, `ITA-248-10`, `ITA-69-14`, `ITA-74.5-11` for `'transaction'` (defined in s. 245(1) `"In this section"` only; linking outside s. 245 would be Pattern 19).
  - 1 `defLinks/D1` flag on `ITA-74.2-1` for `'losses'` (defined in s. 103(2) `"For the purposes of this section"` only).

## Not Checked

- **French statutory text** (beyond `tools/comparators.py` automated EN/FR check on the 3 typed formulas).
- **Layer 4 cross-family judging** (this second reading is same-family; the block enters the judgement queue for an independent cross-family judge).
- **Case law and CRA administrative guidance** (judgment calls such as misuse/abuse, economic substance, main purpose, reasonableness, FMV, bona fide, and "in contemplation of" are marked as named gaps, never as satisfied rules).
- **Provisions outside the block closure** (ss. 55(2), 56(2)/(4), 73(1), 75(2), 84.1, 120.4, 152(1.11)/(4)–(5), 163(2), 237.3–237.4, 247, 248(1), 251, 251.1, 257).
