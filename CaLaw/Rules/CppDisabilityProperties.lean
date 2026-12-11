/-
  CaLaw.Rules.CppDisabilityProperties — full-range mathematical properties
  of the typed formulas in CaLaw.Rules.CppDisability (block cpp-disability,
  Canada Pension Plan C-8 Part II ss. 42(2), 44, 56, 59, 59.2, 69-70.1,
  74-76).

  Kernel-checked proofs only (no axioms or unchecked escape hatches).
-/
import CaLaw.Rules
import CaLaw.Rules.CppDisability

namespace CaLaw.Rules.CppDisabilityProperties

open CaLaw.Rules
open CaLaw.Rules.CppDisability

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

private theorem half_le_self {x : Amount} (hx : 0 ≤ x.num) :
    ale (amountMul ⟨50, 100⟩ x) x := by
  unfold amountMul ale
  push_cast
  have h1 : 50 * x.num * (x.den : Int) = 50 * (x.num * (x.den : Int)) := by ac_rfl
  have h2 : x.num * (100 * (x.den : Int)) = 100 * (x.num * (x.den : Int)) := by ac_rfl
  rw [h1, h2]
  have hnn : 0 ≤ x.num * (x.den : Int) := Int.mul_nonneg hx (Int.natCast_nonneg x.den)
  omega

/-- Helper to evaluate a rule's formula. -/
private def ruleFormula (r : Rule) (env : List (String × Amount)) : Amount :=
  (r.formula.map (evalExpr env)).getD ⟨0, 1⟩

/-! ## 1. Late-Application Prorated Year's Basic Exemption (s. 44(2.1)) -/

theorem proratedYBE_nonneg {ybe m : Amount} (hy : Nonneg ybe) (hm : Nonneg m) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_44_2_1 [("ybe", ybe), ("nonExcludedMonths", m)]) := by
  unfold ruleFormula rule_CPP_44_2_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn : ("ybe" == "nonExcludedMonths") = false := by decide
  rw [hn]; simp only [Bool.false_eq_true, reduceIte]
  exact mul_nonneg_left hy (Int.mul_nonneg (by decide) hm)

theorem proratedYBE_monotone_months {ybe m1 m2 : Amount} (hy : Nonneg ybe) (h : ale m1 m2) :
    ale (ruleFormula rule_CPP_44_2_1 [("ybe", ybe), ("nonExcludedMonths", m1)])
        (ruleFormula rule_CPP_44_2_1 [("ybe", ybe), ("nonExcludedMonths", m2)]) := by
  unfold ruleFormula rule_CPP_44_2_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn : ("ybe" == "nonExcludedMonths") = false := by decide
  rw [hn]; simp only [Bool.false_eq_true, reduceIte]
  exact mul_mono_right hy (mul_mono_right (by decide) h)

/-! ## 2. Disability Pension Basic Monthly Amount (ss. 56(1), 56(2), 56(3)) -/

theorem disabilityPension_nonneg {f b a1 a2 : Amount}
    (hf : Nonneg f) (hb : Nonneg b) (h1 : Nonneg a1) (h2 : Nonneg a2) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_56_1 [
      ("flatRate", f), ("baseRet", b), ("firstAddRet", a1), ("secondAddRet", a2)
    ]) := by
  unfold ruleFormula rule_CPP_56_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have h12 : ("flatRate" == "baseRet") = false := by decide
  have h13 : ("flatRate" == "firstAddRet") = false := by decide
  have h14 : ("flatRate" == "secondAddRet") = false := by decide
  have h23 : ("baseRet" == "firstAddRet") = false := by decide
  have h24 : ("baseRet" == "secondAddRet") = false := by decide
  have h34 : ("firstAddRet" == "secondAddRet") = false := by decide
  rw [h12, h13, h14, h23, h24, h34]
  simp only [Bool.false_eq_true, reduceIte]
  have hsum : 0 ≤ (amountAdd (amountAdd b a1) a2).num := add_nonneg_num (add_nonneg_num hb h1) h2
  have h75 : 0 ≤ (amountMul ⟨75, 100⟩ (amountAdd (amountAdd b a1) a2)).num :=
    Int.mul_nonneg (by decide) hsum
  exact add_nonneg hf h75

