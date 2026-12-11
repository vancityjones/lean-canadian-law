# Steward charter and run record: Lean Canadian Law

## The job Richardson approved

Dec 8, 2026: use Steward, do it to completion, and start a repo. Make sure it has a proper readme, and strong branding with the Canadian flag and maple leaf.

Hard gates from that instruction:

- Creating and pushing the GitHub repo is authorized.

## Scope

The structure layer and the reference-proof layer of Lexifina's
method, for Canadian federal law:

- every English Act (973) and regulation (4,901), and the French
  mirror (973 and 4,901), as generated Lean values
- the Constitution Act, 1867, the Canada Act 1982 (U.K.), and the
  Constitution Act, 1982 including the Charter, from the separate
  official HTML source
- kernel-proved reference checks per instrument (internal, external,
  definition references)
- executable checks for duplicate designations and for
  English/French structural divergence
- a generated results folder, a full build record, branding, README

Out of scope, queued with reasons in the README Limits section:
the typed rules layer, meaning-level English/French comparison,
untagged plain-text references, tracing faults to amending laws,
bill linting, the French constitutional text (source would not
download from this network; retried, see unit record).

## Completion predicate

The run is done when all of these hold, checked by an independent
verifier and a judge in fresh context:

1. The generator converts the official XML for every instrument,
   EN and FR, with part/schedule context in section identity.
2. The Constitution is included from its official source, with
   provenance stated.
3. Reference checks are proved in Lean per instrument, with an
   exact fault list per instrument. Kernel proofs and executable
   checks are never blurred.
4. results/ holds the full generated fault lists and counts.
5. The library builds and every shard checks from a clean state:
   no sorry, no extra axioms.
6. Branding files exist under assets/ and the SVGs render.
7. README.md states the real generated counts, the method, the
   results, the build, the reproduction steps, the sources, and
   the honest limits.

## Unit record

- Generator: PASS. 11,748 instruments, 266,332 sections,
  987,199 subdivisions, 207,638 tagged references, 128 shards.
  Design notes: sections chunked at 250 per def (one literal for
  the Criminal Code overflowed the elaborator stack); the external
  check carries each chapter's index position (a full index scan
  per reference ran out of memory on the Criminal Code, measured;
  the position form checks the same fact and the whole Criminal
  Code shard checks in about 91 seconds).
- Constitution: PASS for the English text (155 + 4 + 65 sections,
  no repeated designation, proved). French text: QUEUED, the
  Justice Laws server closed the connection on every French
  fetch attempt from this network (3 URL forms tried, plus the
  English path pattern). Stated in the README.
- References: PASS, kernel-proved per instrument, exact fault
  lists. Faults: internal 2,652; external 30,537 (no link 25,439,
  gazette 4,354, const 542, not in index 202); definition
  references, local scope, 10,441.
- Results: PASS, all generated. Duplicates 840 (executable).
  Divergences 3,329 rows (executable).
- Build: PASS. Library builds; all 128 shards checked,
  128 PASS lines in results/build-log.txt.
- Branding: PASS. Maple leaf, flag, banner (SVG and 1280x640 PNG),
  favicon. Rendered with cairosvg and inspected. The leaf uses
  the official flag geometry (commit ce487cf).
- README: PASS, with the limits section naming every queued item.
- Independent verifier: PASS on 10 of 11 items. Recounts match,
  all 35,244 theorems match its recomputed fault lists,
  6 shards re-checked exit 0, constitution theorems depend on
  no axioms, banner render byte-identical. The one FAIL was
  git cleanliness at verification time (final build log lines
  and this follow-on section uncommitted), a sequencing item.
- Judge, fresh context: DONE. All 7 predicate units PASS.
  The git item ruled not a predicate failure: the close-out
  commit carries the verdict in VERIFICATION.md, so it cannot
  precede the verdict. That commit closes the item.
  VERIFICATION.md in this repo holds the full record.

## Fix cycles

- Index list literal (5,875 chapters) hit the elaborator recursion
  limit: fixed by chunking the index into 400-chapter parts.
- Instrument literals overflowed the elaborator stack on the
  Criminal Code: fixed by chunking sections and references at
  250 per def.
- External check by index scan ran out of memory (exit 137,
  measured twice): fixed by the index-position form of the check.
- Definition-reference check by scan timed out and ran out of
  memory on the Income Tax Act (1,158 references against about
  1,300 defined terms, s. 248 alone holds over 1,300 subdivisions):
  fixed by extending the position form to all three checks
  (internal, external, definition references). After the change
  the Income Tax Act shard checks in about two and a half minutes.
- Section chunking by count (250) still overflowed on the Income
  Tax Act: fixed by chunking sections on an item budget (2,000
  sections-plus-subdivisions per chunk def).
- Two heavy shards failed when checked two at a time in an early
  build (memory contention), and passed sequentially. The final
  build log records the run that counts.
- External fault count was inflated by spelling variants in link
  attributes (`C.R.C.,_c._945` vs `C.R.C., c. 945`, `SOR-87-19`
  vs `SOR/87-19`): fixed by generator-side canonicalization,
  documented in the README. Faults fell from 50,155 to 30,537;
  the remaining not-in-index count is 202.
- Constitution parser missed sections made only of subsections
  (1867 s. 29, 1982 s. 52 and others): fixed by scanning the
  page's own sectionLabel anchors. Final counts match the known
  structure of both Acts (1867: ss. 1-147 plus 51A, 92A, 93A,
  94A, 90Q.1, 90Q.2, 90S.1, 128Q.1; 1982: ss. 1-61 plus 16.1,
  35.1, 37.1, 54.1).
