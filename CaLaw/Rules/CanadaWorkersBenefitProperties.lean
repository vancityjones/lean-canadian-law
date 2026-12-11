import CaLaw.Rules.CanadaWorkersBenefit
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.CanadaWorkersBenefitProperties: the Workers
Benefit properties, proved over the full input range

Stage 1's combination findings (results/stage1-cwb-summary.json)
were measured on a grid of 48,841 points. This file restates
all four of them as properties of the encoded formulas, proved
for every input (amounts with positive denominators: genuine
quantities), using the property layer in CaLaw.Rules.Properties.
What is proved here replaces the grid as the evidence of record
for all four claims.

The four findings, and their status here:

1. The base and supplement phase-outs abut exactly at
   adjusted net income 32,244 (single) and 42,197 (family),
   with maximal combined clawback 15 percent. Proved in full:
   abutment (abuts_single, abuts_family, with the meeting-point
   identities), no-stacking (phaseouts_never_stack), and the
   maximal 15 percent combined clawback rate over all income
   pairs for single (clawback_single) and family in both the
   s. 122.7(3)(b) branch (clawback_family, clawback_family_any,
   clawback_family_any_aniS) and the s. 122.7(3)(c) spouse-DTC
   branch (clawback_family_spouse_dtc_any,
   clawback_family_spouse_dtc_any_aniS), closed via Machinery M1
   (excess_lipschitz_right, excess_lipschitz_left,
   clawback_phaseout, clawback_mono_rate, clawback_of_abuts).
2. A supplement-only band exists, single: adjusted net
   income 32,244 to 37,044. Proved (band_single), with the
   top endpoint closed by decide (supp_zero_at_37044).
3. The secondary earner exemption (s. 122.7(1.3)) moves
   outcomes only upward. Proved (exemption_upward).
4. Advance payments (s. 122.72) and entitlement
   (ss. 122.7) are never netted against each other in
   ss. 122.7 to 122.72. Proved at the level of the encoding
   (nonetting): the entitlement formulas mention only the
   four income variables, the advance formula mentions only
   the preceding year's total, and no entitlement formula
   mentions that variable, so no encoded formula subtracts
   one from the other.

Exclusivity is the one property kind the regime does not
instantiate: the base and the supplement pay on the same
inputs by design (they stack, golden_5_total: 1,395 + 720 =
2,115). cwb_not_exclusive proves the non-instantiation from
the slice's own golden cases, so the absence is a checked
fact, not an oversight.
-/

namespace CaLaw.Rules

/-- Positivity of a literal amount's denominator. -/
theorem pos_lit {n : Int} {d : Nat} (hd : 0 < d) :
    Pos (⟨n, d⟩ : Amount) := hd

/-- A literal amount with a nonnegative numerator is
    nonnegative in the order. -/
theorem ale_zero_lit {n : Int} {d : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, d⟩ : Amount) := by
  show (0 : Int) * (d : Int) ≤ n * (1 : Int)
  simpa using hn

/-- Positivity of a whole-number amount. -/
theorem pos_ofInt (n : Int) : Pos (Amount.ofInt n) := Nat.one_pos

theorem r27_nonneg : ale (Amount.ofInt 0) (⟨27, 100⟩ : Amount) :=
  ale_zero_lit (by omega)

theorem r15_nonneg : ale (Amount.ofInt 0) (⟨15, 100⟩ : Amount) :=
  ale_zero_lit (by omega)

theorem r75_nonneg : ale (Amount.ofInt 0) (⟨75, 1000⟩ : Amount) :=
  ale_zero_lit (by omega)

theorem r16_nonneg : ale (Amount.ofInt 0) (⟨1, 6⟩ : Amount) :=
  ale_zero_lit (by omega)

/-- Multiplication by zero is zero, as amount equality. -/
theorem mul_zero_amountEq {r : Amount} :
    amountEq (amountMul r (Amount.ofInt 0)) (Amount.ofInt 0) = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountMul, natCast_mul', Amount.ofInt, hcast,
    Int.mul_zero, Int.zero_mul, Int.mul_one]

/-- A phase-out term whose threshold has not been reached is
    zero-valued: both directions of the order against zero.
    `x` is the income the phase-out runs over, `T` its
    threshold, `r` its (nonnegative) rate. -/
theorem phaseout_term_zero {r T x : Amount}
    (hr : ale (Amount.ofInt 0) r) (hrP : Pos r) (h : ale x T) :
    ale (amountMul r (amountExcess x T)) (Amount.ofInt 0) ∧
    ale (Amount.ofInt 0) (amountMul r (amountExcess x T)) := by
  have heq := ale_of_amountEq (excess_eq_zero h)
  constructor
  · exact ale_trans (pos_mul hrP (pos_ofInt 0))
      (mul_mono_right hr heq.1)
      (ale_of_amountEq mul_zero_amountEq).1
  · exact mul_nonneg hr excess_nonneg

/-- A component whose phase-out term is zero-valued stands
    at its full (un-phased-out) value: both directions of the
    order against that value. -/
theorem full_of_phaseout_zero {A B : Amount}
    (hA0 : ale (Amount.ofInt 0) A) (hAP : Pos A) (hBP : Pos B)
    (hB1 : ale B (Amount.ofInt 0)) (hB2 : ale (Amount.ofInt 0) B) :
    ale (amountExcess A B) A ∧ ale A (amountExcess A B) :=
  ⟨excess_le_left hA0 hB2,
   ale_trans (pos_sub hAP hBP) (sub_ge_left_of_nonpos hB1)
     (sub_le_excess (sub_nonneg_of_le
       (ale_trans (show Pos (Amount.ofInt 0) from Nat.one_pos)
         hB1 hA0)))⟩

/-! ## The encoded formulas, as amount algebra

Each evaluation function of the slice, unfolded once. The
proofs are `rfl`: evaluation of the encoded expression is
the amount expression on the right, by the definitions. -/

theorem benefit2Single_eq (wi ani : Amount) :
    benefit2Single wi ani =
      amountExcess
        (amountMin ⟨1395, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess wi ⟨3000, 1⟩)))
        (amountMul ⟨15, 100⟩ (amountExcess ani ⟨22944, 1⟩)) := rfl

theorem benefit2Family_eq (wi wiS ani aniS : Amount) :
    benefit2Family wi wiS ani aniS =
      amountExcess
        (amountMin ⟨2403, 1⟩
          (amountMul ⟨27, 100⟩
            (amountExcess (amountAdd wi wiS) ⟨3000, 1⟩)))
        (amountMul ⟨15, 100⟩
          (amountExcess (amountAdd ani aniS) ⟨26177, 1⟩)) := rfl

