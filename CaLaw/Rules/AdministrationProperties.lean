import CaLaw.Rules.Administration
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.AdministrationProperties: full-range properties of the
typed penalty formulas in the administration block (ITA ss. 162, 163(1.1))

Every property here is proved over the full input range (all `Amount`s
with positive denominators), with no sampling and kernel-checked proofs only.

1. **s. 162(1) late-filing penalty (`lateFilingPenalty`)**:
   - Monotone in `months` when `unpaidTax >= 0` (`lateFilingPenalty_monotone_months`).
   - Bounded above by `5% x unpaidTax + (1% x unpaidTax) x 12` when `unpaidTax >= 0`
     (`lateFilingPenalty_le_cap`).

2. **s. 162(2) repeated late-filing penalty (`repeatedLateFilingPenalty`)**:
   - Monotone in `months` when `unpaidTax >= 0` (`repeatedLateFilingPenalty_monotone_months`).
   - Bounded above by `10% x unpaidTax + (2% x unpaidTax) x 20` when `unpaidTax >= 0`
     (`repeatedLateFilingPenalty_le_cap`).

3. **s. 162(7) information return / duty failure penalty (`infoReturnPenalty`)**:
   - Always at least `$100` (`infoReturnPenalty_ge_100`).
   - Monotone in `days` (`infoReturnPenalty_monotone_days`).

4. **s. 163(1.1) repeated failure to report income penalty (`repeatedOmissionPenalty`)**:
   - Always at most `10% x unreported` (`repeatedOmissionPenalty_le_10pct`).
   - Always at most `50% x (understatedTax - withheldTax)` (`repeatedOmissionPenalty_le_half_diff`).
   - Monotone in `unreported` (`repeatedOmissionPenalty_monotone_unreported`),
     monotone in `understatedTax` (`repeatedOmissionPenalty_monotone_understated`),
     and antitone in `withheldTax` (`repeatedOmissionPenalty_antitone_withheld`).
-/

namespace CaLaw.Rules.Administration

open CaLaw.Rules

private theorem rate1_nonneg : ale (Amount.ofInt 0) (⟨1, 100⟩ : Amount) := by
  show (0 : Int) * (100 : Int) ≤ 1 * (1 : Int)
  decide

private theorem rate2_nonneg : ale (Amount.ofInt 0) (⟨2, 100⟩ : Amount) := by
  show (0 : Int) * (100 : Int) ≤ 2 * (1 : Int)
  decide

private theorem rate10_nonneg : ale (Amount.ofInt 0) (⟨10, 100⟩ : Amount) := by
  show (0 : Int) * (100 : Int) ≤ 10 * (1 : Int)
  decide

private theorem rate50_nonneg : ale (Amount.ofInt 0) (⟨5, 10⟩ : Amount) := by
  show (0 : Int) * (10 : Int) ≤ 5 * (1 : Int)
  decide

private theorem lit25_nonneg : ale (Amount.ofInt 0) (⟨25, 1⟩ : Amount) := by
  show (0 : Int) * (1 : Int) ≤ 25 * (1 : Int)
  decide

private theorem max_ge_left_admin {a b : Amount} : ale a (amountMax a b) := by
  unfold amountMax
  by_cases h : amountLe a b = true
  · rw [if_pos h]; exact (le_iff a b).mp h
  · rw [if_neg h]; exact ale_refl a

/-! ## 1. s. 162(1) Late-Filing Penalty -/

theorem lateFilingPenalty_monotone_months {t m1 m2 : Amount}
    (ht : ale (Amount.ofInt 0) t) (hm1 : Pos m1) (h : ale m1 m2) :
    ale (lateFilingPenalty t m1) (lateFilingPenalty t m2) := by
  unfold lateFilingPenalty ruleFormula rule_ITA_162_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact add_mono_right (mul_mono_right (mul_nonneg rate1_nonneg ht)
    (min_mono_left hm1 h))

theorem lateFilingPenalty_le_cap {t m : Amount}
    (ht : ale (Amount.ofInt 0) t) :
    ale (lateFilingPenalty t m)
      (amountAdd (amountMul ⟨5, 100⟩ t)
        (amountMul (amountMul ⟨1, 100⟩ t) ⟨12, 1⟩)) := by
  unfold lateFilingPenalty ruleFormula rule_ITA_162_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact add_mono_right (mul_mono_right (mul_nonneg rate1_nonneg ht) min_le_right)

