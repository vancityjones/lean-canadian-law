# Second Reading Verification — `ita-administration`

- **Block:** `ita-administration` (`I-3.3`, Income Tax Act — Divisions I and J and Part XV: filing, assessment, payment, interest, penalties, refunds, objections, extensions, appeals, taxpayer relief, record retention, requirement for information)
- **Date:** 2026-12-10
- **Claim issue:** `#90` (`djennings016`)
- **Statement hash:** `stmt-0da2d4c1`
- **Source snapshot:** `laws-lois-xml` commit `855cdfc` (`lims:pit-date` `2026-06-18`)
- **Methodology:** Independent blind second reading by a separate `research` subagent that read only `results/ita-administration-rules.json`, the untruncated official English statutory text extracted from `src-data/laws-lois-xml/eng/acts/I-3.3.xml`, `docs/rule-shape.md`, and `docs/error-patterns.md` (without reading `tools/rules_ita-administration.py`, `CaLaw/Rules/Administration.lean`, or `CaLaw/Rules/AdministrationProperties.lean`).

## Summary Counts

- **Rules checked:** 23 / 23
- **Fields checked:** 184 (23 rules × 8 dimensions: `kind`, `actor`, `conditions`, `consequence`, `overrides`, `gaps`, `formula`/`amounts`, `quote`/`defLinks`)
- **Findings raised:** 19 (2 Errors, 8 Gaps, 9 Minor)
- **Findings sustained and fixed before commit:** 19 / 19
- **Quote & override-words anchor checks:** 23/23 quotes and 20/20 override-words verified as verbatim substrings of `I-3.3.xml`
- **Formula verification:** All 4 typed penalty formulas (`ITA-162-1`, `ITA-162-2`, `ITA-162-7`, `ITA-163-1-1`) verified against official text; 0 formula errors.

## Sustained Findings & Fixes Applied

### Errors (2/2 fixed)
1. **`ITA-152-4` (`amounts`):** Added missing `4 years` extended reassessment window (paras. `(b.5)`–`(b.8)`, `(b.91)`–`(b.93)`, `(b.95)`) and `1 year` consequential provincial reassessment window (para. `(d)`).
2. **`ITA-164-1` (`overrides`):** Added encoded `exception` edge targeting `152(4)` (`"if that subsection were read without reference to paragraph 152(4)(a)"`).

### Gaps (8/8 fixed)
3. **`ITA-150-1` (`conditions` / `statement` / `gaps`):** Recorded internal statutory carve-outs (`s. 212(5.1)`-only revenue, excluded dispositions, treaty-protected TCP, `s. 143.2(1)` tax shelter businesses, and para. `(e)` excluding para. `(c)`) and marked `"prescribed form/information"`, `"reasonable time"`, and external cross-references as named gaps.
4. **`ITA-162-2` (`conditions` / `statement`):** Added the decisive timing gate `"before the time of failure"` from para. `162(2)(c)`.
5. **`ITA-163-1-1` (`statement` / `gaps`):** Added `"that may reasonably be considered to be"` for variable `B` and marked it alongside `163(2)(a)–(g)` and the `s. 257` nil floor as named gaps.
6. **`ITA-220-3-1` (`overrides`):** Added unencoded `notwithstanding` edge targeting `"152(4.01) to (4.31)"` so the full statutory range `"notwithstanding subsections 152(4) to (5)"` is represented.
7. **`ITA-220-3-1` (`gaps`):** Named Ministerial discretionary relief criteria (CRA IC07-1R1 and judicial review reasonableness) as a gap.
8. **`ITA-152-4` (`gaps`):** Extended named gaps to include fraud, prescribed forms, and partial coverage of `(b)`–`(b.95)`/`(d)`.
9. **`ITA-150-2` & `ITA-231.2-1` (`gaps`):** Named `"reasonable time"`, `"prescribed form/information"`, `s. 150(3)`, the administration/enforcement purpose standard, and `s. 231.2(1.1)` service rules as gaps.
10. **`ITA-164-1` & `ITA-165-3` (`gaps`):** Named `"with all due dispatch"` (both rules) and unencoded overpayment/credit definitions (`ss. 164(7), 127.1, 125.4–125.6` in `ITA-164-1`) as gaps.

