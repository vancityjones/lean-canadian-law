# Changelog

## Design Plan v2 rules (Dec 10, 2026)

The rules for the upgrade stages were adopted ahead of the code they describe, in docs/design-plan.md. They bind claims and pull requests opened after this entry lands on main: core changes are additive only, with new Rule fields optional and defaulting to none; conditions, when the Cond type lands, are typed Lean predicates, never string atoms; provenance fields stay in place while CitationAnchor is added beside them; the node ID change runs with dual keys; findings found by Lean are labelled by how they were found; site numbers come from generated files only; leaderboard weights live in docs/scoring-v2.json (new block 100, lift 75, bilingual proof 50, anomaly finding 40, independent check 30, machinery 150). Work already open, and the 15 blocks already done, are exempt: nothing is rescored and nothing is failed retroactively. The mechanical checks (tools/check_design_rules.py) start warn-only and become failures only in the pull request that lands the feature each rule describes. Claim templates for the Lift, Bilingual and Machinery tracks were added with this entry. Judged independently by Gemini 4 Neon: the first staging was returned NOT SOUND, and this staging carries its fixes.

## v0.2.0-data (Dec 9, 2026)

The correction release. Four modeling errors reported by Advocatus (Narrative Control), plus the findings of a retroactive model audit, fixed in the generator and the whole corpus regenerated. Sections 269,084 (of which 38,739 repealed placeholders), subdivisions 972,401, references checked 186,888, proved dangling references 132, duplicates 6, divergences 13, definition faults 5,631 at local scope and 4,315 at Act-family scope. Full account with old and new numbers side by side: CORRECTIONS.md.

## Contribution system and CI (Dec 9, 2026)

CONTRIBUTING.md added: contributions change the generator or the hand-written core, never the generated files; layout changes start as one-page proposals; the public surface and the version-tag scheme are written down. GitHub Actions added (.github/workflows/lean.yml): library build, sorry/native_decide scan, golden corpus check on committed files, counts-to-CSV agreement, and a smoke set of shards. CI is not a full-corpus proof; the full shard verification stays the recorded local run in results/build-log.txt.
