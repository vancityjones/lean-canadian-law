import CaLaw.Rules.AntiAvoidance
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.AntiAvoidanceProperties: full-range properties of the
typed formulas in the anti-avoidance block (ITA ss. 245(5.1), 69(1.2), 74.4(2))

Every property here is proved over the full input range (all `Amount`s
with positive denominators), with no sampling and kernel-checked proofs only.

1. **s. 245(5.1) GAAR penalty (`gaarPenalty`)**:
   - Monotone in `a` (denied tax payable increase): `gaarPenalty_monotone_a`.
   - Monotone in `b` (denied deemed-paid Part I credits): `gaarPenalty_monotone_b`.
   - Antitone in `c` (s. 163(2) penalty offset): `gaarPenalty_antitone_c`.
   - Note on floor: s. 245(5.1) states `(A + B) x 25% - C` without an
     in-subsection floor phrase; s. 257 (negative formula amounts deemed nil)
     is outside this block (named gap), so `gaarPenalty` is not floored at
     zero inside `s. 245(5.1)`.

2. **s. 69(1.2) deemed proceeds (`deemedProceeds6912`)**:
   - Always at least actual proceeds (`deemedProceeds6912_ge_proceeds`) and
     at least unencumbered FMV (`deemedProceeds6912_ge_fmv`).
   - Monotone in `proceeds` (`deemedProceeds6912_monotone_proceeds`) and
     in `fmv` (`deemedProceeds6912_monotone_fmv`).

3. **s. 74.4(2) corporate attribution deemed interest (`corpAttribInterest`)**:
   - Floored at zero for all inputs (`corpAttribInterest_nonneg`).
   - Monotone in `prescribedInterest` (`corpAttribInterest_monotone_prescribed`).
   - Antitone in `interestReceived` (`corpAttribInterest_antitone_interest`),
     `dividendsIncluded` (`corpAttribInterest_antitone_dividends`), and
     `splitIncomeDividends` (`corpAttribInterest_antitone_split`).
-/

namespace CaLaw.Rules.AntiAvoidance

open CaLaw.Rules

/-! ## Small helper lemmas for `amountMax` and the 25% rate -/

private theorem rate25_nonneg : ale (Amount.ofInt 0) (⟨25, 100⟩ : Amount) := by
  show (0 : Int) * (100 : Int) ≤ 25 * (1 : Int)
  decide

private theorem max_ge_left {a b : Amount} : ale a (amountMax a b) := by
  unfold amountMax
  by_cases h : amountLe a b = true
  · rw [if_pos h]; exact (le_iff a b).mp h
  · rw [if_neg h]; exact ale_refl a

private theorem max_ge_right {a b : Amount} : ale b (amountMax a b) := by
  unfold amountMax
  by_cases h : amountLe a b = true
  · rw [if_pos h]; exact ale_refl b
  · rw [if_neg h]
    have hnot : ¬ ale a b := fun ha => h ((le_iff a b).mpr ha)
    exact Int.le_of_lt (lt_of_not_ale hnot)

private theorem max_mono_left {a1 a2 b : Amount} (ha2 : Pos a2)
    (h : ale a1 a2) : ale (amountMax a1 b) (amountMax a2 b) := by
  unfold amountMax
  by_cases h1 : amountLe a1 b = true
  · rw [if_pos h1]
    by_cases h2 : amountLe a2 b = true
    · rw [if_pos h2]; exact ale_refl b
    · rw [if_neg h2]
      have hnot : ¬ ale a2 b := fun ha => h2 ((le_iff a2 b).mpr ha)
      exact Int.le_of_lt (lt_of_not_ale hnot)
  · rw [if_neg h1]
    by_cases h2 : amountLe a2 b = true
    · rw [if_pos h2]
      exact ale_trans ha2 h ((le_iff a2 b).mp h2)
    · rw [if_neg h2]
      exact h

/-! ## 1. s. 245(5.1) GAAR penalty -/

theorem gaarPenalty_monotone_a {a1 a2 b c : Amount} (h : ale a1 a2) :
    ale (gaarPenalty a1 b c) (gaarPenalty a2 b c) := by
  unfold gaarPenalty ruleFormula rule_ITA_245_5_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact sub_mono_left (mul_mono_right rate25_nonneg (add_mono_left h))

