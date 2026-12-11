import CaLaw.Rules.SredCredits
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.SredCreditsProperties: the SR&ED credits
properties, proved over the full input range

Combination claims about the encoded SR&ED formulas (Income
Tax Act ss. 37, 127, 127.1), stated in the property kinds of
CaLaw.Rules.Properties and proved for every input (amounts
with positive denominators: genuine quantities). What is
proved here is the evidence of record for those claims.

The claims, and their status:

1. Floors. The s. 127(9) investment tax credit itself and
   the s. 127.1(2) refundable credit are never negative
   (floor_itcTotal, floor_ritcAmount), and the s. 37(6.1)
   loss restriction event amount is floored by its excess
   shape (floor_lreAmount). No floor is claimed for the
   paragraph 127(9) "(a.1)" amount, for the s. 127(9)
   pool or for the s. 127.1(2.01) amount: the statute
   writes plain subtractions in (a.1) and in (2.01) and
   A + B - C for the pool, with no "amount, if any" floor
   in those provisions, and the encodings keep the plain
   subtractions. The floor for the (a.1) amount sits in
   the definition's chapeau ("the amount, if any, by
   which the total exceeds the total"), which is the
   excess typed on the definition itself and floored by
   floor_itcTotal.
2. Caps. The s. 37(1) deduction is at most the amount
   claimed and at most the pool excess (ded37_le_claim,
   ded37_le_excess). The s. 37(1.5) amount is at most the
   outside-Canada salary total and at most 10 percent of the
   Canadian salary total (amt15_le_salaryOut,
   amt15_le_ten_percent). The s. 127(13) transferred amount
   is at most each of the amount specified, the transferor's
   pool and the contract payments total (transferAmt_le_spec,
   transferAmt_le_pool, transferAmt_le_contracts). The
   s. 127.1(1) amount deemed paid is at most the refundable
   credit and at most the amount designated
   (deemedPaid_le_credit, deemedPaid_le_designated).
3. The s. 127(10.1) addition never exceeds 20 percent of
   the amount by which the pool exceeds the
   super-allowance amounts (addition101_le_rate_of_sub).
4. The expenditure limits (ss. 127(10.2), (10.6)) and the
   qualifying income limit (s. 127.1(2)) sit between zero
   and their unground maxima ($6,000,000 and $500,000), and
   fall as the capital or revenue amount rises
   (limitCCPC_bounds, limitECPC_bounds, qil_bounds,
   limitCCPC_antitone, limitECPC_antitone, qil_antitone).
5. The pool with no transfer out is the sum of its first
   two variables (poolAmount_zero_out).
6. The s. 37(9.1) specified-employee cap rises with the
   number of days (cap91_monotone_days).
7. The enhanced-rate identity: where the amount claimed
   and the expenditure limit both reach the amount by
   which the pool exceeds the super-allowance total, the
   (a.1) amount plus the s. 127(10.1) addition is
   35 percent of that amount. NOT proved here; see the
   note at the end of this file. The golden case
   fp1_total_is_35_percent in the slice checks the identity
   at the worked fact pattern, by decide.
-/

namespace CaLaw.Rules

open CaLaw.Rules.SredCredits

/-- Positivity of a literal amount's denominator. -/
theorem sred_pos_lit {n : Int} {d : Nat} (hd : 0 < d) :
    Pos (⟨n, d⟩ : Amount) := hd

/-- A literal amount with a nonnegative numerator is
    nonnegative in the order. -/
theorem sred_ale_zero_lit {n : Int} {d : Nat} (hn : 0 ≤ n) :
    ale (Amount.ofInt 0) (⟨n, d⟩ : Amount) := by
  show (0 : Int) * (d : Int) ≤ n * (1 : Int)
  simpa using hn

/-- The grind rates are nonnegative. -/
theorem sred_r10_nonneg :
    ale (Amount.ofInt 0) (⟨1, 10⟩ : Amount) :=
  sred_ale_zero_lit (by omega)

theorem sred_r120_nonneg :
    ale (Amount.ofInt 0) (⟨1, 120⟩ : Amount) :=
  sred_ale_zero_lit (by omega)

