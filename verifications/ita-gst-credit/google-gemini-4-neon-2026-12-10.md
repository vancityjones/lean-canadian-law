# ita-gst-credit, Google Gemini (google/gemini-4-neon), 2026-12-10

- **Block:** ita-gst-credit (GST/HST credit — Income Tax Act, I-3.3, s. 122.5 + ss. 122.6 & 252(1) definitions), 51 rules from `results/ita-gst-credit-rules.json`
- **Statement hash:** stmt-c6b29dd7
- **Run:** lawyer agent per `docs/lawyer-agent.md`, two blind sittings of 25 rules (Sitting A: ss. 122.5(1)–(3.004) + ss. 122.6 & 252(1) definitions) and 26 rules (Sitting B: ss. 122.5(3.005)–(7)), run in parallel (contributed run, muzammilrahimi). Each sitting saw only its packets, the English and French provision texts, and the three docs (`lawyer-agent.md`, `rule-shape.md`, `error-patterns.md`). Neither sitting saw the other's verdicts or any earlier record of this block.
- **Model family and version:** Google Gemini, `google/gemini-4-neon`
- **Same family as the drafter?** No. PR #3 and commit `aa60d2c` record the drafter and stage 1 second reader as Anthropic Claude (`Claude Opus 5.5`, holder: `jfparent`, claim issue #2). This run is by Google Gemini and is filed as Layer 4 (`cross-family-judge`).
- **Source version:** Income Tax Act (I-3.3), Justice Canada XML snapshot `855cdfc` (Laws Site Update 2026-11-16), `lims:current-date` 2026-10-29, `lims:pit-date` 2026-06-18, English and French.

## Scope

51 rules × 8 fields = 408 field verdicts (`kind`, `actor`, `statement`, `conditions`, `amounts`, `formula`, `overrides`, `defLinks`). Every rule received a full bilingual pass (English and French). Every `wrong` and `contestable` verdict carries a verbatim anchor verified mechanically as a whitespace- and punctuation-normalized substring of the rule's own English or French section text in `src-data/laws-lois-xml` (0 anchor failures; 0 operative-phrase failures).

## Mechanical layers

- `python3 tools/rules_ita-gst-credit.py`: `I-3.3 GST/HST credit block: 51 rules, 40 override edges, 188 definition links, rendered GstHstCredit.lean` / `all quote, override-words, section, defLink and formula checks pass`. Zero regeneration drift.
- `lake env lean CaLaw/Rules/GstHstCredit.lean`: exits clean.
- No `sorry` or `native_decide` in `CaLaw/` or `Rules/`.
- `python3 tools/check_golden.py --committed-only` and `python3 tools/check_counts.py`: pass.
- `python3 tools/accounting.py --rules results/ita-gst-credit-rules.json --xml src-data/laws-lois-xml/eng/acts/I-3.3.xml`: `51 rules, 64 unaccounted items` (12 `formula/T4` bare-subtraction flags on ss. 122.5(3.001)–(3.004), 35 `defLinks/D1` flags, and 17 `overrides/T1` flags; each adjudicated individually in the companion JSON).
- `python3 tools/comparators.py --rules results/ita-gst-credit-rules.json --xml-en src-data/laws-lois-xml/eng/acts/I-3.3.xml --xml-fr src-data/laws-lois-xml/fra/lois/I-3.3.xml`: `25 formula rules, 30 unaccounted items` — 0 EN flags; all 30 are `fr/C1` false positives where French writes `"112 $ ou, s’il est moins élevé"` and `"l’excédent éventuel de ... sur 27 749 $"` with space-separated numerals and clause ordering outside the tool's regex.

## Findings

Rules right on every field: **15 of 51** (`ITA-122.5-1-COHAB`, `ITA-122.5-1-ROI`, `ITA-122.6-COHAB`, `ITA-122.6-SCP`, `ITA-252-1-CHILD`, `ITA-122.5-4`, `ITA-122.5-4.1`, `ITA-122.5-4.2`, `ITA-122.5-4.3`, `ITA-122.5-4.4`, `ITA-122.5-4.5`, `ITA-122.5-4.6`, `ITA-122.5-6.1`, `ITA-122.5-6.2`, `ITA-122.5-7`).

Field verdicts across 408 fields: **329 ok, 26 wrong, 36 missing, 17 contestable** (79 non-ok verdicts across 36 rules; **51 of 51 `amounts` ok**).

| Field | ok | wrong | missing | contestable |
|---|---|---|---|---|
| kind | 31 | 20 | | |
| actor | 46 | 4 | | 1 |
| statement | 48 | 1 | 1 | 1 |
| conditions | 47 | 1 | 1 | 2 |
| amounts | 51 | | | |
| formula | 39 | | | 12 |
| overrides | 46 | | 4 | 1 |
| defLinks | 21 | | 30 | |