theorem gaarPenalty_monotone_b {a b1 b2 c : Amount} (h : ale b1 b2) :
    ale (gaarPenalty a b1 c) (gaarPenalty a b2 c) := by
  unfold gaarPenalty ruleFormula rule_ITA_245_5_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact sub_mono_left (mul_mono_right rate25_nonneg (add_mono_right h))

theorem gaarPenalty_antitone_c {a b c1 c2 : Amount} (h : ale c1 c2) :
    ale (gaarPenalty a b c2) (gaarPenalty a b c1) := by
  unfold gaarPenalty ruleFormula rule_ITA_245_5_1
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact sub_anti_right h

/-! ## 2. s. 69(1.2) deemed proceeds -/

theorem deemedProceeds6912_ge_proceeds (proceeds fmv : Amount) :
    ale proceeds (deemedProceeds6912 proceeds fmv) := by
  unfold deemedProceeds6912 ruleFormula rule_ITA_69_1_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact max_ge_left

theorem deemedProceeds6912_ge_fmv (proceeds fmv : Amount) :
    ale fmv (deemedProceeds6912 proceeds fmv) := by
  unfold deemedProceeds6912 ruleFormula rule_ITA_69_1_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact max_ge_right

theorem deemedProceeds6912_monotone_proceeds {p1 p2 fmv : Amount}
    (hp2 : Pos p2) (h : ale p1 p2) :
    ale (deemedProceeds6912 p1 fmv) (deemedProceeds6912 p2 fmv) := by
  unfold deemedProceeds6912 ruleFormula rule_ITA_69_1_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact max_mono_left hp2 h

theorem deemedProceeds6912_monotone_fmv {proceeds f1 f2 : Amount}
    (hf2 : Pos f2) (h : ale f1 f2) :
    ale (deemedProceeds6912 proceeds f1) (deemedProceeds6912 proceeds f2) := by
  unfold deemedProceeds6912 ruleFormula rule_ITA_69_1_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact max_mono_right hf2 h

/-! ## 3. s. 74.4(2) corporate attribution deemed interest -/

theorem corpAttribInterest_nonneg (p i d s : Amount) :
    ale (Amount.ofInt 0) (corpAttribInterest p i d s) := by
  unfold corpAttribInterest ruleFormula rule_ITA_74_4_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_nonneg

theorem corpAttribInterest_monotone_prescribed {p1 p2 i d s : Amount}
    (hp2 : Pos p2) (hi : Pos i) (hd : Pos d) (hs : Pos s) (h : ale p1 p2) :
    ale (corpAttribInterest p1 i d s) (corpAttribInterest p2 i d s) := by
  unfold corpAttribInterest ruleFormula rule_ITA_74_4_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_mono_left hp2 (pos_add (pos_add hi hd) hs) h

theorem corpAttribInterest_antitone_interest {p i1 i2 d s : Amount}
    (hp : Pos p) (hi1 : Pos i1) (hd : Pos d) (hs : Pos s) (h : ale i1 i2) :
    ale (corpAttribInterest p i2 d s) (corpAttribInterest p i1 d s) := by
  unfold corpAttribInterest ruleFormula rule_ITA_74_4_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_anti_right hp (pos_add (pos_add hi1 hd) hs)
    (add_mono_left (add_mono_left h))

theorem corpAttribInterest_antitone_dividends {p i d1 d2 s : Amount}
    (hp : Pos p) (hi : Pos i) (hd1 : Pos d1) (hs : Pos s) (h : ale d1 d2) :
    ale (corpAttribInterest p i d2 s) (corpAttribInterest p i d1 s) := by
  unfold corpAttribInterest ruleFormula rule_ITA_74_4_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_anti_right hp (pos_add (pos_add hi hd1) hs)
    (add_mono_left (add_mono_right h))

theorem corpAttribInterest_antitone_split {p i d s1 s2 : Amount}
    (hp : Pos p) (hi : Pos i) (hd : Pos d) (hs1 : Pos s1) (h : ale s1 s2) :
    ale (corpAttribInterest p i d s2) (corpAttribInterest p i d s1) := by
  unfold corpAttribInterest ruleFormula rule_ITA_74_4_2
  simp only [Option.getD, evalExpr, lookupAmount, beq_self_eq_true,
    reduceIte, beq_iff_eq]
  exact excess_anti_right hp (pos_add (pos_add hi hd) hs1)
    (add_mono_right h)

end CaLaw.Rules.AntiAvoidance
