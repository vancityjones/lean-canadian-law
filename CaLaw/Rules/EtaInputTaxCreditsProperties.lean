import CaLaw.Rules.EtaInputTaxCredits
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.EtaInputTaxCreditsProperties: GST/HST input tax credit,
basic tax content, passenger vehicle cap, charities 60% net tax, and SLFI SAM
properties, proved over the full input range

Full-range constructive Lean 4 kernel proofs for the typed formulas in
`CaLaw.Rules.EtaInputTaxCredits` (Excise Tax Act, E-15, Part IX Division II
ss. 169–180.01, ss. 141–141.01, ss. 199/201/202, ss. 225.1–225.2, and s. 123(1)
`basic tax content`), using `CaLaw.Rules.Properties`.
-/

namespace CaLaw.Rules.EtaInputTaxCreditsProperties

open CaLaw.Rules
open CaLaw.Rules.EtaInputTaxCredits

private theorem ale_zero_lit {n : Int} {d : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, d⟩ : Amount) := by
  show (0 : Int) * (d : Int) ≤ n * (1 : Int)
  simpa using hn

private theorem ale_refl (a : Amount) : ale a a :=
  Int.le_refl _

private theorem amountLe_eq_true_of_ale {a b : Amount} (h : ale a b) :
    amountLe a b = true := by
  unfold amountLe
  exact decide_eq_true h

private theorem min_le_left (a b : Amount) : ale (amountMin a b) a := by
  unfold amountMin
  split
  · exact ale_refl a
  · next h =>
    have hfalse : ¬ (a.num * (b.den : Int) ≤ b.num * (a.den : Int)) := by
      intro hle
      exact h (decide_eq_true hle)
    show b.num * (a.den : Int) ≤ a.num * (b.den : Int)
    omega

private theorem min_le_right (a b : Amount) : ale (amountMin a b) b := by
  unfold amountMin
  split
  · next h =>
    unfold amountLe at h
    show a.num * (b.den : Int) ≤ b.num * (a.den : Int)
    exact of_decide_eq_true h
  · exact ale_refl b

private theorem excess_nonneg (a b : Amount) :
    ale (Amount.ofInt 0) (amountExcess a b) := by
  unfold amountExcess amountMax
  split
  · next h =>
    unfold amountLe at h
    show (Amount.ofInt 0).num * ((amountSub a b).den : Int) ≤ (amountSub a b).num * ((Amount.ofInt 0).den : Int)
    exact of_decide_eq_true h
  · exact ale_refl (Amount.ofInt 0)

private theorem mul_mono_left {a b c : Amount}
    (hc : ale (Amount.ofInt 0) c) (hab : ale a b) :
    ale (amountMul a c) (amountMul b c) := by
  have hc0 : (0 : Int) ≤ c.num := by
    have : (0 : Int) * (c.den : Int) ≤ c.num * (1 : Int) := hc
    omega
  have hcd : (0 : Int) ≤ (c.den : Int) := Int.natCast_nonneg c.den
  have h1 : a.num * (b.den : Int) * c.num ≤ b.num * (a.den : Int) * c.num :=
    Int.mul_le_mul_of_nonneg_right hab hc0
  have h2 : a.num * (b.den : Int) * c.num * (c.den : Int) ≤
      b.num * (a.den : Int) * c.num * (c.den : Int) :=
    Int.mul_le_mul_of_nonneg_right h1 hcd
  show (a.num * c.num) * ((b.den * c.den : Nat) : Int) ≤
      (b.num * c.num) * ((a.den * c.den : Nat) : Int)
  rw [Int.natCast_mul, Int.natCast_mul]
  have lhs : (a.num * c.num) * ((b.den : Int) * (c.den : Int)) =
      a.num * (b.den : Int) * c.num * (c.den : Int) := by
    simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  have rhs : (b.num * c.num) * ((a.den : Int) * (c.den : Int)) =
      b.num * (a.den : Int) * c.num * (c.den : Int) := by
    simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  rw [lhs, rhs]
  exact h2

