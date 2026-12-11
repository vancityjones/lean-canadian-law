import CaLaw.Rules.DividendsIntegration
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.DividendsIntegrationProperties: dividends and
corporate-shareholder integration properties proved over the full input range

Full-range constructive kernel proofs for the `ita-dividends-integration`
block (Income Tax Act ss. 82, 83, 89, 112, 121, 129, 184, 185.1, 186-187),
stated on the slice's own evaluation functions over all rational `Amount`
inputs with positive denominators (`Pos`):

1. **Dividend gross-up & tax credit integration (`ss. 82(1)(b), 121`):**
   exact rational identities `eligDtc (eligGrossUp D) = (57/275) · D` and
   `nonEligDtc (nonEligGrossUp D) = (27/260) · D`, non-negativity,
   monotonicity, and full-range dominance of the eligible DTC over the
   non-eligible DTC per dollar of cash dividend (`57/275 > 27/260`).
2. **Late capital dividend election penalty (`s. 83(4)`):** non-negativity,
   percentage and cap upper bounds, and the exact `$50,000` dividend
   crossover where the `$500 × months / 12` cap binds on the full range.
3. **GRIP negative witness & EEDD clamping (`s. 89(1)`):** constructive
   witness that GRIP's explicit `"positive or negative amount"` (bare `sub`,
   displacing `s. 257`) can be strictly negative, plus full-range proof
   that the `greater 0 GRIP` clamp in EEDD para (a) caps EEDD at
   `totalEligPaid` for EVERY `GRIP` (including `GRIP < 0`) and zeroes EEDD
   when `GRIP ≥ totalEligPaid`; plus non-CCPC LRIP zero safe harbour and
   upper bound.
4. **Asymmetric ERDTOH / NERDTOH dividend refund waterfall (`s. 129(1)(a)`):**
   non-negativity, exact pool conservation (`refund ≤ ERDTOH + NERDTOH`),
   exact `38 1/3%` rate conservation (`refund ≤ (115/300) · (elig + nonElig)`),
   eligible-only isolation (`nonElig = 0 ⇒ refund = min((115/300)·elig, ERDTOH)`,
   never touching NERDTOH), and non-eligible full spillover waterfall
   (`elig = 0 ⇒ refund = min((115/300)·nonElig, NERDTOH + ERDTOH)`).
5. **Part IV ↔ s. 129 integration neutrality (`ss. 186(1), 129(1)(a), 129(4.2)`):**
   exact zero-leakage pass-through neutrality for non-connected assessable
   dividends (`partIvTax D = dividendRefund D 0 (partIvTax D) 0`), exact
   1-for-1 tier neutrality for wholly-owned connected subsidiaries, and
   proof that `s. 129(4.2)` absorbs Part IV loss claims against NERDTOH
   first before touching ERDTOH.
6. **Part III (`s. 184(2)`) & Part III.1 (`s. 185.1(1)`) penalty taxes:**
   non-negativity, zero tax within CDA, monotonicity, and exact `3/2`
   ratio between anti-avoidance para (c) `30%` and standard `20%` rates.
7. **Share stop-loss rules (`s. 112(3)(a)-(b)`):** non-negativity, upper
   bound by raw loss, individual taxable-dividend cushion guarantee
   (`indivStopLoss ≥ taxDivs` whenever `0 ≤ taxDivs ≤ rawLoss`), and
   full-range proof that corporate stop-loss is never gentler than
   individual stop-loss (`corpStopLoss ≤ indivStopLoss`).
-/

namespace CaLaw.Rules

open CaLaw.Rules.DividendsIntegration

private theorem pos_lit {n : Int} {den : Nat} (hd : 0 < den) :
    Pos (⟨n, den⟩ : Amount) := hd

private theorem pos_d (n : Int) : Pos (d n) := Nat.zero_lt_one

private theorem ale_zero_lit {n : Int} {den : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, den⟩ : Amount) := by
  show (0 : Int) * (den : Int) ≤ n * (1 : Int)
  simpa using hn

private theorem amountEq_refl (a : Amount) : amountEq a a = true := by
  rw [amountEq_iff]

private theorem amountEq_symm {a b : Amount} (h : amountEq a b = true) :
    amountEq b a = true := by
  rw [amountEq_iff] at h ⊢
  exact h.symm

private theorem ale_of_eq {a b : Amount} (h : amountEq a b = true) : ale a b :=
  (ale_of_amountEq h).1

private theorem amountAdd_comm_eq (a b : Amount) :
    amountEq (amountAdd a b) (amountAdd b a) = true := by
  rw [amountEq_iff]
  show (a.num * (b.den : Int) + b.num * (a.den : Int)) * ((b.den * a.den : Nat) : Int) =
       (b.num * (a.den : Int) + a.num * (b.den : Int)) * ((a.den * b.den : Nat) : Int)
  rw [Int.add_comm (a.num * (b.den : Int)) (b.num * (a.den : Int)), Nat.mul_comm b.den a.den]

private theorem amountEq_of_le_le {a b : Amount} (h1 : ale a b) (h2 : ale b a) :
    amountEq a b = true := by
  rw [amountEq_iff]
  exact Int.le_antisymm h1 h2

private theorem ale_max_left (a b : Amount) : ale a (amountMax a b) := by
  unfold amountMax
  by_cases h : amountLe a b = true
  · rw [if_pos h]; exact (le_iff a b).mp h
  · rw [if_neg h]; exact ale_refl a

private theorem ale_max_right (a b : Amount) : ale b (amountMax a b) := by
  unfold amountMax
  by_cases h : amountLe a b = true
  · rw [if_pos h]; exact ale_refl b
  · rw [if_neg h]
    have hnot : ¬ ale a b := fun h1 => h ((le_iff a b).mpr h1)
    exact Int.le_of_lt (lt_of_not_ale hnot)

private theorem ale_add_right_nonneg {a b : Amount}
    (hb : ale (Amount.ofInt 0) b) : ale a (amountAdd a b) := by
  show a.num * ((a.den * b.den : Nat) : Int) ≤
       (a.num * (b.den : Int) + b.num * (a.den : Int)) * (a.den : Int)
  have hbn : (0 : Int) ≤ b.num := ale_zero_iff.mp hb
  have had : (0 : Int) ≤ (a.den : Int) := Int.natCast_nonneg a.den
  have hprod : (0 : Int) ≤ b.num * (a.den : Int) * (a.den : Int) :=
    Int.mul_nonneg (Int.mul_nonneg hbn had) had
  rw [Int.natCast_mul, Int.add_mul]
  have h1 : a.num * ((a.den : Int) * (b.den : Int)) =
      a.num * (b.den : Int) * (a.den : Int) := by
    rw [Int.mul_comm (a.den : Int) (b.den : Int), Int.mul_assoc]
  rw [h1]
  omega

private theorem add_nonneg {a b : Amount}
    (ha : ale (Amount.ofInt 0) a) (hb : ale (Amount.ofInt 0) b) :
    ale (Amount.ofInt 0) (amountAdd a b) := by
  show (0 : Int) * ((a.den * b.den : Nat) : Int) ≤
       (a.num * (b.den : Int) + b.num * (a.den : Int)) * (1 : Int)
  have han : (0 : Int) ≤ a.num := ale_zero_iff.mp ha
  have hbn : (0 : Int) ≤ b.num := ale_zero_iff.mp hb
  have had : (0 : Int) ≤ (a.den : Int) := Int.natCast_nonneg a.den
  have hbd : (0 : Int) ≤ (b.den : Int) := Int.natCast_nonneg b.den
  have h1 := Int.mul_nonneg han hbd
  have h2 := Int.mul_nonneg hbn had
  omega

private theorem mul_le_left_of_le_one {a s : Amount}
    (ha : ale (Amount.ofInt 0) a) (hs : ale s (Amount.ofInt 1)) :
    ale (amountMul a s) a := by
  show (a.num * s.num) * (a.den : Int) ≤ a.num * ((a.den * s.den : Nat) : Int)
  simp only [Int.natCast_mul]
  have hs' : s.num ≤ (s.den : Int) := by
    have : s.num * (1 : Int) ≤ (1 : Int) * (s.den : Int) := hs
    omega
  have han : (0 : Int) ≤ a.num := ale_zero_iff.mp ha
  have had : (0 : Int) ≤ (a.den : Int) := Int.natCast_nonneg a.den
  have hfac : (0 : Int) ≤ a.num * (a.den : Int) := Int.mul_nonneg han had
  have hmul := Int.mul_le_mul_of_nonneg_left hs' hfac
  have h1 : a.num * (a.den : Int) * s.num = a.num * s.num * (a.den : Int) := by ac_rfl
  have h2 : a.num * (a.den : Int) * (s.den : Int) = a.num * ((a.den : Int) * (s.den : Int)) := by ac_rfl
  rw [h1, h2] at hmul
  exact hmul

private theorem add_zero_left_eq (a : Amount) :
    amountEq (amountAdd (Amount.ofInt 0) a) a = true := by
  rw [amountEq_iff]
  show (0 * (a.den : Int) + a.num * (1 : Int)) * (a.den : Int) =
       a.num * ((1 * a.den : Nat) : Int)
  simp

private theorem mul_zero_right_eq (r : Amount) :
    amountEq (amountMul r (Amount.ofInt 0)) (Amount.ofInt 0) = true := by
  rw [amountEq_iff]
  show (r.num * 0) * (1 : Int) = (0 : Int) * ((r.den * 1 : Nat) : Int)
  simp

private theorem mul_one_left_eq (a : Amount) :
    amountEq (amountMul (Amount.ofInt 1) a) a = true := by
  rw [amountEq_iff]
  show (1 * a.num) * (a.den : Int) = a.num * ((1 * a.den : Nat) : Int)
  simp

