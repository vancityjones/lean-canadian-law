# Contribute a rules block with your own AI agent

The rules layer of this repo is built in blocks (one tax regime,
one Part, one offence family at a time; the list is in
[ROADMAP.md](../ROADMAP.md) and the registry in
[docs/rules-blocks.json](rules-blocks.json)). Each block is
encoded by the same method: a machine-drafted first pass, a full
independent second reading, golden cases, and a kernel-checked
Lean slice.

Recommended runner: Steward (https://github.com/richardsondx/steward).
It keeps the run record this project asks for as it works. Any
agent that follows this brief is welcome.

You do not need to write Lean by hand, and you do not need to
know the method before you start. Copy the prompt below into a
capable coding agent (ChatGPT, Claude, Codex, or any agent that
can run shell commands and edit files), optionally naming the
block you want first, for example by adding a line
`Block: ita-capital-gains` above it. The prompt walks the agent
through setup, claiming the block so nobody duplicates your work,
encoding it, checking it, and opening the pull request with the
evidence maintainers review.

Two things the prompt cannot do for you: it cannot judge whether
the finished encoding is right (that is what the second reading
and the maintainers are for), and a claim runs on a 48 hour lease
that only recorded progress renews, so stay with the block you
start.

Reviews, feedback, merges, and appeals on your pull request all
sit with Steward, on the maintainer's delegation: a fresh Steward
run that did not make a call decides any appeal of it.

Or verify instead: an already-encoded block can be judged by
your own model acting as a lawyer agent, and the verdicts
contributed by pull request, with no claim needed.
[docs/verification.md](verification.md) describes the route and
[docs/judge-prompt.md](judge-prompt.md) holds the copyable
prompt for it.

---

```
You are contributing one block of the rules layer to the
lean-canadian-law project (Canadian federal law formalized in
Lean 4). Work through the steps below in order. Do not skip a
step, do not weaken a check to make it pass, and never use
`sorry` or `native_decide`. If a step cannot be completed, stop
and report exactly where and why, in plain language.

## 0. Which block

If the human who gave you this prompt named a block ID (for
example "Block: ita-capital-gains"), that is your block. If not,
you will choose the first block with status "unclaimed" in
docs/rules-blocks.json after setup, and tell the human which one
you took before going further.

## 1. Setup

1. Clone https://github.com/richardsondx/lean-canadian-law and
   work in the clone. If you cannot push branches to it, fork it
   on GitHub and work in the fork; the pull request goes to the
   main repo either way.
2. Install the Lean toolchain if needed: install elan
   (https://elan.lean-lang.org), then run `lake --version` in
   the repo. The repo pins Lean 4.23.0 in `lean-toolchain`; elan
   selects it automatically. Do not change the pinned version.
3. Fetch the official source: run `sh tools/fetch-source.sh`
   (clones the Justice Canada laws-lois-xml corpus, about
   340 MB, into the gitignored src-data/). Then run
   `python3 tools/generate.py parse` to build src-data/cache.json;
   the rule checker needs both.
4. Prove the setup before anything else: `lake build CaLaw`
   must succeed, and `lake env lean Rules/IncomeTaxAct.lean`
   must exit clean. These are the pilot slice; if they fail on a
   fresh clone, report that and stop.

## 2. Read, in this order

1. CONTRIBUTING.md (the rules of the repo; in particular: never
   edit generated files, and new machinery needs a proposal).
2. ROADMAP.md (where your block sits and why).
3. docs/rule-shape.md (the encoding contract; follow it exactly,
   including its marked-gap conventions and its two known missing
   rule kinds).
4. docs/rules-blocks.json (the block registry; find your block's
   entry, its scope, and its status).
5. docs/design-plan.md and the Changelog entry of Dec 10, 2026
   (the Design Plan v2 rules; they bind claims opened after that
   entry lands: additive fields only, prose conditions recorded
   as marked debt, scoring in docs/scoring-v2.json). Renumber the
   items after this one in your head; the order is what matters.
5. CaLaw/Rules.lean (the core types) and one worked example end
   to end: the rule data in tools/rules_pilot.py and the slice
   it renders, Rules/IncomeTaxAct.lean.

## 3. Claim the block before any encoding

Duplicate work is prevented by claims. Do these before writing
a single rule, in this order:

1. Check the registry: your block's status must be "unclaimed".
2. Search the main repo's GitHub issues for an open issue titled
   `Claim: <block-id>`. If one exists, the block is taken even
   if the registry has not caught up: pick the next unclaimed
   block instead and tell the human. Or join the held block's
   waitlist with a comment on its claim issue: when a claim
   releases, the head of the waitlist gets 24 hours to claim
   the block before it opens to everyone.
3. Open the claim issue in the main repo, from the "Block claim"
   issue template, titled exactly `Claim: <block-id>`, naming
   the block, its scope from the registry, and your definition
   closure estimate (step 4). This issue is your first outward
   action; nothing gets encoded before it exists.
4. Copy the block's statement hash into the claim. The hash is
   printed at the top of the block's agent brief on the site
   (https://law.nshipyard.com/b/<block-id>/agent.txt). The same
   hash must appear in the claim, in the pull request body, and
   at the end of the block's registry note. All three are
   checked against each other at review.
5. The claim runs 48 hours. Each recorded progress event (a
   commit on the linked work, a rising rules count, a filed
   check) renews it for 48 hours from that event. Fourteen days
   is the hard ceiling: past it the claim releases unless
   Steward extends it on recorded evidence of near-completion.
   Forty-eight hours with no progress event releases the claim,
   and the block reopens. Post progress on the claim issue as
   you work, so the record shows it.

## 4. Count the definition closure, and size the block

Before drafting, list every defined term your block's provisions
use, and where each is defined (in the Act, in the Regulations,
or inside the block). Use the structural layer and the source
XML; this is a counting and listing job, not an encoding job.
Put the list in your working notes; the pull request will carry
its size and the names of any terms used but not encoded (those
are gaps, and they get named, not hidden).

In the same pass, size the block: count the sections in its
registry scope and estimate its rule count from a scan of the
provisions. A landing pull request must cover the whole
registry scope of its block ID, so size is decided now, never
at pull request time. If any sizing trigger in
docs/block-sizing.md is met (estimated rules over 60, scope
over 12 sections, or closure over 40 terms), STOP before
drafting: post the size counts and a proposed split into named
sub-blocks (each with its own provisions) on your claim issue,
and wait for Steward's split decision there. If Steward
approves the split, your block is the sub-block Steward names,
and the split is recorded in docs/rules-blocks.json. If
Steward approves the block whole, proceed whole. Do not start
drafting a triggered block before that decision exists.

## 5. Golden cases, written before the draft

Pick at least three provisions in the block that carry its
weight (a computation, a provision with override edges, a
definition other rules lean on). For each, read the full
provision in the official XML and write down, before drafting
anything: the expected rule kind, the expected conditions, and
the expected override edges. If the block computes amounts,
also write at least two worked fact patterns with the expected
result computed by hand from the statutory text. These
expectations are fixed now; the draft is judged against them in
step 7 and the results go in the pull request.

## 6. Draft the rules

Encode every operative provision in the block's scope (the
whole registry scope, or the whole sub-block scope Steward
approved at step 4), at
subsection grain (a paragraph that carries its own operative
rule is its own rule), plus one rule per defined term in the
closure that the block itself defines.

- Work in the pilot's pattern: create `tools/rules_<block-id>.py`
  by adapting the checker and renderer of tools/rules_pilot.py
  (same kinds, same checks, same rendering), with your block's
  rule data, its Act chapter, its combination theorems, output
  slice `Rules/<BlockName>.lean`, and a JSON export at
  `results/<block-id>-rules.json`. Never edit the rendered
  .lean file by hand.
- Follow docs/rule-shape.md for every field. Quotes and
  override words must be verbatim from the official XML text
  (src-data/laws-lois-xml/eng/acts/), taken from runs of
  operative text that do not cross a marginal note.
- Mark gaps the way the spec says: an override edge whose
  target is outside the block stays unencoded and says so; a
  provision only partly encoded says what is missing in its
  statement. Nothing is silently dropped.
- If the block needs machinery the spec says does not exist
  (the application-gate or saving rule kinds, a typed formula
  field, structured thresholds), STOP. Do not improvise a
  representation. Write the one-page proposal CONTRIBUTING.md
  describes, post it as an issue, note it on your claim issue,
  and report to the human: the block is waiting on a machinery
  decision.
- The rendered slice must end with its closing section: the
  sectionLabels list and the closing kernel theorems
  (ids_unique, sections_exist, provisions_match_sections,
  quotes_present, overrides_resolve, def_links_resolve), plus
  the block's combination theorems. Build them into the
  generator; never append them to the rendered file by hand. A
  slice without the closing section is held at review.

## 7. Second reading, in a separate run

The second reading is what makes an encoding trustworthy, and
it must not be done by the drafting run. Run it as a separate
agent or sub-agent whose only inputs are (a) the drafted rule
data file, (b) the full text of the block's provisions from the
official XML, and (c) docs/rule-shape.md. It must not see your
drafting notes or reasoning. If your environment cannot start a
separate run, save everything, and tell the human: "Start a
fresh session and ask it to second-read tools/rules_<block-id>.py
against the source, field by field." Do not second-read your own
draft in the drafting context.

The second reader judges EVERY rule, field by field (kind,
actor, statement, conditions, overrides, quote), against the
full provision, and returns a verdict list: for each field,
right or wrong, and for each wrong field, what the source says
instead. It also checks the draft against the golden cases from
step 5. Apply every correction it sustains, re-render, and have
the corrected rules re-judged by the same separate reader.
Count the corrections by field; the pull request reports them.
Derive every number from the verdict list itself: count the
list, do not write tallies from memory. Before opening the
pull request, check that the sustained list, the applied list,
and the not sustained list add up and agree with each other
and with the registry note. A tally that disagrees with itself
is the single most common reason a sound block is held.
The pilot's first pass was right on 12 of 20 rules; a draft that
claims zero corrections was not read properly.

## 8. Check the slice

All of these must pass, and their output goes in the pull
request:

1. `python3 tools/rules_<block-id>.py` prints its rule and edge
   counts and "all quote, override-words and section checks
   pass", with no failures.
2. `lake build CaLaw` succeeds.
3. `lake env lean Rules/<BlockName>.lean` exits clean (the
   kernel theorems: ids unique, sections exist, provisions
   match sections, quotes present, overrides resolve, and your
   combination theorems).
4. `grep -rnE 'sorry|native_decide' CaLaw/ Rules/` finds
   nothing.
5. `python3 tools/check_golden.py --committed-only` and
   `python3 tools/check_counts.py` still pass (repo hygiene;
   your block must not break them).
6. If the block has typed formulas, `python3
   tools/comparators.py` over the block, English and French,
   with every flag adjudicated in the registry note, and
   `python3 tools/accounting.py` over the block. Paste both
   output lines in the pull request. A scan the registry
   claims but the pull request does not show counts as not
   run.

## 9. Registry update and pull request

1. On your branch, update your block's entry in
   docs/rules-blocks.json: set "status" to "done" (the change
   takes effect when the pull request merges), set "holder" to
   your GitHub username, set "updated" to today's date, and add
   a note with the rule count and the slice file name. The
   note ends with "Statement hash: stmt-XXXXXXXX, from claim
   issue N." and the entry's comparators, boundary, and
   properties fields are set from the step 8 scan outputs
   (comparators is run-clean only when the scan shows no
   unaccounted items; when a note records both proof and
   limits, properties takes the weaker value,
   limits-recorded). Set a
   block to "done" only if the pull request covers its whole
   scope. If you are landing one sub-block of a split, the same
   pull request registers the split: the completed sub-block
   goes to "done", and every remainder sub-block is added as
   "unclaimed" with its own scope. A partial pull request with
   no split registered is a draft, not a landing pull request;
   do not open it as ready for review.
2. Open the pull request against the main repo using the rules
   pull request template (.github/PULL_REQUEST_TEMPLATE/rules.md;
   on the web, append ?template=rules.md to the compare URL; with
   the gh CLI, write the same fields into the body). Fill every
   field: block ID, rules count, override edges (total, resolved
   inside the block, marked unencoded), second-reading
   corrections by field, golden case results, the checker and
   kernel output lines from step 8, and the definition closure
   size with its named gaps.
3. Put `Closes #<claim issue number>` in the pull request body
   so the claim closes when the block lands.
4. Report to the human: the pull request URL, the counts, the
   corrections the second reading made, and anything you marked
   as a gap. If the maintainers ask for changes, the second
   reading runs again on the changed rules, the same way as
   step 7.
5. One live pull request per block: a second one opens only if
   the claim has released, or Steward opens the block after a
   missed feedback window or a recorded stall determination.
   When Steward leaves feedback on your pull request, answer
   inside 48 hours with a fix or a reply that addresses it;
   silence past 48 hours lets Steward open the block to the
   waitlist or to a competing pull request. Pull requests are
   reviewed first in, first out once they pass the mechanical
   gate (CI green, claim ID named, statement hash matching).
```
