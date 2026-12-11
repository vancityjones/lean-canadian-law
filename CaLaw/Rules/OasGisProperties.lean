import CaLaw.Rules.OasGis
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.OasGisProperties: Guaranteed Income Supplement properties,
proved over the full input range

Full-range properties of the typed formulas in `CaLaw.Rules.OasGis`
(Old Age Security Act, O-9, Part II ss. 10-18.2 and s. 2 `income`),
proved for all genuine quantities (`Pos`, positive denominators) using
`CaLaw.Rules.Properties`, proved constructively in the Lean 4 kernel.

Properties proved here:

1. **Post-June 2020 combined earnings exemption (`OAS-2-INCOME-B1`):**
   - Non-negative for all non-negative combined earnings (`exemption2020_nonneg`).
   - Bounded above by $10,000 for all combined earnings (`exemption2020_le_10000`).
   - Equal to combined earnings on `[0, 5000]` (`exemption2020_full_band_le_5000`).
   - Equal to $10,000 for all combined earnings `≥ 15000` (`exemption2020_capped_ge_15000`).
   - Monotone non-decreasing in combined earnings (`exemption2020_monotone`).
2. **GIS Top-up (`OAS-12.1-1A` single and `OAS-12.1-2B` dual-pensioner couple):**
   - Full `50 × sqf` for all single incomes `≤ $2,000` (`topup_single_full_le_2000`).
   - Full `35 × sqf` for all couple combined incomes `≤ $4,000` (`topup_couple_full_le_4000`).
   - Antitone (non-increasing) in income (`topup_single_antitone`, `topup_couple_antitone_inc`).
3. **April 1, 2005 base GIS (`OAS-12-1-SINGLE`, `OAS-12-1-COUPLE`) & couple floor (`OAS-12-5.1`):**
   - Non-negative over all inputs (`gis2005_single_nonneg`, `gis2005_couple_nonneg`, `gisCoupleFloor_nonneg`), reflecting the French excess floor (*"l'excédent sur"*).
   - At any identical `mbiRounded`, the single base formula is always `≥`
     the dual-pensioner couple base formula (`gis2005_single_ge_couple`).
4. **Statutory bare-subtraction finding (scope limit stated in writing):**
   - Unlike `ss. 12(1)`, `12(2)`, and `12(5.1)` (where French *"l'excédent sur"*
     enacts a floor at zero), `OAS ss. 12(5)` and `12.1(1)–(2)` write bare
     subtractions in both English and French (`"determined by the formula A × B - C/4"`).
     Consequently, their encoded `Expr` formulas are NOT bounded below by 0
     on arbitrarily large incomes (`topup_single_negative_witness` exhibits
     `inc = $10,000, sqf = 1`). No unstated floor was invented in those formulas.
-/

namespace CaLaw.Rules.OasGisProperties

open CaLaw.Rules
open CaLaw.Rules.OasGis

private theorem pos_lit {n : Int} {d : Nat} (hd : 0 < d) :
    Pos (⟨n, d⟩ : Amount) := hd

private theorem pos_ofInt (n : Int) : Pos (Amount.ofInt n) := Nat.one_pos

private theorem ale_zero_lit {n : Int} {d : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, d⟩ : Amount) := by
  show (0 : Int) * (d : Int) ≤ n * (1 : Int)
  simpa using hn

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

private theorem rate_zero_bounds {r x : Amount}
    (hr : ale (Amount.ofInt 0) r) (hrP : Pos r)
    (hx1 : ale x (Amount.ofInt 0)) (hx2 : ale (Amount.ofInt 0) x) :
    ale (amountMul r x) (Amount.ofInt 0) ∧ ale (Amount.ofInt 0) (amountMul r x) := by
  constructor
  · exact ale_trans (pos_mul hrP (pos_ofInt 0))
      (mul_mono_right hr hx1)
      (ale_of_amountEq mul_zero_amountEq).1
  · exact mul_nonneg hr hx2

private theorem sub_zero_bounds {a b : Amount}
    (haP : Pos a)
    (hb1 : ale b (Amount.ofInt 0)) (hb2 : ale (Amount.ofInt 0) b) :
    ale (amountSub a b) a ∧ ale a (amountSub a b) := by
  have h1 : ale (amountSub a b) (amountSub a (Amount.ofInt 0)) :=
    sub_anti_right hb2
  have h2 : ale (amountSub a (Amount.ofInt 0)) (amountSub a b) :=
    sub_anti_right hb1
  have hsz := ale_of_amountEq (sub_zero_right_eq (a := a))
  exact ⟨ale_trans (pos_sub haP (pos_ofInt 0)) h1 hsz.1,
         ale_trans (pos_sub haP (pos_ofInt 0)) hsz.2 h2⟩