theorem supp3Single_eq (wi ani : Amount) :
    supp3Single wi ani =
      amountExcess
        (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
        (amountMul ⟨15, 100⟩ (amountExcess ani ⟨32244, 1⟩)) := rfl

theorem supp3Family_eq (wi wiS ani aniS : Amount) :
    supp3Family wi wiS ani aniS =
      amountExcess
        (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
        (amountMul ⟨15, 100⟩
          (amountExcess (amountAdd ani aniS) ⟨42197, 1⟩)) := rfl

theorem supp3SpouseDTC_eq (wi wiS ani aniS : Amount) :
    supp3SpouseDTC wi wiS ani aniS =
      amountExcess
        (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
        (amountMul ⟨75, 1000⟩
          (amountExcess (amountAdd ani aniS) ⟨42197, 1⟩)) := rfl

theorem deemedAniSpouse_eq (aniS wiS : Amount) :
    deemedAniSpouse aniS wiS =
      amountExcess aniS (amountMin wiS ⟨14000, 1⟩) := rfl

theorem advanceMonthly_eq (prev : Amount) :
    advanceMonthly prev = amountMul ⟨1, 6⟩ prev := rfl

/-! ## Floor: no computed amount is negative -/

theorem floor_benefit2Single (wi : Amount) :
    Floor (benefit2Single wi) := fun ani => by
  rw [benefit2Single_eq]
  exact excess_nonneg

theorem floor_benefit2Family (wi wiS ani : Amount) :
    Floor (fun aniS => benefit2Family wi wiS ani aniS) :=
  fun aniS => by
    dsimp only
    rw [benefit2Family_eq]
    exact excess_nonneg

theorem floor_supp3Single (wi : Amount) :
    Floor (supp3Single wi) := fun ani => by
  rw [supp3Single_eq]
  exact excess_nonneg

theorem floor_supp3Family (wi wiS ani : Amount) :
    Floor (fun aniS => supp3Family wi wiS ani aniS) :=
  fun aniS => by
    dsimp only
    rw [supp3Family_eq]
    exact excess_nonneg

theorem floor_supp3SpouseDTC (wi wiS ani : Amount) :
    Floor (fun aniS => supp3SpouseDTC wi wiS ani aniS) :=
  fun aniS => by
    dsimp only
    rw [supp3SpouseDTC_eq]
    exact excess_nonneg

theorem floor_deemedAniSpouse (wiS : Amount) :
    Floor (fun aniS => deemedAniSpouse aniS wiS) :=
  fun aniS => by
    dsimp only
    rw [deemedAniSpouse_eq]
    exact excess_nonneg

/-- The s. 122.7(1.3)(a) deemed income is floored as well.
    Stated on the evaluation directly (the slice has no
    named evaluation function for this branch); the formula
    is excess-topped, so the floor is the excess floor. -/
theorem floor_1_3a (wi ani : Amount) :
    ale (Amount.ofInt 0)
      (evalExpr (env4 wi (d 0) ani (d 0))
        (ruleFormula rule_CWB_122_7_1_3a)) :=
  excess_nonneg

/-- The advance is a sixth of a preceding-year total; it is
    nonnegative whenever that total is (and the preceding
    year's total is a sum of floored amounts, by the floors
    above). -/
theorem floor_advance (prev : Amount)
    (h : ale (Amount.ofInt 0) prev) :
    ale (Amount.ofInt 0) (advanceMonthly prev) := by
  rw [advanceMonthly_eq]
  exact mul_nonneg r16_nonneg h

/-! ## Monotonicity

Phase-ins rise with working income; phase-outs fall with
adjusted net income. Each statement is the property kind
applied to one varying input, the fixed inputs carrying
their positivity with them. -/

theorem benefit2Single_antitone_ani (wi : Amount) (hwi : Pos wi) :
    Antitone (benefit2Single wi) :=
  fun ani1 ani2 ha1 ha2 h => by
    rw [benefit2Single_eq, benefit2Single_eq]
    exact excess_anti_right
      (pos_min (pos_lit Nat.one_pos)
        (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos))))
      (pos_mul (pos_lit (by omega)) (pos_excess ha1 (pos_lit Nat.one_pos)))
      (mul_mono_right r15_nonneg
        (excess_mono_left ha2 (pos_lit Nat.one_pos) h))

theorem benefit2Single_monotone_wi (ani : Amount) (hani : Pos ani) :
    Monotone (fun wi => benefit2Single wi ani) :=
  fun wi1 wi2 hw1 hw2 h => by
    dsimp only
    rw [benefit2Single_eq, benefit2Single_eq]
    exact excess_mono_left
      (pos_min (pos_lit Nat.one_pos)
        (pos_mul (pos_lit (by omega)) (pos_excess hw2 (pos_lit Nat.one_pos))))
      (pos_mul (pos_lit (by omega)) (pos_excess hani (pos_lit Nat.one_pos)))
      (min_mono_right
        (pos_mul (pos_lit (by omega)) (pos_excess hw1 (pos_lit Nat.one_pos)))
        (mul_mono_right r27_nonneg
          (excess_mono_left hw2 (pos_lit Nat.one_pos) h)))

theorem benefit2Family_antitone_ani (wi wiS aniS : Amount)
    (hwi : Pos wi) (hwiS : Pos wiS) (haniS : Pos aniS) :
    Antitone (fun ani => benefit2Family wi wiS ani aniS) :=
  fun ani1 ani2 ha1 ha2 h => by
    dsimp only
    rw [benefit2Family_eq, benefit2Family_eq]
    exact excess_anti_right
      (pos_min (pos_lit Nat.one_pos)
        (pos_mul (pos_lit (by omega))
          (pos_excess (pos_add hwi hwiS) (pos_lit Nat.one_pos))))
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add ha1 haniS) (pos_lit Nat.one_pos)))
      (mul_mono_right r15_nonneg
        (excess_mono_left (pos_add ha2 haniS) (pos_lit Nat.one_pos)
          (add_mono_left h)))

theorem benefit2Family_antitone_aniS (wi wiS ani : Amount)
    (hwi : Pos wi) (hwiS : Pos wiS) (hani : Pos ani) :
    Antitone (fun aniS => benefit2Family wi wiS ani aniS) :=
  fun aniS1 aniS2 ha1 ha2 h => by
    dsimp only
    rw [benefit2Family_eq, benefit2Family_eq]
    exact excess_anti_right
      (pos_min (pos_lit Nat.one_pos)
        (pos_mul (pos_lit (by omega))
          (pos_excess (pos_add hwi hwiS) (pos_lit Nat.one_pos))))
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani ha1) (pos_lit Nat.one_pos)))
      (mul_mono_right r15_nonneg
        (excess_mono_left (pos_add hani ha2) (pos_lit Nat.one_pos)
          (add_mono_right h)))

theorem supp3Single_antitone_ani (wi : Amount) (hwi : Pos wi) :
    Antitone (supp3Single wi) :=
  fun ani1 ani2 ha1 ha2 h => by
    rw [supp3Single_eq, supp3Single_eq]
    exact excess_anti_right
      (pos_min (pos_lit Nat.one_pos)
        (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos))))
      (pos_mul (pos_lit (by omega)) (pos_excess ha1 (pos_lit Nat.one_pos)))
      (mul_mono_right r15_nonneg
        (excess_mono_left ha2 (pos_lit Nat.one_pos) h))

theorem supp3Family_antitone_aniS (wi wiS ani : Amount)
    (hwi : Pos wi) (hani : Pos ani) :
    Antitone (fun aniS => supp3Family wi wiS ani aniS) :=
  fun aniS1 aniS2 ha1 ha2 h => by
    dsimp only
    rw [supp3Family_eq, supp3Family_eq]
    exact excess_anti_right
      (pos_min (pos_lit Nat.one_pos)
        (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos))))
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani ha1) (pos_lit Nat.one_pos)))
      (mul_mono_right r15_nonneg
        (excess_mono_left (pos_add hani ha2) (pos_lit Nat.one_pos)
          (add_mono_right h)))