- Repo creation made a stub initial commit: rebased onto it, the
  scaffold commit sits on top. Repo topics could not be set (the
  fine-grained token gets 403 on the topics endpoint): cosmetic,
  accepted.

## Follow-on program (approved Dec 8, 2026, 13:15 EST, in this order)

Registered as the next Steward units. F1 starts as soon as the
close-out above is on the remote. Each unit: generator/verifier
separation, one commit per unit with explicit paths, README and
results updated in the same wave, numbers only from generated
files.

- F1 Plain-text references: a finder for untagged citations in the
  law text (patterns like "section 12 of the Criminal Code",
  "subsection 5(2)", French equivalents), precision measured on a
  hand-read sample and stated in the repo. Below the stated bar,
  the finder ships as draft and its faults do not enter the
  headline counts.
  - F1 outcome (Dec 8, 2026): finder at
    tools/find-plaintext-refs.py (tagged-element text excluded;
    XRefExternal name text kept, it carries no designation).
    366,678 citations found (bare 242,016, named 124,662;
    EN 183,400, FR 183,278). Resolved with target present
    252,116; unresolved 101,969 (anaphoric and generic names are
    unresolved, never faults); faults 12,593. Precision: sample
    240, stratified 60 per EN/FR x bare/named, hand-judged in
    context, 232 true positives = 96.7 percent against the bar
    of 95 percent set before measuring. Outcome: MERGED. The
    plain-text numbers stand in the README and counts.json as
    their own class; the tagged totals are unchanged. Executable
    layer only, no Lean shards, like duplicates and divergences.
  - F1 verification (independent verifier, Dec 8, 2026): all
    counts recounted and matched; fault spot-checks 15 of 15
    hold in the source XML; resolved spot-checks 10 of 10. It
    re-judged 40 sample items and disputed 2 verdicts (a
    land-survey "sections" in a park boundary description, and
    one coming-into-force footnote): worst-case precision is
    230 of 240 = 95.8 percent, still above the bar, so the
    merge stands. The disputes are recorded in the verifier
    report kept with the run records.
- F2 Definition family scope: the definition check extended from
  one instrument to the Act family (enabling Act plus its
  regulations). Report the old count (10,441) against the new,
  and what remains.
  - F2 outcome (Dec 8, 2026): executable layer at
    tools/family-defs.py. The tool first recomputes the local
    faults from the parse cache and asserts they match the
    kernel-proved results/faults-defRefs.csv exactly (10,441);
    Gen/, CaLaw/, and that file are untouched. Family map from
    the EnablingAuthority element in each regulation's XML
    Identification block (XRefExternal link attribute, matched
    to the same language's Act chapters with the generator's
    canon(); a link-less XRefExternal matched by normalised Act
    title as a separate, weaker evidence class). Coverage:
    EN 4,764 of 4,901 regulations mapped (4,762 by link, 2 by
    title); FR 4,772 of 4,901 (4,771 by link, 1 by title).
    Unmapped: EN 137 (84 name a repealed or renamed Act in text
    with no link, 53 other-than-statutory authority), FR 129
    (76 and 53); unmapped regulations are families of one. One
    regulation per language also links to another regulation as
    an authority; in both cases it sits under the same enabling
    Act it names, so the link adds nothing, and the tool
    resolves it by inheriting that regulation's enabling Acts.
    Families are per instrument, not merged components: a
    regulation under two Acts belongs to both families, and one
    Act's family does not absorb the other Act's regulations
    through it (a union-find draft did merge them, producing a
    2,427-instrument component; caught and replaced before any
    number was reported). New count: 9,499 family-scope faults
    (results/faults-defRefs-family.csv), down 942 from 10,441.
    Regulation faults 4,126 to 3,374; Act faults 6,315 to 6,125;
    EN 3,187, FR 6,312. What remains, mechanical over all 9,499:
    2,945 defined in the same words in a different family;
    6,554 defined nowhere in the language in the same words.
    Hand-read seeded sample of 40 survivors (20 EN, 20 FR,
    results/f2-remains-sample.csv and
    results/f2-remains-verdicts.json): 24 defined-term uses
    pointing at a definition in a different Act or instrument
    (incorporation by reference); 14 defined in the same
    instrument or family in a form the tag extraction does not
    count (section or subsection definitions instead of
    Definition elements, and string variants like "Cosmetics"
    against "cosmetic"); 1 product term of an incorporated CSA
    standard; 1 plain-language use. No clear drafting error in
    the 40, so 9,499 is reported as an upper bound.
  - F2 verification (independent verifier, Dec 8, 2026): family
    map spot checks 12 of 12 mapped and 3 of 3 unmapped
    confirmed in the XML; its own full map reproduced the
    coverage exactly; local recomputation matched 10,441; its
    own family recomputation reproduced all 9,499 rows exactly;
    remains sample re-judged 10 of 10 in class agreement. One
    documentation fix from its review: the F2-S012 verdict note
    cited subsection 90.1(2); the definition is at subsection
    33(2) of the Employment Equity Act. Note corrected, no
    count depends on it. README and
    counts.json updated in the same wave: counts.json gained a
    defRefsFamily key, existing keys byte-identical (pure
    insertion, verified against the parsed original).
