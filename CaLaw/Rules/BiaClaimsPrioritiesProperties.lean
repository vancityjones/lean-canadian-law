import CaLaw.Rules.BiaClaimsPriorities
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.BiaClaimsPrioritiesProperties: the capped priorities
and the levy, proved over the full input range

Combination properties for the bia-claims-priorities slice
(BIA Part V), stated on the slice's own evaluation functions and
proved for every input, using the property layer in
CaLaw.Rules.Properties.

The claims the encoding makes:

1. The lessor's priority under s. 136(1)(f) never exceeds the
   realization from the property on the leased premises, and
   never exceeds the rent claimed (arrears plus accelerated rent)
   (rent_le_realization, rent_le_claim). A larger realization
   never lowers it (rent_mono_realization).
2. The municipal tax priority under s. 136(1)(e) never exceeds
   the declared value of the bankrupt's interest, nor the taxes
   (municipal_le_value, municipal_le_taxes).
3. The s. 70(2) costs priority under s. 136(1)(g), and the
   injury claim priority under s. 136(1)(i), never exceed the
   realization or the guarantor's money that caps them
   (costs_le_realization, injury_le_guarantor).
4. The capped priorities are never negative on nonnegative
   inputs (rent_nonneg, municipal_nonneg).
5. The s. 136(1)(d.02) pension shortfall carries the same
   formula as the s. 136(1)(d.01) wage shortfall
   (shortfall_same_formula).
6. The s. 147 levy is never negative for a nonnegative rate and
   payment, and a larger payment never lowers it
   (levy_nonneg, levy_mono_payment).

Limits recorded: the s. 136(1)(d.01) and (d.02) shortfalls, the
s. 122(1) provable balance, and the s. 127(1) and 128(2)
balances are bare differences (the text has no floor words);
their sign rests on facts the expression type cannot state (a
secured creditor receives less because of the securities;
dividends and realizations do not exceed the claim). No property
is claimed for them beyond the sampled theorems in the slice.
-/

namespace CaLaw.Rules

open CaLaw.Rules.BiaClaimsPriorities

/-! ## The encoded formulas, as amount algebra -/

theorem rent_eq (a c r : Amount) :
    rentPriority a c r = amountMin (amountAdd a c) r := rfl

theorem municipal_eq (t v : Amount) :
    municipalPriority t v = amountMin t v := rfl

theorem costs_eq (c r : Amount) :
    costsPriority c r = amountMin c r := rfl

theorem levy_eq (k p : Amount) :
    levy k p = amountMul k p := rfl

theorem shortfall_same_formula :
    rule_BIA_136_1_d_02.formula = rule_BIA_136_1_d_01.formula := rfl

/-! ## Caps -/

theorem rent_le_realization (a c r : Amount) :
    ale (rentPriority a c r) r := by
  rw [rent_eq]; exact min_le_right

theorem rent_le_claim (a c r : Amount) :
    ale (rentPriority a c r) (amountAdd a c) := by
  rw [rent_eq]; exact min_le_left

theorem rent_mono_realization {a c r1 r2 : Amount} (hr1 : Pos r1)
    (h : ale r1 r2) :
    ale (rentPriority a c r1) (rentPriority a c r2) := by
  rw [rent_eq, rent_eq]; exact min_mono_right hr1 h

theorem municipal_le_value (t v : Amount) :
    ale (municipalPriority t v) v := by
  rw [municipal_eq]; exact min_le_right

theorem municipal_le_taxes (t v : Amount) :
    ale (municipalPriority t v) t := by
  rw [municipal_eq]; exact min_le_left

theorem costs_le_realization (c r : Amount) :
    ale (costsPriority c r) r := by
  rw [costs_eq]; exact min_le_right

theorem injury_le_guarantor (i g : Amount) :
    ale (evalExpr [("injuryClaims", i), ("guarantorMoneys", g)]
      (ruleFormula rule_BIA_136_1_i)) g := by
  show ale (amountMin i g) g
  exact min_le_right

/-! ## Floors -/

theorem municipal_nonneg {t v : Amount} (ht : ale (Amount.ofInt 0) t)
    (hv : ale (Amount.ofInt 0) v) :
    ale (Amount.ofInt 0) (municipalPriority t v) := by
  rw [municipal_eq]; exact min_nonneg ht hv

theorem rent_nonneg {a c r : Amount}
    (hac : ale (Amount.ofInt 0) (amountAdd a c))
    (hr : ale (Amount.ofInt 0) r) :
    ale (Amount.ofInt 0) (rentPriority a c r) := by
  rw [rent_eq]; exact min_nonneg hac hr

/-! ## The levy -/

theorem levy_nonneg {k p : Amount} (hk : ale (Amount.ofInt 0) k)
    (hp : ale (Amount.ofInt 0) p) :
    ale (Amount.ofInt 0) (levy k p) := by
  rw [levy_eq]; exact mul_nonneg hk hp

theorem levy_mono_payment {k p1 p2 : Amount} (hk : ale (Amount.ofInt 0) k)
    (h : ale p1 p2) :
    ale (levy k p1) (levy k p2) := by
  rw [levy_eq, levy_eq]; exact mul_mono_right hk h

end CaLaw.Rules
