/-
  CaLaw.Rules.CppRetirement — rendered from tools/rules_cpp-retirement.py.
  DO NOT EDIT BY HAND. Re-run: python3 tools/rules_cpp-retirement.py

  Block: cpp-retirement (Canada Pension Plan, C-8: Part II retirement
  pension ss. 44-68). Claim issue #113. Statement hash: stmt-1b40487f.
-/
import CaLaw.Rules

set_option maxRecDepth 8192
set_option maxHeartbeats 0

namespace CaLaw.Rules.CppRetirement

open CaLaw.Rules

def sectionLabels : List String := ["1", "2", "3", "4", "4.1", "5", "6", "7", "8", "9", "10", "11", "11.1", "11.2", "12", "13", "14", "14.1", "15", "15.1", "15.2", "15.3", "16", "17", "17.1", "18", "18.1", "19", "20", "21", "21.01", "21.1", "22", "23", "24", "25", "26", "26.1", "27", "27.1", "27.2", "27.3", "28", "29", "30", "31", "32", "33", "34", "35", "36", "37", "38", "39", "40", "41", "42", "43", "44", "44.1", "44.2", "45", "46", "47", "48", "48.1", "48.2", "49", "49.1", "49.2", "50", "50.1", "50.2", "51", "51.1", "51.2", "51.3", "52", "52.1", "52.2", "53", "53.1", "53.2", "53.3", "53.4", "53.5", "53.6", "54", "54.1", "54.2", "55", "55.1", "55.11", "55.2", "55.3", "56", "57", "58", "59", "59.1", "59.2", "60", "61", "62", "63", "63.1", "64", "65", "65.1", "66", "66.1", "67", "68", "68.1", "69", "70", "70.01", "70.02", "70.1", "71", "72", "73", "74", "75", "76", "76.1", "76.2", "77", "78", "78.1", "78.2", "79", "79.1", "79.2", "80", "80.1", "81", "82", "83", "84", "85", "86", "86.1", "87", "88", "89", "90", "90.1", "90.2", "91", "92", "93", "94", "95", "96", "97", "98", "99", "100", "101", "102", "103", "104", "104.01", "104.02", "104.03", "104.04", "104.05", "104.06", "104.07", "104.08", "104.09", "104.1", "104.101", "104.102", "104.11", "105", "106", "107", "107.1", "108", "108.1", "108.2", "108.3", "109", "110", "111", "111.1", "112", "113", "113.1", "114", "115", "116", "117", "118"]

def definitionIds : List String := ["CPP-45-1", "CPP-46-1", "CPP-46-2", "CPP-46-3", "CPP-46-3-1", "CPP-46-4", "CPP-46-6", "CPP-47", "CPP-48-1", "CPP-48p1", "CPP-48p2", "CPP-49", "CPP-49p1", "CPP-49p2", "CPP-50", "CPP-50p1", "CPP-50p2", "CPP-51-1", "CPP-67-1", "CPP-67-2", "CPP-67-3-1", "CPP-67-4"]
def rule_CPP_44_1 : Rule := {
  id := "CPP-44-1"
  provision := "44(1)"
  sectionLabel := "44"
  kind := .duty
  actor := "the Minister"
  statement := "Retirement pension entitlement: subject to Part II, a retirement pension shall be paid to a contributor who has reached 60 years of age (para. (a)). Paras. (b)-(h) (disability, death, survivor, disabled contributor's child, orphan, post-retirement, and post-retirement disability benefits) belong to sibling blocks cpp-disability, cpp-survivor-death, and cpp-adjustments-admin (partial coverage; prose conditions marked debt)."
  conditions := [
    "Subject to Part II (including application and approval under s. 60(1))",
    "Contributor has reached 60 years of age",
  ]
  overrides := [
    { kind := .subjectTo, target := "60(1)", targetEncoded := true, words := "Subject to this Part", note := "Yields to Part II application, commencement, and calculation rules (including s. 60(1), s. 46, and s. 67)." },
    { kind := .subjectTo, target := "46(1)", targetEncoded := true, words := "Subject to this Part", note := "" },
    { kind := .subjectTo, target := "67(3.1)", targetEncoded := true, words := "Subject to this Part", note := "" },
  ]
  quote := "Subject to this Part, (a) a retirement pension shall be paid to a contributor who has reached sixty years of age;"
  amounts := [
    ("60 minimum age for CPP retirement pension", ⟨60, 1⟩),
  ]
}

def rule_CPP_45_1 : Rule := {
  id := "CPP-45-1"
  provision := "45(1)"
  sectionLabel := "45"
  kind := .definition
  actor := "the Act"
  statement := "Basic amount of benefit: a reference in Part II to the 'basic amount' of any benefit means the amount calculated under Part II without regard to annual Pension Index adjustments under s. 45(2)."
  conditions := []
  overrides := []
  quote := "A reference in this Part to the basic amount of any benefit shall be construed as a reference to the amount thereof calculated as provided in this Part without regard to subsection (2)."
}

def rule_CPP_45_2 : Rule := {
  id := "CPP-45-2"
  provision := "45(2)"
  sectionLabel := "45"
  kind := .duty
  actor := "the Minister"
  statement := "Annual Pension Index adjustment: once a benefit becomes payable, its basic monthly amount shall be adjusted annually in prescribed manner (CPP Regulations, named gap) so that the monthly amount in a following year equals the prior unadjusted monthly amount multiplied by the ratio of the Pension Index (s. 43, named gap) for the following year to the preceding year. Typed formula computes priorMonthlyAmount x indexRatio (ratio supplied as exact amount because Expr lacks variable division; prose conditions marked debt)."
  conditions := [
    "Benefit has become payable commencing with a month in a prior year",
  ]
  overrides := []
  quote := "the basic monthly amount of the benefit shall be adjusted annually, in prescribed manner, so that the amount payable for a month in any following year is an amount equal to the product obtained by multiplying"
  formula := some (.mul (.var "priorMonthlyAmount") (.var "indexRatio"))
  defLinks := ["CPP-45-1"]
}