private theorem mul_mono_right {a b c : Amount}
    (ha : ale (Amount.ofInt 0) a) (hbc : ale b c) :
    ale (amountMul a b) (amountMul a c) := by
  have ha0 : (0 : Int) ≤ a.num := by
    have : (0 : Int) * (a.den : Int) ≤ a.num * (1 : Int) := ha
    omega
  have had : (0 : Int) ≤ (a.den : Int) := Int.natCast_nonneg a.den
  have h1 : b.num * (c.den : Int) * a.num ≤ c.num * (b.den : Int) * a.num :=
    Int.mul_le_mul_of_nonneg_right hbc ha0
  have h2 : b.num * (c.den : Int) * a.num * (a.den : Int) ≤
      c.num * (b.den : Int) * a.num * (a.den : Int) :=
    Int.mul_le_mul_of_nonneg_right h1 had
  show (a.num * b.num) * ((a.den * c.den : Nat) : Int) ≤
      (a.num * c.num) * ((a.den * b.den : Nat) : Int)
  rw [Int.natCast_mul, Int.natCast_mul]
  have lhs : (a.num * b.num) * ((a.den : Int) * (c.den : Int)) =
      b.num * (c.den : Int) * a.num * (a.den : Int) := by
    simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  have rhs : (a.num * c.num) * ((a.den : Int) * (b.den : Int)) =
      c.num * (b.den : Int) * a.num * (a.den : Int) := by
    simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  rw [lhs, rhs]
  exact h2

private theorem mul_nonneg {a b : Amount}
    (ha : ale (Amount.ofInt 0) a) (hb : ale (Amount.ofInt 0) b) :
    ale (Amount.ofInt 0) (amountMul a b) := by
  have ha0 : (0 : Int) ≤ a.num := by
    have : (0 : Int) * (a.den : Int) ≤ a.num * (1 : Int) := ha
    omega
  have hb0 : (0 : Int) ≤ b.num := by
    have : (0 : Int) * (b.den : Int) ≤ b.num * (1 : Int) := hb
    omega
  show (0 : Int) * ((a.den * b.den : Nat) : Int) ≤ (a.num * b.num) * (1 : Int)
  have hmul : (0 : Int) ≤ a.num * b.num := Int.mul_nonneg ha0 hb0
  omega

private theorem add_nonneg {a b : Amount}
    (ha : ale (Amount.ofInt 0) a) (hb : ale (Amount.ofInt 0) b) :
    ale (Amount.ofInt 0) (amountAdd a b) := by
  have ha0 : (0 : Int) ≤ a.num := by
    have : (0 : Int) * (a.den : Int) ≤ a.num * (1 : Int) := ha
    omega
  have hb0 : (0 : Int) ≤ b.num := by
    have : (0 : Int) * (b.den : Int) ≤ b.num * (1 : Int) := hb
    omega
  have had : (0 : Int) ≤ (a.den : Int) := Int.natCast_nonneg a.den
  have hbd : (0 : Int) ≤ (b.den : Int) := Int.natCast_nonneg b.den
  have h1 : (0 : Int) ≤ a.num * (b.den : Int) := Int.mul_nonneg ha0 hbd
  have h2 : (0 : Int) ≤ b.num * (a.den : Int) := Int.mul_nonneg hb0 had
  show (0 : Int) * ((a.den * b.den : Nat) : Int) ≤
      (a.num * (b.den : Int) + b.num * (a.den : Int)) * (1 : Int)
  omega

private theorem mul_one_right_eq (a : Amount) :
    amountEq (amountMul a (Amount.ofInt 1)) a = true := by
  unfold amountEq amountMul Amount.ofInt
  simp

private theorem mul_zero_left_eq (a : Amount) :
    amountEq (amountMul (Amount.ofInt 0) a) (Amount.ofInt 0) = true := by
  unfold amountEq amountMul Amount.ofInt
  simp

private theorem mul_zero_right_eq (a : Amount) :
    amountEq (amountMul a (Amount.ofInt 0)) (Amount.ofInt 0) = true := by
  unfold amountEq amountMul Amount.ofInt
  simp

private theorem sub_nonneg_of_le {a b : Amount} (h : ale b a) :
    ale (Amount.ofInt 0) (amountSub a b) := by
  show (0 : Int) * ((a.den * b.den : Nat) : Int) ≤
      (a.num * (b.den : Int) - b.num * (a.den : Int)) * (1 : Int)
  have hab : b.num * (a.den : Int) ≤ a.num * (b.den : Int) := h
  omega

