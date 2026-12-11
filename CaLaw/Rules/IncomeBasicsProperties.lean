import CaLaw.Rules.IncomeBasics
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.IncomeBasicsProperties: properties of the
income-basics formulas, proved over the full input range

Two combination claims are made for this block's typed
formulas, and both are proved here for every input (amounts
with positive denominators and nonnegative values: genuine
quantities), using the property layer in
CaLaw.Rules.Properties:

1. The s. 63(1) child care deduction never exceeds the
   amount paid (cc_le_paid), and never exceeds the annual
   child care expense amount total (cc_le_annual): the
   deduction is a lesser-of whose left branch is the amount
   paid, and whose right branch is an excess over a
   lesser-of capped by the annual total.
2. The s. 62(1) moving expense deduction never exceeds
   the amounts paid and never exceeds the
   new-work-location income cap (moving_le_paid,
   moving_le_income).

The claims are about the encoded formulas, not legal
conclusions.
-/

namespace CaLaw.Rules

open CaLaw.Rules.IncomeBasics

/-- The child care deduction is at most the amount paid:
    it is the left branch of the outer lesser-of. -/
theorem cc_le_paid (p e a o : Amount) :
    ale (childCare p e a o) p :=
  min_le_left

/-- The child care deduction is at most the annual child
    care expense amount total. -/
theorem cc_le_annual (p e a o : Amount)
    (hpe : Pos e) (hpa : Pos a) (hpo : Pos o)
    (hne : ale (Amount.ofInt 0) e) (hna : ale (Amount.ofInt 0) a)
    (hno : ale (Amount.ofInt 0) o) :
    ale (childCare p e a o) a := by
  have hpos23 : Pos (⟨2, 3⟩ : Amount) := Nat.succ_pos 2
  have hmulpos : Pos (amountMul ⟨2, 3⟩ e) := pos_mul hpos23 hpe
  have hminpos : Pos (amountMin (amountMul ⟨2, 3⟩ e) a) :=
    pos_min hmulpos hpa
  have hmulnn : ale (Amount.ofInt 0) (amountMul ⟨2, 3⟩ e) :=
    mul_nonneg (ale_zero_iff.mpr (by decide)) hne
  have hminnn : ale (Amount.ofInt 0)
      (amountMin (amountMul ⟨2, 3⟩ e) a) :=
    min_nonneg hmulnn hna
  have hstep1 : ale (childCare p e a o)
      (amountMin (amountMul ⟨2, 3⟩ e) a) :=
    ale_trans (pos_excess hminpos hpo) min_le_right
      (excess_le_left hminnn hno)
  exact ale_trans hminpos hstep1 min_le_right

/-- The moving expense deduction is at most the amounts
    paid: the left branch of the lesser-of. -/
theorem moving_le_paid (p i : Amount) :
    ale (moving p i) p :=
  min_le_left

/-- The moving expense deduction is at most the
    new-work-location income cap: the right branch of the
    lesser-of. -/
theorem moving_le_income (p i : Amount) :
    ale (moving p i) i :=
  min_le_right

end CaLaw.Rules