### 1. Missing definition and formula-input links (`defLinks` missing ×30, Error Pattern 17)

- **12 formula-input links (`ITA-122.5-3.001-*`, `3.002-*`, `3.003-*`, `3.004-*`):** Every top-up branch consumes `prior3` (component `C`, the amount deemed paid under s. 122.5(3)), yet none links the corresponding `ITA-122.5-3-*` rule(s) (and `3.001-*` also omits `ITA-122.5-4` for the four underlying s. 122.5(4) months).
- **18 months-specified / income-deeming links:** `ITA-122.5-1-AI` (missing `ITA-122.5-4`, `6.2`, and `7`), `ITA-122.5-1-EI`, `ITA-122.5-1-QD`, `ITA-122.5-1-QR`, `ITA-122.5-2`, `ITA-122.5-3.01` (`4`), `3.02` (`4.1`), `3.03` (`4.2`), `3.04` (`4.3`), `3.05` (`4.4`), `3.06` (`4.5`), `3.1` (`4` & `4.5`), `3.2A` (`4` & `4.5`), `3.2B` (`4` & `4.5`), `5` (`4`), and `6a`/`6b`/`6c` (`4`).
- Note that all 15 `D1` flags on `ITA-122.5-3.001-*` through `3.005-*` for `ITA-122.5-4` are adjudicated as false positives where the specific overriding schedule rule (`ITA-122.5-4.1`–`4.5`) is already linked, as are the `D1` flags on `ITA-122.6-SCP` (`qualified dependant` means s. 122.6's own unencoded under-18 definition) and `ITA-122.5-6b` (`eligible individual` means s. 122.6's unencoded definition).

### 2. Missing override edges and saving-as-condition (`overrides` missing ×4, contestable ×1; `conditions` wrong ×1)

- **ITA-122.5-6a, 6b, 6c (`overrides` missing ×3):** Carry the deeming edge (`targetEncoded=false`), but omit the encoded `exception` override edge targeting `122.5(1)` for the s. 122.5(6) chapeau's `"if this Act were read without reference to this subsection"` override of `qualified dependant` (Error Pattern 18).
- **ITA-122.5-3.2B (`conditions` wrong, `overrides` missing):** Carries the saving `"Except for the purpose of subsection 122.5(3.2)"` inside `conditions` instead of as an `exception` override edge (Error Pattern 14), and also lacks encoded displacement edges targeting `122.5(3)` and `122.5(3.005)`.
- **ITA-122.5-3.2A (`overrides` contestable):** Carries the deeming edge but lacks encoded displacement edges to `122.5(3)` and `122.5(3.005)` despite `"would otherwise be deemed by subsections (3) and (3.005)"`.

### 3. Statement and condition substance defects (3 rules)