private theorem mul_le_left_of_le_one {a p : Amount}
    (ha : ale (Amount.ofInt 0) a) (hp1 : ale p (Amount.ofInt 1)) :
    ale (amountMul a p) a := by
  have ha0 : (0 : Int) ≤ a.num := by
    have : (0 : Int) * (a.den : Int) ≤ a.num * (1 : Int) := ha
    omega
  have hp : p.num * (1 : Int) ≤ (1 : Int) * (p.den : Int) := hp1
  have had : (0 : Int) ≤ (a.den : Int) := Int.natCast_nonneg a.den
  have h1 : a.num * p.num ≤ a.num * (p.den : Int) := by
    have : p.num ≤ (p.den : Int) := by omega
    exact Int.mul_le_mul_of_nonneg_left this ha0
  have h2 : (a.num * p.num) * (a.den : Int) ≤ (a.num * (p.den : Int)) * (a.den : Int) :=
    Int.mul_le_mul_of_nonneg_right h1 had
  show (a.num * p.num) * (a.den : Int) ≤ a.num * ((a.den * p.den : Nat) : Int)
  rw [Int.natCast_mul]
  have rhs : a.num * ((a.den : Int) * (p.den : Int)) = (a.num * (p.den : Int)) * (a.den : Int) := by
    simp only [Int.mul_left_comm, Int.mul_comm]
  rw [rhs]
  exact h2

-- =====================================================================
-- 1. General ITC (s. 169(1)): A × B
-- =====================================================================

theorem generalItc_nonneg (tax p : Amount)
    (ht : ale (Amount.ofInt 0) tax) (hp : ale (Amount.ofInt 0) p) :
    ale (Amount.ofInt 0) (generalItc tax p) :=
  mul_nonneg ht hp

theorem generalItc_le_tax (tax p : Amount)
    (ht : ale (Amount.ofInt 0) tax) (hp1 : ale p (Amount.ofInt 1)) :
    ale (generalItc tax p) tax :=
  mul_le_left_of_le_one ht hp1

theorem generalItc_zero_tax (p : Amount) :
    amountEq (generalItc (Amount.ofInt 0) p) (Amount.ofInt 0) = true :=
  mul_zero_left_eq p

theorem generalItc_zero_pct (tax : Amount) :
    amountEq (generalItc tax (Amount.ofInt 0)) (Amount.ofInt 0) = true :=
  mul_zero_right_eq tax

theorem generalItc_full_commercial (tax : Amount) :
    amountEq (generalItc tax (Amount.ofInt 1)) tax = true :=
  mul_one_right_eq tax

theorem generalItc_monotone_tax (t1 t2 p : Amount)
    (hp : ale (Amount.ofInt 0) p) (hle : ale t1 t2) :
    ale (generalItc t1 p) (generalItc t2 p) :=
  mul_mono_left hp hle

theorem generalItc_monotone_pct (tax p1 p2 : Amount)
    (ht : ale (Amount.ofInt 0) tax) (hle : ale p1 p2) :
    ale (generalItc tax p1) (generalItc tax p2) :=
  mul_mono_right ht hle

-- =====================================================================
-- 2. Mixed Capital Improvement Split (s. 169(1.1)(b)-(c))
-- =====================================================================

theorem s169_1_1_exact_conservation (total p : Amount) :
    amountEq (amountAdd (improvementTaxPart total p) (nonImprovementTaxPart total p)) total = true := by
  change amountEq (amountAdd (amountMul total p) (amountSub total (amountMul total p))) total = true
  unfold amountEq amountAdd amountSub amountMul
  simp only [beq_iff_eq, Int.natCast_mul]
  have h :
      ((total.num * p.num) * ((total.den : Int) * ((total.den : Int) * (p.den : Int))) +
       (total.num * ((total.den : Int) * (p.den : Int)) - total.num * p.num * (total.den : Int)) *
         ((total.den : Int) * (p.den : Int))) * (total.den : Int) =
      total.num * (((total.den : Int) * (p.den : Int)) *
        ((total.den : Int) * ((total.den : Int) * (p.den : Int)))) := by
    simp only [Int.sub_mul, Int.add_mul]
    have h1 :
        total.num * p.num * ((total.den : Int) * ((total.den : Int) * (p.den : Int))) * (total.den : Int) =
        total.num * p.num * (total.den : Int) * ((total.den : Int) * (p.den : Int)) * (total.den : Int) := by
      simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
    have h2 :
        total.num * ((total.den : Int) * (p.den : Int)) * ((total.den : Int) * (p.den : Int)) * (total.den : Int) =
        total.num * (((total.den : Int) * (p.den : Int)) * ((total.den : Int) * ((total.den : Int) * (p.den : Int)))) := by
      simp only [Int.mul_left_comm, Int.mul_comm]
    omega
  exact h

