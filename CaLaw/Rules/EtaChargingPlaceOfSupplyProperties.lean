import CaLaw.Rules.EtaChargingPlaceOfSupply
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.EtaChargingPlaceOfSupplyProperties: GST/HST charging & place of
supply properties, proved over the full input range

Full-range properties of the typed formulas in
`CaLaw.Rules.EtaChargingPlaceOfSupply` (Excise Tax Act, E-15, Part IX
ss. 142–144.1, ss. 165–168, s. 221, Schedule VIII, and Schedule IX Parts I–IX),
proved for all genuine quantities (`Pos`, positive denominators) using
`CaLaw.Rules.Properties` constructively in the Lean 4 kernel.

Properties proved here:

1. **Federal 5% GST (`ETA-165-1`, `gstFederal`):**
   - Non-negative for all non-negative considerations (`gstFederal_nonneg`).
   - Bounded above by consideration (`gstFederal_le_consideration`).
   - Monotone non-decreasing in consideration (`gstFederal_monotone`).
   - Zero at zero consideration (`gstFederal_zero`).
2. **Provincial HST component (`ETA-165-2`, `hstProvincial`):**
   - Non-negative for all non-negative rate and consideration (`hstProvincial_nonneg`).
   - Monotone non-decreasing in consideration (`hstProvincial_monotone_consideration`).
   - Monotone non-decreasing in provincial rate (`hstProvincial_monotone_rate`).
   - Zero when provincial rate is zero (`hstProvincial_zero_rate`).
3. **Combined HST (`s. 165(1) + s. 165(2)`, `hstCombined`):**
   - Non-negative (`hstCombined_nonneg`).
   - Always `≥` federal GST for any non-negative provincial rate and consideration
     (`hstCombined_ge_gstFederal`).
   - Monotone in consideration (`hstCombined_monotone_consideration`) and in
     provincial rate (`hstCombined_monotone_rate`).
   - Exact algebraic equivalence to 13% invoice aggregation at Schedule VIII's
     statutory 8% rate for ALL considerations (`hstCombined_sch8_eq_invoice13`).
   - Exact algebraic equivalence to 15% invoice aggregation at a 10% prescribed
     rate (Atlantic HST) for ALL considerations (`hstCombined_atlantic_eq_invoice15`).
   - Collapses to federal 5% GST when provincial rate is 0
     (`hstCombined_zero_prov_eq_gst`).
4. **Pay-telephone raw tax above $0.25 (`ETA-165.1-1B`, `payphoneTaxRaw`):**
   - Identical to `hstCombined` across all rates and considerations
     (`payphoneTaxRaw_eq_hstCombined`), and non-negative (`payphoneTaxRaw_nonneg`).
5. **Multi-supply invoice aggregation (`ETA-165.2-1`, `invoiceTax`):**
   - Non-negative (`invoiceTax_nonneg`), monotone in consideration
     (`invoiceTax_monotone_consideration`), and exactly additive over combined
     considerations at the same rate (`invoiceTax_distributive_add`).
6. **Non-resident convention admission exclusion (`ETA-167.2-1`, `conventionExcl`):**
   - Non-negative (`conventionExcl_nonneg`), bounded above by total admission
     consideration `fac + food` (`conventionExcl_le_total`), bounded below by
     `fac` (`conventionExcl_ge_facility`), and monotone in both arguments
     (`conventionExcl_monotone_facility`, `conventionExcl_monotone_food`).
7. **Authorized foreign bank branch subtractions (`ETA-167.11-3A`, `ETA-167.11-5`):**
   - Non-negative when minuend `≥` subtrahend (`afbIppUseDrop_nonneg_of_ge`,
     `afbNetTaxDeduct_nonneg_of_ge`), monotone in minuend and antitone in
     subtrahend (`afbIppUseDrop_monotone_supplier`, `afbIppUseDrop_antitone_recipient`).
   - Explicit bare-subtraction scope witness (`afbNetTaxDeduct_bare_sub_negative_witness`):
     s. 167.11(5) writes `A - B` without an `"amount, if any"` floor, so a per-supply
     term takes a negative value if `itc + otherNetTaxDeductions + otherRecoveries > taxPaid`.
