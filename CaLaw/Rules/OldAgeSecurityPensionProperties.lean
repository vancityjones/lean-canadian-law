import CaLaw.Rules.OldAgeSecurityPension
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.OldAgeSecurityPensionProperties: properties of
the oas-pension block, proved over the full input range

The block (Old Age Security Act, Part I) makes four
combination claims about its typed formulas. Each is stated
here as a property of the encoded formulas and proved for
every input in the stated range (amounts with positive
denominators, and nonnegative where a quantity cannot be
negative), using the property layer in CaLaw.Rules.Properties.

1. s. 7(3) is a floor over s. 7(2): the indexed full pension
   is never below the previous quarter's amount, at any CPI
   ratio (`no_decrease_floor`).
2. s. 7.1(3) never pays less than any of its three amounts
   (`greatest_ge_full_deferred`, `greatest_ge_partial_deferred`,
   `greatest_ge_partial_at_approval`).
3. The deferral increases of s. 7.1(1) and (2) never fall as
   the number of deferral months rises (`full_deferral_monotone`,
   `partial_deferral_monotone`), and never fall below the
   undeferred amount (`full_deferral_ge_base`).
4. The age-75 increases of ss. 7(5), 7.1(5) and 7.1(6) never
   reduce the amount they apply to (`age75_ge_base`,
   `age75_deferred_full_ge_base`, `age75_deferred_partial_ge_base`).

Limits, stated plainly: the deferral-month cap (no months
after age 70, none before July 2013, s. 7.1(4)) and the
rounding of residence years (s. 3(4)) are carried in prose:
the formulas take months and years as inputs already limited
and rounded. No property here checks those limits.
-/

namespace CaLaw.Rules.OldAgeSecurityPension

open CaLaw.Rules

/-- `ale b (max a b)`: the larger of two amounts is at least
    the second. -/
theorem ale_max_right (a b : Amount) : ale b (amountMax a b) := by
  unfold amountMax
  split
  · exact ale_refl b
  · rename_i h
    have h' : ¬ ale a b := fun hh => h ((le_iff a b).mpr hh)
    have := lt_of_not_ale h'
    show b.num * (a.den : Int) ≤ a.num * (b.den : Int)
    omega

/-- `ale a (max a b)`. -/
theorem ale_max_left (a b : Amount) : ale a (amountMax a b) := by
  unfold amountMax
  split
  · rename_i h
    exact (le_iff a b).mp h
  · exact ale_refl a

theorem no_decrease_floor (adjusted prev : Amount) :
    ale prev (noDecrease adjusted prev) := by
  simp only [noDecrease, ruleFormula, rule_OAS_7_3, Option.getD, evalExpr,
    lookupAmount]
  exact ale_max_right adjusted prev

theorem greatest_ge_partial_at_approval (fd pd pa : Amount) :
    ale pa (greatest713 fd pd pa) := by
  simp only [greatest713, ruleFormula, rule_OAS_7_1_3, Option.getD, evalExpr,
    lookupAmount]
  exact ale_max_right _ pa

theorem greatest_ge_full_deferred (fd pd pa : Amount) (hfd : Pos fd)
    (hpd : Pos pd) :
    ale fd (greatest713 fd pd pa) := by
  simp only [greatest713, ruleFormula, rule_OAS_7_1_3, Option.getD, evalExpr,
    lookupAmount]
  exact ale_trans (pos_max hfd hpd) (ale_max_left fd pd)
    (ale_max_left (amountMax fd pd) pa)

theorem greatest_ge_partial_deferred (fd pd pa : Amount) (hfd : Pos fd)
    (hpd : Pos pd) :
    ale pd (greatest713 fd pd pa) := by
  simp only [greatest713, ruleFormula, rule_OAS_7_1_3, Option.getD, evalExpr,
    lookupAmount]
  exact ale_trans (pos_max hfd hpd) (ale_max_right fd pd)
    (ale_max_left (amountMax fd pd) pa)

theorem r6_nonneg : ale (Amount.ofInt 0) (⟨6, 1000⟩ : Amount) := by
  show (0 : Int) * ((1000 : Nat) : Int) ≤ 6 * ((1 : Nat) : Int)
  decide

/-- The deferral factor `1 + 6/1000 × months`, rising with
    the months. -/