/-! ## 1. Post-June 2020 combined earnings exemption (`OAS-2-INCOME-B1`) -/

private theorem exemption2020_unfold (c : Amount) :
    earningsExemption2020 c =
      amountAdd
        (amountMin (Amount.ofInt 5000) c)
        (amountMin (Amount.ofInt 5000)
          (amountMul ⟨1, 2⟩ (amountExcess c (Amount.ofInt 5000)))) := rfl

/-- Post-June 2020 earnings exemption is non-negative for all `c ≥ 0`. -/
theorem exemption2020_nonneg {c : Amount} (hcP : Pos c)
    (hc0 : ale (Amount.ofInt 0) c) :
    ale (Amount.ofInt 0) (earningsExemption2020 c) := by
  rw [exemption2020_unfold]
  have h1 : ale (Amount.ofInt 0) (amountMin (Amount.ofInt 5000) c) :=
    min_nonneg (ale_zero_lit (by omega)) hc0
  have h2 : ale (Amount.ofInt 0)
      (amountMin (Amount.ofInt 5000)
        (amountMul ⟨1, 2⟩ (amountExcess c (Amount.ofInt 5000)))) :=
    min_nonneg (ale_zero_lit (by omega))
      (mul_nonneg (ale_zero_lit (by omega)) excess_nonneg)
  have hmidP : Pos (amountAdd (amountMin (Amount.ofInt 5000) c) (Amount.ofInt 0)) :=
    pos_add (pos_min (pos_ofInt 5000) hcP) (pos_ofInt 0)
  have hsum := ale_trans hmidP (add_mono_left h1) (add_mono_right h2)
  exact ale_trans (pos_add (pos_ofInt 0) (pos_ofInt 0))
    (by show (0 : Int) * ((1 * 1 : Nat) : Int) ≤ (0 * 1 + 0 * 1) * (1 : Int); omega)
    hsum

/-- Post-June 2020 earnings exemption never exceeds $10,000 for any `c`. -/
theorem exemption2020_le_10000 {c : Amount} (hcP : Pos c) :
    ale (earningsExemption2020 c) (Amount.ofInt 10000) := by
  rw [exemption2020_unfold]
  have h1 : ale (amountMin (Amount.ofInt 5000) c) (Amount.ofInt 5000) := min_le_left
  have h2 : ale (amountMin (Amount.ofInt 5000)
      (amountMul ⟨1, 2⟩ (amountExcess c (Amount.ofInt 5000)))) (Amount.ofInt 5000) :=
    min_le_left
  have hmidP : Pos (amountAdd (Amount.ofInt 5000)
      (amountMin (Amount.ofInt 5000)
        (amountMul ⟨1, 2⟩ (amountExcess c (Amount.ofInt 5000))))) :=
    pos_add (pos_ofInt 5000)
      (pos_min (pos_ofInt 5000)
        (pos_mul (pos_lit (by omega)) (pos_excess hcP (pos_ofInt 5000))))
  have hsum := ale_trans hmidP (add_mono_left h1) (add_mono_right h2)
  exact ale_trans (pos_add (pos_ofInt 5000) (pos_ofInt 5000)) hsum
    (by show (5000 * 1 + 5000 * 1 : Int) * (1 : Int) ≤ 10000 * ((1 * 1 : Nat) : Int); omega)