-/

namespace CaLaw.Rules.EtaChargingPlaceOfSupplyProperties

open CaLaw.Rules
open CaLaw.Rules.EtaChargingPlaceOfSupply

private theorem pos_lit {n : Int} {d : Nat} (hd : 0 < d) :
    Pos (⟨n, d⟩ : Amount) := hd

private theorem pos_ofInt (n : Int) : Pos (Amount.ofInt n) := Nat.one_pos

private theorem ale_zero_lit {n : Int} {d : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, d⟩ : Amount) := by
  show (0 : Int) * (d : Int) ≤ n * (1 : Int)
  simpa using hn

private theorem mul_mono_left {a b c : Amount}
    (hc : ale (Amount.ofInt 0) c) (hab : ale a b) :
    ale (amountMul a c) (amountMul b c) := by
  have hc0 : (0 : Int) ≤ c.num := by
    have : (0 : Int) * (c.den : Int) ≤ c.num * (1 : Int) := hc
    omega
  have hcd : (0 : Int) ≤ (c.den : Int) := Int.natCast_nonneg c.den
  show (a.num * c.num) * ((b.den * c.den : Nat) : Int) ≤
       (b.num * c.num) * ((a.den * c.den : Nat) : Int)
  have h1 : a.num * (b.den : Int) * c.num ≤ b.num * (a.den : Int) * c.num :=
    Int.mul_le_mul_of_nonneg_right hab hc0
  have h2 : (a.num * (b.den : Int) * c.num) * (c.den : Int) ≤
            (b.num * (a.den : Int) * c.num) * (c.den : Int) :=
    Int.mul_le_mul_of_nonneg_right h1 hcd
  rw [Int.natCast_mul, Int.natCast_mul]
  have lhs : (a.num * c.num) * ((b.den : Int) * (c.den : Int)) =
             (a.num * (b.den : Int) * c.num) * (c.den : Int) := by ac_rfl
  have rhs : (b.num * c.num) * ((a.den : Int) * (c.den : Int)) =
             (b.num * (a.den : Int) * c.num) * (c.den : Int) := by ac_rfl
  rw [lhs, rhs]
  exact h2

private theorem add_nonneg {a b : Amount} (haP : Pos a)
    (ha : ale (Amount.ofInt 0) a) (hb : ale (Amount.ofInt 0) b) :
    ale (Amount.ofInt 0) (amountAdd a b) := by
  have hmidP : Pos (amountAdd a (Amount.ofInt 0)) := pos_add haP (pos_ofInt 0)
  have hsum := ale_trans hmidP (add_mono_left ha) (add_mono_right hb)
  exact ale_trans (pos_add (pos_ofInt 0) (pos_ofInt 0))
    (by show (0 : Int) * ((1 * 1 : Nat) : Int) ≤ (0 * 1 + 0 * 1) * (1 : Int); omega)
    hsum

private theorem le_add_right_of_nonneg {a b : Amount}
    (hb : ale (Amount.ofInt 0) b) :
    ale a (amountAdd a b) := by
  have hb0 : (0 : Int) ≤ b.num := by
    have : (0 : Int) * (b.den : Int) ≤ b.num * (1 : Int) := hb
    omega
  have had : (0 : Int) ≤ (a.den : Int) := Int.natCast_nonneg a.den
  have hnonneg : (0 : Int) ≤ b.num * (a.den : Int) * (a.den : Int) :=
    Int.mul_nonneg (Int.mul_nonneg hb0 had) had
  show a.num * ((a.den * b.den : Nat) : Int) ≤
       (a.num * (b.den : Int) + b.num * (a.den : Int)) * (a.den : Int)
  rw [Int.natCast_mul, Int.add_mul]
  have hterm : a.num * ((a.den : Int) * (b.den : Int)) =
               a.num * (b.den : Int) * (a.den : Int) := by ac_rfl
  rw [hterm]
  omega

