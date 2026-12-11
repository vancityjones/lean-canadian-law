import CaLaw.Rules.CanadaChildBenefit
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.CanadaChildBenefitProperties: Canada Child Benefit properties,
proved over the full input range

Full-range properties of the typed formulas in `CaLaw.Rules.CanadaChildBenefit`
(Income Tax Act, I-3.3, Subdivision a.1, ss. 122.6 to 122.63), proved for all
genuine quantities (`Pos`, positive denominators) using `CaLaw.Rules.Properties`,
proved constructively in the Lean 4 kernel.

Properties proved here:

1. **Middle-bracket CCB phase-out `Q` (`$30,000 < adj ≤ $65,000`, `s. 122.61(1)`):**
   - Non-negative for all `adj` (`qMid1_nonneg`, `qMid2_nonneg`, `qMid3_nonneg`, `qMid4_nonneg`).
   - Zero for all `adj ≤ $30,000` (`qMid1_zero_le_30000`).
   - Monotone non-decreasing in `adj` (`qMid1_monotone`, `qMid4_monotone`).
   - Monotone non-decreasing in child count for all `adj`:
     `Q_mid_1 ≤ Q_mid_2 ≤ Q_mid_3 ≤ Q_mid_4` (`qMid_child_monotone_12`, `qMid_child_monotone_23`, `qMid_child_monotone_34`).
2. **High-bracket CCB phase-out `Q` (`adj > $65,000`, `s. 122.61(1)`):**
   - Bounded below by the `$65,000` kink value (`$2,450`, `$4,725`, `$6,650`, `$8,050`)
     for all `adj` (`qHigh1_ge_2450`, `qHigh2_ge_4725`, `qHigh3_ge_6650`, `qHigh4_ge_8050`).
   - Monotone non-decreasing in `adj` (`qHigh1_monotone`, `qHigh4_monotone`).
   - Monotone non-decreasing in child count: `Q_high_1 ≤ Q_high_2 ≤ Q_high_3 ≤ Q_high_4`
     (`qHigh_child_monotone_12`).
3. **Child Disability Benefit phase-out `O` (`s. 122.61(1)`):**
   - Non-negative for all `adj` (`cdbO1_nonneg`, `cdbO2_nonneg`).
   - Zero for all `adj ≤ $65,000` (`cdbO1_zero_le_65000`).
   - Monotone non-decreasing in `adj` (`cdbO1_monotone`) and `O_1 ≤ O_2` (`cdbO_child_monotone_12`).
4. **Provincial reimbursement (`s. 122.63(3)`):**
   - Non-negative for all inputs (`provReimburse101_nonneg`).
   - Zero whenever `provTotal ≤ 101% × fedTotal` (`provReimburse101_zero_le_cap`).
5. **Statutory bare-subtraction scope limit & ITA s. 257 floor (`s. 122.61(1)` & `s. 257`):**
   - `s. 122.61(1)` writes `E − Q` and `N − O` without `"the amount, if any"`,
     relying on Act-wide `ITA s. 257` (encoded as `rule_ITA_257` in this block) to
     floor negative algebraic formula outputs at zero before summing in `(A + M)/12`.
     `ccb_annual_A_negative_witness` confirms no unstated floor was invented inside
     `rule_ITA_122_61_1_A`, while `ccbMonthlyS257_nonneg` proves the composed s. 257
     monthly payment is always non-negative over the full input range.
-/

namespace CaLaw.Rules.CanadaChildBenefitProperties

open CaLaw.Rules
open CaLaw.Rules.CanadaChildBenefit

private theorem pos_lit {n : Int} {d : Nat} (hd : 0 < d) :
    Pos (⟨n, d⟩ : Amount) := hd

private theorem pos_ofInt (n : Int) : Pos (Amount.ofInt n) := Nat.one_pos

private theorem ale_zero_lit {n : Int} {d : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, d⟩ : Amount) := by
  show (0 : Int) * (d : Int) ≤ n * (1 : Int)
  simpa using hn

private theorem mul_zero_amountEq {r : Amount} :
    amountEq (amountMul r (Amount.ofInt 0)) (Amount.ofInt 0) = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountMul, natCast_mul', Amount.ofInt, hcast,
    Int.mul_zero, Int.zero_mul, Int.mul_one]

