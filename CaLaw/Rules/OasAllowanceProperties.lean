import CaLaw.Rules.OasAllowance
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.OasAllowanceProperties: the Allowance (OAS Act,
Part III) properties, proved over the full input range

The slice CaLaw.Rules.OasAllowance checks its branch
interactions at single points (`combo_22_3_b_c_meet_at_threshold`
and the others, by `decide`). This file restates them as
properties of the encoded formulas, proved for every input
(amounts with positive denominators), using the property layer
in CaLaw.Rules.Properties. Where a proof needs a hypothesis,
the hypothesis is stated in the theorem and its source named.

1. s. 22(3)(b) and (c) meet at the threshold: proved, for any
   supplement equivalent, special qualifying factor, pension
   equivalent and threshold, under the stated hypothesis
   3/4 x threshold >= pension equivalent x factor
   (`branches_22_3_b_c_meet`). The hypothesis is where the
   proof stops: the threshold is four-thirds of the ROUNDED
   pension equivalent times the factor, rounded up to a
   multiple of $4, and the rounded pension equivalent is at
   least the pension equivalent, so the hypothesis holds by the
   definitions; but rounding is not expressible in Expr and the
   threshold is an input, so it cannot be derived here. Without
   it the branches do not meet: (b) carries a positive C term
   that (c) does not.
2. s. 22(4)(b) and (c) meet at the threshold: proved, same
   hypothesis and same stop point (`branches_22_4_b_c_meet`).
3. s. 22(3)(a) equals (b) at zero monthly joint income: proved,
   under the hypothesis pension equivalent x factor >= 0
   (`branch_22_3_a_eq_b_at_zero`). The hypothesis is that the
   amounts are not negative, which the Act assumes and Expr
   does not carry.
4. The s. 22.1(3) top-up decreases with income: proved.
   Antitone in the rounded C (`topUp3_antitone_c`), C monotone
   in the survivor's income (`topUp3C_monotone_income`), and the
   composition antitone in income (`topUp3_antitone_income`).
   The composition is over the UNROUNDED C: rounding down to a
   multiple of $4 is monotone, so the rounded composition
   follows on paper, but the rounding is not in Expr and that
   last step is not proved here.

No property here is sampled evidence: every statement is
proved over all inputs it quantifies over. Equality is stated
as both directions of the order, the pattern of
CaLaw.Rules.CanadaWorkersBenefitProperties.
-/

namespace CaLaw.Rules.OasAllowance

open CaLaw.Rules

/-! ## Small amount facts -/

theorem oas_pos_one : Pos (Amount.ofInt 0) := Nat.one_pos

theorem oas_rate_nonneg {n : Int} {k : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, k⟩ : Amount) := by
  show (0 : Int) * (k : Int) ≤ n * (1 : Int)
  simpa using hn

/-- Subtracting zero changes nothing, as amount equality. -/
theorem oas_sub_zero_amountEq {a : Amount} :
    amountEq (amountSub a (Amount.ofInt 0)) a = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountSub, natCast_mul', Amount.ofInt, hcast,
    Int.mul_one, Int.zero_mul, Int.sub_zero]

/-- An amount less itself is zero, as amount equality. -/
theorem oas_sub_self_amountEq {a : Amount} :
    amountEq (amountSub a a) (Amount.ofInt 0) = true := by
  rw [amountEq_iff]
  simp [amountSub, Amount.ofInt]

/-- Multiplication by zero is zero, as amount equality. -/
theorem oas_mul_zero_amountEq {r : Amount} :
    amountEq (amountMul r (Amount.ofInt 0)) (Amount.ofInt 0) = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountMul, natCast_mul', Amount.ofInt, hcast,
    Int.mul_zero, Int.zero_mul, Int.mul_one]