theorem factor_monotone {m1 m2 : Amount} (h : ale m1 m2) :
    ale (amountAdd ⟨1, 1⟩ (amountMul ⟨6, 1000⟩ m1))
        (amountAdd ⟨1, 1⟩ (amountMul ⟨6, 1000⟩ m2)) :=
  add_mono_right (mul_mono_right r6_nonneg h)

theorem full_deferral_monotone (full m1 m2 : Amount)
    (hfull : ale (Amount.ofInt 0) full) (h : ale m1 m2) :
    ale (fullDeferred full m1) (fullDeferred full m2) := by
  simp only [fullDeferred, ruleFormula, rule_OAS_7_1_1, Option.getD, evalExpr,
    lookupAmount]
  exact mul_mono_right hfull (factor_monotone h)

theorem partial_deferral_monotone (p m1 m2 : Amount)
    (hp : ale (Amount.ofInt 0) p) (h : ale m1 m2) :
    ale (partialDeferred p m1) (partialDeferred p m2) := by
  simp only [partialDeferred, ruleFormula, rule_OAS_7_1_2, Option.getD,
    evalExpr, lookupAmount]
  exact mul_mono_right hp (factor_monotone h)

theorem full_deferral_ge_base (full m : Amount)
    (hfull : ale (Amount.ofInt 0) full) (hm : ale (Amount.ofInt 0) m) :
    ale (fullDeferred full (Amount.ofInt 0)) (fullDeferred full m) :=
  full_deferral_monotone full _ _ hfull hm

/-- `x ≤ x + 10/100 × x` for a nonnegative `x`. -/
theorem ge_base_10 (x : Amount) (hx : ale (Amount.ofInt 0) x) :
    ale x (amountAdd x (amountMul ⟨10, 100⟩ x)) := by
  have h0 : 0 ≤ x.num := ale_zero_iff.mp hx
  show x.num * ((amountAdd x (amountMul ⟨10, 100⟩ x)).den : Int)
      ≤ (amountAdd x (amountMul ⟨10, 100⟩ x)).num * (x.den : Int)
  simp only [amountAdd, amountMul, Int.natCast_mul]
  have hd : (0 : Int) ≤ (x.den : Int) := Int.natCast_nonneg _
  have ht : 0 ≤ x.num * (x.den : Int) * (x.den : Int) :=
    Int.mul_nonneg (Int.mul_nonneg h0 hd) hd
  have e1 : x.num * ((x.den : Int) * (((100 : Nat) : Int) * (x.den : Int)))
      = 100 * (x.num * (x.den : Int) * (x.den : Int)) := by
    rw [show ((100 : Nat) : Int) = 100 from rfl]; ac_rfl
  have e2 : (x.num * (((100 : Nat) : Int) * (x.den : Int))
        + 10 * x.num * (x.den : Int)) * (x.den : Int)
      = 100 * (x.num * (x.den : Int) * (x.den : Int))
        + 10 * (x.num * (x.den : Int) * (x.den : Int)) := by
    rw [show ((100 : Nat) : Int) = 100 from rfl, Int.add_mul]; ac_rfl
  rw [e1, e2]
  omega

theorem age75_ge_base (full : Amount) (h : ale (Amount.ofInt 0) full) :
    ale full (full75 full) := by
  simp only [full75, ruleFormula, rule_OAS_7_5, Option.getD, evalExpr,
    lookupAmount]
  exact ge_base_10 full h

theorem age75_deferred_full_ge_base (fd : Amount) (h : ale (Amount.ofInt 0) fd) :
    ale fd (fullDeferred75 fd) := by
  simp only [fullDeferred75, ruleFormula, rule_OAS_7_1_5, Option.getD, evalExpr,
    lookupAmount]
  exact ge_base_10 fd h

theorem age75_deferred_partial_ge_base (pd : Amount)
    (h : ale (Amount.ofInt 0) pd) :
    ale pd (evalExpr [("partialDeferred", pd)] (ruleFormula rule_OAS_7_1_6)) := by
  simp only [ruleFormula, rule_OAS_7_1_6, Option.getD, evalExpr, lookupAmount]
  exact ge_base_10 pd h

end CaLaw.Rules.OldAgeSecurityPension
