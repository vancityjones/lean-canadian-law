# Second Reading — `ita-losses` (2026-12-10)

- **Block:** `ita-losses` (Losses and carryovers — Income Tax Act `I-3.3` ss. 111, 111.1, 251.2(2)–(3), and 256(7)–(8))
- **Claim issue:** #85
- **Statement hash:** `stmt-0c79a26d`
- **Role / Model:** Independent blind second reading (Layer 3), separate subagent run (same-family Gemini 4 Neon, blind to `tools/rules_ita-losses.py` and drafting context; saw only `results/ita-losses-rules.json`, full untruncated `losses_ita.txt`, `docs/rule-shape.md`, and `docs/error-patterns.md`).
- **Date:** 2026-12-10

## Verdict Summary (Pre-Fix Draft)

- **Rules checked:** 27 of 27
- **Fields checked:** 216 of 216 (`kind`, `actor`, `statement`, `conditions`, `overrides`, `formula`, `amounts`, `defLinks`)
- **Counts:** 197 `ok`, 1 `wrong`, 11 `missing`, 7 `contestable`
  - `kind` / `conditions` / `formula`: 27 ok each (all 8 typed formulas verified `ok`)
  - `actor`: 21 ok, 6 contestable
  - `statement`: 26 ok, 1 wrong
  - `overrides`: 22 ok, 4 missing, 1 contestable
  - `amounts`: 23 ok, 4 missing
  - `defLinks`: 24 ok, 3 missing

## Fixes Applied

All 1 `wrong` and all 11 `missing` findings were fixed in the fix cycle:

1. **`ITA-256-7` (`statement` `wrong`, `overrides` `missing`, `amounts` `missing`, `defLinks` `missing`):** Fixed statement to accurately cover `(a)` and `(b)–(j)` (including `(j)` employee ownership trust trustee-change safe harbour); added `exception` edge to `251.2(2)` and all 13 `deeming` edges across `(b)(i)–(j)`; added `50%` and `95%` FMV thresholds to `amounts`; added `"ITA-251.2-2"` to `defLinks`.
2. **`ITA-111-3` (`overrides` `missing`):** Added 6 `exception` edges targeting `111(1)(a)`, `111(1)(a.1)`, `111(1)(b)`, `111(1)(c)`, `111(1)(d)`, and `111(1)(e)`.
3. **`ITA-111-4` (`overrides` `missing`, `amounts` `missing`):** Added all 5 `deeming` edges for `(4)(e)(i)`, `(4)(e)(ii)`, `(4)(e)(iii)(A)`, `(4)(e)(iii)(B)`, and `(4)(f)`; added `90 days` filing deadline to `amounts`.
4. **`ITA-111-8-NCL` (`amounts` `missing`, `defLinks` `missing`):** Added `10` (10th preceding year ABIL window) to `amounts` and `"ITA-251.2-2"` to `defLinks`.
5. **`ITA-111-8-NONCL` (`amounts` `missing`, `defLinks` `missing`):** Added `11` (11th following year ABIL cutoff) to `amounts` and `"ITA-111-8-FL"` to `defLinks`.
6. **`ITA-111-12` (`overrides` `missing`):** Added `forGreaterCertainty` edge for `"calculated, for greater certainty, using the exchange rate applicable at the measurement time"`.
7. **Recorded without change (7 contestable):** 6 descriptive taxpayer actors on operative/deeming `definition` rules (following the completed `ita-cwb` / `ita-sred` convention); `ITA-111-9` `"shall be determined as if"` without the word `"deemed"`.

## Comparator Accounting Adjudication (`tools/comparators.py`)

- 8 formula rules checked in English and French (`I-3.3.xml`): 3 `C3` flags (`ITA-111-3` EN+FR `"only to the extent that it exceeds"`; `ITA-111-5-1` EN `"would have exceeded ... the excess"`). Adjudicated: both provisions state conditional excesses floored at zero when not exceeded.

## Not Checked

- **French statutory text** (beyond automated EN/FR `comparators.py` on all 8 typed formulas).
- **Layer 4 cross-family judging** (awaits independent model family).
- **Case law and CRA administrative guidance** (e.g., "reasonable expectation of profit", "similar properties or services", "main reason").
- **Provisions outside the block closure** (`ita-capital-gains` ss. 38–55; specialized sub-provisions `111(5.01)`, `(5.2)`, `(5.4)`, `(6)–(7.5)`, `(10)–(11)`, `251.2(1)`/`(4)–(7)`, `s. 257`).
