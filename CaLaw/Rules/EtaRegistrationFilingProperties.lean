import CaLaw.Rules.EtaRegistrationFiling
import CaLaw.Rules.Properties

/-!
# CaLaw.Rules.EtaRegistrationFilingProperties: GST/HST registration, small-supplier,
net tax, remittance/refund, and threshold properties proved over the full input range

Full-range constructive Lean 4 kernel proofs over the typed formulas in
`CaLaw.Rules.EtaRegistrationFiling` (Excise Tax Act, E-15, block
`eta-registration-filing`: `ss. 148, 148.1, 225, 228, 240, 249`), using
`CaLaw.Rules.Properties`.

Properties proved here:

1. **Small supplier thresholds (`RF-148-1`, `RF-148-1-PSB`, `RF-148-2`, `RF-148-2-PSB`):**
   - General `$30,000 + prizes` and PSB `$50,000 + prizes` are non-negative,
     monotone in gaming prizes, strictly ordered (`general ≤ PSB` for all prizes),
     and identical between 4-quarter and 1-quarter thresholds for equal prizes.
2. **Charity / public institution gross revenue (`RF-148.1-1`, `charityGrossRevenue`):**
   - Always non-negative (`charityGrossRevenue_nonneg`), monotone in gifts
     (`charityGrossRevenue_monotone_gifts`), and antitone in capital losses
     (`charityGrossRevenue_antitone_losses`).
3. **Net tax (`RF-225-1`, `netTax`):**
   - Bare subtraction `A - B` admits negative values (net tax refunds under
     `s. 228(3)`), witnessed constructively (`netTax_bare_sub_negative_witness`).
   - Monotone in tax collectible/collected (`netTax_monotone_tax`) and antitone
     in ITCs claimed (`netTax_antitone_itc`).
4. **Bankruptcy pre-appointment ITC cap (`RF-225-6A`, `bankruptcyPreItcCap`):**
   - Non-negative (`bankruptcyPreItcCap_nonneg`) and monotone in all terms
     (`bankruptcyPreItcCap_monotone_pre`, `bankruptcyPreItcCap_monotone_remit`,
     `bankruptcyPreItcCap_monotone_pen`).
5. **SLFI interim refund excess repayment & final refund (`RF-228-2.3D-i`, `RF-228-3A`):**
   - Both are always non-negative (`slfiExcessInterimRefund_nonneg`,
     `slfiFinalNetTaxRefund_nonneg`), zero whenever the second argument dominates
     the first (`slfiExcessInterimRefund_zero_of_le`,
     `slfiFinalNetTaxRefund_zero_of_le`), and bounded by their first argument for
     non-negative inputs (`slfiFinalNetTaxRefund_le_abs`).
6. **Refund/rebate set-off against remittance (`RF-228-6`, `remittanceSetOff`):**
   - Non-negative (`remittanceSetOff_nonneg`), bounded above by both
     `remittanceAmount` (`remittanceSetOff_le_remittance`) and `refundOrRebate`
     (`remittanceSetOff_le_refund`), and monotone in both arguments
     (`remittanceSetOff_monotone_remit`, `remittanceSetOff_monotone_refund`).
7. **Ministerial security shortfall cap (`RF-240-7`, `securityShortfallCap`):**
   - Non-negative (`securityShortfallCap_nonneg`), bounded above by
     `satisfactorySecurity` (`securityShortfallCap_le_satisfactory`), zero when
     maintained security covers satisfactory security (`securityShortfallCap_zero_of_le`),
     and antitone in maintained security (`securityShortfallCap_antitone_maintained`).
8. **Annual and quarterly threshold amounts (`RF-249-1`, `RF-249-2`):**
   - `annualThresholdAmount` is non-negative (`annualThresholdAmount_nonneg`) and
     monotone in person base consideration (`annualThresholdAmount_monotone_person`)
     and associates' annualized total (`annualThresholdAmount_monotone_assoc`).
   - `quarterlyThresholdAmount` is non-negative (`quarterlyThresholdAmount_nonneg`)
     and monotone in both terms (`quarterlyThresholdAmount_monotone_person`,
     `quarterlyThresholdAmount_monotone_assoc`).
