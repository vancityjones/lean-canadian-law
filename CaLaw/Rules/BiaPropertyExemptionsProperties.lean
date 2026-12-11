import CaLaw.Rules.BiaPropertyExemptions
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.BiaPropertyExemptionsProperties: the wage and
disbursement securities, proved over the full input range

Combination properties for the bia-property-exemptions slice
(BIA Part IV), stated on the slice's own evaluation functions
and proved for every input (amounts with positive
denominators: genuine quantities), using the property layer in
CaLaw.Rules.Properties.

The s. 81.3(1) and (3) securities secure a claim "to the
extent of $2,000 [$1,000] — less any amount paid", encoded as
lesser(owed, excess(cap, paid)). The claims the encoding makes
about that shape:

1. The secured part never exceeds the amount owed
   (wage_le_owed, disb_le_owed).
2. The secured part never exceeds the cap, $2,000 for wages
   and $1,000 for disbursements, whatever has been paid
   (wage_le_cap, disb_le_cap).
3. The secured part is never negative on a nonnegative claim,
   however much has been paid (wage_nonneg, disb_nonneg): the
   floor on "less any amount paid" is what secures this.
4. A larger payment by the trustee or a receiver never raises
   the secured part (wage_antitone_paid, disb_antitone_paid).
5. The receivership securities in s. 81.4(1) and (3) compute
   exactly as the bankruptcy ones, on every input
   (wage_receivership_eq, disb_receivership_eq).
6. A trustee's or receiver's liability on disposing of secured
   assets never exceeds the claim and never exceeds the amount
   realized (s. 81.3(5): liab81_3_le_claim, liab81_3_le_realized);
   under s. 81.2(1) it never exceeds the claim and is never
   negative on a nonnegative claim (liab81_2_le_claim,
   liab81_2_nonneg). The s. 81.4(5), 81.5(3) and 81.6(3)
   liabilities carry the same formula as s. 81.3(5)
   (liab_same_formula_*).

Limit recorded: the s. 73(3) and 73(4) remittances are bare
differences (no floor words in the text); no property is
claimed for them beyond the sampled theorem in the slice.
The s. 96(1) payment measure is a bare
difference (consideration given less consideration received)
whose sign rests on the rule's condition (a transfer at
undervalue), which the expression type cannot state; no
property is claimed for it beyond the sampled theorems in the
slice.
-/

namespace CaLaw.Rules

open CaLaw.Rules.BiaPropertyExemptions

private theorem pos_lit {n : Int} {d : Nat} (hd : 0 < d) :
    Pos (⟨n, d⟩ : Amount) := hd

private theorem ale_zero_lit {n : Int} {d : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, d⟩ : Amount) := by
  show (0 : Int) * (d : Int) ≤ n * (1 : Int)
  simpa using hn

/-! ## The encoded formulas, as amount algebra -/

theorem wage_eq (o p : Amount) :
    wageSecured o p = amountMin o (amountExcess ⟨2000, 1⟩ p) := rfl

theorem disb_eq (o p : Amount) :
    disbursementSecured o p = amountMin o (amountExcess ⟨1000, 1⟩ p) := rfl

theorem wage_receivership_eq (o p : Amount) :
    wageSecuredReceivership o p = wageSecured o p := rfl

theorem disb_receivership_eq (o p : Amount) :
    evalExpr [("owedDisbursements", o), ("paidDisbursements", p)]
      (ruleFormula rule_BIA_81_4_3) = disbursementSecured o p := rfl

/-! ## Bounds -/

theorem wage_le_owed (o p : Amount) : ale (wageSecured o p) o := by
  rw [wage_eq]; exact min_le_left

theorem disb_le_owed (o p : Amount) : ale (disbursementSecured o p) o := by
  rw [disb_eq]; exact min_le_left

theorem wage_le_cap {o p : Amount} (hp : Pos p)
    (h0p : ale (Amount.ofInt 0) p) :
    ale (wageSecured o p) ⟨2000, 1⟩ := by
  rw [wage_eq]
  exact ale_trans (pos_excess (pos_lit (by decide)) hp) min_le_right
    (excess_le_left (ale_zero_lit (by omega)) h0p)

theorem disb_le_cap {o p : Amount} (hp : Pos p)
    (h0p : ale (Amount.ofInt 0) p) :
    ale (disbursementSecured o p) ⟨1000, 1⟩ := by
  rw [disb_eq]
  exact ale_trans (pos_excess (pos_lit (by decide)) hp) min_le_right
    (excess_le_left (ale_zero_lit (by omega)) h0p)

/-! ## Floors -/

theorem wage_nonneg {o : Amount} (p : Amount)
    (ho : ale (Amount.ofInt 0) o) :
    ale (Amount.ofInt 0) (wageSecured o p) := by
  rw [wage_eq]; exact min_nonneg ho excess_nonneg

theorem disb_nonneg {o : Amount} (p : Amount)
    (ho : ale (Amount.ofInt 0) o) :
    ale (Amount.ofInt 0) (disbursementSecured o p) := by
  rw [disb_eq]; exact min_nonneg ho excess_nonneg

/-! ## Payments only reduce the security -/

theorem wage_antitone_paid {o p1 p2 : Amount} (hp1 : Pos p1)
    (hp2 : Pos p2) (h : ale p1 p2) :
    ale (wageSecured o p2) (wageSecured o p1) := by
  rw [wage_eq, wage_eq]
  exact min_mono_right (pos_excess (pos_lit (by decide)) hp2)
    (excess_anti_right (pos_lit (by decide)) hp1 h)

theorem disb_antitone_paid {o p1 p2 : Amount} (hp1 : Pos p1)
    (hp2 : Pos p2) (h : ale p1 p2) :
    ale (disbursementSecured o p2) (disbursementSecured o p1) := by
  rw [disb_eq, disb_eq]
  exact min_mono_right (pos_excess (pos_lit (by decide)) hp2)
    (excess_anti_right (pos_lit (by decide)) hp1 h)

/-! ## Liabilities on disposal -/

theorem liab81_3_eq (c r : Amount) :
    liability81_3 c r = amountMin c r := rfl

theorem liab81_3_le_claim (c r : Amount) : ale (liability81_3 c r) c := by
  rw [liab81_3_eq]; exact min_le_left

theorem liab81_3_le_realized (c r : Amount) :
    ale (liability81_3 c r) r := by
  rw [liab81_3_eq]; exact min_le_right

theorem liab_same_formula_81_4 :
    rule_BIA_81_4_5.formula = rule_BIA_81_3_5.formula := rfl
theorem liab_same_formula_81_5 :
    rule_BIA_81_5_3.formula = rule_BIA_81_3_5.formula := rfl
theorem liab_same_formula_81_6 :
    rule_BIA_81_6_3.formula = rule_BIA_81_3_5.formula := rfl

theorem liab81_2_eq (c r k : Amount) :
    liability81_2 c r k = amountMin c (amountExcess r k) := rfl

theorem liab81_2_le_claim (c r k : Amount) :
    ale (liability81_2 c r k) c := by
  rw [liab81_2_eq]; exact min_le_left

theorem liab81_2_nonneg {c : Amount} (r k : Amount)
    (hc : ale (Amount.ofInt 0) c) :
    ale (Amount.ofInt 0) (liability81_2 c r k) := by
  rw [liab81_2_eq]; exact min_nonneg hc excess_nonneg

end CaLaw.Rules