- **ITA-122.5-3.03 (`statement` wrong):** The editorial note states that subsection (3.03) *"opens a parenthesis after 'section 122.6' and does not close it"*. In the enacted text, the unclosed parenthesis opens after `"shared-custody parent"` (before `"within the meaning assigned by section 122.6"`), whereas `"section 122.6"` is followed by a comma.
- **ITA-122.5-6b (`conditions` missing):** Omits the mandatory definitional substitution `"with the words qualified dependant in that section having the meaning assigned by subsection (1)"` (present in `3.01`–`3.06` and in `6b`'s own statement, but dropped from `conditions`).
- **ITA-122.5-6c (`statement` missing):** Silently drops the Minister's designation power without noting that it is unencoded (unlike `ITA-122.5-4.1` and `ITA-122.5-5`, which explicitly record the omitted power).

### 4. Kind and actor conventions (`kind` wrong ×20, `actor` wrong ×4, contestable ×1)

- **19 deemed-payment rules (`ITA-122.5-3-*` through `3.005-*` and `3.2A`):** Encoded as `kind: "duty"` (following the CWB convention), whereas under `docs/rule-shape.md` a statutory deeming/computation provision imposes no duty on the eligible individual and takes `kind: "definition"` with actor `"the Act"` (as used on `3.01`–`3.06`, `3.2B`, and `4.6`). Note an honest cross-sitting difference: Sitting A flagged `kind: "wrong"` with `actor: "ok"` (noting `"the Act"` follows if reclassified) on `3`–`3.004`, whereas Sitting B flagged both `kind: "wrong"` and `actor: "wrong"` on `3.005` and `3.2A`.
- **ITA-122.5-5 (`kind` wrong, `actor` contestable):** Encoded as `applicationGate` with an `exception` edge to `122.5(1)` rather than `definition` (tie-breaker deeming who is the eligible individual) with actor `"the Act"`.

## Escalations (15 across 4 statutory questions)

1. **ss. 122.5(3.001)–(3.004) outer zero floor (12 rules, `formula` contestable ×12; Layer 1 `T4` flags):** The enacted outer formulas `A − B − C` (3.001) and `0.25 × (A − B) − C` (3.002–3.004) omit `"the amount, if any"` / `"éventuel"` on the final subtraction (unlike ss. 122.5(3) and (3.005)), allowing negative values when `C` exceeds the top-up target.
   - Reading A (literal, encoded): no zero floor on the outer subtraction; negative outputs possible.
   - Reading B (purposive/contextual): a deemed payment on account of tax cannot be negative (`excess`), matching ss. (3) and (3.005).
2. **s. 122.5(3.01) shared-custody formula reference (`conditions` contestable):** A and B are defined as `"the amount determined by the formula in subsection (3)"` (FR: *"la somme obtenue par la formule figurant au paragraphe (3)"*), while s. 122.5(3) places `"1/4 of"` outside the formula `A − B`.
   - Reading A (literal): unquartered `A − B` (4× the intended quarterly share).
   - Reading B (contextual, encoded): quarterly deemed payment `1/4 × (A − B)`, matching ss. (3.03)–(3.05).
3. **s. 122.5(3.06) shared-custody formula reference (`conditions` contestable):** Exact same literal-vs-contextual ambiguity as s. 122.5(3.01) for subsection (3.005), where `"1/4 of"` again sits outside `A − B` in both English and French.
4. **s. 122.5(3.1) circular `"that subsection"` (`statement` contestable):** Both EN (`"the amount deemed by that subsection"`) and FR (`"le montant qui est réputé, par ce paragraphe"`) point syntactically back to subsection (3.2) rather than to subsections (3) and (3.005).

## Gap calls

36 gap calls across the 51 rules (full list in the companion JSON), mainly covering ITA s. 122.6 (`eligible individual` and `qualified dependant`), s. 252(2)(a) (`parent`), s. 118(1) para. B(b), s. 117.1 indexation, general Part I income/residence/refund rules (ss. 3, 20(1)(ww), 40(3.21), 56(1)(q.1), 56(6), 60(y)/(z), 70(2), 79, 104(23), 128(2)(e), 149(1)(a)–(b), 150(4), 248(1), 250(1)), Income Tax Regulations prescribed factors, and the *Children’s Special Allowances Act*.

## Bilingual pass

Run on all 51 rules. English and French agree in substance across the block — notably, French reproduces the exact same statutory drafting flaws as English on s. 122.5(3.01)/(3.06) (outside `1/4`), s. 122.5(3.03) (unclosed parenthesis), and s. 122.5(3.1) (`"ce paragraphe"`). On ss. 122.5(3) and (3.005), English carries `"the amount, if any"` on the outer formula while French writes `"du montant obtenu"` without `"éventuel"`, with shared meaning zero-floored.

## Against prior runs

No prior verification run is recorded for `ita-gst-credit`. PR #3 records a stage 1 same-family second reading by Anthropic Claude that reported 51/51 rules clean after fixing 9 initial clean rules. This cross-family Google Gemini run independently confirms all 51/51 `amounts` and 15/51 full rules clean, while uncovering 30 missing `defLinks` (12 formula-input links + 18 months-specified/income links), 4 missing `overrides` (+ 1 saving-as-condition), 3 `statement`/`conditions` substance issues, 20 `kind` taxonomy disputes (deemed payments as `duty`), and 15 escalations across 4 statutory drafting questions.

## Not checked

- Case law
- Guidance divergence
- Provisions outside the closure
- Versions after the pinned date

## Bottom line

The arithmetic constants (`51/51 amounts ok`), inner formula terms, and worked golden fact patterns of `ita-gst-credit` are solid and faithfully transcribed. The main concrete gaps for a follow-up fix PR are: (1) adding the 30 missing `defLinks` (`ITA-122.5-3-*` for `prior3` on ss. `3.001`–`3.004`, `ITA-122.5-4` / `4.1`–`4.5` on rules using `"specified month"`, and `6.2`/`7` on `1-AI`); (2) adding the 4 missing `overrides` (`6a`/`6b`/`6c` -> `122.5(1)`, and `3.2B` saving edge moved out of `conditions`); and (3) fixing `ITA-122.5-3.03`'s parenthesis note, `ITA-122.5-6b`'s omitted definitional-substitution condition, and `ITA-122.5-6c`'s unnoted Ministerial power. Four statutory drafting ambiguities (the `3.001`–`3.004` outer zero floor, `3.01`/`3.06` unquartered formula reference, and `3.1` circular `"that subsection"`) are escalated for Layer 6 adjudication. No rules were changed by this run.