-/

namespace CaLaw.Rules.EtaRegistrationFilingProperties

open CaLaw.Rules
open CaLaw.Rules.EtaRegistrationFiling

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

/-! ## 1. Small supplier thresholds (`RF-148-1`, `RF-148-1-PSB`, `RF-148-2`, `RF-148-2-PSB`) -/

private theorem smallSupplierLimit4Q_unfold (prizes : Amount) :
    smallSupplierLimit4Q prizes = amountAdd (Amount.ofInt 30000) prizes := rfl

private theorem smallSupplierLimit4QPsb_unfold (prizes : Amount) :
    smallSupplierLimit4QPsb prizes = amountAdd (Amount.ofInt 50000) prizes := rfl

theorem smallSupplierLimit4Q_nonneg {prizes : Amount} (hp : ale (Amount.ofInt 0) prizes) :
    ale (Amount.ofInt 0) (smallSupplierLimit4Q prizes) := by
  rw [smallSupplierLimit4Q_unfold]
  exact add_nonneg (pos_ofInt 30000) (ale_zero_lit (by omega)) hp

theorem smallSupplierLimit4QPsb_nonneg {prizes : Amount} (hp : ale (Amount.ofInt 0) prizes) :
    ale (Amount.ofInt 0) (smallSupplierLimit4QPsb prizes) := by
  rw [smallSupplierLimit4QPsb_unfold]
  exact add_nonneg (pos_ofInt 50000) (ale_zero_lit (by omega)) hp

theorem smallSupplierLimit4Q_monotone_prizes {p1 p2 : Amount} (h : ale p1 p2) :
    ale (smallSupplierLimit4Q p1) (smallSupplierLimit4Q p2) := by
  rw [smallSupplierLimit4Q_unfold, smallSupplierLimit4Q_unfold]
  exact add_mono_right h

theorem smallSupplierLimit4Q_le_psb (prizes : Amount) :
    ale (smallSupplierLimit4Q prizes) (smallSupplierLimit4QPsb prizes) := by
  rw [smallSupplierLimit4Q_unfold, smallSupplierLimit4QPsb_unfold]
  exact add_mono_left (by show (30000 : Int) * (1 : Int) ≤ (50000 : Int) * (1 : Int); omega)

theorem smallSupplierLimit1Q_eq_4Q (prizes : Amount) :
    smallSupplierLimit1Q prizes = smallSupplierLimit4Q prizes := rfl

theorem smallSupplierLimit1QPsb_eq_4QPsb (prizes : Amount) :
    smallSupplierLimit1QPsb prizes = smallSupplierLimit4QPsb prizes := rfl

/-! ## 2. Charity gross revenue (`RF-148.1-1`, `charityGrossRevenue`) -/

private theorem charityGrossRevenue_unfold (g gr rev cg oth loss : Amount) :
    charityGrossRevenue g gr rev cg oth loss =
      amountExcess (amountAdd (amountAdd (amountAdd (amountAdd g gr) rev) cg) oth) loss := rfl

theorem charityGrossRevenue_nonneg (g gr rev cg oth loss : Amount) :
    ale (Amount.ofInt 0) (charityGrossRevenue g gr rev cg oth loss) := by
  rw [charityGrossRevenue_unfold]
  exact excess_nonneg

theorem charityGrossRevenue_monotone_gifts {g1 g2 gr rev cg oth loss : Amount}
    (hg2P : Pos g2) (hgrP : Pos gr) (hrP : Pos rev) (hcgP : Pos cg) (hoP : Pos oth) (hlP : Pos loss)
    (h : ale g1 g2) :
    ale (charityGrossRevenue g1 gr rev cg oth loss)
        (charityGrossRevenue g2 gr rev cg oth loss) := by
  rw [charityGrossRevenue_unfold, charityGrossRevenue_unfold]
  exact excess_mono_left (pos_add (pos_add (pos_add (pos_add hg2P hgrP) hrP) hcgP) hoP) hlP
    (add_mono_left (add_mono_left (add_mono_left (add_mono_left h))))