/-! ## 2. s. 162(2) Repeated Late-Filing Penalty -/

theorem repeatedLateFilingPenalty_monotone_months {t m1 m2 : Amount}
    (ht : ale (Amount.ofInt 0) t) (hm1 : Pos m1) (h : ale m1 m2) :
    ale (repeatedLateFilingPenalty t m1) (repeatedLateFilingPenalty t m2) := by
  unfold repeatedLateFilingPenalty ruleFormula rule_ITA_162_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact add_mono_right (mul_mono_right (mul_nonneg rate2_nonneg ht)
    (min_mono_left hm1 h))

theorem repeatedLateFilingPenalty_le_cap {t m : Amount}
    (ht : ale (Amount.ofInt 0) t) :
    ale (repeatedLateFilingPenalty t m)
      (amountAdd (amountMul ⟨10, 100⟩ t)
        (amountMul (amountMul ⟨2, 100⟩ t) ⟨20, 1⟩)) := by
  unfold repeatedLateFilingPenalty ruleFormula rule_ITA_162_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact add_mono_right (mul_mono_right (mul_nonneg rate2_nonneg ht) min_le_right)

/-! ## 3. s. 162(7) Information Return / Duty Failure Penalty -/

theorem infoReturnPenalty_ge_100 (days : Amount) :
    ale ⟨100, 1⟩ (infoReturnPenalty days) := by
  unfold infoReturnPenalty ruleFormula rule_ITA_162_7
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact max_ge_left_admin

theorem infoReturnPenalty_monotone_days {d1 d2 : Amount}
    (hd1 : Pos d1) (hd2 : Pos d2) (h : ale d1 d2) :
    ale (infoReturnPenalty d1) (infoReturnPenalty d2) := by
  unfold infoReturnPenalty ruleFormula rule_ITA_162_7
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true, reduceIte]
  exact max_mono_right
    (pos_mul (by show 0 < 1; decide) (pos_min hd2 (by show 0 < 1; decide)))
    (mul_mono_right lit25_nonneg (min_mono_left hd1 h))

/-! ## 4. s. 163(1.1) Repeated Failure to Report Income Penalty -/

theorem repeatedOmissionPenalty_le_10pct (u a b : Amount) :
    ale (repeatedOmissionPenalty u a b) (amountMul ⟨10, 100⟩ u) := by
  unfold repeatedOmissionPenalty ruleFormula rule_ITA_163_1_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_left

theorem repeatedOmissionPenalty_le_half_diff (u a b : Amount) :
    ale (repeatedOmissionPenalty u a b) (amountMul ⟨5, 10⟩ (amountSub a b)) := by
  unfold repeatedOmissionPenalty ruleFormula rule_ITA_163_1_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_right

theorem repeatedOmissionPenalty_monotone_unreported {u1 u2 a b : Amount}
    (hu1 : Pos u1) (h : ale u1 u2) :
    ale (repeatedOmissionPenalty u1 a b) (repeatedOmissionPenalty u2 a b) := by
  unfold repeatedOmissionPenalty ruleFormula rule_ITA_163_1_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_mono_left (pos_mul (by show 0 < 100; decide) hu1)
    (mul_mono_right rate10_nonneg h)

theorem repeatedOmissionPenalty_monotone_understated {u a1 a2 b : Amount}
    (ha1 : Pos a1) (hb : Pos b) (h : ale a1 a2) :
    ale (repeatedOmissionPenalty u a1 b) (repeatedOmissionPenalty u a2 b) := by
  unfold repeatedOmissionPenalty ruleFormula rule_ITA_163_1_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_mono_right (pos_mul (by show 0 < 10; decide) (pos_sub ha1 hb))
    (mul_mono_right rate50_nonneg (sub_mono_left h))

theorem repeatedOmissionPenalty_antitone_withheld {u a b1 b2 : Amount}
    (ha : Pos a) (hb2 : Pos b2) (h : ale b1 b2) :
    ale (repeatedOmissionPenalty u a b2) (repeatedOmissionPenalty u a b1) := by
  unfold repeatedOmissionPenalty ruleFormula rule_ITA_163_1_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_mono_right (pos_mul (by show 0 < 10; decide) (pos_sub ha hb2))
    (mul_mono_right rate50_nonneg (sub_anti_right h))

end CaLaw.Rules.Administration