theorem improvementTaxPart_nonneg (total p : Amount)
    (ht : ale (Amount.ofInt 0) total) (hp : ale (Amount.ofInt 0) p) :
    ale (Amount.ofInt 0) (improvementTaxPart total p) :=
  mul_nonneg ht hp

theorem improvementTaxPart_le_total (total p : Amount)
    (ht : ale (Amount.ofInt 0) total) (hp1 : ale p (Amount.ofInt 1)) :
    ale (improvementTaxPart total p) total :=
  mul_le_left_of_le_one ht hp1

theorem nonImprovementTaxPart_nonneg (total p : Amount)
    (ht : ale (Amount.ofInt 0) total) (hp1 : ale p (Amount.ofInt 1)) :
    ale (Amount.ofInt 0) (nonImprovementTaxPart total p) :=
  sub_nonneg_of_le (mul_le_left_of_le_one ht hp1)

-- =====================================================================
-- 3. Basic Tax Content (s. 123(1) para. (a)): (A - B) × lesser(1, fmv/cost)
-- =====================================================================

theorem basicTaxContentA_nonneg (a b r : Amount)
    (hba : ale b a) (hr : ale (Amount.ofInt 0) r) :
    ale (Amount.ofInt 0) (basicTaxContentA a b r) := by
  have hsub : ale (Amount.ofInt 0) (amountSub a b) := sub_nonneg_of_le hba
  have hmin : ale (Amount.ofInt 0) (amountMin (Amount.ofInt 1) r) := by
    unfold amountMin
    split
    · exact ale_zero_lit (by omega)
    · exact hr
  exact mul_nonneg hsub hmin

theorem basicTaxContentA_le_net_tax (a b r : Amount)
    (hba : ale b a) :
    ale (basicTaxContentA a b r) (amountSub a b) :=
  mul_le_left_of_le_one (sub_nonneg_of_le hba) (min_le_left (Amount.ofInt 1) r)

theorem basicTaxContentA_appreciated_eq_net_tax (a b r : Amount)
    (hr : ale (Amount.ofInt 1) r) :
    amountEq (basicTaxContentA a b r) (amountSub a b) = true := by
  change amountEq (amountMul (amountSub a b) (amountMin (Amount.ofInt 1) r)) (amountSub a b) = true
  have hle : amountLe (Amount.ofInt 1) r = true := amountLe_eq_true_of_ale hr
  have hmin : amountMin (Amount.ofInt 1) r = Amount.ofInt 1 := by
    unfold amountMin
    simp [hle]
  rw [hmin]
  exact mul_one_right_eq (amountSub a b)

theorem basicTaxContentA_zero_when_fmv_zero (a b : Amount) :
    amountEq (basicTaxContentA a b (Amount.ofInt 0)) (Amount.ofInt 0) = true := by
  change amountEq (amountMul (amountSub a b) (amountMin (Amount.ofInt 1) (Amount.ofInt 0))) (Amount.ofInt 0) = true
  have hmin : amountMin (Amount.ofInt 1) (Amount.ofInt 0) = Amount.ofInt 0 := by decide
  rw [hmin]
  exact mul_zero_right_eq (amountSub a b)

-- =====================================================================
-- 4. Non-Participating Taxable Benefit Tax (s. 173(1)(d)(vi)(B)(II)): 4/104 = 1/26
-- =====================================================================