private theorem rate_le_self {r c : Amount}
    (hr1 : ale r (Amount.ofInt 1)) (hc0 : ale (Amount.ofInt 0) c) :
    ale (amountMul r c) c := by
  have hr : r.num ≤ (r.den : Int) := by
    have : r.num * (1 : Int) ≤ (1 : Int) * (r.den : Int) := hr1
    omega
  have hc : (0 : Int) ≤ c.num := by
    have : (0 : Int) * (c.den : Int) ≤ c.num * (1 : Int) := hc0
    omega
  have hcd : (0 : Int) ≤ (c.den : Int) := Int.natCast_nonneg c.den
  show (r.num * c.num) * (c.den : Int) ≤ c.num * ((r.den * c.den : Nat) : Int)
  rw [Int.natCast_mul]
  have h1 : r.num * c.num ≤ (r.den : Int) * c.num :=
    Int.mul_le_mul_of_nonneg_right hr hc
  have h2 : (r.num * c.num) * (c.den : Int) ≤ ((r.den : Int) * c.num) * (c.den : Int) :=
    Int.mul_le_mul_of_nonneg_right h1 hcd
  have rhs : c.num * ((r.den : Int) * (c.den : Int)) =
             ((r.den : Int) * c.num) * (c.den : Int) := by ac_rfl
  rw [rhs]
  exact h2

private theorem sub_nonneg_of_ge {a b : Amount} (h : ale b a) :
    ale (Amount.ofInt 0) (amountSub a b) := by
  show (0 : Int) * ((a.den * b.den : Nat) : Int) ≤
       (a.num * (b.den : Int) - b.num * (a.den : Int)) * (1 : Int)
  have : b.num * (a.den : Int) ≤ a.num * (b.den : Int) := h
  omega

/-! ## 1. Federal 5% GST (`ETA-165-1`, `gstFederal`) -/

private theorem gstFederal_unfold (c : Amount) :
    gstFederal c = amountMul ⟨5, 100⟩ c := rfl

/-- Federal 5% GST is non-negative for all non-negative considerations. -/
theorem gstFederal_nonneg {c : Amount} (hc : ale (Amount.ofInt 0) c) :
    ale (Amount.ofInt 0) (gstFederal c) := by
  rw [gstFederal_unfold]
  exact mul_nonneg (ale_zero_lit (by omega)) hc

/-- Federal 5% GST never exceeds the consideration for any `c ≥ 0`. -/
theorem gstFederal_le_consideration {c : Amount} (hc : ale (Amount.ofInt 0) c) :
    ale (gstFederal c) c := by
  rw [gstFederal_unfold]
  exact rate_le_self (by show (5 : Int) * (1 : Int) ≤ (1 : Int) * (100 : Int); omega) hc

/-- Federal 5% GST is monotone non-decreasing in consideration. -/
theorem gstFederal_monotone {c1 c2 : Amount} (h : ale c1 c2) :
    ale (gstFederal c1) (gstFederal c2) := by
  rw [gstFederal_unfold, gstFederal_unfold]
  exact mul_mono_right (ale_zero_lit (by omega)) h

/-- Federal 5% GST on zero consideration is zero. -/
theorem gstFederal_zero :
    amountEq (gstFederal (Amount.ofInt 0)) (Amount.ofInt 0) = true := by
  decide

/-! ## 2. Provincial HST component (`ETA-165-2`, `hstProvincial`) -/

private theorem hstProvincial_unfold (r c : Amount) :
    hstProvincial r c = amountMul r c := rfl

/-- Provincial HST component is non-negative for all `provRate ≥ 0` and `c ≥ 0`. -/
theorem hstProvincial_nonneg {r c : Amount}
    (hr : ale (Amount.ofInt 0) r) (hc : ale (Amount.ofInt 0) c) :
    ale (Amount.ofInt 0) (hstProvincial r c) := by
  rw [hstProvincial_unfold]
  exact mul_nonneg hr hc

/-- Provincial HST component is monotone non-decreasing in consideration. -/
theorem hstProvincial_monotone_consideration {r c1 c2 : Amount}
    (hr : ale (Amount.ofInt 0) r) (h : ale c1 c2) :
    ale (hstProvincial r c1) (hstProvincial r c2) := by
  rw [hstProvincial_unfold, hstProvincial_unfold]
  exact mul_mono_right hr h

