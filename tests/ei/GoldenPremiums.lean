import CaLaw.Rules.EiPremiumsEarnings
open CaLaw.Rules
open CaLaw.Rules.EiPremiumsEarnings

-- All inputs are hypothetical, in dollars; not actual payroll rates.
example : amountEq (employeePremium ⟨3, 200⟩ (Amount.ofInt 1000)) (Amount.ofInt 15) = true := by decide
example : amountEq (employerPremium (Amount.ofInt 45)) (Amount.ofInt 63) = true := by decide
example : deductionBarReached (Amount.ofInt 1000) (Amount.ofInt 1000) = true := by decide
example : deductionBarReached ⟨99999, 100⟩ (Amount.ofInt 1000) = false := by decide

-- Section 69(1)(b) isolates the minimum-share condition, not eligibility as a whole.
example : meetsMinimumEmployeeShare (Amount.ofInt 5) (Amount.ofInt 12) = true := by decide
example : meetsMinimumEmployeeShare ⟨499, 100⟩ (Amount.ofInt 12) = false := by decide

-- Under s. 82.01(2), use the smaller of the deduction and the annual difference.
example : amountEq (excessPaymentDeduction (Amount.ofInt 50) (Amount.ofInt 120) (Amount.ofInt 80)) (Amount.ofInt 40) = true := by decide
example : amountEq (excessPaymentDeduction (Amount.ofInt 50) (Amount.ofInt 150) (Amount.ofInt 80)) (Amount.ofInt 50) = true := by decide

-- Section 86(4) cap only: this assumes an uncertified distribution under that subsection.
example : amountEq (representativeLiability (Amount.ofInt 90) (Amount.ofInt 40)) (Amount.ofInt 40) = true := by decide
example : amountEq (representativeLiability (Amount.ofInt 30) (Amount.ofInt 40)) (Amount.ofInt 30) = true := by decide

-- Section 66(7), absent a changed cap or Governor in Council substitution.
example : withinDefaultRateChange ⟨16, 1000⟩ ⟨165, 10000⟩ = true := by decide
example : withinDefaultRateChange ⟨16, 1000⟩ ⟨1549, 100000⟩ = false := by decide

-- Section 78 annual aggregate ceiling, not a decision that a payment qualifies.
example : amountEq (partTwoPaymentCeiling (Amount.ofInt 1000)) (Amount.ofInt 8) = true := by decide
example : amountEq (partTwoPaymentCeiling (Amount.ofInt 250)) (Amount.ofInt 2) = true := by decide

-- Section 96: raw refunds are not payable unless the statutory threshold/gates are met.
example : amountEq (employeeThresholdRefund (Amount.ofInt 2005) (Amount.ofInt 10)) (Amount.ofInt 5) = true := by decide
example : amountEq (combinedThresholdRefund (Amount.ofInt 2010) (Amount.ofInt 30) (Amount.ofInt 8)) (Amount.ofInt 8) = true := by decide
example : amountEq (combinedThresholdRefund (Amount.ofInt 2010) (Amount.ofInt 12) (Amount.ofInt 8)) (Amount.ofInt 2) = true := by decide

-- Three bands of the amount that regulations may prescribe under s. 108(1)(c).
example : amountEq (regulatoryNoncomplianceAmount (Amount.ofInt 1)) (Amount.ofInt 100) = true := by decide
example : amountEq (regulatoryNoncomplianceAmount (Amount.ofInt 50)) (Amount.ofInt 1250) = true := by decide
example : amountEq (regulatoryNoncomplianceAmount (Amount.ofInt 101)) (Amount.ofInt 2500) = true := by decide

-- Historical refunds: the $1,000 ceiling is a payment limit, not an eligibility gate.
example : amountEq (cappedHistoricalRefund (Amount.ofInt 5000) (Amount.ofInt 6200)) (Amount.ofInt 1000) = true := by decide
example : amountEq (cappedHistoricalRefund (Amount.ofInt 5000) (Amount.ofInt 5800)) (Amount.ofInt 800) = true := by decide

-- Section 106(3): floor after the aggregate ceiling, not the court's chosen fine.
example : amountEq (summaryFineMinimum (Amount.ofInt 3)) (Amount.ofInt 75) = true := by decide
example : amountEq (summaryFineMinimum (Amount.ofInt 41)) (Amount.ofInt 1000) = true := by decide

-- The mechanically generated sampling did not discriminate a one-dollar cap shift.
-- These separate hand-picked cases exercise both sides of the exact boundary.
private def historicalRaw (rule : Rule) (later : Int) : Amount :=
  evalExpr [("priorEmployerPremium", Amount.ofInt 5000), ("laterEmployerPremium", Amount.ofInt later)]
    (rule.formula.getD (.lit (Amount.ofInt 0)))

example : amountEq (historicalRaw rule_EI_96_8_7 5999) (Amount.ofInt 999) = true := by decide
example : amountEq (historicalRaw rule_EI_96_8_7 6000) (Amount.ofInt 1000) = true := by decide
example : amountEq (historicalRaw rule_EI_96_8_7 6001) (Amount.ofInt 1000) = true := by decide
example : amountEq (historicalRaw rule_EI_96_8_91 5999) (Amount.ofInt 999) = true := by decide
example : amountEq (historicalRaw rule_EI_96_8_91 6000) (Amount.ofInt 1000) = true := by decide
example : amountEq (historicalRaw rule_EI_96_8_91 6001) (Amount.ofInt 1000) = true := by decide
example : amountEq (historicalRaw rule_EI_96_8_94 5999) (Amount.ofInt 999) = true := by decide
example : amountEq (historicalRaw rule_EI_96_8_94 6000) (Amount.ofInt 1000) = true := by decide
example : amountEq (historicalRaw rule_EI_96_8_94 6001) (Amount.ofInt 1000) = true := by decide