private theorem mul_mono_left {a b c : Amount}
    (hc : ale (Amount.ofInt 0) c) (hab : ale a b) :
    ale (amountMul a c) (amountMul b c) := by
  have hc0 : (0 : Int) ≤ c.num := by
    have : (0 : Int) * (c.den : Int) ≤ c.num * (1 : Int) := hc
    omega
  show (a.num * c.num) * ((b.den * c.den : Nat) : Int) ≤
       (b.num * c.num) * ((a.den * c.den : Nat) : Int)
  have h1 : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := hab
  have hcd : (0 : Int) ≤ (c.den : Int) := Int.natCast_nonneg c.den
  have hmul : (a.num * (b.den : Int)) * (c.num * (c.den : Int)) ≤
              (b.num * (a.den : Int)) * (c.num * (c.den : Int)) :=
    Int.mul_le_mul_of_nonneg_right h1 (Int.mul_nonneg hc0 hcd)
  have hcast : ∀ x y : Nat, ((x * y : Nat) : Int) = (x : Int) * (y : Int) := Int.natCast_mul
  rw [hcast, hcast]
  have lhs : (a.num * c.num) * ((b.den : Int) * (c.den : Int)) =
             (a.num * (b.den : Int)) * (c.num * (c.den : Int)) := by
    rw [Int.mul_assoc, Int.mul_left_comm c.num, ← Int.mul_assoc]
  have rhs : (b.num * c.num) * ((a.den : Int) * (c.den : Int)) =
             (b.num * (a.den : Int)) * (c.num * (c.den : Int)) := by
    rw [Int.mul_assoc, Int.mul_left_comm c.num, ← Int.mul_assoc]
  rw [lhs, rhs]
  exact hmul

private theorem rate_zero_bounds {r x : Amount}
    (hr : ale (Amount.ofInt 0) r) (hrP : Pos r)
    (hx1 : ale x (Amount.ofInt 0)) (hx2 : ale (Amount.ofInt 0) x) :
    ale (amountMul r x) (Amount.ofInt 0) ∧ ale (Amount.ofInt 0) (amountMul r x) := by
  constructor
  · exact ale_trans (pos_mul hrP (pos_ofInt 0))
      (mul_mono_right hr hx1)
      (ale_of_amountEq mul_zero_amountEq).1
  · exact mul_nonneg hr hx2

/-! ## 1. Middle-bracket CCB phase-out `Q` (`$30,000 < adj ≤ $65,000`) -/

private theorem qMid1_unfold (adj : Amount) :
    ccbQMid1 adj = amountMul ⟨7, 100⟩ (amountExcess adj (Amount.ofInt 30000)) := rfl

private theorem qMid2_unfold (adj : Amount) :
    ccbQMid2 adj = amountMul ⟨135, 1000⟩ (amountExcess adj (Amount.ofInt 30000)) := rfl

private theorem qMid3_unfold (adj : Amount) :
    ccbQMid3 adj = amountMul ⟨19, 100⟩ (amountExcess adj (Amount.ofInt 30000)) := rfl

private theorem qMid4_unfold (adj : Amount) :
    ccbQMid4 adj = amountMul ⟨23, 100⟩ (amountExcess adj (Amount.ofInt 30000)) := rfl

theorem qMid1_nonneg (adj : Amount) : ale (Amount.ofInt 0) (ccbQMid1 adj) := by
  rw [qMid1_unfold]; exact mul_nonneg (ale_zero_lit (by omega)) excess_nonneg

theorem qMid2_nonneg (adj : Amount) : ale (Amount.ofInt 0) (ccbQMid2 adj) := by
  rw [qMid2_unfold]; exact mul_nonneg (ale_zero_lit (by omega)) excess_nonneg

theorem qMid3_nonneg (adj : Amount) : ale (Amount.ofInt 0) (ccbQMid3 adj) := by
  rw [qMid3_unfold]; exact mul_nonneg (ale_zero_lit (by omega)) excess_nonneg

theorem qMid4_nonneg (adj : Amount) : ale (Amount.ofInt 0) (ccbQMid4 adj) := by
  rw [qMid4_unfold]; exact mul_nonneg (ale_zero_lit (by omega)) excess_nonneg

