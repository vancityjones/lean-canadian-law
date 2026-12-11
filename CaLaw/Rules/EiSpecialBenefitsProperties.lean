/-
  CaLaw.Rules.EiSpecialBenefitsProperties — full-range mathematical properties
  of the typed formulas in CaLaw.Rules.EiSpecialBenefits (block
  ei-special-benefits, Employment Insurance Act E-5.6 ss. 12(3)-(4.1),
  21-24, and 153.1).

  Kernel-checked proofs only (no axioms or unchecked escape hatches).
-/
import CaLaw.Rules
import CaLaw.Rules.EiSpecialBenefits

namespace CaLaw.Rules.EiSpecialBenefitsProperties

open CaLaw.Rules
open CaLaw.Rules.EiSpecialBenefits

/-- Rational `<=` on `Amount` (assuming positive denominators). -/
private def ale (a b : Amount) : Prop :=
  a.num * (b.den : Int) ≤ b.num * (a.den : Int)

private def Nonneg (a : Amount) : Prop := 0 ≤ a.num

private def Pos (a : Amount) : Prop := 0 < a.den

private theorem min_le_left {a b : Amount} :
    ale (amountMin a b) a := by
  unfold amountMin amountLe ale
  split
  · exact Int.le_refl _
  · rename_i h
    simp only [decide_eq_true_eq] at h
    omega

private theorem min_le_right {a b : Amount} :
    ale (amountMin a b) b := by
  unfold amountMin amountLe ale
  split
  · rename_i h
    simp only [decide_eq_true_eq] at h
    exact h
  · exact Int.le_refl _

private theorem min_nonneg {a b : Amount} (ha : 0 ≤ a.num) (hb : 0 ≤ b.num) :
    ale ⟨0, 1⟩ (amountMin a b) := by
  unfold amountMin ale
  split
  · simp only [Int.zero_mul]
    exact Int.mul_nonneg ha (by decide)
  · simp only [Int.zero_mul]
    exact Int.mul_nonneg hb (by decide)

private theorem add_nonneg_num {a b : Amount} (ha : 0 ≤ a.num) (hb : 0 ≤ b.num) :
    0 ≤ (amountAdd a b).num := by
  unfold amountAdd
  exact Int.add_nonneg (Int.mul_nonneg ha (Int.natCast_nonneg b.den))
                       (Int.mul_nonneg hb (Int.natCast_nonneg a.den))

private theorem ale_trans {a b c : Amount} (hb : Pos b)
    (h1 : ale a b) (h2 : ale b c) : ale a c := by
  unfold ale Pos at *
  have hbd : (0 : Int) < (b.den : Int) := Int.natCast_pos.mpr hb
  have h1' : a.num * (b.den : Int) * (c.den : Int) ≤ b.num * (a.den : Int) * (c.den : Int) :=
    Int.mul_le_mul_of_nonneg_right h1 (Int.natCast_nonneg c.den)
  have h2' : b.num * (c.den : Int) * (a.den : Int) ≤ c.num * (b.den : Int) * (a.den : Int) :=
    Int.mul_le_mul_of_nonneg_right h2 (Int.natCast_nonneg a.den)
  have heq : b.num * (a.den : Int) * (c.den : Int) = b.num * (c.den : Int) * (a.den : Int) := by
    ac_rfl
  have hcomb : (b.den : Int) * (a.num * (c.den : Int)) ≤ (b.den : Int) * (c.num * (a.den : Int)) := by
    have ha : (b.den : Int) * (a.num * (c.den : Int)) = a.num * (b.den : Int) * (c.den : Int) := by ac_rfl
    have hc : (b.den : Int) * (c.num * (a.den : Int)) = c.num * (b.den : Int) * (a.den : Int) := by ac_rfl
    rw [ha, hc]
    exact Int.le_trans h1' (heq ▸ h2')
  exact Int.le_of_mul_le_mul_left hcomb hbd

private theorem add_zero_le_right {a c : Amount} (h : ale a c) :
    ale (amountAdd a ⟨0, 1⟩) c := by
  unfold amountAdd ale at *
  simp only [Int.zero_mul, Int.add_zero, Nat.mul_one]
  push_cast
  simp only [Int.mul_one]
  exact h

private theorem pos_min {a b : Amount} (ha : Pos a) (hb : Pos b) :
    Pos (amountMin a b) := by
  unfold amountMin Pos at *
  split
  · exact ha
  · exact hb

/-- Helper to evaluate a rule's formula. -/
private def ruleFormula (r : Rule) (env : List (String × Amount)) : Amount :=
  (r.formula.map (evalExpr env)).getD ⟨0, 1⟩

/-! ## 1. Standard & Extended Shared Parental Weeks (s. 23(4)) -/

theorem stdParentalShared_le_40 (p1 p2 : Amount) :
    ale (ruleFormula rule_EIA_23_4_STD [("parent1Weeks", p1), ("parent2Weeks", p2)]) ⟨40, 1⟩ := by
  unfold ruleFormula rule_EIA_23_4_STD
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_le_right

