import CaLaw.Rules.RegisteredPlans
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.RegisteredPlansProperties: the registered plans
properties, proved over the full input range

Combination properties for the ita-registered-plans slice
(ITA ss. 146.6, 204.1, 204.2, 207.02, 207.021), stated on the
slice's own evaluation functions and proved for every input,
using the property layer in CaLaw.Rules.Properties. Where a
statement needs inputs to be genuine quantities (positive
denominators), the hypothesis is stated.

1. The s. 204.1(2.1) monthly RRSP tax is never negative on a
   nonnegative cumulative excess amount (rrspExcessTax_nonneg)
   and never falls as that amount rises
   (rrspExcessTax_monotone).
2. The s. 204.2(1.1) cumulative excess amount is never
   negative, at any input: the "amount, if any" floor
   (rrspCumulativeExcess_floor).
3. No tax inside the room: when undeducted RRSP premiums do not
   exceed A + B + R + C + D + E, the cumulative excess amount is
   zero and so is the monthly tax on it
   (rrspCumulativeExcess_zero_inside_room,
   rrspExcessTax_zero_inside_room).
4. The s. 146.6(5) FHSA deduction ceiling never exceeds the
   $40,000 lifetime limit when prior deductions and the net
   RRSP-to-FHSA transfer amount are nonnegative
   (fhsaDeductionCap_le_lifetime).
5. The s. 207.02 TFSA and s. 207.021 FHSA monthly taxes are
   never negative on a nonnegative input and never fall as the
   input rises (tfsaExcessTax_nonneg, tfsaExcessTax_monotone,
   fhsaExcessTax_nonneg, fhsaExcessTax_monotone).

## Limits recorded

None. Every candidate property is proved over its full stated
range. Two readings are worth stating plainly:

* "Never negative" for the three rate taxes is stated for
  nonnegative inputs, since each is 1/100 of its input and a
  negative input is not a quantity the statute produces.
  Nothing is weakened beyond that.
* The no-tax-inside-room hypothesis is the statutory one,
  written out as the sum A + B + R + C + D + E with B
  computed as the excess of the lesser of the dollar limit and
  18% of earned income over the pension adjustments. The
  hypothesis and conclusion use the layer's cross-multiplied
  order (ale) and amountEq. Positive denominators (Pos) are
  assumed only where the layer's lemmas need them: the three
  monotonicity statements (through the Monotone definition)
  and the FHSA cap, whose prior deductions and net transfer
  amount are stated as genuine quantities.
-/

namespace CaLaw.Rules.RegisteredPlans

/-! ## The encoded formulas, as amount algebra

Each evaluation function of the slice, unfolded once. The
proofs are `rfl`: evaluation of the encoded expression is the
amount expression on the right, by the definitions. -/

theorem rrspCumulativeExcess_eq
    (u a l i pa r c g e : Amount) :
    rrspCumulativeExcess u a l i pa r c g e =
      amountExcess u
        (amountAdd (amountAdd (amountAdd (amountAdd
          (amountAdd a
            (amountExcess (amountMin l (amountMul ⟨18, 100⟩ i)) pa))
          r) c) g) e) := rfl

theorem rrspExcessTax_eq (x : Amount) :
    rrspExcessTax x = amountMul ⟨1, 100⟩ x := rfl

theorem tfsaExcessTax_eq (x : Amount) :
    tfsaExcessTax x = amountMul ⟨1, 100⟩ x := rfl

theorem fhsaExcessTax_eq (x : Amount) :
    fhsaExcessTax x = amountMul ⟨1, 100⟩ x := rfl

theorem fhsaDeductionCap_eq (t p n : Amount) :
    fhsaDeductionCap t p n =
      amountMin (amountSub t p)
        (amountExcess ⟨40000, 1⟩ (amountAdd p n)) := rfl

/-! ## Helpers -/

private theorem ale_zero_one_hundredth :
    ale (Amount.ofInt 0) (⟨1, 100⟩ : Amount) := by
  show (0 : Int) * (100 : Int) ≤ (1 : Int) * (1 : Int)
  decide

/-- A sum of nonnegative amounts is nonnegative. -/
private theorem add_nonneg' {a b : Amount}
    (ha : ale (Amount.ofInt 0) a) (hb : ale (Amount.ofInt 0) b) :
    ale (Amount.ofInt 0) (amountAdd a b) := by
  have ha' : 0 ≤ a.num := ale_zero_iff.mp ha
  have hb' : 0 ≤ b.num := ale_zero_iff.mp hb
  apply ale_zero_iff.mpr
  show 0 ≤ a.num * (b.den : Int) + b.num * (a.den : Int)
  have h1 := Int.mul_nonneg ha' (Int.natCast_nonneg b.den)
  have h2 := Int.mul_nonneg hb' (Int.natCast_nonneg a.den)
  omega

/-- A zero-valued amount taxed at 1/100 is zero-valued. -/
private theorem one_hundredth_of_zero {x : Amount}
    (h : amountEq x (Amount.ofInt 0) = true) :
    amountEq (amountMul ⟨1, 100⟩ x) (Amount.ofInt 0) = true := by
  have h' : x.num * (1 : Int) = (0 : Int) * (x.den : Int) :=
    amountEq_iff.mp h
  rw [amountEq_iff]
  show (1 : Int) * x.num * (1 : Int)
      = (0 : Int) * (((100 : Nat) * x.den : Nat) : Int)
  omega

