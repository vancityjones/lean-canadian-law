import CaLaw.Rules.CapitalGains
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.CapitalGainsProperties: properties of the
capital-gains formulas, proved over the full input range

The combination claims made for this block's typed formulas,
each proved here for every input that is a genuine quantity
(an amount with a nonnegative value; no claim is made for
negative inputs, which the statute does not supply), using the
property layer in CaLaw.Rules.Properties:

1. The s. 40(2)(b) principal residence formula never goes
   below zero (pr_gain_floor: the s. 257 floor the encoding
   carries) and never exceeds the gain A it starts from
   (pr_gain_le_gain): the exemption only ever reduces the
   gain, whatever B/C and D are.
2. The s. 40(1)(a) gain after a reserve never exceeds the
   s. 40(1)(a)(i) amount (gain_le_disposition_gain), and the
   s. 40(1)(a)(iii) and s. 40(1.1) reserve ceilings never
   exceed the reasonable reserve (reserve_cap_le_reasonable,
   reserve_cap_child_le_reasonable).
3. The s. 46(1) personal-use property floors hold: the deemed
   adjusted cost base and the deemed proceeds are never below
   $1,000 (pup_acb_ge_floor, pup_proceeds_ge_floor).
4. The s. 41(2) listed personal property net gain never goes
   below zero (lpp_net_gain_floor), and never exceeds the
   para. (a) amount (lpp_net_gain_le_current): a carried loss
   claim can reduce the year's net gain to nil but cannot
   create a negative net gain (the subpara. (b)(iii) limit).
5. The s. 38(a) extension and s. 38(b) are floors on their
   inputs' sign: a nonnegative gain or loss yields a
   nonnegative taxable or allowable amount (tcg_nonneg,
   acl_nonneg).

6. The s. 39(1.1)(b) deemed capital gain and the s. 39(1.1)(c)
   deemed capital loss are never both positive, for any
   inputs (fx_gain_loss_exclusive): the $200 allowance sits
   on both sides, so at most one of the two can exceed it.

7. Where B/C is at least one and D is nonnegative, the
   s. 40(2)(b) gain is nil for every nonnegative A
   (pr_gain_nil_of_fraction_ge_one): the one-plus case in
   which s. 257 bites.
8. The s. 40(2)(c)(ii) farm-land election never exceeds the
   gain on the whole land, for a nonnegative year count
   (farm_land_election_le_land_gain).

## Limits recorded

These are limits of the encoding, stated in writing as
docs/rule-shape.md requires; no rule was changed to hide them.

L1. prFraction (s. 40(2)(b)). The ratio B/C is supplied to
    the formula as one exact amount, because the expression
    type has no division by a variable. The encoding therefore
    cannot check that B and C are whole counts of taxation
    years, that C is positive, or that B follows the one-plus
    rule (B is one plus the designated resident years only if
    the taxpayer was resident in Canada in the year that
    includes the acquisition date). Properties 1 and 7 hold for
    every nonnegative prFraction, so they do not depend on
    those facts, but nothing here proves B and C were counted
    right. The boundary suite and the golden cases can
    discriminate errors in prFraction only, not in B or C.
L2. s. 40(2)(c)(ii) has no floor. The text reads "less the
    total of" with no "if any", and the provision is not an
    algebraic formula within s. 257, so the formula is a bare
    subtraction (accepted by the second reading). It goes
    negative where the land gain is less than $1,000 plus
    $1,000 for each designated year:
    farm_land_election_can_be_negative shows a $500 gain with
    one year giving -$1,500. This is a finding about the text
    as encoded, recorded and not changed; no nonnegativity
    claim is made for this formula.

Every claim in items 1 to 8 is proved over the full input
range stated.

The claims are about the encoded formulas, not legal
conclusions.
-/

namespace CaLaw.Rules

open CaLaw.Rules.CapitalGains

/-- A sum of nonnegative amounts is nonnegative. -/
theorem cg_add_nonneg {a b : Amount} (ha : ale (Amount.ofInt 0) a)
    (hb : ale (Amount.ofInt 0) b) :
    ale (Amount.ofInt 0) (amountAdd a b) := by
  have ha' : 0 ≤ a.num := ale_zero_iff.mp ha
  have hb' : 0 ≤ b.num := ale_zero_iff.mp hb
  show (0 : Int) * ((amountAdd a b).den : Int)
      ≤ (amountAdd a b).num * (1 : Int)
  simp only [amountAdd]
  have h1 := Int.mul_nonneg ha' (Int.natCast_nonneg b.den)
  have h2 := Int.mul_nonneg hb' (Int.natCast_nonneg a.den)
  omega

/-- The maximum is at least its left argument. -/
theorem cg_max_ge_left {a b : Amount} : ale a (amountMax a b) := by
  by_cases h1 : amountLe a b = true
  · rw [amountMax, if_pos h1]
    exact (le_iff a b).mp h1
  · rw [amountMax, if_neg h1]
    exact ale_refl a

