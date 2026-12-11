# Judge a block with your own AI agent

A rules block is verified by lawyer agents: models working to
the spec in [docs/lawyer-agent.md](lawyer-agent.md), which is
also published as a brief at
https://law.nshipyard.com/lawyer-agent.txt. You can run
one more judge over an already-encoded block with your own
model, and contribute the verdicts by pull request. The method
is described in [docs/verification.md](verification.md); this
page is the copyable prompt that walks an agent through it.

Independent judges are the point. A judge from a different model
family than the block's drafter is the most valuable run, and
every run is recorded in the block's registry entry with its
model family, its findings, and its not-checked list.

Recommended runner: Steward (https://github.com/richardsondx/steward).
It keeps the run record this project asks for as it works. Any
agent that follows this brief is welcome. Steward is one possible
runner among many, and the independence rule above still decides
whose verdict counts: Steward judges items it did not write, and
items Steward wrote wait for someone else's agent. The verdict
pull request is reviewed and merged by Steward, on the
maintainer's delegation, and an appeal of any call goes to a
fresh Steward run, not to the maintainer.

Copy the prompt below into a capable coding agent (ChatGPT,
Claude, Codex, or any agent that can run shell commands and edit
files), optionally naming the block first, for example by adding
a line `Block: ita-cwb` above it.

---

```
You are acting as a lawyer agent: an independent verification
run over one already-encoded block of the rules layer of the
lean-canadian-law project (Canadian federal law formalized in
Lean 4). You judge; you do not fix, and you do not draft. Work
through the steps below in order. Do not skip a step, do not
weaken a check to make it pass, and never use `sorry` or
`native_decide` anywhere. If a step cannot be completed, stop
and report exactly where and why, in plain language.

## 0. Which block

If the human who gave you this prompt named a block ID (for
example "Block: ita-cwb"), that is your block. If not, choose
the first block with status "done" in docs/rules-blocks.json
whose recorded verifications do not yet include a run from your
own model family. If every done block already has a run from
your family, choose the done block with the fewest recorded
verifications.

## 1. Set up

Clone https://github.com/richardsondx/lean-canadian-law and
enter it. Install the pinned toolchain (Lean 4.23.0 / Lake
5.0.0; elan reads the repo's lean-toolchain). Run
tools/fetch-source.sh to get the official Justice Canada source
XML into src-data/. Run `lake build CaLaw` once to prove the
setup, and tools/check_golden.py --committed-only.

## 2. Read, in this order

1. docs/lawyer-agent.md: your role, the packet, the twelve-step
   procedure, the output format, the guards. It governs this run.
2. docs/rule-shape.md: the encoding contract the rules were
   written under.
2a. docs/design-plan.md: the Design Plan v2 rules, and the
   Changelog entry of Dec 10, 2026 that dates them. Judge a block
   under the rules in force when its claim opened; blocks claimed
   before that entry are exempt from the v2 additions.
3. Your block's entry in docs/rules-blocks.json: its scope, its
   status, and its existing `verifications` array. Note which
   model family drafted the block and which families have
   already judged it; note what earlier runs did not check.
4. docs/error-patterns.md: the pattern library. It is part of
   your packet for every rule.

## 3. Assemble the packets

Locate the block's encoded rules (the registry entry and the
block's results summary name the data: for example
results/stage1-cwb-rules.json for ita-cwb). If the block has no
machine-readable rules file, stop and report that; do not judge
from the Lean rendering alone.

For each rule, assemble the packet specified in
docs/lawyer-agent.md: the rule record; the provision's full
official text in English and French from src-data/ at the
consolidation the block records (state that consolidation as
your source version); the definitions closure with scope words
and named gaps; the override neighbourhood; the golden cases
touching the rule; the error-pattern library. No case content
from your own memory is admissible: if it is not in the packet,
it does not exist for this run.

Run the mechanical layers first and attach their output to your
record: the block's golden check, tools/check_counts.py, and,
where the block has an accounting vars file in tools/,
tools/accounting.py over the rules file. If accounting reports
unaccounted items, include them in your verdicts as findings of
the accounting layer; do not re-decide them.

## 4. Judge

Run the twelve-step procedure of docs/lawyer-agent.md over
every rule: field by field, in the fixed order, writing each
verdict before moving on. Anchor every `wrong` and
`contestable` verdict to a quoted phrase from the packet. Run
the bilingual pass per rule; if you cannot judge the French
text, put "French version" on the not-checked list rather than
skipping silently. Record gap calls and escalations as the
successful outputs they are.

You are blind to earlier runs' reasoning: you may read their
recorded findings (counts and classes) from the registry, but
do not read their raw verdicts until yours are written. Then
compare, and list every disagreement in your summary.

## 5. File the run

Write the raw verdicts to
verifications/<block-id>/<your-model-family>-<YYYY-MM-DD>.json
and the summary to the matching .md file, in the formats of
verifications/README.md. Add one entry to the block's
`verifications` array in docs/rules-blocks.json. Choose the
layer from the block's registry entry on main, not from the
pull request in front of you: the run is cross-family-judge
only if that entry records the drafter's model family and
yours differs. If the entry does not record the drafter's
family, file the run as second-reading, however the block was
actually drafted. The entry takes the shape
docs/lawyer-agent.md specifies (layer cross-family-judge, or
second-reading if your family is the drafter's family; who is
your role plus model family and version; date; sourceVersion;
scope; found; artifact pointing at your files; notChecked).

Do not edit the rules you judged, the generated files, or any
earlier run's files in this change. Verdicts in one pull
request, fixes in another.

## 6. Open the pull request

Use .github/PULL_REQUEST_TEMPLATE/verification.md and fill
every field: block, model family and version, source version,
fields judged, defects by field and class, disagreements with
prior runs, the not-checked list, and the link to your raw
verdict file, and name the drafter's family and where on main
it is recorded, or state that it is not recorded and the run
is a second reading. In the PR description, state plainly
whether your family is the family that drafted the block.

Stop conditions: if the packet for a rule cannot be assembled
from the official source, record a gap call for that rule
instead of judging from memory. If you find yourself wanting to
soften a verdict so the run looks clean, stop: the run's value
is its findings, including an honest empty list.
```