private theorem excess_zero_right_eq {a : Amount} (ha : ale (Amount.ofInt 0) a) :
    amountEq (amountExcess a (Amount.ofInt 0)) a = true := by
  unfold amountExcess amountMax
  have hsub : amountEq (amountSub a (Amount.ofInt 0)) a = true := by
    rw [amountEq_iff]
    show (a.num * (1 : Int) - 0 * (a.den : Int)) * (a.den : Int) =
         a.num * ((a.den * 1 : Nat) : Int)
    simp
  have hle : amountLe (Amount.ofInt 0) (amountSub a (Amount.ofInt 0)) = true := by
    rw [le_iff]
    show (0 : Int) * ((a.den * 1 : Nat) : Int) ≤
         (a.num * (1 : Int) - 0 * (a.den : Int)) * (1 : Int)
    have han : (0 : Int) ≤ a.num := ale_zero_iff.mp ha
    simpa using han
  rw [if_pos hle]
  exact hsub

private theorem amountMin_eq_of_eq {a1 a2 b1 b2 : Amount}
    (ha1 : Pos a1) (ha2 : Pos a2) (hb1 : Pos b1) (hb2 : Pos b2)
    (h1 : amountEq a1 a2 = true) (h2 : amountEq b1 b2 = true) :
    amountEq (amountMin a1 b1) (amountMin a2 b2) = true := by
  have hle12 : ale a1 a2 := ale_of_eq h1
  have hle21 : ale a2 a1 := ale_of_eq (amountEq_symm h1)
  have hleb12 : ale b1 b2 := ale_of_eq h2
  have hleb21 : ale b2 b1 := ale_of_eq (amountEq_symm h2)
  apply amountEq_of_le_le
  · exact ale_trans (pos_min ha1 hb2)
      (min_mono_right hb1 hleb12) (min_mono_left ha1 hle12)
  · exact ale_trans (pos_min ha2 hb1)
      (min_mono_right hb2 hleb21) (min_mono_left ha2 hle21)

private theorem amountAdd_eq_of_eq {a1 a2 b1 b2 : Amount}
    (ha1 : Pos a1) (ha2 : Pos a2) (hb1 : Pos b1) (hb2 : Pos b2)
    (h1 : amountEq a1 a2 = true) (h2 : amountEq b1 b2 = true) :
    amountEq (amountAdd a1 b1) (amountAdd a2 b2) = true := by
  apply amountEq_of_le_le
  · exact ale_trans (pos_add ha2 hb1)
      (add_mono_left (ale_of_eq h1)) (add_mono_right (ale_of_eq h2))
  · exact ale_trans (pos_add ha1 hb2)
      (add_mono_left (ale_of_eq (amountEq_symm h1)))
      (add_mono_right (ale_of_eq (amountEq_symm h2)))

private theorem add_excess_le_of_le {x y : Amount}
    (hxy : ale y x) :
    amountEq (amountAdd y (amountExcess x y)) x = true := by
  unfold amountExcess amountMax
  have hsub0 : amountLe (Amount.ofInt 0) (amountSub x y) = true :=
    (le_iff _ _).mpr (sub_nonneg_of_le hxy)
  rw [if_pos hsub0, amountEq_iff]
  show (y.num * ((x.den * y.den : Nat) : Int) +
        (x.num * (y.den : Int) - y.num * (x.den : Int)) * (y.den : Int)) * (x.den : Int) =
       x.num * ((y.den * (x.den * y.den) : Nat) : Int)
  simp only [Int.natCast_mul]
  rw [Int.sub_mul, Int.add_mul, Int.sub_mul]
  have h1 : y.num * ((x.den : Int) * (y.den : Int)) * (x.den : Int) =
      y.num * (x.den : Int) * (y.den : Int) * (x.den : Int) := by
    rw [Int.mul_assoc y.num (x.den : Int) (y.den : Int)]
  have h2 : x.num * (y.den : Int) * (y.den : Int) * (x.den : Int) =
      x.num * ((y.den : Int) * ((x.den : Int) * (y.den : Int))) := by
    ac_rfl
  rw [h1, h2]
  omega

private theorem add_min_excess_eq_left {a b : Amount} (ha : Pos a) (hb : Pos b) :
    amountEq (amountAdd (amountMin a b) (amountExcess a b)) a = true := by
  unfold amountMin
  by_cases h : amountLe a b = true
  · rw [if_pos h]
    have hab : ale a b := (le_iff a b).mp h
    have hex0 : amountEq (amountExcess a b) (Amount.ofInt 0) = true := excess_eq_zero hab
    have hstep := amountAdd_eq_of_eq ha ha (pos_excess ha hb) (pos_lit (by omega))
      (amountEq_refl a) hex0
    apply amountEq_of_le_le
    · exact ale_trans (pos_add ha (pos_lit (by omega)))
        (ale_of_eq hstep) (ale_of_eq add_zero_amountEq)
    · exact ale_trans (pos_add ha (pos_lit (by omega)))
        (ale_of_eq (amountEq_symm add_zero_amountEq))
        (ale_of_eq (amountEq_symm hstep))
  · rw [if_neg h]
    have hba : ale b a := by
      have hnot : ¬ ale a b := fun h1 => h ((le_iff a b).mpr h1)
      exact Int.le_of_lt (lt_of_not_ale hnot)
    exact add_excess_le_of_le hba

private theorem mul_add_dist_eq (r a b : Amount) :
    amountEq (amountAdd (amountMul r a) (amountMul r b))
             (amountMul r (amountAdd a b)) = true := by
  rw [amountEq_iff]
  show ((r.num * a.num) * ((r.den * b.den : Nat) : Int) +
        (r.num * b.num) * ((r.den * a.den : Nat) : Int)) *
          ((r.den * (a.den * b.den) : Nat) : Int) =
       (r.num * (a.num * (b.den : Int) + b.num * (a.den : Int))) *
          (((r.den * a.den) * (r.den * b.den) : Nat) : Int)
  simp only [Int.natCast_mul]
  rw [Int.add_mul, Int.mul_add, Int.add_mul]
  have h1 : r.num * a.num * ((r.den : Int) * (b.den : Int)) * ((r.den : Int) * ((a.den : Int) * (b.den : Int))) =
      r.num * (a.num * (b.den : Int)) * ((r.den : Int) * (a.den : Int) * ((r.den : Int) * (b.den : Int))) := by
    ac_rfl
  have h2 : r.num * b.num * ((r.den : Int) * (a.den : Int)) * ((r.den : Int) * ((a.den : Int) * (b.den : Int))) =
      r.num * (b.num * (a.den : Int)) * ((r.den : Int) * (a.den : Int) * ((r.den : Int) * (b.den : Int))) := by
    ac_rfl
  rw [h1, h2]

private theorem add_assoc_eq (a b c : Amount) :
    amountEq (amountAdd a (amountAdd b c)) (amountAdd (amountAdd a b) c) = true := by
  rw [amountEq_iff]
  show (a.num * ((b.den * c.den : Nat) : Int) +
        (b.num * (c.den : Int) + c.num * (b.den : Int)) * (a.den : Int)) *
          (((a.den * b.den) * c.den : Nat) : Int) =
       ((a.num * (b.den : Int) + b.num * (a.den : Int)) * (c.den : Int) +
        c.num * ((a.den * b.den : Nat) : Int)) *
          ((a.den * (b.den * c.den) : Nat) : Int)
  simp only [Int.natCast_mul]
  rw [Int.add_mul, Int.add_mul, Int.add_mul, Int.add_mul, Int.add_mul, Int.add_mul]
  have h1 : a.num * ((b.den : Int) * (c.den : Int)) * ((a.den : Int) * (b.den : Int) * (c.den : Int)) =
      a.num * (b.den : Int) * (c.den : Int) * ((a.den : Int) * ((b.den : Int) * (c.den : Int))) := by ac_rfl
  have h2 : b.num * (c.den : Int) * (a.den : Int) * ((a.den : Int) * (b.den : Int) * (c.den : Int)) =
      b.num * (a.den : Int) * (c.den : Int) * ((a.den : Int) * ((b.den : Int) * (c.den : Int))) := by ac_rfl
  have h3 : c.num * (b.den : Int) * (a.den : Int) * ((a.den : Int) * (b.den : Int) * (c.den : Int)) =
      c.num * ((a.den : Int) * (b.den : Int)) * ((a.den : Int) * ((b.den : Int) * (c.den : Int))) := by ac_rfl
  rw [h1, h2, h3]
  exact (Int.add_assoc _ _ _).symm

-- =====================================================================
-- 1. s. 82(1)(b) + s. 121: GROSS-UP & DIVIDEND TAX CREDIT IDENTITIES
-- =====================================================================

theorem eligGrossUp_nonneg {D : Amount} (hD : ale (d 0) D) :
    ale (d 0) (eligGrossUp D) :=
  mul_nonneg (ale_zero_lit (by omega)) hD

theorem eligGrossUp_mono {D1 D2 : Amount} (h : ale D1 D2) :
    ale (eligGrossUp D1) (eligGrossUp D2) :=
  mul_mono_right (ale_zero_lit (by omega)) h

theorem nonEligGrossUp_nonneg {D : Amount} (hD : ale (d 0) D) :
    ale (d 0) (nonEligGrossUp D) :=
  mul_nonneg (ale_zero_lit (by omega)) hD

theorem nonEligGrossUp_mono {D1 D2 : Amount} (h : ale D1 D2) :
    ale (nonEligGrossUp D1) (nonEligGrossUp D2) :=
  mul_mono_right (ale_zero_lit (by omega)) h

theorem eligDtc_nonneg {gu : Amount} (hgu : ale (d 0) gu) :
    ale (d 0) (eligDtc gu) :=
  mul_nonneg (ale_zero_lit (by omega)) hgu