/-! ## 1. The monthly RRSP tax -/

/-- The monthly RRSP tax is never negative on a nonnegative
    cumulative excess amount. -/
theorem rrspExcessTax_nonneg {x : Amount}
    (hx : ale (Amount.ofInt 0) x) :
    ale (Amount.ofInt 0) (rrspExcessTax x) := by
  rw [rrspExcessTax_eq]
  exact mul_nonneg ale_zero_one_hundredth hx

/-- The monthly RRSP tax never falls as the cumulative excess
    amount rises. -/
theorem rrspExcessTax_monotone : Monotone rrspExcessTax :=
  fun x y _ _ h => by
    rw [rrspExcessTax_eq, rrspExcessTax_eq]
    exact mul_mono_right ale_zero_one_hundredth h

/-! ## 2. The cumulative excess amount is floored -/

/-- The cumulative excess amount is never negative, at any
    input, and in any one varying input with the others fixed:
    the statute's "amount, if any" floor. -/
theorem rrspCumulativeExcess_floor (a l i pa r c g e : Amount) :
    Floor (fun u => rrspCumulativeExcess u a l i pa r c g e) := by
  intro u
  show ale (Amount.ofInt 0) (rrspCumulativeExcess u a l i pa r c g e)
  rw [rrspCumulativeExcess_eq]
  exact excess_nonneg

/-! ## 3. No tax inside the room -/

/-- When undeducted premiums do not exceed A + B + R + C + D + E
    (the statutory total, with B written out), the cumulative
    excess amount is zero. -/
theorem rrspCumulativeExcess_zero_inside_room
    (u a l i pa r c g e : Amount)
    (h : ale u
      (amountAdd (amountAdd (amountAdd (amountAdd
        (amountAdd a
          (amountExcess (amountMin l (amountMul ⟨18, 100⟩ i)) pa))
        r) c) g) e)) :
    amountEq (rrspCumulativeExcess u a l i pa r c g e)
      (Amount.ofInt 0) = true := by
  rw [rrspCumulativeExcess_eq]
  exact excess_eq_zero h

/-- Inside the room the monthly RRSP tax on the cumulative
    excess amount is zero. -/
theorem rrspExcessTax_zero_inside_room
    (u a l i pa r c g e : Amount)
    (h : ale u
      (amountAdd (amountAdd (amountAdd (amountAdd
        (amountAdd a
          (amountExcess (amountMin l (amountMul ⟨18, 100⟩ i)) pa))
        r) c) g) e)) :
    amountEq
      (rrspExcessTax (rrspCumulativeExcess u a l i pa r c g e))
      (Amount.ofInt 0) = true := by
  rw [rrspExcessTax_eq]
  exact one_hundredth_of_zero
    (rrspCumulativeExcess_zero_inside_room u a l i pa r c g e h)

/-! ## 4. The FHSA lifetime cap -/

/-- The FHSA deduction ceiling never exceeds the $40,000
    lifetime limit when prior deductions and the net
    RRSP-to-FHSA transfer amount are nonnegative genuine
    quantities: the least-of is at most its second member, an
    excess of 40,000. -/
theorem fhsaDeductionCap_le_lifetime {t p n : Amount}
    (hpp : Pos p) (hpn : Pos n)
    (hp : ale (Amount.ofInt 0) p) (hn : ale (Amount.ofInt 0) n) :
    ale (fhsaDeductionCap t p n) (Amount.ofInt 40000) := by
  rw [fhsaDeductionCap_eq]
  have h40 : ale (Amount.ofInt 0) (⟨40000, 1⟩ : Amount) := by
    show (0 : Int) * (1 : Int) ≤ (40000 : Int) * (1 : Int)
    decide
  exact ale_trans
    (pos_excess (show Pos (⟨40000, 1⟩ : Amount) from Nat.one_pos)
      (pos_add hpp hpn))
    min_le_right
    (excess_le_left h40 (add_nonneg' hp hn))

/-! ## 5. The TFSA and FHSA monthly taxes -/

theorem tfsaExcessTax_nonneg {x : Amount}
    (hx : ale (Amount.ofInt 0) x) :
    ale (Amount.ofInt 0) (tfsaExcessTax x) := by
  rw [tfsaExcessTax_eq]
  exact mul_nonneg ale_zero_one_hundredth hx

theorem tfsaExcessTax_monotone : Monotone tfsaExcessTax :=
  fun x y _ _ h => by
    rw [tfsaExcessTax_eq, tfsaExcessTax_eq]
    exact mul_mono_right ale_zero_one_hundredth h

theorem fhsaExcessTax_nonneg {x : Amount}
    (hx : ale (Amount.ofInt 0) x) :
    ale (Amount.ofInt 0) (fhsaExcessTax x) := by
  rw [fhsaExcessTax_eq]
  exact mul_nonneg ale_zero_one_hundredth hx

theorem fhsaExcessTax_monotone : Monotone fhsaExcessTax :=
  fun x y _ _ h => by
    rw [fhsaExcessTax_eq, fhsaExcessTax_eq]
    exact mul_mono_right ale_zero_one_hundredth h

end CaLaw.Rules.RegisteredPlans