theorem supp3SpouseDTC_antitone_aniS (wi wiS ani : Amount)
    (hwi : Pos wi) (hani : Pos ani) :
    Antitone (fun aniS => supp3SpouseDTC wi wiS ani aniS) :=
  fun aniS1 aniS2 ha1 ha2 h => by
    dsimp only
    rw [supp3SpouseDTC_eq, supp3SpouseDTC_eq]
    exact excess_anti_right
      (pos_min (pos_lit Nat.one_pos)
        (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos))))
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani ha1) (pos_lit Nat.one_pos)))
      (mul_mono_right r75_nonneg
        (excess_mono_left (pos_add hani ha2) (pos_lit Nat.one_pos)
          (add_mono_right h)))

theorem deemedAniSpouse_monotone_aniS (wiS : Amount)
    (hwiS : Pos wiS) :
    Monotone (fun aniS => deemedAniSpouse aniS wiS) :=
  fun aniS1 aniS2 ha1 ha2 h => by
    dsimp only
    rw [deemedAniSpouse_eq, deemedAniSpouse_eq]
    exact excess_mono_left ha2
      (pos_min hwiS (pos_lit Nat.one_pos)) h

theorem deemedAniSpouse_antitone_wiS (aniS : Amount)
    (haniS : Pos aniS) :
    Antitone (fun wiS => deemedAniSpouse aniS wiS) :=
  fun wiS1 wiS2 hw1 hw2 h => by
    dsimp only
    rw [deemedAniSpouse_eq, deemedAniSpouse_eq]
    exact excess_anti_right haniS
      (pos_min hw1 (pos_lit Nat.one_pos))
      (min_mono_left hw1 h)

theorem advanceMonthly_monotone :
    Monotone advanceMonthly :=
  fun prev1 prev2 _ _ h => by
    rw [advanceMonthly_eq, advanceMonthly_eq]
    exact mul_mono_right r16_nonneg h

/-! ## Abutment

The phase-out of the base (15 percent over 22,944, cap
1,395) has consumed the whole cap exactly when adjusted net
income reaches 22,944 + 1,395 / 0.15 = 32,244, which is
where the supplement's phase-out starts. The family numbers
are 26,177 + 2,403 / 0.15 = 42,197. -/

/-- The meeting point, single: 22,944 + 9,300 = 32,244,
    where 9,300 = 1,395 / (15/100). -/
theorem abut_identity_single :
    amountEq (amountAdd ⟨22944, 1⟩ ⟨9300, 1⟩) ⟨32244, 1⟩ = true := by
  decide

/-- The meeting point, family: 26,177 + 16,020 = 42,197,
    where 16,020 = 2,403 / (15/100). -/
theorem abut_identity_family :
    amountEq (amountAdd ⟨26177, 1⟩ ⟨16020, 1⟩) ⟨42197, 1⟩ = true := by
  decide

/-- At and past 32,244 the single base benefit is zero, at
    every working income: the phase-out term there is at
    least the 1,395 cap. -/
theorem base_zero_of_ge_32244 (wi ani : Amount) (hani : Pos ani)
    (h : ale (⟨32244, 1⟩ : Amount) ani) :
    amountEq (benefit2Single wi ani) (Amount.ofInt 0) = true := by
  rw [benefit2Single_eq]
  apply excess_eq_zero
  have hge := excess_ge_lit (t := 22944) (k := 9300) hani h
  have hmul := mul_mono_right r15_nonneg hge
  have heq := ale_of_amountEq
    (a := amountMul ⟨15, 100⟩ (⟨9300, 1⟩ : Amount)) (b := ⟨1395, 1⟩)
    (by decide)
  have hB : ale (⟨1395, 1⟩ : Amount)
      (amountMul ⟨15, 100⟩ (amountExcess ani ⟨22944, 1⟩)) :=
    ale_trans (pos_mul (pos_lit (by omega)) (pos_lit Nat.one_pos))
      heq.2 hmul
  exact ale_trans_lit 1395 min_le_left hB

/-- At and below 32,244 the single supplement stands at its
    full phase-in value: its phase-out term is zero-valued
    there. -/
theorem supp_full_of_le_32244 (wi ani : Amount)
    (hwi : Pos wi) (hani : Pos ani)
    (h : ale ani (⟨32244, 1⟩ : Amount)) :
    ale (supp3Single wi ani)
        (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) ∧
    ale (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
        (supp3Single wi ani) := by
  rw [supp3Single_eq]
  have hB := phaseout_term_zero r15_nonneg (pos_lit (by omega)) h
  exact full_of_phaseout_zero
    (min_nonneg (ale_zero_lit (by omega))
      (mul_nonneg r27_nonneg excess_nonneg))
    (pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos))))
    (pos_mul (pos_lit (by omega)) (pos_excess hani (pos_lit Nat.one_pos)))
    hB.1 hB.2

/-- Finding 1, single: the two phase-outs abut at 32,244. -/
theorem abuts_single :
    Abuts (benefit2Single (d 20000)) (supp3Single (d 20000))
      (fun _ => amountMin ⟨720, 1⟩
        (amountMul ⟨27, 100⟩ (amountExcess (d 20000) ⟨1150, 1⟩)))
      (⟨32244, 1⟩ : Amount) :=
  ⟨fun ani hani h => base_zero_of_ge_32244 (d 20000) ani hani h,
   fun ani hani h =>
     supp_full_of_le_32244 (d 20000) ani (pos_ofInt 20000) hani h⟩

/-- At and past a combined adjusted net income of 42,197
    the family base benefit is zero. Stated over the combined
    income `s` (the phase-out runs over the sum; here the sum
    is carried by one input, the other being zero). -/
theorem base_family_zero_of_ge_42197 (s : Amount) (hs : Pos s)
    (h : ale (⟨42197, 1⟩ : Amount) s) :
    amountEq (benefit2Family (d 40000) (d 40000) s (d 0))
      (Amount.ofInt 0) = true := by
  rw [benefit2Family_eq]
  apply excess_eq_zero
  have hge := excess_ge_lit (t := 26177) (k := 16020) hs h
  have htr : ale (amountExcess s ⟨26177, 1⟩)
      (amountExcess (amountAdd s (Amount.ofInt 0)) ⟨26177, 1⟩) :=
    (excess_add_zero hs (pos_lit Nat.one_pos)).2
  have hge2 : ale (Amount.ofInt 16020)
      (amountExcess (amountAdd s (Amount.ofInt 0)) ⟨26177, 1⟩) :=
    ale_trans (pos_excess hs (pos_lit Nat.one_pos)) hge htr
  have hmul := mul_mono_right r15_nonneg hge2
  have heq := ale_of_amountEq
    (a := amountMul ⟨15, 100⟩ (⟨16020, 1⟩ : Amount)) (b := ⟨2403, 1⟩)
    (by decide)
  have hB : ale (⟨2403, 1⟩ : Amount)
      (amountMul ⟨15, 100⟩
        (amountExcess (amountAdd s (d 0)) ⟨26177, 1⟩)) :=
    ale_trans (pos_mul (pos_lit (by omega)) (pos_lit Nat.one_pos))
      heq.2 hmul
  exact ale_trans_lit 2403 min_le_left hB

/-- At and below a combined 42,197 the family supplement
    (s. 122.7(3)(b) branch) stands at its full phase-in
    value. -/
