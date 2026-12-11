# Block sizing and splitting

One page that states how a rules block gets its size, so no
contributor discovers at pull request time that their block
was too large to land whole. This is the rule Steward applied
in PR #78 (ita-capital-gains, Dec 10, 2026), written down so
the next contributor meets it at the claim, not at the review.

## The rule

A landing pull request covers the whole registry scope of its
block ID (docs/rules-blocks.json, `scope` field), closed over
the definitions it uses. One block, one slice, whole scope.

A partial slice is not a landing pull request. It stays a
draft, or the block is split first.

## Size is decided at the claim

The claim issue (the block-claim template) carries three
counts, made before any drafting:

- the section count in the registry scope,
- the estimated rule count, from a scan of the provisions,
- the definition closure estimate.

A split decision is required before drafting when any one
trigger is met:

- estimated rules over 60,
- registry scope over 12 sections,
- definition closure over 40 terms.

The triggers start a decision; they are not a cap. Steward
decides on the claim issue, and records the decision there:

- **Approved whole**: the block lands in one pull request,
  however large. A mechanical, definition-heavy block is the
  usual case for this.
- **Approved as split**: the claim names the sub-blocks
  (each: an ID and its provisions). The claimant takes the
  first sub-block. The split is registered in
  docs/rules-blocks.json, in the pull request that lands the
  first sub-block at the latest, and every remainder sub-block
  stands as `unclaimed`, claimable by anyone under the normal
  claim rule.

Drafting does not start on a triggered claim until the
decision is recorded. An untriggered claim needs no decision:
proceed.

## Splitting at landing time

If a block was claimed without a trigger and the work still
lands in parts (the PR #78 case), the landing pull request
itself registers the split:

- the sub-block it completes is set to `done`, with its own
  scope in the registry,
- every remainder sub-block is added as `unclaimed`, with
  its own scope,
- the original block ID does not survive as a partial entry,
  and no block is set to `done` for partial work.

## Steward's side of the rule

New registry blocks are sized when Steward or the maintainer
creates them: a proposed block that meets a trigger is
registered as sub-blocks from the start, or its registry note
says why it is one block. Existing unclaimed blocks that meet
a trigger get the same treatment at claim time, under the
claim rule above; nobody inherits a silent giant.

Worked example: `ita-capital-gains` was registered as
ss. 38 to 55. PR #78 landed 46 rules covering roughly a fifth
of that scope, completely and checked. Steward's decision
(Dec 10, 2026): land it as `ita-capital-gains-core`, and
register the remainder as unclaimed sub-blocks (special
dispositions; change in use and adjusted cost base; the
remaining definitions and ss. 54.2, 55). The slice was right.
The registry scope was the thing that was wrong, and it was
wrong from the day the block was registered, not from the
day the contributor claimed it.
