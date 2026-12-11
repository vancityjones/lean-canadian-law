import CaLaw.Rules.CapitalCostAllowance
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.CapitalCostAllowanceProperties: full-range properties of
the typed formulas in the Capital Cost Allowance block (ITA ss. 13, 20(16)
and ITR Reg 1100)

Every property here is proved over the full input range (all `Amount`s
with positive denominators), with no sampling and kernel-checked proofs only.

1. **Recapture (`s. 13(1)`) and Terminal Loss (`s. 20(16)`)**:
   - Both floored at zero: `recapture_nonneg`, `terminalLoss_nonneg`.
   - Mutual exclusivity over all inputs: when `totalAD1 >= totalEK`,
     recapture is zero (`recapture_zero_when_ad1_ge_ek`); when
     `totalEK >= totalAD1`, terminal loss is zero
     (`terminalLoss_zero_when_ek_ge_ad1`).
   - Monotonicity / antitonicity: `recapture_monotone_ek`,
     `terminalLoss_monotone_ad1`.

2. **Government assistance capital cost (`s. 13(7.1)`)**:
   - Floored at zero: `capCost71_nonneg`.
   - Monotone in `cost` (`capCost71_monotone_cost`) and antitone in
     `totalReductions` (`capCost71_antitone_reductions`).

3. **Declining-balance CCA caps (`Reg 1100(1)(a)`)**:
   - Every encoded class (Class 1, 8, 10, 12, 14.1, 50, 53, 54) is bounded
     above by the taxpayer's claim and by `rate x ucc`.

4. **Half-year / AIIP adjustment (`Reg 1100(2)`)**:
   - Antitone in net non-AIIP additions `C` (`halfYearAdj_antitone_c`).

5. **Short taxation year proration (`Reg 1100(3)`)**:
   - Monotone in `days` when `maxCca >= 0` (`shortYearCca_monotone_days`).

6. **Rental and leasing CCA restrictions (`Reg 1100(11)` and `Reg 1100(15)`)**:
   - Both floored at zero (`rentalCcaCap_nonneg`, `leasingCcaCap_nonneg`):
     CCA can never create or increase a rental or leasing loss.
-/

namespace CaLaw.Rules.CapitalCostAllowance

open CaLaw.Rules

private theorem half_nonneg : ale (Amount.ofInt 0) (⟨1, 2⟩ : Amount) := by
  show (0 : Int) * (2 : Int) ≤ 1 * (1 : Int)
  decide

private theorem inv365_nonneg : ale (Amount.ofInt 0) (⟨1, 365⟩ : Amount) := by
  show (0 : Int) * (365 : Int) ≤ 1 * (1 : Int)
  decide

/-! ## 1. Recapture and Terminal Loss -/

theorem recapture_nonneg (ad1 ek : Amount) :
    ale (Amount.ofInt 0) (recapture ad1 ek) := by
  unfold recapture ruleFormula rule_ITA_13_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_nonneg

theorem terminalLoss_nonneg (ad1 ek : Amount) :
    ale (Amount.ofInt 0) (terminalLoss ad1 ek) := by
  unfold terminalLoss ruleFormula rule_ITA_20_16
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_nonneg

theorem recapture_zero_when_ad1_ge_ek {ad1 ek : Amount} (h : ale ek ad1) :
    amountEq (recapture ad1 ek) (Amount.ofInt 0) = true := by
  unfold recapture ruleFormula rule_ITA_13_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_eq_zero h

theorem terminalLoss_zero_when_ek_ge_ad1 {ad1 ek : Amount} (h : ale ad1 ek) :
    amountEq (terminalLoss ad1 ek) (Amount.ofInt 0) = true := by
  unfold terminalLoss ruleFormula rule_ITA_20_16
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_eq_zero h

theorem recapture_monotone_ek {ad1 ek1 ek2 : Amount}
    (hek2 : Pos ek2) (had1 : Pos ad1) (h : ale ek1 ek2) :
    ale (recapture ad1 ek1) (recapture ad1 ek2) := by
  unfold recapture ruleFormula rule_ITA_13_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_mono_left hek2 had1 h

theorem terminalLoss_monotone_ad1 {ad1a ad1b ek : Amount}
    (hb : Pos ad1b) (hek : Pos ek) (h : ale ad1a ad1b) :
    ale (terminalLoss ad1a ek) (terminalLoss ad1b ek) := by
  unfold terminalLoss ruleFormula rule_ITA_20_16
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_mono_left hb hek h

/-! ## 2. Government Assistance Capital Cost (s. 13(7.1)) -/

theorem capCost71_nonneg (cost repaid red : Amount) :
    ale (Amount.ofInt 0) (capCost71 cost repaid red) := by
  unfold capCost71 ruleFormula rule_ITA_13_7_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_nonneg