/-- Subtracting a nonnegative amount gives at most the
    minuend. -/
theorem cg_sub_le_left {a b : Amount} (hb : ale (Amount.ofInt 0) b) :
    ale (amountSub a b) a := by
  have hb' : 0 ≤ b.num := ale_zero_iff.mp hb
  show (amountSub a b).num * (a.den : Int)
      ≤ a.num * ((amountSub a b).den : Int)
  simp only [amountSub, natCast_mul', Int.sub_mul]
  have m := Int.mul_nonneg
    (Int.mul_nonneg hb' (Int.natCast_nonneg a.den))
    (Int.natCast_nonneg a.den)
  have e1 : a.num * (b.den : Int) * (a.den : Int)
      = a.num * ((a.den : Int) * (b.den : Int)) := by ac_rfl
  omega

/-! ## 1. Principal residence, s. 40(2)(b) -/

/-- The principal residence gain is never negative: the
    s. 257 floor carried as the formula's top-level excess. -/
theorem pr_gain_floor (a f dd : Amount) :
    ale (Amount.ofInt 0) (principalResidenceGain a f dd) :=
  excess_nonneg

/-- The principal residence gain never exceeds A, the gain
    determined without para. (b): for nonnegative A, B/C and
    D, the exemption only reduces the gain. -/
theorem pr_gain_le_gain (a f dd : Amount)
    (ha : ale (Amount.ofInt 0) a) (hf : ale (Amount.ofInt 0) f)
    (hd : ale (Amount.ofInt 0) dd) :
    ale (principalResidenceGain a f dd) a :=
  excess_le_left ha (cg_add_nonneg (mul_nonneg ha hf) hd)

/-! ## 2. Gain, reserve, s. 40(1)(a), 40(1)(a)(iii), 40(1.1) -/

/-- The gain after a reserve never exceeds the subpara. (i)
    amount, for a nonnegative reserve claimed. -/
theorem gain_le_disposition_gain (p a o r : Amount)
    (hr : ale (Amount.ofInt 0) r) :
    ale (gain p a o r) (amountExcess p (amountAdd a o)) :=
  excess_le_left excess_nonneg hr

/-- The s. 40(1)(a)(iii) ceiling never exceeds the reasonable
    reserve of clause (C). -/
theorem reserve_cap_le_reasonable (c g n : Amount) :
    ale (reserveCap c g n) c :=
  min_le_left

/-- The s. 40(1.1) ceiling never exceeds the reasonable
    reserve. -/
theorem reserve_cap_child_le_reasonable (c g n : Amount) :
    ale (reserveCapChild c g n) c :=
  min_le_left

/-! ## 3. Personal-use property, s. 46(1) -/

/-- The deemed adjusted cost base of personal-use property is
    never below $1,000. -/
theorem pup_acb_ge_floor (x : Amount) :
    ale (Amount.ofInt 1000) (pupAcb x) :=
  cg_max_ge_left

/-- The deemed proceeds of personal-use property are never
    below $1,000. -/
theorem pup_proceeds_ge_floor (x : Amount) :
    ale (Amount.ofInt 1000) (pupProceeds x) :=
  cg_max_ge_left

/-! ## 4. Listed personal property, s. 41(2) -/

/-- The net gain is never negative: the deduction is capped
    at the para. (a) amount. -/
theorem lpp_net_gain_floor (g l c : Amount) :
    ale (Amount.ofInt 0) (lppNetGain g l c) :=
  sub_nonneg_of_le min_le_right

/-- The net gain never exceeds the para. (a) amount, for a
    nonnegative loss claim. -/
theorem lpp_net_gain_le_current (g l c : Amount)
    (hc : ale (Amount.ofInt 0) c) :
    ale (lppNetGain g l c) (amountExcess g l) :=
  cg_sub_le_left (min_nonneg hc excess_nonneg)

/-! ## 5. Section 38 fractions -/

/-- A nonnegative capital gain yields a nonnegative taxable
    capital gain. -/
theorem tcg_nonneg (g : Amount) (hg : ale (Amount.ofInt 0) g) :
    ale (Amount.ofInt 0) (taxableCapitalGain g) :=
  mul_nonneg (ale_zero_iff.mpr (by decide)) hg

/-- A nonnegative capital loss yields a nonnegative allowable
    capital loss. -/
theorem acl_nonneg (l : Amount) (hl : ale (Amount.ofInt 0) l) :
    ale (Amount.ofInt 0) (allowableCapitalLoss l) :=
  mul_nonneg (ale_zero_iff.mpr (by decide)) hl

/-! ## 6. Foreign currency, s. 39(1.1) -/

/-- If the gains exceed the losses plus $200, the losses are
    at most the gains plus $200. -/
theorem fx_excl_aux {g l : Amount}
    (h : ¬ ale g (amountAdd l (Amount.ofInt 200))) :
    ale l (amountAdd g (Amount.ofInt 200)) := by
  unfold ale at h ⊢
  simp only [amountAdd, Amount.ofInt, natCast_mul', Int.add_mul] at h ⊢
  have hz := Int.mul_nonneg (Int.natCast_nonneg g.den) (Int.natCast_nonneg l.den)
  have e1 : (200 : Int) * (l.den : Int) * (g.den : Int)
      = 200 * ((g.den : Int) * (l.den : Int)) := by ac_rfl
  have e2 : (200 : Int) * (g.den : Int) * (l.den : Int)
      = 200 * ((g.den : Int) * (l.den : Int)) := by ac_rfl
  have e3 : ((1 : Nat) : Int) = 1 := rfl
  simp only [e3, Int.mul_one] at h ⊢
  omega

/-- The deemed foreign-currency capital gain and capital loss
    are never both positive: at every input, one of them is
    nil. -/
theorem fx_gain_loss_exclusive (g l : Amount) :
    ale (fxGain g l) (Amount.ofInt 0) ∨ ale (fxLoss g l) (Amount.ofInt 0) := by
  by_cases h : ale g (amountAdd l (Amount.ofInt 200))
  · exact Or.inl (ale_of_amountEq (excess_eq_zero h)).1
  · exact Or.inr (ale_of_amountEq (excess_eq_zero (fx_excl_aux h))).1

/-! ## 7. The one-plus case, s. 40(2)(b) -/

/-- Where B/C is at least one, A is at most A x B/C plus D,
    for nonnegative A and D. -/
theorem pr_gain_aux {a f dd : Amount}
    (ha : ale (Amount.ofInt 0) a) (hf : ale (Amount.ofInt 1) f)
    (hd : ale (Amount.ofInt 0) dd) :
    ale a (amountAdd (amountMul a f) dd) := by
  have ha' : 0 ≤ a.num := ale_zero_iff.mp ha
  have hd' : 0 ≤ dd.num := ale_zero_iff.mp hd
  have hf' : (1 : Int) * (f.den : Int) ≤ f.num * ((1 : Nat) : Int) := hf
  have hF : (f.den : Int) ≤ f.num := by simpa using hf'
  show a.num * ((amountAdd (amountMul a f) dd).den : Int)
      ≤ (amountAdd (amountMul a f) dd).num * (a.den : Int)
  simp only [amountAdd, amountMul, natCast_mul']
  have nn : 0 ≤ a.num * (a.den : Int) * (dd.den : Int) :=
    Int.mul_nonneg (Int.mul_nonneg ha' (Int.natCast_nonneg _)) (Int.natCast_nonneg _)
  have m1 := Int.mul_le_mul_of_nonneg_left hF nn
  have m2 : 0 ≤ dd.num * ((a.den : Int) * (f.den : Int)) * (a.den : Int) :=
    Int.mul_nonneg (Int.mul_nonneg hd'
      (Int.mul_nonneg (Int.natCast_nonneg _) (Int.natCast_nonneg _))) (Int.natCast_nonneg _)
  have e1 : a.num * ((a.den : Int) * (f.den : Int) * (dd.den : Int))
      = a.num * (a.den : Int) * (dd.den : Int) * (f.den : Int) := by ac_rfl
  have e2 : a.num * f.num * (dd.den : Int) * (a.den : Int)
      = a.num * (a.den : Int) * (dd.den : Int) * f.num := by ac_rfl
  rw [Int.add_mul, e1, e2]
  omega

/-- Where B/C is at least one (every owned year designated,
    plus the one), the principal residence gain is nil for
    every nonnegative A and D: the s. 257 floor bites. -/
theorem pr_gain_nil_of_fraction_ge_one (a f dd : Amount)
    (ha : ale (Amount.ofInt 0) a) (hf : ale (Amount.ofInt 1) f)
    (hd : ale (Amount.ofInt 0) dd) :
    ale (principalResidenceGain a f dd) (Amount.ofInt 0) :=
  (ale_of_amountEq (excess_eq_zero (pr_gain_aux ha hf hd))).1

/-! ## 8. Farm land election, s. 40(2)(c)(ii) -/

/-- The election never yields more than the gain on the whole
    land, for a nonnegative count of designated years. -/
theorem farm_land_election_le_land_gain (g n : Amount)
    (hn : ale (Amount.ofInt 0) n) :
    ale (farmLandElectionGain g n) g := by
  have h : ale (Amount.ofInt 0) (Amount.ofInt 1000) := ale_zero_iff.mpr (by decide)
  exact cg_sub_le_left (cg_add_nonneg h (mul_nonneg h hn))

/-- Limit L2, a finding: the bare subtraction of
    s. 40(2)(c)(ii) goes negative. A $500 land gain with one
    designated year gives -$1,500. -/
theorem farm_land_election_can_be_negative :
    amountEq (farmLandElectionGain (d 500) (d 1)) (d (-1500)) = true := by
  decide

end CaLaw.Rules