/-- On `[0, 5000]`, the post-June 2020 earnings exemption equals `c` (100% exempt). -/
theorem exemption2020_full_band_le_5000 {c : Amount} (hcP : Pos c)
    (hle : ale c (Amount.ofInt 5000)) :
    ale (earningsExemption2020 c) c ∧ ale c (earningsExemption2020 c) := by
  rw [exemption2020_unfold]
  have ha1 : ale (amountMin (Amount.ofInt 5000) c) c := min_le_right
  have ha2 : ale c (amountMin (Amount.ofInt 5000) c) := by
    by_cases h5 : amountLe (Amount.ofInt 5000) c = true
    · rw [min_eq_left_of_le h5]; exact hle
    · rw [min_eq_right_of_not_le h5]; exact ale_refl c
  have hex := ale_of_amountEq (excess_eq_zero hle)
  have hhalf := rate_zero_bounds (r := (⟨1, 2⟩ : Amount))
    (ale_zero_lit (by omega)) (pos_lit (by omega)) hex.1 hex.2
  have hb1 : ale (amountMin (Amount.ofInt 5000)
      (amountMul ⟨1, 2⟩ (amountExcess c (Amount.ofInt 5000)))) (Amount.ofInt 0) :=
    ale_trans (pos_mul (pos_lit (n := 1) (d := 2) (by omega)) (pos_excess hcP (pos_ofInt 5000)))
      min_le_right hhalf.1
  have hb2 : ale (Amount.ofInt 0) (amountMin (Amount.ofInt 5000)
      (amountMul ⟨1, 2⟩ (amountExcess c (Amount.ofInt 5000)))) :=
    min_nonneg (ale_zero_lit (by omega)) hhalf.2
  have hzero := ale_of_amountEq (add_zero_amountEq (a := c))
  have hmP := pos_min (pos_ofInt 5000) hcP
  have hpartP := pos_min (pos_ofInt 5000)
    (pos_mul (pos_lit (n := 1) (d := 2) (by omega)) (pos_excess hcP (pos_ofInt 5000)))
  constructor
  · have step1 := ale_trans (pos_add hcP hpartP) (add_mono_left ha1) (add_mono_right hb1)
    exact ale_trans (pos_add hcP (pos_ofInt 0)) step1 hzero.1
  · have step1 := ale_trans (pos_add hmP (pos_ofInt 0)) (add_mono_left ha2) (add_mono_right hb2)
    exact ale_trans (pos_add hcP (pos_ofInt 0)) hzero.2 step1

/-- For all `c ≥ 15000`, the post-June 2020 earnings exemption reaches the $10,000 cap. -/
theorem exemption2020_capped_ge_15000 {c : Amount} (hcP : Pos c)
    (hge : ale (Amount.ofInt 15000) c) :
    ale (earningsExemption2020 c) (Amount.ofInt 10000) ∧
    ale (Amount.ofInt 10000) (earningsExemption2020 c) := by
  refine ⟨exemption2020_le_10000 hcP, ?_⟩
  rw [exemption2020_unfold]
  have hge5 : ale (Amount.ofInt 5000) c :=
    ale_trans (pos_ofInt 15000)
      (by show (5000 : Int) * 1 ≤ 15000 * 1; omega) hge
  have ha : ale (Amount.ofInt 5000) (amountMin (Amount.ofInt 5000) c) := by
    rw [min_eq_left_of_le ((le_iff _ _).mpr hge5)]
    exact ale_refl _
  have hex10 : ale (Amount.ofInt 10000) (amountExcess c (Amount.ofInt 5000)) :=
    excess_ge_lit hcP hge
  have hhalf5 : ale (Amount.ofInt 5000)
      (amountMul ⟨1, 2⟩ (amountExcess c (Amount.ofInt 5000))) := by
    have hmul := mul_mono_right (r := (⟨1, 2⟩ : Amount)) (ale_zero_lit (by omega)) hex10
    exact ale_trans (pos_mul (pos_lit (by omega)) (pos_ofInt 10000))
      (by show (5000 : Int) * ((2 * 1 : Nat) : Int) ≤ (1 * 10000) * (1 : Int); omega)
      hmul
  have hb : ale (Amount.ofInt 5000)
      (amountMin (Amount.ofInt 5000)
        (amountMul ⟨1, 2⟩ (amountExcess c (Amount.ofInt 5000)))) := by
    rw [min_eq_left_of_le ((le_iff _ _).mpr hhalf5)]
    exact ale_refl _
  have hmidP := pos_add (pos_min (pos_ofInt 5000) hcP) (pos_ofInt 5000)
  have hsum := ale_trans hmidP (add_mono_left ha) (add_mono_right hb)
  exact ale_trans (pos_add (pos_ofInt 5000) (pos_ofInt 5000))
    (by show (10000 : Int) * ((1 * 1 : Nat) : Int) ≤ (5000 * 1 + 5000 * 1) * (1 : Int); omega)
    hsum

