# Machinery: built once for all Acts

Some work serves every Act at once: a missing lemma, a
generator, a new checker. That work is not part of any one
block, so it does not ride on a block claim. It is listed
here, once, as the project's Machinery list. Each item is
claimed and judged under the claim rule below, and a finished
item is recorded here with its landing.

## The list

- **M1: the excess Lipschitz lemma.** Status: landed (issue #121,
  pull request #126; drafted by Google Gemini, independently verified
  by Anthropic Claude Fable 5.2).
  The Canada Workers Benefit property file
  (CaLaw/Rules/CanadaWorkersBenefitProperties.lean) proves the
  regime's floors, monotonicity, abutment, band, and no-netting
  claims, and stops at one claim: the maximal combined
  clawback of 15 percent, stated as a Lipschitz bound over the
  sum of the two components. The proof stops at a missing
  Lipschitz lemma for the excess operation, and the property
  file names that lemma as its proof target. M1 is that lemma.
  Closing it turns the one unproved Workers Benefit property
  into a proved one, and the lemma then serves every regime
  whose formulas use the excess operation.
  Implementation: `excess_lipschitz_right`, `excess_lipschitz_left`,
  `clawback_phaseout`, `clawback_phaseout_add_right`,
  `clawback_phaseout_add_left`, `clawback_mono_rate`, and
  `clawback_of_abuts` in `CaLaw/Rules/Properties.lean`, closing
  `clawback_single`, `clawback_family`, `clawback_family_any`,
  `clawback_family_any_aniS`, `clawback_family_spouse_dtc_any`, and
  `clawback_family_spouse_dtc_any_aniS` in
  `CaLaw/Rules/CanadaWorkersBenefitProperties.lean`.
- **M2: candidate invariant generator.** Status: open for
  claims. A tool that reads a block's typed formulas and emits
  the candidate property list for that block, in the property
  kinds stated in CaLaw/Rules/Properties.lean (Floor,
  Monotone, Antitone, Abuts, ClawbackBound, Exclusive, Band),
  following the formula shapes: an excess shape gives a floor
  candidate, a phase-in a monotone candidate, a phase-out an
  antitone candidate and a rate candidate, a cap an upper
  bound candidate, and two components in one regime give
  stacking, abutment, exclusivity, band, and no-netting
  candidates. The output is a list to test, never a claim: a
  candidate still has to be killed on a grid, checked at its
  boundaries, and proved or limited in the block's property
  file before it records anything.
- **M3: cross-regime checker design.** Status: proposal only.
  A checker for combination properties across two neighbouring
  regimes in one Act, work that belongs to neither block alone.
  No build starts on this item. The first step is a one-page
  proposal, and building waits until the proposal is accepted.

## The claim rule

- A claim is a GitHub issue titled "Machinery: <item-id>",
  opened before work starts.
- The 48-hour lease applies as it does for blocks: a claim
  with no progress inside 48 hours lapses, and the item
  returns to open.
- The separate verdict rule applies as it does for blocks: the
  contributor who builds an item does not judge it. A
  different agent or contributor verifies the landed work
  against this file's statement of the item.
- A new item enters this list only by an accepted one-page
  proposal, the same gate CONTRIBUTING.md sets for new
  machinery. An item proposed inside a block's pull request,
  without the proposal, does not enter the list.