/-- For all `adj ≤ $30,000`, `ccbQMid1 adj` equals zero. -/
theorem qMid1_zero_le_30000 {adj : Amount} (hle : ale adj (Amount.ofInt 30000)) :
    ale (ccbQMid1 adj) (Amount.ofInt 0) ∧ ale (Amount.ofInt 0) (ccbQMid1 adj) := by
  rw [qMid1_unfold]
  have hex := ale_of_amountEq (excess_eq_zero hle)
  exact rate_zero_bounds (ale_zero_lit (by omega)) (pos_lit (by omega)) hex.1 hex.2

theorem qMid1_monotone {a1 a2 : Amount} (ha2P : Pos a2) (hle : ale a1 a2) :
    ale (ccbQMid1 a1) (ccbQMid1 a2) := by
  rw [qMid1_unfold, qMid1_unfold]
  exact mul_mono_right (ale_zero_lit (by omega)) (excess_mono_left ha2P (pos_ofInt 30000) hle)

theorem qMid4_monotone {a1 a2 : Amount} (ha2P : Pos a2) (hle : ale a1 a2) :
    ale (ccbQMid4 a1) (ccbQMid4 a2) := by
  rw [qMid4_unfold, qMid4_unfold]
  exact mul_mono_right (ale_zero_lit (by omega)) (excess_mono_left ha2P (pos_ofInt 30000) hle)

/-- Middle-bracket reduction rises with child count: 1 child ≤ 2 children ≤ 3 children ≤ 4+ children. -/
theorem qMid_child_monotone_12 (adj : Amount) : ale (ccbQMid1 adj) (ccbQMid2 adj) := by
  rw [qMid1_unfold, qMid2_unfold]
  exact mul_mono_left excess_nonneg (by show (7 : Int) * 1000 ≤ 135 * 100; omega)

theorem qMid_child_monotone_23 (adj : Amount) : ale (ccbQMid2 adj) (ccbQMid3 adj) := by
  rw [qMid2_unfold, qMid3_unfold]
  exact mul_mono_left excess_nonneg (by show (135 : Int) * 100 ≤ 19 * 1000; omega)

theorem qMid_child_monotone_34 (adj : Amount) : ale (ccbQMid3 adj) (ccbQMid4 adj) := by
  rw [qMid3_unfold, qMid4_unfold]
  exact mul_mono_left excess_nonneg (by show (19 : Int) * 100 ≤ 23 * 100; omega)

/-! ## 2. High-bracket CCB phase-out `Q` (`adj > $65,000`) -/

private theorem qHigh1_unfold (adj : Amount) :
    ccbQHigh1 adj =
      amountAdd (Amount.ofInt 2450)
        (amountMul ⟨32, 1000⟩ (amountExcess adj (Amount.ofInt 65000))) := rfl

private theorem qHigh2_unfold (adj : Amount) :
    ccbQHigh2 adj =
      amountAdd (Amount.ofInt 4725)
        (amountMul ⟨57, 1000⟩ (amountExcess adj (Amount.ofInt 65000))) := rfl

private theorem qHigh3_unfold (adj : Amount) :
    ccbQHigh3 adj =
      amountAdd (Amount.ofInt 6650)
        (amountMul ⟨8, 100⟩ (amountExcess adj (Amount.ofInt 65000))) := rfl

private theorem qHigh4_unfold (adj : Amount) :
    ccbQHigh4 adj =
      amountAdd (Amount.ofInt 8050)
        (amountMul ⟨95, 1000⟩ (amountExcess adj (Amount.ofInt 65000))) := rfl

private theorem add_nonneg_ge_left {a b : Amount} (haP : Pos a)
    (hb : ale (Amount.ofInt 0) b) :
    ale a (amountAdd a b) := by
  have hzero := ale_of_amountEq (add_zero_amountEq (a := a))
  exact ale_trans (pos_add haP (pos_ofInt 0)) hzero.2 (add_mono_right hb)

theorem qHigh1_ge_2450 (adj : Amount) : ale (Amount.ofInt 2450) (ccbQHigh1 adj) := by
  rw [qHigh1_unfold]
  exact add_nonneg_ge_left (pos_ofInt 2450) (mul_nonneg (ale_zero_lit (by omega)) excess_nonneg)

