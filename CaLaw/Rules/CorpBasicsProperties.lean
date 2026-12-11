import CaLaw.Rules.CorpBasics
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.CorpBasicsProperties: the corporate basics
properties, proved over the full input range

Combination properties for the ita-corp-basics slice (ITA
ss. 123-125.1), stated on the slice's own evaluation
functions and proved for every input (amounts with positive
denominators: genuine quantities), using the property layer
in CaLaw.Rules.Properties. The properties are the ones the
combination analysis of the encoded formulas turns on:

1. The s. 123(1) basic rate tax is monotone in the amount
   taxable (tax123_monotone).
2. The s. 125(1) small business deduction never exceeds the
   deduction rate times the business limit, the third member
   of the least-of (sbd_le_rate_limit), and it is monotone in
   the paragraph (1)(a) amount (sbd_monotone_amtA) and never
   negative on nonnegative inputs (sbd_nonneg).
3. The s. 125(5.1) reduced business limit never exceeds the
   unreduced limit (bl51_le_limit) and is never negative
   (bl51_nonneg): the subsection is a reduction, and the
   encoding's recorded convention (the two inner differences
   floored at zero) is exactly what makes the first of these
   true on the full range; on a literal unfloored reading of
   the inner formulas the reduced limit could exceed the
   limit where both inner terms are negative.
-/

namespace CaLaw.Rules

open CaLaw.Rules.CorpBasics

/-- Positivity of a literal amount's denominator. -/
private theorem pos_lit {n : Int} {d : Nat} (hd : 0 < d) :
    Pos (⟨n, d⟩ : Amount) := hd

/-- A literal amount with a nonnegative numerator is
    nonnegative in the order. -/
private theorem ale_zero_lit {n : Int} {d : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, d⟩ : Amount) := by
  show (0 : Int) * (d : Int) ≤ n * (1 : Int)
  simpa using hn

/-- The maximum of two nonnegative amounts is nonnegative. -/
private theorem max_nonneg {a b : Amount} (ha : ale (Amount.ofInt 0) a)
    (hb : ale (Amount.ofInt 0) b) :
    ale (Amount.ofInt 0) (amountMax a b) := by
  by_cases h1 : amountLe a b = true
  · rw [max_eq_right_of_le h1]
    exact hb
  · rw [max_eq_left_of_not_le h1]
    exact ha

/-! ## The encoded formulas, as amount algebra

Each evaluation function of the slice, unfolded once. The
proofs are `rfl`: evaluation of the encoded expression is
the amount expression on the right, by the definitions. -/

theorem tax123_eq (x : Amount) :
    tax123 x = amountMul ⟨38, 100⟩ x := rfl

theorem sbd_eq (r a b l : Amount) :
    sbd r a b l = amountMul r (amountMin a (amountMin b l)) := rfl

theorem bl51_eq (l t e : Amount) :
    blReduced51 l t e =
      amountExcess l
        (amountMax
          (amountMul l
            (amountMul ⟨1, 90000⟩
              (amountMul ⟨225, 100000⟩
                (amountExcess t ⟨10000000, 1⟩))))
          (amountMul (amountMul ⟨1, 500000⟩ l)
            (amountMul ⟨5, 1⟩ (amountExcess e ⟨50000, 1⟩)))) := rfl

/-! ## Floors -/

/-- The small business deduction is never negative on
    nonnegative inputs. -/
theorem sbd_nonneg {r a b l : Amount} (hr : ale (Amount.ofInt 0) r)
    (ha : ale (Amount.ofInt 0) a) (hb : ale (Amount.ofInt 0) b)
    (hl : ale (Amount.ofInt 0) l) :
    ale (Amount.ofInt 0) (sbd r a b l) := by
  rw [sbd_eq]
  exact mul_nonneg hr (min_nonneg ha (min_nonneg hb hl))

/-- The reduced business limit is never negative, at any
    input: the outer "amount, if any" floor. -/
theorem bl51_nonneg (l t e : Amount) :
    ale (Amount.ofInt 0) (blReduced51 l t e) := by
  rw [bl51_eq]
  exact excess_nonneg

/-! ## Bounds and monotonicity -/

/-- The s. 123(1) basic rate tax never falls as the amount
    taxable rises. -/
theorem tax123_monotone : Monotone tax123 :=
  fun x y _ _ h => by
    rw [tax123_eq, tax123_eq]
    exact mul_mono_right (ale_zero_lit (by omega)) h

/-- The small business deduction never exceeds the rate
    times the business limit: the least-of is at most its
    third member. -/
theorem sbd_le_rate_limit {r a b l : Amount}
    (hr : ale (Amount.ofInt 0) r) (hb : Pos b) (hl : Pos l) :
    ale (sbd r a b l) (amountMul r l) := by
  rw [sbd_eq]
  have h1 : ale (amountMin a (amountMin b l)) (amountMin b l) :=
    min_le_right
  have h2 : ale (amountMin b l) l := min_le_right
  have h3 : ale (amountMin a (amountMin b l)) l :=
    ale_trans (pos_min hb hl) h1 h2
  exact mul_mono_right hr h3

/-- The small business deduction never falls as the
    paragraph (1)(a) amount rises. -/
theorem sbd_monotone_amtA {r b l : Amount}
    (hr : ale (Amount.ofInt 0) r) (hb : Pos b) (hl : Pos l) :
    Monotone (fun a => sbd r a b l) :=
  fun a1 a2 ha1 _ h => by
    dsimp only
    rw [sbd_eq, sbd_eq]
    exact mul_mono_right hr
      (min_mono_left ha1 h)

/-- The s. 125(5.1) reduced business limit never exceeds
    the unreduced limit, on the full input range: the
    subsection only reduces. This is the property the
    recorded flooring convention in ITA-125-5.1 secures;
    both grind branches are nonnegative on every input
    because the inner differences are floored. -/
theorem bl51_le_limit {l t e : Amount} (hl : ale (Amount.ofInt 0) l) :
    ale (blReduced51 l t e) l := by
  rw [bl51_eq]
  apply excess_le_left hl
  apply max_nonneg
  · exact mul_nonneg hl
      (mul_nonneg (ale_zero_lit (by omega))
        (mul_nonneg (ale_zero_lit (by omega)) excess_nonneg))
  · exact mul_nonneg
      (mul_nonneg (ale_zero_lit (by omega)) hl)
      (mul_nonneg (ale_zero_lit (by omega)) excess_nonneg)

end CaLaw.Rules
