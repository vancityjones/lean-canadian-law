# Verification Run — `bia-surplus-income` (Google Gemini, Cross-Family Bilingual, 2026-12-10)

- **Block:** `bia-surplus-income` (Surplus income, *Bankruptcy and Insolvency Act*, B-3)
- **Statement hash:** `stmt-2b126e6f`
- **Layer:** `cross-family-judge` (block drafted and previously second-read in English by Anthropic Claude `claude-opus-5-5`; this independent blind run uses Google Gemini across both English and French official XML)
- **Model:** Google Gemini (Antigravity; single blind sitting over all 28 rules; contributed run by `muzammilrahimi`)
- **Date:** 2026-12-10
- **Source version:** Bankruptcy and Insolvency Act (B-3), `lims:pit-date` 2026-06-20, `src-data/laws-lois-xml` snapshot `855cdfc`, English and French
- **Raw verdicts:** `verifications/bia-surplus-income/google-gemini-2026-12-10.json`
- **No rules were modified by this run.**

## Aggregate Counts

- **Rules judged:** 28 of 28 (18 right on all 8 fields)
- **Fields judged:** 224 (`ok`: 208, `wrong`: 2, `missing`: 0, `contestable`: 14)
- **Anchor verification:** 0 failures (all 16 non-`ok` anchors mechanically verified as verbatim substrings of the official EN or FR XML packet)
- **Bilingual pass (*R. v. Daoust*):** 18 agree, 4 diverge-shared-meaning, 6 diverge-escalate (all 28 of 28 rules checked bilingually)

| Field | `ok` | `wrong` | `missing` | `contestable` |
| --- | ---: | ---: | ---: | ---: |
| `kind` | 27 | 0 | 0 | 1 |
| `actor` | 27 | 0 | 0 | 1 |
| `statement` | 22 | 1 | 0 | 5 |
| `conditions` | 21 | 1 | 0 | 6 |
| `amounts` | 28 | 0 | 0 | 0 |
| `formula` | 28 | 0 | 0 | 0 |
| `overrides` | 27 | 0 | 0 | 1 |
| `defLinks` | 28 | 0 | 0 | 0 |

## `wrong` Findings (2 fields on 1 rule)

- **`BIA-68-11` (`s. 68(11)`) — `statement` (`wrong`):** Falsely claims '(the text does not settle whether that condition governs the employment branch as well as the payment branch; the marginal note, not enacted text, speaks of related persons for both)' — the enacted FR text unambiguously settles that the related-person requirement governs both branches ('si ces personnes sont liées au failli'). Also omits the 'unless' proviso from the operative statement. Anchor: `"à un employeur ou à titre de paiement ou de commission pour services rendus à un tiers si ces personnes sont liées au failli"`
- **`BIA-68-11` (`s. 68(11)`) — `conditions` (`wrong`):** Condition 2 falsely asserts '(the words close paragraph (b) in the text; the text layer does not settle whether they also govern paragraph (a))' when the enacted FR text unambiguously settles that 'si ces personnes sont liées au failli' governs both the employer (a) and third-party (b) branches. Anchor: `"pour les services rendus par le failli à un employeur ou à titre de paiement ou de commission pour services rendus à un tiers si ces personnes sont liées au failli"`

## `contestable` Findings (14 fields across 9 rules)