/-- Addition of two nonnegative amounts is nonnegative. -/
theorem sred_add_nonneg {a b : Amount}
    (ha : ale (Amount.ofInt 0) a) (hb : ale (Amount.ofInt 0) b) :
    ale (Amount.ofInt 0) (amountAdd a b) := by
  have ha' : 0 ≤ a.num := ale_zero_iff.mp ha
  have hb' : 0 ≤ b.num := ale_zero_iff.mp hb
  show (0 : Int) * ((amountAdd a b).den : Int)
    ≤ (amountAdd a b).num * (1 : Int)
  simp only [amountAdd, natCast_mul']
  have h1 : (0 : Int) ≤ a.num * (b.den : Int) :=
    Int.mul_nonneg ha' (Int.natCast_nonneg _)
  have h2 : (0 : Int) ≤ b.num * (a.den : Int) :=
    Int.mul_nonneg hb' (Int.natCast_nonneg _)
  omega

/-- A plain subtraction is at most its left argument when
    the subtrahend is nonnegative. -/
theorem sred_sub_le_left {a b : Amount}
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

theorem ded37_eq (claim incl red : Amount) :
    ded37 claim incl red =
      amountMin claim (amountExcess incl red) := rfl

theorem amt15_eq (salaryOut salaryCan : Amount) :
    amt15 salaryOut salaryCan =
      amountMin salaryOut (amountMul ⟨10, 100⟩ salaryCan) := rfl

theorem lreAmount_eq (i1 i2 b : Amount) :
    lreAmount i1 i2 b =
      amountExcess (amountExcess i1 i2) b := rfl

theorem cap93_eq (ympe days : Amount) :
    cap93 ympe days =
      amountMul (amountMul ⟨5, 1⟩ ympe)
        (amountMul ⟨1, 365⟩ (amountMin ⟨365, 1⟩ days)) := rfl

theorem itcTotal_eq (earnTotal consumeTotal : Amount) :
    itcTotal earnTotal consumeTotal =
      amountExcess earnTotal consumeTotal := rfl

theorem ded5_eq (credit tax : Amount) :
    ded5 credit tax = amountMin credit tax := rfl

theorem coopCap_eq (credit dedB dedC : Amount) :
    coopCap credit dedB dedC =
      amountExcess credit (amountAdd dedB dedC) := rfl

theorem add27_eq (e27 f27 : Amount) :
    add27 e27 f27 = amountMin e27 f27 := rfl

theorem add29_eq (e29 a29 b29 c29 : Amount) :
    add29 e29 a29 b29 c29 =
      amountMin e29 (amountSub (amountMul a29 b29) c29) := rfl

theorem add34_eq (c34 d34 : Amount) :
    add34 c34 d34 = amountMin c34 d34 := rfl

theorem cap91_eq (ympe days : Amount) :
    cap91 ympe days =
      amountMul (amountMul ⟨5, 1⟩ ympe)
        (amountMul ⟨1, 365⟩ days) := rfl

theorem poolAmount_eq (a b c : Amount) :
    poolAmount a b c = amountSub (amountAdd a b) c := rfl

theorem sabAmount_eq (a b c : Amount) :
    sabAmount a b c = amountMul (amountSub a b) c := rfl

theorem itcA1_eq (pool super : Amount) :
    itcA1 pool super =
      amountMul ⟨15, 100⟩ (amountSub pool super) := rfl

theorem addition101_eq (claim pool super limit : Amount) :
    addition101 claim pool super limit =
      amountMul ⟨20, 100⟩
        (amountMin (amountMin claim (amountSub pool super))
          limit) := rfl

theorem limitCCPC_eq (tcec : Amount) :
    limitCCPC tcec =
      amountMul ⟨1, 10⟩
        (amountSub ⟨60000000, 1⟩
          (amountMin ⟨60000000, 1⟩
            (amountExcess tcec ⟨15000000, 1⟩))) := rfl

theorem limitECPC_eq (avgrev : Amount) :
    limitECPC avgrev =
      amountMul ⟨1, 10⟩
        (amountSub ⟨60000000, 1⟩
          (amountMin ⟨60000000, 1⟩
            (amountExcess avgrev ⟨15000000, 1⟩))) := rfl

theorem qilAmount_eq (tcap : Amount) :
    qilAmount tcap =
      amountMul ⟨1, 120⟩
        (amountSub ⟨60000000, 1⟩
          (amountMin ⟨60000000, 1⟩
            (amountExcess tcap ⟨15000000, 1⟩))) := rfl

theorem transferAmt_eq (spec pool contracts : Amount) :
    transferAmt spec pool contracts =
      amountMin (amountMin spec pool) contracts := rfl

theorem ritcAmount_eq (w x y z : Amount) :
    ritcAmount w x y z =
      amountAdd (amountMul ⟨40, 100⟩ (amountExcess w x))
        (amountExcess y z) := rfl

theorem ritc201_eq (w x y z : Amount) :
    ritc201 w x y z =
      amountAdd (amountMul ⟨40, 100⟩ (amountSub w x))
        (amountSub y z) := rfl

theorem deemedPaid_eq (ritc desig : Amount) :
    deemedPaid ritc desig = amountMin ritc desig := rfl

/-! ## Floors -/

/-- The investment tax credit is an excess of the earning
    total over the consuming total, so it is never
    negative. No floor is proved for the paragraph (a.1)
    amount on its own: the paragraph states a plain
    subtraction, and its floor is this one, in the
    definition's chapeau. -/
theorem floor_itcTotal (earnTotal consumeTotal : Amount) :
    ale (Amount.ofInt 0) (itcTotal earnTotal consumeTotal) := by
  rw [itcTotal_eq]
  exact excess_nonneg

/-- The s. 127(6) cooperative-corporation cap is an
    excess, so it is never negative. -/
theorem floor_coopCap (credit dedB dedC : Amount) :
    ale (Amount.ofInt 0) (coopCap credit dedB dedC) := by
  rw [coopCap_eq]
  exact excess_nonneg

/-- The s. 127.1(2) refundable credit is a sum of a rate
    times an excess and an excess, so it is never
    negative. -/
theorem floor_ritcAmount (w x y z : Amount) :
    ale (Amount.ofInt 0) (ritcAmount w x y z) := by
  rw [ritcAmount_eq]
  exact sred_add_nonneg
    (mul_nonneg (sred_ale_zero_lit (by omega)) excess_nonneg)
    excess_nonneg

/-- The s. 37(6.1) amount is an excess of an excess,
    floored at zero. -/
theorem floor_lreAmount (i2 b : Amount) :
    Floor (fun i1 => lreAmount i1 i2 b) :=
  fun i1 => by
    dsimp only
    rw [lreAmount_eq]
    exact excess_nonneg

/-! ## Caps from the lesser-of formulas -/

theorem ded37_le_claim (claim incl red : Amount) :
    ale (ded37 claim incl red) claim := by
  rw [ded37_eq]
  exact min_le_left

theorem ded37_le_excess (claim incl red : Amount) :
    ale (ded37 claim incl red) (amountExcess incl red) := by
  rw [ded37_eq]
  exact min_le_right

theorem amt15_le_salaryOut (salaryOut salaryCan : Amount) :
    ale (amt15 salaryOut salaryCan) salaryOut := by
  rw [amt15_eq]
  exact min_le_left

theorem amt15_le_ten_percent (salaryOut salaryCan : Amount) :
    ale (amt15 salaryOut salaryCan)
      (amountMul ⟨10, 100⟩ salaryCan) := by
  rw [amt15_eq]
  exact min_le_right

theorem transferAmt_le_spec (spec pool contracts : Amount)
    (hs : Pos spec) (hp : Pos pool) :
    ale (transferAmt spec pool contracts) spec := by
  rw [transferAmt_eq]
  exact ale_trans (pos_min hs hp) min_le_left min_le_left

theorem transferAmt_le_pool (spec pool contracts : Amount)
    (hs : Pos spec) (hp : Pos pool) :
    ale (transferAmt spec pool contracts) pool := by
  rw [transferAmt_eq]
  exact ale_trans (pos_min hs hp) min_le_left min_le_right

theorem transferAmt_le_contracts (spec pool contracts : Amount) :
    ale (transferAmt spec pool contracts) contracts := by
  rw [transferAmt_eq]
  exact min_le_right

theorem deemedPaid_le_credit (ritc desig : Amount) :
    ale (deemedPaid ritc desig) ritc := by
  rw [deemedPaid_eq]
  exact min_le_left

theorem deemedPaid_le_designated (ritc desig : Amount) :
    ale (deemedPaid ritc desig) desig := by
  rw [deemedPaid_eq]
  exact min_le_right

theorem ded5_le_credit (credit tax : Amount) :
    ale (ded5 credit tax) credit := by
  rw [ded5_eq]
  exact min_le_left

theorem ded5_le_tax (credit tax : Amount) :
    ale (ded5 credit tax) tax := by
  rw [ded5_eq]
  exact min_le_right

theorem add27_le_e (e27 f27 : Amount) :
    ale (add27 e27 f27) e27 := by
  rw [add27_eq]
  exact min_le_left

theorem add27_le_f (e27 f27 : Amount) :
    ale (add27 e27 f27) f27 := by
  rw [add27_eq]
  exact min_le_right

theorem add34_le_c (c34 d34 : Amount) :
    ale (add34 c34 d34) c34 := by
  rw [add34_eq]
  exact min_le_left

theorem add34_le_d (c34 d34 : Amount) :
    ale (add34 c34 d34) d34 := by
  rw [add34_eq]
  exact min_le_right

theorem add29_le_e (e29 a29 b29 c29 : Amount) :
    ale (add29 e29 a29 b29 c29) e29 := by
  rw [add29_eq]
  exact min_le_left

/-! ## The s. 127(10.1) addition bound -/

/-- The addition is 20 percent of the least of three
    amounts, one of which is the amount by which the pool
    exceeds the super-allowance amounts, so it never
    exceeds 20 percent of that amount. -/
theorem addition101_le_rate_of_sub
    (claim pool super limit : Amount)
    (hc : Pos claim) (hp : Pos pool) (hs : Pos super) :
    ale (addition101 claim pool super limit)
      (amountMul ⟨20, 100⟩ (amountSub pool super)) := by
  rw [addition101_eq]
  exact mul_mono_right (sred_ale_zero_lit (by omega))
    (ale_trans (pos_min hc (pos_sub hp hs))
      min_le_left min_le_right)

/-! ## The grind formulas: bounds and antitonicity

The expenditure limits and the qualifying income limit
share one sub-term: $60,000,000 less the lesser of
$60,000,000 and the excess of the capital or revenue
amount over $15,000,000. The sub-term sits between zero
and $60,000,000 and falls as its input rises. -/

theorem grind_sub_nonneg (t : Amount) :
    ale (Amount.ofInt 0)
      (amountSub ⟨60000000, 1⟩
        (amountMin ⟨60000000, 1⟩
          (amountExcess t ⟨15000000, 1⟩))) :=
  sub_nonneg_of_le min_le_left

theorem grind_sub_le (t : Amount) :
    ale (amountSub ⟨60000000, 1⟩
        (amountMin ⟨60000000, 1⟩
          (amountExcess t ⟨15000000, 1⟩)))
      ⟨60000000, 1⟩ :=
  sred_sub_le_left (min_nonneg (sred_ale_zero_lit (by omega))
    excess_nonneg)

theorem grind_sub_antitone (x y : Amount)
    (hx : Pos x) (hy : Pos y) (h : ale x y) :
    ale (amountSub ⟨60000000, 1⟩
        (amountMin ⟨60000000, 1⟩
          (amountExcess y ⟨15000000, 1⟩)))
      (amountSub ⟨60000000, 1⟩
        (amountMin ⟨60000000, 1⟩
          (amountExcess x ⟨15000000, 1⟩))) :=
  sub_anti_right
    (min_mono_right (pos_excess hx (sred_pos_lit Nat.one_pos))
      (excess_mono_left hy (sred_pos_lit Nat.one_pos) h))

theorem limitCCPC_bounds (tcec : Amount) :
    ale (Amount.ofInt 0) (limitCCPC tcec) ∧
    ale (limitCCPC tcec) ⟨6000000, 1⟩ := by
  rw [limitCCPC_eq]
  constructor
  · exact mul_nonneg sred_r10_nonneg
      (grind_sub_nonneg tcec)
  · have h1 := mul_mono_right sred_r10_nonneg
      (grind_sub_le tcec)
    have h2 : amountEq (amountMul ⟨1, 10⟩ ⟨60000000, 1⟩)
        ⟨6000000, 1⟩ = true := by decide
    exact ale_trans
      (pos_mul (sred_pos_lit (show (0 : Nat) < 10 by omega))
        (sred_pos_lit Nat.one_pos))
      h1 (ale_of_amountEq h2).1

theorem limitECPC_bounds (avgrev : Amount) :
    ale (Amount.ofInt 0) (limitECPC avgrev) ∧
    ale (limitECPC avgrev) ⟨6000000, 1⟩ := by
  rw [limitECPC_eq]
  constructor
  · exact mul_nonneg sred_r10_nonneg
      (grind_sub_nonneg avgrev)
  · have h1 := mul_mono_right sred_r10_nonneg
      (grind_sub_le avgrev)
    have h2 : amountEq (amountMul ⟨1, 10⟩ ⟨60000000, 1⟩)
        ⟨6000000, 1⟩ = true := by decide
    exact ale_trans
      (pos_mul (sred_pos_lit (show (0 : Nat) < 10 by omega))
        (sred_pos_lit Nat.one_pos))
      h1 (ale_of_amountEq h2).1

theorem qil_bounds (tcap : Amount) :
    ale (Amount.ofInt 0) (qilAmount tcap) ∧
    ale (qilAmount tcap) ⟨500000, 1⟩ := by
  rw [qilAmount_eq]
  constructor
  · exact mul_nonneg sred_r120_nonneg
      (grind_sub_nonneg tcap)
  · have h1 := mul_mono_right sred_r120_nonneg
      (grind_sub_le tcap)
    have h2 : amountEq (amountMul ⟨1, 120⟩ ⟨60000000, 1⟩)
        ⟨500000, 1⟩ = true := by decide
    exact ale_trans
      (pos_mul (sred_pos_lit (show (0 : Nat) < 120 by omega))
        (sred_pos_lit Nat.one_pos))
      h1 (ale_of_amountEq h2).1

theorem limitCCPC_antitone : Antitone limitCCPC :=
  fun x y hx hy h => by
    rw [limitCCPC_eq, limitCCPC_eq]
    exact mul_mono_right (sred_ale_zero_lit (by omega))
      (grind_sub_antitone x y hx hy h)

theorem limitECPC_antitone : Antitone limitECPC :=
  fun x y hx hy h => by
    rw [limitECPC_eq, limitECPC_eq]
    exact mul_mono_right (sred_ale_zero_lit (by omega))
      (grind_sub_antitone x y hx hy h)

theorem qil_antitone : Antitone qilAmount :=
  fun x y hx hy h => by
    rw [qilAmount_eq, qilAmount_eq]
    exact mul_mono_right (sred_ale_zero_lit (by omega))
      (grind_sub_antitone x y hx hy h)

/-! ## The pool with no transfer out -/

/-- With C = 0 the pool is A + B: subtracting zero changes
    nothing, as amount equality. -/
theorem poolAmount_zero_out (a b : Amount) :
    amountEq (poolAmount a b (Amount.ofInt 0))
      (amountAdd a b) = true := by
  rw [poolAmount_eq, amountEq_iff]
  have hcast : ((1 : Nat) : Int) = 1 := rfl
  simp only [amountSub, amountAdd, Amount.ofInt, natCast_mul',
    hcast, Int.mul_one, Int.zero_mul, Int.sub_zero]

/-! ## The s. 37(9.1) cap rises with the days -/

theorem cap91_monotone_days (ympe : Amount)
    (hympe0 : ale (Amount.ofInt 0) ympe) :
    Monotone (fun days => cap91 ympe days) :=
  fun x y _hx _hy h => by
    dsimp only
    rw [cap91_eq, cap91_eq]
    exact mul_mono_right
      (mul_nonneg (sred_ale_zero_lit (by omega)) hympe0)
      (mul_mono_right (sred_ale_zero_lit (by omega)) h)

/-! ## The one claim that does not lift: the 35 percent
    identity

Where the amount claimed under s. 127(10.1) and the
expenditure limit both reach the amount by which the
pool exceeds the super-allowance amounts, the addition
is 20 percent of that amount, and the (a.1) amount is
15 percent of it, so together they are 35 percent of
it: the enhanced rate.
The pointwise identity is checked in the slice at the
worked fact pattern (fp1_total_is_35_percent, by decide:
129,000 + 172,000 = 301,000 = 35 percent of 860,000).

The full-range proof stops at amount algebra the current
lemma kit does not carry: it needs the least-of term in
the addition to be replaced by the pool amount under the two
reach hypotheses (an amountEq congruence for amountMin
under two-sided order equality), and then distributivity
of amountMul over amountAdd on a common factor, as
amountEq. Neither lemma is in CaLaw.Rules.Properties.
The claim is therefore recorded as a limit, with the
golden point as its evidence, and is not stated as a
theorem here. -/

end CaLaw.Rules