theorem supp_family_full_of_le_42197 (s : Amount) (hs : Pos s)
    (h : ale s (⟨42197, 1⟩ : Amount)) :
    ale (supp3Family (d 20000) (d 0) s (d 0))
        (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess (d 20000) ⟨1150, 1⟩))) ∧
    ale (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess (d 20000) ⟨1150, 1⟩)))
        (supp3Family (d 20000) (d 0) s (d 0)) := by
  rw [supp3Family_eq]
  have hsum : ale (amountAdd s (Amount.ofInt 0)) (⟨42197, 1⟩ : Amount) :=
    ale_trans hs (ale_of_amountEq (add_zero_amountEq (a := s))).1 h
  have hB := phaseout_term_zero r15_nonneg (pos_lit (by omega)) hsum
  exact full_of_phaseout_zero
    (min_nonneg (ale_zero_lit (by omega))
      (mul_nonneg r27_nonneg excess_nonneg))
    (pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_ofInt 20000) (pos_lit Nat.one_pos))))
    (pos_mul (pos_lit (by omega))
      (pos_excess (pos_add hs (pos_ofInt 0)) (pos_lit Nat.one_pos)))
    hB.1 hB.2

/-- Finding 1, family: the two phase-outs abut at a combined
    adjusted net income of 42,197. -/
theorem abuts_family :
    Abuts (fun s => benefit2Family (d 40000) (d 40000) s (d 0))
      (fun s => supp3Family (d 20000) (d 0) s (d 0))
      (fun _ => amountMin ⟨720, 1⟩
        (amountMul ⟨27, 100⟩ (amountExcess (d 20000) ⟨1150, 1⟩)))
      (⟨42197, 1⟩ : Amount) :=
  ⟨fun s hs h => base_family_zero_of_ge_42197 s hs h,
   fun s hs h => supp_family_full_of_le_42197 s hs h⟩

/-- The s. 122.7(3)(c) branch (spouse entitled under
    s. 118.3(1), the 7.5 percent phase-out) shares the
    42,197 threshold: at and below it, that supplement also
    stands at its full phase-in value. -/
theorem supp3c_full_of_le_42197 (wi wiS ani aniS : Amount)
    (hwi : Pos wi) (hani : Pos ani) (haniS : Pos aniS)
    (h : ale (amountAdd ani aniS) (⟨42197, 1⟩ : Amount)) :
    ale (supp3SpouseDTC wi wiS ani aniS)
        (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) ∧
    ale (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
        (supp3SpouseDTC wi wiS ani aniS) := by
  rw [supp3SpouseDTC_eq]
  have hB := phaseout_term_zero r75_nonneg (pos_lit (by omega)) h
  exact full_of_phaseout_zero
    (min_nonneg (ale_zero_lit (by omega))
      (mul_nonneg r27_nonneg excess_nonneg))
    (pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos))))
    (pos_mul (pos_lit (by omega))
      (pos_excess (pos_add hani haniS) (pos_lit Nat.one_pos)))
    hB.1 hB.2

/-- The no-stacking half of the rate claim, proved: at every
    adjusted net income, either the base is already zero, or
    the supplement's phase-out term is zero-valued (the
    supplement is not being clawed back). The two phase-outs
    are never active at once. -/
theorem phaseouts_never_stack (wi ani : Amount) (hani : Pos ani) :
    amountEq (benefit2Single wi ani) (Amount.ofInt 0) = true ∨
    (ale (amountMul ⟨15, 100⟩ (amountExcess ani ⟨32244, 1⟩))
        (Amount.ofInt 0) ∧
     ale (Amount.ofInt 0)
        (amountMul ⟨15, 100⟩ (amountExcess ani ⟨32244, 1⟩))) := by
  cases Int.le_total (32244 * (ani.den : Int)) (ani.num * (1 : Int)) with
  | inl hle =>
    left
    exact base_zero_of_ge_32244 wi ani hani hle
  | inr hge =>
    right
    exact phaseout_term_zero r15_nonneg (pos_lit (by omega)) hge

/-! ## The supplement-only band (finding 2) -/

/-- The supplement's phase-in value at working income
    20,000 is the full 720 (the cap binds). -/
theorem supp_phasein_20000 :
    amountMin ⟨720, 1⟩
        (amountMul ⟨27, 100⟩ (amountExcess (d 20000) ⟨1150, 1⟩))
      = ⟨720, 1⟩ := by
  decide

/-- At the band's top endpoint the supplement is exhausted:
    37,044 = 32,244 + 720 / 0.15. -/
theorem supp_zero_at_37044 :
    amountEq (supp3Single (d 20000) (d 37044)) (Amount.ofInt 0)
      = true := by
  decide

/-- Inside the band the supplement is positive: its
    phase-out term is below the 720 cap exactly because
    adjusted net income is below 37,044. -/