- **`BIA-68-2-SI` (`s. 68(2)`) — `conditions` (`contestable`):** Omits the s. 68(2) chapeau scope limit that the definition applies 'in this section' ('au présent article'), unlike BIA-68-14 and BIA-68-15 which explicitly record section scope. Anchor: `"The following definitions apply in this section."`
- **`BIA-68-2-TI` (`s. 68(2)`) — `conditions` (`contestable`):** Omits the s. 68(2) chapeau scope limit that the definition applies 'in this section' ('au présent article'), unlike BIA-68-14 and BIA-68-15 which explicitly record section scope. Anchor: `"The following definitions apply in this section."`
- **`BIA-68-3` (`s. 68(3)`) — `statement` (`contestable`):** Adopts only the more flexible EN standard ('having regard to the applicable standards') without noting the stricter FR standard ('conformément aux normes applicables'). Anchor: `"conformément aux normes applicables"`
- **`BIA-68-3` (`s. 68(3)`) — `conditions` (`contestable`):** Condition 1 reflects only EN 'having regard to the applicable standards' and omits the stricter FR requirement 'conformément aux normes applicables'. Anchor: `"conformément aux normes applicables et compte tenu des charges familiales et de la situation personnelle du failli"`
- **`BIA-68-4-a-i` (`s. 68(4)(a)(i)`) — `statement` (`contestable`):** Adopts only EN 'having regard to the applicable standards' without noting the stricter FR 'conformément aux normes applicables'. Anchor: `"il fixe, conformément aux normes applicables, la somme que celui-ci doit verser à l’actif de la faillite"`
- **`BIA-68-4-a-i` (`s. 68(4)(a)(i)`) — `conditions` (`contestable`):** Condition 3 reflects only EN 'Having regard to the applicable standards' and omits the stricter FR 'conformément aux normes applicables'. Anchor: `"conformément aux normes applicables"`
- **`BIA-68-5.1` (`s. 68(5.1)`) — `kind` (`contestable`):** Encoded as permission, whereas authorizing the trustee to fix a new binding payment obligation on the bankrupt exercises a statutory authority to alter legal obligations (closer to power under rule-shape.md). Anchor: `"the trustee may fix, having regard to the applicable standards, another amount as the amount that the bankrupt is required to pay to the estate of the bankrupt"`
- **`BIA-68-5.1` (`s. 68(5.1)`) — `statement` (`contestable`):** Adopts only EN 'having regard to the applicable standards' without noting the stricter FR 'conformément aux normes applicables'. Anchor: `"le syndic peut, conformément aux normes applicables, fixer à un autre montant la somme que le failli doit verser à l’actif de la faillite"`
- **`BIA-68-5.1` (`s. 68(5.1)`) — `conditions` (`contestable`):** Condition 2 reflects only EN 'Having regard to the applicable standards' and omits the stricter FR 'conformément aux normes applicables'. Anchor: `"conformément aux normes applicables"`
- **`BIA-68-8` (`s. 68(8)`) — `actor` (`contestable`):** Attributes the norm only to 'the parties to a mediation under s. 68', whereas the impersonal text ('A mediation shall be...' / 'La procédure de médiation est fixée par les Règles générales') equally and primarily governs the mediator / official receiver conducting the mediation. Anchor: `"A mediation shall be in accordance with prescribed procedures."`
- **`BIA-68-10` (`s. 68(10)`) — `statement` (`contestable`):** Adopts only the stricter EN standard ('in accordance with the applicable standards') without noting the more flexible FR 'compte tenu des normes fixées par le surintendant'. Anchor: `"compte tenu des normes fixées par le surintendant et des charges familiales et de la situation personnelle du failli"`
- **`BIA-68-10` (`s. 68(10)`) — `conditions` (`contestable`):** Condition 4 adopts only EN 'in accordance with the applicable standards' without noting the more flexible FR 'compte tenu des normes fixées par le surintendant'. Anchor: `"compte tenu des normes fixées par le surintendant"`
- **`BIA-68-16` (`s. 68(16)`) — `overrides` (`contestable`):** Encodes exception edges to 68(4)(a)(i), 68(5.1), and 68(10), but omits 68(11) (court order for payment to trustee from related-person remuneration) and 68(12) (amended s. 68 order), even though s. 68(16) terminates 'the bankrupt’s obligation under this section' ('au titre du présent article') broadly. Anchor: `"the bankrupt’s obligation under this section ceases"`
- **`BIA-68-16-S` (`s. 68(16)`) — `statement` (`contestable`):** Encodes only the broader EN phrasing ('determining that the bankrupt is required to pay to the estate an amount the court considers appropriate') without reflecting the narrower FR 'reconduire l’obligation pour la somme qu’il estime indiquée' (renewing/continuing the obligation). Anchor: `"rien n’empêchant toutefois le tribunal de reconduire l’obligation pour la somme qu’il estime indiquée."`

## Bilingual Pass Highlights (*R. v. Daoust*)