/-- Addition commutes, as amount equality. -/
theorem oas_add_comm_amountEq {a b : Amount} :
    amountEq (amountAdd a b) (amountAdd b a) = true := by
  rw [amountEq_iff]
  simp only [amountAdd, natCast_mul']
  have e1 : a.num * (b.den : Int) * ((b.den : Int) * (a.den : Int))
      = a.num * (b.den : Int) * ((a.den : Int) * (b.den : Int)) := by ac_rfl
  have e2 : b.num * (a.den : Int) * ((b.den : Int) * (a.den : Int))
      = b.num * (a.den : Int) * ((a.den : Int) * (b.den : Int)) := by ac_rfl
  rw [Int.add_mul, Int.add_mul, e1, e2, Int.add_comm]

/-- An excess whose subtrahend is zero-valued is its minuend,
    when the minuend is not negative: both directions. -/
theorem oas_excess_of_zero {A B : Amount}
    (hA0 : ale (Amount.ofInt 0) A) (hAP : Pos A) (hBP : Pos B)
    (hB1 : ale B (Amount.ofInt 0)) (hB2 : ale (Amount.ofInt 0) B) :
    ale (amountExcess A B) A ∧ ale A (amountExcess A B) :=
  ⟨excess_le_left hA0 hB2,
   ale_trans (pos_sub hAP hBP) (sub_ge_left_of_nonpos hB1)
     (sub_le_excess (sub_nonneg_of_le
       (ale_trans oas_pos_one hB1 hA0)))⟩

/-- The meeting identity shared by ss. 22(3) and 22(4): with
    E at the threshold T, branch (b) is S + (P - 3/4 T, if
    any), and branch (c), whose C is T - T, is S - r x (T - T).
    Under P <= 3/4 T both are S. -/
theorem oas_meet {S P T r : Amount}
    (hS : Pos S) (hr : ale (Amount.ofInt 0) r) (hrP : Pos r)
    (h : ale P (amountMul ⟨3, 4⟩ T)) :
    ale (amountAdd S (amountExcess P (amountMul ⟨3, 4⟩ T)))
        (amountSub S (amountMul r (amountSub T T))) ∧
    ale (amountSub S (amountMul r (amountSub T T)))
        (amountAdd S (amountExcess P (amountMul ⟨3, 4⟩ T))) := by
  -- Branch (b): the C term is zero-valued, so (b) is S.
  have hE := ale_of_amountEq (excess_eq_zero h)
  have hS0 := ale_of_amountEq (add_zero_amountEq (a := S))
  have hSpos0 : Pos (amountAdd S (Amount.ofInt 0)) := pos_add hS oas_pos_one
  have hb1 := ale_trans hSpos0 (add_mono_right hE.1) hS0.1
  have hb2 := ale_trans hSpos0 hS0.2 (add_mono_right hE.2)
  -- Branch (c): T - T is zero-valued, so r x (T - T) is too.
  have hZ := ale_of_amountEq (oas_sub_self_amountEq (a := T))
  have hr0 := ale_of_amountEq (oas_mul_zero_amountEq (r := r))
  have hrZ1 : ale (amountMul r (amountSub T T)) (Amount.ofInt 0) :=
    ale_trans (pos_mul hrP oas_pos_one) (mul_mono_right hr hZ.1) hr0.1
  have hrZ2 : ale (Amount.ofInt 0) (amountMul r (amountSub T T)) :=
    mul_nonneg hr hZ.2
  have hSm0 := ale_of_amountEq (oas_sub_zero_amountEq (a := S))
  have hSmpos : Pos (amountSub S (Amount.ofInt 0)) := pos_sub hS oas_pos_one
  have hc1 := ale_trans hSmpos hSm0.2 (sub_anti_right hrZ1)
  have hc2 := ale_trans hSmpos (sub_anti_right hrZ2) hSm0.1
  exact ⟨ale_trans hS hb1 hc1, ale_trans hS hc2 hb2⟩

/-! ## The encoded formulas, as amount algebra

Each evaluation function of the slice, unfolded once. The
proofs are `rfl`. -/

theorem allow3a_eq (pe se sqfS : Amount) :
    allow3a pe se sqfS =
      amountAdd (amountMul pe sqfS) (amountMul se sqfS) := rfl

theorem allow3b_eq (se sqfS pe e : Amount) :
    allow3b se sqfS pe e =
      amountAdd (amountMul se sqfS)
        (amountExcess (amountMul pe sqfS) (amountMul ⟨3, 4⟩ e)) := rfl

theorem allow3c_eq (se sqfS c : Amount) :
    allow3c se sqfS c =
      amountSub (amountMul se sqfS) (amountMul ⟨1, 4⟩ c) := rfl

theorem allow4b_eq (ses sqfV pe e : Amount) :
    allow4b ses sqfV pe e =
      amountAdd (amountMul ses sqfV)
        (amountExcess (amountMul pe sqfV) (amountMul ⟨3, 4⟩ e)) := rfl

theorem allow4c_eq (ses sqfV c : Amount) :
    allow4c ses sqfV c =
      amountSub (amountMul ses sqfV) (amountMul ⟨1, 2⟩ c) := rfl

theorem rji_eq (m t : Amount) : rji m t = amountSub m t := rfl

theorem ris_eq (m t : Amount) : ris m t = amountSub m t := rfl

theorem topUp3_eq (sqfV c : Amount) :
    topUp3 sqfV c =
      amountSub (amountMul ⟨50, 1⟩ sqfV) (amountMul ⟨1, 4⟩ c) := rfl

theorem topUp3C_eq (incV : Amount) :
    topUp3C incV =
      amountMul ⟨1, 12⟩ (amountExcess incV ⟨2000, 1⟩) := rfl

/-! ## 1 and 2: branches (b) and (c) meet at the threshold

At the threshold `thr`, branch (b) takes E = thr and branch (c)
takes C = residual income at thr, which is thr - thr. -/

/-- s. 22(3): (b) and (c) give the same allowance at the
    threshold, for every SE, SQF, PE and threshold, given
    3/4 x threshold >= PE x SQF (see the header for why the
    hypothesis holds by the definitions and is not derived). -/
theorem branches_22_3_b_c_meet (se sqfS pe thr : Amount)
    (hse : Pos se) (hsq : Pos sqfS)
    (h : ale (amountMul pe sqfS) (amountMul ⟨3, 4⟩ thr)) :
    ale (allow3b se sqfS pe thr) (allow3c se sqfS (rji thr thr)) ∧
    ale (allow3c se sqfS (rji thr thr)) (allow3b se sqfS pe thr) := by
  rw [allow3b_eq, allow3c_eq, rji_eq]
  exact oas_meet (pos_mul hse hsq) (oas_rate_nonneg (by omega))
    (show Pos (⟨1, 4⟩ : Amount) by unfold Pos; decide) h

/-- s. 22(4): the same for the survivor's allowance, whose (c)
    takes half of C. -/
theorem branches_22_4_b_c_meet (ses sqfV pe thr : Amount)
    (hses : Pos ses) (hsq : Pos sqfV)
    (h : ale (amountMul pe sqfV) (amountMul ⟨3, 4⟩ thr)) :
    ale (allow4b ses sqfV pe thr) (allow4c ses sqfV (ris thr thr)) ∧
    ale (allow4c ses sqfV (ris thr thr)) (allow4b ses sqfV pe thr) := by
  rw [allow4b_eq, allow4c_eq, ris_eq]
  exact oas_meet (pos_mul hses hsq) (oas_rate_nonneg (by omega))
    (show Pos (⟨1, 2⟩ : Amount) by unfold Pos; decide) h

/-! ## 3: branch (a) is branch (b) at zero income -/

/-- s. 22(3): with no monthly joint income, (a) gives
    PE x SQF + SE x SQF, and (b) at E = 0 gives the same, for
    every PE, SE and SQF with PE x SQF not negative. -/
theorem branch_22_3_a_eq_b_at_zero (pe se sqfS : Amount)
    (hpe : Pos pe) (hse : Pos se) (hsq : Pos sqfS)
    (h0 : ale (Amount.ofInt 0) (amountMul pe sqfS)) :
    ale (allow3a pe se sqfS) (allow3b se sqfS pe (d 0)) ∧
    ale (allow3b se sqfS pe (d 0)) (allow3a pe se sqfS) := by
  rw [allow3a_eq, allow3b_eq]
  have hP : Pos (amountMul pe sqfS) := pos_mul hpe hsq
  have hSm : Pos (amountMul se sqfS) := pos_mul hse hsq
  have hW1 : ale (amountMul ⟨3, 4⟩ (d 0)) (Amount.ofInt 0) :=
    (le_iff _ _).mp (by decide)
  have hW2 : ale (Amount.ofInt 0) (amountMul ⟨3, 4⟩ (d 0)) :=
    (le_iff _ _).mp (by decide)
  have hE := oas_excess_of_zero h0 hP
    (pos_mul (show Pos (⟨3, 4⟩ : Amount) by unfold Pos; decide) oas_pos_one) hW1 hW2
  have hc := ale_of_amountEq
    (oas_add_comm_amountEq (a := amountMul pe sqfS) (b := amountMul se sqfS))
  have hmid : Pos (amountAdd (amountMul se sqfS) (amountMul pe sqfS)) :=
    pos_add hSm hP
  exact ⟨ale_trans hmid hc.1 (add_mono_right hE.2),
    ale_trans hmid (add_mono_right hE.1) hc.2⟩

/-! ## 4: the s. 22.1(3) top-up decreases with income -/

/-- The top-up never rises as the rounded C rises, for every
    special qualifying factor. -/
theorem topUp3_antitone_c (sqfV : Amount) : Antitone (topUp3 sqfV) :=
  fun c1 c2 _ _ h => by
    rw [topUp3_eq, topUp3_eq]
    exact sub_anti_right (mul_mono_right (oas_rate_nonneg (by omega)) h)

/-- C before rounding never falls as the survivor's income
    rises. -/
theorem topUp3C_monotone_income : Monotone topUp3C :=
  fun x y _ hy h => by
    rw [topUp3C_eq, topUp3C_eq]
    exact mul_mono_right (oas_rate_nonneg (by omega))
      (excess_mono_left hy (show Pos (⟨2000, 1⟩ : Amount) by unfold Pos; decide) h)

/-- The top-up, composed with the unrounded C, never rises as
    the survivor's income rises. The rounding of C to a
    multiple of $4 sits between the two in the statute and is
    not composed here (see the header). -/
theorem topUp3_antitone_income (sqfV : Amount) :
    Antitone (fun incV => topUp3 sqfV (topUp3C incV)) :=
  fun x y hx hy h => by
    dsimp only
    rw [topUp3_eq, topUp3_eq]
    exact sub_anti_right (mul_mono_right (oas_rate_nonneg (by omega))
      (topUp3C_monotone_income x y hx hy h))

end CaLaw.Rules.OasAllowance