theorem disabilityPension_ge_flatRate {f b a1 a2 : Amount}
    (hb : Nonneg b) (h1 : Nonneg a1) (h2 : Nonneg a2) :
    ale f (ruleFormula rule_CPP_56_1 [
      ("flatRate", f), ("baseRet", b), ("firstAddRet", a1), ("secondAddRet", a2)
    ]) := by
  unfold ruleFormula rule_CPP_56_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have h12 : ("flatRate" == "baseRet") = false := by decide
  have h13 : ("flatRate" == "firstAddRet") = false := by decide
  have h14 : ("flatRate" == "secondAddRet") = false := by decide
  have h23 : ("baseRet" == "firstAddRet") = false := by decide
  have h24 : ("baseRet" == "secondAddRet") = false := by decide
  have h34 : ("firstAddRet" == "secondAddRet") = false := by decide
  rw [h12, h13, h14, h23, h24, h34]
  simp only [Bool.false_eq_true, reduceIte]
  have hsum : 0 ≤ (amountAdd (amountAdd b a1) a2).num := add_nonneg_num (add_nonneg_num hb h1) h2
  exact le_add_right (Int.mul_nonneg (by decide) hsum)

theorem disabilityPension_monotone_flatRate {f1 f2 b a1 a2 : Amount} (h : ale f1 f2) :
    ale (ruleFormula rule_CPP_56_1 [
          ("flatRate", f1), ("baseRet", b), ("firstAddRet", a1), ("secondAddRet", a2)
        ])
        (ruleFormula rule_CPP_56_1 [
          ("flatRate", f2), ("baseRet", b), ("firstAddRet", a1), ("secondAddRet", a2)
        ]) := by
  unfold ruleFormula rule_CPP_56_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have h12 : ("flatRate" == "baseRet") = false := by decide
  have h13 : ("flatRate" == "firstAddRet") = false := by decide
  have h14 : ("flatRate" == "secondAddRet") = false := by decide
  have h23 : ("baseRet" == "firstAddRet") = false := by decide
  have h24 : ("baseRet" == "secondAddRet") = false := by decide
  have h34 : ("firstAddRet" == "secondAddRet") = false := by decide
  rw [h12, h13, h14, h23, h24, h34]
  simp only [Bool.false_eq_true, reduceIte]
  exact add_mono_left h

theorem flatRateIndex_nonneg {p r : Amount} (hp : Nonneg p) (hr : Nonneg r) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_56_2 [("priorFlatRate", p), ("indexRatio", r)]) := by
  unfold ruleFormula rule_CPP_56_2
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn : ("priorFlatRate" == "indexRatio") = false := by decide
  rw [hn]; simp only [Bool.false_eq_true, reduceIte]
  exact mul_nonneg_left hp hr

theorem basePortion_nonneg {a : Amount} (ha : Nonneg a) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_56_3 [("avgMonthlyPE", a)]) := by
  unfold ruleFormula rule_CPP_56_3
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact mul_nonneg_left (by decide) ha

theorem basePortion_monotone {a1 a2 : Amount} (h : ale a1 a2) :
    ale (ruleFormula rule_CPP_56_3 [("avgMonthlyPE", a1)])
        (ruleFormula rule_CPP_56_3 [("avgMonthlyPE", a2)]) := by
  unfold ruleFormula rule_CPP_56_3
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact mul_mono_right (by decide) h

/-! ## 3. Child's Benefit & PRDB (ss. 59(2), 59.2) -/

theorem partTimeChild_le_fullChild {full : Amount} (hf : Nonneg full) :
    ale (ruleFormula rule_CPP_59_2 [("fullChildBenefit", full)]) full := by
  unfold ruleFormula rule_CPP_59_2
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact half_le_self hf

theorem prdbIndex_nonneg {p r : Amount} (hp : Nonneg p) (hr : Nonneg r) :
    ale ⟨0, 1⟩ (ruleFormula rule_CPP_59p2 [("priorPrdb", p), ("indexRatio", r)]) := by
  unfold ruleFormula rule_CPP_59p2
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hn : ("priorPrdb" == "indexRatio") = false := by decide
  rw [hn]; simp only [Bool.false_eq_true, reduceIte]
  exact mul_nonneg_left hp hr

end CaLaw.Rules.CppDisabilityProperties