/-- Provincial HST component is monotone non-decreasing in the provincial tax rate. -/
theorem hstProvincial_monotone_rate {r1 r2 c : Amount}
    (hc : ale (Amount.ofInt 0) c) (h : ale r1 r2) :
    ale (hstProvincial r1 c) (hstProvincial r2 c) := by
  rw [hstProvincial_unfold, hstProvincial_unfold]
  exact mul_mono_left hc h

/-- Provincial HST component is zero whenever the provincial rate is zero. -/
theorem hstProvincial_zero_rate (c : Amount) :
    amountEq (hstProvincial (Amount.ofInt 0) c) (Amount.ofInt 0) = true := by
  rw [hstProvincial_unfold, amountEq_iff]
  simp [amountMul, Amount.ofInt]

/-! ## 3. Combined HST (`s. 165(1) + s. 165(2)`, `hstCombined`) -/

private theorem hstCombined_unfold (r c : Amount) :
    hstCombined r c = amountAdd (amountMul ⟨5, 100⟩ c) (amountMul r c) := rfl

/-- Combined HST is non-negative for all `provRate ≥ 0` and `c ≥ 0`. -/
theorem hstCombined_nonneg {r c : Amount} (hcP : Pos c)
    (hr : ale (Amount.ofInt 0) r) (hc : ale (Amount.ofInt 0) c) :
    ale (Amount.ofInt 0) (hstCombined r c) := by
  rw [hstCombined_unfold]
  exact add_nonneg (pos_mul (pos_lit (by omega)) hcP)
    (mul_nonneg (ale_zero_lit (by omega)) hc)
    (mul_nonneg hr hc)

/-- Combined HST in a participating province is always at least federal 5% GST. -/
theorem hstCombined_ge_gstFederal {r c : Amount}
    (hr : ale (Amount.ofInt 0) r) (hc : ale (Amount.ofInt 0) c) :
    ale (gstFederal c) (hstCombined r c) := by
  rw [gstFederal_unfold, hstCombined_unfold]
  exact le_add_right_of_nonneg (mul_nonneg hr hc)

/-- Combined HST is monotone non-decreasing in consideration. -/
theorem hstCombined_monotone_consideration {r c1 c2 : Amount}
    (hrP : Pos r) (hc1P : Pos c1) (hc2P : Pos c2)
    (hr : ale (Amount.ofInt 0) r) (h : ale c1 c2) :
    ale (hstCombined r c1) (hstCombined r c2) := by
  rw [hstCombined_unfold, hstCombined_unfold]
  have h1 := mul_mono_right (r := (⟨5, 100⟩ : Amount)) (ale_zero_lit (by omega)) h
  have h2 := mul_mono_right hr h
  have hmidP : Pos (amountAdd (amountMul ⟨5, 100⟩ c2) (amountMul r c1)) :=
    pos_add (pos_mul (pos_lit (by omega)) hc2P) (pos_mul hrP hc1P)
  exact ale_trans hmidP (add_mono_left h1) (add_mono_right h2)

/-- Combined HST is monotone non-decreasing in the provincial rate. -/
theorem hstCombined_monotone_rate {r1 r2 c : Amount}
    (hc : ale (Amount.ofInt 0) c) (h : ale r1 r2) :
    ale (hstCombined r1 c) (hstCombined r2 c) := by
  rw [hstCombined_unfold, hstCombined_unfold]
  exact add_mono_right (mul_mono_left hc h)

/-- Under Schedule VIII's 8% statutory provincial rate, `s. 165(1) + s. 165(2)`
    equals `s. 165.2(1)` invoice aggregation at 13% for EVERY consideration `c`. -/
