---
name: Lift claim
about: Claim one done block to lift its prose conditions into typed Lean logic
title: "Lift: <block-id>"
labels: ["lift-claim"]
---

<!-- Title format is exact: "Lift: " followed by the block ID of a
     block whose registry status is "done", for example
     "Lift: pilot-ita". The claim flow is the block claim flow:
     48 hours, renewed by recorded progress, 14 day ceiling.
     The rules are docs/design-plan.md, stage 7. -->

## Block

- Block ID (status must be "done"):
- Rules in the block:
- Prose conditions to lift (count):

## Plan

- Domain structures this block needs (tax, criminal, benefits):
- Predicates to define, named as Lean definitions:
- Fields to fill (cond, modality, deeming, validity), each optional
  with a default of none until stage 4a lands:
- Agent and setup I am using:

## Bar

- No string atoms: a condition is a Lean predicate, never
  Cond.atom with a string.
- The block compiles unchanged apart from the lifted fields.
- A second reading judges the lifted fields against the full
  provision text, as for a new block.
