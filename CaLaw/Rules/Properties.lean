import CaLaw.Rules

/-!
# CaLaw.Rules.Properties: the property layer

Stage 1 checked the Workers Benefit formulas at 48,841 grid
points. A grid can miss the input where a formula breaks, and
it says nothing about inputs between its points. This file is
the layer above the grid: property kinds stated once, and the
amount-algebra lemmas that let a regime prove them over the
full input range of its typed formulas.

The order on amounts is the core's cross-multiplication order
(`amountLe`), stated here as a proposition (`ale`). One
representation fact shapes the statements: an `Amount` with
denominator zero is not a quantity, and the cross-multiplied
order misbehaves on it (monotonicity of `amountMin` and
`amountMax` through such an amount fails). Properties are
therefore stated over amounts with positive denominators
(`Pos`), which every amount the encodings construct has, and
which any genuine input quantity has. Denominators of
constructed amounts stay positive under every operation (the
`pos_*` lemmas below).

Proof technique, recorded because core Lean has no `ring` or
`nlinarith`: unfold the operation, rewrite the goal and the
hypotheses to raw integer cross-products, multiply hypotheses
by products of denominators (nonnegative) where needed,
rearrange monomials with `ac_rfl`, and close with `omega`.
Where a chain passes through an amount, the cancellation step
is a contradiction against a strict multiple, which is why
the `Pos` hypothesis sits on the amount chained through.
-/


namespace CaLaw.Rules

/-- The cross-multiplication order on amounts, as a
    proposition: `a ≤ b` exactly when `amountLe a b` holds. -/
def ale (a b : Amount) : Prop :=
  a.num * (b.den : Int) ≤ b.num * (a.den : Int)

/-- An amount is a genuine quantity: its denominator is
    positive. Every literal in the encodings satisfies this,
    and the operations preserve it. -/
def Pos (a : Amount) : Prop := 0 < a.den

theorem le_iff (a b : Amount) : amountLe a b = true ↔ ale a b := by
  simp [amountLe, ale]

theorem amountEq_iff {a b : Amount} :
    amountEq a b = true ↔ a.num * (b.den : Int) = b.num * (a.den : Int) := by
  simp [amountEq]

theorem natCast_mul' (m n : Nat) :
    ((m * n : Nat) : Int) = (m : Int) * (n : Int) := by simp

/-- Branch characterisations of `amountMax` and `amountMin`,
    so branch proofs rewrite the operation instead of
    splitting the conditional. -/
theorem max_eq_right_of_le {z a : Amount} (h : amountLe z a = true) :
    amountMax z a = a := by rw [amountMax, if_pos h]

theorem max_eq_left_of_not_le {z a : Amount}
    (h : ¬ amountLe z a = true) :
    amountMax z a = z := by rw [amountMax, if_neg h]

theorem min_eq_left_of_le {z a : Amount} (h : amountLe z a = true) :
    amountMin z a = z := by rw [amountMin, if_pos h]

theorem min_eq_right_of_not_le {z a : Amount}
    (h : ¬ amountLe z a = true) :
    amountMin z a = a := by rw [amountMin, if_neg h]

theorem min_eq_left_of_le' {a z : Amount} (h : amountLe a z = true) :
    amountMin a z = a := by rw [amountMin, if_pos h]

theorem min_eq_right_of_not_le' {a z : Amount}
    (h : ¬ amountLe a z = true) :
    amountMin a z = z := by rw [amountMin, if_neg h]

theorem ale_refl (a : Amount) : ale a a := Int.le_refl _

/-- Amount equality (cross-multiplied) gives the order in
    both directions. -/
theorem ale_of_amountEq {a b : Amount} (h : amountEq a b = true) :
    ale a b ∧ ale b a := by
  have h' : a.num * (b.den : Int) = b.num * (a.den : Int) :=
    amountEq_iff.mp h
  exact ⟨Int.le_of_eq h', Int.le_of_eq h'.symm⟩

/-- Positivity of denominators is preserved by the
    operations. -/
theorem pos_add {a b : Amount} (ha : Pos a) (hb : Pos b) :
    Pos (amountAdd a b) := Nat.mul_pos ha hb

theorem pos_sub {a b : Amount} (ha : Pos a) (hb : Pos b) :
    Pos (amountSub a b) := Nat.mul_pos ha hb

theorem pos_mul {a b : Amount} (ha : Pos a) (hb : Pos b) :
    Pos (amountMul a b) := Nat.mul_pos ha hb

theorem pos_min {a b : Amount} (ha : Pos a) (hb : Pos b) :
    Pos (amountMin a b) := by
  unfold amountMin
  split
  · exact ha
  · exact hb

theorem pos_max {a b : Amount} (ha : Pos a) (hb : Pos b) :
    Pos (amountMax a b) := by
  unfold amountMax
  split
  · exact hb
  · exact ha

theorem pos_excess {a b : Amount} (ha : Pos a) (hb : Pos b) :
    Pos (amountExcess a b) :=
  pos_max (show Pos (Amount.ofInt 0) from Nat.one_pos) (pos_sub ha hb)

/-- Nonnegativity in the order is nonnegativity of the
    numerator. -/
theorem ale_zero_iff {a : Amount} :
    ale (Amount.ofInt 0) a ↔ 0 ≤ a.num := by
  constructor
  · intro h
    have h' : (0 : Int) * (a.den : Int) ≤ a.num * (1 : Int) := h
    simpa using h'
  · intro h
    show (0 : Int) * (a.den : Int) ≤ a.num * (1 : Int)
    simpa using h

/-- From `¬ ale a b`, the strict cross-product inequality. -/
theorem lt_of_not_ale {a b : Amount} (h : ¬ ale a b) :
    b.num * (a.den : Int) < a.num * (b.den : Int) := by
  have h' : ¬ (a.num * (b.den : Int) ≤ b.num * (a.den : Int)) := h
  omega

/-- Subtraction is monotone in its left argument. No
    positivity is needed: the fixed denominator only ever
    appears squared in the multiplier. -/