theorem supp_pos_in_band (ani : Amount) (hani : Pos ani)
    (hge : ale (⟨32244, 1⟩ : Amount) ani)
    (hlt : ¬ ale (⟨37044, 1⟩ : Amount) ani) :
    ¬ ale (supp3Single (d 20000) ani) (Amount.ofInt 0) := by
  rw [supp3Single_eq, supp_phasein_20000]
  have hE : ¬ ale (⟨4800, 1⟩ : Amount) (amountExcess ani ⟨32244, 1⟩) := by
    intro h4800
    have hle : ale (⟨4800, 1⟩ : Amount) (amountSub ani ⟨32244, 1⟩) :=
      ale_trans (pos_excess hani (pos_lit Nat.one_pos)) h4800
        (excess_le_sub_of_nonneg (sub_nonneg_of_le hge))
    have hraw : (4800 : Int) * ((amountSub ani ⟨32244, 1⟩).den : Int)
        ≤ (amountSub ani ⟨32244, 1⟩).num * (1 : Int) := hle
    simp only [amountSub, natCast_mul', Int.mul_one] at hraw
    have hlt' : ani.num * (1 : Int) < 37044 * (ani.den : Int) :=
      lt_of_not_ale hlt
    omega
  have hnot : ¬ ale (⟨720, 1⟩ : Amount)
      (amountMul ⟨15, 100⟩ (amountExcess ani ⟨32244, 1⟩)) := by
    intro h720
    have hraw : (720 : Int)
        * ((amountMul ⟨15, 100⟩ (amountExcess ani ⟨32244, 1⟩)).den : Int)
        ≤ (amountMul ⟨15, 100⟩ (amountExcess ani ⟨32244, 1⟩)).num
          * (1 : Int) := h720
    simp only [amountMul, natCast_mul'] at hraw
    have h4800 : ale (⟨4800, 1⟩ : Amount)
        (amountExcess ani ⟨32244, 1⟩) := by
      show (4800 : Int) * ((amountExcess ani ⟨32244, 1⟩).den : Int)
          ≤ (amountExcess ani ⟨32244, 1⟩).num * (1 : Int)
      omega
    exact hE h4800
  exact excess_pos_of hnot

/-- Finding 2: the supplement-only band, single, adjusted
    net income 32,244 to 37,044. Throughout it the base is
    zero and the supplement is positive. -/
theorem band_single :
    Band (benefit2Single (d 20000)) (supp3Single (d 20000))
      (⟨32244, 1⟩ : Amount) (⟨37044, 1⟩ : Amount) :=
  fun ani hani hge hlt =>
    ⟨base_zero_of_ge_32244 (d 20000) ani hani hge,
     supp_pos_in_band ani hani hge hlt⟩

/-! ## The secondary earner exemption (finding 3) -/

/-- Finding 3: replacing the spouse's adjusted net income
    by the s. 122.7(1.3)(b) deemed amount (the raw amount
    less the lesser of the spouse's working income and
    14,000) never lowers the family benefit: the deemed
    amount is at most the raw amount, and the benefit is
    antitone in that input. -/
theorem exemption_upward (wi wiS ani aniS : Amount)
    (hwi : Pos wi) (hwiS : Pos wiS) (hani : Pos ani)
    (haniS : Pos aniS)
    (h0wiS : ale (Amount.ofInt 0) wiS)
    (h0aniS : ale (Amount.ofInt 0) aniS) :
    ale (benefit2Family wi wiS ani aniS)
      (benefit2Family wi wiS ani (deemedAniSpouse aniS wiS)) := by
  have hdeem : ale (deemedAniSpouse aniS wiS) aniS := by
    rw [deemedAniSpouse_eq]
    exact excess_le_left h0aniS
      (min_nonneg h0wiS (ale_zero_lit (by omega)))
  exact benefit2Family_antitone_aniS wi wiS ani hwi hwiS hani
    (deemedAniSpouse aniS wiS) aniS
    (pos_excess haniS (pos_min hwiS (pos_lit Nat.one_pos)))
    haniS hdeem

/-! ## No netting (finding 4) -/

/-- The seven s. 122.7 formula rules (the two deeming rules
    of s. 122.7(1.3), the two branches of s. 122.7(2), the
    three branches of s. 122.7(3)) mention only the four
    income variables. -/
theorem entitlement_vars_only :
    UsesOnly (ruleFormula rule_CWB_122_7_1_3a)
        ["wi", "wiS", "ani", "aniS"] ∧
    UsesOnly (ruleFormula rule_CWB_122_7_1_3b)
        ["wi", "wiS", "ani", "aniS"] ∧
    UsesOnly (ruleFormula rule_CWB_122_7_2_single)
        ["wi", "wiS", "ani", "aniS"] ∧
    UsesOnly (ruleFormula rule_CWB_122_7_2_family)
        ["wi", "wiS", "ani", "aniS"] ∧
    UsesOnly (ruleFormula rule_CWB_122_7_3a)
        ["wi", "wiS", "ani", "aniS"] ∧
    UsesOnly (ruleFormula rule_CWB_122_7_3b)
        ["wi", "wiS", "ani", "aniS"] ∧
    UsesOnly (ruleFormula rule_CWB_122_7_3c)
        ["wi", "wiS", "ani", "aniS"] :=
  ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

/-- Finding 4: the advance formula mentions only the
    preceding year's total ("prev"), and no entitlement
    formula mentions it. The two computations share no
    variable, so nothing in ss. 122.7 to 122.72 nets one
    against the other; any wash-out runs through assessment,
    outside these formulas. -/
theorem nonetting :
    varsOf (ruleFormula rule_CWB_122_72_1) = ["prev"] ∧
    (varsOf (ruleFormula rule_CWB_122_7_1_3a)).contains "prev"
        = false ∧
    (varsOf (ruleFormula rule_CWB_122_7_1_3b)).contains "prev"
        = false ∧
    (varsOf (ruleFormula rule_CWB_122_7_2_single)).contains "prev"
        = false ∧
    (varsOf (ruleFormula rule_CWB_122_7_2_family)).contains "prev"
        = false ∧
    (varsOf (ruleFormula rule_CWB_122_7_3a)).contains "prev"
        = false ∧
    (varsOf (ruleFormula rule_CWB_122_7_3b)).contains "prev"
        = false ∧
    (varsOf (ruleFormula rule_CWB_122_7_3c)).contains "prev"
        = false :=
  ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

/-! ## Exclusivity: not claimed by this regime -/

/-- The base and the supplement are not exclusive: at
    working income 20,000 and adjusted net income 20,000
    both are positive (1,395 and 720, the slice's golden
    cases), so `Exclusive` fails for this pair. The regime
    stacks them by design; the one anti-double-count in the
    block, s. 122.72(3)(b), is a deeming rule about who may
    receive an advance, and carries no formula. -/
theorem cwb_not_exclusive :
    ¬ Exclusive (benefit2Single (d 20000)) (supp3Single (d 20000)) := by
  intro h
  have h2 := h (d 20000)
  have g1 := ale_of_amountEq golden_1_single_max
  have g5 := ale_of_amountEq golden_5_supp
  have p1 : Pos (benefit2Single (d 20000) (d 20000)) := by
    rw [benefit2Single_eq]
    exact pos_excess
      (pos_min (pos_lit Nat.one_pos)
        (pos_mul (pos_lit (by omega))
          (pos_excess (pos_ofInt 20000) (pos_lit Nat.one_pos))))
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_ofInt 20000) (pos_lit Nat.one_pos)))
  have p5 : Pos (supp3Single (d 20000) (d 20000)) := by
    rw [supp3Single_eq]
    exact pos_excess
      (pos_min (pos_lit Nat.one_pos)
        (pos_mul (pos_lit (by omega))
          (pos_excess (pos_ofInt 20000) (pos_lit Nat.one_pos))))
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_ofInt 20000) (pos_lit Nat.one_pos)))
  cases h2 with
  | inl hb =>
    have h1 : (1395 : Int)
        * ((benefit2Single (d 20000) (d 20000)).den : Int)
        ≤ (benefit2Single (d 20000) (d 20000)).num * (1 : Int) := g1.2
    have h2' : (benefit2Single (d 20000) (d 20000)).num * (1 : Int)
        ≤ (0 : Int)
          * ((benefit2Single (d 20000) (d 20000)).den : Int) := hb
    have hd : (1 : Int)
        ≤ ((benefit2Single (d 20000) (d 20000)).den : Int) :=
      Int.natCast_pos.mpr p1
    have m := Int.mul_le_mul_of_nonneg_left hd
      (show (0 : Int) ≤ 1395 by omega)
    omega
  | inr hs =>
    have h1 : (720 : Int)
        * ((supp3Single (d 20000) (d 20000)).den : Int)
        ≤ (supp3Single (d 20000) (d 20000)).num * (1 : Int) := g5.2
    have h2' : (supp3Single (d 20000) (d 20000)).num * (1 : Int)
        ≤ (0 : Int)
          * ((supp3Single (d 20000) (d 20000)).den : Int) := hs
    have hd : (1 : Int)
        ≤ ((supp3Single (d 20000) (d 20000)).den : Int) :=
      Int.natCast_pos.mpr p5
    have m := Int.mul_le_mul_of_nonneg_left hd
      (show (0 : Int) ≤ 720 by omega)
    omega

/-! ## Combined 15 percent clawback bound (Finding 1, closed by Machinery M1)

Built on `excess_lipschitz_right`, `excess_lipschitz_left`,
`clawback_phaseout`, and `clawback_of_abuts` in `CaLaw.Rules.Properties`.
Each individual component's clawback rate is bounded by its statutory
phase-out rate (15 percent, or 7.5 percent for the s. 122.7(3)(c)
spouse-DTC branch), and because the base and supplement phase-outs abut
at 32,244 (single) and 42,197 (family), their combined sum has maximal
clawback rate 15 percent over every income pair `x ≤ y` and every
working income. -/

/-- General family abutment helper: for any working incomes and any
    combined adjusted net income `ani + aniS ≥ 42,197`, the family base
    benefit is zero. -/