theorem eligDtc_mono {gu1 gu2 : Amount} (h : ale gu1 gu2) :
    ale (eligDtc gu1) (eligDtc gu2) :=
  mul_mono_right (ale_zero_lit (by omega)) h

theorem nonEligDtc_nonneg {gu : Amount} (hgu : ale (d 0) gu) :
    ale (d 0) (nonEligDtc gu) :=
  mul_nonneg (ale_zero_lit (by omega)) hgu

theorem nonEligDtc_mono {gu1 gu2 : Amount} (h : ale gu1 gu2) :
    ale (nonEligDtc gu1) (nonEligDtc gu2) :=
  mul_mono_right (ale_zero_lit (by omega)) h

/-- Exact federal eligible DTC integration identity (post-2011):
    `(6/11) × (38/100) × D = (57/275) × D` for every rational amount `D`. -/
theorem eligDtc_of_eligGrossUp_exact (D : Amount) :
    amountEq (eligDtc (eligGrossUp D)) (amountMul ⟨57, 275⟩ D) = true := by
  rw [amountEq_iff]
  show (6 * (38 * D.num)) * ((275 * D.den : Nat) : Int) =
       (57 * D.num) * ((11 * (100 * D.den) : Nat) : Int)
  simp only [Int.natCast_mul]
  change (6 : Int) * (38 * D.num) * (275 * (D.den : Int)) =
         (57 : Int) * D.num * (11 * (100 * (D.den : Int)))
  have h1 : (6 : Int) * (38 * D.num) * ((275 : Int) * (D.den : Int)) =
         (6 * 38 * 275 : Int) * (D.num * (D.den : Int)) := by ac_rfl
  have h2 : (57 : Int) * D.num * ((11 : Int) * ((100 : Int) * (D.den : Int))) =
         (57 * 11 * 100 : Int) * (D.num * (D.den : Int)) := by ac_rfl
  rw [h1, h2]
  rfl

/-- Exact federal non-eligible DTC integration identity (post-2018):
    `(9/13) × (15/100) × D = (27/260) × D` for every rational amount `D`. -/
theorem nonEligDtc_of_nonEligGrossUp_exact (D : Amount) :
    amountEq (nonEligDtc (nonEligGrossUp D)) (amountMul ⟨27, 260⟩ D) = true := by
  rw [amountEq_iff]
  show (9 * (15 * D.num)) * ((260 * D.den : Nat) : Int) =
       (27 * D.num) * ((13 * (100 * D.den) : Nat) : Int)
  simp only [Int.natCast_mul]
  change (9 : Int) * (15 * D.num) * (260 * (D.den : Int)) =
         (27 : Int) * D.num * (13 * (100 * (D.den : Int)))
  have h1 : (9 : Int) * (15 * D.num) * ((260 : Int) * (D.den : Int)) =
         (9 * 15 * 260 : Int) * (D.num * (D.den : Int)) := by ac_rfl
  have h2 : (27 : Int) * D.num * ((13 : Int) * ((100 : Int) * (D.den : Int))) =
         (27 * 13 * 100 : Int) * (D.num * (D.den : Int)) := by ac_rfl
  rw [h1, h2]
  rfl

/-- Eligible DTC always equals or exceeds non-eligible DTC per dollar of
    cash dividend (`57/275 > 27/260`) on all nonnegative cash dividends. -/
theorem eligDtc_ge_nonEligDtc {D : Amount} (hD : ale (d 0) D) :
    ale (nonEligDtc (nonEligGrossUp D)) (eligDtc (eligGrossUp D)) := by
  show (9 * (15 * D.num)) * ((11 * (100 * D.den) : Nat) : Int) ≤
       (6 * (38 * D.num)) * ((13 * (100 * D.den) : Nat) : Int)
  simp only [Int.natCast_mul]
  change (9 : Int) * (15 * D.num) * (11 * (100 * (D.den : Int))) ≤
         (6 : Int) * (38 * D.num) * (13 * (100 * (D.den : Int)))
  have hDn : (0 : Int) ≤ D.num := ale_zero_iff.mp hD
  have hDd : (0 : Int) ≤ (D.den : Int) := Int.natCast_nonneg D.den
  have hprod : (0 : Int) ≤ D.num * (D.den : Int) := Int.mul_nonneg hDn hDd
  have h1 : (9 : Int) * (15 * D.num) * ((11 : Int) * ((100 : Int) * (D.den : Int))) =
      148500 * (D.num * (D.den : Int)) := by ac_rfl
  have h2 : (6 : Int) * (38 * D.num) * ((13 : Int) * ((100 : Int) * (D.den : Int))) =
      296400 * (D.num * (D.den : Int)) := by ac_rfl
  rw [h1, h2]
  omega

-- =====================================================================
-- 2. s. 83(4): LATE CAPITAL DIVIDEND ELECTION PENALTY & $50,000 CROSSOVER
-- =====================================================================

theorem lateCdaPenalty_nonneg {divAmt m : Amount}
    (hdiv : ale (d 0) divAmt) (hm : ale (d 0) m) :
    ale (d 0) (lateCdaPenalty divAmt m) :=
  min_nonneg
    (mul_nonneg (ale_zero_lit (by omega)) (mul_nonneg hdiv hm))
    (mul_nonneg (ale_zero_lit (by omega)) hm)

theorem lateCdaPenalty_le_pct (divAmt m : Amount) :
    ale (lateCdaPenalty divAmt m) (amountMul ⟨1, 1200⟩ (amountMul divAmt m)) :=
  min_le_left

theorem lateCdaPenalty_le_cap (divAmt m : Amount) :
    ale (lateCdaPenalty divAmt m) (amountMul ⟨500, 12⟩ m) :=
  min_le_right

/-- Above `$50,000` dividend (`divAmt ≥ 50000`, `m ≥ 0`), the `$500 × m / 12`
    cap in s. 83(4)(b) always binds. -/
theorem lateCdaPenalty_crossover_50000 {divAmt m : Amount}
    (hdiv : ale (d 50000) divAmt) (hm : ale (d 0) m) :
    amountEq (lateCdaPenalty divAmt m) (amountMul ⟨500, 12⟩ m) = true := by
  unfold lateCdaPenalty
  dsimp [ruleFormula, rule_DIV_83_4, evalExpr, lookupAmount]
  have hcap_le_pct : ale (amountMul ⟨500, 12⟩ m)
      (amountMul ⟨1, 1200⟩ (amountMul divAmt m)) := by
    show (500 * m.num) * ((1200 * (divAmt.den * m.den) : Nat) : Int) ≤
         (1 * (divAmt.num * m.num)) * ((12 * m.den : Nat) : Int)
    simp only [Int.natCast_mul]
    have h50k : 50000 * (divAmt.den : Int) ≤ divAmt.num := by
      have : (50000 : Int) * (divAmt.den : Int) ≤ divAmt.num * (1 : Int) := hdiv
      omega
    have hmn : (0 : Int) ≤ m.num := ale_zero_iff.mp hm
    have hmd : (0 : Int) ≤ (m.den : Int) := Int.natCast_nonneg m.den
    have hfac : (0 : Int) ≤ 12 * (m.num * (m.den : Int)) :=
      Int.mul_nonneg (by omega) (Int.mul_nonneg hmn hmd)
    have hmul := Int.mul_le_mul_of_nonneg_right h50k hfac
    have h1 : 50000 * (divAmt.den : Int) * (12 * (m.num * (m.den : Int))) =
        500 * m.num * (1200 * ((divAmt.den : Int) * (m.den : Int))) := by
      have hc : (50000 : Int) * 12 = 500 * 1200 := by decide
      calc 50000 * (divAmt.den : Int) * (12 * (m.num * (m.den : Int)))
          = (50000 * 12) * ((divAmt.den : Int) * m.num * (m.den : Int)) := by ac_rfl
        _ = (500 * 1200) * ((divAmt.den : Int) * m.num * (m.den : Int)) := by rw [hc]
        _ = 500 * m.num * (1200 * ((divAmt.den : Int) * (m.den : Int))) := by ac_rfl
    have h2 : divAmt.num * (12 * (m.num * (m.den : Int))) =
        1 * (divAmt.num * m.num) * (12 * (m.den : Int)) := by ac_rfl
    rw [h1, h2] at hmul
    exact hmul
  apply amountEq_of_le_le min_le_right
  unfold amountMin
  by_cases h : amountLe (amountMul ⟨1, 1200⟩ (amountMul divAmt m)) (amountMul ⟨500, 12⟩ m) = true
  · rw [if_pos h]; exact hcap_le_pct
  · rw [if_neg h]; exact ale_refl _

/-- Up to `$50,000` dividend (`divAmt ≤ 50000`, `m ≥ 0`), the `1% per annum`
    branch in s. 83(4)(a) governs. -/
