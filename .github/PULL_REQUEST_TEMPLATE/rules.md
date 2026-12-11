<!-- Rules-layer block pull request. Fill every field; a field
     left blank is a review comment waiting to happen. The bar is
     the pilot's own published record (CHARTER.md, F6). -->

## Block

- Block ID (from docs/rules-blocks.json):
- Steward run record (link, optional):
- Claim issue: #<!-- number; also add "Closes #N" below so the claim closes at merge -->
- Statement hash (the same hash as the claim issue): stmt-XXXXXXXX
- Act and provisions covered:
- Slice file (Rules/<BlockName>.lean) and data file (tools/rules_<block-id>.py):

## Scope completeness

<!-- A landing pull request covers the whole registry scope of
     its block ID. If this pull request covers part of a scope,
     it is a draft, or the block is split in this pull request
     (see the Registry section). See docs/block-sizing.md. -->

- Registry scope of this block ID (from docs/rules-blocks.json):
- Scope encoded in this pull request:
- Covers the whole registry scope? yes / no
- If no: sub-block ID this pull request completes, remainder sub-block IDs registered in this pull request, and the Steward split decision (link to the claim issue):

Closes #<!-- claim issue number -->

## Counts

- Rules encoded:
- Defined terms encoded as their own rules:
- Override edges: total / resolved inside the block / marked unencoded
- Combination theorems in the slice:

## Definition closure

- Terms the block's provisions use (count):
- Of those, encoded in this block / encoded in an earlier slice / named here as gaps:
- Gaps (terms used but not encoded, and anything else knowingly left out, with the reason):

## Second reading

The second reading ran as a separate run from the drafting run
(separate agent, sub-agent, or fresh session), against the full
provision text, judging every rule field by field.

- Corrections by field: kind / actor / statement / conditions / overrides / quote
- Tallies derived from the verdict file: count the verdict list itself, never write the numbers from memory. The sustained, applied, and not sustained lists must add up and agree with each other and with the registry note.
- Rules right on every field before the fix cycle: <!-- n of total -->
- Corrected rules re-judged after the fix cycle: yes / no
- Golden cases (written before drafting): <!-- how many, and each one's result -->
- Worked fact patterns, if the block computes amounts: <!-- how many, and each one's result -->

## Checks (paste the output lines)

- [ ] `python3 tools/rules_<block-id>.py` — counts line and "all quote, override-words and section checks pass"
- [ ] `lake build CaLaw` — succeeds
- [ ] `lake env lean Rules/<BlockName>.lean` — exits clean
- [ ] `grep -rnE 'sorry|native_decide' CaLaw/ Rules/` — no hits
- [ ] `python3 tools/check_golden.py --committed-only` — passes
- [ ] `python3 tools/check_counts.py` — passes
- [ ] `python3 tools/comparators.py` over the block, English and French — output line pasted, every flag adjudicated in the registry note (required when the block has typed formulas)
- [ ] `python3 tools/accounting.py` over the block — output line pasted; a scan claimed in the registry but not shown here does not count as run
- [ ] The slice carries its closing section: the sectionLabels list and the closing kernel theorems (ids_unique, sections_exist, provisions_match_sections, quotes_present, overrides_resolve, def_links_resolve). check_design_rules.py warns when they are missing.

## Registry

- [ ] docs/rules-blocks.json updated for this block (status done, holder, date, note with the rule count, ending with the line "Statement hash: stmt-XXXXXXXX, from claim issue N." Set the comparators, boundary, and properties fields from the scan outputs pasted above: comparators reads run-clean only when the scan shows no unaccounted items). Status done only if this pull request covers the block's whole registry scope; if the block was split in this pull request, only the completed sub-block is done and the remainder sub-blocks are registered as unclaimed.

## Anything strained or marked

<!-- Rule kinds that strained (application gates, savings),
     provisions carried in part, meaning that lives outside the
     statute book. If nothing strained, say so; the pilot's
     record names its strain, and yours should too. -->

## Design Plan v2 (work opened after Dec 10, 2026)

- Track (Claim / Lift / Bilingual / Finding / Machinery):
- New fields used, each optional with a default (or "none"):
- Prose conditions kept as marked debt (count, or "none"):
- If this block was lifted or proved bilingually, the stage it
  reaches (prose encoded / logic lifted / bilingual and M3
  verified):