theorem base_family_zero_of_sum_ge_42197 (wi wiS ani aniS : Amount)
    (hani : Pos ani) (haniS : Pos aniS)
    (h : ale (⟨42197, 1⟩ : Amount) (amountAdd ani aniS)) :
    amountEq (benefit2Family wi wiS ani aniS) (Amount.ofInt 0) = true := by
  rw [benefit2Family_eq]
  apply excess_eq_zero
  have hge := excess_ge_lit (t := 26177) (k := 16020) (pos_add hani haniS) h
  have hmul := mul_mono_right r15_nonneg hge
  have heq := ale_of_amountEq
    (a := amountMul ⟨15, 100⟩ (⟨16020, 1⟩ : Amount)) (b := ⟨2403, 1⟩)
    (by decide)
  have hB : ale (⟨2403, 1⟩ : Amount)
      (amountMul ⟨15, 100⟩
        (amountExcess (amountAdd ani aniS) ⟨26177, 1⟩)) :=
    ale_trans (pos_mul (pos_lit (by omega)) (pos_lit Nat.one_pos))
      heq.2 hmul
  exact ale_trans_lit 2403 min_le_left hB

/-- General family abutment helper: for any working incomes and any
    combined adjusted net income `ani + aniS ≤ 42,197`, the family
    supplement stands at its full phase-in value. -/
theorem supp_family_full_of_sum_le_42197 (wi wiS ani aniS : Amount)
    (hwi : Pos wi) (hani : Pos ani) (haniS : Pos aniS)
    (h : ale (amountAdd ani aniS) (⟨42197, 1⟩ : Amount)) :
    ale (supp3Family wi wiS ani aniS)
        (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) ∧
    ale (amountMin ⟨720, 1⟩
          (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
        (supp3Family wi wiS ani aniS) := by
  rw [supp3Family_eq]
  have hB := phaseout_term_zero r15_nonneg (pos_lit (by omega)) h
  exact full_of_phaseout_zero
    (min_nonneg (ale_zero_lit (by omega))
      (mul_nonneg r27_nonneg excess_nonneg))
    (pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos))))
    (pos_mul (pos_lit (by omega))
      (pos_excess (pos_add hani haniS) (pos_lit Nat.one_pos)))
    hB.1 hB.2