theorem lateCdaPenalty_below_50000 {divAmt m : Amount}
    (hdiv : ale divAmt (d 50000)) (hm : ale (d 0) m) :
    amountEq (lateCdaPenalty divAmt m)
      (amountMul ⟨1, 1200⟩ (amountMul divAmt m)) = true := by
  unfold lateCdaPenalty
  dsimp [ruleFormula, rule_DIV_83_4, evalExpr, lookupAmount]
  have hpct_le_cap : ale (amountMul ⟨1, 1200⟩ (amountMul divAmt m))
      (amountMul ⟨500, 12⟩ m) := by
    show (1 * (divAmt.num * m.num)) * ((12 * m.den : Nat) : Int) ≤
         (500 * m.num) * ((1200 * (divAmt.den * m.den) : Nat) : Int)
    simp only [Int.natCast_mul]
    have h50k : divAmt.num ≤ 50000 * (divAmt.den : Int) := by
      have : divAmt.num * (1 : Int) ≤ (50000 : Int) * (divAmt.den : Int) := hdiv
      omega
    have hmn : (0 : Int) ≤ m.num := ale_zero_iff.mp hm
    have hmd : (0 : Int) ≤ (m.den : Int) := Int.natCast_nonneg m.den
    have hfac : (0 : Int) ≤ 12 * (m.num * (m.den : Int)) :=
      Int.mul_nonneg (by omega) (Int.mul_nonneg hmn hmd)
    have hmul := Int.mul_le_mul_of_nonneg_right h50k hfac
    have h1 : divAmt.num * (12 * (m.num * (m.den : Int))) =
        1 * (divAmt.num * m.num) * (12 * (m.den : Int)) := by ac_rfl
    have h2 : 50000 * (divAmt.den : Int) * (12 * (m.num * (m.den : Int))) =
        500 * m.num * (1200 * ((divAmt.den : Int) * (m.den : Int))) := by
      have hc : (50000 : Int) * 12 = 500 * 1200 := by decide
      calc 50000 * (divAmt.den : Int) * (12 * (m.num * (m.den : Int)))
          = (50000 * 12) * ((divAmt.den : Int) * m.num * (m.den : Int)) := by ac_rfl
        _ = (500 * 1200) * ((divAmt.den : Int) * m.num * (m.den : Int)) := by rw [hc]
        _ = 500 * m.num * (1200 * ((divAmt.den : Int) * (m.den : Int))) := by ac_rfl
    rw [h1, h2] at hmul
    exact hmul
  rw [min_eq_left_of_le ((le_iff _ _).mpr hpct_le_cap)]
  exact amountEq_refl _

-- =====================================================================
-- 3. s. 89(1): NEGATIVE GRIP WITNESS & EEDD CLAMPING / LRIP SAFE HARBOUR
-- =====================================================================

/-- Constructive witness proving that `s. 89(1)` GRIP's explicit
    `"positive or negative amount"` (bare `sub`, displacing `s. 257`)
    produces a strictly negative balance (`-15,000`). -/
theorem grip_can_be_negative_witness :
    amountEq (ccpcGrip (d 10000) ⟨72, 100⟩ (d 0) (d 0) (d 0) (d 25000) (d 0) (d 0) (d 0))
      (d (-15000)) = true := by decide

theorem ccpcEedd_nonneg {A grip share : Amount} (hshare : ale (d 0) share) :
    ale (d 0) (ccpcEedd A grip share) :=
  mul_nonneg excess_nonneg hshare

/-- For ANY `grip` (including negative GRIP), the `greater 0 GRIP` clamp
    in s. 89(1) EEDD para (a) ensures EEDD never exceeds total eligible
    dividends paid `A` whenever `0 ≤ share ≤ 1`. -/
theorem ccpcEedd_le_total_div {A grip share : Amount}
    (hA : Pos A) (hgrip : Pos grip) (hA0 : ale (d 0) A)
    (hs1 : ale share (d 1)) :
    ale (ccpcEedd A grip share) A := by
  unfold ccpcEedd
  dsimp [ruleFormula, rule_DIV_89_1_EEDD_A, evalExpr, lookupAmount]
  have hm0 : ale (d 0) (amountMax (d 0) grip) := ale_max_left (d 0) grip
  have hex_le_A : ale (amountExcess A (amountMax (d 0) grip)) A :=
    excess_le_left hA0 hm0
  exact ale_trans (pos_excess hA (pos_max (pos_lit (by omega)) hgrip))
    (mul_le_left_of_le_one excess_nonneg hs1) hex_le_A

/-- When GRIP covers all eligible dividends paid (`A ≤ grip`), a CCPC's
    excessive eligible dividend designation is zero. -/
theorem ccpcEedd_zero_when_grip_covers {A grip share : Amount}
    (hgrip : Pos grip) (hcov : ale A grip) :
    amountEq (ccpcEedd A grip share) (d 0) = true := by
  unfold ccpcEedd
  dsimp [ruleFormula, rule_DIV_89_1_EEDD_A, evalExpr, lookupAmount]
  have hAleMax : ale A (amountMax (d 0) grip) :=
    ale_trans hgrip hcov (ale_max_right (d 0) grip)
  have hex0 : amountEq (amountExcess A (amountMax (d 0) grip)) (d 0) = true :=
    excess_eq_zero hAleMax
  rw [amountEq_iff] at hex0 ⊢
  show ((amountExcess A (amountMax (d 0) grip)).num * share.num) * (1 : Int) =
       (0 : Int) * (((amountExcess A (amountMax (d 0) grip)).den * share.den : Nat) : Int)
  have hnum0 : (amountExcess A (amountMax (d 0) grip)).num = 0 := by
    have : (amountExcess A (amountMax (d 0) grip)).num * (1 : Int) =
           (0 : Int) * ((amountExcess A (amountMax (d 0) grip)).den : Int) := hex0
    omega
  rw [hnum0]
  simp

theorem nonCcpcEedd_nonneg {A lrip share : Amount}
    (hA0 : ale (d 0) A) (hlrip0 : ale (d 0) lrip) (hshare : ale (d 0) share) :
    ale (d 0) (nonCcpcEedd A lrip share) :=
  mul_nonneg (min_nonneg hA0 hlrip0) hshare

/-- Zero-LRIP safe harbour: when a non-CCPC's LRIP is zero, its EEDD under
    s. 89(1) paragraph (b) is zero for every nonnegative dividend. -/
theorem nonCcpcEedd_zero_when_lrip_zero {A share : Amount} (hA0 : ale (d 0) A) :
    amountEq (nonCcpcEedd A (d 0) share) (d 0) = true := by
  unfold nonCcpcEedd
  dsimp [ruleFormula, rule_DIV_89_1_EEDD_B, evalExpr, lookupAmount]
  have hmin0 : amountEq (amountMin A (d 0)) (d 0) = true :=
    amountEq_of_le_le min_le_right (min_nonneg hA0 (ale_refl (d 0)))
  rw [amountEq_iff] at hmin0 ⊢
  show ((amountMin A (d 0)).num * share.num) * (1 : Int) =
       (0 : Int) * (((amountMin A (d 0)).den * share.den : Nat) : Int)
  have hnum0 : (amountMin A (d 0)).num = 0 := by
    have : (amountMin A (d 0)).num * (1 : Int) = (0 : Int) * ((amountMin A (d 0)).den : Int) := hmin0
    omega
  rw [hnum0]
  simp

theorem nonCcpcEedd_le_lrip {A lrip share : Amount}
    (hA : Pos A) (hlrip : Pos lrip) (hA0 : ale (d 0) A)
    (hlrip0 : ale (d 0) lrip) (hs1 : ale share (d 1)) :
    ale (nonCcpcEedd A lrip share) lrip := by
  unfold nonCcpcEedd
  dsimp [ruleFormula, rule_DIV_89_1_EEDD_B, evalExpr, lookupAmount]
  exact ale_trans (pos_min hA hlrip)
    (mul_le_left_of_le_one (min_nonneg hA0 hlrip0) hs1)
    min_le_right

-- =====================================================================
-- 4. s. 129(1)(a): ASYMMETRIC ERDTOH / NERDTOH DIVIDEND REFUND WATERFALL
-- =====================================================================

theorem dividendRefund_nonneg {e ne E N : Amount}
    (he : ale (d 0) e) (hne : ale (d 0) ne)
    (hE : ale (d 0) E) (hN : ale (d 0) N) :
    ale (d 0) (dividendRefund e ne E N) := by
  unfold dividendRefund
  dsimp [ruleFormula, rule_DIV_129_1A, evalExpr, lookupAmount]
  exact add_nonneg
    (min_nonneg (mul_nonneg (ale_zero_lit (by omega)) he) hE)
    (add_nonneg
      (min_nonneg (mul_nonneg (ale_zero_lit (by omega)) hne) hN)
      (min_nonneg excess_nonneg excess_nonneg))

/-- Pool conservation: a corporation's s. 129(1)(a) dividend refund never
    exceeds `ERDTOH + NERDTOH` across the entire nonnegative input range. -/
