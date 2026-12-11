# Complete ita-cwb: fix the two adjudicated defLink defects, close the judge scope, flip to done

**Block:** ita-cwb (Canada Workers Benefit, Income Tax Act ss. 122.7, 122.71, 122.72)
**Claim:** held by the project maintainers; no claim issue (per the block's published brief)
**Statement hash:** stmt-c09dde7a

## What this does

The cross-family judge (google/gemini-4-neon, Dec 9, 2026) found 2 real defects in this block, both missing definition links. This change fixes both, closes the judge's scope, and flips the registry entry to done.

- **CWB-D-ESPOUSE** gains its missing link to CWB-D-EIND ("eligible individual"), the defined term its own actor and statement use.
- **CWB-D-DEI-1186** gains its missing link for "the individual referred to in the definition qualifying student in this subsection". That definition was itself unencoded (a closure gap), so it is now encoded as a new rule, **CWB-D-QSTUD-1186** (s. 118.6(1), "qualifying student"): kind `definition`; actor "an individual, for a month in a taxation year"; statement and conditions covering branches (a)(i), (a)(ii), (b), (c) and (d); amounts 12 hours (the specified educational program monthly threshold in (a)(ii)) and 16 years (the age threshold in (c)(i)); defLinks [CWB-D-DEI-1186]. Its quote is verified verbatim against the official XML by the block checker, like every quote in the slice.

One correction to the stage 1 record, found in this run: the record said 7 override edges are marked encoded. The data and the 5 kernel-proved edge theorems say 5. `override_edges_encoded` in results/stage1-cwb-summary.json is corrected to 5; the stage text in CHARTER.md is left as written and the correction is noted in its completion addendum.

## Counts after the fix

- Rules: **42** (was 41), over 33 provisions; 14 closure definition rules (was 13)
- Definition links: **91** (was 88)
- Override edges: **36 total; 5 resolved inside the block** (targetEncoded, proved by the 5 edge theorems); **31 marked unencoded**

## Second-reading corrections by field (the 3 changed rules, 24 fields, fresh pass after the edits)

- defLinks: 2 corrections (the two fixes above); the new rule's links set at encoding and verified in the reading
- statement: 1 correction, made during the reading: the new rule first omitted the subparagraph (a)(ii) carve-out ("not described in subparagraph (i)")
- conditions: 1 correction (the same carve-out)
- kind, actor, overrides, formula, amounts: no corrections
- Final state: 24 of 24 fields ok

## Judge completion (Layer 4)

The 10 rules the Dec 9 run could not judge (balance exhausted) were re-judged Dec 10, 2026 against rebuilt full-provision packets: raw 62 ok, 16 wrong, 2 missing of 80 fields; adjudicated against the full official text, **0 new real defects** (5 kind-taxonomy, 5 packet-scope, 8 field-classification disputes; 2 recorded as contestable points). Combined over the block: 2 adjudicated defects in 328 fields (0.61 percent), both fixed here. Golden cross-check partially completed: 4 of 9 cases independently recomputed and agreed, none contradicted; the rest are unverifiable from the packet, which omits the numeric fact patterns.

## Golden cases

9 fact patterns, computed independently from the statute: all reproduce exactly against the encoded formulas in Lean (theorems by decide), before and after this change.

## Checks (run on this branch, after merging current main)

- Block checker: `I-3.3 CWB regime: 42 rules, 36 override edges, 91 definition links, rendered CanadaWorkersBenefit.lean` / `all quote, override-words, section, defLink and formula checks pass`
- `lake build CaLaw`: `Build completed successfully (14 jobs)`
- `lake env lean CaLaw/Rules/CanadaWorkersBenefit.lean`: passes, no errors
- grep for `sorry` and `native_decide` across CaLaw/ and Rules/: no matches
- `python3 tools/check_golden.py --committed-only`: `GOLDEN CHECK PASSED (committed-only): every committed-file golden expectation reproduced`
- `python3 tools/check_counts.py`: `COUNTS CHECK PASSED: counts.json agrees with every recountable CSV`
- Accounting layer: `accounting: 42 rules, 2 unaccounted items` (both are the recorded false positives: CWB-D-CHILD-252 "parent" used in its ordinary sense, CWB-122.7-3c "eligible dependant" in branches that rule does not encode; unchanged by this fix, no new flags)
- Comparator accounting: `comparator accounting: 8 formula rules, 0 unaccounted items`
- Boundary suite: `boundary suite: 312 theorems over 8 formula rules`, generated file evaluates clean (5 standing notes about value-inert comparator flips, as recorded in the seeded-defect results)

## Definition closure

14 definition rules, closed over ss. 122.6 (cohabiting spouse or common-law partner), 118.6(1) (designated educational institution, qualifying student), 252(1) (child) and 252(2)(a) (parent). Named gaps, recorded in results/stage1-cwb-summary.json: the s. 118.6(1) definitions of **qualifying educational program** and **specified educational program**, which the new rule uses and which remain unencoded; plus the block's standing gaps (s. 118.3(1) entitlement as an input fact; amounts under a s. 122.71 provincial agreement, which are not in the Act; the income-computation provisions named inside the definitions; the French text).

## Branch contents note

Alongside the two completion commits, this branch carries the reconciliation merge with current main and two previously unpushed registry commits from the earlier checking-layer wiring run (53c055a, ce95b98: the registry's checking-layer fields, the backfill for CWB and the pilots, and docs/machinery.md), which were committed locally on Dec 9 and never reached the remote. The registry file in this PR is the union of both lines; no contributor content is dropped.