theorem sub_mono_left {a b c : Amount} (h : ale a b) :
    ale (amountSub a c) (amountSub b c) := by
  have h' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h
  show (amountSub a c).num * ((amountSub b c).den : Int)
      ≤ (amountSub b c).num * ((amountSub a c).den : Int)
  simp only [amountSub, natCast_mul', Int.sub_mul]
  have hmul := Int.mul_le_mul_of_nonneg_right h'
    (show (0 : Int) ≤ (c.den : Int) * (c.den : Int) from
      Int.mul_nonneg (Int.natCast_nonneg _) (Int.natCast_nonneg _))
  have e1 : a.num * (c.den : Int) * (b.den * (c.den : Int))
      = a.num * (b.den : Int) * ((c.den : Int) * (c.den : Int)) := by ac_rfl
  have e2 : b.num * (c.den : Int) * (a.den * (c.den : Int))
      = b.num * (a.den : Int) * ((c.den : Int) * (c.den : Int)) := by ac_rfl
  have e3 : c.num * (a.den : Int) * (b.den * (c.den : Int))
      = c.num * (b.den : Int) * (a.den * (c.den : Int)) := by ac_rfl
  omega

/-- Subtraction is antitone in its right argument. -/
theorem sub_anti_right {a b c : Amount} (h : ale a b) :
    ale (amountSub c b) (amountSub c a) := by
  have h' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h
  show (amountSub c b).num * ((amountSub c a).den : Int)
      ≤ (amountSub c a).num * ((amountSub c b).den : Int)
  simp only [amountSub, natCast_mul', Int.sub_mul]
  have hmul := Int.mul_le_mul_of_nonneg_right h'
    (show (0 : Int) ≤ (c.den : Int) * (c.den : Int) from
      Int.mul_nonneg (Int.natCast_nonneg _) (Int.natCast_nonneg _))
  have e1 : c.num * (b.den : Int) * ((c.den : Int) * (a.den : Int))
      = c.num * (a.den : Int) * ((c.den : Int) * (b.den : Int)) := by ac_rfl
  have e2 : b.num * (c.den : Int) * ((c.den : Int) * (a.den : Int))
      = b.num * (a.den : Int) * ((c.den : Int) * (c.den : Int)) := by ac_rfl
  have e3 : a.num * (c.den : Int) * ((c.den : Int) * (b.den : Int))
      = a.num * (b.den : Int) * ((c.den : Int) * (c.den : Int)) := by ac_rfl
  omega

/-- Maximum is monotone in its right argument. The amount
    chained through needs a positive denominator: with a zero
    denominator the cross-multiplied order is not transitive
    through it, and the statement is false. -/
theorem max_mono_right {z a b : Amount} (hb : Pos b) (h : ale a b) :
    ale (amountMax z a) (amountMax z b) := by
  have h' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h
  by_cases h1 : amountLe z a = true
  · by_cases h2 : amountLe z b = true
    · rw [max_eq_right_of_le h1, max_eq_right_of_le h2]
      exact h
    · rw [max_eq_right_of_le h1, max_eq_left_of_not_le h2]
      rw [le_iff] at h2
      have hz := lt_of_not_ale h2
      show a.num * (z.den : Int) ≤ z.num * (a.den : Int)
      have m1 := Int.mul_le_mul_of_nonneg_right h'
        (show (0 : Int) ≤ (z.den : Int) from Int.natCast_nonneg _)
      have m2 := Int.mul_le_mul_of_nonneg_right (Int.le_of_lt hz)
        (show (0 : Int) ≤ (a.den : Int) from Int.natCast_nonneg _)
      have e1 : a.num * (z.den : Int) * (b.den : Int)
          = a.num * (b.den : Int) * (z.den : Int) := by ac_rfl
      have e2 : b.num * (z.den : Int) * (a.den : Int)
          = b.num * (a.den : Int) * (z.den : Int) := by ac_rfl
      have e3 : z.num * (b.den : Int) * (a.den : Int)
          = z.num * (a.den : Int) * (b.den : Int) := by ac_rfl
      by_cases hc : a.num * (z.den : Int) ≤ z.num * (a.den : Int)
      · exact hc
      · have hcon' : z.num * (a.den : Int) < a.num * (z.den : Int) := by
          omega
        have m3 := Int.mul_lt_mul_of_pos_right hcon'
          (show (0 : Int) < (b.den : Int) from
            Int.natCast_pos.mpr (show 0 < b.den from hb))
        omega
  · by_cases h2 : amountLe z b = true
    · rw [max_eq_left_of_not_le h1, max_eq_right_of_le h2]
      rw [le_iff] at h2
      exact h2
    · rw [max_eq_left_of_not_le h1, max_eq_left_of_not_le h2]
      exact ale_refl z

/-- Minimum is monotone in its right argument; the amount
    chained through is the left argument of the comparison,
    whose denominator must be positive. -/
theorem min_mono_right {z a b : Amount} (ha : Pos a) (h : ale a b) :
    ale (amountMin z a) (amountMin z b) := by
  have h' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h
  by_cases h1 : amountLe z a = true
  · by_cases h2 : amountLe z b = true
    · rw [min_eq_left_of_le h1, min_eq_left_of_le h2]
      exact ale_refl z
    · rw [min_eq_left_of_le h1, min_eq_right_of_not_le h2]
      rw [le_iff] at h1
      have h1' : z.num * (a.den : Int) ≤ a.num * (z.den : Int) := h1
      show z.num * (b.den : Int) ≤ b.num * (z.den : Int)
      have m1 := Int.mul_le_mul_of_nonneg_right h1'
        (show (0 : Int) ≤ (b.den : Int) from Int.natCast_nonneg _)
      have m2 := Int.mul_le_mul_of_nonneg_right h'
        (show (0 : Int) ≤ (z.den : Int) from Int.natCast_nonneg _)
      have e1 : z.num * (b.den : Int) * (a.den : Int)
          = z.num * (a.den : Int) * (b.den : Int) := by ac_rfl
      have e2 : a.num * (b.den : Int) * (z.den : Int)
          = a.num * (z.den : Int) * (b.den : Int) := by ac_rfl
      have e3 : b.num * (z.den : Int) * (a.den : Int)
          = b.num * (a.den : Int) * (z.den : Int) := by ac_rfl
      by_cases hc : z.num * (b.den : Int) ≤ b.num * (z.den : Int)
      · exact hc
      · have hcon' : b.num * (z.den : Int) < z.num * (b.den : Int) := by
          omega
        have m3 := Int.mul_lt_mul_of_pos_right hcon'
          (show (0 : Int) < (a.den : Int) from
            Int.natCast_pos.mpr (show 0 < a.den from ha))
        omega
  · by_cases h2 : amountLe z b = true
    · rw [min_eq_right_of_not_le h1, min_eq_left_of_le h2]
      have h1' : ¬ ale z a := fun hh => h1 ((le_iff z a).mpr hh)
      have hz := lt_of_not_ale h1'
      exact Int.le_of_lt hz
    · rw [min_eq_right_of_not_le h1, min_eq_right_of_not_le h2]
      exact h

/-- Minimum is monotone in its left argument. -/
theorem min_mono_left {z a b : Amount} (ha : Pos a) (h : ale a b) :
    ale (amountMin a z) (amountMin b z) := by
  have h' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h
  by_cases h1 : amountLe a z = true
  · by_cases h2 : amountLe b z = true
    · rw [min_eq_left_of_le' h1, min_eq_left_of_le' h2]
      exact h
    · rw [min_eq_left_of_le' h1, min_eq_right_of_not_le' h2]
      rw [le_iff] at h1
      exact h1
  · by_cases h2 : amountLe b z = true
    · rw [min_eq_right_of_not_le' h1, min_eq_left_of_le' h2]
      have h1' : ¬ ale a z := fun hh => h1 ((le_iff a z).mpr hh)
      have hz := lt_of_not_ale h1'
      show z.num * (b.den : Int) ≤ b.num * (z.den : Int)
      have m1 := Int.mul_le_mul_of_nonneg_right (Int.le_of_lt hz)
        (show (0 : Int) ≤ (b.den : Int) from Int.natCast_nonneg _)
      have m2 := Int.mul_le_mul_of_nonneg_right h'
        (show (0 : Int) ≤ (z.den : Int) from Int.natCast_nonneg _)
      have e1 : z.num * (b.den : Int) * (a.den : Int)
          = z.num * (a.den : Int) * (b.den : Int) := by ac_rfl
      have e2 : a.num * (b.den : Int) * (z.den : Int)
          = a.num * (z.den : Int) * (b.den : Int) := by ac_rfl
      have e3 : b.num * (z.den : Int) * (a.den : Int)
          = b.num * (a.den : Int) * (z.den : Int) := by ac_rfl
      by_cases hc : z.num * (b.den : Int) ≤ b.num * (z.den : Int)
      · exact hc
      · have hcon' : b.num * (z.den : Int) < z.num * (b.den : Int) := by
          omega
        have m3 := Int.mul_lt_mul_of_pos_right hcon'
          (show (0 : Int) < (a.den : Int) from
            Int.natCast_pos.mpr (show 0 < a.den from ha))
        omega
    · rw [min_eq_right_of_not_le' h1, min_eq_right_of_not_le' h2]
      exact ale_refl z

/-- The minimum is at most its left argument. -/
theorem min_le_left {a b : Amount} : ale (amountMin a b) a := by
  by_cases h1 : amountLe a b = true
  · rw [min_eq_left_of_le' h1]
    exact ale_refl a
  · rw [min_eq_right_of_not_le' h1]
    have h1' : ¬ ale a b := fun hh => h1 ((le_iff a b).mpr hh)
    have hz := lt_of_not_ale h1'
    exact Int.le_of_lt hz

/-- The minimum is at most its right argument. -/
theorem min_le_right {a b : Amount} : ale (amountMin a b) b := by
  by_cases h1 : amountLe a b = true
  · rw [min_eq_left_of_le' h1]
    exact (le_iff a b).mp h1
  · rw [min_eq_right_of_not_le' h1]
    exact ale_refl b

/-- Multiplication by a nonnegative amount is monotone. -/
theorem mul_mono_right {r a b : Amount} (hr : ale (Amount.ofInt 0) r)
    (h : ale a b) :
    ale (amountMul r a) (amountMul r b) := by
  have hr' : 0 ≤ r.num := ale_zero_iff.mp hr
  have h' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h
  show (amountMul r a).num * ((amountMul r b).den : Int)
      ≤ (amountMul r b).num * ((amountMul r a).den : Int)
  simp only [amountMul, natCast_mul']
  have hmul := Int.mul_le_mul_of_nonneg_right h'
    (show (0 : Int) ≤ r.num * (r.den : Int) from
      Int.mul_nonneg hr' (Int.natCast_nonneg _))
  have e1 : r.num * a.num * (r.den * (b.den : Int))
      = a.num * (b.den : Int) * (r.num * (r.den : Int)) := by ac_rfl
  have e2 : r.num * b.num * (r.den * (a.den : Int))
      = b.num * (a.den : Int) * (r.num * (r.den : Int)) := by ac_rfl
  omega

/-- A product of nonnegative amounts is nonnegative. -/
theorem mul_nonneg {r a : Amount} (hr : ale (Amount.ofInt 0) r)
    (ha : ale (Amount.ofInt 0) a) :
    ale (Amount.ofInt 0) (amountMul r a) := by
  have hr' : 0 ≤ r.num := ale_zero_iff.mp hr
  have ha' : 0 ≤ a.num := ale_zero_iff.mp ha
  show (0 : Int) * ((amountMul r a).den : Int)
      ≤ (amountMul r a).num * (1 : Int)
  simp only [amountMul, natCast_mul']
  have h := Int.mul_nonneg hr' ha'
  omega

/-- The minimum of two nonnegative amounts is
    nonnegative. -/
theorem min_nonneg {a b : Amount} (ha : ale (Amount.ofInt 0) a)
    (hb : ale (Amount.ofInt 0) b) :
    ale (Amount.ofInt 0) (amountMin a b) := by
  by_cases h1 : amountLe a b = true
  · rw [min_eq_left_of_le' h1]
    exact ha
  · rw [min_eq_right_of_not_le' h1]
    exact hb

/-- Excess is never negative: the floor property of the
    statute's "amount, if any" shape. -/
theorem excess_nonneg {a b : Amount} :
    ale (Amount.ofInt 0) (amountExcess a b) := by
  by_cases h1 : amountLe (Amount.ofInt 0) (amountSub a b) = true
  · rw [amountExcess, max_eq_right_of_le h1]
    exact (le_iff _ _).mp h1
  · rw [amountExcess, max_eq_left_of_not_le h1]
    exact ale_refl _

/-- Excess is monotone in its left argument. -/
theorem excess_mono_left {a1 a2 b : Amount} (ha2 : Pos a2) (hb : Pos b)
    (h : ale a1 a2) :
    ale (amountExcess a1 b) (amountExcess a2 b) :=
  max_mono_right (pos_sub ha2 hb) (sub_mono_left h)

/-- Excess is antitone in its right argument. -/
theorem excess_anti_right {a b1 b2 : Amount} (ha : Pos a) (hb1 : Pos b1)
    (h : ale b1 b2) :
    ale (amountExcess a b2) (amountExcess a b1) :=
  max_mono_right (pos_sub ha hb1) (sub_anti_right h)

/-- Excess of a smaller by a larger is zero-valued. -/
theorem excess_eq_zero {a b : Amount} (h : ale a b) :
    amountEq (amountExcess a b) (Amount.ofInt 0) = true := by
  have h' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h
  by_cases h1 : amountLe (Amount.ofInt 0) (amountSub a b) = true
  · rw [amountExcess, max_eq_right_of_le h1]
    rw [le_iff] at h1
    have hs : (0 : Int) * ((amountSub a b).den : Int)
        ≤ (amountSub a b).num * (1 : Int) := h1
    simp only [amountSub, natCast_mul', Int.sub_mul] at hs
    rw [amountEq_iff]
    show (amountSub a b).num * (1 : Int)
        = (0 : Int) * ((amountSub a b).den : Int)
    simp only [amountSub, natCast_mul', Int.sub_mul]
    omega
  · rw [amountExcess, max_eq_left_of_not_le h1]
    decide

/-- Excess is at most its left argument, when both arguments
    are nonnegative. -/
theorem excess_le_left {a b : Amount}
    (h0a : ale (Amount.ofInt 0) a) (h0b : ale (Amount.ofInt 0) b) :
    ale (amountExcess a b) a := by
  have hb' : 0 ≤ b.num := ale_zero_iff.mp h0b
  by_cases h1 : amountLe (Amount.ofInt 0) (amountSub a b) = true
  · rw [amountExcess, max_eq_right_of_le h1]
    show (amountSub a b).num * (a.den : Int)
        ≤ a.num * ((amountSub a b).den : Int)
    simp only [amountSub, natCast_mul', Int.sub_mul]
    have m := Int.mul_nonneg
      (Int.mul_nonneg hb' (Int.natCast_nonneg a.den))
      (Int.natCast_nonneg a.den)
    have e1 : a.num * (b.den : Int) * (a.den : Int)
        = a.num * ((a.den : Int) * (b.den : Int)) := by ac_rfl
    omega
  · rw [amountExcess, max_eq_left_of_not_le h1]
    exact h0a

/-- A sum is monotone in its left argument. -/
theorem add_mono_left {a b c : Amount} (h : ale a b) :
    ale (amountAdd a c) (amountAdd b c) := by
  have h' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h
  show (amountAdd a c).num * ((amountAdd b c).den : Int)
      ≤ (amountAdd b c).num * ((amountAdd a c).den : Int)
  simp only [amountAdd, natCast_mul', Int.add_mul]
  have hmul := Int.mul_le_mul_of_nonneg_right h'
    (show (0 : Int) ≤ (c.den : Int) * (c.den : Int) from
      Int.mul_nonneg (Int.natCast_nonneg _) (Int.natCast_nonneg _))
  have e1 : a.num * (c.den : Int) * (b.den * (c.den : Int))
      = a.num * (b.den : Int) * ((c.den : Int) * (c.den : Int)) := by ac_rfl
  have e2 : b.num * (c.den : Int) * (a.den * (c.den : Int))
      = b.num * (a.den : Int) * ((c.den : Int) * (c.den : Int)) := by ac_rfl
  have e3 : c.num * (a.den : Int) * (b.den * (c.den : Int))
      = c.num * (b.den : Int) * (a.den * (c.den : Int)) := by ac_rfl
  omega

/-- Transitivity of the order through a whole-number amount.
    Through a literal the multiplied-through chain needs no
    cancellation, so no positivity is required. Most chains
    in the regime proofs pass through statutory literals
    (caps and thresholds), which is why this form suffices. -/
theorem ale_trans_lit {a b : Amount} (n : Int)
    (h1 : ale a (Amount.ofInt n)) (h2 : ale (Amount.ofInt n) b) :
    ale a b := by
  have h1' : a.num * (1 : Int) ≤ n * (a.den : Int) := h1
  have h2' : n * (b.den : Int) ≤ b.num * (1 : Int) := h2
  show a.num * (b.den : Int) ≤ b.num * (a.den : Int)
  have m1 := Int.mul_le_mul_of_nonneg_right h1'
    (show (0 : Int) ≤ (b.den : Int) from Int.natCast_nonneg _)
  have m2 := Int.mul_le_mul_of_nonneg_right h2'
    (show (0 : Int) ≤ (a.den : Int) from Int.natCast_nonneg _)
  simp only [Int.mul_one] at m1 m2
  have e2 : n * (b.den : Int) * (a.den : Int)
      = n * (a.den : Int) * (b.den : Int) := by ac_rfl
  omega

/-- Transitivity of the order through an amount with a
    positive denominator. The cancellation step is a
    contradiction against a strict multiple, as in
    `max_mono_right`. -/
theorem ale_trans {a b c : Amount} (hb : Pos b)
    (h1 : ale a b) (h2 : ale b c) : ale a c := by
  have h1' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h1
  have h2' : b.num * (c.den : Int) ≤ c.num * (b.den : Int) := h2
  show a.num * (c.den : Int) ≤ c.num * (a.den : Int)
  have m1 := Int.mul_le_mul_of_nonneg_right h1'
    (show (0 : Int) ≤ (c.den : Int) from Int.natCast_nonneg _)
  have m2 := Int.mul_le_mul_of_nonneg_right h2'
    (show (0 : Int) ≤ (a.den : Int) from Int.natCast_nonneg _)
  have e1 : a.num * (c.den : Int) * (b.den : Int)
      = a.num * (b.den : Int) * (c.den : Int) := by ac_rfl
  have e2 : b.num * (a.den : Int) * (c.den : Int)
      = b.num * (c.den : Int) * (a.den : Int) := by ac_rfl
  have e3 : c.num * (a.den : Int) * (b.den : Int)
      = c.num * (b.den : Int) * (a.den : Int) := by ac_rfl
  by_cases hc : a.num * (c.den : Int) ≤ c.num * (a.den : Int)
  · exact hc
  · have hcon' : c.num * (a.den : Int) < a.num * (c.den : Int) := by
      omega
    have m3 := Int.mul_lt_mul_of_pos_right hcon'
      (show (0 : Int) < (b.den : Int) from
        Int.natCast_pos.mpr (show 0 < b.den from hb))
    omega

/-- If `b` exceeds `a` strictly (in the order's negation),
    the excess of `a` over `b` is positive: not at most
    zero. -/
theorem excess_pos_of {a b : Amount} (h2 : ¬ ale a b) :
    ¬ ale (amountExcess a b) (Amount.ofInt 0) := by
  have hlt := lt_of_not_ale h2
  by_cases h1 : amountLe (Amount.ofInt 0) (amountSub a b) = true
  · rw [amountExcess, max_eq_right_of_le h1]
    intro hle
    have hle' : (amountSub a b).num * (1 : Int)
        ≤ (0 : Int) * ((amountSub a b).den : Int) := hle
    simp only [amountSub, natCast_mul', Int.sub_mul] at hlt hle'
    omega
  · rw [amountExcess, max_eq_left_of_not_le h1]
    have h1' : ¬ ale (Amount.ofInt 0) (amountSub a b) :=
      fun hh => h1 ((le_iff _ _).mpr hh)
    have hlt2 := lt_of_not_ale h1'
    have hfalse : False := by
      simp only [amountSub, natCast_mul', Int.sub_mul,
        Amount.ofInt] at hlt2
      omega
    exact hfalse.elim

/-- Excess over a literal threshold is bounded below by a
    literal, from a bound on the input: if `a ≥ t + k` then
    the amount by which `a` exceeds `t` is at least `k`.
    This is the arithmetic heart of abutment: a phase-out
    that starts at `t` with cap `C` and rate `r` has fully
    consumed the cap at `t + C/r`. -/
theorem excess_ge_lit {a : Amount} (ha : Pos a) {t k : Int}
    (h : ale (Amount.ofInt (t + k)) a) :
    ale (Amount.ofInt k) (amountExcess a (Amount.ofInt t)) := by
  have h' : (t + k) * (a.den : Int) ≤ a.num * (1 : Int) := h
  have hden : (1 : Int) ≤ (a.den : Int) :=
    Int.natCast_pos.mpr (show 0 < a.den from ha)
  have e0 : (t + k) * (a.den : Int)
      = t * (a.den : Int) + k * (a.den : Int) := Int.add_mul _ _ _
  by_cases h1 : amountLe (Amount.ofInt 0)
      (amountSub a (Amount.ofInt t)) = true
  · rw [amountExcess, max_eq_right_of_le h1]
    show k * ((amountSub a (Amount.ofInt t)).den : Int)
        ≤ (amountSub a (Amount.ofInt t)).num * (1 : Int)
    have hcast : ((1 : Nat) : Int) = 1 := rfl
    simp only [amountSub, natCast_mul', Int.sub_mul, Amount.ofInt,
      hcast, Int.mul_one, Int.one_mul]
    omega
  · rw [amountExcess, max_eq_left_of_not_le h1]
    have h1' : ¬ ale (Amount.ofInt 0) (amountSub a (Amount.ofInt t)) :=
      fun hh => h1 ((le_iff _ _).mpr hh)
    have hlt2 := lt_of_not_ale h1'
    simp only [amountSub, natCast_mul', Int.sub_mul,
      Amount.ofInt] at hlt2
    show k * (1 : Int) ≤ (0 : Int) * (1 : Int)
    by_cases hk : k ≤ 0
    · omega
    · have hknn : (0 : Int) ≤ k * (a.den : Int) :=
        Int.mul_nonneg (by omega) (Int.natCast_nonneg _)
      omega

/-- Subtracting a nonpositive amount does not decrease:
    `a ≤ a - b` when `b ≤ 0`. -/
theorem sub_ge_left_of_nonpos {a b : Amount}
    (hb : ale b (Amount.ofInt 0)) : ale a (amountSub a b) := by
  have hb' : b.num * (1 : Int) ≤ (0 : Int) * (b.den : Int) := hb
  show a.num * ((amountSub a b).den : Int)
      ≤ (amountSub a b).num * (a.den : Int)
  simp only [amountSub, natCast_mul', Int.sub_mul]
  have m : b.num * ((a.den : Int) * (a.den : Int)) ≤ 0 :=
    Int.mul_nonpos_of_nonpos_of_nonneg (by omega)
      (Int.mul_nonneg (Int.natCast_nonneg _) (Int.natCast_nonneg _))
  have e1 : a.num * (b.den : Int) * (a.den : Int)
      = a.num * ((a.den : Int) * (b.den : Int)) := by ac_rfl
  have e2 : b.num * (a.den : Int) * (a.den : Int)
      = b.num * ((a.den : Int) * (a.den : Int)) := by ac_rfl
  omega

/-- A subtraction is at most the excess over the same
    subtrahend, when the subtraction is nonnegative. -/
theorem sub_le_excess {a b : Amount}
    (h : ale (Amount.ofInt 0) (amountSub a b)) :
    ale (amountSub a b) (amountExcess a b) := by
  by_cases h1 : amountLe (Amount.ofInt 0) (amountSub a b) = true
  · rw [amountExcess, max_eq_right_of_le h1]
    exact ale_refl _
  · rw [amountExcess, max_eq_left_of_not_le h1]
    have h1' : ¬ ale (Amount.ofInt 0) (amountSub a b) :=
      fun hh => h1 ((le_iff _ _).mpr hh)
    have hlt := lt_of_not_ale h1'
    show (amountSub a b).num * (1 : Int)
        ≤ (0 : Int) * ((amountSub a b).den : Int)
    simp only [Amount.ofInt] at hlt
    omega

/-- A sum is monotone in its right argument. -/
theorem add_mono_right {a b c : Amount} (h : ale a b) :
    ale (amountAdd c a) (amountAdd c b) := by
  have h' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h
  show (amountAdd c a).num * ((amountAdd c b).den : Int)
      ≤ (amountAdd c b).num * ((amountAdd c a).den : Int)
  simp only [amountAdd, natCast_mul', Int.add_mul]
  have hmul := Int.mul_le_mul_of_nonneg_right h'
    (show (0 : Int) ≤ (c.den : Int) * (c.den : Int) from
      Int.mul_nonneg (Int.natCast_nonneg _) (Int.natCast_nonneg _))
  have e1 : c.num * (a.den : Int) * ((c.den : Int) * (b.den : Int))
      = c.num * (b.den : Int) * ((c.den : Int) * (a.den : Int)) := by ac_rfl
  have e2 : a.num * (c.den : Int) * ((c.den : Int) * (b.den : Int))
      = a.num * (b.den : Int) * ((c.den : Int) * (c.den : Int)) := by ac_rfl
  have e3 : b.num * (c.den : Int) * ((c.den : Int) * (a.den : Int))
      = b.num * (a.den : Int) * ((c.den : Int) * (c.den : Int)) := by ac_rfl
  omega

/-- A subtraction is nonnegative exactly when the subtrahend
    is at most the minuend (one direction). -/
theorem sub_nonneg_of_le {a b : Amount} (h : ale b a) :
    ale (Amount.ofInt 0) (amountSub a b) := by
  have h' : b.num * (a.den : Int) ≤ a.num * (b.den : Int) := h
  show (0 : Int) * ((amountSub a b).den : Int)
      ≤ (amountSub a b).num * (1 : Int)
  simp only [amountSub, natCast_mul', Int.sub_mul]
  omega

/-- Excess is at most the plain subtraction, when the
    subtraction is nonnegative (there the floor does not
    bind). -/
theorem excess_le_sub_of_nonneg {a b : Amount}
    (h : ale (Amount.ofInt 0) (amountSub a b)) :
    ale (amountExcess a b) (amountSub a b) := by
  by_cases h1 : amountLe (Amount.ofInt 0) (amountSub a b) = true
  · rw [amountExcess, max_eq_right_of_le h1]
    exact ale_refl _
  · rw [amountExcess, max_eq_left_of_not_le h1]
    exact h

/-- Adding zero changes nothing, as amount equality. -/
theorem add_zero_amountEq {a : Amount} :
    amountEq (amountAdd a (Amount.ofInt 0)) a = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountAdd, natCast_mul', Amount.ofInt, hcast,
    Int.mul_one, Int.one_mul, Int.zero_mul, Int.add_zero]

/-- Excess over a sum with a zero summand is the excess over
    the other summand, in both directions of the order. -/
theorem excess_add_zero {a b : Amount} (ha : Pos a) (hb : Pos b) :
    ale (amountExcess (amountAdd a (Amount.ofInt 0)) b)
        (amountExcess a b) ∧
    ale (amountExcess a b)
        (amountExcess (amountAdd a (Amount.ofInt 0)) b) := by
  have heq := ale_of_amountEq (add_zero_amountEq (a := a))
  exact ⟨excess_mono_left ha hb heq.1,
    excess_mono_left (pos_add ha (show Pos (Amount.ofInt 0) from
      Nat.one_pos)) hb heq.2⟩

/-! ## Exact amount identities and the excess Lipschitz lemmas (Machinery M1)

These identities and Lipschitz bounds hold over arbitrary `Amount`s
with positive denominators (`Pos`), using only core Lean integer
arithmetic (`Int.sub_mul`, `Int.mul_sub`, `Int.add_mul`, `Int.mul_add`,
`ac_rfl`, `omega`). -/

/-- Subtracting zero leaves an amount unchanged, as amount equality. -/
theorem sub_zero_amountEq {a : Amount} :
    amountEq (amountSub a (Amount.ofInt 0)) a = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountSub, natCast_mul', Amount.ofInt, hcast,
    Int.mul_one, Int.zero_mul, Int.sub_zero]

/-- Adding zero on the left leaves an amount unchanged. -/
theorem zero_add_amountEq {a : Amount} :
    amountEq (amountAdd (Amount.ofInt 0) a) a = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountAdd, natCast_mul', Amount.ofInt, hcast,
    Int.mul_one, Int.one_mul, Int.zero_mul, Int.zero_add]

/-- Subtracting a nonpositive amount from zero is nonnegative;
    subtracting a nonnegative amount from zero is nonpositive. -/
theorem zero_sub_le_zero {a : Amount} (ha : ale (Amount.ofInt 0) a) :
    ale (amountSub (Amount.ofInt 0) a) (Amount.ofInt 0) := by
  have ha' : 0 ≤ a.num := ale_zero_iff.mp ha
  show (amountSub (Amount.ofInt 0) a).num * (1 : Int)
      ≤ (0 : Int) * ((amountSub (Amount.ofInt 0) a).den : Int)
  simp only [amountSub, Amount.ofInt, Int.zero_mul]
  omega

/-- Subtracting two equal-valued amounts gives zero. -/
theorem sub_eq_zero_of_le_le {a b : Amount}
    (h1 : ale a b) (h2 : ale b a) :
    amountEq (amountSub a b) (Amount.ofInt 0) = true := by
  have h1' : a.num * (b.den : Int) ≤ b.num * (a.den : Int) := h1
  have h2' : b.num * (a.den : Int) ≤ a.num * (b.den : Int) := h2
  rw [amountEq_iff]
  show (amountSub a b).num * (1 : Int)
      = (0 : Int) * ((amountSub a b).den : Int)
  simp only [amountSub, Int.zero_mul, Int.mul_one]
  omega

/-- Monotonicity of addition in both arguments. -/
theorem add_mono_both {a1 a2 b1 b2 : Amount}
    (ha2 : Pos a2) (hb1 : Pos b1) (h1 : ale a1 a2) (h2 : ale b1 b2) :
    ale (amountAdd a1 b1) (amountAdd a2 b2) :=
  ale_trans (pos_add ha2 hb1) (add_mono_left h1) (add_mono_right h2)

/-- Monotonicity of subtraction in the left argument and antitonicity
    in the right argument. -/
theorem sub_mono_both {a1 a2 b1 b2 : Amount}
    (ha2 : Pos a2) (hb1 : Pos b1) (h1 : ale a1 a2) (h2 : ale b2 b1) :
    ale (amountSub a1 b1) (amountSub a2 b2) :=
  ale_trans (pos_sub ha2 hb1) (sub_mono_left h1) (sub_anti_right h2)

/-- Exact identity: `(a - b1) - (a - b2) = b2 - b1` (degree-four
    polynomial identity closing the both-floors-inactive case of
    `excess_lipschitz_right`). -/
theorem sub_sub_same_left_eq {a b1 b2 : Amount} :
    amountEq (amountSub (amountSub a b1) (amountSub a b2))
             (amountSub b2 b1) = true := by
  rw [amountEq_iff]
  show (amountSub (amountSub a b1) (amountSub a b2)).num
        * ((amountSub b2 b1).den : Int)
      = (amountSub b2 b1).num
        * ((amountSub (amountSub a b1) (amountSub a b2)).den : Int)
  simp only [amountSub, natCast_mul', Int.sub_mul]
  have e1 : a.num * (b1.den : Int) * ((a.den : Int) * (b2.den : Int))
        * ((b2.den : Int) * (b1.den : Int))
      = a.num * (b2.den : Int) * ((a.den : Int) * (b1.den : Int))
        * ((b2.den : Int) * (b1.den : Int)) := by ac_rfl
  have e2 : b2.num * (a.den : Int) * ((a.den : Int) * (b1.den : Int))
        * ((b2.den : Int) * (b1.den : Int))
      = b2.num * (b1.den : Int)
        * ((a.den : Int) * (b1.den : Int) * ((a.den : Int) * (b2.den : Int))) := by ac_rfl
  have e3 : b1.num * (a.den : Int) * ((a.den : Int) * (b2.den : Int))
        * ((b2.den : Int) * (b1.den : Int))
      = b1.num * (b2.den : Int)
        * ((a.den : Int) * (b1.den : Int) * ((a.den : Int) * (b2.den : Int))) := by ac_rfl
  omega

/-- Exact identity: `(a2 - b) - (a1 - b) = a2 - a1` (degree-four
    polynomial identity closing the both-floors-inactive case of
    `excess_lipschitz_left`). -/
theorem sub_sub_same_right_eq {a1 a2 b : Amount} :
    amountEq (amountSub (amountSub a2 b) (amountSub a1 b))
             (amountSub a2 a1) = true := by
  rw [amountEq_iff]
  show (amountSub (amountSub a2 b) (amountSub a1 b)).num
        * ((amountSub a2 a1).den : Int)
      = (amountSub a2 a1).num
        * ((amountSub (amountSub a2 b) (amountSub a1 b)).den : Int)
  simp only [amountSub, natCast_mul', Int.sub_mul]
  have e1 : b.num * (a2.den : Int) * ((a1.den : Int) * (b.den : Int))
        * ((a2.den : Int) * (a1.den : Int))
      = b.num * (a1.den : Int) * ((a2.den : Int) * (b.den : Int))
        * ((a2.den : Int) * (a1.den : Int)) := by ac_rfl
  have e2 : a2.num * (b.den : Int) * ((a1.den : Int) * (b.den : Int))
        * ((a2.den : Int) * (a1.den : Int))
      = a2.num * (a1.den : Int)
        * ((a2.den : Int) * (b.den : Int) * ((a1.den : Int) * (b.den : Int))) := by ac_rfl
  have e3 : a1.num * (b.den : Int) * ((a2.den : Int) * (b.den : Int))
        * ((a2.den : Int) * (a1.den : Int))
      = a1.num * (a2.den : Int)
        * ((a2.den : Int) * (b.den : Int) * ((a1.den : Int) * (b.den : Int))) := by ac_rfl
  omega

/-- Exact identity: `r * a - r * b = r * (a - b)`. -/
theorem mul_sub_distrib_eq {r a b : Amount} :
    amountEq (amountSub (amountMul r a) (amountMul r b))
             (amountMul r (amountSub a b)) = true := by
  rw [amountEq_iff]
  show (amountSub (amountMul r a) (amountMul r b)).num
        * ((amountMul r (amountSub a b)).den : Int)
      = (amountMul r (amountSub a b)).num
        * ((amountSub (amountMul r a) (amountMul r b)).den : Int)
  simp only [amountSub, amountMul, natCast_mul', Int.sub_mul, Int.mul_sub]
  have e1 : r.num * a.num * ((r.den : Int) * (b.den : Int))
        * ((r.den : Int) * ((a.den : Int) * (b.den : Int)))
      = r.num * (a.num * (b.den : Int))
        * ((r.den : Int) * (a.den : Int) * ((r.den : Int) * (b.den : Int))) := by ac_rfl
  have e2 : r.num * b.num * ((r.den : Int) * (a.den : Int))
        * ((r.den : Int) * ((a.den : Int) * (b.den : Int)))
      = r.num * (b.num * (a.den : Int))
        * ((r.den : Int) * (a.den : Int) * ((r.den : Int) * (b.den : Int))) := by ac_rfl
  omega

/-- Exact identity: `r * a + r * b = r * (a + b)`. -/
theorem mul_add_distrib_eq {r a b : Amount} :
    amountEq (amountAdd (amountMul r a) (amountMul r b))
             (amountMul r (amountAdd a b)) = true := by
  rw [amountEq_iff]
  show (amountAdd (amountMul r a) (amountMul r b)).num
        * ((amountMul r (amountAdd a b)).den : Int)
      = (amountMul r (amountAdd a b)).num
        * ((amountAdd (amountMul r a) (amountMul r b)).den : Int)
  simp only [amountAdd, amountMul, natCast_mul', Int.add_mul, Int.mul_add]
  have e1 : r.num * a.num * ((r.den : Int) * (b.den : Int))
        * ((r.den : Int) * ((a.den : Int) * (b.den : Int)))
      = r.num * (a.num * (b.den : Int))
        * ((r.den : Int) * (a.den : Int) * ((r.den : Int) * (b.den : Int))) := by ac_rfl
  have e2 : r.num * b.num * ((r.den : Int) * (a.den : Int))
        * ((r.den : Int) * ((a.den : Int) * (b.den : Int)))
      = r.num * (b.num * (a.den : Int))
        * ((r.den : Int) * (a.den : Int) * ((r.den : Int) * (b.den : Int))) := by ac_rfl
  omega

/-- Exact identity: `(a1 + b1) - (a2 + b2) = (a1 - a2) + (b1 - b2)`. -/
theorem sub_add_distrib_eq {a1 a2 b1 b2 : Amount} :
    amountEq (amountSub (amountAdd a1 b1) (amountAdd a2 b2))
             (amountAdd (amountSub a1 a2) (amountSub b1 b2)) = true := by
  rw [amountEq_iff]
  show (amountSub (amountAdd a1 b1) (amountAdd a2 b2)).num
        * ((amountAdd (amountSub a1 a2) (amountSub b1 b2)).den : Int)
      = (amountAdd (amountSub a1 a2) (amountSub b1 b2)).num
        * ((amountSub (amountAdd a1 b1) (amountAdd a2 b2)).den : Int)
  simp only [amountSub, amountAdd, natCast_mul', Int.sub_mul, Int.add_mul]
  have e1 : a1.num * (b1.den : Int) * ((a2.den : Int) * (b2.den : Int))
        * ((a1.den : Int) * (a2.den : Int) * ((b1.den : Int) * (b2.den : Int)))
      = a1.num * (a2.den : Int) * ((b1.den : Int) * (b2.den : Int))
        * ((a1.den : Int) * (b1.den : Int) * ((a2.den : Int) * (b2.den : Int))) := by ac_rfl
  have e2 : b1.num * (a1.den : Int) * ((a2.den : Int) * (b2.den : Int))
        * ((a1.den : Int) * (a2.den : Int) * ((b1.den : Int) * (b2.den : Int)))
      = b1.num * (b2.den : Int) * ((a1.den : Int) * (a2.den : Int))
        * ((a1.den : Int) * (b1.den : Int) * ((a2.den : Int) * (b2.den : Int))) := by ac_rfl
  have e3 : a2.num * (b2.den : Int) * ((a1.den : Int) * (b1.den : Int))
        * ((a1.den : Int) * (a2.den : Int) * ((b1.den : Int) * (b2.den : Int)))
      = a2.num * (a1.den : Int) * ((b1.den : Int) * (b2.den : Int))
        * ((a1.den : Int) * (b1.den : Int) * ((a2.den : Int) * (b2.den : Int))) := by ac_rfl
  have e4 : b2.num * (a2.den : Int) * ((a1.den : Int) * (b1.den : Int))
        * ((a1.den : Int) * (a2.den : Int) * ((b1.den : Int) * (b2.den : Int)))
      = b2.num * (b1.den : Int) * ((a1.den : Int) * (a2.den : Int))
        * ((a1.den : Int) * (b1.den : Int) * ((a2.den : Int) * (b2.den : Int))) := by ac_rfl
  omega

/-- Exact identity: `(b - a) + (c - b) = c - a` (telescoping sum across
    an abutment point). -/
theorem sub_add_telescope_eq {a b c : Amount} :
    amountEq (amountAdd (amountSub b a) (amountSub c b))
             (amountSub c a) = true := by
  rw [amountEq_iff]
  show (amountAdd (amountSub b a) (amountSub c b)).num
        * ((amountSub c a).den : Int)
      = (amountSub c a).num
        * ((amountAdd (amountSub b a) (amountSub c b)).den : Int)
  simp only [amountAdd, amountSub, natCast_mul', Int.add_mul, Int.sub_mul]
  have e1 : b.num * (a.den : Int) * ((c.den : Int) * (b.den : Int))
        * ((c.den : Int) * (a.den : Int))
      = b.num * (c.den : Int) * ((b.den : Int) * (a.den : Int))
        * ((c.den : Int) * (a.den : Int)) := by ac_rfl
  have e2 : c.num * (b.den : Int) * ((b.den : Int) * (a.den : Int))
        * ((c.den : Int) * (a.den : Int))
      = c.num * (a.den : Int)
        * ((b.den : Int) * (a.den : Int) * ((c.den : Int) * (b.den : Int))) := by ac_rfl
  have e3 : a.num * (b.den : Int) * ((c.den : Int) * (b.den : Int))
        * ((c.den : Int) * (a.den : Int))
      = a.num * (c.den : Int)
        * ((b.den : Int) * (a.den : Int) * ((c.den : Int) * (b.den : Int))) := by ac_rfl
  omega

/-- Exact identity: `(y + c) - (x + c) = y - x`. -/
theorem sub_add_same_right_eq {x y c : Amount} :
    amountEq (amountSub (amountAdd y c) (amountAdd x c))
             (amountSub y x) = true := by
  rw [amountEq_iff]
  show (amountSub (amountAdd y c) (amountAdd x c)).num
        * ((amountSub y x).den : Int)
      = (amountSub y x).num
        * ((amountSub (amountAdd y c) (amountAdd x c)).den : Int)
  simp only [amountSub, amountAdd, natCast_mul', Int.sub_mul, Int.add_mul]
  have e1 : c.num * (y.den : Int) * ((x.den : Int) * (c.den : Int))
        * ((y.den : Int) * (x.den : Int))
      = c.num * (x.den : Int) * ((y.den : Int) * (c.den : Int))
        * ((y.den : Int) * (x.den : Int)) := by ac_rfl
  have e2 : y.num * (c.den : Int) * ((x.den : Int) * (c.den : Int))
        * ((y.den : Int) * (x.den : Int))
      = y.num * (x.den : Int)
        * ((y.den : Int) * (c.den : Int) * ((x.den : Int) * (c.den : Int))) := by ac_rfl
  have e3 : x.num * (c.den : Int) * ((y.den : Int) * (c.den : Int))
        * ((y.den : Int) * (x.den : Int))
      = x.num * (y.den : Int)
        * ((y.den : Int) * (c.den : Int) * ((x.den : Int) * (c.den : Int))) := by ac_rfl
  omega

/-- Exact identity: `(c + y) - (c + x) = y - x`. -/
theorem sub_add_same_left_eq {x y c : Amount} :
    amountEq (amountSub (amountAdd c y) (amountAdd c x))
             (amountSub y x) = true := by
  rw [amountEq_iff]
  show (amountSub (amountAdd c y) (amountAdd c x)).num
        * ((amountSub y x).den : Int)
      = (amountSub y x).num
        * ((amountSub (amountAdd c y) (amountAdd c x)).den : Int)
  simp only [amountSub, amountAdd, natCast_mul', Int.sub_mul, Int.add_mul]
  have e1 : c.num * (y.den : Int) * ((c.den : Int) * (x.den : Int))
        * ((y.den : Int) * (x.den : Int))
      = c.num * (x.den : Int) * ((c.den : Int) * (y.den : Int))
        * ((y.den : Int) * (x.den : Int)) := by ac_rfl
  have e2 : y.num * (c.den : Int) * ((c.den : Int) * (x.den : Int))
        * ((y.den : Int) * (x.den : Int))
      = y.num * (x.den : Int)
        * ((c.den : Int) * (y.den : Int) * ((c.den : Int) * (x.den : Int))) := by ac_rfl
  have e3 : x.num * (c.den : Int) * ((c.den : Int) * (y.den : Int))
        * ((y.den : Int) * (x.den : Int))
      = x.num * (y.den : Int)
        * ((c.den : Int) * (y.den : Int) * ((c.den : Int) * (x.den : Int))) := by ac_rfl
  omega

/-- Excess Lipschitz lemma in the right argument (Machinery M1):
    the drop of `excess(a, ·)` as the subtrahend rises from `b1` to
    `b2` is at most `b2 - b1`. -/
theorem excess_lipschitz_right {a b1 b2 : Amount}
    (ha : Pos a) (hb1 : Pos b1) (h : ale b1 b2) :
    ale (amountSub (amountExcess a b1) (amountExcess a b2))
        (amountSub b2 b1) := by
  by_cases h1 : amountLe (Amount.ofInt 0) (amountSub a b1) = true
  · by_cases h2 : amountLe (Amount.ofInt 0) (amountSub a b2) = true
    · rw [amountExcess, max_eq_right_of_le h1, amountExcess, max_eq_right_of_le h2]
      exact (ale_of_amountEq sub_sub_same_left_eq).1
    · rw [amountExcess, max_eq_right_of_le h1, amountExcess, max_eq_left_of_not_le h2]
      have h2' : ¬ ale (Amount.ofInt 0) (amountSub a b2) :=
        fun hh => h2 ((le_iff _ _).mpr hh)
      have hlt := lt_of_not_ale h2'
      simp only [amountSub, Amount.ofInt, Int.zero_mul] at hlt
      have hab2 : ale a b2 := Int.le_of_lt (by omega)
      exact ale_trans (pos_sub ha hb1)
        (ale_of_amountEq sub_zero_amountEq).1
        (sub_mono_left hab2)
  · by_cases h2 : amountLe (Amount.ofInt 0) (amountSub a b2) = true
    · rw [amountExcess, max_eq_left_of_not_le h1, amountExcess, max_eq_right_of_le h2]
      have h0 : ale (Amount.ofInt 0) (amountSub a b2) := (le_iff _ _).mp h2
      exact ale_trans (show Pos (Amount.ofInt 0) from Nat.one_pos)
        (zero_sub_le_zero h0)
        (sub_nonneg_of_le h)
    · rw [amountExcess, max_eq_left_of_not_le h1, amountExcess, max_eq_left_of_not_le h2]
      exact ale_trans (show Pos (Amount.ofInt 0) from Nat.one_pos)
        (ale_of_amountEq sub_zero_amountEq).1
        (sub_nonneg_of_le h)

/-- Excess Lipschitz lemma in the left argument (Machinery M1 mirror):
    the rise of `excess(·, b)` as the minuend rises from `a1` to `a2`
    is at most `a2 - a1`. -/
theorem excess_lipschitz_left {a1 a2 b : Amount}
    (ha2 : Pos a2) (hb : Pos b) (h : ale a1 a2) :
    ale (amountSub (amountExcess a2 b) (amountExcess a1 b))
        (amountSub a2 a1) := by
  by_cases h2 : amountLe (Amount.ofInt 0) (amountSub a2 b) = true
  · by_cases h1 : amountLe (Amount.ofInt 0) (amountSub a1 b) = true
    · rw [amountExcess, max_eq_right_of_le h2, amountExcess, max_eq_right_of_le h1]
      exact (ale_of_amountEq sub_sub_same_right_eq).1
    · rw [amountExcess, max_eq_right_of_le h2, amountExcess, max_eq_left_of_not_le h1]
      have h1' : ¬ ale (Amount.ofInt 0) (amountSub a1 b) :=
        fun hh => h1 ((le_iff _ _).mpr hh)
      have hlt := lt_of_not_ale h1'
      simp only [amountSub, Amount.ofInt, Int.zero_mul] at hlt
      have ha1b : ale a1 b := Int.le_of_lt (by omega)
      exact ale_trans (pos_sub ha2 hb)
        (ale_of_amountEq sub_zero_amountEq).1
        (sub_anti_right ha1b)
  · by_cases h1 : amountLe (Amount.ofInt 0) (amountSub a1 b) = true
    · rw [amountExcess, max_eq_left_of_not_le h2, amountExcess, max_eq_right_of_le h1]
      have h0 : ale (Amount.ofInt 0) (amountSub a1 b) := (le_iff _ _).mp h1
      exact ale_trans (show Pos (Amount.ofInt 0) from Nat.one_pos)
        (zero_sub_le_zero h0)
        (sub_nonneg_of_le h)
    · rw [amountExcess, max_eq_left_of_not_le h2, amountExcess, max_eq_left_of_not_le h1]
      exact ale_trans (show Pos (Amount.ofInt 0) from Nat.one_pos)
        (ale_of_amountEq sub_zero_amountEq).1
        (sub_nonneg_of_le h)

/-! ## Property kinds

A regime's evaluation functions are stated over one varying
input at a time (the other inputs fixed), which is the shape
the statements below take. A block states its properties
with these definitions and proves them over the full input
range, or records exactly where the proof stops. -/

/-- Floor: a computed amount is never negative, at any
    input. -/
def Floor (f : Amount → Amount) : Prop :=
  ∀ x, ale (Amount.ofInt 0) (f x)

/-- Monotonicity (phase-in shape): the computed amount never
    falls as the input rises. The varying inputs are genuine
    quantities (`Pos`), as everywhere in this layer. -/
def Monotone (f : Amount → Amount) : Prop :=
  ∀ x y, Pos x → Pos y → ale x y → ale (f x) (f y)

/-- Monotonicity (phase-out shape): the computed amount
    never rises as the input rises. -/
def Antitone (f : Amount → Amount) : Prop :=
  ∀ x y, Pos x → Pos y → ale x y → ale (f y) (f x)

/-- Abutment: two phase-outs meet at `point` without
    stacking. At and past the point the first component is
    zero; at and before the point the second component is
    still at its full (un-phased-out) value `gFull`. Between
    the two statements, at no input are both components
    being clawed back at once. -/
def Abuts (f g gFull : Amount → Amount) (point : Amount) : Prop :=
  (∀ x, Pos x → ale point x → amountEq (f x) (Amount.ofInt 0) = true) ∧
  (∀ x, Pos x → ale x point →
    ale (g x) (gFull x) ∧ ale (gFull x) (g x))

/-- Exclusivity: two components never both pay on the same
    input; at every input at least one of them is
    zero-valued. A regime states this only where the statute
    claims it. -/
def Exclusive (f g : Amount → Amount) : Prop :=
  ∀ x, ale (f x) (Amount.ofInt 0) ∨ ale (g x) (Amount.ofInt 0)

/-- Band existence: throughout `[lo, hi)` the first
    component is zero and the second is positive, so the
    second component alone pays in the band. -/
def Band (f g : Amount → Amount) (lo hi : Amount) : Prop :=
  ∀ x, Pos x → ale lo x → ¬ ale hi x →
    amountEq (f x) (Amount.ofInt 0) = true ∧
    ¬ ale (g x) (Amount.ofInt 0)

/-- Clawback bound: as the input rises from `x` to `y`, the
    computed amount falls by at most the fraction `r` of the
    rise. Stated as the maximal combined clawback rate of a
    regime, with `f` the combined amount. -/
def ClawbackBound (f : Amount → Amount) (r : Amount) : Prop :=
  ∀ x y, Pos x → Pos y → ale x y →
    ale (amountSub (f x) (f y)) (amountMul r (amountSub y x))

/-- The variables an expression mentions, in traversal
    order. -/
def varsOf : Expr → List String
  | .lit _ => []
  | .var n => [n]
  | .add a b => varsOf a ++ varsOf b
  | .sub a b => varsOf a ++ varsOf b
  | .mul a b => varsOf a ++ varsOf b
  | .rate _ e => varsOf e
  | .lesser a b => varsOf a ++ varsOf b
  | .greater a b => varsOf a ++ varsOf b
  | .excess a b => varsOf a ++ varsOf b

/-- An expression uses only the named variables: the shape
    of a no-netting statement, where one regime's formulas
    must not mention another regime's computed amount. -/
def UsesOnly (e : Expr) (vs : List String) : Prop :=
  (varsOf e).all (fun v => vs.contains v) = true

/-! ## Clawback-bound combinators (Machinery M1)

Built directly on `excess_lipschitz_right` and `excess_lipschitz_left`,
so any regime with phase-outs or abutting phase-outs can prove
`ClawbackBound` over its full input range in a few lines. -/

/-- A single phase-out component `excess(C, r * excess(x, T))` has
    clawback rate at most `r` over every pair `x ≤ y`. -/
theorem clawback_phaseout {C r T : Amount}
    (hC : Pos C) (hr : ale (Amount.ofInt 0) r) (hrP : Pos r) (hT : Pos T) :
    ClawbackBound
      (fun x => amountExcess C (amountMul r (amountExcess x T))) r := by
  intro x y hx hy hxy
  dsimp only
  have h1 : ale (amountSub (amountExcess C (amountMul r (amountExcess x T)))
                           (amountExcess C (amountMul r (amountExcess y T))))
                (amountSub (amountMul r (amountExcess y T))
                           (amountMul r (amountExcess x T))) :=
    excess_lipschitz_right hC
      (pos_mul hrP (pos_excess hx hT))
      (mul_mono_right hr (excess_mono_left hy hT hxy))
  have h2 : ale (amountSub (amountMul r (amountExcess y T))
                           (amountMul r (amountExcess x T)))
                (amountMul r (amountSub (amountExcess y T) (amountExcess x T))) :=
    (ale_of_amountEq mul_sub_distrib_eq).1
  have h3 : ale (amountMul r (amountSub (amountExcess y T) (amountExcess x T)))
                (amountMul r (amountSub y x)) :=
    mul_mono_right hr (excess_lipschitz_left hy hT hxy)
  exact ale_trans
    (pos_mul hrP (pos_sub (pos_excess hy hT) (pos_excess hx hT)))
    (ale_trans
      (pos_sub (pos_mul hrP (pos_excess hy hT)) (pos_mul hrP (pos_excess hx hT)))
      h1 h2)
    h3

/-- A phase-out over a sum `x + c` has clawback rate at most `r` in `x`. -/
theorem clawback_phaseout_add_right {C r T c : Amount}
    (hC : Pos C) (hr : ale (Amount.ofInt 0) r) (hrP : Pos r)
    (hT : Pos T) (hc : Pos c) :
    ClawbackBound
      (fun x => amountExcess C (amountMul r (amountExcess (amountAdd x c) T))) r := by
  intro x y hx hy hxy
  dsimp only
  have hbase := clawback_phaseout hC hr hrP hT
    (amountAdd x c) (amountAdd y c) (pos_add hx hc) (pos_add hy hc) (add_mono_left hxy)
  have heq : ale (amountMul r (amountSub (amountAdd y c) (amountAdd x c)))
                 (amountMul r (amountSub y x)) :=
    mul_mono_right hr (ale_of_amountEq sub_add_same_right_eq).1
  exact ale_trans (pos_mul hrP (pos_sub (pos_add hy hc) (pos_add hx hc))) hbase heq

/-- A phase-out over a sum `c + x` has clawback rate at most `r` in `x`. -/
theorem clawback_phaseout_add_left {C r T c : Amount}
    (hC : Pos C) (hr : ale (Amount.ofInt 0) r) (hrP : Pos r)
    (hT : Pos T) (hc : Pos c) :
    ClawbackBound
      (fun x => amountExcess C (amountMul r (amountExcess (amountAdd c x) T))) r := by
  intro x y hx hy hxy
  dsimp only
  have hbase := clawback_phaseout hC hr hrP hT
    (amountAdd c x) (amountAdd c y) (pos_add hc hx) (pos_add hc hy) (add_mono_right hxy)
  have heq : ale (amountMul r (amountSub (amountAdd c y) (amountAdd c x)))
                 (amountMul r (amountSub y x)) :=
    mul_mono_right hr (ale_of_amountEq sub_add_same_left_eq).1
  exact ale_trans (pos_mul hrP (pos_sub (pos_add hc hy) (pos_add hc hx))) hbase heq

/-- A clawback bound at rate `r1` implies a clawback bound at any
    larger rate `r2 ≥ r1` (for example, a 7.5 percent phase-out also
    satisfies a 15 percent bound). -/
theorem clawback_mono_rate {f : Amount → Amount} {r1 r2 : Amount}
    (hr1P : Pos r1) (hle : ale r1 r2) (h : ClawbackBound f r1) :
    ClawbackBound f r2 := by
  intro x y hx hy hxy
  have h1 := h x y hx hy hxy
  have hsub0 : ale (Amount.ofInt 0) (amountSub y x) := sub_nonneg_of_le hxy
  have hsub0' : 0 ≤ (amountSub y x).num := ale_zero_iff.mp hsub0
  have hmul : ale (amountMul r1 (amountSub y x)) (amountMul r2 (amountSub y x)) := by
    have hle' : r1.num * (r2.den : Int) ≤ r2.num * (r1.den : Int) := hle
    show (amountMul r1 (amountSub y x)).num * ((amountMul r2 (amountSub y x)).den : Int)
        ≤ (amountMul r2 (amountSub y x)).num * ((amountMul r1 (amountSub y x)).den : Int)
    simp only [amountMul, natCast_mul']
    have m := Int.mul_le_mul_of_nonneg_right hle'
      (show (0 : Int) ≤ (amountSub y x).num * ((amountSub y x).den : Int) from
        Int.mul_nonneg hsub0' (Int.natCast_nonneg _))
    have e1 : r1.num * (amountSub y x).num * ((r2.den : Int) * ((amountSub y x).den : Int))
        = r1.num * (r2.den : Int) * ((amountSub y x).num * ((amountSub y x).den : Int)) := by ac_rfl
    have e2 : r2.num * (amountSub y x).num * ((r1.den : Int) * ((amountSub y x).den : Int))
        = r2.num * (r1.den : Int) * ((amountSub y x).num * ((amountSub y x).den : Int)) := by ac_rfl
    omega
  exact ale_trans (pos_mul hr1P (pos_sub hy hx)) h1 hmul

/-- Combined clawback bound for two abutting components (Machinery M1):
    if `f` and `g` each have clawback bound `r`, and `Abuts f g (fun _ => gFull) point`
    (so `f = 0` at and past `point` while `g = gFull` at and before `point`),
    then their sum `fun x => amountAdd (f x) (g x)` also has clawback bound `r`. -/
theorem clawback_of_abuts {f g : Amount → Amount} {gFull point r : Amount}
    (hfP : ∀ x, Pos x → Pos (f x))
    (hgP : ∀ x, Pos x → Pos (g x))
    (hfullP : Pos gFull) (hptP : Pos point)
    (hr : ale (Amount.ofInt 0) r) (hrP : Pos r)
    (hcf : ClawbackBound f r) (hcg : ClawbackBound g r)
    (hab : Abuts f g (fun _ => gFull) point) :
    ClawbackBound (fun x => amountAdd (f x) (g x)) r := by
  intro x y hx hy hxy
  dsimp only
  have hdist : ale (amountSub (amountAdd (f x) (g x)) (amountAdd (f y) (g y)))
                   (amountAdd (amountSub (f x) (f y)) (amountSub (g x) (g y))) :=
    (ale_of_amountEq sub_add_distrib_eq).1
  have hpos_sum : Pos (amountAdd (amountSub (f x) (f y)) (amountSub (g x) (g y))) :=
    pos_add (pos_sub (hfP x hx) (hfP y hy)) (pos_sub (hgP x hx) (hgP y hy))
  cases Int.le_total (y.num * (point.den : Int)) (point.num * (y.den : Int)) with
  | inl hypt =>
    -- Case 1: x ≤ y ≤ point, so g(x) = gFull = g(y) and g(x) - g(y) = 0
    have hxpt : ale x point := ale_trans hy hxy hypt
    have hgx := hab.2 x hx hxpt
    have hgy := hab.2 y hy hypt
    have hg_eq1 : ale (g x) (g y) := ale_trans hfullP hgx.1 hgy.2
    have hg_eq2 : ale (g y) (g x) := ale_trans hfullP hgy.1 hgx.2
    have hg0 : ale (amountSub (g x) (g y)) (Amount.ofInt 0) :=
      (ale_of_amountEq (sub_eq_zero_of_le_le hg_eq1 hg_eq2)).1
    have hstep1 : ale (amountAdd (amountSub (f x) (f y)) (amountSub (g x) (g y)))
                      (amountAdd (amountSub (f x) (f y)) (Amount.ofInt 0)) :=
      add_mono_right hg0
    have hstep2 : ale (amountAdd (amountSub (f x) (f y)) (Amount.ofInt 0))
                      (amountSub (f x) (f y)) :=
      (ale_of_amountEq add_zero_amountEq).1
    have hstep3 : ale (amountSub (f x) (f y)) (amountMul r (amountSub y x)) :=
      hcf x y hx hy hxy
    exact ale_trans hpos_sum hdist
      (ale_trans (pos_add (pos_sub (hfP x hx) (hfP y hy)) (show Pos (Amount.ofInt 0) from Nat.one_pos))
        hstep1
        (ale_trans (pos_sub (hfP x hx) (hfP y hy)) hstep2 hstep3))
  | inr hpty =>
    cases Int.le_total (point.num * (x.den : Int)) (x.num * (point.den : Int)) with
    | inl hptx =>
      -- Case 2: point ≤ x ≤ y, so f(x) = 0 = f(y) and f(x) - f(y) = 0
      have hfx := ale_of_amountEq (hab.1 x hx hptx)
      have hfy := ale_of_amountEq (hab.1 y hy hpty)
      have hf_eq1 : ale (f x) (f y) := ale_trans (show Pos (Amount.ofInt 0) from Nat.one_pos) hfx.1 hfy.2
      have hf_eq2 : ale (f y) (f x) := ale_trans (show Pos (Amount.ofInt 0) from Nat.one_pos) hfy.1 hfx.2
      have hf0 : ale (amountSub (f x) (f y)) (Amount.ofInt 0) :=
        (ale_of_amountEq (sub_eq_zero_of_le_le hf_eq1 hf_eq2)).1
      have hstep1 : ale (amountAdd (amountSub (f x) (f y)) (amountSub (g x) (g y)))
                        (amountAdd (Amount.ofInt 0) (amountSub (g x) (g y))) :=
        add_mono_left hf0
      have hstep2 : ale (amountAdd (Amount.ofInt 0) (amountSub (g x) (g y)))
                        (amountSub (g x) (g y)) :=
        (ale_of_amountEq zero_add_amountEq).1
      have hstep3 : ale (amountSub (g x) (g y)) (amountMul r (amountSub y x)) :=
        hcg x y hx hy hxy
      exact ale_trans hpos_sum hdist
        (ale_trans (pos_add (show Pos (Amount.ofInt 0) from Nat.one_pos) (pos_sub (hgP x hx) (hgP y hy)))
          hstep1
          (ale_trans (pos_sub (hgP x hx) (hgP y hy)) hstep2 hstep3))
    | inr hxpt =>
      -- Case 3: x ≤ point ≤ y (straddling the abutment point)
      have hfy0 := ale_of_amountEq (hab.1 y hy hpty)
      have hfpt0 := ale_of_amountEq (hab.1 point hptP (ale_refl point))
      have hfy_ge_fpt : ale (f point) (f y) :=
        ale_trans (show Pos (Amount.ofInt 0) from Nat.one_pos) hfpt0.1 hfy0.2
      have hf_drop : ale (amountSub (f x) (f y)) (amountMul r (amountSub point x)) :=
        ale_trans (pos_sub (hfP x hx) (hfP point hptP))
          (sub_anti_right hfy_ge_fpt)
          (hcf x point hx hptP hxpt)
      have hgx := hab.2 x hx hxpt
      have hgpt := hab.2 point hptP (ale_refl point)
      have hgx_le_gpt : ale (g x) (g point) := ale_trans hfullP hgx.1 hgpt.2
      have hg_drop : ale (amountSub (g x) (g y)) (amountMul r (amountSub y point)) :=
        ale_trans (pos_sub (hgP point hptP) (hgP y hy))
          (sub_mono_left hgx_le_gpt)
          (hcg point y hptP hy hpty)
      have hcomb : ale (amountAdd (amountSub (f x) (f y)) (amountSub (g x) (g y)))
                       (amountAdd (amountMul r (amountSub point x)) (amountMul r (amountSub y point))) :=
        add_mono_both (pos_mul hrP (pos_sub hptP hx)) (pos_sub (hgP x hx) (hgP y hy)) hf_drop hg_drop
      have hfact : ale (amountAdd (amountMul r (amountSub point x)) (amountMul r (amountSub y point)))
                       (amountMul r (amountAdd (amountSub point x) (amountSub y point))) :=
        (ale_of_amountEq mul_add_distrib_eq).1
      have htele : ale (amountMul r (amountAdd (amountSub point x) (amountSub y point)))
                       (amountMul r (amountSub y x)) :=
        mul_mono_right hr (ale_of_amountEq sub_add_telescope_eq).1
      exact ale_trans hpos_sum hdist
        (ale_trans
          (pos_add (pos_mul hrP (pos_sub hptP hx)) (pos_mul hrP (pos_sub hy hptP)))
          hcomb
          (ale_trans
            (pos_mul hrP (pos_add (pos_sub hptP hx) (pos_sub hy hptP)))
            hfact htele))

end CaLaw.Rules