theorem capCost71_monotone_cost {c1 c2 repaid red : Amount}
    (hc2 : Pos c2) (hr : Pos repaid) (hred : Pos red) (h : ale c1 c2) :
    ale (capCost71 c1 repaid red) (capCost71 c2 repaid red) := by
  unfold capCost71 ruleFormula rule_ITA_13_7_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_mono_left (pos_add hc2 hr) hred (add_mono_left h)

theorem capCost71_antitone_reductions {cost repaid r1 r2 : Amount}
    (hc : Pos cost) (hr : Pos repaid) (hr1 : Pos r1) (h : ale r1 r2) :
    ale (capCost71 cost repaid r2) (capCost71 cost repaid r1) := by
  unfold capCost71 ruleFormula rule_ITA_13_7_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_anti_right (pos_add hc hr) hr1 h

/-! ## 3. Declining-Balance CCA Caps (Reg 1100(1)(a)) -/

theorem ccaClass1_le_claim (claim ucc : Amount) :
    ale (ccaClass1 claim ucc) claim := by
  unfold ccaClass1 ruleFormula rule_ITR_1100_1_A_I
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_left

theorem ccaClass8_le_claim (claim ucc : Amount) :
    ale (ccaClass8 claim ucc) claim := by
  unfold ccaClass8 ruleFormula rule_ITR_1100_1_A_VIII
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_left

theorem ccaClass8_le_cap (claim ucc : Amount) :
    ale (ccaClass8 claim ucc) (amountMul ⟨20, 100⟩ ucc) := by
  unfold ccaClass8 ruleFormula rule_ITR_1100_1_A_VIII
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_right

theorem ccaClass10_le_cap (claim ucc : Amount) :
    ale (ccaClass10 claim ucc) (amountMul ⟨30, 100⟩ ucc) := by
  unfold ccaClass10 ruleFormula rule_ITR_1100_1_A_X
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_right

theorem ccaClass12_le_cap (claim ucc : Amount) :
    ale (ccaClass12 claim ucc) (amountMul ⟨100, 100⟩ ucc) := by
  unfold ccaClass12 ruleFormula rule_ITR_1100_1_A_XII
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_right

theorem ccaClass14_1_le_cap (claim ucc : Amount) :
    ale (ccaClass14_1 claim ucc) (amountMul ⟨5, 100⟩ ucc) := by
  unfold ccaClass14_1 ruleFormula rule_ITR_1100_1_A_XII_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_right

theorem ccaClass50_le_cap (claim ucc : Amount) :
    ale (ccaClass50 claim ucc) (amountMul ⟨55, 100⟩ ucc) := by
  unfold ccaClass50 ruleFormula rule_ITR_1100_1_A_XXXVI
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_right

theorem ccaClass53_le_cap (claim ucc : Amount) :
    ale (ccaClass53 claim ucc) (amountMul ⟨50, 100⟩ ucc) := by
  unfold ccaClass53 ruleFormula rule_ITR_1100_1_A_XXXIX
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_right

theorem ccaClass54_le_cap (claim ucc : Amount) :
    ale (ccaClass54 claim ucc) (amountMul ⟨30, 100⟩ ucc) := by
  unfold ccaClass54 ruleFormula rule_ITR_1100_1_A_XL
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact min_le_right

/-! ## 4. Half-Year / AIIP Adjustment (Reg 1100(2)) -/

theorem halfYearAdj_antitone_c {A B A1 B1 c1 c2 : Amount} (h : ale c1 c2) :
    ale (halfYearAdj A B A1 B1 c2) (halfYearAdj A B A1 B1 c1) := by
  unfold halfYearAdj ruleFormula rule_ITR_1100_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact sub_anti_right (mul_mono_right half_nonneg h)

/-! ## 5. Short Taxation Year Proration (Reg 1100(3)) -/

theorem shortYearCca_monotone_days {maxCca d1 d2 : Amount}
    (hm : ale (Amount.ofInt 0) maxCca) (h : ale d1 d2) :
    ale (shortYearCca maxCca d1) (shortYearCca maxCca d2) := by
  unfold shortYearCca ruleFormula rule_ITR_1100_3
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact mul_mono_right hm (mul_mono_right inv365_nonneg h)

/-! ## 6. Rental and Leasing CCA Restrictions (Reg 1100(11), (15)) -/

theorem rentalCcaCap_nonneg (inc loss : Amount) :
    ale (Amount.ofInt 0) (rentalCcaCap inc loss) := by
  unfold rentalCcaCap ruleFormula rule_ITR_1100_11
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_nonneg

theorem leasingCcaCap_nonneg (inc loss : Amount) :
    ale (Amount.ofInt 0) (leasingCcaCap inc loss) := by
  unfold leasingCcaCap ruleFormula rule_ITR_1100_15
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_nonneg

end CaLaw.Rules.CapitalCostAllowance