theorem dividendRefund_le_total_rdtoh {e ne E N : Amount}
    (heP : Pos e) (hneP : Pos ne) (hEP : Pos E) (hNP : Pos N) :
    ale (dividendRefund e ne E N) (amountAdd E N) := by
  unfold dividendRefund
  dsimp [ruleFormula, rule_DIV_129_1A, evalExpr, lookupAmount]
  let rE := amountMul ⟨115, 300⟩ e
  let rNE := amountMul ⟨115, 300⟩ ne
  let mE := amountMin rE E
  let mN := amountMin rNE N
  let spill := amountMin (amountExcess rNE N) (amountExcess E mE)
  have hrEP : Pos rE := pos_mul (pos_lit (by omega)) heP
  have hrNEP : Pos rNE := pos_mul (pos_lit (by omega)) hneP
  have hmEP : Pos mE := pos_min hrEP hEP
  have hmNP : Pos mN := pos_min hrNEP hNP
  have hspP : Pos spill := pos_min (pos_excess hrNEP hNP) (pos_excess hEP hmEP)
  -- spill ≤ excess E mE, and mN ≤ N
  have hsp_le : ale spill (amountExcess E mE) := min_le_right
  have hmN_le : ale mN N := min_le_right
  -- mE + (mN + spill) ≤ mE + (N + excess E mE) = (mE + excess E mE) + N = E + N
  have h1 : ale (amountAdd mN spill) (amountAdd N (amountExcess E mE)) :=
    ale_trans (pos_add hNP hspP) (add_mono_left hmN_le) (add_mono_right hsp_le)
  have h2 : ale (amountAdd mE (amountAdd mN spill))
      (amountAdd mE (amountAdd N (amountExcess E mE))) := add_mono_right h1
  have h3 : amountEq (amountAdd mE (amountAdd N (amountExcess E mE)))
      (amountAdd (amountAdd mE (amountExcess E mE)) N) = true := by
    have hcomm : amountEq (amountAdd N (amountExcess E mE))
        (amountAdd (amountExcess E mE) N) = true := by
      rw [amountEq_iff]
      show (N.num * ((amountExcess E mE).den : Int) + (amountExcess E mE).num * (N.den : Int)) *
           (((amountExcess E mE).den * N.den : Nat) : Int) =
           ((amountExcess E mE).num * (N.den : Int) + N.num * ((amountExcess E mE).den : Int)) *
           ((N.den * (amountExcess E mE).den : Nat) : Int)
      rw [Int.add_comm (N.num * ((amountExcess E mE).den : Int)), Nat.mul_comm]
    have hs1 := amountAdd_eq_of_eq hmEP hmEP (pos_add hNP (pos_excess hEP hmEP))
      (pos_add (pos_excess hEP hmEP) hNP) (amountEq_refl mE) hcomm
    have hs2 := add_assoc_eq mE (amountExcess E mE) N
    apply amountEq_of_le_le
    · exact ale_trans (pos_add hmEP (pos_add (pos_excess hEP hmEP) hNP))
        (ale_of_eq hs1) (ale_of_eq hs2)
    · exact ale_trans (pos_add hmEP (pos_add (pos_excess hEP hmEP) hNP))
        (ale_of_eq (amountEq_symm hs2)) (ale_of_eq (amountEq_symm hs1))
  have hEeq : amountEq (amountAdd mE (amountExcess E mE)) E = true :=
    add_excess_le_of_le min_le_right
  have h4 : ale (amountAdd (amountAdd mE (amountExcess E mE)) N) (amountAdd E N) :=
    add_mono_left (ale_of_eq hEeq)
  exact ale_trans (pos_add (pos_add hmEP (pos_excess hEP hmEP)) hNP)
    (ale_trans (pos_add hmEP (pos_add hNP (pos_excess hEP hmEP))) h2 (ale_of_eq h3))
    h4

/-- Rate conservation: a corporation's s. 129(1)(a) dividend refund never
    exceeds `38 1/3%` (`115/300`) of total taxable dividends paid (`e + ne`). -/
theorem dividendRefund_le_rate_total_divs {e ne E N : Amount}
    (heP : Pos e) (hneP : Pos ne) (hEP : Pos E) (hNP : Pos N) :
    ale (dividendRefund e ne E N) (amountMul ⟨115, 300⟩ (amountAdd e ne)) := by
  unfold dividendRefund
  dsimp [ruleFormula, rule_DIV_129_1A, evalExpr, lookupAmount]
  let rE := amountMul ⟨115, 300⟩ e
  let rNE := amountMul ⟨115, 300⟩ ne
  let mE := amountMin rE E
  let mN := amountMin rNE N
  let spill := amountMin (amountExcess rNE N) (amountExcess E mE)
  have hrEP : Pos rE := pos_mul (pos_lit (by omega)) heP
  have hrNEP : Pos rNE := pos_mul (pos_lit (by omega)) hneP
  have hmNP : Pos mN := pos_min hrNEP hNP
  -- mE ≤ rE, and mN + spill ≤ mN + excess rNE N = rNE
  have h1 : ale (amountAdd mN spill) (amountAdd mN (amountExcess rNE N)) :=
    add_mono_right min_le_left
  have h2 : amountEq (amountAdd mN (amountExcess rNE N)) rNE = true :=
    add_min_excess_eq_left hrNEP hNP
  have h3 : ale (amountAdd mN spill) rNE :=
    ale_trans (pos_add hmNP (pos_excess hrNEP hNP)) h1 (ale_of_eq h2)
  have h4 : ale (amountAdd mE (amountAdd mN spill)) (amountAdd rE rNE) :=
    ale_trans (pos_add hrEP (pos_add hmNP (pos_min (pos_excess hrNEP hNP) (pos_excess hEP (pos_min hrEP hEP)))))
      (add_mono_left min_le_left) (add_mono_right h3)
  exact ale_trans (pos_add hrEP hrNEP) h4 (ale_of_eq (mul_add_dist_eq ⟨115, 300⟩ e ne))

/-- Eligible-only isolation (no reverse spillover): when `nonEligPaid = 0`,
    the s. 129(1)(a) dividend refund equals `min((115/300)·eligPaid, ERDTOH)`
    and NEVER draws from `NERDTOH`, regardless of how large `NERDTOH` is. -/
theorem dividendRefund_elig_only_no_nerdtoh_draw {e E N : Amount}
    (heP : Pos e) (hEP : Pos E) (hNP : Pos N)
    (hN : ale (d 0) N) :
    amountEq (dividendRefund e (d 0) E N) (amountMin (amountMul ⟨115, 300⟩ e) E) = true := by
  unfold dividendRefund
  dsimp [ruleFormula, rule_DIV_129_1A, evalExpr, lookupAmount]
  let rE := amountMul ⟨115, 300⟩ e
  let mE := amountMin rE E
  let r0 := amountMul ⟨115, 300⟩ (d 0)
  let mN := amountMin r0 N
  let sp := amountMin (amountExcess r0 N) (amountExcess E mE)
  have hrEP : Pos rE := pos_mul (pos_lit (by omega)) heP
  have hmEP : Pos mE := pos_min hrEP hEP
  have hr0P : Pos r0 := pos_mul (pos_lit (by omega)) (pos_lit (by omega))
  have hr0z : amountEq r0 (d 0) = true := mul_zero_right_eq ⟨115, 300⟩
  have hr0_le0 : ale r0 (d 0) := ale_of_eq hr0z
  have hr0_ge0 : ale (d 0) r0 := ale_of_eq (amountEq_symm hr0z)
  have hmN_le0 : ale mN (d 0) := ale_trans hr0P min_le_left hr0_le0
  have hmN_ge0 : ale (d 0) mN := min_nonneg hr0_ge0 hN
  have hmN0 : amountEq mN (d 0) = true := amountEq_of_le_le hmN_le0 hmN_ge0
  have hr0_leN : ale r0 N := ale_trans (pos_lit (by omega)) hr0_le0 hN
  have hex0 : amountEq (amountExcess r0 N) (d 0) = true := excess_eq_zero hr0_leN
  have hsp_le0 : ale sp (d 0) := ale_trans (pos_excess hr0P hNP) min_le_left (ale_of_eq hex0)
  have hsp_ge0 : ale (d 0) sp := min_nonneg excess_nonneg excess_nonneg
  have hsp0 : amountEq sp (d 0) = true := amountEq_of_le_le hsp_le0 hsp_ge0
  have hsum0 : amountEq (amountAdd mN sp) (d 0) = true := by
    have hstep := amountAdd_eq_of_eq (pos_min hr0P hNP) (pos_lit (by omega))
      (pos_min (pos_excess hr0P hNP) (pos_excess hEP hmEP)) (pos_lit (by omega))
      hmN0 hsp0
    apply amountEq_of_le_le
    · exact ale_trans (pos_add (pos_lit (by omega)) (pos_lit (by omega)))
        (ale_of_eq hstep) (ale_of_eq add_zero_amountEq)
    · exact ale_trans (pos_add (pos_lit (by omega)) (pos_lit (by omega)))
        (ale_of_eq (amountEq_symm add_zero_amountEq))
        (ale_of_eq (amountEq_symm hstep))
  have htot := amountAdd_eq_of_eq hmEP hmEP
    (pos_add (pos_min hr0P hNP) (pos_min (pos_excess hr0P hNP) (pos_excess hEP hmEP)))
    (pos_lit (by omega)) (amountEq_refl mE) hsum0
  apply amountEq_of_le_le
  · exact ale_trans (pos_add hmEP (pos_lit (by omega)))
      (ale_of_eq htot) (ale_of_eq add_zero_amountEq)
  · exact ale_trans (pos_add hmEP (pos_lit (by omega)))
      (ale_of_eq (amountEq_symm add_zero_amountEq))
      (ale_of_eq (amountEq_symm htot))

/-- Non-eligible spillover waterfall: when `eligPaid = 0`, non-eligible
    taxable dividends drain `NERDTOH` first and spill seamlessly into
    `ERDTOH`, producing exact `min((115/300)·nonEligPaid, NERDTOH + ERDTOH)`. -/