theorem benefitTaxNonPart_eq_one_26th (b r : Amount) :
    amountEq (benefitTaxNonPart b r) (amountMul ⟨1, 26⟩ (amountAdd b r)) = true := by
  change amountEq (amountMul ⟨4, 104⟩ (amountAdd b r)) (amountMul ⟨1, 26⟩ (amountAdd b r)) = true
  unfold amountEq amountMul
  simp only [beq_iff_eq, Int.natCast_mul]
  have h : (4 * (amountAdd b r).num) * ((26 : Int) * ((amountAdd b r).den : Int)) =
      (1 * (amountAdd b r).num) * ((104 : Int) * ((amountAdd b r).den : Int)) := by
    have : (4 : Int) * 26 = 1 * 104 := by decide
    calc (4 * (amountAdd b r).num) * ((26 : Int) * ((amountAdd b r).den : Int))
        = (4 * 26) * ((amountAdd b r).num * ((amountAdd b r).den : Int)) := by
            simp only [Int.mul_assoc, Int.mul_left_comm]
      _ = (1 * 104) * ((amountAdd b r).num * ((amountAdd b r).den : Int)) := by rw [this]
      _ = (1 * (amountAdd b r).num) * ((104 : Int) * ((amountAdd b r).den : Int)) := by
            simp only [Int.mul_assoc, Int.mul_left_comm]
  exact h

theorem benefitTaxNonPart_nonneg (b r : Amount)
    (hb : ale (Amount.ofInt 0) b) (hr : ale (Amount.ofInt 0) r) :
    ale (Amount.ofInt 0) (benefitTaxNonPart b r) :=
  mul_nonneg (ale_zero_lit (n := 4) (d := 104) (by omega)) (add_nonneg hb hr)

theorem benefitTaxNonPart_zero :
    amountEq (benefitTaxNonPart (Amount.ofInt 0) (Amount.ofInt 0)) (Amount.ofInt 0) = true := by
  decide

-- =====================================================================
-- 5. Exact 5/105 = 1/21 Tax Fraction (ss. 174(f), 176(1), 202(4)(b)(i))
-- =====================================================================

theorem allowanceTaxGst_eq_one_21st (a : Amount) :
    amountEq (allowanceTaxGst a) (amountMul ⟨1, 21⟩ a) = true := by
  change amountEq (amountMul ⟨5, 105⟩ a) (amountMul ⟨1, 21⟩ a) = true
  unfold amountEq amountMul
  simp only [beq_iff_eq, Int.natCast_mul]
  have h : (5 * a.num) * ((21 : Int) * (a.den : Int)) =
      (1 * a.num) * ((105 : Int) * (a.den : Int)) := by
    have : (5 : Int) * 21 = 1 * 105 := by decide
    calc (5 * a.num) * ((21 : Int) * (a.den : Int))
        = (5 * 21) * (a.num * (a.den : Int)) := by
            simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
      _ = (1 * 105) * (a.num * (a.den : Int)) := by rw [this]
      _ = (1 * a.num) * ((105 : Int) * (a.den : Int)) := by
            simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  exact h

theorem allowanceTaxGst_recovers_exact_5pct (base : Amount) :
    amountEq (allowanceTaxGst (amountMul ⟨105, 100⟩ base)) (amountMul ⟨5, 100⟩ base) = true := by
  change amountEq (amountMul ⟨5, 105⟩ (amountMul ⟨105, 100⟩ base)) (amountMul ⟨5, 100⟩ base) = true
  unfold amountEq amountMul
  simp only [beq_iff_eq, Int.natCast_mul]
  have h : (5 * (105 * base.num)) * ((100 : Int) * (base.den : Int)) =
      (5 * base.num) * ((105 : Int) * ((100 : Int) * (base.den : Int))) := by
    simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  exact h

theorem allowanceTaxGst_nonneg (a : Amount) (ha : ale (Amount.ofInt 0) a) :
    ale (Amount.ofInt 0) (allowanceTaxGst a) :=
  mul_nonneg (ale_zero_lit (n := 5) (d := 105) (by omega)) ha

theorem allowanceTaxGst_monotone (a1 a2 : Amount) (hle : ale a1 a2) :
    ale (allowanceTaxGst a1) (allowanceTaxGst a2) :=
  mul_mono_right (ale_zero_lit (n := 5) (d := 105) (by omega)) hle

theorem containerTaxGst_eq_allowanceTaxGst (x : Amount) :
    containerTaxGst x = allowanceTaxGst x := rfl

theorem nonExclusiveVehicleTaxGst_eq_allowanceTaxGst (x : Amount) :
    nonExclusiveVehicleTaxGst x = allowanceTaxGst x := rfl

-- =====================================================================
-- 6. Reimbursements (s. 175(1)(c)): A × lesser(reimbPct, commPct)
-- =====================================================================

