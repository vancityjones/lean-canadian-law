import CaLaw.Rules.CppContributions
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.CppContributionsProperties: contribution formula
properties, proved over the full input range

Full-range properties of the typed formulas in
`CaLaw.Rules.CppContributions` (Canada Pension Plan, C-8, Part I
ss. 5 to 41), proved for all genuine quantities (`Pos`, positive
denominators) using `CaLaw.Rules.Properties`, proved
constructively in the Lean 4 kernel.

Properties proved here:

1. **Maximum contributory earnings (s. 16, `CPP-16`):**
   - Never exceeds the Year's Maximum Pensionable Earnings when
     the basic exemption is non-negative
     (`maxContribCalc_le_maxPE`).
   - Non-negative whenever the exemption does not exceed the
     maximum pensionable earnings (`maxContribCalc_nonneg`).
2. **Second additional contribution band (s. 8(1.2),
   `CPP-8-1.2`):** zero whenever contributory salary and wages do
   not exceed the Year's Maximum Pensionable Earnings and no
   provincial second additional amount applies
   (`empSecond_zero_below_ympe`).
3. **Year's Additional Maximum Pensionable Earnings
   (s. 18.1(1), `CPP-18.1-1A` and `CPP-18.1-1B`):** the 2025
   factor (1.14) is never below the 2024 factor (1.07) on the
   same Year's Maximum Pensionable Earnings
   (`yampe2025_ge_yampe2024`).
4. **Employee base contribution cap (s. 8(1), `CPP-8-1`):**
   never exceeds the contribution rate times the employee's
   maximum contributory earnings (`empBase_le_rate_mul_cap`).

Limits recorded, not proved: monotonicity of the self-employed
base contribution in contributory self-employed earnings, and
the proration equalities of ss. 8(6) to 8(9) (each is an equality
between two typed formulas sharing the same provincial ratio
inputs, which enter as free variables; the shared-ratio
cancellation is a rational identity the current lemma set does
not carry). The ratio computations of ss. 8(2), 8(4), 8(5),
8(8), 8(9), 15, 15.1 and 15.2 are not typed formulas at all
(division by a variable); they are carried in prose in the
slice, so no property is stated for them.
-/

namespace CaLaw.Rules.CppContributionsProperties

open CaLaw.Rules
open CaLaw.Rules.CppContributions

private theorem pos_ofInt (n : Int) : Pos (Amount.ofInt n) := Nat.one_pos

private theorem ale_zero_lit {n : Int} {d : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, d⟩ : Amount) := by
  show (0 : Int) * (d : Int) ≤ n * (1 : Int)
  simpa using hn

private theorem sub_zero_right_eq {a : Amount} :
    amountEq (amountSub a (Amount.ofInt 0)) a = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountSub, natCast_mul', Amount.ofInt, hcast,
    Int.mul_one, Int.zero_mul, Int.sub_zero]

private theorem mul_zero_amountEq {r : Amount} :
    amountEq (amountMul r (Amount.ofInt 0)) (Amount.ofInt 0) = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountMul, natCast_mul', Amount.ofInt, hcast,
    Int.mul_zero, Int.zero_mul, Int.mul_one]


private theorem amountEq_of_ale {a b : Amount} (h1 : ale a b)
    (h2 : ale b a) : amountEq a b = true := by
  rw [amountEq_iff]
  have h1' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h1
  have h2' : b.num * (a.den : Int) ≤ a.num * (b.den : Int) := h2
  omega

/-! ## 1. Maximum contributory earnings (s. 16) -/

private theorem maxContribCalc_unfold (p e : Amount) :
    maxContribCalc p e = amountSub p e := rfl

/-- Maximum contributory earnings never exceed the Year's
Maximum Pensionable Earnings when the exemption is
non-negative. -/
theorem maxContribCalc_le_maxPE {p e : Amount} (hpP : Pos p)
    (he0 : ale (Amount.ofInt 0) e) :
    ale (maxContribCalc p e) p := by
  rw [maxContribCalc_unfold]
  have h1 : ale (amountSub p e) (amountSub p (Amount.ofInt 0)) :=
    sub_anti_right he0
  have hsz := ale_of_amountEq (sub_zero_right_eq (a := p))
  exact ale_trans (pos_sub hpP (pos_ofInt 0)) h1 hsz.1

/-- Maximum contributory earnings are non-negative whenever the
exemption does not exceed the maximum pensionable earnings. -/
theorem maxContribCalc_nonneg {p e : Amount} (hle : ale e p) :
    ale (Amount.ofInt 0) (maxContribCalc p e) := by
  rw [maxContribCalc_unfold]
  exact sub_nonneg_of_le hle

/-! ## 2. Second additional band is zero below the YMPE (s. 8(1.2)) -/

private theorem empSecond_unfold (r csw a m pv : Amount) :
    empSecond r csw a m pv =
      amountMul r
        (amountSub (amountExcess (amountMin csw a) m) pv) := rfl

