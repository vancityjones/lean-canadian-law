/-
  CaLaw.Rules.InternationalProperties — full-range mathematical properties
  of the typed formulas in CaLaw.Rules.International (block ita-international,
  Income Tax Act I-3.3: Part XIII ss. 212-218.3 and Foreign Affiliates
  ss. 90-95, 113).

  Kernel-checked proofs only (no axioms or unchecked escape hatches).
-/
import CaLaw.Rules
import CaLaw.Rules.International

namespace CaLaw.Rules.InternationalProperties

open CaLaw.Rules
open CaLaw.Rules.International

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

private theorem max_ge_left {a b : Amount} :
    ale a (amountMax a b) := by
  unfold amountMax amountLe ale
  split
  · rename_i h
    simp only [decide_eq_true_eq] at h
    exact h
  · exact Int.le_refl _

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

private theorem rate_le_rate {r1 r2 x : Amount}
    (hx : 0 ≤ x.num) (hr : ale r1 r2) :
    ale (amountMul r1 x) (amountMul r2 x) := by
  unfold amountMul ale at *
  have hxden : (0 : Int) ≤ (x.den : Int) := Int.natCast_nonneg x.den
  have h1 : r1.num * x.num * ((r2.den * x.den : Nat) : Int)
          = (x.num * (x.den : Int)) * (r1.num * (r2.den : Int)) := by
    push_cast; ac_rfl
  have h2 : r2.num * x.num * ((r1.den * x.den : Nat) : Int)
          = (x.num * (x.den : Int)) * (r2.num * (r1.den : Int)) := by
    push_cast; ac_rfl
  rw [h1, h2]
  exact Int.mul_le_mul_of_nonneg_left hr (Int.mul_nonneg hx hxden)

private theorem add_mono_right {a b c : Amount} (h : ale b c) :
    ale (amountAdd a b) (amountAdd a c) := by
  unfold amountAdd ale at *
  have hden : (0 : Int) ≤ (a.den : Int) * (a.den : Int) :=
    Int.mul_nonneg (Int.natCast_nonneg a.den) (Int.natCast_nonneg a.den)
  have h1 : (a.num * (b.den : Int) + b.num * (a.den : Int)) * ((a.den * c.den : Nat) : Int)
          = a.num * (a.den : Int) * (b.den : Int) * (c.den : Int)
            + ((a.den : Int) * (a.den : Int)) * (b.num * (c.den : Int)) := by
    push_cast; rw [Int.add_mul]; congr 1 <;> ac_rfl
  have h2 : (a.num * (c.den : Int) + c.num * (a.den : Int)) * ((a.den * b.den : Nat) : Int)
          = a.num * (a.den : Int) * (b.den : Int) * (c.den : Int)
            + ((a.den : Int) * (a.den : Int)) * (c.num * (b.den : Int)) := by
    push_cast; rw [Int.add_mul]; congr 1 <;> ac_rfl
  rw [h1, h2]
  exact Int.add_le_add_left (Int.mul_le_mul_of_nonneg_left h hden) _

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

private theorem half_plus_half_le (d : Amount) :
    ale (amountAdd (amountMul ⟨1, 2⟩ d) (amountMul ⟨1, 2⟩ d)) d := by
  unfold amountAdd amountMul ale
  apply Int.le_of_eq
  push_cast
  simp only [Int.one_mul]
  have h2 : (2 : Int) * (2 : Int) = 4 := by decide
  have h1 : (d.num * (2 * (d.den : Int)) + d.num * (2 * (d.den : Int))) * (d.den : Int)
          = (2 + 2) * (d.num * (d.den : Int) * (d.den : Int)) := by
    rw [Int.add_mul, Int.add_mul]
    congr 1 <;> ac_rfl
  have h3 : d.num * (2 * (d.den : Int) * (2 * (d.den : Int)))
          = (2 * 2) * (d.num * (d.den : Int) * (d.den : Int)) := by
    ac_rfl
  rw [h1, h3]
  have h4 : (2 : Int) + 2 = 2 * 2 := by decide
  rw [h4]

/-- Helper to evaluate a rule's formula. -/
private def ruleFormula (r : Rule) (env : List (String × Amount)) : Amount :=
  (r.formula.map (evalExpr env)).getD ⟨0, 1⟩

/-! ## 1. Part XIII Withholding Rates (ss. 212(1), 212(2), 212(5.1), 218.3(2)) -/

theorem partXIII_212_1_nonneg {a : Amount} (ha : Nonneg a) :
    ale ⟨0, 1⟩ (ruleFormula rule_ITA_212_1 [("amount", a)]) := by
  unfold ruleFormula rule_ITA_212_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact mul_nonneg_left (by decide) ha