theorem charityGrossRevenue_antitone_losses {g gr rev cg oth l1 l2 : Amount}
    (hgP : Pos g) (hgrP : Pos gr) (hrP : Pos rev) (hcgP : Pos cg) (hoP : Pos oth) (hl1P : Pos l1)
    (h : ale l1 l2) :
    ale (charityGrossRevenue g gr rev cg oth l2)
        (charityGrossRevenue g gr rev cg oth l1) := by
  rw [charityGrossRevenue_unfold, charityGrossRevenue_unfold]
  exact excess_anti_right (pos_add (pos_add (pos_add (pos_add hgP hgrP) hrP) hcgP) hoP) hl1P h

/-! ## 3. Net tax (`RF-225-1`, `netTax`) -/

private theorem netTax_unfold (t a itc d : Amount) :
    netTax t a itc d = amountSub (amountAdd t a) (amountAdd itc d) := rfl

/-- Witness that s. 225(1) net tax is an unfloored bare subtraction and can be
    strictly negative (generating a net tax refund under s. 228(3)). -/
theorem netTax_bare_sub_negative_witness :
    amountEq (netTax (Amount.ofInt 1000) (Amount.ofInt 0) (Amount.ofInt 2500) (Amount.ofInt 0))
             (Amount.ofInt (-1500)) = true := by decide

theorem netTax_monotone_tax {t1 t2 a itc d : Amount} (h : ale t1 t2) :
    ale (netTax t1 a itc d) (netTax t2 a itc d) := by
  rw [netTax_unfold, netTax_unfold]
  exact sub_mono_left (add_mono_left h)

theorem netTax_antitone_itc {t a i1 i2 d : Amount} (h : ale i1 i2) :
    ale (netTax t a i2 d) (netTax t a i1 d) := by
  rw [netTax_unfold, netTax_unfold]
  exact sub_anti_right (add_mono_left h)

/-! ## 4. Bankruptcy pre-appointment ITC cap (`RF-225-6A`) -/

private theorem bankruptcyPreItcCap_unfold (pre rem pen : Amount) :
    bankruptcyPreItcCap pre rem pen = amountAdd pre (amountAdd rem pen) := rfl

theorem bankruptcyPreItcCap_nonneg {pre rem pen : Amount} (hpreP : Pos pre) (hremP : Pos rem)
    (hpre : ale (Amount.ofInt 0) pre) (hrem : ale (Amount.ofInt 0) rem) (hpen : ale (Amount.ofInt 0) pen) :
    ale (Amount.ofInt 0) (bankruptcyPreItcCap pre rem pen) := by
  rw [bankruptcyPreItcCap_unfold]
  exact add_nonneg hpreP hpre (add_nonneg hremP hrem hpen)

theorem bankruptcyPreItcCap_monotone_pre {p1 p2 rem pen : Amount} (h : ale p1 p2) :
    ale (bankruptcyPreItcCap p1 rem pen) (bankruptcyPreItcCap p2 rem pen) := by
  rw [bankruptcyPreItcCap_unfold, bankruptcyPreItcCap_unfold]
  exact add_mono_left h

theorem bankruptcyPreItcCap_monotone_remit {pre r1 r2 pen : Amount} (h : ale r1 r2) :
    ale (bankruptcyPreItcCap pre r1 pen) (bankruptcyPreItcCap pre r2 pen) := by
  rw [bankruptcyPreItcCap_unfold, bankruptcyPreItcCap_unfold]
  exact add_mono_right (add_mono_left h)

theorem bankruptcyPreItcCap_monotone_pen {pre rem q1 q2 : Amount} (h : ale q1 q2) :
    ale (bankruptcyPreItcCap pre rem q1) (bankruptcyPreItcCap pre rem q2) := by
  rw [bankruptcyPreItcCap_unfold, bankruptcyPreItcCap_unfold]
  exact add_mono_right (add_mono_right h)

/-! ## 5. SLFI interim refund repayment & final refund (`RF-228-2.3D-i`, `RF-228-3A`) -/

