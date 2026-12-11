/-
  CaLaw.Rules.EiRegularBenefitsProperties — full-range mathematical properties
  of the typed formulas in CaLaw.Rules.EiRegularBenefits (block
  ei-regular-benefits, Employment Insurance Act E-5.6 Part I ss. 6-55).

  Kernel-checked proofs only (no axioms or unchecked escape hatches).
-/
import CaLaw.Rules
import CaLaw.Rules.EiRegularBenefits

namespace CaLaw.Rules.EiRegularBenefitsProperties

open CaLaw.Rules
open CaLaw.Rules.EiRegularBenefits

/-- Rational `<=` on `Amount` (assuming positive denominators). -/
private def ale (a b : Amount) : Prop :=
  a.num * (b.den : Int) ≤ b.num * (a.den : Int)

private def Nonneg (a : Amount) : Prop := 0 ≤ a.num

private theorem mul_nonneg_left {c x : Amount} (hc : 0 ≤ c.num) (hx : 0 ≤ x.num) :
    ale ⟨0, 1⟩ (amountMul c x) := by
  unfold amountMul ale
  simp only [Int.zero_mul]
  exact Int.mul_nonneg (Int.mul_nonneg hc hx) (by decide)

private theorem mul_mono_right {c a b : Amount} (hc : 0 ≤ c.num) (h : ale a b) :
    ale (amountMul c a) (amountMul c b) := by
  unfold amountMul ale at *
  have hden : (0 : Int) ≤ (c.den : Int) := Int.natCast_nonneg c.den
  have h1 : c.num * a.num * ((c.den * b.den : Nat) : Int)
          = (c.num * (c.den : Int)) * (a.num * (b.den : Int)) := by
    push_cast; ac_rfl
  have h2 : c.num * b.num * ((c.den * a.den : Nat) : Int)
          = (c.num * (c.den : Int)) * (b.num * (a.den : Int)) := by
    push_cast; ac_rfl
  rw [h1, h2]
  exact Int.mul_le_mul_of_nonneg_left h (Int.mul_nonneg hc hden)

private theorem min_nonneg {a b : Amount} (ha : 0 ≤ a.num) (hb : 0 ≤ b.num) :
    0 ≤ (amountMin a b).num := by
  unfold amountMin
  split
  · exact ha
  · exact hb

private theorem max_zero_nonneg (a : Amount) :
    0 ≤ (amountMax ⟨0, 1⟩ a).num := by
  unfold amountMax amountLe
  split
  · rename_i h
    simp only [decide_eq_true_eq, Int.zero_mul] at h
    omega
  · decide

private theorem add_nonneg {a b : Amount} (ha : 0 ≤ a.num) (hb : 0 ≤ b.num) :
    ale ⟨0, 1⟩ (amountAdd a b) := by
  unfold amountAdd ale
  simp only [Int.zero_mul]
  have h1 : 0 ≤ a.num * (b.den : Int) := Int.mul_nonneg ha (Int.natCast_nonneg b.den)
  have h2 : 0 ≤ b.num * (a.den : Int) := Int.mul_nonneg hb (Int.natCast_nonneg a.den)
  exact Int.mul_nonneg (Int.add_nonneg h1 h2) (by decide)

private theorem le_add_right {a b : Amount} (hb : 0 ≤ b.num) :
    ale a (amountAdd a b) := by
  unfold amountAdd ale
  have h1 : a.num * ((a.den * b.den : Nat) : Int)
          = a.num * (b.den : Int) * (a.den : Int) := by
    push_cast; ac_rfl
  have h2 : (a.num * (b.den : Int) + b.num * (a.den : Int)) * (a.den : Int)
          = a.num * (b.den : Int) * (a.den : Int) + b.num * ((a.den : Int) * (a.den : Int)) := by
    rw [Int.add_mul]; congr 1; ac_rfl
  rw [h1, h2]
  have hnn : 0 ≤ b.num * ((a.den : Int) * (a.den : Int)) :=
    Int.mul_nonneg hb (Int.mul_nonneg (Int.natCast_nonneg a.den) (Int.natCast_nonneg a.den))
  omega