theorem hstCombined_sch8_eq_invoice13 (c : Amount) :
    amountEq (hstCombined sch8Rate c) (invoiceTax ⟨13, 100⟩ c) = true := by
  rw [amountEq_iff]
  change (5 * c.num * ((100 * c.den : Nat) : Int) +
          8 * c.num * ((100 * c.den : Nat) : Int)) * ((100 * c.den : Nat) : Int) =
         13 * c.num * (((100 * c.den) * (100 * c.den) : Nat) : Int)
  have h5 : (5 : Int) * c.num * ((100 * c.den : Nat) : Int) =
            5 * (c.num * ((100 * c.den : Nat) : Int)) := by ac_rfl
  have h8 : (8 : Int) * c.num * ((100 * c.den : Nat) : Int) =
            8 * (c.num * ((100 * c.den : Nat) : Int)) := by ac_rfl
  rw [h5, h8, ← Int.add_mul]
  have h13 : (5 : Int) + 8 = 13 := by omega
  rw [h13]
  simp only [Int.natCast_mul]
  ac_rfl

/-- At a 10% prescribed provincial rate (Atlantic HST), `s. 165(1) + s. 165(2)`
    equals `s. 165.2(1)` invoice aggregation at 15% for EVERY consideration `c`. -/
theorem hstCombined_atlantic_eq_invoice15 (c : Amount) :
    amountEq (hstCombined ⟨10, 100⟩ c) (invoiceTax ⟨15, 100⟩ c) = true := by
  rw [amountEq_iff]
  change (5 * c.num * ((100 * c.den : Nat) : Int) +
          10 * c.num * ((100 * c.den : Nat) : Int)) * ((100 * c.den : Nat) : Int) =
         15 * c.num * (((100 * c.den) * (100 * c.den) : Nat) : Int)
  have h5 : (5 : Int) * c.num * ((100 * c.den : Nat) : Int) =
            5 * (c.num * ((100 * c.den : Nat) : Int)) := by ac_rfl
  have h10 : (10 : Int) * c.num * ((100 * c.den : Nat) : Int) =
             10 * (c.num * ((100 * c.den : Nat) : Int)) := by ac_rfl
  rw [h5, h10, ← Int.add_mul]
  have h15 : (5 : Int) + 10 = 15 := by omega
  rw [h15]
  simp only [Int.natCast_mul]
  ac_rfl

/-- Combined HST collapses to federal 5% GST when the provincial rate is 0. -/
theorem hstCombined_zero_prov_eq_gst (c : Amount) :
    amountEq (hstCombined (Amount.ofInt 0) c) (gstFederal c) = true := by
  rw [amountEq_iff]
  change (5 * c.num * ((1 * c.den : Nat) : Int) +
          0 * c.num * ((100 * c.den : Nat) : Int)) * ((100 * c.den : Nat) : Int) =
         5 * c.num * (((100 * c.den) * (1 * c.den) : Nat) : Int)
  simp only [Int.zero_mul, Int.add_zero, Int.natCast_mul]
  ac_rfl

/-! ## 4. Pay-telephone raw tax above $0.25 (`ETA-165.1-1B`, `payphoneTaxRaw`) -/

/-- Unrounded payphone tax (`s. 165.1(1)(b)`) is definitionally identical to
    `hstCombined` across all rates and considerations. -/
theorem payphoneTaxRaw_eq_hstCombined (r c : Amount) :
    payphoneTaxRaw r c = hstCombined r c := rfl

/-- Unrounded payphone tax is non-negative for all `provRate ≥ 0` and `c ≥ 0`. -/
theorem payphoneTaxRaw_nonneg {r c : Amount} (hcP : Pos c)
    (hr : ale (Amount.ofInt 0) r) (hc : ale (Amount.ofInt 0) c) :
    ale (Amount.ofInt 0) (payphoneTaxRaw r c) := by
  rw [payphoneTaxRaw_eq_hstCombined]
  exact hstCombined_nonneg hcP hr hc

/-! ## 5. Multi-supply invoice aggregation (`ETA-165.2-1`, `invoiceTax`) -/

private theorem invoiceTax_unfold (r c : Amount) :
    invoiceTax r c = amountMul r c := rfl

/-- Invoice-aggregated tax (`s. 165.2(1)`) is non-negative for `r ≥ 0, c ≥ 0`. -/
theorem invoiceTax_nonneg {r c : Amount}
    (hr : ale (Amount.ofInt 0) r) (hc : ale (Amount.ofInt 0) c) :
    ale (Amount.ofInt 0) (invoiceTax r c) := by
  rw [invoiceTax_unfold]
  exact mul_nonneg hr hc