- F3 External fault classification: the remaining external faults
  classified into provincial statutes, repealed instruments, and
  other named classes; the unclassified remainder shrunk; README
  breakdown updated.
  - F3 outcome (generator, Dec 8, 2026): executable layer
    (tools/classify-external.py) over the kernel-proved rows;
    Gen/, CaLaw/, and results/faults-external.csv untouched.
    Pool classified: the 25,439 missingLink rows plus the 202
    notInIndex rows, 25,641. The gazette (4,354) and const
    (542) rows pass through with their by-design classes. The
    tool first proves its inputs: the XML (site, link) sequence
    of every fault-bearing instrument equals the cache
    externalRefs exactly, and the fault rows recomputed from
    the cache equal results/faults-external.csv exactly; both
    assertions run on every execution. Pool split:
    incorporatedStandard 4,757; otherFederalInstrument 4,302;
    provincialStatute 3,205; federalActByName 2,175;
    repealedInstrument 1,679; internationalOrForeign 1,422;
    gazetteDesign 339; constDesign 200; unclassified 7,562.
    Unclassified remainder: 25,641 before, 7,562 after. The
    repealed evidence is mechanical: an old-revision chapter
    link (C.R.C., R.S.C., S.R.C.), a match against the TOPS
    repealed and renamed list (see-references, entries with no
    statute number of their own, and former names sharing a
    statute number with a current title), or a pre-1988
    sessional or revision citation form in context. What
    remains unclassified is mostly bare words ("Code", 270)
    and former federal Act names no in-repo source proves
    repealed (Superannuation Act, Unemployment Insurance Act,
    Railway Act, and their French forms). Hand-judged
    stratified sample of 139 classified rows (seed 20261208,
    results/f3-sample.csv and f3-sample-verdicts.json): 121
    right, 87.1 percent. Five classes at 100 percent
    (constDesign, federalActByName, gazetteDesign,
    incorporatedStandard, repealedInstrument);
    provincialStatute 75 percent; internationalOrForeign 75
    percent; otherFederalInstrument 63 percent, reported as
    weak in the README. counts.json gained an f3 key, existing
    keys verified identical after parsing (pure insertion).
  - F3 fix cycle (generator, Dec 8, 2026), from the independent
    verifier's report: the verifier's totals, rule audit, and
    git checks passed; its re-judge agreed 26 of 30 (86.7
    percent) and named 4 wrong rows; its unclassified check
    found 9 of 10 sampled rows name identifiable instruments.
    Fixes: (1) "Loi des Sauvages" (the Indian Act) and "Loi du
    Yukon" (the Yukon Act) now land in federalActByName, and
    the territories' organic Acts are excluded from the
    province rules by name; (2) the year-form rule no longer
    fires when the text or context carries a foreign marker
    (Westminster, United Kingdom, Royaume-Uni added), so the
    Statute of Westminster, 1931 lands in
    internationalOrForeign; (3) the treaty-implementation-act
    rule's Act-form tests run on the normalised text, so an
    all-caps sessional title (TR/99-77) fires it; (4) a
    former-names table of 41 entries, built from the largest
    recurring unclassified texts, each with its evidence
    stated and its claimed current title asserted against the
    index at run time: former titles of indexed Acts to
    federalActByName, repealed or revoked instruments to
    repealedInstrument, three named federal instruments
    outside the index to otherFederalInstrument, and the three
    United Kingdom service Acts to internationalOrForeign.
    "Securities Act" with no province named stays unclassified
    on purpose. Remainder: 7,562 before this cycle, 6,376
    after (25,641 before F3). New pool split:
    incorporatedStandard 4,757; otherFederalInstrument 4,325;
    provincialStatute 3,164; federalActByName 2,504;
    repealedInstrument 2,536; internationalOrForeign 1,440;
    gazetteDesign 339; constDesign 200; unclassified 6,376.
    Fresh hand-judged stratified sample of 145 rows (seed
    20261208): 130 right, 89.7 percent. provincialStatute 90
    percent and internationalOrForeign 100 percent, up from
    75 and 75; otherFederalInstrument 56 percent, still the
    weak class, reported as weak in the README. Run 1 verdicts
    preserved as results/f3-sample-verdicts-run1.json; the new
    verdicts are in results/f3-sample-verdicts.json. counts.json
    f3 key updated in place, all other keys verified identical
    after parsing.
  - F3 close-out (independent re-verification and fix cycle 2,
    Dec 8, 2026): a fresh verifier, not the generator,
    re-checked the rows the fix cycle changed. (A) The
    FORMER_NAMES table holds 46 entries, not the 41 stated in
    the fix-cycle commit message and the first draft of this
    record: all 46 checked, the 8 entries claiming a current
    title all confirmed in the index. (B) Territory guard: the
    only pool row citing a territory organic Act by title
    ("Loi du Yukon", 1 row) is federalActByName; 0 rows classed
    provincialStatute by an organic Act; "Loi des Sauvages"
    5 of 5 federalActByName. (C) Foreign-marker guard: 1,192
    rows carry a foreign marker, 0 classed repealedInstrument
    by year-form; the 4 Statute of Westminster rows are all
    internationalOrForeign. (D) Hand-judged stratified sample
    of 60 fix-affected rows (seed 20261209): 57 right, 95.0
    percent. The 3 wrong rows: two citizenship rows and one
    Tlicho row. Fix cycle 2, driven by those findings: (1) the
    "Loi sur la citoyenneté canadienne" table entry corrected
    to repealedInstrument with no current title (the Citizenship
    Act, C-29, s. 2 itself defines the name as its "ancienne
    loi", R.S.C. 1970, c. C-19, repealed 1977); 30 rows moved
    federalActByName to repealedInstrument. (2) A
    territory-ordinance-context guard added before the
    treaty-implementation rule: a title the context presents as
    an ordinance of the Northwest Territories or a law of its
    Legislature is the territorial statute of that name; 5 rows
    carry the rule, 3 changed class (the Tlicho rows in T-11.3,
    otherFederalInstrument to provincialStatute). (3) The tool
    now freezes a judged sample: an early cycle-2 run redrew
    the sample before the freeze existed; no judged row had
    changed class or rule (checked row by row against the full
    row key), the judged draw was restored byte-identical, and
    the freeze makes later runs refresh the judged rows in
    place. Final pool split: unclassified 6,376;
    incorporatedStandard 4,757; otherFederalInstrument 4,322;
    provincialStatute 3,167; repealedInstrument 2,566;
    federalActByName 2,474; internationalOrForeign 1,440;
    gazetteDesign 339; constDesign 200. README and counts.json
    f3 key updated in the same wave (non-f3 keys verified
    identical after parsing). The verifier's verdicts are kept
    with the run records outside the repo.
  - REORDER (Richardson, Dec 8, 2026, after the F3 close-out
    was ordered): the rules pilot (F6) runs next, ahead of F4
    and F5, because it holds the largest uncertainty and gates
    the scale decision; F4 and F5 follow in that order,
    unchanged in scope. The unit list below keeps its original
    numbering; the run order from here is F6, F4, F5.
- F6 outcome (rules pilot, Dec 8, 2026; run second under the
  reorder, ahead of F4 and F5): hand-encoded typed rules for a
  bounded slice of the Criminal Code (32 rules, 14 sections)
  and the Income Tax Act (31 rules, 17 sections), 63 rules and
  29 override edges in all. Core types at CaLaw/Rules.lean;
  the encodings are data in tools/rules_pilot.py, rendered to
  Rules/CriminalCode.lean and Rules/IncomeTaxAct.lean, and
  exported to results/f6-rules.json. Representation: a rule is
  data, not a formula (kind, actor, statement in our words,
  conditions, override edges, verbatim quote). Overrides are
  edges quoting their words; targets outside the slice are
  marked unencoded (16 of 29 edges); the kernel proves every
  edge marked encoded resolves (13 edges). Checks: the tool
  verifies every quote and every override's words as a
  verbatim substring of the provision's XML text, and every
  section against the structural layer (all pass); both slice
  files kernel-check by decide (unique ids, sections exist,
  provisions match sections, quotes present, overrides
  resolve, 12 combination theorems, including ITA-20-1's
  notwithstanding edges to 18(1)(a), (b) and (h)). No sorry,
  no native_decide. Second reading: stratified sample of 20
  rules (results/f6-sample.csv), judged on kind, statement,
  conditions, overrides against the full provisions. First
  reading: 12 of 20 rules right on all fields (kind 18,
  statement 15, conditions 15, overrides 16). Defects: an
  omitted discharge branch (CC-9), a whole second deeming
  missed (ITA-104-2), a missing trigger condition (CC-34-3),
  a saving filed as a condition (CC-9), an over-compressed
  paraphrase (ITA-241-3), two kind errors (CC-46-3 as
  definition, ITA-245-4 as exemption), and the GAAR gate edge
  recorded on the wrong provision (on ITA-245-2 quoting
  s. 245(4)'s words). Fix cycle: all corrected; the gate edge
  now sits on ITA-245-4, which is carried as a definition (of
  the reach of s. 245(2)) under the scope convention. A fresh
  re-reader judged the 8 corrected rules: all 16 wrong fields
  now right, no new defects, sample totals 20 of 20 on every
  field. Recorded strain: the seven-kind typology has no
  application-gate kind and no saving kind; ITA-245-4 is the
  named counterexample for the first, CC-9's saving for the
  second. Pilot report (results/f6-summary.json): rules
  extracted, agreement before and after, cost per Act, and
  the recommendation: DO NOT SCALE to whole Acts by hand; the
  first-pass defect rate makes a full independent second
  reading mandatory, and at that combined cost whole-Act
  coverage is a project of a different size. The full rules
  layer does not start under this program; it waits on
  Richardson's decision on this report. Verdicts of both
  readings are kept with the run records outside the repo.
- Priority fix unit (model corrections, Dec 8, 2026; inserted
  ahead of F4 and F5 on Richardson's order): an external
  reader, Advocatus (Narrative Control), reported four
  modeling errors in the published base build, all confirmed
  against the source XML. (1) References inside Related
  Provisions and Amendments Not in Force blocks were charged
  to the host Act; the blocks reprint other Acts' provisions
  (Employment Insurance Act sch8:226 -> 224 is S.C. 2009,
  c. 2's own reference). Corpus: 9,568 block sections and
  15,256 block references in 1,072 instruments, now recorded
  in results/block-refs.csv and excluded from the host model.
  (2) Combined and ranged labels ("154 and 155", "168 to
  186") were compared as whole strings in the EN/FR
  divergence check; 819 of the 948 English-only rows were
  that one pattern (French mirror 942 rows, 819 of them).
  Labels are now expanded before comparison. (3) Sections
  inside ReadAsText, AmendedText, and QuotedText elements
  (adapted or quoted text) were counted as the host's own;
  his count of 98 false duplicates removed matches our
  recount exactly. Quoted and annexed content is now set
  aside (670 sections, 2,525 references, recorded in
  results/quoted-refs.csv); this reversed an earlier
  coordinator ruling that had kept ReadAsText as host
  content, and the reversal is recorded here on his evidence.
  (4) Defined terms stated in a section's own text, outside
  any Definition element, were missed (Employment Insurance
  Act s. 58, "insured participant"); terms now count wherever
  the element appears in the instrument's own text. His
  count was 2,677 false faults removed; ours is 2,077, the
  rest of his count overlapping finding (1).
  The retroactive model audit (standing standard, item 5)
  then found seven more items, all folded in before this
  commit so the corrected numbers land once. Divergences were
  mostly a tagging artifact: reference-target rows (1,232)
  moved to results/tagging-gaps.csv, and the divergence
  headline is section-level only. Internal-tagged references
  that name another instrument are that instrument's in
  substance: attribution uses the reference's own provision
  as naming context (the enclosing section only when the
  provision points back at it, "section 102 of that Act",
  "section 30 of those Regulations"; historical notes
  excluded), and only when the target exists in the named
  instrument. An independent recount of the same 290
  unresolved references split them 206 host / 84 cross
  against the generator's then 201 / 89, so the host count
  is published as an upper bound and the cross count as a
  floor. Parts inside a schedule restart numbering and are
  now part of section identity (schNpK). Repealed placeholder
  sections ("tombstones": a section whose whole text is a
  repeal note) are counted and stated as their own class, per
  Richardson's ruling; references resolving only to a
  tombstone are their own class too (149). Every reference
  records its ancestor context (text, marginal note, heading,
  footnote) as a column in the fault files. Four subdivision
  element kinds were added (+11,343). Numbered body-level
  Provisions (116 corpus-wide) were investigated: clause
  forms of annexed texts inside statutory instruments, not
  missed host sections; no change. Cleared by the audit, no
  action: future-dated sections, HistoricalNote references,
  formula-term definitions, French label forms, unwrapped
  treaty schedules, sections inside forms, DefinitionEnOnly
  and DefinitionFrOnly wrappers, enabling-Act naming forms,
  transitional provisions. Further rules fixed in the same
  pass: internal references inside tables set aside (2,871,
  results/table-refs.csv); web-address links are not chapter
  references (102, results/url-refs.csv); each language's
  chapter index also registers the other language's chapter
  forms; a leading "*" consolidation marker (1,896 labels)
  and one trailing period are stripped at parse; 31 external
  link strings carry extra digits appended in the source
  itself and are published as "the link as written names no
  chapter in the index", never as "the instrument does not
  exist".
  Final corrected numbers, recounted independently by the
  verifier: instruments 11,748; sections 269,084, of which
  38,739 are repealed placeholders (live sections 230,345);
  subdivisions 972,401; references checked 186,888 (host
  internal 49,037, cross-instrument 189 all resolving,
  external 125,328, definition 12,334; counts.json's
  internalRefs is the host figure, net of the 189
  re-attributed); internal faults 101; external faults
  28,180 (no link 23,964, gazette 3,653, const 532, not in
  index 31); proved dangling 132 (101 + 31); definition
  faults 5,631 local scope, 4,315 at Act-family scope;
  duplicates 6; divergences 13; tagging gaps 1,232.
  Verification under the standing standard below: a golden
  corpus (hand-written expectations from the raw XML by an
  agent who is not the generator; tools/check_golden.py)
  passes on the final model, after five amendments the golden
  author measured independently (EI Act quoted set-asides,
  the s. 58 case, tombstone counts, and the Safe Food for
  Canadians cross class in C.R.C. c. 870 in both languages).
  Verifier history: cycle 1 FAIL (URL class, cross-language
  class, divergence artifacts, one wrong brief figure),
  fixed; cycle 2 PASS; cycle 3 FAIL on one narrow item
  (trailing periods on combined-label first parts), fixed;
  final round 1 FAIL on the cross-instrument matcher (French
  titles and chapter forms, "Criminal Code", year-suffixed
  titles missed), fixed with an exact-title matcher; round 2
  FAIL (six non-resolving attributions, one sibling-paragraph
  naming missed), fixed with resolve-only attribution and
  the section fallback; round 3 FAIL (two French references
  in the Marine Personnel Regulations, s. 332, sent to the
  Canada Labour Code by a naming that belonged to other
  references in the same section), fixed with the
  back-reference guard on the fallback; round 4 re-verified
  the changed rows and the recount. The shard build scripts
  were also fixed in this commit (reported from public
  feedback): failures now accumulate and exit nonzero instead
  of exiting 0, xargs passes filenames as positional
  arguments, and temp files live in a private mktemp dir; a
  proof run against one good and one deliberately broken
  shard printed both lines and exited 1, as designed.
  Downstream units recomputed on the corrected model: F1
  (366,678 citations; faults 11,793; the judged precision
  sample stands, 240 judged, 0 missing, 6 with changed
  status); F2 (local 5,631, family 4,315, drop 1,316); F4's
  tracer on the final fault lists (5,763 rows; tier A
  verified 809, 14.0 percent; attributed or better 91.3
  percent; its close-out record follows in its own unit).
  F3's classified pool was the pre-correction pool (25,641
  rows); the corrected pool is 23,995 and the classifier has
  not been re-run on it, stated in the README. Public record:
  CORRECTIONS.md at the repo root credits Advocatus
  (Narrative Control) by name as finder of all four errors,
  with old and new numbers side by side and his reported
  counts noted; the README carries a Corrections section
  linking to it. Follow-up item, recorded on Richardson's
  order (Dec 9, 2026): this commit lands on the golden corpus
  pass, the verifier's recount, and the smoke evidence in
  hand, without waiting for the full shard rerun. At commit
  time 43 of the 125 changed shards had been kernel-checked
  on the corrected files, all PASS (results/build-log.txt
  states its own partial state). The full rerun continues as
  a detached local run; when it completes, build-log.txt is
  updated in a follow-up commit. Gen/en-acts-17.lean is the
  one shard that has repeatedly been killed or timed out
  under shared CPU without ever printing an error; it
  checked clean standalone on the previous regeneration and
  is last in the rerun queue with a longer timeout.
- F4 Fault tracing: each proved dangling fault traced to the
  amending law that introduced it, where the data supports it
  (fragment amendment dates, HistoricalNote and OriginatingRef,
  annual statutes 2001 to 2025, point-in-time consolidations from
  2003). The traced percentage stated honestly, one results row
  per fault.
  - F4 outcome (closed Dec 9, 2026): tracer
    tools/trace_faults.py, run on the final corrected fault
    lists (5,763 rows: 101 internal, 31 external, 5,631
    definition faults). Tier A verified (the cited amending
    provision in the annual-statute XML names the citing
    section and the Act): 809 rows, 14.0 percent. Tier B
    attributed: 4,451. Tier C untraced: 503. Attributed or
    better: 91.3 percent. By class: internal A 5 / B 47 /
    C 49 (51.5 percent attributed or better; the internal
    residue is the hard core, half of it cannot be traced
    past the citing section's own history); external A 0 /
    B 27 / C 4; definition faults A 804 / B 4,377 / C 450.
    Outputs results/f4-traced.csv and results/f4-summary.json
    landed in the correction commit (9f59543); this record
    is the unit's formal close-out. F4 is closed.
- F5 Bill linting: one real current government bill, amendment
  instructions hand-encoded, applied in Lean to the affected
  sections, all checks run, the lint result published in the repo
  and the bill named in the README.
  - F5 outcome (Dec 9, 2026): Bill C-43 (45-1), Budget 2026
    Implementation Act, No. 1, first reading Nov 26, 2026;
    Part 1, clauses 2 to 72 amending the Income Tax Act
    (clauses 73 to 86, Regulations, and clause 87,
    coordinating amendments, outside the encoded scope).
    Tool tools/lint_bill.py; 71 clauses, 276 operations, 0
    unparsed formulas. L1 target problems 0. L2: 128 inserted
    references, 0 unresolved. L3: only whole-section repeal
    is s. 122.72 (cl. 49(3)); 15 plain-text citations point
    at it; clause 49 is a staged wind-down, so the 15 are
    published as a flag, not defects. L4: 43 inserted
    definition references, 10 unresolved, all classified
    (4 Income Tax Regulations s. 1104 terms, 2 US Internal
    Revenue Code s. 951A terms, 4 Retail Payment Activities
    Act terms). L5: no tagged internal references in Part 1.
    L6 (before/after fault counts) declared not computed:
    the after side needs a full plain-text rescan of the
    amended Act. Bills/C43.lean kernel-checks clean (exit 0).
    Verification: round 1 FAIL on three items, all fixed and
    re-verified in round 2. (1) Seven plural deeming-rule
    operations ("Subsections ... are deemed to have come
    into force") were dropped by a singular-only detector;
    the count is 276, not the first run's 269. (2) "RPAA
    trust" was flagged undefined because the bill defines it
    in a subsection's own text (new s. 104(33)); the tool now
    counts DefinedTermEn anywhere in inserted text, the same
    rule as the corpus fix. (3) The repeal-impact theorem's
    first encoding (one decide over 15,367 citations)
    exhausted kernel memory three times in both string and
    position encodings; it is now proved chunk by chunk and
    combined by simp, and the file checks in about 47
    seconds. Also recorded from round 1: the "addin"
    operation kind in the tool is dead code (the amend
    pattern fires first), noted, no behaviour change.
- F6 Rules layer pilot, Criminal Code and Income Tax Act only:
  typed rules (duty, prohibition, permission, power, definition,
  penalty, exemption), each quoting its source words, an
  independent second-reading check on a stated sample with a
  measured agreement rate. The pilot report (rules extracted,
  sample accuracy, cost per Act, scale or do-not-scale
  recommendation) is the finish line. The full rules layer does
  not start under this program.
- Stage 1 rules layer (Dec 9, 2026; authorised by Richardson
  under the roadmap decision below, on the scoping proposal
  prepared after F4 and F5): the Canada Workers Benefit regime
  encoded by the machine-draft route, as the measurement the
  proposal required before any full-Act decision. The regime
  is ss. 122.7, 122.71 and 122.72 of the Income Tax Act,
  closed over the definitions they use: 13 definition rules,
  including s. 122.6 (cohabiting spouse or common-law
  partner), s. 118.6(1) (designated educational institution),
  and s. 252(1) and (2)(a) (child, parent). 41 rules over 33
  provisions, 36 override edges (7 marked encoded and proved
  to resolve), 88 definition links, 8 rules carrying typed
  formulas. Slice: CaLaw/Rules/CanadaWorkersBenefit.lean,
  data and checker at tools/rules_cwb.py, rules exported to
  results/stage1-cwb-rules.json, full report at
  results/stage1-cwb-summary.json. Repealed subsections
  122.7(4) and (6) to (9) carry no rules.
  Machinery extension (recorded here as the proposal
  required): CaLaw/Rules.lean gains the applicationGate and
  saving kinds the F6 report named as missing, a typed
  formula expression over exact amounts (a numerator and
  denominator pair, cross-multiplication equality: Lean core
  provides no arithmetic instances for its own rational
  type, and the statute states no rounding rule, so none is
  invented), an amounts field carrying a rule's quantity
  constants as exact values (dates and deadlines are not
  quantities and live in conditions), and a defLinks field
  for the definition graph. All three fields default to
  empty, and both F6 slice files check unchanged against the
  extended core.
  Assumptions register (standing standard, item 1): the
  regime boundary as above; amounts exact, never rounded;
  a field is present to judge for every rule, so for a rule
  with no computation the correct formula is none and a
  drafted formula there is an error; the kill rule is
  operationalised as a field count (correcting a wrong field
  costs roughly what drafting it cost, so more than half of
  all judged fields wrong would mean the second reading is
  a re-encoding); s. 118.3(1) is a condition target, not
  encoded; amounts under a s. 122.71 agreement are not in
  the Act and are a named gap; English only, as in F6.
  Measurement (the unit's primary output): the second
  reading judged all 8 fields of all 41 rules, 328 fields:
  5 wrong and 12 missing, a 5.2 percent field error rate.
  By field: formula 5 wrong (one pattern: the five benefit
  formulas drafted as bare subtractions with no floor at
  zero, where the statute deems paid "the amount, if any");
  defLinks 10 missing (six of them the s. 122.72(4)
  months-specified link repeated across s. 122.72);
  overrides 2 missing (s. 122.71's replacement of the
  s. 122.7(2) and (3) amounts; s. 122.72(5)'s displacement
  of s. 122.72(1)); kind, actor, statement, conditions and
  amounts clean. The F6 human first pass, on its sample
  over four fields, was wrong on 20 to 25 percent of
  fields; the two measurements differ in fields judged and
  regime difficulty and stand side by side, not merged.
  Fix cycle: all 17 fields corrected; a fresh re-reader
  judged the 15 affected rules on all 8 fields (120
  fields) and found 2 wrong, both defLinks (an unused link
  on s. 122.7(3)(c); a missing link on s. 122.72(3)(b));
  both corrected and verified against the provision text
  by the coordinator. Final state: every judged field of
  every rule ok. Kill-rule verdict: PASS. The second
  reading was a checking job, not a re-encoding job; no
  rule needed re-encoding. Second-reading cost: one agent
  session drafted 41 rules over 33 provisions, one session
  read all 328 fields, one session re-read the corrected
  rules; corrections were 19 single-field fixes. Against
  the pilot's hand rate (31 provisions per session for the
  first pass, with a full second reading mandatory on top),
  correcting the machine draft cost a small fraction of
  encoding it.
  Golden cases: 9 fact patterns computed independently
  from the statute by an agent that did not write the
  rules (single, phase-in, a couple with and without the
  secondary earner exemption, a single parent, the
  disability supplement at three income levels, advance
  payments including the small-payment consolidation, and
  a Quebec resident), checked against the encoded rules'
  own formulas by evaluation in Lean: all reproduce
  exactly (18 theorems, by decide).
  Combination findings (evidence only, no loophole
  claimed): the base and supplement phase-outs abut and
  never stack, by the statute's own arithmetic (22,944 +
  1,395/0.15 = 32,244; 26,177 + 2,403/0.15 = 42,197), so
  the largest marginal clawback on the combined benefit
  over the evaluation grid is 15 percent in every
  configuration; a band exists (single: adjusted net
  income 32,244 to 37,044) where the base benefit is gone
  and the supplement still pays; the secondary earner
  exemption changes the benefit at 6,300 of 48,841 couples
  grid points, always upward or not at all; and ss. 122.7
  to 122.72 nowhere net the s. 122.72 advance payments
  against the s. 122.7 entitlement, so both stand in full
  on the same year's account (kernel-proved on the golden
  facts: 1,057.50 advanced plus 306.60 of current
  entitlement is 1,364.10 deemed paid, no offset in the
  encoded rules), any wash-out happening through
  assessment outside the regime.
  Gaps (marked, never treated as satisfied): s. 118.3(1)
  entitlement as an input fact; amounts under a s. 122.71
  provincial agreement; the income-computation provisions
  named inside the adjusted net income and working income
  definitions; the status and filing provisions the
  definitions cite (ss. 149(1)(a) and (b), 70(2), 104(23),
  128(2)(e), 150(4), and the s. 248(1) Act-wide terms);
  the Children's Special Allowances Act and the
  student-loan statutes named in s. 118.6(1); the French
  text. Verification: tools/rules_cwb.py passes all its
  checks; lake build CaLaw passes with the slice imported;
  the golden corpus passes in full and committed-only
  modes; tools/check_counts.py passes; no sorry, no
  native_decide. Draft, verdicts and re-verdicts are kept
  with the run records outside the repo.
  Completion (Dec 10, 2026): the cross-family judge
  (google/gemini-4-neon, Layer 4) found 2 real defects in
  the slice, both missing definition links, and both are
  now fixed. CWB-D-ESPOUSE links CWB-D-EIND; CWB-D-DEI-1186
  links the s. 118.6(1) definition of qualifying student,
  which was itself unencoded and is now encoded as
  CWB-D-QSTUD-1186, closing the closure gap the judge
  named. The slice now stands at 42 rules, 14 definition
  rules and 91 definition links; the counts above describe
  the stage as it landed on Dec 9. The new rule names two
  smaller gaps of its own (the s. 118.6(1) definitions of
  qualifying educational program and specified educational
  program, recorded in results/stage1-cwb-summary.json).
  A fresh second reading of the three changed rules (24
  fields) found every field ok, after one correction made
  during that reading (the subparagraph (a)(ii) carve-out
  in the new rule). All checks re-run green: the Layer 0
  checker, the accounting layer (the same two recorded
  false positives as before the fix, no new flags),
  comparator accounting, the boundary suite, the golden
  corpus and the counts check, and lake build CaLaw. The
  registry entry for ita-cwb is flipped to done; the
  judge's own record, including the completion rerun of
  the 10 rules its first run could not judge, is in
  verifications/ita-cwb/. One correction to the stage 1
  record above: it says 7 override edges are marked
  encoded; the data and the 5 kernel-proved edge theorems
  say 5 (the other 31 are marked unencoded). The count in
  results/stage1-cwb-summary.json is corrected to 5 in
  this run; the stage text above is left as written.

## Roadmap decision (approved Dec 8, 2026, 21:19 EST)

Sequence: (1) the correction commit lands (with the Audit A
items and the build-script fixes), (2) F4 and F5 finish, each
with its own commit and push, (3) then a scoped proposal is
prepared, for Richardson's decision, for a machine-draft rules
pilot: one Income Tax Act regime, its full provision set and
everything those provisions point to, machine-drafted first
pass with a human second reading, the drafter's field-level
error rate as the primary output. Any rule combination the
pilot surfaces (a possible loophole) is a by-product reported
as evidence, never a headline claim. The pilot does not start
and no regime is encoded until Richardson approves the
proposal; the proposal itself is prepared only after F4 and
F5 are pushed. A loophole hunt as a standalone unit is not
planned and not authorized.

## Backlog (unscoped, unauthorized)

- Coordinate validation (from public feedback, Dec 8, 2026):
  wildlife, habitat, fisheries, and sanctuary regulations
  carry latitudes and longitudes in the text; the current scan
  never validates them. A future unit would extract coordinate
  pairs from provision text, check they parse, fall inside
  Canada's bounds, and sit where the provision describes
  (land or water, named area), and publish mismatches as their
  own fault class. Design later; not built in this run.

## Standing verification standard (v2, Dec 8, 2026)

Adopted on Richardson's order after the Advocatus findings.
The base build's verification recounted from the generator's
own model, so it proved the counts match the model, not that
the model matches the law. Both reported errors were modeling
assumptions, not counting errors. Every unit from the fix
unit onward is verified under this standard, and the
provincial program adopts the same text.

1. Assumptions register. The generator declares its modeling
   assumptions in writing with the unit (what a reference
   belongs to, how labels are compared, what each block type
   means, what is excluded and why). The register for the
   corpus generator lives in the docstring of
   tools/generate.py.
2. Assumption attack. The verifier attacks each declared
   assumption with targeted samples read from the raw source,
   never from generator outputs, and reports per assumption:
   tested or not, how, and what it found. Untested assumptions
   are listed as open risks in the unit record.
3. Stratified sampling. Samples cover every block type (body,
   schedules, front matter, related provisions, amendments
   not in force, tables), every fault class, and both
   languages. Flat random samples do not satisfy this.
4. Cluster pass before publishing. Fault and divergence rows
   are ranked by instrument, block, and label pattern. Any
   cluster that is a large share of its class gets a direct
   read of the underlying source before the number may be
   published.
5. Golden corpus. A small set of instruments whose expected
   structure, references, and fault outcomes are hand-written
   from the raw source by an agent who is not the generator
   (Employment Insurance Act is a mandatory member). The
   generator must reproduce the expectations exactly, checked
   by tools/check_golden.py on every generator change. A
   mismatch blocks the unit.
6. Model audit. A role separate from the verifier. The
   auditor starts from the raw source, reads the generator's
   rules, and hunts classes of legal material the rules
   misread, sampling by anomaly (biggest clusters, strangest
   labels, blocks with the most faults). Its findings are
   first-class, equal in weight to count errors.
7. Hard gate. A unit may not pass while any declared
   assumption is untested, any golden case fails, or any
   model-audit finding is open. Untested assumptions and open
   findings are written into the unit record and into the
   README limits where they affect published numbers.
8. Retroactive audit. The model audit runs once over the
   base build's own assumptions (block types corpus-wide,
   label forms in both languages, definition scoping,
   schedule numbering restarts, front-matter handling), not
   only over reported errors. Any new modeling error it finds
   gets the same treatment: fix, recount, corrections note.

## Gaps

- Fixed: all of the fix cycles above.
- Queued: full rules layer (the F6 pilot is done and recommends
  against scaling by hand; the layer itself waits on
  Richardson's decision on the pilot report); meaning-level
  EN/FR comparison; fault tracing to amending laws (F4, next);
  bill linting (F5); French constitutional text. Each is named
  in the README Limits.
- Accepted: repo topics unset (token permission); the definition
  check's local-scope design (documented, not a defect).
