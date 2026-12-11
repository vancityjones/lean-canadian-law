/-
  CaLaw.Rules.CppRetirementProperties — full-range mathematical properties
  of the typed formulas in CaLaw.Rules.CppRetirement (block cpp-retirement,
  Canada Pension Plan C-8 Part II ss. 44-68).

  Kernel-checked proofs only (no axioms or unchecked escape hatches).
-/
import CaLaw.Rules
import CaLaw.Rules.CppRetirement

namespace CaLaw.Rules.CppRetirementProperties

open CaLaw.Rules
open CaLaw.Rules.CppRetirement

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

private theorem add_nonneg_num {a b : Amount} (ha : 0 ≤ a.num) (hb : 0 ≤ b.num) :
    0 ≤ (amountAdd a b).num := by
  unfold amountAdd
  exact Int.add_nonneg (Int.mul_nonneg ha (Int.natCast_nonneg b.den))
                       (Int.mul_nonneg hb (Int.natCast_nonneg a.den))

private theorem add_nonneg {a b : Amount} (ha : 0 ≤ a.num) (hb : 0 ≤ b.num) :
    ale ⟨0, 1⟩ (amountAdd a b) := by
  unfold ale
  simp only [Int.zero_mul]
  exact Int.mul_nonneg (add_nonneg_num ha hb) (by decide)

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

private theorem add_mono_left {a b c : Amount} (h : ale a b) :
    ale (amountAdd a c) (amountAdd b c) := by
  unfold amountAdd ale at *
  have hden : (0 : Int) ≤ (c.den : Int) * (c.den : Int) :=
    Int.mul_nonneg (Int.natCast_nonneg c.den) (Int.natCast_nonneg c.den)
  have h1 : (a.num * (c.den : Int) + c.num * (a.den : Int)) * ((b.den * c.den : Nat) : Int)
          = ((c.den : Int) * (c.den : Int)) * (a.num * (b.den : Int))
            + c.num * (c.den : Int) * (a.den : Int) * (b.den : Int) := by
    push_cast; rw [Int.add_mul]; congr 1 <;> ac_rfl
  have h2 : (b.num * (c.den : Int) + c.num * (b.den : Int)) * ((a.den * c.den : Nat) : Int)
          = ((c.den : Int) * (c.den : Int)) * (b.num * (a.den : Int))
            + c.num * (c.den : Int) * (a.den : Int) * (b.den : Int) := by
    push_cast; rw [Int.add_mul]; congr 1 <;> ac_rfl
  rw [h1, h2]
  exact Int.add_le_add_right (Int.mul_le_mul_of_nonneg_left h hden) _

/-- Helper to evaluate a rule's formula. -/
private def ruleFormula (r : Rule) (env : List (String × Amount)) : Amount :=
  (r.formula.map (evalExpr env)).getD ⟨0, 1⟩

/-! ## 1. Basic Monthly Retirement Pension (s. 46(1)) -/

theorem basicRetirementPension_nonneg {b a1 a2 : Amount}
    (hb : Nonneg b) (h1 : Nonneg a1) (h2 : Nonneg a2) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_46_1 [
      ("avgMonthlyPE", b), ("firstAddMonthlyPE", a1), ("secondAddMonthlyPE", a2)
    ]) := by
  unfold ruleFormula rule_CPP_46_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn1 : ("avgMonthlyPE" == "firstAddMonthlyPE") = false := by decide
  have hn2 : ("avgMonthlyPE" == "secondAddMonthlyPE") = false := by decide
  have hn3 : ("firstAddMonthlyPE" == "secondAddMonthlyPE") = false := by decide
  rw [hn1, hn2, hn3]
  simp only [Bool.false_eq_true, reduceIte]
  have hbase : 0 ≤ (amountMul ⟨25, 100⟩ b).num := Int.mul_nonneg (by decide) hb
  have ha1 : 0 ≤ (amountMul ⟨833, 10000⟩ a1).num := Int.mul_nonneg (by decide) h1
  have ha2 : 0 ≤ (amountMul ⟨3333, 10000⟩ a2).num := Int.mul_nonneg (by decide) h2
  exact add_nonneg (add_nonneg_num hbase ha1) ha2

theorem basicRetirementPension_monotone_base {b1 b2 a1 a2 : Amount} (h : ale b1 b2) :
    ale (ruleFormula rule_CPP_46_1 [
          ("avgMonthlyPE", b1), ("firstAddMonthlyPE", a1), ("secondAddMonthlyPE", a2)
        ])
        (ruleFormula rule_CPP_46_1 [
          ("avgMonthlyPE", b2), ("firstAddMonthlyPE", a1), ("secondAddMonthlyPE", a2)
        ]) := by
  unfold ruleFormula rule_CPP_46_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn1 : ("avgMonthlyPE" == "firstAddMonthlyPE") = false := by decide
  have hn2 : ("avgMonthlyPE" == "secondAddMonthlyPE") = false := by decide
  have hn3 : ("firstAddMonthlyPE" == "secondAddMonthlyPE") = false := by decide
  rw [hn1, hn2, hn3]
  simp only [Bool.false_eq_true, reduceIte]
  exact add_mono_left (add_mono_left (mul_mono_right (by decide) h))