def rule_CPP_46_1 : Rule := {
  id := "CPP-46-1"
  provision := "46(1)"
  sectionLabel := "46"
  kind := .definition
  actor := "the Act"
  statement := "Basic monthly amount of retirement pension: subject to section 46, equals the aggregate of (a) 25% of average monthly pensionable earnings (base CPP, s. 48), (b) 8.33% of first additional monthly pensionable earnings (s. 48.1), and (c) 33.33% of second additional monthly pensionable earnings (s. 48.2). Typed formula computes 25% x avgMonthlyPE + 8.33% x firstAddMonthlyPE + 33.33% x secondAddMonthlyPE."
  conditions := []
  overrides := [
    { kind := .subjectTo, target := "46(2)", targetEncoded := true, words := "Subject to this section", note := "Subject to former-disability-recipient credit-split rule (s. 46(2)), actuarial adjustment factors (ss. 46(3)/(3.1)), and division exceptions (ss. 46(4)/(6))." },
    { kind := .subjectTo, target := "46(3)", targetEncoded := true, words := "Subject to this section", note := "" },
    { kind := .subjectTo, target := "46(3.1)", targetEncoded := true, words := "Subject to this section", note := "" },
    { kind := .subjectTo, target := "46(4)", targetEncoded := true, words := "Subject to this section", note := "" },
    { kind := .subjectTo, target := "46(5)", targetEncoded := false, words := "Subject to this section", note := "" },
    { kind := .subjectTo, target := "46(6)", targetEncoded := true, words := "Subject to this section", note := "" },
  ]
  quote := "Subject to this section, a retirement pension payable to a contributor is a basic monthly amount equal to the aggregate of (a) 25% of their average monthly pensionable earnings, (b) 8.33% of their first additional monthly pensionable earnings, and (c) 33.33% of their second additional monthly pensionable earnings."
  formula := some (.add (.add (.rate ⟨25, 100⟩ (.var "avgMonthlyPE")) (.rate ⟨833, 10000⟩ (.var "firstAddMonthlyPE"))) (.rate ⟨3333, 10000⟩ (.var "secondAddMonthlyPE")))
  amounts := [
    ("25% base CPP retirement pension replacement rate in para (a)", ⟨25, 100⟩),
    ("8.33% first additional CPP replacement rate in para (b)", ⟨833, 10000⟩),
    ("33.33% second additional CPP replacement rate in para (c)", ⟨3333, 10000⟩),
  ]
  defLinks := ["CPP-45-1", "CPP-47", "CPP-48-1", "CPP-48p1", "CPP-48p2"]
}

def rule_CPP_46_2 : Rule := {
  id := "CPP-46-2"
  provision := "46(2)"
  sectionLabel := "46"
  kind := .definition
  actor := "the Act"
  statement := "Special case for former disability pension recipient with credit split: subject to section 46, where a division under s. 55 or 55.1 (cpp-adjustments-admin, named gap) reduces the base retirement pension of a former disability recipient, the para. 46(1)(a) base portion is blended over pre- and post-division contributory months (prose formula debt; partial coverage; prose conditions marked debt)."
  conditions := [
    "Contributor is a former disability pension recipient with an approved s. 55/55.1 division that reduces the retirement pension",
  ]
  overrides := [
    { kind := .subjectTo, target := "46(3.1)", targetEncoded := true, words := "Subject to this section", note := "Subject to actuarial adjustment and division rules in ss. 46(3), (3.1), (4), (5), and (6)." },
    { kind := .subjectTo, target := "46(3)", targetEncoded := true, words := "Subject to this section", note := "" },
    { kind := .subjectTo, target := "46(4)", targetEncoded := true, words := "Subject to this section", note := "" },
    { kind := .subjectTo, target := "46(5)", targetEncoded := false, words := "Subject to this section", note := "" },
    { kind := .subjectTo, target := "46(6)", targetEncoded := true, words := "Subject to this section", note := "" },
  ]
  quote := "Subject to this section, the portion referred to in paragraph (1)(a) of the basic monthly amount of a retirement pension payable to a former disability pension recipient in respect of whom a division under section 55 or 55.1 is approved"
  defLinks := ["CPP-45-1", "CPP-46-1", "CPP-49"]
}

def rule_CPP_46_3 : Rule := {
  id := "CPP-46-3"
  provision := "46(3)"
  sectionLabel := "46"
  kind := .definition
  actor := "the Act"
  statement := "Actuarial adjustment factor (1987-2010): subject to ss. 46(4)-(6), a retirement pension commencing after Dec 31, 1986 and before Jan 1, 2011 in a month other than the month the contributor reaches age 65 is adjusted by a factor fixed by the Minister on Chief Actuary advice reflecting the interval from age 65 (deemed never to exceed 5 years). Ministerial factor is a named gap (prose conditions marked debt)."
  conditions := [
    "Retirement pension becomes payable after Dec 31, 1986 and before Jan 1, 2011",
    "Commences in a month other than the month contributor reaches age 65",
  ]
  overrides := [
    { kind := .subjectTo, target := "46(4)", targetEncoded := true, words := "Subject to subsections (4) to (6)", note := "Yields to division-increase adjustment rules in ss. 46(4)-(6)." },
    { kind := .subjectTo, target := "46(6)", targetEncoded := true, words := "Subject to subsections (4) to (6)", note := "" },
    { kind := .subjectTo, target := "46(5)", targetEncoded := false, words := "Subject to subsections (4) to (6)", note := "" },
    { kind := .deeming, target := "time interval between pension commencement and age 65, capped at 5 years (60 months)", targetEncoded := false, words := "the time interval is deemed never to exceed five years", note := "Statutorily caps the pre-2011 actuarial adjustment interval at 5 years from age 65." },
  ]
  quote := "Subject to subsections (4) to (6), a retirement pension that becomes payable after December 31, 1986 and before January 1, 2011 commencing with a month other than the month in which the contributor reaches 65 years of age is a basic monthly amount equal to the basic monthly amount calculated in accordance with subsection (1) or (2), as the case may be, adjusted by a factor fixed by the Minister,"
  amounts := [
    ("65 standard unadjusted retirement age", ⟨65, 1⟩),
    ("5 years maximum deemed actuarial interval (60 months)", ⟨5, 1⟩),
  ]
  defLinks := ["CPP-45-1", "CPP-46-1", "CPP-46-2"]
}

