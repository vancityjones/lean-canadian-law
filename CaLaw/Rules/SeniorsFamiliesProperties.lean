import CaLaw.Rules.SeniorsFamilies
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.SeniorsFamiliesProperties: Seniors and families credit & splitting
properties, proved over the full input range

Full-range constructive Lean 4 kernel proofs over the typed formulas in
`CaLaw.Rules.SeniorsFamilies` (Income Tax Act, I-3.3, block `ita-seniors-families`:
`s. 248(1)`, `s. 257`, `s. 60.03`, `s. 118(1)/(3)`, `s. 118.7`, `s. 118.01`,
`s. 118.041`, `ss. 118.8–118.81`), using `CaLaw.Rules.Properties`.

Properties proved here:

1. **Pension income splitting (`SF-60.03-1-SPA`, `splitPensionAmount`):**
   - Non-negative for `elected ≥ 0`, `epi ≥ 0`, `frac ≥ 0` (`splitPensionAmount_nonneg`).
   - Never exceeds `electedAmount` (`splitPensionAmount_le_elected`).
   - Never exceeds `50%` of eligible pension income for any `frac ∈ [0, 1]`
     (`splitPensionAmount_le_half_epi`).
   - Monotone in `s6003Epi` (`splitPensionAmount_monotone_epi`) and
     `monthFraction` (`splitPensionAmount_monotone_frac`).
2. **Pension income tax credit (`SF-118-3`, `pensionCredit`):**
   - Non-negative (`pensionCredit_nonneg`), bounded above by `appropriatePct × $2,000`
     (`pensionCredit_le_cap`), and monotone in `s118Epi` (`pensionCredit_monotone_epi`).
3. **Spousal component & infirm child caregiver credit (`SF-118-1-A-CARE`, `SF-118-1-B1`):**
   - `spousalComponent` is always non-negative (`spousalComponent_nonneg`) and
     antitone in `spouseIncome` (`spousalComponent_antitone_income`).
   - `infirmChildCredit` is non-negative (`infirmChildCredit_nonneg`), monotone in
     `appropriatePct` (`infirmChildCredit_monotone_pct`), and monotone in
     `qualifyingChildCount` (`infirmChildCredit_monotone_count`).
4. **Canada caregiver credit (`SF-118-1-D`, `canadaCaregiverCredit`):**
   - Non-negative (`canadaCaregiverCredit_nonneg`), bounded above by
     `appropriatePct × $6,883` (`canadaCaregiverCredit_le_cap`), full plateau for all
     incomes `≤ $16,163` (`canadaCaregiverCredit_full_le_16163`), zero-out for all
     incomes `≥ $23,046` (`canadaCaregiverCredit_zero_ge_23046`), and antitone in
     `personIncome` (`canadaCaregiverCredit_antitone`).
5. **Caregiver additional top-up (`SF-118-1-E`, `caregiverTopUp`):**
   - Non-negative (`caregiverTopUp_nonneg`), monotone in `caregiverDAmount`
     (`caregiverTopUp_monotone_d`), antitone in `spousalOrDepAmount`
     (`caregiverTopUp_antitone_ab`), and zero whenever `caregiverDAmount ≤ spousalOrDepAmount`
     (`caregiverTopUp_zero_of_le`).
6. **EI, QPIP & CPP/provincial plan tax credit (`SF-118.7`, `eiCppCredit`):**
   - Non-negative (`eiCppCredit_nonneg`) and monotone in EI premiums
     (`eiCppCredit_monotone_ei`).
7. **Adoption expense tax credit (`SF-118.01-2`, `adoptionCredit`):**
   - Non-negative (`adoptionCredit_nonneg`), bounded above by `appropriatePct × $15,000`
     (`adoptionCredit_le_cap`), monotone in expenses (`adoptionCredit_monotone_exp`),
     antitone in reimbursements (`adoptionCredit_antitone_reimb`), and zero whenever
     `expenses ≤ reimbursements` (`adoptionCredit_zero_of_reimb_ge`).
8. **Home accessibility tax credit (`SF-118.041-3`, `homeAccessibilityCredit`):**
   - Non-negative (`homeAccessibilityCredit_nonneg`), bounded above by
     `appropriatePct × $20,000` (`homeAccessibilityCredit_le_cap`), and monotone in
     qualifying expenditures (`homeAccessibilityCredit_monotone`).
9. **Spousal & tuition credit transfers (`SF-118.8`, `SF-118.81`):**
   - `spousalTransferCredit` is non-negative (`spousalTransferCredit_nonneg`) and
     never exceeds `tuitionTransferred + eligibleSpouseCredits` (`spousalTransferCredit_le_sum`).
   - `tuitionTransferredAmount` is bounded above by both `designatedAmount`
     (`tuitionTransferredAmount_le_designated`) and `appropriatePct × $5,000`
     (`tuitionTransferredAmount_le_cap`).