/-- Invoice-aggregated tax is monotone non-decreasing in total consideration. -/
theorem invoiceTax_monotone_consideration {r c1 c2 : Amount}
    (hr : ale (Amount.ofInt 0) r) (h : ale c1 c2) :
    ale (invoiceTax r c1) (invoiceTax r c2) := by
  rw [invoiceTax_unfold, invoiceTax_unfold]
  exact mul_mono_right hr h

/-- Before cent rounding, `s. 165.2(1)` invoice aggregation on `c1 + c2` at rate `r`
    is algebraically equal to summing the separate taxes on `c1` and `c2`. -/
theorem invoiceTax_distributive_add (r c1 c2 : Amount) :
    amountEq (invoiceTax r (amountAdd c1 c2))
             (amountAdd (invoiceTax r c1) (invoiceTax r c2)) = true := by
  rw [invoiceTax_unfold, invoiceTax_unfold, invoiceTax_unfold, amountEq_iff]
  show (r.num * (c1.num * (c2.den : Int) + c2.num * (c1.den : Int))) *
         (((r.den * c1.den) * (r.den * c2.den) : Nat) : Int) =
       (r.num * c1.num * ((r.den * c2.den : Nat) : Int) +
        r.num * c2.num * ((r.den * c1.den : Nat) : Int)) *
         ((r.den * (c1.den * c2.den) : Nat) : Int)
  rw [Int.natCast_mul, Int.natCast_mul, Int.natCast_mul, Int.natCast_mul, Int.natCast_mul]
  rw [Int.mul_add, Int.add_mul, Int.add_mul]
  have h1 : r.num * (c1.num * (c2.den : Int)) *
              ((r.den : Int) * (c1.den : Int) * ((r.den : Int) * (c2.den : Int))) =
            r.num * c1.num * ((r.den : Int) * (c2.den : Int)) *
              ((r.den : Int) * ((c1.den : Int) * (c2.den : Int))) := by ac_rfl
  have h2 : r.num * (c2.num * (c1.den : Int)) *
              ((r.den : Int) * (c1.den : Int) * ((r.den : Int) * (c2.den : Int))) =
            r.num * c2.num * ((r.den : Int) * (c1.den : Int)) *
              ((r.den : Int) * ((c1.den : Int) * (c2.den : Int))) := by ac_rfl
  rw [h1, h2]

/-! ## 6. Non-resident convention admission exclusion (`ETA-167.2-1`) -/

private theorem conventionExcl_unfold (fac food : Amount) :
    conventionExcl fac food = amountAdd fac (amountMul ⟨1, 2⟩ food) := rfl

/-- Convention admission exclusion `fac + 50% × food` is non-negative for `fac ≥ 0, food ≥ 0`. -/
theorem conventionExcl_nonneg {fac food : Amount} (hfacP : Pos fac)
    (hfac : ale (Amount.ofInt 0) fac) (hfood : ale (Amount.ofInt 0) food) :
    ale (Amount.ofInt 0) (conventionExcl fac food) := by
  rw [conventionExcl_unfold]
  exact add_nonneg hfacP hfac (mul_nonneg (ale_zero_lit (by omega)) hfood)

/-- Convention admission exclusion is always at least the 100%-excluded facility/non-food portion. -/
theorem conventionExcl_ge_facility {fac food : Amount}
    (hfood : ale (Amount.ofInt 0) food) :
    ale fac (conventionExcl fac food) := by
  rw [conventionExcl_unfold]
  exact le_add_right_of_nonneg (mul_nonneg (ale_zero_lit (by omega)) hfood)

/-- Convention admission exclusion never exceeds total `fac + food` for `food ≥ 0`. -/
theorem conventionExcl_le_total {fac food : Amount}
    (hfood : ale (Amount.ofInt 0) food) :
    ale (conventionExcl fac food) (amountAdd fac food) := by
  rw [conventionExcl_unfold]
  exact add_mono_right
    (rate_le_self (by show (1 : Int) * (1 : Int) ≤ (1 : Int) * (2 : Int); omega) hfood)