theorem reimbursementTax_nonneg (t r c : Amount)
    (ht : ale (Amount.ofInt 0) t) (hr : ale (Amount.ofInt 0) r) (hc : ale (Amount.ofInt 0) c) :
    ale (Amount.ofInt 0) (reimbursementTax t r c) := by
  have hmin : ale (Amount.ofInt 0) (amountMin r c) := by
    unfold amountMin
    split
    · exact hr
    · exact hc
  exact mul_nonneg ht hmin

theorem reimbursementTax_le_by_reimbPct (t r c : Amount)
    (ht : ale (Amount.ofInt 0) t) :
    ale (reimbursementTax t r c) (amountMul t r) :=
  mul_mono_right ht (min_le_left r c)

theorem reimbursementTax_le_by_commPct (t r c : Amount)
    (ht : ale (Amount.ofInt 0) t) :
    ale (reimbursementTax t r c) (generalItc t c) :=
  mul_mono_right ht (min_le_right r c)

-- =====================================================================
-- 7. Non-Arm's-Length Consideration Cap (s. 176(2))
-- =====================================================================

theorem nonArmsLengthCap_le_consid (c f : Amount) :
    ale (nonArmsLengthCap c f) c :=
  min_le_left c f

theorem nonArmsLengthCap_le_fmv (c f : Amount) :
    ale (nonArmsLengthCap c f) f :=
  min_le_right c f

-- =====================================================================
-- 8. Passenger Vehicle ITC Cap (s. 201) & Improvement Excess (s. 202(1))
-- =====================================================================

theorem passengerVehicleTaxCap_le_actual (actual ceilA facB priorC : Amount) :
    ale (passengerVehicleTaxCap actual ceilA facB priorC) actual :=
  min_le_left actual (amountSub (amountMul ceilA facB) priorC)

theorem passengerVehicleTaxCap_le_ceiling_expr (actual ceilA facB priorC : Amount) :
    ale (passengerVehicleTaxCap actual ceilA facB priorC)
        (amountSub (amountMul ceilA facB) priorC) :=
  min_le_right actual (amountSub (amountMul ceilA facB) priorC)

theorem vehicleImprovementExcess_nonneg (cost ceil : Amount) :
    ale (Amount.ofInt 0) (vehicleImprovementExcess cost ceil) :=
  excess_nonneg cost ceil

theorem vehicleImprovementExcess_zero_within_ceiling (cost ceil : Amount)
    (hle : ale cost ceil) :
    amountEq (vehicleImprovementExcess cost ceil) (Amount.ofInt 0) = true := by
  change amountEq (amountExcess cost ceil) (Amount.ofInt 0) = true
  unfold amountExcess amountMax
  split
  · next h =>
    unfold amountLe amountSub Amount.ofInt at h
    have hge0 : (0 : Int) * ((cost.den * ceil.den : Nat) : Int) ≤
        (cost.num * (ceil.den : Int) - ceil.num * (cost.den : Int)) * (1 : Int) :=
      of_decide_eq_true h
    have hle0 : cost.num * (ceil.den : Int) ≤ ceil.num * (cost.den : Int) := hle
    have heq : cost.num * (ceil.den : Int) - ceil.num * (cost.den : Int) = 0 := by omega
    unfold amountEq amountSub Amount.ofInt
    simp [heq]
  · unfold amountEq Amount.ofInt
    simp

-- =====================================================================
-- 9. Charities 60% Net Tax Method (s. 225.1(2))
-- =====================================================================

