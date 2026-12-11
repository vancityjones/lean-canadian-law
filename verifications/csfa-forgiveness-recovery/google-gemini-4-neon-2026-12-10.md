# csfa-forgiveness-recovery, Google Gemini (google/gemini-4-neon), 2026-12-10

- **Block:** csfa-forgiveness-recovery (Forgiveness, death and disability, and recovery — Canada Student Financial Assistance Act, S-22.7), 41 rules from `results/csfa-forgiveness-recovery-rules.json`
- **Statement hash:** stmt-08596f14
- **Run:** lawyer agent per `docs/lawyer-agent.md`, two blind sittings of 27 definition rules (Sitting A) and 14 operative rules (Sitting B), run in parallel (contributed run, muzammilrahimi). Each sitting saw only its packets, the English and French provision texts, and the three docs (`lawyer-agent.md`, `rule-shape.md`, `error-patterns.md`). Neither sitting saw the other's verdicts or any earlier verification record.
- **Model family and version:** Google Gemini, `google/gemini-4-neon`
- **Same family as the drafter?** No. The registry records the drafter and stage 1 second reader as Anthropic Claude (`claude-opus-5-5`, holder: `hanryuken`). This run is by Google Gemini and is filed as Layer 4 (`cross-family-judge`).
- **Source version:** Canada Student Financial Assistance Act (S-22.7), Justice Canada XML snapshot `855cdfc` (Laws Site Update 2026-11-16), `lims:current-date` 2026-03-31, `lims:pit-date` 2026-03-26, English and French.

## Scope

41 rules × 8 fields = 328 field verdicts (`kind`, `actor`, `statement`, `conditions`, `amounts`, `formula`, `overrides`, `defLinks`). Every rule was judged across all 8 fields with a full bilingual pass (English and French). Every `wrong` verdict carries a verbatim anchor verified mechanically against the rule's own section text in `src-data/laws-lois-xml` (0 anchor failures; 0 operative-phrase failures).

## Mechanical layers

- `python3 tools/rules_csfa-forgiveness-recovery.py`: `S-22.7 csfa-forgiveness-recovery: 41 rules (27 definitions), 1 override edges (0 resolved inside the block, 1 marked unencoded), 1 combination theorems` and `all quote, override-words and section checks pass`. Zero regeneration drift against committed files.
- `lake env lean CaLaw/Rules/CsfaForgivenessRecovery.lean`: exits clean.
- No `sorry` or `native_decide` in `CaLaw/` or `Rules/`.
- `python3 tools/check_golden.py --committed-only` and `python3 tools/check_counts.py`: pass.
- `python3 tools/accounting.py --rules results/csfa-forgiveness-recovery-rules.json --xml src-data/laws-lois-xml/eng/acts/S-22.7.xml`: 2 unaccounted items, both D1 flags on `CSFA-10-1A` (`CSFA-2-LENDER` and `CSFA-2-MINISTER`). Both are split-subsection false positives: `"lender"` and `"Minister"` appear only in the second clause of s. 10(1), encoded as `CSFA-10-1B` (which links both). Adding them to `CSFA-10-1A` would introduce surplus links (error pattern 19).
- Comparator accounting and boundary suites do not apply: no rule in this block carries a typed formula.

## Findings

Rules right on every field: **36 of 41** (all 27 definition rules in Sitting A, plus 9 of 14 operative rules in Sitting B: `CSFA-9.2-1`, `CSFA-9.2-3`, `CSFA-10-1A`, `CSFA-10-1B`, `CSFA-10.1-1`, `CSFA-11.1`, `CSFA-16.01`, `CSFA-16.02`, and `CSFA-16.03`).

Field verdicts: **323 ok, 5 wrong, 0 missing, 0 contestable** (5 defects across 5 operative rules; raw field defect rate 1.52%).

| Field | ok | wrong | missing | contestable |
|---|---|---|---|---|
| kind | 41 | | | |
| actor | 40 | 1 | | |
| statement | 41 | | | |
| conditions | 41 | | | |
| amounts | 41 | | | |
| formula | 41 | | | |
| overrides | 38 | 3 | | |
| defLinks | 40 | 1 | | |

Defects found (all 5 are in Sitting B, operative rules; no rules were edited by this run):