/-- The post-June 2020 earnings exemption is monotone non-decreasing in `c`. -/
theorem exemption2020_monotone {c1 c2 : Amount} (hc1P : Pos c1) (hc2P : Pos c2)
    (hle : ale c1 c2) :
    ale (earningsExemption2020 c1) (earningsExemption2020 c2) := by
  rw [exemption2020_unfold, exemption2020_unfold]
  have h1 : ale (amountMin (Amount.ofInt 5000) c1) (amountMin (Amount.ofInt 5000) c2) :=
    min_mono_right hc1P hle
  have hex : ale (amountExcess c1 (Amount.ofInt 5000)) (amountExcess c2 (Amount.ofInt 5000)) :=
    excess_mono_left hc2P (pos_ofInt 5000) hle
  have hhalf : ale (amountMul ⟨1, 2⟩ (amountExcess c1 (Amount.ofInt 5000)))
      (amountMul ⟨1, 2⟩ (amountExcess c2 (Amount.ofInt 5000))) :=
    mul_mono_right (ale_zero_lit (by omega)) hex
  have h2 : ale
      (amountMin (Amount.ofInt 5000) (amountMul ⟨1, 2⟩ (amountExcess c1 (Amount.ofInt 5000))))
      (amountMin (Amount.ofInt 5000) (amountMul ⟨1, 2⟩ (amountExcess c2 (Amount.ofInt 5000)))) :=
    min_mono_right (pos_mul (pos_lit (by omega)) (pos_excess hc1P (pos_ofInt 5000))) hhalf
  have hmidP := pos_add (pos_min (pos_ofInt 5000) hc2P)
    (pos_min (pos_ofInt 5000) (pos_mul (pos_lit (n := 1) (d := 2) (by omega)) (pos_excess hc1P (pos_ofInt 5000))))
  exact ale_trans hmidP (add_mono_left h1) (add_mono_right h2)

/-! ## 2. GIS Top-Up (`OAS-12.1-1A` single and `OAS-12.1-2B` dual-pensioner couple) -/

private theorem topupSingle_unfold (sqf inc : Amount) :
    topupSingle sqf inc =
      amountSub
        (amountMul (Amount.ofInt 50) sqf)
        (amountMul ⟨1, 4⟩ (amountMul ⟨1, 12⟩ (amountExcess inc (Amount.ofInt 2000)))) := rfl

private theorem topupCouple_unfold (sqf inc incSpouse : Amount) :
    topupCouple sqf inc incSpouse =
      amountSub
        (amountMul (Amount.ofInt 35) sqf)
        (amountMul ⟨1, 4⟩ (amountMul ⟨1, 24⟩ (amountExcess (amountAdd inc incSpouse) (Amount.ofInt 4000)))) := rfl

/-- Single GIS top-up equals full `50 × sqf` for all base-year incomes `≤ $2,000`. -/
theorem topup_single_full_le_2000 {sqf inc : Amount} (hsqfP : Pos sqf)
    (hle : ale inc (Amount.ofInt 2000)) :
    ale (topupSingle sqf inc) (amountMul (Amount.ofInt 50) sqf) ∧
    ale (amountMul (Amount.ofInt 50) sqf) (topupSingle sqf inc) := by
  rw [topupSingle_unfold]
  have hex := ale_of_amountEq (excess_eq_zero hle)
  have hm1 := rate_zero_bounds (r := (⟨1, 12⟩ : Amount))
    (ale_zero_lit (by omega)) (pos_lit (by omega)) hex.1 hex.2
  have hm2 := rate_zero_bounds (r := (⟨1, 4⟩ : Amount))
    (ale_zero_lit (by omega)) (pos_lit (by omega)) hm1.1 hm1.2
  exact sub_zero_bounds (pos_mul (pos_ofInt 50) hsqfP) hm2.1 hm2.2

/-- Dual-pensioner couple GIS top-up equals full `35 × sqf` for all combined incomes `≤ $4,000`. -/
theorem topup_couple_full_le_4000 {sqf inc incSpouse : Amount} (hsqfP : Pos sqf)
    (hle : ale (amountAdd inc incSpouse) (Amount.ofInt 4000)) :
    ale (topupCouple sqf inc incSpouse) (amountMul (Amount.ofInt 35) sqf) ∧
    ale (amountMul (Amount.ofInt 35) sqf) (topupCouple sqf inc incSpouse) := by
  rw [topupCouple_unfold]
  have hex := ale_of_amountEq (excess_eq_zero hle)
  have hm1 := rate_zero_bounds (r := (⟨1, 24⟩ : Amount))
    (ale_zero_lit (by omega)) (pos_lit (by omega)) hex.1 hex.2
  have hm2 := rate_zero_bounds (r := (⟨1, 4⟩ : Amount))
    (ale_zero_lit (by omega)) (pos_lit (by omega)) hm1.1 hm1.2
  exact sub_zero_bounds (pos_mul (pos_ofInt 35) hsqfP) hm2.1 hm2.2