def rule_CPP_46_3_1 : Rule := {
  id := "CPP-46-3-1"
  provision := "46(3.1)"
  sectionLabel := "46"
  kind := .definition
  actor := "the Act"
  statement := "Actuarial adjustment factor (post-2010): subject to ss. 46(4)-(6), a retirement pension becoming payable after Dec 31, 2010 commencing in a month other than age 65 equals the s. 46(1)/(2) basic monthly amount multiplied by the adjustment factor fixed by regulations under s. 46(7) (early reduction / late enhancement, interval deemed <=5 years). Typed formula computes basicMonthlyAmount x adjustmentFactor (regulatory factor under s. 46(7) is a named gap; prose conditions marked debt)."
  conditions := [
    "Retirement pension becomes payable after Dec 31, 2010",
    "Commences in a month other than the month contributor reaches age 65",
  ]
  overrides := [
    { kind := .subjectTo, target := "46(4)", targetEncoded := true, words := "Subject to subsections (4) to (6)", note := "Yields to division-increase adjustment rules in ss. 46(4)-(6)." },
    { kind := .subjectTo, target := "46(6)", targetEncoded := true, words := "Subject to subsections (4) to (6)", note := "" },
    { kind := .subjectTo, target := "46(5)", targetEncoded := false, words := "Subject to subsections (4) to (6)", note := "" },
  ]
  quote := "Subject to subsections (4) to (6), a retirement pension that becomes payable after December 31, 2010 commencing with a month other than the month in which the contributor reaches 65 years of age is a basic monthly amount equal to the basic monthly amount calculated in accordance with subsection (1) or (2), as the case may be, adjusted by a factor fixed under subsection (7)."
  formula := some (.mul (.var "basicMonthlyAmount") (.var "adjustmentFactor"))
  amounts := [
    ("65 standard unadjusted retirement age", ⟨65, 1⟩),
  ]
  defLinks := ["CPP-45-1", "CPP-46-1", "CPP-46-2"]
}

def rule_CPP_46_4 : Rule := {
  id := "CPP-46-4"
  provision := "46(4)"
  sectionLabel := "46"
  kind := .definition
  actor := "the Act"
  statement := "Blended adjustment factor on post-commencement credit split increase: subject to s. 46(5) (named gap), if a s. 55/55.1 division (cpp-adjustments-admin, named gap) increases an already-payable retirement pension, the new adjustment factor is [(F1 x P1) + (F2 x E)] / P2 (where F2 is capped at 1) instead of the s. 46(3)/(3.1) factor (prose formula debt: Expr lacks division by variable P2; prose conditions marked debt)."
  conditions := [
    "Subject to subsection 46(5)",
    "Division under s. 55 or 55.1 increases a retirement pension that was already payable",
  ]
  overrides := [
    { kind := .subjectTo, target := "46(5)", targetEncoded := false, words := "Subject to subsection (5)", note := "Yields to subsection 46(5) (outside this slice)." },
    { kind := .exception, target := "46(3.1)", targetEncoded := true, words := "instead of the adjustment factor referred to in subsection (3) or (3.1)", note := "Replaces the s. 46(3)/(3.1) adjustment factor with a weighted blend when a credit split increases a payable pension." },
    { kind := .exception, target := "46(3)", targetEncoded := true, words := "instead of the adjustment factor referred to in subsection (3) or (3.1)", note := "" },
  ]
  quote := "Subject to subsection (5), if, as a result of a division of unadjusted pensionable earnings under section 55 or 55.1, a retirement pension that was payable increases, the adjustment factor applicable after the increase to the basic monthly amount of the retirement pension calculated in accordance with subsection (1) or (2), as the case may be, instead of the adjustment factor referred to in subsection (3) or (3.1), as the case may be, shall be determined by the formula"
  defLinks := ["CPP-45-1", "CPP-46-1", "CPP-46-2"]
}

def rule_CPP_46_6 : Rule := {
  id := "CPP-46-6"
  provision := "46(6)"
  sectionLabel := "46"
  kind := .definition
  actor := "the Act"
  statement := "Upward adjustment limit for credit split after age 65 before commencement: if a s. 55/55.1 division occurs after age 65 and before pension commencement, the upward adjustment factor on the division-attributable increase is based only on the interval between the division and commencement (prose conditions marked debt)."
  conditions := [
    "Division under s. 55 or 55.1 takes place after age 65 and before commencement of the retirement pension",
  ]
  overrides := [
    { kind := .exception, target := "46(3.1)", targetEncoded := true, words := "shall not take into account the time interval between the month in which the person reaches 65 years of age and the month in which the division takes place", note := "Displaces the general age-65 interval in ss. 46(3)/(3.1) for the division-attributable increase." },
    { kind := .exception, target := "46(3)", targetEncoded := true, words := "shall not take into account the time interval between the month in which the person reaches 65 years of age and the month in which the division takes place", note := "" },
  ]
  quote := "If, after a person has reached 65 years of age but before the person commences to receive a retirement pension, a division of unadjusted pensionable earnings takes place under section 55 or 55.1 in respect of that person,"
  amounts := [
    ("65 age threshold for pre-commencement division rule", ⟨65, 1⟩),
  ]
}

def rule_CPP_46_7 : Rule := {
  id := "CPP-46-7"
  provision := "46(7)"
  sectionLabel := "46"
  kind := .power
  actor := "the Governor in Council"
  statement := "Actuarial adjustment factor regulations & 5-year cap: for s. 46(3.1), the Governor in Council may make regulations fixing adjustment factors reflecting the time interval from age 65, BUT the time interval is deemed never to exceed 5 years (60 months: ages 60 to 70). Regulatory factors (-0.6%/mo early, +0.7%/mo late) are named gaps."
  conditions := []
  overrides := [
    { kind := .deeming, target := "time interval between pension commencement and age 65, capped at 5 years (60 months)", targetEncoded := false, words := "the time interval is deemed never to exceed five years", note := "Statutorily caps both early reduction (age 60) and late deferral enhancement (age 70) at 5 years from age 65." },
  ]
  quote := "For the purposes of subsection (3.1), the Governor in Council may make regulations fixing one or more adjustment factors or the methods of calculating them — including factors or methods that may apply on specified dates — to reflect the time interval between the month in which the retirement pension commences and the month in which the contributor reached, or would reach, 65 years of age, but the time interval is deemed never to exceed five years."
  amounts := [
    ("65 reference age for actuarial adjustment interval", ⟨65, 1⟩),
    ("5 years maximum deemed actuarial interval (60 months)", ⟨5, 1⟩),
  ]
}