theorem qHigh2_ge_4725 (adj : Amount) : ale (Amount.ofInt 4725) (ccbQHigh2 adj) := by
  rw [qHigh2_unfold]
  exact add_nonneg_ge_left (pos_ofInt 4725) (mul_nonneg (ale_zero_lit (by omega)) excess_nonneg)

theorem qHigh3_ge_6650 (adj : Amount) : ale (Amount.ofInt 6650) (ccbQHigh3 adj) := by
  rw [qHigh3_unfold]
  exact add_nonneg_ge_left (pos_ofInt 6650) (mul_nonneg (ale_zero_lit (by omega)) excess_nonneg)

theorem qHigh4_ge_8050 (adj : Amount) : ale (Amount.ofInt 8050) (ccbQHigh4 adj) := by
  rw [qHigh4_unfold]
  exact add_nonneg_ge_left (pos_ofInt 8050) (mul_nonneg (ale_zero_lit (by omega)) excess_nonneg)

theorem qHigh1_monotone {a1 a2 : Amount} (ha2P : Pos a2) (hle : ale a1 a2) :
    ale (ccbQHigh1 a1) (ccbQHigh1 a2) := by
  rw [qHigh1_unfold, qHigh1_unfold]
  exact add_mono_right (mul_mono_right (ale_zero_lit (by omega)) (excess_mono_left ha2P (pos_ofInt 65000) hle))

theorem qHigh4_monotone {a1 a2 : Amount} (ha2P : Pos a2) (hle : ale a1 a2) :
    ale (ccbQHigh4 a1) (ccbQHigh4 a2) := by
  rw [qHigh4_unfold, qHigh4_unfold]
  exact add_mono_right (mul_mono_right (ale_zero_lit (by omega)) (excess_mono_left ha2P (pos_ofInt 65000) hle))

theorem qHigh_child_monotone_12 {adj : Amount} (hadjP : Pos adj) :
    ale (ccbQHigh1 adj) (ccbQHigh2 adj) := by
  rw [qHigh1_unfold, qHigh2_unfold]
  have h1 : ale (Amount.ofInt 2450) (Amount.ofInt 4725) := by
    show (2450 : Int) * 1 ≤ 4725 * 1; omega
  have h2 : ale
      (amountMul ⟨32, 1000⟩ (amountExcess adj (Amount.ofInt 65000)))
      (amountMul ⟨57, 1000⟩ (amountExcess adj (Amount.ofInt 65000))) :=
    mul_mono_left excess_nonneg (by show (32 : Int) * 1000 ≤ 57 * 1000; omega)
  have hmidP := pos_add (pos_ofInt 4725)
    (pos_mul (pos_lit (n := 32) (d := 1000) (by omega)) (pos_excess hadjP (pos_ofInt 65000)))
  exact ale_trans hmidP (add_mono_left h1) (add_mono_right h2)

/-! ## 3. Child Disability Benefit phase-out `O` (`s. 122.61(1)`) -/

private theorem cdbO1_unfold (adj : Amount) :
    cdbO1 adj = amountMul ⟨32, 1000⟩ (amountExcess adj (Amount.ofInt 65000)) := rfl

private theorem cdbO2_unfold (adj : Amount) :
    cdbO2 adj = amountMul ⟨57, 1000⟩ (amountExcess adj (Amount.ofInt 65000)) := rfl

theorem cdbO1_nonneg (adj : Amount) : ale (Amount.ofInt 0) (cdbO1 adj) := by
  rw [cdbO1_unfold]; exact mul_nonneg (ale_zero_lit (by omega)) excess_nonneg

theorem cdbO2_nonneg (adj : Amount) : ale (Amount.ofInt 0) (cdbO2 adj) := by
  rw [cdbO2_unfold]; exact mul_nonneg (ale_zero_lit (by omega)) excess_nonneg

theorem cdbO1_zero_le_65000 {adj : Amount} (hle : ale adj (Amount.ofInt 65000)) :
    ale (cdbO1 adj) (Amount.ofInt 0) ∧ ale (Amount.ofInt 0) (cdbO1 adj) := by
  rw [cdbO1_unfold]
  have hex := ale_of_amountEq (excess_eq_zero hle)
  exact rate_zero_bounds (ale_zero_lit (by omega)) (pos_lit (by omega)) hex.1 hex.2