theorem charityNetTax_pure_specified_retains_40pct (specTax : Amount) :
    amountEq
      (amountAdd
        (charityNetTax specTax (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0))
        (amountMul ⟨40, 100⟩ specTax))
      specTax = true := by
  change amountEq
    (amountAdd
      (amountSub
        (amountAdd
          (amountAdd
            (amountAdd (amountMul ⟨60, 100⟩ specTax) (Amount.ofInt 0))
            (amountAdd (Amount.ofInt 0) (Amount.ofInt 0)))
          (Amount.ofInt 0))
        (amountAdd
          (amountAdd
            (amountAdd (Amount.ofInt 0) (amountMul ⟨60, 100⟩ (Amount.ofInt 0)))
            (amountAdd (amountMul ⟨60, 100⟩ (Amount.ofInt 0)) (Amount.ofInt 0)))
          (amountAdd (Amount.ofInt 0) (Amount.ofInt 0))))
      (amountMul ⟨40, 100⟩ specTax))
    specTax = true
  unfold amountEq amountAdd amountSub amountMul Amount.ofInt
  simp only [beq_iff_eq, Int.natCast_mul, Int.natCast_one, Nat.mul_one, Nat.one_mul,
    Int.mul_zero, Int.zero_mul, Int.add_zero, Int.sub_zero, Int.mul_one]
  have hsum : (60 : Int) + 40 = 100 := by decide
  let K : Int := ((100 : Nat) : Int) * ((100 : Nat) : Int)
  let D : Int := ((100 : Nat) : Int) * (specTax.den : Int)
  change (60 * specTax.num * K * D + 40 * specTax.num * (D * K)) * (specTax.den : Int) =
    specTax.num * (D * K * D)
  calc (60 * specTax.num * K * D + 40 * specTax.num * (D * K)) * (specTax.den : Int)
      = (60 + 40) * (specTax.num * K * D * (specTax.den : Int)) := by
          simp only [Int.add_mul, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
    _ = 100 * (specTax.num * K * D * (specTax.den : Int)) := by rw [hsum]
    _ = specTax.num * (D * K * D) := by
          change ((100 : Nat) : Int) * (specTax.num * K * D * (specTax.den : Int)) =
            specTax.num * ((((100 : Nat) : Int) * (specTax.den : Int)) * K * D)
          simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]

theorem charityNetTax_capital_itc_dollar_for_dollar (specTax capItc : Amount) :
    amountEq
      (amountAdd
        (charityNetTax specTax (d 0) (d 0) (d 0) (d 0) capItc (d 0) (d 0) (d 0) (d 0) (d 0))
        capItc)
      (charityNetTax specTax (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0) (d 0)) = true := by
  change amountEq
    (amountAdd
      (amountSub
        (amountAdd
          (amountAdd
            (amountAdd (amountMul ⟨60, 100⟩ specTax) (Amount.ofInt 0))
            (amountAdd (Amount.ofInt 0) (Amount.ofInt 0)))
          (Amount.ofInt 0))
        (amountAdd
          (amountAdd
            (amountAdd capItc (amountMul ⟨60, 100⟩ (Amount.ofInt 0)))
            (amountAdd (amountMul ⟨60, 100⟩ (Amount.ofInt 0)) (Amount.ofInt 0)))
          (amountAdd (Amount.ofInt 0) (Amount.ofInt 0))))
      capItc)
    (amountSub
      (amountAdd
        (amountAdd
          (amountAdd (amountMul ⟨60, 100⟩ specTax) (Amount.ofInt 0))
          (amountAdd (Amount.ofInt 0) (Amount.ofInt 0)))
        (Amount.ofInt 0))
      (amountAdd
        (amountAdd
          (amountAdd (Amount.ofInt 0) (amountMul ⟨60, 100⟩ (Amount.ofInt 0)))
          (amountAdd (amountMul ⟨60, 100⟩ (Amount.ofInt 0)) (Amount.ofInt 0)))
        (amountAdd (Amount.ofInt 0) (Amount.ofInt 0)))) = true
  unfold amountEq amountAdd amountSub amountMul Amount.ofInt
  simp only [beq_iff_eq, Int.natCast_mul, Int.natCast_one, Nat.mul_one, Nat.one_mul,
    Int.mul_zero, Int.zero_mul, Int.add_zero, Int.sub_zero, Int.mul_one]
  simp only [Int.sub_mul, Int.add_mul]
  let c100 : Int := (100 : Nat)
  have hcancel :
      capItc.num * c100 * c100 * (c100 * (specTax.den : Int)) * (capItc.den : Int) *
        (c100 * (specTax.den : Int) * (c100 * c100)) =
      capItc.num * (c100 * (specTax.den : Int) * ((capItc.den : Int) * c100 * c100)) *
        (c100 * (specTax.den : Int) * (c100 * c100)) := by
    simp only [Int.mul_left_comm, Int.mul_comm]
  have hmain :
      60 * specTax.num * ((capItc.den : Int) * c100 * c100) * (capItc.den : Int) *
        (c100 * (specTax.den : Int) * (c100 * c100)) =
      60 * specTax.num * (c100 * c100) *
        (c100 * (specTax.den : Int) * ((capItc.den : Int) * c100 * c100) * (capItc.den : Int)) := by
    simp only [Int.mul_left_comm, Int.mul_comm]
  change 60 * specTax.num * ((capItc.den : Int) * c100 * c100) * (capItc.den : Int) *
        (c100 * (specTax.den : Int) * (c100 * c100)) -
      capItc.num * c100 * c100 * (c100 * (specTax.den : Int)) * (capItc.den : Int) *
        (c100 * (specTax.den : Int) * (c100 * c100)) +
      capItc.num * (c100 * (specTax.den : Int) * ((capItc.den : Int) * c100 * c100)) *
        (c100 * (specTax.den : Int) * (c100 * c100)) =
      60 * specTax.num * (c100 * c100) *
        (c100 * (specTax.den : Int) * ((capItc.den : Int) * c100 * c100) * (capItc.den : Int))
  omega