def rule_CPP_46_8 : Rule := {
  id := "CPP-46-8"
  provision := "46(8)"
  sectionLabel := "46"
  kind := .applicationGate
  actor := "the Governor in Council"
  statement := "Federal-provincial consent gate for s. 46(7) regulations: the Governor in Council may make or repeal s. 46(7) adjustment-factor regulations ONLY on the Minister of Finance's recommendation and with consent of at least 2/3 of the included provinces (s. 114(1), named gap) representing at least 2/3 of the population of all included provinces (prose conditions marked debt)."
  conditions := [
    "Minister of Finance recommends making or repealing the regulations",
    "At least 2/3 of included provinces having at least 2/3 of the total population of included provinces signify consent",
  ]
  overrides := [
    { kind := .subjectTo, target := "46(7)", targetEncoded := true, words := "The Governor in Council may only make regulations under subsection (7) or repeal them", note := "Gates the Governor in Council's regulation-making power under subsection 46(7)." },
  ]
  quote := "The Governor in Council may only make regulations under subsection (7) or repeal them on the recommendation of the Minister of Finance and only if the lieutenant governor in council of each of at least two thirds of the included provinces, as defined in subsection 114(1), having in total not less than two thirds of the population of all of the included provinces, has signified the consent of that province to the making or repeal of the regulations."
  amounts := [
    ("2/3 minimum fraction of included provinces consenting", ⟨2, 3⟩),
    ("2/3 minimum fraction of included provinces' population", ⟨2, 3⟩),
  ]
}

def rule_CPP_47 : Rule := {
  id := "CPP-47"
  provision := "47"
  sectionLabel := "47"
  kind := .definition
  actor := "the Act"
  statement := "Average monthly pensionable earnings (pre-1976): for a retirement pension commencing before January 1976, equals total pensionable earnings divided by the basic number of contributory months (s. 42(1), named gap; prose formula debt: variable divisor; prose conditions marked debt)."
  conditions := [
    "Retirement pension commences with a month before January 1976",
  ]
  overrides := []
  quote := "Where a retirement pension becomes payable to a contributor commencing with any month before January, 1976, his average monthly pensionable earnings are an amount calculated by dividing his total pensionable earnings by the basic number of contributory months."
  defLinks := ["CPP-50"]
}

def rule_CPP_48_1 : Rule := {
  id := "CPP-48-1"
  provision := "48(1)"
  sectionLabel := "48"
  kind := .definition
  actor := "the Act"
  statement := "Average monthly pensionable earnings (post-1975 base CPP): subject to ss. 48(2)-(4) (child-rearing and general drop-outs), equals total pensionable earnings (s. 50) divided by the greater of total months in the contributory period (s. 49) and the basic number of contributory months (s. 42(1), named gap). Prose formula debt (Expr lacks variable division; prose conditions marked debt)."
  conditions := [
    "Retirement pension commences with a month after December 1975",
  ]
  overrides := [
    { kind := .subjectTo, target := "48(2)", targetEncoded := true, words := "Subject to subsections (2), (3) and (4)", note := "Yields to child-rearing drop-out (s. 48(2)) and general 17% drop-out (ss. 48(3)-(4), in cpp-adjustments-admin)." },
    { kind := .subjectTo, target := "48(3) and (4)", targetEncoded := false, words := "Subject to subsections (2), (3) and (4)", note := "" },
  ]
  quote := "Subject to subsections (2), (3) and (4), where a retirement pension becomes payable to a contributor commencing with any month after December, 1975, his average monthly pensionable earnings are an amount calculated by dividing his total pensionable earnings by the total number of months in his contributory period or by the basic number of contributory months, whichever is the greater."
  defLinks := ["CPP-49", "CPP-50"]
}

def rule_CPP_48_2 : Rule := {
  id := "CPP-48-2"
  provision := "48(2)"
  sectionLabel := "48"
  kind := .permission
  actor := "the Minister"
  statement := "Child-rearing drop-out (base CPP): in calculating post-1977 average monthly pensionable earnings under s. 48(1), low-earning months during which the contributor was a family allowance / child-benefit recipient (s. 42(1), named gap) for a child under 7 may be deducted from the contributory period and corresponding earnings removed, provided the deduction does not reduce the contributory period below the basic number of contributory months (s. 42(1), named gap, subject to disability/death/survivor exceptions in subparas. (i)-(ii)). Detailed drop-out rules belong to cpp-adjustments-admin (partial coverage; prose conditions marked debt)."
  conditions := [
    "Benefit payable for a month commencing on or after Jan 1, 1978",
    "Contributor was a family allowance recipient with earnings below average monthly pensionable earnings",
    "Deduction cannot reduce the contributory period below the basic number of contributory months (subject to subparas. (i)-(ii) exceptions)",
  ]
  overrides := []
  quote := "In calculating the average monthly pensionable earnings of a contributor in accordance with subsection (1) for the purpose of calculating or recalculating benefits payable for a month commencing on or after January 1, 1978, there may be deducted"
  defLinks := ["CPP-48-1", "CPP-49", "CPP-50", "CPP-51-1"]
}

def rule_CPP_48p1 : Rule := {
  id := "CPP-48p1"
  provision := "48.1"
  sectionLabel := "48.1"
  kind := .definition
  actor := "the Act"
  statement := "First additional monthly pensionable earnings (CPP enhancement tier 1): (a) if first additional contributory period <= 480 months, total first additional pensionable earnings divided by 480; (b) if > 480 months, aggregate of the 480 highest monthly first additional pensionable earnings divided by 480. Typed formula computes (1/480) x best480FirstAddPE."
  conditions := []
  overrides := []
  quote := "The first additional monthly pensionable earnings of a contributor are an amount calculated by (a) in the case where their first additional contributory period is less than or equal to 480 months, dividing their total first additional pensionable earnings by 480; or (b) in the case where their first additional contributory period exceeds 480 months, dividing the aggregate of their 480 highest first additional pensionable earnings for a month by 480."
  formula := some (.rate ⟨1, 480⟩ (.var "best480FirstAddPE"))
  amounts := [
    ("480 months (40 years) divisor for first additional CPP", ⟨480, 1⟩),
  ]
  defLinks := ["CPP-49p1", "CPP-50p1", "CPP-51-1"]
}