theorem dividendRefund_nonelig_only_waterfall {ne E N : Amount}
    (hneP : Pos ne) (hEP : Pos E) (hNP : Pos N)
    (hE : ale (d 0) E) :
    amountEq (dividendRefund (d 0) ne E N)
      (amountMin (amountMul ⟨115, 300⟩ ne) (amountAdd N E)) = true := by
  unfold dividendRefund
  dsimp [ruleFormula, rule_DIV_129_1A, evalExpr, lookupAmount]
  let r0 := amountMul ⟨115, 300⟩ (d 0)
  let mE := amountMin r0 E
  let rNE := amountMul ⟨115, 300⟩ ne
  let mN := amountMin rNE N
  let exE := amountExcess E mE
  let sp := amountMin (amountExcess rNE N) exE
  have hr0P : Pos r0 := pos_mul (pos_lit (by omega)) (pos_lit (by omega))
  have hmEP : Pos mE := pos_min hr0P hEP
  have hrNEP : Pos rNE := pos_mul (pos_lit (by omega)) hneP
  have hmNP : Pos mN := pos_min hrNEP hNP
  have hexEP : Pos exE := pos_excess hEP hmEP
  have hspP : Pos sp := pos_min (pos_excess hrNEP hNP) hexEP
  -- mE == 0
  have hr0z : amountEq r0 (d 0) = true := mul_zero_right_eq ⟨115, 300⟩
  have hmE0 : amountEq mE (d 0) = true :=
    amountEq_of_le_le (ale_trans hr0P min_le_left (ale_of_eq hr0z))
      (min_nonneg (ale_of_eq (amountEq_symm hr0z)) hE)
  -- exE == E
  have hexE_eq : amountEq exE E = true := by
    have h1 : ale exE E := excess_le_left hE (ale_of_eq (amountEq_symm hmE0))
    have h2 : ale E exE := by
      have hEz := excess_zero_right_eq hE
      have hanti := excess_anti_right hEP hmEP (ale_of_eq hmE0)
      exact ale_trans (pos_excess hEP (pos_lit (by omega)))
        (ale_of_eq (amountEq_symm hEz)) hanti
    exact amountEq_of_le_le h1 h2
  -- Show mE + (mN + sp) == mN + min(excess rNE N, E) == min(rNE, N + E)
  have hsp_eq : amountEq sp (amountMin (amountExcess rNE N) E) = true :=
    amountMin_eq_of_eq (pos_excess hrNEP hNP) (pos_excess hrNEP hNP) hexEP hEP
      (amountEq_refl _) hexE_eq
  have hinner : amountEq (amountAdd mN (amountMin (amountExcess rNE N) E))
      (amountMin rNE (amountAdd N E)) = true := by
    dsimp only [mN]
    unfold amountMin
    by_cases h1 : amountLe rNE N = true
    · -- rNE ≤ N ⇒ excess rNE N = 0, mN = rNE, rNE ≤ N + E
      rw [if_pos h1]
      have hrN : ale rNE N := (le_iff rNE N).mp h1
      have hrNE_le : ale rNE (amountAdd N E) := ale_trans hNP hrN (ale_add_right_nonneg hE)
      rw [if_pos ((le_iff _ _).mpr hrNE_le)]
      have hex0 : amountEq (amountExcess rNE N) (d 0) = true := excess_eq_zero hrN
      have hm0 : amountEq (if amountLe (amountExcess rNE N) E = true then amountExcess rNE N else E) (d 0) = true := by
        have hleE : ale (amountExcess rNE N) E :=
          ale_trans (pos_lit (by omega)) (ale_of_eq hex0) hE
        rw [if_pos ((le_iff _ _).mpr hleE)]
        exact hex0
      have hstep := amountAdd_eq_of_eq hrNEP hrNEP
        (pos_min (pos_excess hrNEP hNP) hEP) (pos_lit (by omega))
        (amountEq_refl rNE) hm0
      apply amountEq_of_le_le
      · exact ale_trans (pos_add hrNEP (pos_lit (by omega)))
          (ale_of_eq hstep) (ale_of_eq add_zero_amountEq)
      · exact ale_trans (pos_add hrNEP (pos_lit (by omega)))
          (ale_of_eq (amountEq_symm add_zero_amountEq))
          (ale_of_eq (amountEq_symm hstep))
    · -- N < rNE ⇒ mN = N
      rw [if_neg h1]
      have hNr : ale N rNE := Int.le_of_lt (lt_of_not_ale fun h => h1 ((le_iff _ _).mpr h))
      have hadd_eq : amountEq (amountAdd N (amountExcess rNE N)) rNE = true :=
        add_excess_le_of_le hNr
      by_cases h2 : amountLe (amountExcess rNE N) E = true
      · rw [if_pos h2]
        have hexE : ale (amountExcess rNE N) E := (le_iff _ _).mp h2
        have hr_le : ale rNE (amountAdd N E) :=
          ale_trans (pos_add hNP (pos_excess hrNEP hNP))
            (ale_of_eq (amountEq_symm hadd_eq)) (add_mono_right hexE)
        rw [if_pos ((le_iff _ _).mpr hr_le)]
        exact hadd_eq
      · rw [if_neg h2]
        have hE_le : ale E (amountExcess rNE N) :=
          Int.le_of_lt (lt_of_not_ale fun h => h2 ((le_iff _ _).mpr h))
        have hNE_le : ale (amountAdd N E) rNE :=
          ale_trans (pos_add hNP (pos_excess hrNEP hNP))
            (add_mono_right hE_le) (ale_of_eq hadd_eq)
        by_cases h3 : amountLe rNE (amountAdd N E) = true
        · rw [if_pos h3]
          exact amountEq_of_le_le hNE_le ((le_iff _ _).mp h3)
        · rw [if_neg h3]
          exact amountEq_refl _
  -- Combine mE == 0 with mN + sp == mN + min(excess rNE N, E) == min(rNE, N + E)
  have hcomb1 : amountEq (amountAdd mN sp) (amountAdd mN (amountMin (amountExcess rNE N) E)) = true :=
    amountAdd_eq_of_eq hmNP hmNP hspP (pos_min (pos_excess hrNEP hNP) hEP) (amountEq_refl mN) hsp_eq
  have hcomb2 : amountEq (amountAdd mN sp) (amountMin rNE (amountAdd N E)) = true := by
    apply amountEq_of_le_le
    · exact ale_trans (pos_add hmNP (pos_min (pos_excess hrNEP hNP) hEP))
        (ale_of_eq hcomb1) (ale_of_eq hinner)
    · exact ale_trans (pos_add hmNP (pos_min (pos_excess hrNEP hNP) hEP))
        (ale_of_eq (amountEq_symm hinner)) (ale_of_eq (amountEq_symm hcomb1))
  have htot := amountAdd_eq_of_eq hmEP (pos_lit (by omega)) (pos_add hmNP hspP)
    (pos_min hrNEP (pos_add hNP hEP)) hmE0 hcomb2
  apply amountEq_of_le_le
  · exact ale_trans (pos_add (pos_lit (by omega)) (pos_min hrNEP (pos_add hNP hEP)))
      (ale_of_eq htot) (ale_of_eq (add_zero_left_eq _))
  · exact ale_trans (pos_add (pos_lit (by omega)) (pos_min hrNEP (pos_add hNP hEP)))
      (ale_of_eq (amountEq_symm (add_zero_left_eq _)))
      (ale_of_eq (amountEq_symm htot))

-- =====================================================================
-- 5. PART IV (s. 186(1)) ↔ DIVIDEND REFUND (s. 129(1)(a)) NEUTRALITY
-- =====================================================================

theorem partIvTax_nonneg (nc s pr lc ld : Amount) :
    ale (d 0) (partIvTax nc s pr lc ld) :=
  excess_nonneg

/-- Exact zero-leakage pass-through integration theorem (non-connected):
    when a private corporation receives an assessable eligible dividend `D ≥ 0`
    from a non-connected corporation, pays Part IV tax `T_IV = (115/300)·D`,
    and passes `D` through as an eligible dividend, its s. 129(1)(a) dividend
    refund EXACTLY equals `T_IV` across ALL `D ≥ 0`. -/
theorem partIvTax_nonconn_matches_dividendRefund {D : Amount}
    (hDP : Pos D) (hD0 : ale (d 0) D) :
    amountEq (partIvTax D (d 0) (d 0) (d 0) (d 0))
      (dividendRefund D (d 0) (partIvTax D (d 0) (d 0) (d 0) (d 0)) (d 0)) = true := by
  let t := partIvTax D (d 0) (d 0) (d 0) (d 0)
  have htP : Pos t := by
    show Pos (amountExcess
      (amountAdd (amountMul ⟨115, 300⟩ D) (amountMul (d 0) (d 0)))
      (amountMul ⟨115, 300⟩ (amountAdd (d 0) (d 0))))
    exact pos_excess
      (pos_add (pos_mul (pos_lit (by omega)) hDP) (pos_mul (pos_d 0) (pos_d 0)))
      (pos_mul (pos_lit (by omega)) (pos_add (pos_d 0) (pos_d 0)))
  have ht_eq : amountEq t (amountMul ⟨115, 300⟩ D) = true := by
    show amountEq (amountExcess
      (amountAdd (amountMul ⟨115, 300⟩ D) (amountMul (d 0) (d 0)))
      (amountMul ⟨115, 300⟩ (amountAdd (d 0) (d 0)))) (amountMul ⟨115, 300⟩ D) = true
    have h115P : Pos (⟨115, 300⟩ : Amount) := pos_lit (by omega)
    have h115_0 : ale (Amount.ofInt 0) (⟨115, 300⟩ : Amount) := ale_zero_lit (by omega)
    have hrP : Pos (amountMul ⟨115, 300⟩ D) := pos_mul h115P hDP
    have hL : amountEq (amountAdd (amountMul ⟨115, 300⟩ D) (amountMul (d 0) (d 0)))
        (amountMul ⟨115, 300⟩ D) = true := by
      have hz : amountEq (amountMul (d 0) (d 0)) (d 0) = true := by decide
      have hstep := amountAdd_eq_of_eq hrP hrP (pos_mul (pos_d 0) (pos_d 0)) (pos_d 0)
        (amountEq_refl _) hz
      apply amountEq_of_le_le
      · exact ale_trans (pos_add hrP (pos_d 0))
          (ale_of_eq hstep) (ale_of_eq add_zero_amountEq)
      · exact ale_trans (pos_add hrP (pos_d 0))
          (ale_of_eq (amountEq_symm add_zero_amountEq))
          (ale_of_eq (amountEq_symm hstep))
    have hR : amountEq (amountMul ⟨115, 300⟩ (amountAdd (d 0) (d 0))) (d 0) = true := by decide
    have hE := excess_zero_right_eq (mul_nonneg h115_0 hD0)
    have hLP : Pos (amountAdd (amountMul ⟨115, 300⟩ D) (amountMul (d 0) (d 0))) :=
      pos_add hrP (pos_mul (pos_d 0) (pos_d 0))
    have hRP : Pos (amountMul ⟨115, 300⟩ (amountAdd (d 0) (d 0))) :=
      pos_mul h115P (pos_add (pos_d 0) (pos_d 0))
    apply amountEq_of_le_le
    · have s1 := excess_mono_left hrP hRP (ale_of_eq hL)
      have s2 := excess_anti_right hrP (pos_d 0) (ale_of_eq (amountEq_symm hR))
      exact ale_trans (pos_excess hrP (pos_d 0))
        (ale_trans (pos_excess hrP hRP) s1 s2) (ale_of_eq hE)
    · have s1 := excess_mono_left hLP (pos_d 0) (ale_of_eq (amountEq_symm hL))
      have s2 := excess_anti_right hLP hRP (ale_of_eq hR)
      exact ale_trans (pos_excess hLP (pos_d 0))
        (ale_trans (pos_excess hrP (pos_d 0))
          (ale_of_eq (amountEq_symm hE)) s1) s2
  have href := dividendRefund_elig_only_no_nerdtoh_draw hDP htP (pos_lit (by omega))
    (ale_refl (d 0))
  have hmin_eq : amountEq (amountMin (amountMul ⟨115, 300⟩ D) t) t = true := by
    apply amountEq_of_le_le min_le_right
    unfold amountMin
    by_cases h : amountLe (amountMul ⟨115, 300⟩ D) t = true
    · rw [if_pos h]; exact ale_of_eq ht_eq
    · rw [if_neg h]; exact ale_refl t
  apply amountEq_of_le_le
  · exact ale_trans (pos_min (pos_mul (pos_lit (by omega)) hDP) htP)
      (ale_of_eq (amountEq_symm hmin_eq))
      (ale_of_eq (amountEq_symm href))
  · exact ale_trans (pos_min (pos_mul (pos_lit (by omega)) hDP) htP)
      (ale_of_eq href) (ale_of_eq hmin_eq)