/-- Single base CWB has clawback rate at most 15 percent. -/
theorem clawback_base_single (wi : Amount) (hwi : Pos wi) :
    ClawbackBound (benefit2Single wi) ⟨15, 100⟩ := by
  intro ani1 ani2 ha1 ha2 h
  rw [benefit2Single_eq, benefit2Single_eq]
  have hC : Pos (amountMin ⟨1395, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨3000, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  exact clawback_phaseout hC r15_nonneg (pos_lit (by omega)) (pos_lit Nat.one_pos)
    ani1 ani2 ha1 ha2 h

/-- Single disability supplement has clawback rate at most 15 percent. -/
theorem clawback_supp_single (wi : Amount) (hwi : Pos wi) :
    ClawbackBound (supp3Single wi) ⟨15, 100⟩ := by
  intro ani1 ani2 ha1 ha2 h
  rw [supp3Single_eq, supp3Single_eq]
  have hC : Pos (amountMin ⟨720, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  exact clawback_phaseout hC r15_nonneg (pos_lit (by omega)) (pos_lit Nat.one_pos)
    ani1 ani2 ha1 ha2 h

/-- Finding 1 (single), fully proved over every working income and
    every pair `x ≤ y`: the combined single CWB (base plus disability
    supplement) falls by at most 15 percent of any rise in adjusted
    net income. -/
theorem clawback_single (wi : Amount) (hwi : Pos wi) :
    ClawbackBound
      (fun ani => amountAdd (benefit2Single wi ani) (supp3Single wi ani))
      ⟨15, 100⟩ := by
  have hCf : Pos (amountMin ⟨1395, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨3000, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  have hCg : Pos (amountMin ⟨720, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  have hab : Abuts (benefit2Single wi) (supp3Single wi)
      (fun _ => amountMin ⟨720, 1⟩
        (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
      (⟨32244, 1⟩ : Amount) :=
    ⟨fun ani hani h => base_zero_of_ge_32244 wi ani hani h,
     fun ani hani h => supp_full_of_le_32244 wi ani hwi hani h⟩
  exact clawback_of_abuts
    (fun ani hani => by
      rw [benefit2Single_eq]
      exact pos_excess hCf (pos_mul (pos_lit (by omega))
        (pos_excess hani (pos_lit Nat.one_pos))))
    (fun ani hani => by
      rw [supp3Single_eq]
      exact pos_excess hCg (pos_mul (pos_lit (by omega))
        (pos_excess hani (pos_lit Nat.one_pos))))
    hCg (pos_lit Nat.one_pos) r15_nonneg (pos_lit (by omega))
    (clawback_base_single wi hwi) (clawback_supp_single wi hwi) hab

/-- Family base CWB has clawback rate at most 15 percent in the
    claimant's adjusted net income. -/
theorem clawback_base_family_ani (wi wiS aniS : Amount)
    (hwi : Pos wi) (hwiS : Pos wiS) (haniS : Pos aniS) :
    ClawbackBound (fun ani => benefit2Family wi wiS ani aniS) ⟨15, 100⟩ := by
  intro ani1 ani2 ha1 ha2 h
  dsimp only
  rw [benefit2Family_eq, benefit2Family_eq]
  have hC : Pos (amountMin ⟨2403, 1⟩
      (amountMul ⟨27, 100⟩
        (amountExcess (amountAdd wi wiS) ⟨3000, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hwi hwiS) (pos_lit Nat.one_pos)))
  exact clawback_phaseout_add_right hC r15_nonneg (pos_lit (by omega))
    (pos_lit Nat.one_pos) haniS ani1 ani2 ha1 ha2 h

/-- Family disability supplement (s. 122.7(3)(b)) has clawback rate
    at most 15 percent in the claimant's adjusted net income. -/
theorem clawback_supp_family_ani (wi wiS aniS : Amount)
    (hwi : Pos wi) (haniS : Pos aniS) :
    ClawbackBound (fun ani => supp3Family wi wiS ani aniS) ⟨15, 100⟩ := by
  intro ani1 ani2 ha1 ha2 h
  dsimp only
  rw [supp3Family_eq, supp3Family_eq]
  have hC : Pos (amountMin ⟨720, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  exact clawback_phaseout_add_right hC r15_nonneg (pos_lit (by omega))
    (pos_lit Nat.one_pos) haniS ani1 ani2 ha1 ha2 h

/-- Spouse-DTC disability supplement (s. 122.7(3)(c)) has clawback rate
    at most 7.5 percent in the spouse's adjusted net income. -/
theorem clawback_supp_spouse_dtc_aniS (wi wiS ani : Amount)
    (hwi : Pos wi) (hani : Pos ani) :
    ClawbackBound (fun aniS => supp3SpouseDTC wi wiS ani aniS) ⟨75, 1000⟩ := by
  intro aniS1 aniS2 ha1 ha2 h
  dsimp only
  rw [supp3SpouseDTC_eq, supp3SpouseDTC_eq]
  have hC : Pos (amountMin ⟨720, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  exact clawback_phaseout_add_left hC r75_nonneg (pos_lit (by omega))
    (pos_lit Nat.one_pos) hani aniS1 aniS2 ha1 ha2 h

/-- Helper: adding `aniS` to `42,197 - aniS` equals `42,197`. -/
theorem add_sub_42197_eq (aniS : Amount) :
    amountEq (amountAdd (amountSub ⟨42197, 1⟩ aniS) aniS) ⟨42197, 1⟩ = true := by
  rw [amountEq_iff]
  show (amountAdd (amountSub ⟨42197, 1⟩ aniS) aniS).num * (1 : Int)
      = (42197 : Int) * ((amountAdd (amountSub ⟨42197, 1⟩ aniS) aniS).den : Int)
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountAdd, amountSub, natCast_mul', hcast, Int.mul_one, Int.one_mul,
    Int.sub_mul]
  have e2 : (42197 : Int) * (aniS.den : Int) * (aniS.den : Int)
      = (42197 : Int) * ((aniS.den : Int) * (aniS.den : Int)) := by ac_rfl
  omega

/-- Finding 1 (family), fully proved over every working income pair
    `(wi, wiS)`, every spouse adjusted net income `aniS`, and every
    pair `ani1 ≤ ani2`: the combined family CWB (base plus s. 122.7(3)(b)
    disability supplement) falls by at most 15 percent of any rise in
    adjusted net income. -/
theorem clawback_family_any (wi wiS aniS : Amount)
    (hwi : Pos wi) (hwiS : Pos wiS) (haniS : Pos aniS) :
    ClawbackBound
      (fun ani => amountAdd (benefit2Family wi wiS ani aniS)
                            (supp3Family wi wiS ani aniS))
      ⟨15, 100⟩ := by
  have hCf : Pos (amountMin ⟨2403, 1⟩
      (amountMul ⟨27, 100⟩
        (amountExcess (amountAdd wi wiS) ⟨3000, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hwi hwiS) (pos_lit Nat.one_pos)))
  have hCg : Pos (amountMin ⟨720, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  let pt : Amount := amountSub ⟨42197, 1⟩ aniS
  have hptP : Pos pt := pos_sub (pos_lit Nat.one_pos) haniS
  have hptEq := ale_of_amountEq (add_sub_42197_eq aniS)
  have hab : Abuts (fun ani => benefit2Family wi wiS ani aniS)
      (fun ani => supp3Family wi wiS ani aniS)
      (fun _ => amountMin ⟨720, 1⟩
        (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
      pt :=
    ⟨fun ani hani h =>
      base_family_zero_of_sum_ge_42197 wi wiS ani aniS hani haniS
        (ale_trans (pos_add hptP haniS) hptEq.2 (add_mono_left h)),
     fun ani hani h =>
      supp_family_full_of_sum_le_42197 wi wiS ani aniS hwi hani haniS
        (ale_trans (pos_add hptP haniS) (add_mono_left h) hptEq.1)⟩
  exact clawback_of_abuts
    (fun ani hani => by
      rw [benefit2Family_eq]
      exact pos_excess hCf (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani haniS) (pos_lit Nat.one_pos))))
    (fun ani hani => by
      rw [supp3Family_eq]
      exact pos_excess hCg (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani haniS) (pos_lit Nat.one_pos))))
    hCg hptP r15_nonneg (pos_lit (by omega))
    (clawback_base_family_ani wi wiS aniS hwi hwiS haniS)
    (clawback_supp_family_ani wi wiS aniS hwi haniS)
    hab

/-- Family base CWB has clawback rate at most 15 percent in the
    spouse's adjusted net income. -/
theorem clawback_base_family_aniS (wi wiS ani : Amount)
    (hwi : Pos wi) (hwiS : Pos wiS) (hani : Pos ani) :
    ClawbackBound (fun aniS => benefit2Family wi wiS ani aniS) ⟨15, 100⟩ := by
  intro aniS1 aniS2 ha1 ha2 h
  dsimp only
  rw [benefit2Family_eq, benefit2Family_eq]
  have hC : Pos (amountMin ⟨2403, 1⟩
      (amountMul ⟨27, 100⟩
        (amountExcess (amountAdd wi wiS) ⟨3000, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hwi hwiS) (pos_lit Nat.one_pos)))
  exact clawback_phaseout_add_left hC r15_nonneg (pos_lit (by omega))
    (pos_lit Nat.one_pos) hani aniS1 aniS2 ha1 ha2 h

/-- Family disability supplement (s. 122.7(3)(b)) has clawback rate
    at most 15 percent in the spouse's adjusted net income. -/
theorem clawback_supp_family_aniS (wi wiS ani : Amount)
    (hwi : Pos wi) (hani : Pos ani) :
    ClawbackBound (fun aniS => supp3Family wi wiS ani aniS) ⟨15, 100⟩ := by
  intro aniS1 aniS2 ha1 ha2 h
  dsimp only
  rw [supp3Family_eq, supp3Family_eq]
  have hC : Pos (amountMin ⟨720, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  exact clawback_phaseout_add_left hC r15_nonneg (pos_lit (by omega))
    (pos_lit Nat.one_pos) hani aniS1 aniS2 ha1 ha2 h

/-- Spouse-DTC disability supplement (s. 122.7(3)(c)) has clawback rate
    at most 7.5 percent in the claimant's adjusted net income. -/
theorem clawback_supp_spouse_dtc_ani (wi wiS aniS : Amount)
    (hwi : Pos wi) (haniS : Pos aniS) :
    ClawbackBound (fun ani => supp3SpouseDTC wi wiS ani aniS) ⟨75, 1000⟩ := by
  intro ani1 ani2 ha1 ha2 h
  dsimp only
  rw [supp3SpouseDTC_eq, supp3SpouseDTC_eq]
  have hC : Pos (amountMin ⟨720, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  exact clawback_phaseout_add_right hC r75_nonneg (pos_lit (by omega))
    (pos_lit Nat.one_pos) haniS ani1 ani2 ha1 ha2 h

/-- Helper: adding `ani` on the left to `42,197 - ani` equals `42,197`. -/
theorem add_left_sub_42197_eq (ani : Amount) :
    amountEq (amountAdd ani (amountSub ⟨42197, 1⟩ ani)) ⟨42197, 1⟩ = true := by
  rw [amountEq_iff]
  show (amountAdd ani (amountSub ⟨42197, 1⟩ ani)).num * (1 : Int)
      = (42197 : Int) * ((amountAdd ani (amountSub ⟨42197, 1⟩ ani)).den : Int)
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountAdd, amountSub, natCast_mul', hcast, Int.mul_one, Int.one_mul,
    Int.sub_mul]
  have e2 : (42197 : Int) * (ani.den : Int) * (ani.den : Int)
      = (42197 : Int) * ((ani.den : Int) * (ani.den : Int)) := by ac_rfl
  omega

/-- Finding 1 (family, s. 122.7(3)(b) branch, varying spouse's `aniS`). -/
theorem clawback_family_any_aniS (wi wiS ani : Amount)
    (hwi : Pos wi) (hwiS : Pos wiS) (hani : Pos ani) :
    ClawbackBound
      (fun aniS => amountAdd (benefit2Family wi wiS ani aniS)
                             (supp3Family wi wiS ani aniS))
      ⟨15, 100⟩ := by
  have hCf : Pos (amountMin ⟨2403, 1⟩
      (amountMul ⟨27, 100⟩
        (amountExcess (amountAdd wi wiS) ⟨3000, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hwi hwiS) (pos_lit Nat.one_pos)))
  have hCg : Pos (amountMin ⟨720, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  let pt : Amount := amountSub ⟨42197, 1⟩ ani
  have hptP : Pos pt := pos_sub (pos_lit Nat.one_pos) hani
  have hptEq := ale_of_amountEq (add_left_sub_42197_eq ani)
  have hab : Abuts (fun aniS => benefit2Family wi wiS ani aniS)
      (fun aniS => supp3Family wi wiS ani aniS)
      (fun _ => amountMin ⟨720, 1⟩
        (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
      pt :=
    ⟨fun aniS haniS h =>
      base_family_zero_of_sum_ge_42197 wi wiS ani aniS hani haniS
        (ale_trans (pos_add hani hptP) hptEq.2 (add_mono_right h)),
     fun aniS haniS h =>
      supp_family_full_of_sum_le_42197 wi wiS ani aniS hwi hani haniS
        (ale_trans (pos_add hani hptP) (add_mono_right h) hptEq.1)⟩
  exact clawback_of_abuts
    (fun aniS haniS => by
      rw [benefit2Family_eq]
      exact pos_excess hCf (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani haniS) (pos_lit Nat.one_pos))))
    (fun aniS haniS => by
      rw [supp3Family_eq]
      exact pos_excess hCg (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani haniS) (pos_lit Nat.one_pos))))
    hCg hptP r15_nonneg (pos_lit (by omega))
    (clawback_base_family_aniS wi wiS ani hwi hwiS hani)
    (clawback_supp_family_aniS wi wiS ani hwi hani)
    hab

/-- Finding 1 (family, s. 122.7(3)(c) spouse-DTC branch, varying `ani`):
    combined base (15 percent) plus spouse-DTC supplement (7.5 percent ≤
    15 percent) falls by at most 15 percent of any rise in `ani`. -/
theorem clawback_family_spouse_dtc_any (wi wiS aniS : Amount)
    (hwi : Pos wi) (hwiS : Pos wiS) (haniS : Pos aniS) :
    ClawbackBound
      (fun ani => amountAdd (benefit2Family wi wiS ani aniS)
                            (supp3SpouseDTC wi wiS ani aniS))
      ⟨15, 100⟩ := by
  have hCf : Pos (amountMin ⟨2403, 1⟩
      (amountMul ⟨27, 100⟩
        (amountExcess (amountAdd wi wiS) ⟨3000, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hwi hwiS) (pos_lit Nat.one_pos)))
  have hCg : Pos (amountMin ⟨720, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  let pt : Amount := amountSub ⟨42197, 1⟩ aniS
  have hptP : Pos pt := pos_sub (pos_lit Nat.one_pos) haniS
  have hptEq := ale_of_amountEq (add_sub_42197_eq aniS)
  have hab : Abuts (fun ani => benefit2Family wi wiS ani aniS)
      (fun ani => supp3SpouseDTC wi wiS ani aniS)
      (fun _ => amountMin ⟨720, 1⟩
        (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
      pt :=
    ⟨fun ani hani h =>
      base_family_zero_of_sum_ge_42197 wi wiS ani aniS hani haniS
        (ale_trans (pos_add hptP haniS) hptEq.2 (add_mono_left h)),
     fun ani hani h =>
      supp3c_full_of_le_42197 wi wiS ani aniS hwi hani haniS
        (ale_trans (pos_add hptP haniS) (add_mono_left h) hptEq.1)⟩
  have h75le15 : ale (⟨75, 1000⟩ : Amount) (⟨15, 100⟩ : Amount) := by
    show (75 : Int) * (100 : Int) ≤ (15 : Int) * (1000 : Int)
    omega
  exact clawback_of_abuts
    (fun ani hani => by
      rw [benefit2Family_eq]
      exact pos_excess hCf (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani haniS) (pos_lit Nat.one_pos))))
    (fun ani hani => by
      rw [supp3SpouseDTC_eq]
      exact pos_excess hCg (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani haniS) (pos_lit Nat.one_pos))))
    hCg hptP r15_nonneg (pos_lit (by omega))
    (clawback_base_family_ani wi wiS aniS hwi hwiS haniS)
    (clawback_mono_rate (pos_lit (by omega)) h75le15
      (clawback_supp_spouse_dtc_ani wi wiS aniS hwi haniS))
    hab

/-- Finding 1 (family, s. 122.7(3)(c) spouse-DTC branch, varying `aniS`):
    combined base (15 percent) plus spouse-DTC supplement (7.5 percent ≤
    15 percent) falls by at most 15 percent of any rise in `aniS`. -/
theorem clawback_family_spouse_dtc_any_aniS (wi wiS ani : Amount)
    (hwi : Pos wi) (hwiS : Pos wiS) (hani : Pos ani) :
    ClawbackBound
      (fun aniS => amountAdd (benefit2Family wi wiS ani aniS)
                             (supp3SpouseDTC wi wiS ani aniS))
      ⟨15, 100⟩ := by
  have hCf : Pos (amountMin ⟨2403, 1⟩
      (amountMul ⟨27, 100⟩
        (amountExcess (amountAdd wi wiS) ⟨3000, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hwi hwiS) (pos_lit Nat.one_pos)))
  have hCg : Pos (amountMin ⟨720, 1⟩
      (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩))) :=
    pos_min (pos_lit Nat.one_pos)
      (pos_mul (pos_lit (by omega)) (pos_excess hwi (pos_lit Nat.one_pos)))
  let pt : Amount := amountSub ⟨42197, 1⟩ ani
  have hptP : Pos pt := pos_sub (pos_lit Nat.one_pos) hani
  have hptEq := ale_of_amountEq (add_left_sub_42197_eq ani)
  have hab : Abuts (fun aniS => benefit2Family wi wiS ani aniS)
      (fun aniS => supp3SpouseDTC wi wiS ani aniS)
      (fun _ => amountMin ⟨720, 1⟩
        (amountMul ⟨27, 100⟩ (amountExcess wi ⟨1150, 1⟩)))
      pt :=
    ⟨fun aniS haniS h =>
      base_family_zero_of_sum_ge_42197 wi wiS ani aniS hani haniS
        (ale_trans (pos_add hani hptP) hptEq.2 (add_mono_right h)),
     fun aniS haniS h =>
      supp3c_full_of_le_42197 wi wiS ani aniS hwi hani haniS
        (ale_trans (pos_add hani hptP) (add_mono_right h) hptEq.1)⟩
  have h75le15 : ale (⟨75, 1000⟩ : Amount) (⟨15, 100⟩ : Amount) := by
    show (75 : Int) * (100 : Int) ≤ (15 : Int) * (1000 : Int)
    omega
  exact clawback_of_abuts
    (fun aniS haniS => by
      rw [benefit2Family_eq]
      exact pos_excess hCf (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani haniS) (pos_lit Nat.one_pos))))
    (fun aniS haniS => by
      rw [supp3SpouseDTC_eq]
      exact pos_excess hCg (pos_mul (pos_lit (by omega))
        (pos_excess (pos_add hani haniS) (pos_lit Nat.one_pos))))
    hCg hptP r15_nonneg (pos_lit (by omega))
    (clawback_base_family_aniS wi wiS ani hwi hwiS hani)
    (clawback_mono_rate (pos_lit (by omega)) h75le15
      (clawback_supp_spouse_dtc_aniS wi wiS ani hwi hani))
    hab

/-- Finding 1 (family, combined-income specialization at `aniS = 0`). -/
theorem clawback_family (wi wiS : Amount) (hwi : Pos wi) (hwiS : Pos wiS) :
    ClawbackBound
      (fun s => amountAdd (benefit2Family wi wiS s (d 0))
                          (supp3Family wi wiS s (d 0)))
      ⟨15, 100⟩ :=
  clawback_family_any wi wiS (d 0) hwi hwiS (pos_ofInt 0)

end CaLaw.Rules