private theorem slfiExcessInterimRefund_unfold (interim absNeg : Amount) :
    slfiExcessInterimRefund interim absNeg = amountExcess interim absNeg := rfl

theorem slfiExcessInterimRefund_nonneg (interim absNeg : Amount) :
    ale (Amount.ofInt 0) (slfiExcessInterimRefund interim absNeg) := by
  rw [slfiExcessInterimRefund_unfold]
  exact excess_nonneg

theorem slfiExcessInterimRefund_zero_of_le {interim absNeg : Amount} (h : ale interim absNeg) :
    amountEq (slfiExcessInterimRefund interim absNeg) (Amount.ofInt 0) = true := by
  rw [slfiExcessInterimRefund_unfold]
  exact excess_eq_zero h

private theorem slfiFinalNetTaxRefund_unfold (absNet interim : Amount) :
    slfiFinalNetTaxRefund absNet interim = amountExcess absNet interim := rfl

theorem slfiFinalNetTaxRefund_nonneg (absNet interim : Amount) :
    ale (Amount.ofInt 0) (slfiFinalNetTaxRefund absNet interim) := by
  rw [slfiFinalNetTaxRefund_unfold]
  exact excess_nonneg

theorem slfiFinalNetTaxRefund_zero_of_le {absNet interim : Amount} (h : ale absNet interim) :
    amountEq (slfiFinalNetTaxRefund absNet interim) (Amount.ofInt 0) = true := by
  rw [slfiFinalNetTaxRefund_unfold]
  exact excess_eq_zero h

theorem slfiFinalNetTaxRefund_le_abs {absNet interim : Amount}
    (ha : ale (Amount.ofInt 0) absNet) (hi : ale (Amount.ofInt 0) interim) :
    ale (slfiFinalNetTaxRefund absNet interim) absNet := by
  rw [slfiFinalNetTaxRefund_unfold]
  exact excess_le_left_of_nonneg ha hi

/-! ## 6. Refund/rebate set-off (`RF-228-6`, `remittanceSetOff`) -/

private theorem remittanceSetOff_unfold (rem ref : Amount) :
    remittanceSetOff rem ref = amountMin rem ref := rfl

theorem remittanceSetOff_nonneg {rem ref : Amount}
    (hrem : ale (Amount.ofInt 0) rem) (href : ale (Amount.ofInt 0) ref) :
    ale (Amount.ofInt 0) (remittanceSetOff rem ref) := by
  rw [remittanceSetOff_unfold]
  exact min_nonneg hrem href

theorem remittanceSetOff_le_remittance (rem ref : Amount) :
    ale (remittanceSetOff rem ref) rem := by
  rw [remittanceSetOff_unfold]
  exact min_le_left

theorem remittanceSetOff_le_refund (rem ref : Amount) :
    ale (remittanceSetOff rem ref) ref := by
  rw [remittanceSetOff_unfold]
  exact min_le_right

theorem remittanceSetOff_monotone_remit {r1 r2 ref : Amount} (hr1P : Pos r1) (h : ale r1 r2) :
    ale (remittanceSetOff r1 ref) (remittanceSetOff r2 ref) := by
  rw [remittanceSetOff_unfold, remittanceSetOff_unfold]
  exact min_mono_left hr1P h

theorem remittanceSetOff_monotone_refund {rem f1 f2 : Amount} (hf1P : Pos f1) (h : ale f1 f2) :
    ale (remittanceSetOff rem f1) (remittanceSetOff rem f2) := by
  rw [remittanceSetOff_unfold, remittanceSetOff_unfold]
  exact min_mono_right hf1P h

/-! ## 7. Ministerial security shortfall cap (`RF-240-7`, `securityShortfallCap`) -/

private theorem securityShortfallCap_unfold (sat maint : Amount) :
    securityShortfallCap sat maint = amountExcess sat maint := rfl

theorem securityShortfallCap_nonneg (sat maint : Amount) :
    ale (Amount.ofInt 0) (securityShortfallCap sat maint) := by
  rw [securityShortfallCap_unfold]
  exact excess_nonneg