def rule_CPP_48p2 : Rule := {
  id := "CPP-48p2"
  provision := "48.2"
  sectionLabel := "48.2"
  kind := .definition
  actor := "the Act"
  statement := "Second additional monthly pensionable earnings (CPP enhancement tier 2): (a) if second additional contributory period <= 480 months, total second additional pensionable earnings divided by 480; (b) if > 480 months, aggregate of the 480 highest monthly second additional pensionable earnings divided by 480. Typed formula computes (1/480) x best480SecondAddPE."
  conditions := []
  overrides := []
  quote := "The second additional monthly pensionable earnings of a contributor are an amount calculated by (a) in the case where their second additional contributory period is less than or equal to 480 months, dividing their total second additional pensionable earnings by 480; or (b) in the case where their second additional contributory period exceeds 480 months, dividing the aggregate of their 480 highest second additional pensionable earnings for a month by 480."
  formula := some (.rate ⟨1, 480⟩ (.var "best480SecondAddPE"))
  amounts := [
    ("480 months (40 years) divisor for second additional CPP", ⟨480, 1⟩),
  ]
  defLinks := ["CPP-49p2", "CPP-50p2", "CPP-51-1"]
}

def rule_CPP_49 : Rule := {
  id := "CPP-49"
  provision := "49"
  sectionLabel := "49"
  kind := .definition
  actor := "the Act"
  statement := "Base contributory period: starts the later of January 1, 1966 and reaching age 18, and ends (for post-1986 retirement pensions, para. (b)) with the earliest of the month before reaching age 70, the month of death, or the month before the retirement pension commences (excluding disability-pension and child-rearing drop-out months under paras. (c)-(d); basic exemption in cpp-contributions is a named gap; partial coverage)."
  conditions := []
  overrides := []
  quote := "The contributory period of a contributor is the period commencing January 1, 1966 or when he reaches eighteen years of age, whichever is the later, and ending"
  amounts := [
    ("18 minimum age starting contributory period", ⟨18, 1⟩),
    ("65 pre-1987 contributory period end age in para (a)", ⟨65, 1⟩),
    ("70 post-1986 maximum contributory period end age in para (b)", ⟨70, 1⟩),
  ]
}

def rule_CPP_49p1 : Rule := {
  id := "CPP-49p1"
  provision := "49.1"
  sectionLabel := "49.1"
  kind := .definition
  actor := "the Act"
  statement := "First additional contributory period: starts the later of January 1, 2019 and reaching age 18, and ends with the earliest of (a) the month before reaching age 70, (b) the month of death, and (c) the month before the retirement pension commences."
  conditions := []
  overrides := []
  quote := "The first additional contributory period of a contributor is the period commencing January 1, 2019 or when they reach 18 years of age, whichever is the later, and ending with the earliest of"
  amounts := [
    ("18 minimum age starting first additional contributory period", ⟨18, 1⟩),
    ("70 maximum age ending first additional contributory period", ⟨70, 1⟩),
  ]
}

def rule_CPP_49p2 : Rule := {
  id := "CPP-49p2"
  provision := "49.2"
  sectionLabel := "49.2"
  kind := .definition
  actor := "the Act"
  statement := "Second additional contributory period: starts the later of January 1, 2024 and reaching age 18, and ends with the earliest of (a) the month before reaching age 70, (b) the month of death, and (c) the month before the retirement pension commences."
  conditions := []
  overrides := []
  quote := "The second additional contributory period of a contributor is the period commencing January 1, 2024 or when they reach 18 years of age, whichever is the later, and ending with the earliest of"
  amounts := [
    ("18 minimum age starting second additional contributory period", ⟨18, 1⟩),
    ("70 maximum age ending second additional contributory period", ⟨70, 1⟩),
  ]
}

def rule_CPP_50 : Rule := {
  id := "CPP-50"
  provision := "50"
  sectionLabel := "50"
  kind := .definition
  actor := "the Act"
  statement := "Total pensionable earnings (base CPP): total for all months in the contributor's contributory period (s. 49) of monthly pensionable earnings calculated under section 51."
  conditions := []
  overrides := []
  quote := "The total pensionable earnings of a contributor are the total for all months in his contributory period of his pensionable earnings for each month calculated as provided in section 51."
  defLinks := ["CPP-49", "CPP-51-1"]
}

def rule_CPP_50p1 : Rule := {
  id := "CPP-50p1"
  provision := "50.1"
  sectionLabel := "50.1"
  kind := .definition
  actor := "the Act"
  statement := "Total first additional pensionable earnings: total for all months in the contributor's first additional contributory period (s. 49.1) of monthly first additional pensionable earnings calculated under section 51."
  conditions := []
  overrides := []
  quote := "The total first additional pensionable earnings of a contributor are the total for all months in their first additional contributory period of their first additional pensionable earnings for each month calculated as provided in section 51."
  defLinks := ["CPP-49p1", "CPP-51-1"]
}

def rule_CPP_50p2 : Rule := {
  id := "CPP-50p2"
  provision := "50.2"
  sectionLabel := "50.2"
  kind := .definition
  actor := "the Act"
  statement := "Total second additional pensionable earnings: total for all months in the contributor's second additional contributory period (s. 49.2) of monthly second additional pensionable earnings calculated under section 51."
  conditions := []
  overrides := []
  quote := "The total second additional pensionable earnings of a contributor are the total for all months in their second additional contributory period of their second additional pensionable earnings for each month calculated as provided in section 51."
  defLinks := ["CPP-49p2", "CPP-51-1"]
}

def rule_CPP_51_1 : Rule := {
  id := "CPP-51-1"
  provision := "51(1)"
  sectionLabel := "51"
  kind := .definition
  actor := "the Act"
  statement := "Monthly pensionable earnings (base, first additional, and second additional): determined by the formula A x B, where A is deemed monthly contributory earnings (ss. 52, 52.1, 52.2, named gaps) and B is the YMPE wage-indexing ratio (5-year average YMPE / month's year YMPE, s. 43.1 MPEA & cpp-contributions, named gaps). Disability drop-in branches in A(b)/(c) (ss. 51.1/51.2) and post-age-60 disability branch in B(a) are named gaps (partial coverage). Typed formula computes deemedEarnings x ympeRatio."
  conditions := []
  overrides := []
  quote := "The pensionable earnings, first additional pensionable earnings or second additional pensionable earnings, as the case may be, of a contributor for a month (in this subsection referred to as the “particular month”) are an amount determined by the formula A × B"
  formula := some (.mul (.var "deemedEarnings") (.var "ympeRatio"))
}