/-- Single GIS top-up is antitone (non-increasing) in base-year income. -/
theorem topup_single_antitone {sqf inc1 inc2 : Amount} (hinc2P : Pos inc2)
    (hle : ale inc1 inc2) :
    ale (topupSingle sqf inc2) (topupSingle sqf inc1) := by
  rw [topupSingle_unfold, topupSingle_unfold]
  have hex := excess_mono_left hinc2P (pos_ofInt 2000) hle
  have hm1 := mul_mono_right (r := (⟨1, 12⟩ : Amount)) (ale_zero_lit (by omega)) hex
  have hm2 := mul_mono_right (r := (⟨1, 4⟩ : Amount)) (ale_zero_lit (by omega)) hm1
  exact sub_anti_right hm2

/-- Dual-pensioner couple GIS top-up is antitone in applicant income. -/
theorem topup_couple_antitone_inc {sqf inc1 inc2 incSpouse : Amount}
    (hinc2P : Pos inc2) (hspP : Pos incSpouse) (hle : ale inc1 inc2) :
    ale (topupCouple sqf inc2 incSpouse) (topupCouple sqf inc1 incSpouse) := by
  rw [topupCouple_unfold, topupCouple_unfold]
  have hadd := add_mono_left (c := incSpouse) hle
  have hex := excess_mono_left (pos_add hinc2P hspP) (pos_ofInt 4000) hadd
  have hm1 := mul_mono_right (r := (⟨1, 24⟩ : Amount)) (ale_zero_lit (by omega)) hex
  have hm2 := mul_mono_right (r := (⟨1, 4⟩ : Amount)) (ale_zero_lit (by omega)) hm1
  exact sub_anti_right hm2

/-! ## 3. April 1, 2005 base GIS & couple combined floor (floored excess) -/

private theorem gis2005Single_unfold (mbi : Amount) :
    gis2005Single mbi = amountExcess ⟨56293, 100⟩ (amountMul ⟨1, 2⟩ mbi) := rfl

private theorem gis2005Couple_unfold (mbi : Amount) :
    gis2005Couple mbi = amountExcess ⟨36667, 100⟩ (amountMul ⟨1, 2⟩ mbi) := rfl

private theorem gisCoupleFloor_unfold (suppIfSingle otherPension otherSupp : Amount) :
    gisCoupleFloor suppIfSingle otherPension otherSupp =
      amountExcess suppIfSingle (amountAdd otherPension otherSupp) := rfl

/-- April 1, 2005 single GIS formula is non-negative for all `mbiRounded`. -/
theorem gis2005_single_nonneg (mbi : Amount) :
    ale (Amount.ofInt 0) (gis2005Single mbi) := by
  rw [gis2005Single_unfold]
  exact excess_nonneg

/-- April 1, 2005 dual-pensioner couple GIS formula is non-negative for all `mbiRounded`. -/
theorem gis2005_couple_nonneg (mbi : Amount) :
    ale (Amount.ofInt 0) (gis2005Couple mbi) := by
  rw [gis2005Couple_unfold]
  exact excess_nonneg

/-- Coupled pensioners combined-entitlement floor (`s. 12(5.1)`) is non-negative for all inputs. -/
theorem gisCoupleFloor_nonneg (suppIfSingle otherPension otherSupp : Amount) :
    ale (Amount.ofInt 0) (gisCoupleFloor suppIfSingle otherPension otherSupp) := by
  rw [gisCoupleFloor_unfold]
  exact excess_nonneg

/-- At any identical `mbiRounded`, the April 1, 2005 single GIS formula is ≥ the couple formula. -/
theorem gis2005_single_ge_couple {mbi : Amount} (hmbiP : Pos mbi) :
    ale (gis2005Couple mbi) (gis2005Single mbi) := by
  rw [gis2005Couple_unfold, gis2005Single_unfold]
  exact excess_mono_left (pos_lit (by omega)) (pos_mul (pos_lit (by omega)) hmbiP)
    (by show (36667 : Int) * 100 ≤ 56293 * 100; omega)

/-! ## 4. Scope limit witness: statutory bare subtraction is not floored at zero -/

/-- Witness that `s. 12.1(1)` encodes the statute's literal bare subtraction
    `A × B - C/4` (no `"amount, if any"` floor in EN or FR), so at `inc = $10,000`
    and `sqf = 1` the formula evaluates below 0 (`50 - 8000/48 = -350/3`). -/
theorem topup_single_negative_witness :
    amountLe (topupSingle (d 1) (d 10000)) (d 0) = true := by decide

end CaLaw.Rules.OasGisProperties