theorem securityShortfallCap_le_satisfactory {sat maint : Amount}
    (hs : ale (Amount.ofInt 0) sat) (hm : ale (Amount.ofInt 0) maint) :
    ale (securityShortfallCap sat maint) sat := by
  rw [securityShortfallCap_unfold]
  exact excess_le_left_of_nonneg hs hm

theorem securityShortfallCap_zero_of_le {sat maint : Amount} (h : ale sat maint) :
    amountEq (securityShortfallCap sat maint) (Amount.ofInt 0) = true := by
  rw [securityShortfallCap_unfold]
  exact excess_eq_zero h

theorem securityShortfallCap_antitone_maintained {sat m1 m2 : Amount}
    (hsP : Pos sat) (hm1P : Pos m1) (h : ale m1 m2) :
    ale (securityShortfallCap sat m2) (securityShortfallCap sat m1) := by
  rw [securityShortfallCap_unfold, securityShortfallCap_unfold]
  exact excess_anti_right hsP hm1P h

/-! ## 8. Annual & quarterly threshold amounts (`RF-249-1`, `RF-249-2`) -/

private theorem annualThresholdAmount_unfold (pc pr assoc : Amount) :
    annualThresholdAmount pc pr assoc =
      amountAdd (amountMul (Amount.ofInt 365) (amountMul pc pr)) assoc := rfl

theorem annualThresholdAmount_nonneg {pc pr assoc : Amount}
    (hpcP : Pos pc) (hprP : Pos pr)
    (hpc : ale (Amount.ofInt 0) pc) (hpr : ale (Amount.ofInt 0) pr)
    (ha : ale (Amount.ofInt 0) assoc) :
    ale (Amount.ofInt 0) (annualThresholdAmount pc pr assoc) := by
  rw [annualThresholdAmount_unfold]
  exact add_nonneg (pos_mul (pos_ofInt 365) (pos_mul hpcP hprP))
    (mul_nonneg (ale_zero_lit (by omega)) (mul_nonneg hpc hpr)) ha

theorem annualThresholdAmount_monotone_person {p1 p2 pr assoc : Amount}
    (hpr : ale (Amount.ofInt 0) pr) (h : ale p1 p2) :
    ale (annualThresholdAmount p1 pr assoc) (annualThresholdAmount p2 pr assoc) := by
  rw [annualThresholdAmount_unfold, annualThresholdAmount_unfold]
  exact add_mono_left (mul_mono_right (ale_zero_lit (by omega)) (mul_mono_left hpr h))

theorem annualThresholdAmount_monotone_assoc {pc pr a1 a2 : Amount} (h : ale a1 a2) :
    ale (annualThresholdAmount pc pr a1) (annualThresholdAmount pc pr a2) := by
  rw [annualThresholdAmount_unfold, annualThresholdAmount_unfold]
  exact add_mono_right h

private theorem quarterlyThresholdAmount_unfold (pq aq : Amount) :
    quarterlyThresholdAmount pq aq = amountAdd pq aq := rfl

theorem quarterlyThresholdAmount_nonneg {pq aq : Amount} (hpP : Pos pq)
    (hp : ale (Amount.ofInt 0) pq) (ha : ale (Amount.ofInt 0) aq) :
    ale (Amount.ofInt 0) (quarterlyThresholdAmount pq aq) := by
  rw [quarterlyThresholdAmount_unfold]
  exact add_nonneg hpP hp ha

theorem quarterlyThresholdAmount_monotone_person {p1 p2 aq : Amount} (h : ale p1 p2) :
    ale (quarterlyThresholdAmount p1 aq) (quarterlyThresholdAmount p2 aq) := by
  rw [quarterlyThresholdAmount_unfold, quarterlyThresholdAmount_unfold]
  exact add_mono_left h

theorem quarterlyThresholdAmount_monotone_assoc {pq a1 a2 : Amount} (h : ale a1 a2) :
    ale (quarterlyThresholdAmount pq a1) (quarterlyThresholdAmount pq a2) := by
  rw [quarterlyThresholdAmount_unfold, quarterlyThresholdAmount_unfold]
  exact add_mono_right h

end CaLaw.Rules.EtaRegistrationFilingProperties
