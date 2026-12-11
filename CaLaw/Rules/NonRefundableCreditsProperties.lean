import CaLaw.Rules.NonRefundableCredits
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.NonRefundableCreditsProperties: the non-refundable
credits, properties proved over the full input range

Combination claims about the encoded formulas of the
non-refundable credits block (Income Tax Act ss. 118 to
118.95), stated in the property kinds of
CaLaw.Rules.Properties and proved for every input (amounts
with positive denominators: genuine quantities). What is
proved here is the evidence of record for those claims.

The claims, and their status:

1. Caps in the scoping provisions. The part-year resident
   amount (s. 118.91(b)(ii)), the separate-returns total
   (s. 118.93) and the year-of-bankruptcy total
   (s. 118.95(b)) are each the lesser of two amounts, so each
   is at most either of them (partYearCap_le_part,
   partYearCap_le_full, separateReturnsCap_le_claimed,
   separateReturnsCap_le_limit, bankruptcyCap_le_total,
   bankruptcyCap_le_noBankruptcy).
2. The carry-forward deduction (s. 118.61(2)) is at most the
   unused balance and at most the tax limit
   (carryDeduction_le_unused, carryDeduction_le_taxLimit).
3. The basic personal amount (s. 118(1.1)) lies between its
   printed floor and ceiling ($12,298 and $15,000) at every
   income, and never rises as income rises
   (bpa_ge_floor, bpa_le_ceiling, bpa_antitone).
4. The tuition credit (s. 118.5(1)(a)) and the student loan
   interest credit (s. 118.62) are 14 percent of their base,
   so each is never negative on a nonnegative base and never
   falls as the base rises (tuitionCredit_floor,
   loanInterestCredit_floor, tuitionCredit_monotone,
   loanInterestCredit_monotone).

Not claimed, and why. No floor is claimed for the spouse or
dependant amounts, the medical expense credit or the top-up
tax credit: the statute states none and the encodings apply
none, so each can go below zero (the slice's own
combo_med_no_floor_stated_so_negative records one case).
The ordering of s. 118.92 is a list of conditions on one
rule; no proof about the order is stated because the spec has
no sequencing machinery. The claims about s. 118.2, 118.1
and the gift credit's rate tiers are checked at the golden
points of the slice and are not lifted here.
-/

namespace CaLaw.Rules

open CaLaw.Rules.NonRefundableCredits

/-- Positivity of a literal amount's denominator. -/
theorem nrc_pos_lit {n : Int} {d : Nat} (hd : 0 < d) :
    Pos (⟨n, d⟩ : Amount) := hd

/-- A literal amount with a nonnegative numerator is
    nonnegative in the order. -/
theorem nrc_ale_zero_lit {n : Int} {d : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, d⟩ : Amount) := by
  show (0 : Int) * (d : Int) ≤ n * (1 : Int)
  simpa using hn

/-- A plain subtraction is at most its left argument when
    the subtrahend is nonnegative. -/
