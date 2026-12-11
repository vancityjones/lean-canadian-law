import CaLaw.Rules.BiaSurplusIncome
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.BiaSurplusIncomeProperties: surplus income
(Bankruptcy and Insolvency Act, s. 68(2)), properties proved
over the full input range

The block carries one typed formula: surplus income, the portion
of total income that exceeds the amount the Superintendent's
standards treat as necessary for a reasonable standard of
living. The standard is an input (`standardAmount`), set by
directive under s. 68(1) and not by the Act, so the formula has
no literal threshold. Two consequences, stated plainly:

- The generated boundary suite (tools/boundary.py) can only
  produce its all-zero and all-equal points (2 theorems), and
  the comparator scan (tools/comparators.py) finds no literal
  amount to check. Both run clean, and both are nearly vacuous
  here.
- The properties below are therefore the evidence of record
  for the formula's shape. Each is proved for every input with
  a positive denominator (a genuine quantity), not sampled.

The claims, and their status:

1. Floor: surplus income is never negative (si_floor). The
   text's "the portion ... that exceeds" admits no negative
   portion.
2. Nil at or below the standard (si_nil_at_or_below): where
   total income does not exceed the standard, there is no
   surplus income.
3. Positive above the standard (si_pos_above): where total
   income exceeds the standard, surplus income is more than
   zero.
4. Monotone in total income (si_mono_income), antitone in the
   standard (si_anti_standard).
5. Bounded by total income (si_le_income): with nonnegative
   inputs, surplus income never exceeds total income.
6. The formula reads only total income and the standard
   (si_uses_only): the amount the bankrupt must pay out of
   surplus income is not computed by this block (s. 68(1)
   leaves it to the directive), and no encoded formula claims
   it.

Every claim is proved; nothing is limited to a grid.
-/

namespace CaLaw.Rules.BiaSurplusIncome

open CaLaw.Rules

/-- The encoded formula, evaluated, is the excess of total
    income over the standard. -/
theorem surplusIncome_eq (ti std : Amount) :
    surplusIncome ti std = amountExcess ti std := by
  simp [surplusIncome, ruleFormula, rule_BIA_68_2_SI, evalExpr,
    lookupAmount]

/-- 1. Floor, at every standard. -/
theorem si_floor (std : Amount) : Floor (fun ti => surplusIncome ti std) := by
  intro ti
  simp only [surplusIncome_eq]
  exact excess_nonneg

/-- 2. No surplus income at or below the standard. -/
theorem si_nil_at_or_below {ti std : Amount} (h : ale ti std) :
    amountEq (surplusIncome ti std) (Amount.ofInt 0) = true := by
  rw [surplusIncome_eq]
  exact excess_eq_zero h

/-- 3. Some surplus income above the standard. -/
theorem si_pos_above {ti std : Amount} (h : ¬ ale ti std) :
    ¬ ale (surplusIncome ti std) (Amount.ofInt 0) := by
  rw [surplusIncome_eq]
  exact excess_pos_of h

/-- 4a. Monotone in total income, at every genuine standard. -/
theorem si_mono_income {std : Amount} (hstd : Pos std) :
    Monotone (fun ti => surplusIncome ti std) := by
  intro x y _ hy hxy
  simp only [surplusIncome_eq]
  exact excess_mono_left hy hstd hxy

/-- 4b. Antitone in the standard, at every genuine total
    income. -/
theorem si_anti_standard {ti : Amount} (hti : Pos ti) :
    Antitone (fun std => surplusIncome ti std) := by
  intro x y hx _ hxy
  simp only [surplusIncome_eq]
  exact excess_anti_right hti hx hxy

/-- 5. Never more than total income, with nonnegative
    inputs. -/
theorem si_le_income {ti std : Amount}
    (h0ti : ale (Amount.ofInt 0) ti) (h0std : ale (Amount.ofInt 0) std) :
    ale (surplusIncome ti std) ti := by
  rw [surplusIncome_eq]
  exact excess_le_left h0ti h0std

/-- 6. The formula mentions only total income and the
    standard. -/
theorem si_uses_only :
    UsesOnly (ruleFormula rule_BIA_68_2_SI) ["totalIncome", "standardAmount"] := by
  unfold UsesOnly
  decide

end CaLaw.Rules.BiaSurplusIncome