def rule_CPP_60_1 : Rule := {
  id := "CPP-60-1"
  provision := "60(1)"
  sectionLabel := "60"
  kind := .applicationGate
  actor := "any person claiming a CPP benefit"
  statement := "Application and approval gate: no benefit is payable under the Act unless an application has been made by or on behalf of the person and payment of the benefit has been approved under the Act (prose conditions marked debt)."
  conditions := [
    "An application for the benefit has been made by or on behalf of the person",
    "Payment of the benefit has been approved under the Act",
  ]
  overrides := [
    { kind := .subjectTo, target := "44(1)", targetEncoded := true, words := "No benefit is payable to any person under this Act unless", note := "Gates entitlement to payment of a retirement pension under subsection 44(1)." },
  ]
  quote := "No benefit is payable to any person under this Act unless an application therefor has been made by him or on his behalf and payment of the benefit has been approved under this Act."
}

def rule_CPP_60_2 : Rule := {
  id := "CPP-60-2"
  provision := "60(2)"
  sectionLabel := "60"
  kind := .permission
  actor := "the estate, representative, heir, or prescribed person of a deceased contributor"
  statement := "Estate post-death application: notwithstanding anything in the Act, subject to ss. 60(2.1)-(2.2) (named gaps), an application for a non-death benefit payable to a deceased contributor who would have been entitled prior to death may be approved only if made within 12 months after death (prescribed persons under CPP Regulations are a named gap; prose conditions marked debt)."
  conditions := [
    "Subject to subsections 60(2.1) and (2.2)",
    "Benefit is not a death benefit and deceased would have been entitled to payment prior to death on approval of an application",
    "Application made within 12 months after the contributor's death by the estate, representative, heir, or prescribed person",
  ]
  overrides := [
    { kind := .notwithstanding, target := "anything in this Act", targetEncoded := false, words := "Notwithstanding anything in this Act", note := "Permits posthumous benefit application despite general living-applicant rules." },
    { kind := .subjectTo, target := "60(2.1) and (2.2)", targetEncoded := false, words := "subject to subsections (2.1) and (2.2)", note := "Yields to incapacity/estate timing rules in ss. 60(2.1)-(2.2) (outside this slice)." },
  ]
  quote := "Notwithstanding anything in this Act, but subject to subsections (2.1) and (2.2), an application for a benefit, other than a death benefit, that would have been payable in respect of a month to a deceased person"
  amounts := [
    ("12 months post-death estate application deadline", ⟨12, 1⟩),
  ]
}

def rule_CPP_65_1 : Rule := {
  id := "CPP-65-1"
  provision := "65(1)"
  sectionLabel := "65"
  kind := .prohibition
  actor := "any person"
  statement := "Non-assignability of CPP benefits: a benefit shall not be assigned, charged, attached, anticipated, or given as security, and any purported transaction is void (exceptions for pension sharing under s. 65.1 and tax/overpayment recovery under s. 65(2)-(3) belong to cpp-adjustments-admin, named gaps)."
  conditions := []
  overrides := []
  quote := "A benefit shall not be assigned, charged, attached, anticipated or given as security, and any transaction purporting to assign, charge, attach, anticipate or give as security a benefit is void."
}

def rule_CPP_66p1_1 : Rule := {
  id := "CPP-66p1-1"
  provision := "66.1(1)"
  sectionLabel := "66.1"
  kind := .permission
  actor := "a beneficiary"
  statement := "Request to cancel benefit: a beneficiary may, in prescribed manner and within the prescribed time interval (CPP Regulations: 6 months, named gap) after payment commences, request cancellation of that benefit (ss. 66.1(1.1)-(2) are named gaps; prose conditions marked debt)."
  conditions := [
    "Request is made in prescribed manner and within the prescribed time interval after payment has commenced",
  ]
  overrides := []
  quote := "A beneficiary may, in prescribed manner and within the prescribed time interval after payment of a benefit has commenced, request cancellation of that benefit."
}

def rule_CPP_67_1 : Rule := {
  id := "CPP-67-1"
  provision := "67(1)"
  sectionLabel := "67"
  kind := .definition
  actor := "the Act"
  statement := "Commencement of retirement pension (pre-1987): subject to s. 62 (named gap), for non-estate applicants reaching age 65 before Jan 1, 1987, payable monthly commencing with the latest of age 65 month, 11th month before application, or post-work/specified month (partial coverage; prose conditions marked debt)."
  conditions := [
    "Retirement pension commences before January 1, 1987",
    "Applicant is not an estate, has reached age 65, and payment is approved",
  ]
  overrides := [
    { kind := .subjectTo, target := "62", targetEncoded := false, words := "subject to section 62", note := "Yields to late-approval payment rules in s. 62 (outside this slice)." },
  ]
  quote := "For a retirement pension that commences to be payable before January 1, 1987, subject to section 62, where an applicant, other than an estate, has reached sixty-five years of age and payment of the retirement pension is approved,"
  amounts := [
    ("65 pre-1987 commencement age", ⟨65, 1⟩),
    ("11 months maximum retroactive commencement window", ⟨11, 1⟩),
  ]
}

def rule_CPP_67_2 : Rule := {
  id := "CPP-67-2"
  provision := "67(2)"
  sectionLabel := "67"
  kind := .definition
  actor := "the Act"
  statement := "Commencement of retirement pension (1987-2011): subject to s. 62 (named gap), for non-estate applicants on/after Jan 1, 1987 (and before Jan 1, 2012), payable monthly commencing with the latest of age 60 month, month after application (if under 70), month after wholly/substantially ceasing work (if under 65), or 12th month preceding the month following application (if over 70, i.e. 11 months retroactive) / applicant-specified month (partial coverage; prose conditions marked debt)."
  conditions := [
    "Retirement pension commences on or after January 1, 1987 (and before January 1, 2012)",
    "Applicant is not an estate and payment is approved",
  ]
  overrides := [
    { kind := .subjectTo, target := "62", targetEncoded := false, words := "subject to section 62", note := "Yields to late-approval payment rules in s. 62 (outside this slice)." },
  ]
  quote := "For a retirement pension that commences to be payable on or after January 1, 1987 and where the applicant is not an estate, subject to section 62, where payment of the retirement pension is approved,"
  amounts := [
    ("60 minimum commencement age", ⟨60, 1⟩),
    ("65 work-cessation test age cutoff (pre-2012)", ⟨65, 1⟩),
    ("70 application-month cutoff age", ⟨70, 1⟩),
    ("12th month preceding month following application (= 11 months retroactive, para (e))", ⟨12, 1⟩),
  ]
}

