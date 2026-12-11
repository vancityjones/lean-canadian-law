# Design Plan: the upgrade rules for future work

Date: Dec 10, 2026. Status: rules for future work, adopted ahead of
the code they describe. This plan comes from the Steward Design Plan
review and the Export Gap Spec (22 gaps), judged independently by
Gemini 4 Neon on Dec 10, 2026. The judge returned NOT SOUND on the
first staging of this plan. The staging below carries the judge's
fixes. Nothing in this document changes any existing block. It binds
work opened after this document lands on main.

## The problem this solves

The rules layer works, and it is growing fast: 15 of 50 federal
blocks done, 11 pull requests open on the day this was written, and
new claims filed weekly. The gaps the spec names (prose conditions
Lean cannot reason over, no deontic semantics, no override solver,
no temporal validity, no bilingual equivalence, no cross-Act
checker) cannot be fixed block by block after the fact. They are
fixed by setting the rules before the remaining 35 blocks are
written, and by landing the shared core in small additive steps that
never break a block in flight.

## Rules that bind all future work

1. Additive only. Every new field on CaLaw.Rules.Rule is optional
   and defaults to none, in the pattern the Dec 9, 2026 stage 1
   extension set (formula, amounts, defLinks). A pull request that
   removes or renames an existing field is out of bounds until a
   migration stage named in this plan says otherwise.
2. No string atoms in conditions. When the Cond type lands, a
   condition is a real Lean predicate over typed domain structures
   (Taxpayer, Trust, TaxYear, ResidencyStatus, and the Criminal Code
   structures: Accused, ActusReus, MensRea). Cond.atom carrying a
   string is not an encoding. Prose conditions stay in the
   conditions field until a block is lifted, and a block that keeps
   prose conditions must say so as marked debt, as rule-shape.md
   already requires for marked gaps.
3. Provenance and semantics stay separate. Quotes, provisions and
   section labels are provenance. Executable meaning lives in Lean
   functions and relations. CitationAnchor, when it lands, is added
   beside the existing provenance fields. The old fields retire per
   block, only when that block is next touched for its own work,
   never in a repo-wide move.
4. Dual keys during the node ID change. When XML node IDs arrive,
   every reference carries the string key and the node ID until the
   retirement stage. No stage may break a reference that an open
   pull request or a published page relies on.
5. Findings found by Lean are labelled as such. A finding that
   rests on a Lean counterexample (a decide proof, an M2 invariant
   probe, an M3 cross-Act witness) says how it was found, in the
   finding itself and on the site. Audit findings say audit.
6. Numbers on the site come from generated files only. The federal
   picture reads the site-data output of tools/make-site-data.mjs,
   published by the existing site-data workflow. Counts are never
   typed into page code.
7. Scoring is data. The leaderboard weights live in
   docs/scoring-v2.json in this repo. The site mirrors that file.
   A weight change is an edit to that one file.

## Grandfather clause

These rules bind claims and pull requests opened after this
document lands on main. Pull requests already open, and the 15
blocks already done, are exempt. No check added under this plan may
fail work that predates it. A done block keeps its standing and its
points. Lifting a done block is new work under the Lift track, not
a correction of the block.

## Warn first, enforce later

Each rule that a machine can check starts as a warning in the
design-rules workflow. A warning becomes a failure only in the pull
request that lands the core feature the rule describes. A check
that fails on main as it stands today is a bug in the check.

## The stages

- Stage 1, Data contract: tools/make-site-data.mjs gains a
  federalPicture section (schema in docs/federal-picture.schema.json),
  built from results/counts.json and docs/rules-blocks.json, with a
  stage overlay keyed by block ID (default: prose encoded). The
  registry itself does not gain a stage field, so block pull
  requests cannot conflict with it.
- Stage 2, Site: the federal picture shows 4 layers reading only
  the generated output. Layer 1 structural and reference closure,
  Layer 2 rules block coverage, Layer 3 logic lifting and time
  readiness, Layer 4 cross-regime and live findings with the
  found-by labels of rule 5.
- Stage 3, Site: leaderboard weights version 2 from
  docs/scoring-v2.json, and the five claim tracks listed on the
  contribute page, marked opening soon until Stage 4 lands.
- Stage 4, Lean core, four small pull requests, each additive, each
  proven on ita-cwb first: 4a optional Rule fields and the Cond
  type; 4b CitationAnchor added, old fields deprecated, dual keys;
  4c the Semantics modules one at a time (Norms, Overrides,
  Temporal, Bilingual); 4d XML node IDs under rule 4. Each core
  pull request is rebased on the day it lands and goes in during a
  window announced in the registry. Block pull requests never wait
  on a core pull request, and are never the ones rebased for it.
- Stage 5, Generators: table parser (1,179 unresolved table
  references), prose definition extractor (4,315 Act-family
  definitions missing), coming-into-force extraction, and the
  repeal-impact check that fails a rule citing a repealed
  tombstone without a guard.
- Stage 6, Machinery: M1 the excess Lipschitz lemma, M2 the
  invariant generator, M3 the cross-regime harness.
- Stage 7, Public tracks open: Lift claims on pilot-ita, pilot-cc
  and ita-cwb first, then any done block. Bilingual claims.
  Anomaly findings that carry a Lean counterexample.

## Claim tracks and scoring (docs/scoring-v2.json)

- Claim a block: 100 points, plus 1 per rule, plus 1 more per rule
  that carries a typed formula or a typed Cond.
- Lift a block: 75 points.
- Bilingual proof: 50 points.
- Proved anomaly finding: 40 points.
- Independent check or second reading: 30 points.
- Machinery or core lemma: 150 points.

## What this plan does not do

It does not edit a done block, rescoring included. It does not
freeze block work. It does not promise dates for stages 4 to 7:
each stage starts as its own proposal under CONTRIBUTING.md, with
this document as its frame.