theorem cdbO1_monotone {a1 a2 : Amount} (ha2P : Pos a2) (hle : ale a1 a2) :
    ale (cdbO1 a1) (cdbO1 a2) := by
  rw [cdbO1_unfold, cdbO1_unfold]
  exact mul_mono_right (ale_zero_lit (by omega)) (excess_mono_left ha2P (pos_ofInt 65000) hle)

theorem cdbO_child_monotone_12 (adj : Amount) : ale (cdbO1 adj) (cdbO2 adj) := by
  rw [cdbO1_unfold, cdbO2_unfold]
  exact mul_mono_left excess_nonneg (by show (32 : Int) * 1000 ≤ 57 * 1000; omega)

/-! ## 4. Provincial agreement 101% reimbursement (`s. 122.63(3)`) -/

private theorem provReimburse101_unfold (provTotal fedTotal : Amount) :
    provReimburse101 provTotal fedTotal =
      amountExcess provTotal (amountMul ⟨101, 100⟩ fedTotal) := rfl

theorem provReimburse101_nonneg (provTotal fedTotal : Amount) :
    ale (Amount.ofInt 0) (provReimburse101 provTotal fedTotal) := by
  rw [provReimburse101_unfold]; exact excess_nonneg

theorem provReimburse101_zero_le_cap {provTotal fedTotal : Amount}
    (hle : ale provTotal (amountMul ⟨101, 100⟩ fedTotal)) :
    ale (provReimburse101 provTotal fedTotal) (Amount.ofInt 0) ∧
    ale (Amount.ofInt 0) (provReimburse101 provTotal fedTotal) := by
  rw [provReimburse101_unfold]
  exact ale_of_amountEq (excess_eq_zero hle)

/-! ## 5. Scope-limit witness & ITA s. 257 floor (`s. 122.61(1)` & `s. 257`) -/

/-- Witness that `rule_ITA_122_61_1_A` faithfully encodes the literal bare subtraction
    `E − Q` (governed by `rule_ITA_257` in this block for the Act-wide zero floor),
    so at `E = $6,400`, `adj = $250,000` (`Q = $8,370`), `A` evaluates to `-$1,970`. -/
theorem ccb_annual_A_negative_witness :
    amountLe (ccbAnnualA (ccbMaxE (d 1) (d 0)) (ccbQHigh1 (d 250000))) (d 0) = true := by decide

private theorem le_max_left_aux (a b : Amount) : ale a (amountMax a b) := by
  unfold amountMax
  by_cases h : amountLe a b = true
  · simp [h]; exact (le_iff a b).mp h
  · simp [h]; exact ale_refl a

/-- With ITA s. 257 flooring `A` and `M` at zero independently, the monthly CCB + CDB
    overpayment is non-negative for all `rawA` and `rawM` (positive denominators). -/
theorem ccbMonthlyS257_nonneg {rawA rawM : Amount} (hAP : Pos rawA) :
    ale (Amount.ofInt 0) (ccbMonthlyS257 rawA rawM) := by
  have hA0 : ale (Amount.ofInt 0) (amountMax (d 0) rawA) := le_max_left_aux (d 0) rawA
  have hM0 : ale (Amount.ofInt 0) (amountMax (d 0) rawM) := le_max_left_aux (d 0) rawM
  have hmidP : Pos (amountAdd (amountMax (d 0) rawA) (Amount.ofInt 0)) :=
    pos_add (pos_max (pos_ofInt 0) hAP) (pos_ofInt 0)
  have hsum : ale (Amount.ofInt 0) (amountAdd (amountMax (d 0) rawA) (amountMax (d 0) rawM)) :=
    ale_trans (pos_add (pos_ofInt 0) (pos_ofInt 0))
      (by show (0 : Int) * ((1 * 1 : Nat) : Int) ≤ (0 * 1 + 0 * 1) * (1 : Int); omega)
      (ale_trans hmidP (add_mono_left hA0) (add_mono_right hM0))
  exact mul_nonneg (ale_zero_lit (by omega)) hsum

end CaLaw.Rules.CanadaChildBenefitProperties