def rule_CPP_67_3_1 : Rule := {
  id := "CPP-67-3-1"
  provision := "67(3.1)"
  sectionLabel := "67"
  kind := .definition
  actor := "the Act"
  statement := "Commencement of retirement pension (on/after Jan 1, 2012): subject to s. 62 (named gap), for non-estate applicants, payable monthly commencing with the latest of (a) the month of reaching age 60, (b) the month following receipt of application if under age 65 (no work-cessation test), (c) the 11th month preceding receipt of application if age 65 or older (up to 11 months retroactive, but in no case earlier than the month of reaching age 65), and (d) the month chosen by the applicant in their application. Bilingual gap: EN tests age 65 'when they applied' whereas FR tests 'au moment de la réception' / 'avant la réception' (prose conditions marked debt)."
  conditions := [
    "Retirement pension commences on or after January 1, 2012",
    "Applicant is not an estate and payment is approved",
  ]
  overrides := [
    { kind := .subjectTo, target := "62", targetEncoded := false, words := "subject to section 62", note := "Yields to late-approval payment rules in s. 62 (outside this slice)." },
  ]
  quote := "For a retirement pension that commences to be payable on or after January 1, 2012 and if the applicant is not an estate, subject to section 62, if payment of the retirement pension is approved, the pension is payable for each month commencing with the latest of"
  amounts := [
    ("60 minimum commencement age", ⟨60, 1⟩),
    ("65 age threshold for 11-month retroactivity", ⟨65, 1⟩),
    ("11 months maximum retroactive commencement after age 65", ⟨11, 1⟩),
  ]
}

def rule_CPP_67_4 : Rule := {
  id := "CPP-67-4"
  provision := "67(4)"
  sectionLabel := "67"
  kind := .definition
  actor := "the Act"
  statement := "Deemed retirement application when disability pension ceases: where a disability pension ceases (decision reversed or ceased to be disabled) and the person applies for a retirement pension within 90 days of notification (or longer period allowed by the Minister, discretionary named gap), the retirement application is deemed received in the latest of the disability application month, last disability payment month, or the month before the month in which the contributor reached age 60 (partial coverage; prose conditions marked debt)."
  conditions := [
    "Disability pension ceased due to reversal or cessation of disability",
    "Person applies for retirement pension within 90 days of notification (or Minister-extended period)",
  ]
  overrides := [
    { kind := .deeming, target := "retirement pension application receipt date, backdated to disability cessation / application / month before age 60", targetEncoded := false, words := "that application is deemed to have been received in the latest of", note := "Preserves retirement pension retroactivity when a disability pension is reversed or ceases." },
  ]
  quote := "Where a disability pension is no longer payable because a decision that the person was disabled has been reversed or because the person has ceased to be disabled, and on or before the day that is 90 days after the day on which the person is notified that the disability pension has ceased,"
  amounts := [
    ("90 days deadline after disability cessation notice", ⟨90, 1⟩),
    ("60 age threshold for deemed retirement application month (month before age 60)", ⟨60, 1⟩),
  ]
}

def rule_CPP_68 : Rule := {
  id := "CPP-68"
  provision := "68"
  sectionLabel := "68"
  kind := .duty
  actor := "the Minister"
  statement := "Duration of retirement pension payment: subject to the Act, a retirement pension shall continue to be paid during the lifetime of the beneficiary and shall cease with the payment for the month in which the beneficiary dies."
  conditions := []
  overrides := [
    { kind := .subjectTo, target := "this Act", targetEncoded := false, words := "Subject to this Act", note := "Yields to cancellation (s. 66.1) and other statutory cessation rules." },
  ]
  quote := "Subject to this Act, a retirement pension shall continue to be paid during the lifetime of the beneficiary, and shall cease with the payment for the month in which the beneficiary dies."
}

def rules : List Rule := [rule_CPP_44_1, rule_CPP_45_1, rule_CPP_45_2, rule_CPP_46_1, rule_CPP_46_2, rule_CPP_46_3, rule_CPP_46_3_1, rule_CPP_46_4, rule_CPP_46_6, rule_CPP_46_7, rule_CPP_46_8, rule_CPP_47, rule_CPP_48_1, rule_CPP_48_2, rule_CPP_48p1, rule_CPP_48p2, rule_CPP_49, rule_CPP_49p1, rule_CPP_49p2, rule_CPP_50, rule_CPP_50p1, rule_CPP_50p2, rule_CPP_51_1, rule_CPP_60_1, rule_CPP_60_2, rule_CPP_65_1, rule_CPP_66p1_1, rule_CPP_67_1, rule_CPP_67_2, rule_CPP_67_3_1, rule_CPP_67_4, rule_CPP_68]

def cppRetirementRules : List Rule := rules

theorem ids_unique : idsUnique rules = true := by decide
theorem sections_exist : sectionsExist sectionLabels rules = true := by decide
theorem provisions_match_sections : provisionsMatchSections rules = true := by decide
theorem quotes_present : quotesPresent rules = true := by decide
theorem overrides_resolve : overridesResolve rules = true := by decide
theorem def_links_resolve : defLinksResolve definitionIds rules = true := by decide
theorem combo_edge_1 : edgeExists rules "CPP-44-1" "60(1)" .subjectTo = true := by decide
theorem combo_edge_2 : edgeExists rules "CPP-44-1" "46(1)" .subjectTo = true := by decide
theorem combo_edge_3 : edgeExists rules "CPP-44-1" "67(3.1)" .subjectTo = true := by decide
theorem combo_edge_4 : edgeExists rules "CPP-46-1" "46(2)" .subjectTo = true := by decide
theorem combo_edge_5 : edgeExists rules "CPP-46-1" "46(3)" .subjectTo = true := by decide
theorem combo_edge_6 : edgeExists rules "CPP-46-1" "46(3.1)" .subjectTo = true := by decide
theorem combo_edge_7 : edgeExists rules "CPP-46-1" "46(4)" .subjectTo = true := by decide
theorem combo_edge_8 : edgeExists rules "CPP-46-1" "46(6)" .subjectTo = true := by decide
theorem combo_edge_9 : edgeExists rules "CPP-46-2" "46(3.1)" .subjectTo = true := by decide
theorem combo_edge_10 : edgeExists rules "CPP-46-2" "46(3)" .subjectTo = true := by decide