/-- A single standard parental claimant (p2 = 0) can never exceed 35 weeks
    (the 5-week sharing bonus requires a second claimant). -/
theorem stdParentalShared_single_parent_le_35 {p1 : Amount} (hp1 : Pos p1) :
    ale (ruleFormula rule_EIA_23_4_STD [("parent1Weeks", p1), ("parent2Weeks", ⟨0, 1⟩)]) ⟨35, 1⟩ := by
  unfold ruleFormula rule_EIA_23_4_STD
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hne : ("parent1Weeks" == "parent2Weeks") = false := by decide
  rw [hne]
  simp only [Bool.false_eq_true, reduceIte]
  have hz : amountMin ⟨0, 1⟩ ⟨35, 1⟩ = ⟨0, 1⟩ := by decide
  rw [hz]
  have hpos : Pos (amountAdd (amountMin p1 ⟨35, 1⟩) ⟨0, 1⟩) := by
    unfold amountAdd Pos
    exact Nat.mul_pos (pos_min hp1 (by unfold Pos; decide)) (by decide)
  exact ale_trans hpos min_le_left (add_zero_le_right min_le_right)

theorem extParentalShared_le_69 (p1 p2 : Amount) :
    ale (ruleFormula rule_EIA_23_4_EXT [("parent1Weeks", p1), ("parent2Weeks", p2)]) ⟨69, 1⟩ := by
  unfold ruleFormula rule_EIA_23_4_EXT
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_le_right

/-- A single extended parental claimant (p2 = 0) can never exceed 61 weeks
    (the 8-week sharing bonus requires a second claimant). -/
theorem extParentalShared_single_parent_le_61 {p1 : Amount} (hp1 : Pos p1) :
    ale (ruleFormula rule_EIA_23_4_EXT [("parent1Weeks", p1), ("parent2Weeks", ⟨0, 1⟩)]) ⟨61, 1⟩ := by
  unfold ruleFormula rule_EIA_23_4_EXT
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hne : ("parent1Weeks" == "parent2Weeks") = false := by decide
  rw [hne]
  simp only [Bool.false_eq_true, reduceIte]
  have hz : amountMin ⟨0, 1⟩ ⟨61, 1⟩ = ⟨0, 1⟩ := by decide
  rw [hz]
  have hpos : Pos (amountAdd (amountMin p1 ⟨61, 1⟩) ⟨0, 1⟩) := by
    unfold amountAdd Pos
    exact Nat.mul_pos (pos_min hp1 (by unfold Pos; decide)) (by decide)
  exact ale_trans hpos min_le_left (add_zero_le_right min_le_right)

/-! ## 2. Compassionate Care & Family Caregiver Shared Caps (ss. 23.1(8), 23.2(8), 23.3(6)) -/

theorem compassionateCareShared_le_26 (c1 c2 : Amount) :
    ale (ruleFormula rule_EIA_23_1_8 [("claimant1Weeks", c1), ("claimant2Weeks", c2)]) ⟨26, 1⟩ := by
  unfold ruleFormula rule_EIA_23_1_8
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_le_right

theorem compassionateCareShared_nonneg {c1 c2 : Amount} (h1 : Nonneg c1) (h2 : Nonneg c2) :
    ale ⟨0, 1⟩ (ruleFormula rule_EIA_23_1_8 [("claimant1Weeks", c1), ("claimant2Weeks", c2)]) := by
  unfold ruleFormula rule_EIA_23_1_8
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_nonneg (add_nonneg_num h1 h2) (by decide)

theorem criticallyIllChildShared_le_35 (c1 c2 : Amount) :
    ale (ruleFormula rule_EIA_23_2_8 [("claimant1Weeks", c1), ("claimant2Weeks", c2)]) ⟨35, 1⟩ := by
  unfold ruleFormula rule_EIA_23_2_8
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_le_right

theorem criticallyIllChildShared_nonneg {c1 c2 : Amount} (h1 : Nonneg c1) (h2 : Nonneg c2) :
    ale ⟨0, 1⟩ (ruleFormula rule_EIA_23_2_8 [("claimant1Weeks", c1), ("claimant2Weeks", c2)]) := by
  unfold ruleFormula rule_EIA_23_2_8
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_nonneg (add_nonneg_num h1 h2) (by decide)

theorem criticallyIllAdultShared_le_15 (c1 c2 : Amount) :
    ale (ruleFormula rule_EIA_23_3_6 [("claimant1Weeks", c1), ("claimant2Weeks", c2)]) ⟨15, 1⟩ := by
  unfold ruleFormula rule_EIA_23_3_6
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_le_right

theorem criticallyIllAdultShared_nonneg {c1 c2 : Amount} (h1 : Nonneg c1) (h2 : Nonneg c2) :
    ale ⟨0, 1⟩ (ruleFormula rule_EIA_23_3_6 [("claimant1Weeks", c1), ("claimant2Weeks", c2)]) := by
  unfold ruleFormula rule_EIA_23_3_6
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_nonneg (add_nonneg_num h1 h2) (by decide)

end CaLaw.Rules.EiSpecialBenefitsProperties