### Minor (9/9 fixed)
11. **`ITA-150-1-1` (`kind`):** Changed `kind` from `"applicationGate"` to `"exemption"` to match its `exception` edge against `150(1)`.
12. **`ITA-150-1` (`actor` / `statement`):** Broadened `actor` to include legal representatives, guardians, and persons required by Ministerial written notice; changed `"for other individuals"` to `"for any other person"`.
13. **`ITA-150-2` (`statement`):** Added `"and containing prescribed information"`.
14. **`ITA-152-8` (`overrides`):** Added encoded `subjectTo` edge targeting `165(3)` alongside `165(1)`, `169(1)`, and `152(4)`.
15. **`ITA-162-7` (`statement` / `conditions`):** Added per-failure scope (`"for each such failure"`).
16. **`ITA-164-1` (`statement`):** Explicitly distinguished para. `(a)` (discretionary power) from para. `(b)` (mandatory duty).
17. **`ITA-165-1` (`statement` / `conditions`):** Added `"for an assessment in respect of a taxation year"` qualifier to para. `(a)`.
18. **`ITA-166.1-7` (`overrides` / `gaps`):** Clarified edge note to distinguish `166.1(1)` applications from unencoded `166.1(5)` granting power, and added `"as soon as circumstances permitted"` to named gaps.
19. **`ITA-230-4` (`gaps`):** Named prescribed retention periods (Reg. 5800) and `"necessary to verify"` as gaps.

## Comparator Audit (`tools/comparators.py`) Adjudication

`tools/comparators.py` ran against both English (`eng/acts/I-3.3.xml`) and French (`fra/lois/I-3.3.xml`) official XML over the 4 formula rules and emitted 7 `C1` findings, all adjudicated as non-defect false positives from duration caps and French currency-regex formatting:
- **`ITA-162-1` (`en/C1`, `fr/C1` on `12`):** `12` is a duration cap (*"not exceeding 12"* / *"d'au plus 12"* complete months), not a dollar amount; `comparators.py` only scans dollar-amount comparator phrases. Formula `lesser(months, 12)` matches both EN and FR (`<= 12`).
- **`ITA-162-2` (`en/C1`, `fr/C1` on `20`):** `20` is a duration cap (*"not exceeding 20"* / *"d'au plus 20"* complete months). Formula `lesser(months, 20)` matches both EN and FR (`<= 20`).
- **`ITA-162-7` (`en/C1` on `100`, `fr/C1` on `100` floor and cap):** The provision uses `100` twice — once as the dollar floor (`$100` / `100 $`, *"greater of $100 and ..."* / *"le plus élevé de 100 $ et ..."*) and once as the duration cap (`100` days, *"not exceeding 100"* / *"sans dépasser 100"*). The literal `100` collides across the two uses in the regex scanner, and French trailing currency (`100 $`) is outside the English `$100` pattern. Formula `greater(100, 25 * lesser(days, 100))` matches both EN and FR.

## Not Checked

- **French full-text second reading:** The blind second reader's extracted scratch file contained English text only, so manual bilingual EN/FR prose comparison was not performed during the blind reading (automated EN/FR `comparators.py` was run on `fra/lois/I-3.3.xml`). A future bilingual second reading (`ita-administration` FR audit) remains open.
- **Unencoded cross-referenced provisions & Regulations:** Including `150(1.2)/(3)/(5)`, `152(4.01)`–`(6.1)`, `162(10)/(10.1)`, `163(2)(a)`–`(g)`, `164(7)`, `166.1(2)`–`(6)`, `166.2`, `167`, `212(5.1)`, `231.2(1.1)/(2)`, `257`, and Income Tax Regulations (ss. 4301, 5800).
- **Case law and CRA administrative guidelines:** Standards including misrepresentation/neglect/fraud (`152(4)(a)(i)`), `"with all due dispatch"` (`164(1)(b)`, `165(3)`), `"reasonable time"` (`150(1)(e)`, `150(2)`, `231.2(1)`), `"bona fide intention"` / `"just and equitable"` / `"as soon as circumstances permitted"` (`166.1(7)`), and taxpayer relief guidelines (`220(3.1)`, IC07-1R1).