- **CSFA-9.2-2 (`overrides`, wrong):** Encoded as `kind: "applicationGate"` with a statement saying *"Carried as an application gate on subsection 9.2(1)"*, yet `overrides` is empty (`[]`), leaving `CSFA-9.2-2` disconnected from `CSFA-9.2-1` in the override graph. Under `docs/rule-shape.md`, an application gate must carry a `subjectTo` override edge targeting `"9.2(1)"` (or be reclassified as `definition` if no gating edge is intended).
- **CSFA-10-2 (`overrides`, wrong):** Subsection 10(2) displaces subsection 10(1)'s termination-at-death rule for borrowers who died before subsection 10(2) came into force, and the authoritative French text explicitly marks this qualification with *"Toutefois,"* (*"Toutefois, si le décès de l’emprunteur survient avant la date d’entrée en vigueur du présent paragraphe, les obligations de l’emprunteur s’éteignent à cette date."*). Leaving `overrides` empty omits the exception edge to `"10(1)"` (error pattern 18).
- **CSFA-10.1-2 (`overrides`, wrong):** Subsection 10.1(2) likewise displaces subsection 10.1(1)'s termination-at-death rule for pre-commencement deaths, explicitly marked *"Toutefois,"* in French (*"Toutefois, si le décès survient avant la date d’entrée en vigueur du paragraphe (1), les obligations de l’emprunteur s’éteignent à cette date."*). Leaving `overrides` empty omits the exception edge to `"10.1(1)"` (error pattern 18).
- **CSFA-11-A (`actor`, wrong):** Unlike ss. 10(1), 10.1(1), and 11.1 (which extinguish *"All obligations of a borrower"*), section 11 expressly terminates *"All rights of the lender against a borrower in respect of a student loan prescribed by regulations made under paragraph 15(1)(j)"*. Naming only the borrower as `actor` omits the lender whose rights are extinguished and obscures the statutory distinction the rule's own statement highlights.
- **CSFA-11-B (`defLinks`, wrong):** Links the other antecedent defined terms incorporated through *"in that event"* (`CSFA-2-BORROWER`, `CSFA-2-STUDENT-LOAN`, `CSFA-2-PRESCRIBED`) alongside `CSFA-2-MINISTER` and `CSFA-2-LENDER`, but omits `CSFA-2-SEVERE-PERMANENT-DISABILITY` even though `"severe permanent disability"` is an encoded s. 2(2) defined term and the core triggering condition of *"in that event"* (error pattern 17).

## Escalations (0)

None. Every bilingual wording difference resolved cleanly under the shared-meaning rule (*R. v. Daoust*) or depends on an out-of-packet coming-into-force fact recorded as a gap call.

## Gap calls

80 gap calls across the 41 rules (full list in the companion JSON). The main structural boundaries outside this block:

- **Regulations under s. 2(2), s. 9.2(1)–(2), and s. 15(1)(j):** the substantive definitions of all 22 s. 2(2) terms (including `"borrower"`, `"student loan"`, `"severe permanent disability"`, `"underserved rural or remote community"`, and the 13 listed occupations), prescribed forgiveness conditions, amounts/caps, effective day, and prescribed loan classes.
- **Unencoded sections of S-22.7:** s. 2(3) (prescribed terms), s. 3(1) (designation of educational institutions), s. 5 and subpara. 5(a)(iii) (lender agreements and amounts payable on death/disability), s. 6.1 (direct student loan agreements), s. 15(1)(j) (regulation-making power), and the coming-into-force provisions of S.C. 2005, c. 30, s. 110 and S.C. 2009, c. 2, s. 361.
- **External statutes and law:** *Bank Act* (`"financial institution"`), *Canada Student Loans Act* (`"specified educational institution"`), *Financial Administration Act* (s. 2(1) `"Minister"`), and provincial age-of-majority statutes (`"full age"` / *"mineur"*, *"majeur"* in s. 16.01).

## Bilingual pass

Run on all 41 rules. English and French agree in substance across the block, with four noteworthy drafting differences documented per rule in the JSON:

- **s. 10(2) and s. 10.1(2):** French explicitly opens both transitional rules with *"Toutefois,"* (*"However"*), directly confirming the exception edges flagged on `CSFA-10-2` and `CSFA-10.1-2`.
- **s. 10.1(2):** English refers twice to `"this section"` (s. 10.1) while French refers to `"du paragraphe (1)"` (s. 10.1(1)). Recorded as a gap call on the coming-into-force dates of S.C. 2005, c. 30, s. 110 (operationally moot if ss. 10.1(1) and (2) commenced together).
- **s. 9.2(3) and s. 16.01:** English is narrower than French (*"made by the lender"* vs *"un prêt d’études"* in s. 9.2(3); *"A student loan"* / *"from the borrower"* vs *"un prêt"* without repeating the debtor in s. 16.01). Under *R. v. Daoust*, the shared meaning is the narrower English text, which both rules encode accurately.
- **s. 2(1) `"qualifying student"` (para. (c)):** French uses *"les cours d’un tel établissement"* idiomatically rather than invoking the s. 2(2) defined term `"course"`.

## Against prior runs

No prior verification run is recorded for `csfa-forgiveness-recovery`. The block's registry notes record a stage 1 same-family second reading by Anthropic Claude (`claude-opus-5-5`) that caught 10 defects before the block landed. This cross-family run catches 5 additional structural defects (3 missing override edges, 1 wrong actor on s. 11, and 1 dropped definition link on s. 11) that survived the same-family pass.

## Not checked

- Case law
- Guidance divergence
- Provisions outside the closure
- Versions after the pinned date

## Bottom line

The `csfa-forgiveness-recovery` encoding is clean and faithful across all 27 definition rules (27/27 ok on every field) and 9 of 14 operative rules, with accurate handling of statutory gaps, delegated s. 2(2) definitions, and narrower shared bilingual meanings. Five concrete, cleanly fixable defects remain on operative rules: three missing override edges (`CSFA-9.2-2` application gate edge to `9.2(1)`, and `CSFA-10-2`/`CSFA-10.1-2` transitional exception edges to `10(1)` and `10.1(1)`), the actor on `CSFA-11-A` (s. 11 terminates the lender's rights, not the borrower's obligations), and the dropped `CSFA-2-SEVERE-PERMANENT-DISABILITY` definition link on `CSFA-11-B`. No rules were changed by this run; fixes belong in a separate PR.