theorem partXIII_212_1_monotone {a1 a2 : Amount} (h : ale a1 a2) :
    ale (ruleFormula rule_ITA_212_1 [("amount", a1)])
        (ruleFormula rule_ITA_212_1 [("amount", a2)]) := by
  unfold ruleFormula rule_ITA_212_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact mul_mono_right (by decide) h

theorem partXIII_212_2_nonneg {d : Amount} (hd : Nonneg d) :
    ale ⟨0, 1⟩ (ruleFormula rule_ITA_212_2 [("dividend", d)]) := by
  unfold ruleFormula rule_ITA_212_2
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact mul_nonneg_left (by decide) hd

theorem actingServices_23pct_le_25pct {a : Amount} (ha : Nonneg a) :
    ale (ruleFormula rule_ITA_212_5_1 [("amount", a)])
        (ruleFormula rule_ITA_212_1 [("amount", a)]) := by
  unfold ruleFormula rule_ITA_212_5_1 rule_ITA_212_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact rate_le_rate ha (by unfold ale; decide)

theorem partXIII2_15pct_le_25pct {a : Amount} (ha : Nonneg a) :
    ale (ruleFormula rule_ITA_218_3_2 [("assessableDistribution", a)])
        (ruleFormula rule_ITA_212_1 [("amount", a)]) := by
  unfold ruleFormula rule_ITA_218_3_2 rule_ITA_212_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact rate_le_rate ha (by unfold ale; decide)

/-! ## 2. Cross-Border Surplus Stripping Deemed Dividend (s. 212.1(1.1)) -/

theorem surplusStrip_deemedDividend_nonneg (fmv puc : Amount) :
    ale ⟨0, 1⟩ (ruleFormula rule_ITA_212_1_1_1 [("nonShareFmv", fmv), ("subjectPuc", puc)]) := by
  unfold ruleFormula rule_ITA_212_1_1_1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact max_ge_left

/-! ## 3. Foreign Accrual Tax & Previously Taxed FAPI Deductions (ss. 91(4), 91(5)) -/

theorem fatDeduction_le_grossedUpFat (fat rtf inc prior : Amount) :
    ale (ruleFormula rule_ITA_91_4 [
          ("unclaimedFat", fat), ("rtf", rtf),
          ("incomeAmount", inc), ("priorDeducted", prior)
        ])
        (amountMul fat rtf) := by
  unfold ruleFormula rule_ITA_91_4
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_le_left

theorem fatDeduction_le_remainingFapi (fat rtf inc prior : Amount) :
    ale (ruleFormula rule_ITA_91_4 [
          ("unclaimedFat", fat), ("rtf", rtf),
          ("incomeAmount", inc), ("priorDeducted", prior)
        ])
        (amountMax ⟨0, 1⟩ (amountSub inc prior)) := by
  unfold ruleFormula rule_ITA_91_4
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_le_right

theorem fapiDividendDeduction_le_acbPool (div d113b adds deds : Amount) :
    ale (ruleFormula rule_ITA_91_5 [
          ("taxableSurplusDividend", div), ("s113bDeduction", d113b),
          ("acbAdditions", adds), ("acbDeductions", deds)
        ])
        (amountMax ⟨0, 1⟩ (amountSub adds deds)) := by
  unfold ruleFormula rule_ITA_91_5
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_le_right

/-! ## 4. Foreign Affiliate Dividend Deductions (ss. 113(1)(a.1), 113(1)(b)) -/

theorem taxableSurplusUftDeduction_le_dividend (uft rtf div : Amount) :
    ale (ruleFormula rule_ITA_113_1_B [
          ("uft", uft), ("rtf", rtf), ("taxableSurplusDiv", div)
        ])
        div := by
  unfold ruleFormula rule_ITA_113_1_B
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact min_le_right

theorem hybridSurplusDeduction_le_dividend {div : Amount} (hd : Pos div)
    (uft nbit rtf : Amount) :
    ale (ruleFormula rule_ITA_113_1_A1 [
          ("hybridSurplusDiv", div), ("hybridUft", uft),
          ("hybridNbit", nbit), ("rtf", rtf)
        ])
        div := by
  unfold ruleFormula rule_ITA_113_1_A1
  simp only [Option.map, Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  have hpos : Pos (amountAdd (amountMul ⟨1, 2⟩ div) (amountMul ⟨1, 2⟩ div)) := by
    unfold amountAdd amountMul Pos
    exact Nat.mul_pos (Nat.mul_pos (by decide) hd) (Nat.mul_pos (by decide) hd)
  exact ale_trans hpos (add_mono_right min_le_right) (half_plus_half_le div)

end CaLaw.Rules.InternationalProperties
