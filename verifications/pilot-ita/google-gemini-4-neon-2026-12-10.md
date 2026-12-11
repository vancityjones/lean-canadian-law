# Verification Run — `pilot-ita` (Google Gemini 4 Neon, 2026-12-10)

- **Block:** `pilot-ita` (Rules pilot slice, Income Tax Act, I-3.3)
- **Statement hash:** `stmt-32704352`
- **Layer:** `second-reading` (blind independent run; filed as `second-reading` because the pilot's writer model family is not recorded in `docs/rules-blocks.json`; qualifies as `cross-family-judge` if the pilot was not drafted by Google Gemini)
- **Model:** `google/gemini-4-neon` (two blind sittings: rules 1–16 and rules 17–31; contributed run by `djennings016`)
- **Date:** 2026-12-10
- **Source version:** Income Tax Act (I-3.3), `lims:pit-date` 2026-06-18, `src-data/laws-lois-xml` snapshot `855cdfc`, English and French
- **Raw verdicts:** `verifications/pilot-ita/google-gemini-4-neon-2026-12-10.json`
- **No rules were modified by this run.**

## Aggregate Counts

- **Rules judged:** 31 of 31 (7 right on all 8 fields)
- **Fields judged:** 248 (`ok`: 210, `wrong`: 6, `missing`: 32, `contestable`: 0)
- **Anchor verification:** 0 failures (all non-`ok` anchors mechanically verified as verbatim substrings of the official XML packet)
- **Bilingual pass (R. v. Daoust):** 29 agree, 2 diverge-shared-meaning (`ITA-153-1`, `ITA-245-4`), 0 diverge-escalate (all 31 of 31 rules checked bilingually)

| Field | `ok` | `wrong` | `missing` | `contestable` |
| --- | ---: | ---: | ---: | ---: |
| `kind` | 31 | 0 | 0 | 0 |
| `actor` | 31 | 0 | 0 | 0 |
| `statement` | 27 | 3 | 1 | 0 |
| `conditions` | 27 | 2 | 2 | 0 |
| `amounts` | 27 | 0 | 4 | 0 |
| `formula` | 27 | 0 | 4 | 0 |
| `overrides` | 29 | 1 | 1 | 0 |
| `defLinks` | 11 | 0 | 20 | 0 |

## Substantive Non-`ok` Findings (Excluding Stage-1 Pilot Debt on `amounts`/`formula`/`defLinks`)

- **`ITA-4-1` (`s. 4(1)`) — `statement` (`wrong`):** The statement's summary of paragraph (b) says 'where a business or an office is carried on partly in one place and partly in another', omitting 'or employment' ('the duties of the office or employment performed by a taxpayer'), and drops 'reasonably regarded' from the partial-deduction limb. Anchor: `"the business carried on by a taxpayer or the duties of the office or employment performed by a taxpayer"`
- **`ITA-4-1` (`s. 4(1)`) — `conditions` (`missing`):** The conditions list covers paragraph (a)'s assumptions but omits paragraph (b)'s triggering condition that the business or duties of the office or employment were carried on or performed partly in one place and partly in another place (and drops 'reasonably regarded' on the second deduction limb). Anchor: `"partly in one place and partly in another place"`
- **`ITA-18-1A` (`s. 18(1)(a)`) — `statement` (`wrong`):** Omits the operative phrase 'by the taxpayer' ('made or incurred by the taxpayer' / 'engagées ou effectuées par le contribuable'), which restricts the carve-out to outlays or expenses incurred by the taxpayer rather than by another person. Anchor: `"made or incurred by the taxpayer for the purpose of gaining or producing income from the business or property"`
- **`ITA-18-1A` (`s. 18(1)(a)`) — `conditions` (`wrong`):** Omits 'by the taxpayer' and overstates the legal effect by saying the outlay or expense 'remains deductible', whereas s. 18(1)(a) only takes it outside the s. 18(1)(a) prohibition (other prohibitions such as s. 18(1)(b) or (h) may still bar deduction). Anchor: `"except to the extent that it was made or incurred by the taxpayer for the purpose of gaining or producing income from the business or property"`
- **`ITA-104-2` (`s. 104(2)`) — `conditions` (`wrong`):** Encodes the saving clause ('without affecting the liability of the trustee or legal representative for that person’s own income tax') as a condition ('the trustee's or legal representative's own tax liability is not affected'); per docs/rule-shape.md and error-patterns.md Pattern 14, carrying a saving as a condition is an error. Anchor: `"without affecting the liability of the trustee or legal representative for that person’s own income tax"`
- **`ITA-104-2` (`s. 104(2)`) — `overrides` (`missing`):** Both deeming edges are present and accurate, but the saving clause preserving the trustee's or legal representative's own tax liability is missing an exception override edge with a saving note per docs/rule-shape.md. Anchor: `"without affecting the liability of the trustee or legal representative for that person’s own income tax"`
- **`ITA-117-2` (`s. 117(2)`) — `statement` (`missing`):** Omits the upper three bracket thresholds ($114,750, $177,882, and $253,414)—referring only to 'the stated thresholds' without stating them or marking them as a gap—and omits the subsection's definition of 'amount taxable' as the individual's taxable income or taxable income earned in Canada. Anchor: `"is greater than $57,375, but is equal to or less than $114,750"`
- **`ITA-241-1` (`s. 241(1)`) — `conditions` (`missing`):** Conditions record 'knowingly' but omit the express internal carve-out in paragraph (c) permitting use in the course of administration or enforcement of the ITA, CPP, or EIA, or for the purpose for which it was provided under s. 241. Anchor: `"otherwise than in the course of the administration or enforcement of this Act, the Canada Pension Plan or the Employment Insurance Act or for the purpose for which it was provided under this section"`
- **`ITA-241-1` (`s. 241(1)`) — `overrides` (`wrong`):** The exception edge for 'Except as authorized by this section' sets target to '241(3)' instead of 'this section', misstating the target: s. 241(3) is a non-application exemption (with its own outgoing edge), whereas 'this section' encompasses unencoded authorizing subsections such as s. 241(4). Anchor: `"Except as authorized by this section"`
- **`ITA-245-1TB` (`s. 245(1)`) — `statement` (`wrong`):** The statement compresses paragraph (c) to 'a change to an amount that could later produce such an effect', omitting 'preservation' (preserving a tax attribute without changing it) and the paragraph (c)(i) relevance requirement. Anchor: `"a reduction, increase or preservation of an amount"`

## Stage-1 Pilot Debt (`amounts`, `formula`, `defLinks`)

- **`amounts` (`missing` × 4):** `ITA-38-A`, `ITA-117-2`, `ITA-163-1`, `ITA-163-2`
- **`formula` (`missing` × 4):** `ITA-2-2`, `ITA-38-A`, `ITA-117-2`, `ITA-163-2`
- **`defLinks` (`missing` × 20):** `ITA-2-1`, `ITA-2-2`, `ITA-4-1`, `ITA-8-1`, `ITA-9-1`, `ITA-9-2`, `ITA-18-1A`, `ITA-18-1B`, `ITA-18-1H`, `ITA-20-1`, `ITA-38-A`, `ITA-117-2`, `ITA-152-1`, `ITA-153-1`, `ITA-163-2`, `ITA-231-1`, `ITA-245-2`, `ITA-245-3`, `ITA-245-4`, `ITA-248-TCG`

## Bilingual Pass Highlights (R. v. Daoust)

- **`ITA-153-1` (`diverge-shared-meaning`):** EN refers to remittance 'on account of the payee’s tax for the year under this Part or Part XI.3, as the case may be', whereas FR explicitly states 'au titre de l’impôt du bénéficiaire ou du dépositaire pour l’année en vertu de la présente partie ou de la partie XI.3' (naming both the payee and the custodian for Part XI.3). Shared meaning harmonizes EN's 'as the case may be' with FR's explicit 'ou du dépositaire' for Part XI.3 remittances.
- **`ITA-245-4` (`diverge-shared-meaning`):** English distinguishes 'misuse' in (a) from 'abuse' in (b), whereas French uses 'un abus dans l’application' in both (a) and (b); under R. v. Daoust, the shared meaning unifies both branches around abusive application of specific provisions or of the provisions read as a whole.

## Not Checked

- Case law
- Guidance divergence
- Provisions outside the closure
- Versions after the pinned date
- Whether this run is cross-family: the pilot's writer family is not recorded