- **`BIA-68-3` (`s. 68(3)`, `diverge-escalate`):** Substantive divergence on the standard of adherence to the Superintendent's standards: EN requires the trustee to determine surplus income 'having regard to the applicable standards and to the personal and family situation of the bankrupt' (flexible consideration), whereas FR requires deciding 'conformément aux normes applicables et compte tenu des charges familiales et de la situation personnelle du failli' (mandatory compliance with the standards, reserving 'compte tenu de' for personal/family situation). Reverses the pattern in s. 68(10).
- **`BIA-68-4-a-i` (`s. 68(4)(a)(i)`, `diverge-escalate`):** Substantive divergence on the standard of adherence: EN requires fixing the payment amount 'having regard to the applicable standards', whereas FR requires fixing it 'conformément aux normes applicables' (in accordance with the applicable standards). FR also drafts s. 68(4) as one sentence without (a)(i) subdivision.
- **`BIA-68-4-a-ii` (`s. 68(4)(a)(ii)`, `diverge-shared-meaning`):** EN requires informing the official receiver and requesting creditors 'of the amount fixed under subparagraph (i)', whereas FR s. 68(4) says only 'avise ... de sa conclusion' without explicitly mentioning the fixed amount. Under R. v. Daoust, the more specific EN requirement (notifying the fixed amount) is the shared meaning and is confirmed by FR s. 68(7) ('la date où le syndic l’avise qu’un montant a été fixé en application des paragraphes (4) ou (5.1)').
- **`BIA-68-5.1` (`s. 68(5.1)`, `diverge-escalate`):** Substantive divergence on the standard of adherence: EN permits the trustee to fix another amount 'having regard to the applicable standards', whereas FR requires doing so 'conformément aux normes applicables' (in accordance with the applicable standards).
- **`BIA-68-10` (`s. 68(10)`, `diverge-escalate`):** Substantive divergence reversing the pattern in ss. 68(3), (4)(a)(i), and (5.1): EN directs the court to fix the amount 'in accordance with the applicable standards, and having regard to the personal and family situation of the bankrupt' (strict compliance with standards), whereas FR says 'compte tenu des normes fixées par le surintendant et des charges familiales et de la situation personnelle du failli' (merely having regard to the standards on the same flexible footing as personal/family situation). FR also says 'montant du revenu' vs EN 'amount' and '(c) a omis d’effectuer ses paiements' vs EN 'failed to comply with the requirement to pay as determined under this section'.
- **`BIA-68-10-D` (`s. 68(10)`, `diverge-escalate`):** EN ('and shall apply if requested to do so by the official receiver in the circumstances referred to in paragraph (a)') and FR ('ou doit, sur demande du séquestre officiel dans le cas prévu à l’alinéa a)') align on the mandatory duty to apply, but the shared operative clause of s. 68(10) diverges on the court's standard: EN 'in accordance with the applicable standards' vs FR 'compte tenu des normes fixées par le surintendant'.
- **`BIA-68-11` (`s. 68(11)`, `diverge-shared-meaning`):** Textbook R. v. Daoust resolution: EN is syntactically ambiguous as to whether 'where the person is related to the bankrupt' qualifies only paragraph (b) or both (a) and (b), whereas FR is completely unambiguous: 'à un employeur ou à titre de paiement ou de commission pour services rendus à un tiers si ces personnes sont liées au failli' (plural 'ces personnes' covering both employer and third party). Under Daoust, the shared meaning is that the related-person requirement governs both branches. (Also note EN 'for the benefit of the bankrupt' vs narrower FR 'n’ont bénéficié qu’au failli', both paired with no substantial benefit to the employer or third party.)
- **`BIA-68-13` (`s. 68(13)`, `diverge-shared-meaning`):** EN expressly authorizes service ('may be served on a person from whom the bankrupt is entitled to receive money'), whereas FR frames service conditionally ('Lorsqu’une ordonnance ... est signifiée à une personne qui doit une somme d’argent au failli', literally 'who owes a sum of money to the bankrupt'). Shared meaning covers serving a s. 68 order on a person obliged to pay money to the bankrupt.
- **`BIA-68-13-b` (`s. 68(13)(b)`, `diverge-shared-meaning`):** EN specifies the measure of the enforcement order as 'the amount of money that the estate of the bankrupt would have received had the person complied with the terms of the order', whereas FR says simply 'lui ordonner de verser la somme au syndic' (referring back to 'une somme d’argent au failli'). Under R. v. Daoust, the more specific EN quantum controls as the shared meaning.
- **`BIA-68-16-S` (`s. 68(16)`, `diverge-escalate`):** Substantive divergence in the saving clause: EN preserves the court's ability to determine 'that the bankrupt is required to pay to the estate an amount that the court considers appropriate' (broad enough to cover a fresh payment determination), whereas FR specifically says 'rien n’empêchant toutefois le tribunal de reconduire l’obligation pour la somme qu’il estime indiquée' (renewing/extending the existing s. 68 obligation for the amount the court considers appropriate).

## Not Checked

- Case law
- Guidance divergence (Superintendent directives under s. 68(1))
- Provisions outside the closure (ss. 4(2), 11.1(2), 38, 67(1)(b)/(b.3), 168.1)
- Versions after the pinned consolidation date