/-- Exact 1-for-1 connected-corporation tier neutrality: a wholly-owned
    parent (`connectedDivShare = 1`, no other dividends or loss claims)
    pays Part IV tax EXACTLY equal to its subsidiary's dividend refund `R ≥ 0`. -/
theorem partIvTax_connected_wholly_owned_exact {R : Amount}
    (hRP : Pos R) (hR0 : ale (d 0) R) :
    amountEq (partIvTax (d 0) (d 1) R (d 0) (d 0)) R = true := by
  show amountEq (amountExcess
    (amountAdd (amountMul ⟨115, 300⟩ (d 0)) (amountMul (d 1) R))
    (amountMul ⟨115, 300⟩ (amountAdd (d 0) (d 0)))) R = true
  have hL : amountEq (amountAdd (amountMul ⟨115, 300⟩ (d 0)) (amountMul (d 1) R)) R = true := by
    have h0 : amountEq (amountMul ⟨115, 300⟩ (d 0)) (d 0) = true := by decide
    have h1 : amountEq (amountMul (d 1) R) R = true := mul_one_left_eq R
    have hstep := amountAdd_eq_of_eq (pos_mul (pos_lit (by omega)) (pos_lit (by omega))) (pos_lit (by omega))
      (pos_mul (pos_lit (by omega)) hRP) hRP h0 h1
    apply amountEq_of_le_le
    · exact ale_trans (pos_add (pos_lit (by omega)) hRP)
        (ale_of_eq hstep) (ale_of_eq (add_zero_left_eq R))
    · exact ale_trans (pos_add (pos_lit (by omega)) hRP)
        (ale_of_eq (amountEq_symm (add_zero_left_eq R)))
        (ale_of_eq (amountEq_symm hstep))
  have hR : amountEq (amountMul ⟨115, 300⟩ (amountAdd (d 0) (d 0))) (d 0) = true := by decide
  have hE := excess_zero_right_eq hR0
  have hLP : Pos (amountAdd (amountMul ⟨115, 300⟩ (d 0)) (amountMul (d 1) R)) :=
    pos_add (pos_mul (pos_lit (by omega)) (pos_lit (by omega))) (pos_mul (pos_lit (by omega)) hRP)
  have hRP0 : Pos (amountMul ⟨115, 300⟩ (amountAdd (d 0) (d 0))) :=
    pos_mul (pos_lit (by omega)) (pos_add (pos_lit (by omega)) (pos_lit (by omega)))
  apply amountEq_of_le_le
  · exact ale_trans (pos_excess hRP (pos_lit (by omega)))
      (ale_trans (pos_excess hRP hRP0)
        (excess_mono_left hRP hRP0 (ale_of_eq hL))
        (excess_anti_right hRP (pos_lit (by omega)) (ale_of_eq (amountEq_symm hR))))
      (ale_of_eq hE)
  · exact ale_trans (pos_excess hLP (pos_lit (by omega)))
      (ale_trans (pos_excess hRP (pos_lit (by omega)))
        (ale_of_eq (amountEq_symm hE))
        (excess_mono_left hLP (pos_lit (by omega)) (ale_of_eq (amountEq_symm hL))))
      (excess_anti_right hLP hRP0 (ale_of_eq hR))

/-- s. 129(4.2) loss-ordering theorem: when Part IV loss claims (`38 1/3%(lC+lD)`)
    do not exceed gross NERDTOH Part IV tax (`nNC + nC`), ERDTOH Part IV tax
    (`eNC + eC`) is completely untouched. -/
theorem partIvLossAlloc_nerdtoh_first {eNC eC lC lD nNC nC : Amount}
    (heNCP : Pos eNC) (heCP : Pos eC) (hlCP : Pos lC) (hlDP : Pos lD)
    (hnNCP : Pos nNC) (hnCP : Pos nC)
    (he0 : ale (d 0) (amountAdd eNC eC))
    (hcov : ale (amountMul ⟨115, 300⟩ (amountAdd lC lD)) (amountAdd nNC nC)) :
    amountEq (partIvLossAllocErtdoh eNC eC lC lD nNC nC) (amountAdd eNC eC) = true := by
  unfold partIvLossAllocErtdoh
  dsimp [ruleFormula, rule_DIV_129_4_2, evalExpr, lookupAmount]
  have hC0 : amountEq (amountExcess (amountMul ⟨115, 300⟩ (amountAdd lC lD)) (amountAdd nNC nC))
      (d 0) = true := excess_eq_zero hcov
  have hCP : Pos (amountExcess (amountMul ⟨115, 300⟩ (amountAdd lC lD)) (amountAdd nNC nC)) :=
    pos_excess (pos_mul (pos_lit (by omega)) (pos_add hlCP hlDP)) (pos_add hnNCP hnCP)
  have hEP : Pos (amountAdd eNC eC) := pos_add heNCP heCP
  have hEz := excess_zero_right_eq he0
  apply amountEq_of_le_le
  · exact ale_trans (pos_excess hEP (pos_lit (by omega)))
      (excess_anti_right hEP (pos_lit (by omega)) (ale_of_eq (amountEq_symm hC0)))
      (ale_of_eq hEz)
  · exact ale_trans (pos_excess hEP (pos_lit (by omega)))
      (ale_of_eq (amountEq_symm hEz))
      (excess_anti_right hEP hCP (ale_of_eq hC0))

theorem partIvLossAlloc_le_gross_erdtoh {eNC eC lC lD nNC nC : Amount}
    (he0 : ale (d 0) (amountAdd eNC eC)) :
    ale (partIvLossAllocErtdoh eNC eC lC lD nNC nC) (amountAdd eNC eC) :=
  excess_le_left he0 excess_nonneg

-- =====================================================================
-- 6. PART III (s. 184(2)) & PART III.1 (s. 185.1(1)) PENALTY TAXES
-- =====================================================================

theorem partIIITax_nonneg (orig cda : Amount) :
    ale (d 0) (partIIITax orig cda) :=
  mul_nonneg (ale_zero_lit (by omega)) excess_nonneg

theorem partIIITax_zero_within_cda {orig cda : Amount} (h : ale orig cda) :
    amountEq (partIIITax orig cda) (d 0) = true := by
  unfold partIIITax
  dsimp [ruleFormula, rule_DIV_184_2, evalExpr, lookupAmount]
  have hex0 : amountEq (amountExcess orig cda) (d 0) = true := excess_eq_zero h
  rw [amountEq_iff] at hex0 ⊢
  show (3 * (amountExcess orig cda).num) * (1 : Int) =
       (0 : Int) * ((5 * (amountExcess orig cda).den : Nat) : Int)
  have hnum : (amountExcess orig cda).num = 0 := by
    have : (amountExcess orig cda).num * (1 : Int) =
           (0 : Int) * ((amountExcess orig cda).den : Int) := hex0
    omega
  rw [hnum]
  simp

theorem partIIITax_mono_orig {o1 o2 cda : Amount} (ho2 : Pos o2) (hcda : Pos cda)
    (h : ale o1 o2) :
    ale (partIIITax o1 cda) (partIIITax o2 cda) :=
  mul_mono_right (ale_zero_lit (by omega)) (excess_mono_left ho2 hcda h)

theorem partIII1Tax_nonneg {eedd eeddC : Amount}
    (h1 : ale (d 0) eedd) (h2 : ale (d 0) eeddC) :
    ale (d 0) (partIII1Tax eedd eeddC) :=
  add_nonneg (mul_nonneg (ale_zero_lit (by omega)) h1)
    (mul_nonneg (ale_zero_lit (by omega)) h2)

/-- Exact `3/2` ratio: Part III.1 anti-avoidance tax (`20% + 10% = 30%`)
    is identically `3/2 ×` the standard Part III.1 tax (`20%`) for all `x`. -/