private theorem le_add_left {a b : Amount} (ha : 0 ≤ a.num) :
    ale b (amountAdd a b) := by
  unfold amountAdd ale
  have h1 : b.num * ((a.den * b.den : Nat) : Int)
          = b.num * (a.den : Int) * (b.den : Int) := by
    push_cast; ac_rfl
  have h2 : (a.num * (b.den : Int) + b.num * (a.den : Int)) * (b.den : Int)
          = a.num * ((b.den : Int) * (b.den : Int)) + b.num * (a.den : Int) * (b.den : Int) := by
    rw [Int.add_mul]; congr 1; ac_rfl
  rw [h1, h2]
  have hnn : 0 ≤ a.num * ((b.den : Int) * (b.den : Int)) :=
    Int.mul_nonneg ha (Int.mul_nonneg (Int.natCast_nonneg b.den) (Int.natCast_nonneg b.den))
  omega

/-- Helper to evaluate a rule's formula. -/
private def ruleFormula (r : Rule) (env : List (String × Amount)) : Amount :=
  (r.formula.map (evalExpr env)).getD ⟨0, 1⟩

/-! ## 1. Weekly Benefit Rate & Caps (ss. 14(1), 14(1.1), 16(4), 17) -/

theorem weeklyBenefitRate_nonneg {wie : Amount} (h : Nonneg wie) :
    ale ⟨0, 1⟩ (ruleFormula rule_EIA_14_1 [("weeklyInsurableEarnings", wie)]) := by
  unfold ruleFormula rule_EIA_14_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact mul_nonneg_left (by decide) h

theorem weeklyBenefitRate_monotone {w1 w2 : Amount} (h : ale w1 w2) :
    ale (ruleFormula rule_EIA_14_1 [("weeklyInsurableEarnings", w1)])
        (ruleFormula rule_EIA_14_1 [("weeklyInsurableEarnings", w2)]) := by
  unfold ruleFormula rule_EIA_14_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact mul_mono_right (by decide) h

theorem maxWeeklyBenefit_eq_rate_of_maxWIE (myie : Amount) :
    ruleFormula rule_EIA_17 [("maxYearlyInsurableEarnings", myie)] =
      ruleFormula rule_EIA_14_1
        [("weeklyInsurableEarnings",
          ruleFormula rule_EIA_14_1_1 [("maxYearlyInsurableEarnings", myie)])] := by
  rfl

theorem familySupplementCap_nonneg {wie : Amount} (h : Nonneg wie) :
    ale ⟨0, 1⟩ (ruleFormula rule_EIA_16_4 [("weeklyInsurableEarnings", wie)]) := by
  unfold ruleFormula rule_EIA_16_4
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact mul_nonneg_left (by decide) h

theorem base_plus_familySupplement_le_80pct (wie : Amount) :
    ale (amountAdd
          (ruleFormula rule_EIA_14_1 [("weeklyInsurableEarnings", wie)])
          (ruleFormula rule_EIA_16_4 [("weeklyInsurableEarnings", wie)]))
        (amountMul ⟨80, 100⟩ wie) := by
  unfold ruleFormula rule_EIA_14_1 rule_EIA_16_4
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  unfold amountAdd amountMul ale
  apply Int.le_of_eq
  push_cast
  have h1 : (55 * wie.num * (100 * (wie.den : Int)) + 25 * wie.num * (100 * (wie.den : Int)))
              * (100 * (wie.den : Int))
          = (55 * 100 * 100 + 25 * 100 * 100) * (wie.num * (wie.den : Int) * (wie.den : Int)) := by
    rw [Int.add_mul, Int.add_mul]
    congr 1 <;> ac_rfl
  have h2 : 80 * wie.num * (100 * (wie.den : Int) * (100 * (wie.den : Int)))
          = (80 * 100 * 100) * (wie.num * (wie.den : Int) * (wie.den : Int)) := by
    ac_rfl
  rw [h1, h2]
  have hc : (55 : Int) * 100 * 100 + 25 * 100 * 100 = 80 * 100 * 100 := by decide
  rw [hc]

