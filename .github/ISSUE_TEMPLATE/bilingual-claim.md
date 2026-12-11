---
name: Bilingual claim
about: Claim one block to encode its French text independently and prove equivalence or file a divergence
title: "Bilingual: <block-id>"
labels: ["bilingual-claim"]
---

<!-- Title format is exact: "Bilingual: " followed by the block ID,
     for example "Bilingual: ita-cwb". The claim flow is the block
     claim flow: 48 hours, renewed by recorded progress, 14 day
     ceiling. The rules are docs/design-plan.md, stage 7. -->

## Block

- Block ID:
- French source (official XML, French text layer):

## Plan

- The French encoding is done from the French text alone, without
  reading the English encoding first: yes / no
- Agent and setup I am using:

## Outcome (one of the two)

- Equivalence: a Lean proof that the English and French semantics
  agree (enSemantics equivalent to frSemantics), or
- A divergence finding, filed as a Finding issue, where the two
  texts do not agree in scope or comparator (the R. v. Daoust case).