theorem partIII1Tax_anti_avoidance_exact_3_2_ratio (x : Amount) :
    amountEq (partIII1Tax x x) (amountMul ⟨3, 2⟩ (partIII1Tax x (d 0))) = true := by
  rw [amountEq_iff]
  show ((20 * x.num) * ((100 * x.den : Nat) : Int) +
        (10 * x.num) * ((100 * x.den : Nat) : Int)) *
          ((2 * ((100 * x.den) * (100 * 1)) : Nat) : Int) =
       (3 * ((20 * x.num) * ((100 * 1 : Nat) : Int) +
             (10 * 0) * ((100 * x.den : Nat) : Int))) *
          (((100 * x.den) * (100 * x.den) : Nat) : Int)
  simp only [Int.natCast_mul]
  change ((20 : Int) * x.num * (100 * (x.den : Int)) + (10 : Int) * x.num * (100 * (x.den : Int))) * (2 * (100 * (x.den : Int) * (100 * 1))) = (3 : Int) * ((20 : Int) * x.num * (100 * 1) + (10 : Int) * 0 * (100 * (x.den : Int))) * (100 * (x.den : Int) * (100 * (x.den : Int)))
  have hL : ((20 : Int) * x.num * ((100 : Int) * (x.den : Int)) +
             (10 : Int) * x.num * ((100 : Int) * (x.den : Int))) *
            ((2 : Int) * ((100 : Int) * (x.den : Int) * ((100 : Int) * (1 : Int)))) =
            (60000000 : Int) * (x.num * ((x.den : Int) * (x.den : Int))) := by
    rw [← Int.add_mul, ← Int.add_mul]
    have hc : ((20 : Int) + 10) * 100 * (2 * 100 * 100 * 1) = 60000000 := by decide
    calc ((20 + 10) * x.num * ((100 : Int) * (x.den : Int))) *
          ((2 : Int) * ((100 : Int) * (x.den : Int) * ((100 : Int) * (1 : Int))))
        = (((20 : Int) + 10) * 100 * (2 * 100 * 100 * 1)) * (x.num * ((x.den : Int) * (x.den : Int))) := by ac_rfl
      _ = 60000000 * (x.num * ((x.den : Int) * (x.den : Int))) := by rw [hc]
  have hR : (3 : Int) * ((20 : Int) * x.num * ((100 : Int) * (1 : Int)) +
                         (10 : Int) * 0 * ((100 : Int) * (x.den : Int))) *
            ((100 : Int) * (x.den : Int) * ((100 : Int) * (x.den : Int))) =
            (60000000 : Int) * (x.num * ((x.den : Int) * (x.den : Int))) := by
    simp only [Int.mul_zero, Int.zero_mul, Int.add_zero]
    have hc : (3 : Int) * 20 * 100 * 1 * 100 * 100 = 60000000 := by decide
    calc (3 : Int) * (20 * x.num * (100 * 1)) * (100 * (x.den : Int) * (100 * (x.den : Int)))
        = (3 * 20 * 100 * 1 * 100 * 100) * (x.num * ((x.den : Int) * (x.den : Int))) := by ac_rfl
      _ = 60000000 * (x.num * ((x.den : Int) * (x.den : Int))) := by rw [hc]
  rw [hL, hR]

-- =====================================================================
-- 7. s. 112(3): INDIVIDUAL VS CORPORATE SHARE STOP-LOSS RULES
-- =====================================================================

theorem indivStopLoss_nonneg (rawLoss capDivs taxDivs : Amount) :
    ale (d 0) (indivStopLoss rawLoss capDivs taxDivs) :=
  excess_nonneg

theorem indivStopLoss_le_rawLoss {rawLoss capDivs taxDivs : Amount}
    (hraw : ale (d 0) rawLoss) (hcap : ale (d 0) capDivs) :
    ale (indivStopLoss rawLoss capDivs taxDivs) rawLoss :=
  excess_le_left hraw (min_nonneg hcap excess_nonneg)

/-- Taxable-dividend cushion theorem (`s. 112(3)(a)`): whenever
    `0 ≤ taxDivs ≤ rawLoss`, an individual's share stop-loss preserves
    at least `taxDivs` of the capital loss regardless of how large
    capital dividends `capDivs` are. -/
theorem indivStopLoss_ge_taxableDivs {rawLoss capDivs taxDivs : Amount}
    (hrawP : Pos rawLoss) (hcapP : Pos capDivs) (htaxP : Pos taxDivs)
    (htax_le : ale taxDivs rawLoss) :
    ale taxDivs (indivStopLoss rawLoss capDivs taxDivs) := by
  unfold indivStopLoss
  dsimp [ruleFormula, rule_DIV_112_3A, evalExpr, lookupAmount]
  let r := amountMin capDivs (amountExcess rawLoss taxDivs)
  have hrP : Pos r := pos_min hcapP (pos_excess hrawP htaxP)
  have hr_le : ale r (amountExcess rawLoss taxDivs) := min_le_right
  -- rawLoss - r ≥ rawLoss - (rawLoss - taxDivs) = taxDivs
  have hstep1 : ale (amountSub rawLoss (amountExcess rawLoss taxDivs))
      (amountSub rawLoss r) := sub_anti_right hr_le
  have hstep2 : ale (amountSub rawLoss r) (amountExcess rawLoss r) :=
    ale_max_right (Amount.ofInt 0) (amountSub rawLoss r)
  have hsub_eq : amountEq (amountSub rawLoss (amountExcess rawLoss taxDivs)) taxDivs = true := by
    unfold amountExcess amountMax
    have h0 : amountLe (Amount.ofInt 0) (amountSub rawLoss taxDivs) = true :=
      (le_iff _ _).mpr (sub_nonneg_of_le htax_le)
    rw [if_pos h0, amountEq_iff]
    show (rawLoss.num * ((rawLoss.den * taxDivs.den : Nat) : Int) -
          (rawLoss.num * (taxDivs.den : Int) - taxDivs.num * (rawLoss.den : Int)) * (rawLoss.den : Int)) *
          (taxDivs.den : Int) =
         taxDivs.num * ((rawLoss.den * (rawLoss.den * taxDivs.den) : Nat) : Int)
    simp only [Int.natCast_mul]
    rw [Int.sub_mul, Int.sub_mul, Int.sub_mul]
    have h1 : rawLoss.num * ((rawLoss.den : Int) * (taxDivs.den : Int)) * (taxDivs.den : Int) =
        rawLoss.num * (taxDivs.den : Int) * (rawLoss.den : Int) * (taxDivs.den : Int) := by ac_rfl
    have h2 : taxDivs.num * (rawLoss.den : Int) * (rawLoss.den : Int) * (taxDivs.den : Int) =
        taxDivs.num * ((rawLoss.den : Int) * ((rawLoss.den : Int) * (taxDivs.den : Int))) := by ac_rfl
    rw [h1, h2]
    omega
  exact ale_trans (pos_sub hrawP hrP)
    (ale_trans (pos_sub hrawP (pos_excess hrawP htaxP))
      (ale_of_eq (amountEq_symm hsub_eq)) hstep1)
    hstep2

theorem corpStopLoss_nonneg (rawLoss dedTax capDivs licd : Amount) :
    ale (d 0) (corpStopLoss rawLoss dedTax capDivs licd) :=
  excess_nonneg

theorem corpStopLoss_le_rawLoss {rawLoss dedTax capDivs licd : Amount}
    (hraw : ale (d 0) rawLoss) (hded : ale (d 0) dedTax)
    (hcap : ale (d 0) capDivs) (hlicd : ale (d 0) licd) :
    ale (corpStopLoss rawLoss dedTax capDivs licd) rawLoss :=
  excess_le_left hraw (add_nonneg (add_nonneg hded hcap) hlicd)

/-- Corporate vs individual stop-loss comparison (`s. 112(3)(b)` vs `(3)(a)`):
    a corporation's deemed loss is ALWAYS less than or equal to an individual's
    deemed loss on the same raw loss and capital dividends (because corporate
    stop-loss subtracts the full `capDivs` plus `dedTax` and `licd`, without
    an individual's taxable-dividend cushion). -/
theorem corpStopLoss_le_indivStopLoss {rawLoss dedTax capDivs licd taxDivs : Amount}
    (hrawP : Pos rawLoss) (hdedP : Pos dedTax) (hcapP : Pos capDivs)
    (htaxP : Pos taxDivs)
    (hded0 : ale (d 0) dedTax) (hlicd0 : ale (d 0) licd) :
    ale (corpStopLoss rawLoss dedTax capDivs licd)
        (indivStopLoss rawLoss capDivs taxDivs) := by
  unfold corpStopLoss indivStopLoss
  dsimp [ruleFormula, rule_DIV_112_3B, rule_DIV_112_3A, evalExpr, lookupAmount]
  have h1 : ale (amountMin capDivs (amountExcess rawLoss taxDivs)) capDivs := min_le_left
  have h2 : ale capDivs (amountAdd dedTax capDivs) := by
    have hcomm : amountEq (amountAdd dedTax capDivs) (amountAdd capDivs dedTax) = true :=
      amountAdd_comm_eq dedTax capDivs
    exact ale_trans (pos_add hcapP hdedP)
      (ale_add_right_nonneg hded0) (ale_of_eq (amountEq_symm hcomm))
  have h3 : ale (amountAdd dedTax capDivs) (amountAdd (amountAdd dedTax capDivs) licd) :=
    ale_add_right_nonneg hlicd0
  have htot : ale (amountMin capDivs (amountExcess rawLoss taxDivs))
      (amountAdd (amountAdd dedTax capDivs) licd) :=
    ale_trans (pos_add hdedP hcapP) (ale_trans hcapP h1 h2) h3
  exact excess_anti_right hrawP (pos_min hcapP (pos_excess hrawP htaxP)) htot

end CaLaw.Rules
