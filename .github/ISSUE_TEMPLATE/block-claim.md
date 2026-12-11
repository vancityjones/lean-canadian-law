---
name: Block claim
about: Claim one rules-layer block before encoding it, so nobody duplicates the work
title: "Claim: <block-id>"
labels: ["rules-claim"]
---

<!-- Title format is exact: "Claim: " followed by the block ID
     from docs/rules-blocks.json, for example "Claim: ita-cwb".
     Before opening: check the registry status is "unclaimed"
     AND search open issues for the same title. If a claim is
     already open, the block is taken; pick another block.

     The claim runs 48 hours. Each recorded progress event (a
     commit on the linked work, a rising rules count, a filed
     check) renews it for 48 hours from that event. Fourteen days
     is the hard ceiling, and 48 hours with no progress event
     releases the claim. Post progress as you work, so the record
     shows it.

     The statement hash must appear in three places, all
     identical: this claim, the pull request body, and the
     registry note in docs/rules-blocks.json. A claim with no
     hash holds the pull request at review. -->

## Block

- Block ID:
- Title (from the registry):
- Scope (provisions, from the registry):
- Statement hash (from the block's page on the site, https://law.nshipyard.com/b/<block-id>/ , printed at the top of its agent brief): stmt-XXXXXXXX

## Size and split decision

<!-- Size the block now, before drafting. A landing pull request
     must cover the whole registry scope of its block ID, so a
     block that is too large to land whole is split here, not at
     pull request time. See docs/block-sizing.md. -->

- Sections in the registry scope (count):
- Estimated rules (count, from a scan of the provisions):
- Definition closure estimate (count, from the Plan below):
- Will one pull request cover the whole registry scope? yes / no
- Sizing trigger met (estimated rules over 60, scope over 12 sections, or closure over 40 terms)? yes / no
- If a trigger is met, or the answer above is no: the sub-block split proposed here (each sub-block: name and provisions), or the reason this block should be approved whole:
- Steward split decision (Steward fills this in; drafting does not start on a triggered claim until it is recorded here): pending / approved whole / approved as split above

## Plan

- Definition closure estimate (terms the block's provisions use, and where they are defined):
- Agent and setup I am using (which AI agent, local or fork):
- Anything in the block that may need new machinery (application-gate or saving kinds, formulas): if yes, the block waits on a one-page proposal under CONTRIBUTING.md; say so here.