10. **Death benefit & s. 257 floor (`SF-248-DEATH-BENEFIT`, `SF-257`):**
    - `deathBenefitSpouse` is always non-negative (`deathBenefitSpouse_nonneg`) and
      never exceeds `deathBenefitReceived` (`deathBenefitSpouse_le_received`).
    - `algebraicFloor` is always non-negative (`algebraicFloor_nonneg`) and dominates
      its input (`algebraicFloor_ge_input`).
-/

namespace CaLaw.Rules.SeniorsFamiliesProperties

open CaLaw.Rules
open CaLaw.Rules.SeniorsFamilies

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

private theorem mul_zero_amountEq {r : Amount} :
    amountEq (amountMul r (Amount.ofInt 0)) (Amount.ofInt 0) = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountMul, natCast_mul', Amount.ofInt, hcast,
    Int.mul_zero, Int.zero_mul, Int.mul_one]

private theorem sub_zero_right_eq {a : Amount} :
    amountEq (amountSub a (Amount.ofInt 0)) a = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountSub, natCast_mul', Amount.ofInt, hcast,
    Int.mul_one, Int.zero_mul, Int.sub_zero]

private theorem mul_one_right_eq {a : Amount} :
    amountEq (amountMul a (Amount.ofInt 1)) a = true := by
  rw [amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountMul, natCast_mul', Amount.ofInt, hcast, Int.mul_one]

private theorem excess_le_left_of_nonneg {a b : Amount}
    (ha : ale (Amount.ofInt 0) a) (hb : ale (Amount.ofInt 0) b) :
    ale (amountExcess a b) a := by
  unfold amountExcess amountMax
  split
  · have hb0 : (0 : Int) ≤ b.num := by
      have : (0 : Int) * (b.den : Int) ≤ b.num * (1 : Int) := hb
      omega
    have had : (0 : Int) ≤ (a.den : Int) := Int.natCast_nonneg a.den
    have hnn : (0 : Int) ≤ b.num * (a.den : Int) * (a.den : Int) :=
      Int.mul_nonneg (Int.mul_nonneg hb0 had) had
    show (a.num * (b.den : Int) - b.num * (a.den : Int)) * (a.den : Int) ≤
         a.num * ((a.den * b.den : Nat) : Int)
    rw [Int.natCast_mul, Int.sub_mul]
    have hterm : a.num * ((a.den : Int) * (b.den : Int)) =
                 a.num * (b.den : Int) * (a.den : Int) := by ac_rfl
    rw [hterm]
    omega
  · exact ha

private theorem excess_zero_right_eq {a : Amount} (ha : ale (Amount.ofInt 0) a) :
    ale (amountExcess a (Amount.ofInt 0)) a ∧ ale a (amountExcess a (Amount.ofInt 0)) := by
  have hsz := ale_of_amountEq (sub_zero_right_eq (a := a))
  have hle : amountLe (Amount.ofInt 0) (amountSub a (Amount.ofInt 0)) = true := by
    rw [le_iff]
    show (0 : Int) * ((a.den * 1 : Nat) : Int) ≤ (a.num * (1 : Int) - 0 * (a.den : Int)) * (1 : Int)
    have : (0 : Int) * (a.den : Int) ≤ a.num * (1 : Int) := ha
    omega
  unfold amountExcess
  rw [max_eq_right_of_le hle]
  exact hsz

/-! ## 1. Pension income splitting (`SF-60.03-1-SPA`, `splitPensionAmount`) -/

private theorem splitPensionAmount_unfold (elected epi frac : Amount) :
    splitPensionAmount elected epi frac =
      amountMin elected (amountMul ⟨1, 2⟩ (amountMul epi frac)) := rfl

theorem splitPensionAmount_nonneg {elected epi frac : Amount}
    (hel : ale (Amount.ofInt 0) elected)
    (he : ale (Amount.ofInt 0) epi) (hf : ale (Amount.ofInt 0) frac) :
    ale (Amount.ofInt 0) (splitPensionAmount elected epi frac) := by
  rw [splitPensionAmount_unfold]
  exact min_nonneg hel (mul_nonneg (ale_zero_lit (by omega)) (mul_nonneg he hf))

theorem splitPensionAmount_le_elected (elected epi frac : Amount) :
    ale (splitPensionAmount elected epi frac) elected := by
  rw [splitPensionAmount_unfold]
  exact min_le_left

theorem splitPensionAmount_le_half_epi {elected epi frac : Amount}
    (heP : Pos epi) (hfP : Pos frac)
    (he : ale (Amount.ofInt 0) epi) (hf1 : ale frac (Amount.ofInt 1)) :
    ale (splitPensionAmount elected epi frac) (amountMul ⟨1, 2⟩ epi) := by
  rw [splitPensionAmount_unfold]
  have h1 : ale (amountMul epi frac) (amountMul epi (Amount.ofInt 1)) :=
    mul_mono_right he hf1
  have h2 : ale (amountMul epi frac) epi :=
    ale_trans (pos_mul heP (pos_ofInt 1)) h1 (ale_of_amountEq mul_one_right_eq).1
  have h3 : ale (amountMul ⟨1, 2⟩ (amountMul epi frac)) (amountMul ⟨1, 2⟩ epi) :=
    mul_mono_right (ale_zero_lit (by omega)) h2
  have hcapP : Pos (amountMul ⟨1, 2⟩ (amountMul epi frac)) :=
    pos_mul (show (0 : Nat) < 2 by omega) (pos_mul heP hfP)
  exact ale_trans hcapP min_le_right h3

theorem splitPensionAmount_monotone_epi {elected e1 e2 frac : Amount}
    (he1P : Pos e1) (hfP : Pos frac)
    (hf : ale (Amount.ofInt 0) frac) (h : ale e1 e2) :
    ale (splitPensionAmount elected e1 frac) (splitPensionAmount elected e2 frac) := by
  rw [splitPensionAmount_unfold, splitPensionAmount_unfold]
  have hcapP : Pos (amountMul ⟨1, 2⟩ (amountMul e1 frac)) :=
    pos_mul (show (0 : Nat) < 2 by omega) (pos_mul he1P hfP)
  exact min_mono_right hcapP (mul_mono_right (ale_zero_lit (by omega)) (mul_mono_left hf h))

theorem splitPensionAmount_monotone_frac {elected epi f1 f2 : Amount}
    (heP : Pos epi) (hf1P : Pos f1)
    (he : ale (Amount.ofInt 0) epi) (h : ale f1 f2) :
    ale (splitPensionAmount elected epi f1) (splitPensionAmount elected epi f2) := by
  rw [splitPensionAmount_unfold, splitPensionAmount_unfold]
  have hcapP : Pos (amountMul ⟨1, 2⟩ (amountMul epi f1)) :=
    pos_mul (show (0 : Nat) < 2 by omega) (pos_mul heP hf1P)
  exact min_mono_right hcapP (mul_mono_right (ale_zero_lit (by omega)) (mul_mono_right he h))

/-! ## 2. Pension income tax credit (`SF-118-3`, `pensionCredit`) -/

private theorem pensionCredit_unfold (pct epi risb irb : Amount) :
    pensionCredit pct epi risb irb =
      amountMul pct (amountMin (Amount.ofInt 2000) (amountAdd (amountAdd epi risb) irb)) := rfl

theorem pensionCredit_nonneg {pct epi risb irb : Amount}
    (heP : Pos epi) (hrP : Pos risb)
    (hp : ale (Amount.ofInt 0) pct)
    (he : ale (Amount.ofInt 0) epi)
    (hr : ale (Amount.ofInt 0) risb)
    (hi : ale (Amount.ofInt 0) irb) :
    ale (Amount.ofInt 0) (pensionCredit pct epi risb irb) := by
  rw [pensionCredit_unfold]
  have hsum1 := add_nonneg heP he hr
  have hsum2 := add_nonneg (pos_add heP hrP) hsum1 hi
  exact mul_nonneg hp (min_nonneg (ale_zero_lit (by omega)) hsum2)

theorem pensionCredit_le_cap {pct epi risb irb : Amount}
    (hp : ale (Amount.ofInt 0) pct) :
    ale (pensionCredit pct epi risb irb) (amountMul pct (Amount.ofInt 2000)) := by
  rw [pensionCredit_unfold]
  exact mul_mono_right hp min_le_left

theorem pensionCredit_monotone_epi {pct e1 e2 risb irb : Amount}
    (he1P : Pos e1) (hrP : Pos risb) (hiP : Pos irb)
    (hp : ale (Amount.ofInt 0) pct) (h : ale e1 e2) :
    ale (pensionCredit pct e1 risb irb) (pensionCredit pct e2 risb irb) := by
  rw [pensionCredit_unfold, pensionCredit_unfold]
  exact mul_mono_right hp
    (min_mono_right (pos_add (pos_add he1P hrP) hiP) (add_mono_left (add_mono_left h)))

/-! ## 3. Spousal component & infirm child caregiver credit (`SF-118-1-A-CARE`, `SF-118-1-B1`) -/

private theorem spousalComponent_unfold (supp bpa inc : Amount) :
    spousalComponent supp bpa inc = amountExcess (amountAdd supp bpa) inc := rfl

theorem spousalComponent_nonneg (supp bpa inc : Amount) :
    ale (Amount.ofInt 0) (spousalComponent supp bpa inc) := by
  rw [spousalComponent_unfold]
  exact excess_nonneg

theorem spousalComponent_antitone_income {supp bpa i1 i2 : Amount}
    (hsP : Pos supp) (hbP : Pos bpa) (hi1P : Pos i1) (h : ale i1 i2) :
    ale (spousalComponent supp bpa i2) (spousalComponent supp bpa i1) := by
  rw [spousalComponent_unfold, spousalComponent_unfold]
  exact excess_anti_right (pos_add hsP hbP) hi1P h

private theorem infirmChildCredit_unfold (pct cnt : Amount) :
    infirmChildCredit pct cnt = amountMul pct (amountMul (Amount.ofInt 2150) cnt) := rfl

theorem infirmChildCredit_nonneg {pct cnt : Amount}
    (hp : ale (Amount.ofInt 0) pct) (hc : ale (Amount.ofInt 0) cnt) :
    ale (Amount.ofInt 0) (infirmChildCredit pct cnt) := by
  rw [infirmChildCredit_unfold]
  exact mul_nonneg hp (mul_nonneg (ale_zero_lit (by omega)) hc)

theorem infirmChildCredit_monotone_pct {p1 p2 cnt : Amount}
    (hc : ale (Amount.ofInt 0) cnt) (h : ale p1 p2) :
    ale (infirmChildCredit p1 cnt) (infirmChildCredit p2 cnt) := by
  rw [infirmChildCredit_unfold, infirmChildCredit_unfold]
  exact mul_mono_left (mul_nonneg (ale_zero_lit (by omega)) hc) h

theorem infirmChildCredit_monotone_count {pct c1 c2 : Amount}
    (hp : ale (Amount.ofInt 0) pct) (h : ale c1 c2) :
    ale (infirmChildCredit pct c1) (infirmChildCredit pct c2) := by
  rw [infirmChildCredit_unfold, infirmChildCredit_unfold]
  exact mul_mono_right hp (mul_mono_right (ale_zero_lit (by omega)) h)

/-! ## 4. Canada caregiver credit (`SF-118-1-D`, `canadaCaregiverCredit`) -/

private theorem canadaCaregiverCredit_unfold (pct inc : Amount) :
    canadaCaregiverCredit pct inc =
      amountMul pct (amountExcess (Amount.ofInt 6883) (amountExcess inc (Amount.ofInt 16163))) := rfl

theorem canadaCaregiverCredit_nonneg {pct inc : Amount}
    (hp : ale (Amount.ofInt 0) pct) :
    ale (Amount.ofInt 0) (canadaCaregiverCredit pct inc) := by
  rw [canadaCaregiverCredit_unfold]
  exact mul_nonneg hp excess_nonneg

theorem canadaCaregiverCredit_le_cap {pct inc : Amount}
    (hp : ale (Amount.ofInt 0) pct) :
    ale (canadaCaregiverCredit pct inc) (amountMul pct (Amount.ofInt 6883)) := by
  rw [canadaCaregiverCredit_unfold]
  exact mul_mono_right hp (excess_le_left_of_nonneg (ale_zero_lit (by omega)) excess_nonneg)

theorem canadaCaregiverCredit_full_le_16163 {pct inc : Amount} (hiP : Pos inc)
    (hp : ale (Amount.ofInt 0) pct) (hle : ale inc (Amount.ofInt 16163)) :
    ale (canadaCaregiverCredit pct inc) (amountMul pct (Amount.ofInt 6883)) ∧
    ale (amountMul pct (Amount.ofInt 6883)) (canadaCaregiverCredit pct inc) := by
  rw [canadaCaregiverCredit_unfold]
  have hex := ale_of_amountEq (excess_eq_zero hle)
  have h1 : ale (amountExcess (Amount.ofInt 6883) (amountExcess inc (Amount.ofInt 16163)))
                (amountExcess (Amount.ofInt 6883) (Amount.ofInt 0)) :=
    excess_anti_right (pos_ofInt 6883) (pos_ofInt 0) hex.2
  have h2 : ale (amountExcess (Amount.ofInt 6883) (Amount.ofInt 0))
                (amountExcess (Amount.ofInt 6883) (amountExcess inc (Amount.ofInt 16163))) :=
    excess_anti_right (pos_ofInt 6883) (pos_excess hiP (pos_ofInt 16163)) hex.1
  have hz := excess_zero_right_eq (a := Amount.ofInt 6883) (ale_zero_lit (by omega))
  have hmidP : Pos (amountExcess (Amount.ofInt 6883) (Amount.ofInt 0)) :=
    pos_excess (pos_ofInt 6883) (pos_ofInt 0)
  have hb1 : ale (amountExcess (Amount.ofInt 6883) (amountExcess inc (Amount.ofInt 16163)))
                 (Amount.ofInt 6883) := ale_trans hmidP h1 hz.1
  have hb2 : ale (Amount.ofInt 6883)
                 (amountExcess (Amount.ofInt 6883) (amountExcess inc (Amount.ofInt 16163))) :=
    ale_trans hmidP hz.2 h2
  exact ⟨mul_mono_right hp hb1, mul_mono_right hp hb2⟩

theorem canadaCaregiverCredit_zero_ge_23046 {pct inc : Amount} (hpP : Pos pct)
    (hp : ale (Amount.ofInt 0) pct) (hge : ale (Amount.ofInt 23046) inc) :
    ale (canadaCaregiverCredit pct inc) (Amount.ofInt 0) ∧
    ale (Amount.ofInt 0) (canadaCaregiverCredit pct inc) := by
  rw [canadaCaregiverCredit_unfold]
  have hge6883 : ale (Amount.ofInt 6883) (amountExcess inc (Amount.ofInt 16163)) := by
    have hsub : ale (Amount.ofInt 6883) (amountSub inc (Amount.ofInt 16163)) := by
      show (6883 : Int) * ((inc.den * 1 : Nat) : Int) ≤
           (inc.num * (1 : Int) - 16163 * (inc.den : Int)) * (1 : Int)
      have h : (23046 : Int) * (inc.den : Int) ≤ inc.num * (1 : Int) := hge
      have hcast : ((inc.den * 1 : Nat) : Int) = (inc.den : Int) := by simp
      rw [hcast]
      omega
    have hle0 : amountLe (Amount.ofInt 0) (amountSub inc (Amount.ofInt 16163)) = true := by
      rw [le_iff]
      show (0 : Int) * ((inc.den * 1 : Nat) : Int) ≤
           (inc.num * (1 : Int) - 16163 * (inc.den : Int)) * (1 : Int)
      have h : (23046 : Int) * (inc.den : Int) ≤ inc.num * (1 : Int) := hge
      have hd : (0 : Int) ≤ (inc.den : Int) := Int.natCast_nonneg inc.den
      omega
    unfold amountExcess
    rw [max_eq_right_of_le hle0]
    exact hsub
  have hex0 := ale_of_amountEq (excess_eq_zero hge6883)
  have htop : ale (amountMul pct (amountExcess (Amount.ofInt 6883) (amountExcess inc (Amount.ofInt 16163))))
                  (Amount.ofInt 0) :=
    ale_trans (pos_mul hpP (pos_ofInt 0)) (mul_mono_right hp hex0.1) (ale_of_amountEq mul_zero_amountEq).1
  exact ⟨htop, mul_nonneg hp excess_nonneg⟩

theorem canadaCaregiverCredit_antitone {pct i1 i2 : Amount}
    (hi1P : Pos i1) (hi2P : Pos i2)
    (hp : ale (Amount.ofInt 0) pct) (h : ale i1 i2) :
    ale (canadaCaregiverCredit pct i2) (canadaCaregiverCredit pct i1) := by
  rw [canadaCaregiverCredit_unfold, canadaCaregiverCredit_unfold]
  exact mul_mono_right hp
    (excess_anti_right (pos_ofInt 6883) (pos_excess hi1P (pos_ofInt 16163))
      (excess_mono_left hi2P (pos_ofInt 16163) h))

/-! ## 5. Caregiver additional top-up (`SF-118-1-E`, `caregiverTopUp`) -/

private theorem caregiverTopUp_unfold (pct dAmt abAmt : Amount) :
    caregiverTopUp pct dAmt abAmt = amountMul pct (amountExcess dAmt abAmt) := rfl

theorem caregiverTopUp_nonneg {pct dAmt abAmt : Amount}
    (hp : ale (Amount.ofInt 0) pct) :
    ale (Amount.ofInt 0) (caregiverTopUp pct dAmt abAmt) := by
  rw [caregiverTopUp_unfold]
  exact mul_nonneg hp excess_nonneg

theorem caregiverTopUp_monotone_d {pct d1 d2 abAmt : Amount}
    (hd2P : Pos d2) (habP : Pos abAmt)
    (hp : ale (Amount.ofInt 0) pct) (h : ale d1 d2) :
    ale (caregiverTopUp pct d1 abAmt) (caregiverTopUp pct d2 abAmt) := by
  rw [caregiverTopUp_unfold, caregiverTopUp_unfold]
  exact mul_mono_right hp (excess_mono_left hd2P habP h)

theorem caregiverTopUp_antitone_ab {pct dAmt ab1 ab2 : Amount}
    (hdP : Pos dAmt) (hab1P : Pos ab1)
    (hp : ale (Amount.ofInt 0) pct) (h : ale ab1 ab2) :
    ale (caregiverTopUp pct dAmt ab2) (caregiverTopUp pct dAmt ab1) := by
  rw [caregiverTopUp_unfold, caregiverTopUp_unfold]
  exact mul_mono_right hp (excess_anti_right hdP hab1P h)

theorem caregiverTopUp_zero_of_le {pct dAmt abAmt : Amount} (hpP : Pos pct)
    (hp : ale (Amount.ofInt 0) pct) (hle : ale dAmt abAmt) :
    ale (caregiverTopUp pct dAmt abAmt) (Amount.ofInt 0) ∧
    ale (Amount.ofInt 0) (caregiverTopUp pct dAmt abAmt) := by
  rw [caregiverTopUp_unfold]
  have hex0 := ale_of_amountEq (excess_eq_zero hle)
  exact ⟨ale_trans (pos_mul hpP (pos_ofInt 0)) (mul_mono_right hp hex0.1) (ale_of_amountEq mul_zero_amountEq).1,
         mul_nonneg hp excess_nonneg⟩

/-! ## 6. EI, QPIP & CPP/provincial plan tax credit (`SF-118.7`, `eiCppCredit`) -/

private theorem eiCppCredit_unfold (pct ei eim qe qem qs qsm g ce cem cs csm e : Amount) :
    eiCppCredit pct ei eim qe qem qs qsm g ce cem cs csm e =
      amountMul pct
        (amountAdd
          (amountAdd
            (amountAdd (amountMin ei eim) (amountMin qe qem))
            (amountExcess (amountMin qs qsm) g))
          (amountAdd (amountMin ce cem) (amountExcess (amountMin cs csm) e))) := rfl

theorem eiCppCredit_nonneg {pct ei eim qe qem qs qsm g ce cem cs csm e : Amount}
    (heiP : Pos ei) (heimP : Pos eim) (hqeP : Pos qe) (hqemP : Pos qem)
    (hqsP : Pos qs) (hqsmP : Pos qsm) (hgP : Pos g) (hceP : Pos ce) (hcemP : Pos cem)
    (hp : ale (Amount.ofInt 0) pct)
    (hei : ale (Amount.ofInt 0) ei) (heim : ale (Amount.ofInt 0) eim)
    (hqe : ale (Amount.ofInt 0) qe) (hqem : ale (Amount.ofInt 0) qem)
    (hce : ale (Amount.ofInt 0) ce) (hcem : ale (Amount.ofInt 0) cem) :
    ale (Amount.ofInt 0) (eiCppCredit pct ei eim qe qem qs qsm g ce cem cs csm e) := by
  rw [eiCppCredit_unfold]
  have h1 := add_nonneg (pos_min heiP heimP) (min_nonneg hei heim) (min_nonneg hqe hqem)
  have h2 := add_nonneg (pos_add (pos_min heiP heimP) (pos_min hqeP hqemP))
    h1 (excess_nonneg (a := amountMin qs qsm) (b := g))
  have h3 := add_nonneg (pos_min hceP hcemP) (min_nonneg hce hcem)
    (excess_nonneg (a := amountMin cs csm) (b := e))
  have h4 := add_nonneg
    (pos_add (pos_add (pos_min heiP heimP) (pos_min hqeP hqemP))
      (pos_excess (pos_min hqsP hqsmP) hgP))
    h2 h3
  exact mul_nonneg hp h4

theorem eiCppCredit_monotone_ei {pct ei1 ei2 eim qe qem qs qsm g ce cem cs csm e : Amount}
    (hei1P : Pos ei1) (hp : ale (Amount.ofInt 0) pct) (h : ale ei1 ei2) :
    ale (eiCppCredit pct ei1 eim qe qem qs qsm g ce cem cs csm e)
        (eiCppCredit pct ei2 eim qe qem qs qsm g ce cem cs csm e) := by
  rw [eiCppCredit_unfold, eiCppCredit_unfold]
  exact mul_mono_right hp
    (add_mono_left (add_mono_left (add_mono_left (min_mono_left hei1P h))))

/-! ## 7. Adoption expense tax credit (`SF-118.01-2`, `adoptionCredit`) -/

private theorem adoptionCredit_unfold (pct exp reimb : Amount) :
    adoptionCredit pct exp reimb =
      amountMul pct (amountMin (Amount.ofInt 15000) (amountExcess exp reimb)) := rfl

theorem adoptionCredit_nonneg {pct exp reimb : Amount}
    (hp : ale (Amount.ofInt 0) pct) :
    ale (Amount.ofInt 0) (adoptionCredit pct exp reimb) := by
  rw [adoptionCredit_unfold]
  exact mul_nonneg hp (min_nonneg (ale_zero_lit (by omega)) excess_nonneg)

theorem adoptionCredit_le_cap {pct exp reimb : Amount}
    (hp : ale (Amount.ofInt 0) pct) :
    ale (adoptionCredit pct exp reimb) (amountMul pct (Amount.ofInt 15000)) := by
  rw [adoptionCredit_unfold]
  exact mul_mono_right hp min_le_left

theorem adoptionCredit_monotone_exp {pct e1 e2 reimb : Amount}
    (he1P : Pos e1) (he2P : Pos e2) (hrP : Pos reimb)
    (hp : ale (Amount.ofInt 0) pct) (h : ale e1 e2) :
    ale (adoptionCredit pct e1 reimb) (adoptionCredit pct e2 reimb) := by
  rw [adoptionCredit_unfold, adoptionCredit_unfold]
  exact mul_mono_right hp
    (min_mono_right (pos_excess he1P hrP) (excess_mono_left he2P hrP h))

theorem adoptionCredit_antitone_reimb {pct exp r1 r2 : Amount}
    (heP : Pos exp) (hr1P : Pos r1) (hr2P : Pos r2)
    (hp : ale (Amount.ofInt 0) pct) (h : ale r1 r2) :
    ale (adoptionCredit pct exp r2) (adoptionCredit pct exp r1) := by
  rw [adoptionCredit_unfold, adoptionCredit_unfold]
  exact mul_mono_right hp
    (min_mono_right (pos_excess heP hr2P) (excess_anti_right heP hr1P h))

theorem adoptionCredit_zero_of_reimb_ge {pct exp reimb : Amount}
    (hpP : Pos pct) (heP : Pos exp) (hrP : Pos reimb)
    (hp : ale (Amount.ofInt 0) pct) (hle : ale exp reimb) :
    ale (adoptionCredit pct exp reimb) (Amount.ofInt 0) ∧
    ale (Amount.ofInt 0) (adoptionCredit pct exp reimb) := by
  rw [adoptionCredit_unfold]
  have hex0 := ale_of_amountEq (excess_eq_zero hle)
  have hmin0 : ale (amountMin (Amount.ofInt 15000) (amountExcess exp reimb)) (Amount.ofInt 0) :=
    ale_trans (pos_excess heP hrP) min_le_right hex0.1
  exact ⟨ale_trans (pos_mul hpP (pos_ofInt 0)) (mul_mono_right hp hmin0) (ale_of_amountEq mul_zero_amountEq).1,
         mul_nonneg hp (min_nonneg (ale_zero_lit (by omega)) excess_nonneg)⟩

/-! ## 8. Home accessibility tax credit (`SF-118.041-3`, `homeAccessibilityCredit`) -/

private theorem homeAccessibilityCredit_unfold (pct exp : Amount) :
    homeAccessibilityCredit pct exp =
      amountMul pct (amountMin (Amount.ofInt 20000) exp) := rfl

theorem homeAccessibilityCredit_nonneg {pct exp : Amount}
    (hp : ale (Amount.ofInt 0) pct) (he : ale (Amount.ofInt 0) exp) :
    ale (Amount.ofInt 0) (homeAccessibilityCredit pct exp) := by
  rw [homeAccessibilityCredit_unfold]
  exact mul_nonneg hp (min_nonneg (ale_zero_lit (by omega)) he)

theorem homeAccessibilityCredit_le_cap {pct exp : Amount}
    (hp : ale (Amount.ofInt 0) pct) :
    ale (homeAccessibilityCredit pct exp) (amountMul pct (Amount.ofInt 20000)) := by
  rw [homeAccessibilityCredit_unfold]
  exact mul_mono_right hp min_le_left

theorem homeAccessibilityCredit_monotone {pct e1 e2 : Amount} (he1P : Pos e1)
    (hp : ale (Amount.ofInt 0) pct) (h : ale e1 e2) :
    ale (homeAccessibilityCredit pct e1) (homeAccessibilityCredit pct e2) := by
  rw [homeAccessibilityCredit_unfold, homeAccessibilityCredit_unfold]
  exact mul_mono_right hp (min_mono_right he1P h)

/-! ## 9. Spousal & tuition credit transfers (`SF-118.8`, `SF-118.81`) -/

private theorem spousalTransferCredit_unfold (tt esc tb st tac : Amount) :
    spousalTransferCredit tt esc tb st tac =
      amountExcess (amountAdd tt esc) (amountExcess tb (amountMin st tac)) := rfl

theorem spousalTransferCredit_nonneg (tt esc tb st tac : Amount) :
    ale (Amount.ofInt 0) (spousalTransferCredit tt esc tb st tac) := by
  rw [spousalTransferCredit_unfold]
  exact excess_nonneg

theorem spousalTransferCredit_le_sum {tt esc tb st tac : Amount} (httP : Pos tt)
    (htt : ale (Amount.ofInt 0) tt) (hesc : ale (Amount.ofInt 0) esc) :
    ale (spousalTransferCredit tt esc tb st tac) (amountAdd tt esc) := by
  rw [spousalTransferCredit_unfold]
  exact excess_le_left_of_nonneg (add_nonneg httP htt hesc) excess_nonneg

private theorem tuitionTransferredAmount_unfold (pct tc tac des : Amount) :
    tuitionTransferredAmount pct tc tac des =
      amountMin (amountExcess (amountMin tc (amountMul pct (Amount.ofInt 5000))) tac) des := rfl

theorem tuitionTransferredAmount_le_designated (pct tc tac des : Amount) :
    ale (tuitionTransferredAmount pct tc tac des) des := by
  rw [tuitionTransferredAmount_unfold]
  exact min_le_right

theorem tuitionTransferredAmount_le_cap {pct tc tac des : Amount}
    (hpP : Pos pct) (htcP : Pos tc) (htacP : Pos tac)
    (hp : ale (Amount.ofInt 0) pct)
    (htc : ale (Amount.ofInt 0) tc)
    (htac : ale (Amount.ofInt 0) tac) :
    ale (tuitionTransferredAmount pct tc tac des) (amountMul pct (Amount.ofInt 5000)) := by
  rw [tuitionTransferredAmount_unfold]
  have hminP : Pos (amountMin tc (amountMul pct (Amount.ofInt 5000))) :=
    pos_min htcP (pos_mul hpP (pos_ofInt 5000))
  have hmin_nn : ale (Amount.ofInt 0) (amountMin tc (amountMul pct (Amount.ofInt 5000))) :=
    min_nonneg htc (mul_nonneg hp (ale_zero_lit (by omega)))
  have h1 : ale (amountMin (amountExcess (amountMin tc (amountMul pct (Amount.ofInt 5000))) tac) des)
                (amountExcess (amountMin tc (amountMul pct (Amount.ofInt 5000))) tac) := min_le_left
  have h2 : ale (amountExcess (amountMin tc (amountMul pct (Amount.ofInt 5000))) tac)
                (amountMin tc (amountMul pct (Amount.ofInt 5000))) :=
    excess_le_left_of_nonneg hmin_nn htac
  have h3 : ale (amountMin tc (amountMul pct (Amount.ofInt 5000)))
                (amountMul pct (Amount.ofInt 5000)) := min_le_right
  exact ale_trans hminP (ale_trans (pos_excess hminP htacP) h1 h2) h3

/-! ## 10. Death benefit & s. 257 floor (`SF-248-DEATH-BENEFIT`, `SF-257`) -/

private theorem deathBenefitSpouse_unfold (rec prior : Amount) :
    deathBenefitSpouse rec prior =
      amountExcess rec (amountMin rec (amountExcess (Amount.ofInt 10000) prior)) := rfl

theorem deathBenefitSpouse_nonneg (rec prior : Amount) :
    ale (Amount.ofInt 0) (deathBenefitSpouse rec prior) := by
  rw [deathBenefitSpouse_unfold]
  exact excess_nonneg

theorem deathBenefitSpouse_le_received {rec prior : Amount}
    (hr : ale (Amount.ofInt 0) rec) :
    ale (deathBenefitSpouse rec prior) rec := by
  rw [deathBenefitSpouse_unfold]
  exact excess_le_left_of_nonneg hr (min_nonneg hr excess_nonneg)

private theorem algebraicFloor_unfold (x : Amount) :
    algebraicFloor x = amountMax (Amount.ofInt 0) x := rfl

theorem algebraicFloor_nonneg (x : Amount) :
    ale (Amount.ofInt 0) (algebraicFloor x) := by
  rw [algebraicFloor_unfold]
  unfold amountMax
  split
  · rename_i h
    exact (le_iff (a := Amount.ofInt 0) (b := x)).mp h
  · exact ale_refl _

theorem algebraicFloor_ge_input (x : Amount) :
    ale x (algebraicFloor x) := by
  rw [algebraicFloor_unfold]
  unfold amountMax
  split
  · exact ale_refl _
  · rename_i h
    have hnot : ¬ (Amount.ofInt 0).num * (x.den : Int) ≤ x.num * ((Amount.ofInt 0).den : Int) := by
      intro hle
      exact h ((le_iff (a := Amount.ofInt 0) (b := x)).mpr hle)
    show x.num * ((Amount.ofInt 0).den : Int) ≤ (Amount.ofInt 0).num * (x.den : Int)
    omega

end CaLaw.Rules.SeniorsFamiliesProperties
