# The rule shape: the encoding contract for the rules layer

One page that states what a contributed rule must look like. It is
derived from the F6 pilot as it stands: the core types in
CaLaw/Rules.lean, the encodings in tools/rules_pilot.py, rendered
to Rules/CriminalCode.lean and Rules/IncomeTaxAct.lean. Where the
pilot is silent, this document says so instead of inventing a
convention. New machinery (a field, a kind, a checker) starts as a
one-page proposal under CONTRIBUTING.md, never as a silent
extension inside a block.

## Where a rule lives

A rule is data, not a formula. The encoding is a record in a
Python data file under tools/, in the pattern of
tools/rules_pilot.py: the tool checks the data mechanically and
renders it to a slice file under Rules/, which the Lean kernel
then checks. Never edit a rendered Rules/*.lean file by hand; edit
the data and re-render. The slice file is the unit of publication:
one block, one slice.

## One block means the whole block

A landing pull request covers the whole registry scope of its
block ID: every provision in the block's `scope` field in
docs/rules-blocks.json, closed over the definitions it uses.
A slice that covers part of a block's scope is work in progress,
not a landing pull request: keep it as a draft, or split the
block first. Splitting is a registry act, not a pull request
shape: the original block is replaced in docs/rules-blocks.json
by named sub-blocks, each with its own scope, and each sub-block
is then claimed, encoded, and landed whole, one block, one
slice. If a block looks too large to land whole, the time to
say so is at the claim, before drafting, under the sizing rule
in docs/block-sizing.md. Steward decides splits on the claim
issue; a contributor never has to guess, and never discovers
the question at pull request time.

## The record

Each rule is a `CaLaw.Rules.Rule` with exactly these fields:

- **id**: unique in the slice. Form: the Act prefix (`ITA` or
  `CC`), a hyphen, the provision designation flattened with
  hyphens, and a suffix letter when one provision yields several
  rules. Examples: `ITA-2-1`, `ITA-18-1A`, `CC-25-3`, `CC-2-MD`
  (a suffix may name the defined term).
- **provision**: the provision designation as cited, for example
  `"18(1)(a)"` or `"2"`. Must be the section label itself or the
  section label followed by a parenthesised subdivision; the
  kernel checks this (`provisionsMatchSections`).
- **sectionLabel**: the provision's section label in the
  structural layer, for example `"18"`. The kernel checks the
  section exists (`sectionsExist`).
- **kind**: one of the seven kinds below.
- **actor**: who bears the norm, in plain words ("a taxpayer
  computing income from a business or property", "the Minister").
  Definition rules carry `"the Act"`.
- **statement**: the rule in our words, one operative statement.
  It may, and where true must, record partial coverage in words
  (see Marked gaps).
- **conditions**: the conditions the provision attaches, as plain
  strings, including extent limits ("to the extent that...") and
  carve-outs written inside the provision's own text.
- **overrides**: the override edges, below. Empty list when the
  provision states none.
- **quote**: the source's words, verbatim from the official XML
  text layer, whitespace normalised. A quote must be a verbatim
  substring of the provision's section text; the checker tool
  verifies this mechanically, and verifies every override edge's
  `words` the same way. Take quotes from runs of operative text
  that do not cross a marginal note: marginal notes interleave in
  the text layer and are not part of the provision.

## The seven kinds

`RuleKind` in CaLaw/Rules.lean:

- **duty**: someone must do something (pay the tax, s. 2(1); keep
  records, s. 230(1)).
- **prohibition**: something must not be done or may not happen
  (no deduction for capital outlays, s. 18(1)(b); no conviction
  for a common-law offence, CC s. 9).
- **permission**: something may be deducted, done, or allowed
  (the deduction chapeaux of ss. 8(1) and 20(1)).
- **power**: someone is authorised to act on the world (inspect
  and enter, s. 231.1(1)).
- **definition**: the provision fixes what a term or a computed
  amount means. By the pilot's stated convention this kind also
  carries computation provisions (the definition of taxable
  income, s. 2(2); the rate schedule, s. 117(2)), purpose and
  principle statements, and scope provisions (CC s. 8(1)-(2)).
- **penalty**: liability to a penalty and its measure (s. 163).
- **exemption**: a class is taken out of a charge or a duty
  (s. 241(3), taking proceedings out of the confidentiality
  prohibitions).

### Two kinds that do not exist yet

The pilot's record names the strain plainly, and the fix is a
proposal, not an improvisation:

- **Application gate**: a provision that fixes when another rule
  applies (the GAAR gate, s. 245(4)). Until a proposal adds the
  kind, a gate is carried as a **definition** of the gated rule's
  reach, with the strain recorded in the statement (the pilot's
  ITA-245-4 is the worked example), and its edge to the gated
  rule is a `subjectTo` override edge sitting on the gate
  provision, where the gating words appear. Carrying a gate as an
  **exemption** is an error: it invents an exempt class. The
  pilot's first pass made it and the second reading caught it.
- **Saving**: a provision that preserves a right, a power, or a
  liability from the effect of another rule. Until a proposal
  adds the kind, a saving is recorded as an **exception**
  override edge on the preserving provision, whose target is the
  thing preserved (a power, a right), with a note saying it is a
  saving (the pilot's CC-9 contempt edge is the worked example).
  Carrying a saving as a condition is an error: the pilot's first
  pass made it and the second reading caught it.

## Override edges

An override is an edge, never a deletion: the overridden rule
keeps its own record, and the edge names the target and quotes
the override words. Each edge is an `OverrideEdge`:

- **kind**: one of five. `subjectTo` ("subject to X"),
  `notwithstanding` ("notwithstanding Y"), `forGreaterCertainty`,
  `exception` ("except...", "does not apply"), `deeming` (the
  provision directs that one thing be treated as another).
- **target**: the provision designation overridden (for example
  `"18(1)(a)"`), or, when the override aims outside the slice,
  the words that name the target (for example `"this Part"`,
  `"any other Act of Parliament or other law"`).
- **targetEncoded**: whether the target is the provision of
  another rule in the same slice. The checker computes this flag
  from the slice; do not hand-tune it. The kernel then proves
  every edge marked encoded resolves (`overridesResolve`).
- **words**: the override words, verbatim, substring-checked
  like the quote. The edge sits on the provision whose text
  contains the words, never on the provision they describe.
- **note**: anything the second reader needs about the edge; may
  be empty. One quoted phrase that carries several edges gets
  the full note on the first edge and empty notes on the rest.

Deeming edges are the special case: their target is a subject
matter, not a provision ("a trust, deemed an individual in
respect of the trust property"), so a deeming edge is never
marked encoded. Deeming rules themselves are ordinary rules
(usually kind **definition**) whose overrides carry the deeming
edges; a provision can deem more than once, and every deeming in
it needs its own edge. The pilot missed a whole second deeming
on its first pass (ITA-104-2); read for them.

## Definitions and definition links

- Every defined term a block relies on gets its own rule, kind
  **definition**, one rule per term (CC s. 2, ITA s. 248(1) are
  encoded term by term).
- A definition by cross-reference ("taxable capital gain has the
  meaning assigned by section 38") records the reference in its
  **statement**, not as an override edge: nothing is overridden
  (the pilot's ITA-248-TCG is the worked example).
- A block's definition closure (every term its provisions use,
  traced to a definition in the Act or the Regulations) is
  counted before drafting starts; definitions a block uses but
  does not encode are named in the block's pull request as gaps.

## Formulas and thresholds

The pilot carries computation in words: a rate schedule inside
the **statement** (ITA-117-2), a measure inside the
**conditions** ("the greater of $100 and 50 percent of...",
ITA-163-2). That is still the form of the pilot slices, and it
is recorded here as debt: the pilot's 63 rules carry
prose formulas, and every check in this section applies only
where a formula is typed. The pilot is not re-encoded to fix
this; new blocks that compute amounts use the typed form.

The typed form exists since stage 1 of the benefit regimes:
a rule may carry a **formula**, a `CaLaw.Rules.Expr` over exact
rational amounts (literals, variables, addition, subtraction,
multiplication, rates, lesser, greater, and the excess
operation, which is a subtraction floored at zero), evaluated
by the kernel against named inputs. The Canada Workers Benefit
slice (ss. 122.7 to 122.72) is the worked example: 41 rules,
8 with typed formulas. A contribution must not invent a
private representation beyond this expression type; where the
expression type cannot state a computation, the computation
stays in prose and the statement says so.

Thresholds, day counts, deadlines, and dollar amounts that a
typed formula uses live in the formula as literals. Amounts a
prose rule uses still live in **conditions** or the
**statement** as text.

### What a block with typed formulas must also ship

Three requirements, added 2026-12-09 with the verification
upgrades recorded in docs/lawyer-agent.md:

1. **Comparator accounting run.** tools/comparators.py over the
   block's rules, English and French: every amount in the
   provision text carries its comparator phrase, and the scan
   checks each phrase against the comparator in the encoded
   formula, in both directions, plus the statutory floor
   phrase against the formula's floor. The run is recorded in
   the block's registry entry, with its flags adjudicated.
2. **A generated boundary suite, passing.** tools/boundary.py
   generates Lean checks from the block's encoded thresholds
   and comparators (threshold, one unit below, one unit above,
   cap-crossing points), evaluated by `decide` against the
   slice's own rule formulas. The suite lives under tests/,
   outside the shipped slices, and must pass in full on the
   block as published. The generator's discrimination report
   (which comparator flips and threshold shifts its points can
   and cannot detect) is part of the block's record; a flip
   the suite cannot detect is stated, not hidden.
3. **Properties stated, and proved or limited in writing.**
   For each combination claim the block makes (phase-outs
   meeting, a band existing, an exemption's direction, two
   computations never netting), a property in the sense of
   CaLaw/Rules/Properties.lean, proved over the full input
   ranges of the typed formulas. Where a property cannot be
   proved over the full range with the current machinery, the
   property file states exactly where the proof stops, and
   any sampled evidence (a grid) is labelled as sampled. A
   property that fails on the encoding as written is a
   finding: it is recorded, and the rule is not quietly
   changed to make it pass.

## The three checking layers and their registry fields

The three requirements above are the block's checking layers.
Each layer is recorded per block in the block's registry entry
in docs/rules-blocks.json, in its own field. The field holds
the recorded status only; a layer with no run recorded shows
its starting value, and nothing is inferred from the block's
other fields.

- **Comparator accounting** (field `comparators`): whether
  tools/comparators.py has run over the block's typed formulas,
  in English and in French, and what it found. Values:
  `not-run`, `run-clean`, `run-with-findings`,
  `not-applicable` (the block carries no typed formulas).
- **Boundary suites** (field `boundary`): whether
  tools/boundary.py has generated a suite from the block's
  encoded thresholds and comparators, and whether the suite
  passes in full on the block as published. Values: `no-suite`,
  `suite-generated`, `suite-passing`, `not-applicable`.
- **Combination properties** (field `properties`): how far the
  block's combination claims, stated as properties in the sense
  of CaLaw/Rules/Properties.lean, have been carried. Values:
  `no-candidates`, `candidates-listed`, `grid-tested`,
  `proved`, `limits-recorded`, `not-applicable`. A block may
  hold `proved` and `limits-recorded` at once only as two lines
  in its properties note; the field value takes the weaker one,
  `limits-recorded`.

The closing rule: a block with typed formulas cannot be marked
done until all three layers are recorded. Comparator accounting
has run, the boundary suite passes, and every candidate
property is either proved over the full input range or has its
limit recorded in the property file. A block whose formulas are
prose only records all three fields as `not-applicable`, with
the prose formula debt named in the block's notes, as the
pilots record it today.

## Marked gaps

Nothing is silently dropped. A gap is marked in one of three
ways, all visible in the published slice:

1. An override edge with `targetEncoded = false`: the target is
   outside the slice (another Act, a whole Part, a fact or a
   subject matter rather than a provision). 16 of the pilot's 29
   edges are marked this way.
2. A **statement** that names what is not encoded: "Only the
   chapeau is encoded; the listed amounts are not" (ITA-8-1,
   ITA-20-1); "the penalty amount is set by subsection (1.1),
   which is not encoded" (ITA-163-1).
3. A provision carried under a convention (computation,
   purpose, or gate carried as **definition**) with the strain
   recorded in the statement or the edge note.

Meaning that lives outside the statute book (a mental element
fixed by case law, an amount set by ministerial publication) is
a gap of the second kind: state what the text states, name what
it does not.

## What the kernel proves about a slice

Every slice file ends with these theorems, all proved by
`decide`, no `sorry`, no `native_decide` anywhere:

- `ids_unique`: rule ids are distinct.
- `sections_exist`: every rule's section exists in the Act's
  structural section list (the slice carries the list as
  `sectionLabels`).
- `provisions_match_sections`: every provision designation is
  its section label or the label plus a subdivision.
- `quotes_present`: every rule carries a non-empty quote.
- `overrides_resolve`: every edge marked encoded resolves to an
  encoded provision.
- Combination theorems (`combo_N`): `edgeExists` facts for the
  block's load-bearing interactions, the edges a reader would
  combine first. These are facts about the encoding, proved over
  it, not legal conclusions.

The checker tool additionally verifies, outside the kernel, that
every quote and every edge's words are verbatim substrings of
the provision's official XML text, and that every section label
is in the structural layer. Both layers must pass: the tool run
prints its counts and failures, and `lake env lean` on the slice
file must exit clean.

## Design Plan v2 additions (Dec 10, 2026)

docs/design-plan.md sets the rules for the upgrade stages. Three of
its rules extend this contract now, for work opened after it lands:

- New fields arrive optional, with defaults, in the stage 1 pattern.
  No existing field is removed or renamed outside a named migration
  stage.
- When the Cond type lands (stage 4a), conditions are typed Lean
  predicates over typed domain structures. A string atom is not an
  encoding. Until a block is lifted, prose conditions remain
  acceptable and are recorded as marked debt under Marked gaps.
- A finding that rests on a Lean counterexample names how it was
  found (decide, M2, or M3). The finding template carries a field
  for it.

Work opened before Dec 10, 2026 is exempt from these additions.
