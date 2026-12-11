---
name: Finding
about: Report one flaw in a published output, with its proof attached
title: "Finding: <one-sentence claim>"
labels: ["finding"]
---

<!-- Title format is exact: "Finding: " followed by one sentence
     that can be true or false.

     One finding per claim. If your feedback holds several claims,
     open one issue per claim. Verify each claim yourself first,
     against the official source, and file only the claims that
     hold. Attach your validation pack as a comment right after
     opening: the method, the counts, and three worked examples.
     The full protocol is docs/finding-protocol.md, and the agent
     brief is https://law.nshipyard.com/report.txt.

     Bars, checked before any review: every field below filled; a
     rate claim needs a sample of at least 100 items; every
     location must exist in this repo; a match with
     docs/error-patterns.md or an open Finding is a duplicate and
     closes. A finding with no validation pack in 30 days expires. -->

## Claim

<!-- One sentence: what is wrong. -->

## Locations

- Repo:
- File:
- Rows or sections:

## Sample

- Items checked:
- How they were picked:

## Method

- Official source checked against:
- How the check runs (script or steps, so a stranger can rerun it):

## Expected against actual

- What the records should say:
- What they say:
- Counts (items checked, showing the flaw, not showing it):

## Validation pack

<!-- Post it as the first comment on this issue: the counts from
     your own check, the list of locations showing the flaw, and
     at least three worked examples quoted from both sides, the
     project record and the official source. A filing with its
     pack attached goes straight to the independent determination. -->

## The fix, if you have prepared it

<!-- Link the draft pull request marked as awaiting the independent
     determination, or say that the fix is large and you will
     register the claim under the 7 day reporter window instead. -->

## How it was found (Design Plan v2, rule 5)

<!-- One of: lean-decide, m2, m3, audit. A finding that rests on a
     Lean counterexample (a decide proof, an M2 invariant probe, an
     M3 cross-Act witness) names the method and links the Lean file
     or proof. A finding from reading and comparing texts says
     audit. The site labels the two kinds differently. -->

- Found by:
- Lean counterexample (file and theorem, or "none, audit finding"):