theorem basicRetirementPension_ge_base_plus_tier1 {b a1 a2 : Amount} (h2 : Nonneg a2) :
    ale (amountAdd (amountMul ⟨25, 100⟩ b) (amountMul ⟨833, 10000⟩ a1))
        (ruleFormula rule_CPP_46_1 [
          ("avgMonthlyPE", b), ("firstAddMonthlyPE", a1), ("secondAddMonthlyPE", a2)
        ]) := by
  unfold ruleFormula rule_CPP_46_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn1 : ("avgMonthlyPE" == "firstAddMonthlyPE") = false := by decide
  have hn2 : ("avgMonthlyPE" == "secondAddMonthlyPE") = false := by decide
  have hn3 : ("firstAddMonthlyPE" == "secondAddMonthlyPE") = false := by decide
  rw [hn1, hn2, hn3]
  simp only [Bool.false_eq_true, reduceIte]
  exact le_add_right (Int.mul_nonneg (by decide) h2)

/-! ## 2. Annual Indexation (s. 45(2)) & Actuarial Adjustment (s. 46(3.1)) -/

theorem indexAdjustment_nonneg {p r : Amount} (hp : Nonneg p) (hr : Nonneg r) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_45_2 [("priorMonthlyAmount", p), ("indexRatio", r)]) := by
  unfold ruleFormula rule_CPP_45_2
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn : ("priorMonthlyAmount" == "indexRatio") = false := by decide
  rw [hn]; simp only [Bool.false_eq_true, reduceIte]
  exact mul_nonneg_left hp hr

theorem indexAdjustment_monotone_ratio {p r1 r2 : Amount} (hp : Nonneg p) (h : ale r1 r2) :
    ale (ruleFormula rule_CPP_45_2 [("priorMonthlyAmount", p), ("indexRatio", r1)])
        (ruleFormula rule_CPP_45_2 [("priorMonthlyAmount", p), ("indexRatio", r2)]) := by
  unfold ruleFormula rule_CPP_45_2
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn : ("priorMonthlyAmount" == "indexRatio") = false := by decide
  rw [hn]; simp only [Bool.false_eq_true, reduceIte]
  exact mul_mono_right hp h

theorem actuarialAdjustment_nonneg {b f : Amount} (hb : Nonneg b) (hf : Nonneg f) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_46_3_1 [("basicMonthlyAmount", b), ("adjustmentFactor", f)]) := by
  unfold ruleFormula rule_CPP_46_3_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn : ("basicMonthlyAmount" == "adjustmentFactor") = false := by decide
  rw [hn]; simp only [Bool.false_eq_true, reduceIte]
  exact mul_nonneg_left hb hf

theorem actuarialAdjustment_monotone_factor {b f1 f2 : Amount} (hb : Nonneg b) (h : ale f1 f2) :
    ale (ruleFormula rule_CPP_46_3_1 [("basicMonthlyAmount", b), ("adjustmentFactor", f1)])
        (ruleFormula rule_CPP_46_3_1 [("basicMonthlyAmount", b), ("adjustmentFactor", f2)]) := by
  unfold ruleFormula rule_CPP_46_3_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn : ("basicMonthlyAmount" == "adjustmentFactor") = false := by decide
  rw [hn]; simp only [Bool.false_eq_true, reduceIte]
  exact mul_mono_right hb h

/-! ## 3. Enhanced CPP Monthly Pensionable Earnings (ss. 48.1, 48.2, 51(1)) -/

theorem firstAdditionalMonthlyPE_nonneg {t : Amount} (ht : Nonneg t) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_48p1 [("best480FirstAddPE", t)]) := by
  unfold ruleFormula rule_CPP_48p1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact mul_nonneg_left (by decide) ht

theorem secondAdditionalMonthlyPE_nonneg {t : Amount} (ht : Nonneg t) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_48p2 [("best480SecondAddPE", t)]) := by
  unfold ruleFormula rule_CPP_48p2
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact mul_nonneg_left (by decide) ht

theorem monthlyPE_nonneg {e r : Amount} (he : Nonneg e) (hr : Nonneg r) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_51_1 [("deemedEarnings", e), ("ympeRatio", r)]) := by
  unfold ruleFormula rule_CPP_51_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn : ("deemedEarnings" == "ympeRatio") = false := by decide
  rw [hn]; simp only [Bool.false_eq_true, reduceIte]
  exact mul_nonneg_left he hr

end CaLaw.Rules.CppRetirementProperties