theorem nrc_sub_le_left {a b : Amount}
    (hb : ale (Amount.ofInt 0) b) :
    ale (amountSub a b) a := by
  have hb' : 0 ≤ b.num := ale_zero_iff.mp hb
  show (amountSub a b).num * (a.den : Int)
    ≤ a.num * ((amountSub a b).den : Int)
  simp only [amountSub, natCast_mul', Int.sub_mul]
  have h1 : (0 : Int) ≤ b.num * ((a.den : Int) * (a.den : Int)) :=
    Int.mul_nonneg hb'
      (Int.mul_nonneg (Int.natCast_nonneg _) (Int.natCast_nonneg _))
  have e1 : a.num * (b.den : Int) * (a.den : Int)
      = a.num * ((a.den : Int) * (b.den : Int)) := by ac_rfl
  have e2 : b.num * (a.den : Int) * (a.den : Int)
      = b.num * ((a.den : Int) * (a.den : Int)) := by ac_rfl
  omega

/-! ## The encoded formulas, as amount algebra

Each evaluation function of the slice, unfolded once. The
proofs are `rfl`: evaluation of the encoded expression is
the amount expression on the right, by the definitions. -/

theorem partYearCap_eq (partAmt fullAmt : Amount) :
    partYearCap partAmt fullAmt = amountMin partAmt fullAmt := rfl

theorem separateReturnsCap_eq (sepClaimed sepLimit : Amount) :
    separateReturnsCap sepClaimed sepLimit =
      amountMin sepClaimed sepLimit := rfl

theorem bankruptcyCap_eq (bkTotal noBkAmt : Amount) :
    bankruptcyCap bkTotal noBkAmt = amountMin bkTotal noBkAmt := rfl

theorem carryDeduction_eq (unusedPrev taxLimit : Amount) :
    tuitionCarryDeduction unusedPrev taxLimit =
      amountMin unusedPrev taxLimit := rfl

theorem tuitionCredit_eq (tuitFees : Amount) :
    tuitionCredit tuitFees = amountMul ⟨14, 100⟩ tuitFees := rfl

theorem loanInterestCredit_eq (loanInt : Amount) :
    loanInterestCredit loanInt = amountMul ⟨14, 100⟩ loanInt := rfl

theorem bpa_eq (inc : Amount) :
    bpa inc =
      amountAdd ⟨12298, 1⟩
        (amountSub (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩)
          (amountMul (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩)
            (amountMin ⟨1, 1⟩
              (amountMul ⟨1, 75532⟩
                (amountExcess inc ⟨177882, 1⟩))))) := rfl

/-! ## Caps from the lesser-of formulas -/

theorem partYearCap_le_part (partAmt fullAmt : Amount) :
    ale (partYearCap partAmt fullAmt) partAmt := by
  rw [partYearCap_eq]
  exact min_le_left

theorem partYearCap_le_full (partAmt fullAmt : Amount) :
    ale (partYearCap partAmt fullAmt) fullAmt := by
  rw [partYearCap_eq]
  exact min_le_right

theorem separateReturnsCap_le_claimed (sepClaimed sepLimit : Amount) :
    ale (separateReturnsCap sepClaimed sepLimit) sepClaimed := by
  rw [separateReturnsCap_eq]
  exact min_le_left

theorem separateReturnsCap_le_limit (sepClaimed sepLimit : Amount) :
    ale (separateReturnsCap sepClaimed sepLimit) sepLimit := by
  rw [separateReturnsCap_eq]
  exact min_le_right

theorem bankruptcyCap_le_total (bkTotal noBkAmt : Amount) :
    ale (bankruptcyCap bkTotal noBkAmt) bkTotal := by
  rw [bankruptcyCap_eq]
  exact min_le_left

theorem bankruptcyCap_le_noBankruptcy (bkTotal noBkAmt : Amount) :
    ale (bankruptcyCap bkTotal noBkAmt) noBkAmt := by
  rw [bankruptcyCap_eq]
  exact min_le_right

theorem carryDeduction_le_unused (unusedPrev taxLimit : Amount) :
    ale (tuitionCarryDeduction unusedPrev taxLimit) unusedPrev := by
  rw [carryDeduction_eq]
  exact min_le_left

theorem carryDeduction_le_taxLimit (unusedPrev taxLimit : Amount) :
    ale (tuitionCarryDeduction unusedPrev taxLimit) taxLimit := by
  rw [carryDeduction_eq]
  exact min_le_right

/-! ## The 14 percent credits: floor and monotonicity -/

/-- The tuition credit is never negative on a nonnegative
    fee base. -/
theorem tuitionCredit_floor (tuitFees : Amount)
    (h : ale (Amount.ofInt 0) tuitFees) :
    ale (Amount.ofInt 0) (tuitionCredit tuitFees) := by
  rw [tuitionCredit_eq]
  exact mul_nonneg (nrc_ale_zero_lit (by omega)) h

theorem loanInterestCredit_floor (loanInt : Amount)
    (h : ale (Amount.ofInt 0) loanInt) :
    ale (Amount.ofInt 0) (loanInterestCredit loanInt) := by
  rw [loanInterestCredit_eq]
  exact mul_nonneg (nrc_ale_zero_lit (by omega)) h

theorem tuitionCredit_monotone : Monotone tuitionCredit :=
  fun x y _hx _hy h => by
    rw [tuitionCredit_eq, tuitionCredit_eq]
    exact mul_mono_right (nrc_ale_zero_lit (by omega)) h

theorem loanInterestCredit_monotone : Monotone loanInterestCredit :=
  fun x y _hx _hy h => by
    rw [loanInterestCredit_eq, loanInterestCredit_eq]
    exact mul_mono_right (nrc_ale_zero_lit (by omega)) h

/-! ## The basic personal amount: bounds and phase-out shape

With C = 15,000 - 12,298 and E the phase-out ratio, the amount
is 12,298 + (C - C x E). The ratio E is the lesser of 1 and
a rate times an excess, so it sits between zero and one, and
it rises with income. -/

/-- The phase-out ratio is nonnegative. -/
theorem bpa_ratio_nonneg (inc : Amount) :
    ale (Amount.ofInt 0)
      (amountMin ⟨1, 1⟩
        (amountMul ⟨1, 75532⟩ (amountExcess inc ⟨177882, 1⟩))) :=
  min_nonneg (nrc_ale_zero_lit (by omega))
    (mul_nonneg (nrc_ale_zero_lit (by omega)) excess_nonneg)

/-- The phase-out ratio is at most one. -/
theorem bpa_ratio_le_one (inc : Amount) :
    ale (amountMin ⟨1, 1⟩
        (amountMul ⟨1, 75532⟩ (amountExcess inc ⟨177882, 1⟩)))
      ⟨1, 1⟩ :=
  min_le_left

/-- The amount lost to the phase-out, C x E, is nonnegative. -/
theorem bpa_loss_nonneg (inc : Amount) :
    ale (Amount.ofInt 0)
      (amountMul (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩)
        (amountMin ⟨1, 1⟩
          (amountMul ⟨1, 75532⟩ (amountExcess inc ⟨177882, 1⟩)))) :=
  mul_nonneg (nrc_ale_zero_lit (by decide)) (bpa_ratio_nonneg inc)

/-- The amount lost to the phase-out is at most C. -/
theorem bpa_loss_le_c (inc : Amount) :
    ale (amountMul (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩)
        (amountMin ⟨1, 1⟩
          (amountMul ⟨1, 75532⟩ (amountExcess inc ⟨177882, 1⟩))))
      (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩) := by
  have h1 := mul_mono_right
    (nrc_ale_zero_lit (n := 2702) (d := 1) (by decide) :
      ale (Amount.ofInt 0) (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩))
    (bpa_ratio_le_one inc)
  have h2 : amountEq (amountMul (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩) ⟨1, 1⟩)
      (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩) = true := by decide
  exact ale_trans
    (pos_mul (show Pos (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩) from Nat.one_pos)
      (nrc_pos_lit Nat.one_pos))
    h1 (ale_of_amountEq h2).1

/-- The basic personal amount is at least its printed floor,
    $12,298, at every income. -/
theorem bpa_ge_floor (inc : Amount) :
    ale ⟨12298, 1⟩ (bpa inc) := by
  rw [bpa_eq]
  have hsub := sub_nonneg_of_le (bpa_loss_le_c inc)
  have h1 := add_mono_right (c := (⟨12298, 1⟩ : Amount)) hsub
  exact ale_trans (nrc_pos_lit Nat.one_pos)
    (ale_of_amountEq (add_zero_amountEq (a := (⟨12298, 1⟩ : Amount)))).2 h1

/-- The basic personal amount is at most its printed ceiling,
    $15,000, at every income. -/
theorem bpa_le_ceiling (inc : Amount) :
    ale (bpa inc) ⟨15000, 1⟩ := by
  rw [bpa_eq]
  have hsub := nrc_sub_le_left
    (a := amountSub ⟨15000, 1⟩ ⟨12298, 1⟩) (bpa_loss_nonneg inc)
  have h1 := add_mono_right (c := (⟨12298, 1⟩ : Amount)) hsub
  have h2 : amountEq (amountAdd ⟨12298, 1⟩
      (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩)) ⟨15000, 1⟩ = true := by decide
  exact ale_trans
    (show Pos (amountAdd ⟨12298, 1⟩ (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩))
      from Nat.one_pos)
    h1 (ale_of_amountEq h2).1

/-- The basic personal amount never rises as income rises. -/
theorem bpa_antitone : Antitone bpa :=
  fun x y hx hy h => by
    rw [bpa_eq, bpa_eq]
    have hex := excess_mono_left (b := (⟨177882, 1⟩ : Amount)) hy
      (nrc_pos_lit Nat.one_pos) h
    have hrate := mul_mono_right
      (nrc_ale_zero_lit (n := 1) (d := 75532) (by decide)) hex
    have hmin := min_mono_right (z := (⟨1, 1⟩ : Amount))
      (pos_mul (nrc_pos_lit (by decide))
        (pos_excess hx (nrc_pos_lit Nat.one_pos))) hrate
    have hmul := mul_mono_right
      (nrc_ale_zero_lit (n := 2702) (d := 1) (by decide) :
        ale (Amount.ofInt 0) (amountSub ⟨15000, 1⟩ ⟨12298, 1⟩)) hmin
    exact add_mono_right (sub_anti_right hmul)

end CaLaw.Rules