/-! ## 2. Working While on Claim Clawback (s. 19(2)) -/

theorem workingWhileOnClaim_nonneg {e wie : Amount}
    (he : Nonneg e) (hw : Nonneg wie) :
    ale ⟨0, 1⟩ (ruleFormula rule_EIA_19_2 [("earnings", e), ("weeklyInsurableEarnings", wie)]) := by
  unfold ruleFormula rule_EIA_19_2
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have h90 : 0 ≤ (amountMul ⟨90, 100⟩ wie).num := Int.mul_nonneg (by decide) hw
  have hmin : 0 ≤ (amountMin e (amountMul ⟨90, 100⟩ wie)).num := min_nonneg he h90
  have h50 : 0 ≤ (amountMul ⟨50, 100⟩ (amountMin e (amountMul ⟨90, 100⟩ wie))).num :=
    Int.mul_nonneg (by decide) hmin
  have hex : 0 ≤ (amountMax ⟨0, 1⟩ (amountSub e (amountMul ⟨90, 100⟩ wie))).num :=
    max_zero_nonneg _
  exact add_nonneg h50 hex

theorem workingWhileOnClaim_ge_half_tier (e wie : Amount) :
    ale (amountMul ⟨50, 100⟩ (amountMin e (amountMul ⟨90, 100⟩ wie)))
        (ruleFormula rule_EIA_19_2 [("earnings", e), ("weeklyInsurableEarnings", wie)]) := by
  unfold ruleFormula rule_EIA_19_2
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact le_add_right (max_zero_nonneg _)

theorem workingWhileOnClaim_ge_excess_tier {e wie : Amount}
    (he : Nonneg e) (hw : Nonneg wie) :
    ale (amountMax ⟨0, 1⟩ (amountSub e (amountMul ⟨90, 100⟩ wie)))
        (ruleFormula rule_EIA_19_2 [("earnings", e), ("weeklyInsurableEarnings", wie)]) := by
  unfold ruleFormula rule_EIA_19_2
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have h90 : 0 ≤ (amountMul ⟨90, 100⟩ wie).num := Int.mul_nonneg (by decide) hw
  have hmin : 0 ≤ (amountMin e (amountMul ⟨90, 100⟩ wie)).num := min_nonneg he h90
  have h50 : 0 ≤ (amountMul ⟨50, 100⟩ (amountMin e (amountMul ⟨90, 100⟩ wie))).num :=
    Int.mul_nonneg (by decide) hmin
  exact le_add_left h50

/-! ## 3. Waiting-Period Excluded Working Day Deduction (s. 20(1)) -/

theorem excludedDayDeduction_nonneg {rate days : Amount}
    (hr : Nonneg rate) (hd : Nonneg days) :
    ale ⟨0, 1⟩ (ruleFormula rule_EIA_20_1 [("weeklyBenefitRate", rate), ("excludedDays", days)]) := by
  unfold ruleFormula rule_EIA_20_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have h15 : 0 ≤ (amountMul ⟨1, 5⟩ rate).num := Int.mul_nonneg (by decide) hr
  exact mul_nonneg_left h15 hd

theorem excludedDayDeduction_monotone_days {rate d1 d2 : Amount}
    (hr : Nonneg rate) (h : ale d1 d2) :
    ale (ruleFormula rule_EIA_20_1 [("weeklyBenefitRate", rate), ("excludedDays", d1)])
        (ruleFormula rule_EIA_20_1 [("weeklyBenefitRate", rate), ("excludedDays", d2)]) := by
  unfold ruleFormula rule_EIA_20_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have h15 : 0 ≤ (amountMul ⟨1, 5⟩ rate).num := Int.mul_nonneg (by decide) hr
  exact mul_mono_right h15 h

end CaLaw.Rules.EiRegularBenefitsProperties
