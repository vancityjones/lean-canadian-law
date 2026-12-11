# Rules block ita-sred: SR&ED credits

Closes #47.

## Evidence fields

- Block ID: ita-sred
- Claim issue: #47 (statement hash stmt-92c024c0)
- Rules count: 60
- Override edges: 25 total; 5 resolve inside the block (ITA-37-8 to 37(8), ITA-37-11-1 to 37(1) and to 37(12), ITA-127-10-21 to 127(10.2), ITA-127.1-2-3 to 127.1(2.2)); 20 marked unencoded
- Definition links: 94
- Typed formulas: 23
- Definition closure: 14 defined terms encoded as definition rules (government assistance, non-government assistance, contract payment, taxable supplier, qualified expenditure, SR&ED qualified expenditure pool, super-allowance benefit amount, investment tax credit, eligible Canadian public corporation, approved (s. 37(7)), excluded corporation, qualifying corporation, qualifying income limit, refundable investment tax credit), plus the computation provisions they carry as definition-kind rules (the ss. 127(10.2) and (10.6) expenditure limits and the s. 127(10.1) addition)
- Named gaps: SR&ED itself (s. 248(1)); prescribed proxy amount and prescribed expenditure (Reg. 2900); the first term / second term shared-use-equipment definitions; taxable capital employed in Canada (ss. 181.2, 181.3); CCPC (s. 125(7)); associated and association (s. 256); specified employee (s. 248(1)); the Year's Maximum Pensionable Earnings (CPP s. 18); the associated-group expenditure-limit machinery beyond ss. 127(10.21) and (10.3); the subsection 127(11.1) reduction rules as they bear on the prose-carried repayment paragraphs of the investment tax credit definition; the ss. 127(18) to (20) reductions; ss. 127(28), (33), (35) where referenced; claim preparer information (s. 162(5.3)); the transitional readings in ss. 127(9.01) and (9.02). Sections 37(14) and (15) are repealed (2026, c. 3, s. 5) and carry no rules.
- Source version: Income Tax Act as consolidated 2026-10-30 (lims point-in-time date 2026-06-18), from the src-data/laws-lois-xml snapshot 855cdfc (2026-11-16)

## Second reading corrections, by field

First reading (independent reader, draft data only): 540 fields judged over 60 rules; 47 non-ok over 31 rules (29 rules all ok). Totals: 11 wrong, 9 missing, 27 contestable. All 11 wrong and all 9 missing were fixed. Of the contestable points, most were fixed where the fix was faithful and cheap; three were recorded without change (the floor shape decision below; the prohibition-stated exception edges on ss. 37(5) and 37(11.1), with the strain recorded in their edge notes; the applicationGate kind on ITA-127.1-2-3, kept because CaLaw/Rules.lean carries that kind since the stage 1 core extension and docs/rule-shape.md's kind section is stale, a maintainer finding recorded in the verification file).

Re-reading (fresh reader, the 30 changed rules only): 270 fields judged, 238 ok, 32 non-ok (23 wrong, 3 missing, 6 contestable). A second fix cycle fixed the sustained findings (among them the super-allowance variable C statement, which the first fix cycle had misstated as a s. 127(11.1) rate; the s. 37(8) value-consumed alternative's placement; the s. 37(8)(b) edge target; the ss. 127(13) and 127(27) statement completions; the ss. 127(10.23) and 127.1(2.3) gate conditions; the s. 127(30) typed formula; the investment tax credit amounts). The 13 actor verdicts were adjudicated as one contestable point: docs/rule-shape.md's actor sentence conflicts with the completed Canada Workers Benefit block's uniform practice of descriptive actors on definition rules, which this block follows for computation and deeming rules (pure term definitions carry "the Act"). Full record: verifications/ita-sred/second-reading-2026-12-10.md.

Floor shape decision: paragraph 127(9)(a.1) and s. 127(10.1)(b) state no "amount, if any" floor, so both type a plain subtraction; the floor sits in the definition chapeau's excess, typed on ITA-127-9-ITC and proved as floor_itcTotal in the properties file.

## Golden results

41 golden theorems and 8 interaction theorems in the slice, all proved by decide, including two fact patterns computed by hand from the text before drafting: FP1 (pool 860,000, super-allowance nil: paragraph (a.1) amount 129,000; expenditure limit at taxable capital 20,000,000 is 5,500,000; s. 127(10.1) addition 172,000; total 301,000, which is 35 percent of the pool) and FP2 (pool 200,000: (a.1) 30,000; refundable credit 12,000; deemed paid 12,000).

## Checker and kernel output

- Block checker: "I-3.3 SR&ED regime: 60 rules, 25 override edges, 94 definition links, rendered SredCredits.lean" / "all quote, override-words, section, defLink and formula checks pass"
- lake build CaLaw: "Build completed successfully (19 jobs)"
- lake env lean on the slice and on CaLaw/Rules/SredCreditsProperties.lean: both compile clean
- Layer 1 accounting: 25 unaccounted items, all adjudicated (record in the verification file)
- Comparator accounting (EN and FR): 19 unaccounted over 23 formula rules, all adjudicated; registry value run-with-findings
- Boundary suite: 61 theorems over 23 formula rules, passing; registry value suite-passing
- Properties: limits-recorded (the 35 percent enhanced-rate identity is the recorded limit; its golden point is fp1_total_is_35_percent)
- python3 tools/check_golden.py --committed-only: PASSED
- python3 tools/check_counts.py: PASSED
- grep for sorry and native_decide under CaLaw/: no matches

Layer 4 cross-family judge: waived for this block, reason recorded in the verification file.