-- =====================================================================
-- 10. SLFI Special Attribution Method (s. 225.2(2))
-- =====================================================================

theorem slfiSam_zero_when_full_itc (a provPct provRate : Amount) :
    amountEq (slfiSamAdjustment a a provPct provRate (d 0) (d 0)) (d 0) = true := by
  change amountEq
    (amountAdd
      (amountSub
        (amountMul (amountMul (amountSub a a) provPct) (amountMul ⟨20, 1⟩ provRate))
        (Amount.ofInt 0))
      (Amount.ofInt 0))
    (Amount.ofInt 0) = true
  unfold amountEq amountAdd amountSub amountMul Amount.ofInt
  simp only [beq_iff_eq, Int.sub_self, Int.zero_mul, Int.add_zero]

theorem slfiSam_reproduces_prov_rate (base provRate : Amount) :
    amountEq
      (slfiSamAdjustment (amountMul ⟨5, 100⟩ base) (d 0) (d 1) provRate (d 0) (d 0))
      (amountMul provRate base) = true := by
  change amountEq
    (amountAdd
      (amountSub
        (amountMul
          (amountMul (amountSub (amountMul ⟨5, 100⟩ base) (Amount.ofInt 0)) (Amount.ofInt 1))
          (amountMul ⟨20, 1⟩ provRate))
        (Amount.ofInt 0))
      (Amount.ofInt 0))
    (amountMul provRate base) = true
  unfold amountEq amountAdd amountSub amountMul Amount.ofInt
  simp only [beq_iff_eq, Int.natCast_mul, Int.natCast_one, Nat.mul_one, Nat.one_mul,
    Int.zero_mul, Int.add_zero, Int.sub_zero, Int.mul_one]
  have h20 : (5 : Int) * 20 = 100 := by decide
  calc 5 * base.num * (20 * provRate.num) * ((provRate.den : Int) * (base.den : Int))
      = (5 * 20) * (provRate.num * base.num * ((provRate.den : Int) * (base.den : Int))) := by
          simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
    _ = 100 * (provRate.num * base.num * ((provRate.den : Int) * (base.den : Int))) := by rw [h20]
    _ = provRate.num * base.num * (((100 : Nat) : Int) * (base.den : Int) * (provRate.den : Int)) := by
          change ((100 : Nat) : Int) * (provRate.num * base.num * ((provRate.den : Int) * (base.den : Int))) = _
          simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]

theorem slfiSam_zero_leakage_neutrality (a b c provRate : Amount) :
    amountEq
      (slfiSamAdjustment a b c provRate
        (amountMul (amountMul (amountSub a b) c) (amountMul ⟨20, 1⟩ provRate))
        (d 0))
      (d 0) = true := by
  change amountEq
    (amountAdd
      (amountSub
        (amountMul (amountMul (amountSub a b) c) (amountMul ⟨20, 1⟩ provRate))
        (amountMul (amountMul (amountSub a b) c) (amountMul ⟨20, 1⟩ provRate)))
      (Amount.ofInt 0))
    (Amount.ofInt 0) = true
  unfold amountEq amountAdd amountSub amountMul Amount.ofInt
  simp only [beq_iff_eq, Int.sub_self, Int.zero_mul, Int.add_zero]

end CaLaw.Rules.EtaInputTaxCreditsProperties