/-- No second additional contribution is payable on salary and
wages at or below the Year's Maximum Pensionable Earnings, when
no provincial second additional amount applies. -/
theorem empSecond_zero_below_ympe {r csw a m : Amount}
    (hrP : Pos r) (hr0 : ale (Amount.ofInt 0) r)
    (hcP : Pos csw) (haP : Pos a) (hmP : Pos m)
    (hle : ale csw m) :
    amountEq (empSecond r csw a m (Amount.ofInt 0))
      (Amount.ofInt 0) = true := by
  rw [empSecond_unfold]
  have hmin : ale (amountMin csw a) m :=
    ale_trans hcP min_le_left hle
  have hex := ale_of_amountEq (excess_eq_zero hmin)
  have hsz := ale_of_amountEq (sub_zero_right_eq
    (a := amountExcess (amountMin csw a) m))
  have hsub : amountEq
      (amountSub (amountExcess (amountMin csw a) m) (Amount.ofInt 0))
      (Amount.ofInt 0) = true :=
    amountEq_of_ale
      (ale_trans (pos_excess (pos_min hcP haP) hmP) hsz.1 hex.1)
      (ale_trans (pos_excess (pos_min hcP haP) hmP) hex.2 hsz.2)
  have hmul := ale_of_amountEq (mul_zero_amountEq (r := r))
  have hsub2 := ale_of_amountEq hsub
  have hstep : ale (amountMul r
        (amountSub (amountExcess (amountMin csw a) m) (Amount.ofInt 0)))
      (Amount.ofInt 0) :=
    ale_trans (pos_mul hrP (pos_ofInt 0))
      (mul_mono_right hr0 hsub2.1) hmul.1
  have hnn : ale (Amount.ofInt 0) (amountMul r
        (amountSub (amountExcess (amountMin csw a) m) (Amount.ofInt 0))) :=
    ale_trans (pos_mul hrP (pos_ofInt 0)) hmul.2
      (mul_mono_right hr0 hsub2.2)
  exact amountEq_of_ale hstep hnn

/-! ## 3. YAMPE factors: 2025 is never below 2024 (s. 18.1(1)) -/

private theorem yampe2024_unfold (y : Amount) :
    yampe2024 y = amountMul ⟨107, 100⟩ y := rfl

private theorem yampe2025_unfold (y : Amount) :
    yampe2025 y = amountMul ⟨114, 100⟩ y := rfl

/-- On the same Year's Maximum Pensionable Earnings, the 2025
additional maximum (107% replaced by 114%) is never below the
2024 one, for non-negative earnings. -/
theorem yampe2025_ge_yampe2024 {y : Amount}
    (hy0 : ale (Amount.ofInt 0) y) :
    ale (yampe2024 y) (yampe2025 y) := by
  rw [yampe2024_unfold, yampe2025_unfold]
  have hy : (0 : Int) ≤ y.num := by
    have h := hy0
    simp only [Amount.ofInt, ale] at h
    omega
  show (amountMul ⟨107, 100⟩ y).num * ((amountMul ⟨114, 100⟩ y).den : Int)
      ≤ (amountMul ⟨114, 100⟩ y).num * ((amountMul ⟨107, 100⟩ y).den : Int)
  simp only [amountMul, natCast_mul']
  have hX : (0 : Int) ≤ y.num * (((100 : Nat) : Int) * (y.den : Int)) :=
    Int.mul_nonneg hy
      (Int.mul_nonneg (Int.natCast_nonneg _) (Int.natCast_nonneg _))
  have hstep := Int.mul_le_mul_of_nonneg_right
    (show (107 : Int) ≤ 114 by omega) hX
  have e1 : (107 : Int) * y.num * (((100 : Nat) : Int) * (y.den : Int))
      = 107 * (y.num * (((100 : Nat) : Int) * (y.den : Int))) := by ac_rfl
  have e2 : (114 : Int) * y.num * (((100 : Nat) : Int) * (y.den : Int))
      = 114 * (y.num * (((100 : Nat) : Int) * (y.den : Int))) := by ac_rfl
  rw [e1, e2]
  exact hstep

/-! ## 4. Employee base contribution cap (s. 8(1)) -/

private theorem empBase_unfold (r csw e m pv : Amount) :
    empBase r csw e m pv =
      amountMul r (amountMin (amountSub csw e) (amountSub m pv)) := rfl

/-- The employee base contribution never exceeds the rate times
the employee's maximum contributory earnings. -/
theorem empBase_le_rate_mul_cap {r csw e m pv : Amount}
    (hr0 : ale (Amount.ofInt 0) r) (hmP : Pos m) (hpP : Pos pv)
    (hp0 : ale (Amount.ofInt 0) pv) :
    ale (empBase r csw e m pv) (amountMul r m) := by
  rw [empBase_unfold]
  have h1 : ale (amountMin (amountSub csw e) (amountSub m pv))
      (amountSub m pv) := min_le_right
  have h2 : ale (amountSub m pv) m := by
    have hstep : ale (amountSub m pv) (amountSub m (Amount.ofInt 0)) :=
      sub_anti_right hp0
    have hsz := ale_of_amountEq (sub_zero_right_eq (a := m))
    exact ale_trans (pos_sub hmP (pos_ofInt 0)) hstep hsz.1
  have hle : ale (amountMin (amountSub csw e) (amountSub m pv)) m :=
    ale_trans (pos_sub hmP hpP) h1 h2
  exact mul_mono_right hr0 hle

end CaLaw.Rules.CppContributionsProperties