/-- Convention admission exclusion is monotone non-decreasing in facility/non-food consideration. -/
theorem conventionExcl_monotone_facility {fac1 fac2 food : Amount} (h : ale fac1 fac2) :
    ale (conventionExcl fac1 food) (conventionExcl fac2 food) := by
  rw [conventionExcl_unfold, conventionExcl_unfold]
  exact add_mono_left h

/-- Convention admission exclusion is monotone non-decreasing in food/beverage consideration. -/
theorem conventionExcl_monotone_food {fac food1 food2 : Amount} (h : ale food1 food2) :
    ale (conventionExcl fac food1) (conventionExcl fac food2) := by
  rw [conventionExcl_unfold, conventionExcl_unfold]
  exact add_mono_right (mul_mono_right (ale_zero_lit (by omega)) h)

/-! ## 7. Authorized foreign bank branch subtractions (`ETA-167.11-3A`, `ETA-167.11-5`) -/

private theorem afbIppUseDrop_unfold (s r : Amount) :
    afbIppUseDrop s r = amountSub s r := rfl

private theorem afbNetTaxDeduct_unfold (t itc od orec : Amount) :
    afbNetTaxDeduct t itc od orec = amountSub t (amountAdd (amountAdd itc od) orec) := rfl

/-- `s. 167.11(3)(a)(vi)` IPP commercial-use drop `A - B` is non-negative when `B ≤ A`. -/
theorem afbIppUseDrop_nonneg_of_ge {s r : Amount} (h : ale r s) :
    ale (Amount.ofInt 0) (afbIppUseDrop s r) := by
  rw [afbIppUseDrop_unfold]
  exact sub_nonneg_of_ge h

/-- `s. 167.11(3)(a)(vi)` IPP commercial-use drop is monotone in supplier percentage `A`. -/
theorem afbIppUseDrop_monotone_supplier {s1 s2 r : Amount} (h : ale s1 s2) :
    ale (afbIppUseDrop s1 r) (afbIppUseDrop s2 r) := by
  rw [afbIppUseDrop_unfold, afbIppUseDrop_unfold]
  exact sub_mono_left h

/-- `s. 167.11(3)(a)(vi)` IPP commercial-use drop is antitone in recipient percentage `B`. -/
theorem afbIppUseDrop_antitone_recipient {s r1 r2 : Amount} (h : ale r1 r2) :
    ale (afbIppUseDrop s r2) (afbIppUseDrop s r1) := by
  rw [afbIppUseDrop_unfold, afbIppUseDrop_unfold]
  exact sub_anti_right h

/-- `s. 167.11(5)` per-supply net-tax deduction `A - (B1 + B2 + B3)` is non-negative
    whenever total offsets `(itc + otherDed) + otherRec ≤ taxPaid`. -/
theorem afbNetTaxDeduct_nonneg_of_ge {t itc od orec : Amount}
    (h : ale (amountAdd (amountAdd itc od) orec) t) :
    ale (Amount.ofInt 0) (afbNetTaxDeduct t itc od orec) := by
  rw [afbNetTaxDeduct_unfold]
  exact sub_nonneg_of_ge h

/-- `s. 167.11(5)` per-supply net-tax deduction is monotone in `taxPaid`. -/
theorem afbNetTaxDeduct_monotone_taxPaid {t1 t2 itc od orec : Amount} (h : ale t1 t2) :
    ale (afbNetTaxDeduct t1 itc od orec) (afbNetTaxDeduct t2 itc od orec) := by
  rw [afbNetTaxDeduct_unfold, afbNetTaxDeduct_unfold]
  exact sub_mono_left h

/-- Scope witness: `s. 167.11(5)` writes bare `A - B` without an `"amount, if any"`
    floor, so a per-supply term is negative if total offsets exceed `taxPaid`. -/
theorem afbNetTaxDeduct_bare_sub_negative_witness :
    amountLe (afbNetTaxDeduct (d 100) (d 120) (d 80) (d 50)) (d (-1)) = true := by
  decide

end CaLaw.Rules.EtaChargingPlaceOfSupplyProperties