/-! ## Golden cases and worked fact-pattern theorems (kernel-checked by decide) -/

private def evalRule (r : Rule) (env : List (String × Amount)) : Option Amount :=
  r.formula.map (evalExpr env)

private def isEq (a : Option Amount) (b : Amount) : Bool :=
  match a with
  | some x => amountEq x b
  | none => false

-- 1. s. 46(1): base-only contributor with $4,000 avg monthly PE -> 25% = $1,000/mo
theorem golden_46_1_base_only :
    isEq (evalRule rule_CPP_46_1 [
      ("avgMonthlyPE", ⟨4000, 1⟩), ("firstAddMonthlyPE", ⟨0, 1⟩), ("secondAddMonthlyPE", ⟨0, 1⟩)
    ]) ⟨1000, 1⟩ = true := by
  decide

-- 2. s. 46(1): full 3-tier enhanced CPP ($4,000 base + $4,000 tier1 + $600 tier2)
--    25% x 4000 = $1,000; 8.33% x 4000 = $333.20; 33.33% x 600 = $199.98 -> $1,533.18
theorem golden_46_1_three_tiers :
    isEq (evalRule rule_CPP_46_1 [
      ("avgMonthlyPE", ⟨4000, 1⟩), ("firstAddMonthlyPE", ⟨4000, 1⟩), ("secondAddMonthlyPE", ⟨600, 1⟩)
    ]) ⟨153318, 100⟩ = true := by
  decide

-- 3. s. 45(2): annual Pension Index escalation (+2.5%, ratio 1025/1000) on $1,000/mo = $1,025/mo
theorem golden_45_2_indexation :
    isEq (evalRule rule_CPP_45_2 [("priorMonthlyAmount", ⟨1000, 1⟩), ("indexRatio", ⟨1025, 1000⟩)]) ⟨1025, 1⟩ = true := by
  decide

-- 4. s. 46(3.1): early commencement at age 60 (60 months x -0.6% = -36%, factor 64/100) on $1,000 = $640
theorem golden_46_3_1_age_60 :
    isEq (evalRule rule_CPP_46_3_1 [("basicMonthlyAmount", ⟨1000, 1⟩), ("adjustmentFactor", ⟨64, 100⟩)]) ⟨640, 1⟩ = true := by
  decide

-- 5. s. 46(3.1): late commencement at age 70 (60 months x +0.7% = +42%, factor 142/100) on $1,000 = $1,420
theorem golden_46_3_1_age_70 :
    isEq (evalRule rule_CPP_46_3_1 [("basicMonthlyAmount", ⟨1000, 1⟩), ("adjustmentFactor", ⟨142, 100⟩)]) ⟨1420, 1⟩ = true := by
  decide

-- 6. s. 48.1: first additional monthly PE for $480,000 over 480 months = $1,000/mo
theorem golden_48p1_first_add :
    isEq (evalRule rule_CPP_48p1 [("best480FirstAddPE", ⟨480000, 1⟩)]) ⟨1000, 1⟩ = true := by
  decide

-- 7. s. 48.2: second additional monthly PE for $240,000 over 480 months = $500/mo
theorem golden_48p2_second_add :
    isEq (evalRule rule_CPP_48p2 [("best480SecondAddPE", ⟨240000, 1⟩)]) ⟨500, 1⟩ = true := by
  decide

-- 8. s. 51(1): monthly PE with $5,000 deemed earnings and 11/10 YMPE ratio = $5,500
theorem golden_51_1_ympe_indexing :
    isEq (evalRule rule_CPP_51_1 [("deemedEarnings", ⟨5000, 1⟩), ("ympeRatio", ⟨11, 10⟩)]) ⟨5500, 1⟩ = true := by
  decide

-- Worked Fact Pattern 1: End-to-end 3-tier monthly pension from 480-month totals (s. 48.1 + s. 48.2 -> s. 46(1))
theorem fact_pattern_end_to_end_enhanced_cpp :
    let m1 := (evalRule rule_CPP_48p1 [("best480FirstAddPE", ⟨960000, 1⟩)]).getD ⟨0, 1⟩
    let m2 := (evalRule rule_CPP_48p2 [("best480SecondAddPE", ⟨240000, 1⟩)]).getD ⟨0, 1⟩
    -- m1 = $2,000, m2 = $500, base = $4,000 -> 1000 + 166.60 + 166.65 = $1,333.25
    isEq (evalRule rule_CPP_46_1 [
      ("avgMonthlyPE", ⟨4000, 1⟩), ("firstAddMonthlyPE", m1), ("secondAddMonthlyPE", m2)
    ]) ⟨133325, 100⟩ = true := by
  decide

-- Worked Fact Pattern 2: Deferring from age 60 ($640) to age 70 ($1,420) adds $780/mo on a $1,000 basic pension
theorem fact_pattern_age_60_vs_age_70_spread :
    let p60 := (evalRule rule_CPP_46_3_1 [("basicMonthlyAmount", ⟨1000, 1⟩), ("adjustmentFactor", ⟨64, 100⟩)]).getD ⟨0, 1⟩
    let p70 := (evalRule rule_CPP_46_3_1 [("basicMonthlyAmount", ⟨1000, 1⟩), ("adjustmentFactor", ⟨142, 100⟩)]).getD ⟨0, 1⟩
    amountEq (amountSub p70 p60) ⟨780, 1⟩ = true := by
  decide

-- Worked Fact Pattern 3: Age 65 basic pension ($1,000) -> age 70 deferral ($1,420) -> 3% annual indexation ($1,462.60)
theorem fact_pattern_deferral_then_indexation :
    let base := (evalRule rule_CPP_46_1 [
      ("avgMonthlyPE", ⟨4000, 1⟩), ("firstAddMonthlyPE", ⟨0, 1⟩), ("secondAddMonthlyPE", ⟨0, 1⟩)
    ]).getD ⟨0, 1⟩
    let p70 := (evalRule rule_CPP_46_3_1 [("basicMonthlyAmount", base), ("adjustmentFactor", ⟨142, 100⟩)]).getD ⟨0, 1⟩
    isEq (evalRule rule_CPP_45_2 [("priorMonthlyAmount", p70), ("indexRatio", ⟨103, 100⟩)]) ⟨146260, 100⟩ = true := by
  decide

end CaLaw.Rules.CppRetirement
