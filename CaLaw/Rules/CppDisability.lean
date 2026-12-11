/-
  CaLaw.Rules.CppDisability — rendered from tools/rules_cpp-disability.py.
  DO NOT EDIT BY HAND. Re-run: python3 tools/rules_cpp-disability.py

  Block: cpp-disability (Canada Pension Plan, C-8: Part II disability
  benefits ss. 42(2), 44, 56, 59, 59.2, 69-70.1, 74-76).
  Claim issue #115. Statement hash: stmt-207a56b5.
-/
import CaLaw.Rules

set_option maxRecDepth 8192
set_option maxHeartbeats 0

namespace CaLaw.Rules.CppDisability

open CaLaw.Rules

def sectionLabels : List String := ["1", "2", "3", "4", "4.1", "5", "6", "7", "8", "9", "10", "11", "11.1", "11.2", "12", "13", "14", "14.1", "15", "15.1", "15.2", "15.3", "16", "17", "17.1", "18", "18.1", "19", "20", "21", "21.01", "21.1", "22", "23", "24", "25", "26", "26.1", "27", "27.1", "27.2", "27.3", "28", "29", "30", "31", "32", "33", "34", "35", "36", "37", "38", "39", "40", "41", "42", "43", "44", "44.1", "44.2", "45", "46", "47", "48", "48.1", "48.2", "49", "49.1", "49.2", "50", "50.1", "50.2", "51", "51.1", "51.2", "51.3", "52", "52.1", "52.2", "53", "53.1", "53.2", "53.3", "53.4", "53.5", "53.6", "54", "54.1", "54.2", "55", "55.1", "55.11", "55.2", "55.3", "56", "57", "58", "59", "59.1", "59.2", "60", "61", "62", "63", "63.1", "64", "65", "65.1", "66", "66.1", "67", "68", "68.1", "69", "70", "70.01", "70.02", "70.1", "71", "72", "73", "74", "75", "76", "76.1", "76.2", "77", "78", "78.1", "78.2", "79", "79.1", "79.2", "80", "80.1", "81", "82", "83", "84", "85", "86", "86.1", "87", "88", "89", "90", "90.1", "90.2", "91", "92", "93", "94", "95", "96", "97", "98", "99", "100", "101", "102", "103", "104", "104.01", "104.02", "104.03", "104.04", "104.05", "104.06", "104.07", "104.08", "104.09", "104.1", "104.101", "104.102", "104.11", "105", "106", "107", "107.1", "108", "108.1", "108.2", "108.3", "109", "110", "111", "111.1", "112", "113", "113.1", "114", "115", "116", "117", "118"]

def definitionIds : List String := ["CPP-42-2", "CPP-44-2", "CPP-44-2-1", "CPP-44-2-2", "CPP-44-4", "CPP-56-1", "CPP-56-2", "CPP-56-3", "CPP-56-4", "CPP-56-5", "CPP-59-1", "CPP-59-2", "CPP-59p2", "CPP-69", "CPP-70-1", "CPP-70-2", "CPP-70p01", "CPP-70p02", "CPP-74-2", "CPP-76-1"]
def rule_CPP_42_2 : Rule := {
  id := "CPP-42-2"
  provision := "42(2)"
  sectionLabel := "42"
  kind := .definition
  actor := "the Act"
  statement := "Statutory disability test: (a) a person is considered disabled only if determined in prescribed manner to have a severe and prolonged mental or physical disability — (i) 'severe' only if incapable regularly of pursuing any substantially gainful occupation, and (ii) 'prolonged' only if likely to be long continued and of indefinite duration or likely to result in death; and (b) a person is deemed to have become or to have ceased to be disabled at the time determined in prescribed manner, but in no case (including late applicants under subpara. 44(1)(b)(ii)) earlier than 15 months before the time of making any application (maximum 15-month deemed-disabled lookback). 'Substantially gainful occupation', 'incapable regularly', and prescribed determination manner (CPP Regulations) are named gaps."
  conditions := []
  overrides := [
    { kind := .deeming, target := "date a person became or ceased to be disabled, as determined in prescribed manner", targetEncoded := false, words := "a person is deemed to have become or to have ceased to be disabled at the time that is determined in the prescribed manner", note := "Fixes statutory onset and cessation dates for disability determinations under the Act." },
    { kind := .deeming, target := "date a person became disabled, capped at 15 months before application", targetEncoded := false, words := "in no case shall a person — including a contributor referred to in subparagraph 44(1)(b)(ii) — be deemed to have become disabled earlier than fifteen months before the time of the making of any application", note := "Statutorily caps retroactive deemed disability onset at 15 months before application." },
  ]
  quote := "a person shall be considered to be disabled only if he is determined in prescribed manner to have a severe and prolonged mental or physical disability, and for the purposes of this paragraph, (i) a disability is severe only if by reason thereof the person in respect of whom the determination is made is incapable regularly of pursuing any substantially gainful occupation, and (ii) a disability is prolonged only if it is determined in prescribed manner that the disability is likely to be long continued and of indefinite duration or is likely to result in death;"
  amounts := [
    ("15 months maximum retroactive deemed-disabled lookback", ⟨15, 1⟩),
  ]
}

def rule_CPP_44_1_DIS : Rule := {
  id := "CPP-44-1-DIS"
  provision := "44(1)"
  sectionLabel := "44"
  kind := .duty
  actor := "the Minister"
  statement := "Part II disability benefit entitlements: subject to Part II, (b) a disability pension shall be paid to a contributor under age 65 to whom no retirement pension is payable, who is disabled and meets (i) the minimum qualifying period (MQP), (ii) the late-application pathway, or (iii) the s. 55/55.1 credit-split savings pathway; (e) a disabled contributor's child's benefit shall be paid to each child of a disabled contributor (s. 42(1), named gap) meeting (i) MQP, (ii) late-application, or (iii) s. 55/55.1 credit-split pathway; and (h) a post-retirement disability benefit shall be paid to a disabled retirement-pension beneficiary under age 65 meeting (i) the s. 44(4) MQP ending after 2018, (ii) late-application, or (iii) s. 55/55.1 credit-split pathway. Paras. (a), (c), (d), (f), (g) and ss. 55/55.1 belong to sibling blocks (partial coverage; prose conditions marked debt)."
  conditions := [
    "Subject to Part II (including application and approval under s. 60(1), cpp-retirement)",
    "For (b): contributor is under age 65, no retirement pension is payable, disabled under s. 42(2), and satisfies (i) MQP, (ii) late-application, or (iii) s. 55/55.1 credit-split pathway",
    "For (e): child of a disabled contributor satisfying (i) MQP, (ii) late-application, or (iii) s. 55/55.1 pathway",
    "For (h): beneficiary of a retirement pension under age 65, disabled under s. 42(2), satisfying (i) s. 44(4) MQP ending after 2018, (ii) late-application, or (iii) s. 55/55.1 pathway",
  ]
  overrides := [
    { kind := .subjectTo, target := "44(2)", targetEncoded := true, words := "Subject to this Part", note := "Yields to Part II MQP, calculation, commencement, ineligibility, and application rules (ss. 44(2)/(4), 56(1), 59(1), 59.2, 69, 70(3), 70.01, 74(2), and unencoded s. 60(1))." },
    { kind := .subjectTo, target := "44(4)", targetEncoded := true, words := "Subject to this Part", note := "" },
    { kind := .subjectTo, target := "56(1)", targetEncoded := true, words := "Subject to this Part", note := "" },
    { kind := .subjectTo, target := "59(1)", targetEncoded := true, words := "Subject to this Part", note := "" },
    { kind := .subjectTo, target := "59.2", targetEncoded := true, words := "Subject to this Part", note := "" },
    { kind := .subjectTo, target := "69", targetEncoded := true, words := "Subject to this Part", note := "" },
    { kind := .subjectTo, target := "70(3)", targetEncoded := true, words := "Subject to this Part", note := "" },
    { kind := .subjectTo, target := "70.01", targetEncoded := true, words := "Subject to this Part", note := "" },
    { kind := .subjectTo, target := "74(2)", targetEncoded := true, words := "Subject to this Part", note := "" },
    { kind := .subjectTo, target := "this Part (unencoded provisions, e.g., s. 60(1))", targetEncoded := false, words := "Subject to this Part", note := "" },
  ]
  quote := "Subject to this Part, (a) a retirement pension shall be paid to a contributor who has reached sixty years of age; (b) a disability pension shall be paid to a contributor who has not reached sixty-five years of age, to whom no retirement pension is payable, who is disabled and who"
  amounts := [
    ("65 upper age limit for disability pension and PRDB", ⟨65, 1⟩),
  ]
  defLinks := ["CPP-42-2", "CPP-44-2", "CPP-44-2-2", "CPP-44-4"]
}

def rule_CPP_44_2 : Rule := {
  id := "CPP-44-2"
  provision := "44(2)"
  sectionLabel := "44"
  kind := .definition
  actor := "the Act"
  statement := "Minimum qualifying period (MQP) for disability pension and child's benefit: a contributor is deemed to meet the MQP only if they made base contributions on earnings >= basic exemption (without s. 20(2), cpp-contributions, named gap) for: (a)(i) at least 4 of the last 6 calendar years in their contributory period (or at least 4 years if fewer than 6 calendar years are in their contributory period), (a)(i.1) at least 25 calendar years in their contributory period of which at least 3 are in the last 6 calendar years, or (a)(ii) each year after the month of cessation of a previous disability benefit (para. (b) contributory-period rules starting at age 18 are partial coverage)."
  conditions := []
  overrides := [
    { kind := .deeming, target := "contributor meeting 4-of-6, 25-year/3-of-6, or post-cessation base contribution rule, as having met the MQP", targetEncoded := false, words := "is deemed to have made base contributions for not less than the minimum qualifying period only if", note := "Defines the statutory MQP contribution test for s. 44(1)(b) and s. 44(1)(e)." },
    { kind := .exception, target := "20(2)", targetEncoded := false, words := "calculated without regard to subsection 20(2)", note := "Displaces s. 20(2) basic exemption proration (cpp-contributions)." },
  ]
  quote := "a contributor is deemed to have made base contributions for not less than the minimum qualifying period only if the contributor has made base contributions during the contributor’s contributory period on earnings that are not less than the contributor’s basic exemption, calculated without regard to subsection 20(2), (i) for at least four of the last six calendar years"
  amounts := [
    ("4 minimum contribution years in standard 6-year MQP window", ⟨4, 1⟩),
    ("6 calendar years MQP lookback window", ⟨6, 1⟩),
    ("25 minimum calendar years of base contributions for 3-of-6 MQP rule", ⟨25, 1⟩),
    ("3 minimum contribution years in last 6 for 25+ year contributors", ⟨3, 1⟩),
    ("18 minimum age starting contributory period (para. (b))", ⟨18, 1⟩),
  ]
  defLinks := ["CPP-42-2"]
}

def rule_CPP_44_2_1 : Rule := {
  id := "CPP-44-2-1"
  provision := "44(2.1)"
  sectionLabel := "44"
  kind := .definition
  actor := "the Act"
  statement := "Prorated Year's Basic Exemption for late disability applications (subpara. 44(1)(b)(ii)): for the year a late applicant would have been considered disabled where base unadjusted pensionable earnings are below the Year's Basic Exemption (YBE, cpp-contributions, named gap), the basic exemption is prorated to (nonExcludedMonths / 12) x YBE. Typed formula computes ybe x ((1/12) x nonExcludedMonths)."
  conditions := [
    "Contributor is a late applicant under subparagraph 44(1)(b)(ii)",
    "Base unadjusted pensionable earnings in the disability year are less than the Year's Basic Exemption",
  ]
  overrides := []
  quote := "the basic exemption for the year in which they would have been considered to have become disabled, and in which the base unadjusted pensionable earnings are less than the relevant Year’s Basic Exemption for that year, is an amount equal to that proportion of the amount of that Year’s Basic Exemption that the number of months that would not have been excluded from the contributory period by reason of disability is of 12."
  formula := some (.mul (.var "ybe") (.rate ⟨1, 12⟩ (.var "nonExcludedMonths")))
  amounts := [
    ("12 months per year proration denominator", ⟨12, 1⟩),
  ]
  defLinks := ["CPP-42-2", "CPP-44-2"]
}

def rule_CPP_44_2_2 : Rule := {
  id := "CPP-44-2-2"
  provision := "44(2.2)"
  sectionLabel := "44"
  kind := .definition
  actor := "the Act"
  statement := "Child-rearing late-application MQP deeming: a late disability applicant (subpara. 44(1)(b)(ii)) is deemed to meet the MQP if (a) they became disabled in a month they were a family allowance recipient (s. 42(1), named gap), (b) in that year the child turned 7 and base UPE was below basic exemption (without s. 20(2), named gap), and (c) absent this subsection a disability pension would not be payable, but had they become disabled in the immediately preceding year a disability pension would have been payable under subpara. 44(1)(b)(ii) (prose conditions marked debt)."
  conditions := [
    "Contributor is a late applicant who became disabled while a family allowance recipient in the year the child turned 7",
    "Base UPE was below basic exemption (without s. 20(2))",
    "Absent s. 44(2.2) no disability pension would be payable, but had they become disabled in the immediately preceding year one would have been payable under subpara. 44(1)(b)(ii)",
  ]
  overrides := [
    { kind := .deeming, target := "child-rearing late applicant whose child turned 7 in the disability year, as meeting the MQP", targetEncoded := false, words := "is deemed to have made base contributions for not less than the minimum qualifying period for the purpose of subparagraph (1)(b)(i)", note := "Protects child-rearing contributors from losing MQP in the year a child turns 7." },
    { kind := .exception, target := "20(2)", targetEncoded := false, words := "calculated without regard to subsection 20(2)", note := "Displaces s. 20(2) basic exemption proration (cpp-contributions)." },
  ]
  quote := "A contributor referred to in subparagraph (1)(b)(ii) is deemed to have made base contributions for not less than the minimum qualifying period for the purpose of subparagraph (1)(b)(i) if"
  amounts := [
    ("7 child age in family-allowance late-application MQP rule", ⟨7, 1⟩),
  ]
  defLinks := ["CPP-42-2", "CPP-44-2"]
}

def rule_CPP_44_4 : Rule := {
  id := "CPP-44-4"
  provision := "44(4)"
  sectionLabel := "44"
  kind := .definition
  actor := "the Act"
  statement := "Minimum qualifying period (MQP) for post-retirement disability benefit (PRDB, para. 44(1)(h), and para. 44(1)(e) child's benefit when PRDB is payable): contributor is deemed to meet the MQP only if they made base contributions on earnings >= basic exemption (without s. 20(2), cpp-contributions, named gap) for (a) at least 4 of the last 6 calendar years in their contributory period, (b) at least 25 calendar years in their contributory period of which at least 3 are in the last 6 calendar years, or (c) each year after the month of cessation of a previous disability pension or PRDB."
  conditions := []
  overrides := [
    { kind := .deeming, target := "PRDB contributor meeting 4-of-6, 25-year/3-of-6, or post-cessation base contribution rule, as meeting the MQP", targetEncoded := false, words := "is deemed to have made base contributions for not less than the minimum qualifying period only if", note := "Defines the statutory MQP contribution test for s. 44(1)(h) PRDB and s. 44(1)(e) when PRDB is payable." },
    { kind := .exception, target := "20(2)", targetEncoded := false, words := "calculated without regard to subsection 20(2)", note := "Displaces s. 20(2) basic exemption proration (cpp-contributions)." },
  ]
  quote := "the contributor is deemed to have made base contributions for not less than the minimum qualifying period only if the contributor has made base contributions during their contributory period on earnings that are not less than the contributor’s basic exemption, calculated without regard to subsection 20(2), (a) for at least four of the last six calendar years"
  amounts := [
    ("4 minimum contribution years in standard 6-year PRDB MQP window", ⟨4, 1⟩),
    ("6 calendar years PRDB MQP lookback window", ⟨6, 1⟩),
    ("25 minimum calendar years of base contributions for 3-of-6 PRDB MQP rule", ⟨25, 1⟩),
    ("3 minimum contribution years in last 6 for 25+ year PRDB contributors", ⟨3, 1⟩),
  ]
  defLinks := ["CPP-42-2"]
}

def rule_CPP_56_1 : Rule := {
  id := "CPP-56-1"
  provision := "56(1)"
  sectionLabel := "56"
  kind := .definition
  actor := "the Act"
  statement := "Basic monthly amount of disability pension: consists of (a) a flat-rate benefit (s. 56(2)) PLUS (b) 75% of the contributor's retirement pension calculated as the aggregate of (i) base portion (s. 56(3)), (ii) first additional portion (s. 56(3.1), named gap), and (iii) second additional portion (s. 56(3.2), named gap). Typed formula computes flatRate + 75% x (baseRet + firstAddRet + secondAddRet)."
  conditions := []
  overrides := []
  quote := "A disability pension payable to a contributor is a basic monthly amount consisting of (a) a flat rate benefit, calculated as provided in subsection (2); and (b) 75% of the amount of the contributor’s retirement pension, which amount is calculated as the aggregate of"
  formula := some (.add (.var "flatRate") (.rate ⟨75, 100⟩ (.add (.add (.var "baseRet") (.var "firstAddRet")) (.var "secondAddRet"))))
  amounts := [
    ("75% earnings-related retirement portion in para (b)", ⟨75, 100⟩),
  ]
  defLinks := ["CPP-56-2", "CPP-56-3"]
}

def rule_CPP_56_2 : Rule := {
  id := "CPP-56-2"
  provision := "56(2)"
  sectionLabel := "56"
  kind := .definition
  actor := "the Act"
  statement := "Flat-rate disability benefit: (a) $91.06 in 1986; (b) $233.38 x 1987/1986 Pension Index ratio in 1987; (c) in 1988 and subsequent years, prior-year flat-rate benefit multiplied by the Pension Index ratio (s. 43, named gap). Typed formula computes post-1987 indexed flat-rate benefit: priorFlatRate x indexRatio."
  conditions := []
  overrides := []
  quote := "The amount of the flat rate benefit mentioned in paragraph (1)(a) is (a) in the case of a flat rate benefit commencing to be payable for a month in the year 1986, ninety-one dollars and six cents;"
  formula := some (.mul (.var "priorFlatRate") (.var "indexRatio"))
  amounts := [
    ("$91.06 historical 1986 flat-rate disability benefit", ⟨9106, 100⟩),
    ("$233.38 historical 1987 flat-rate disability benefit base", ⟨23338, 100⟩),
  ]
}

def rule_CPP_56_3 : Rule := {
  id := "CPP-56-3"
  provision := "56(3)"
  sectionLabel := "56"
  kind := .definition
  actor := "the Act"
  statement := "Base retirement-pension portion for disability pension (subpara. 56(1)(b)(i)): equals 25% of the contributor's average monthly pensionable earnings calculated under ss. 56(4)-(5). Typed formula computes 25% x avgMonthlyPE."
  conditions := []
  overrides := []
  quote := "The amount of the portion of the contributor’s retirement pension that is to be used for the purpose of subparagraph (1)(b)(i) is equal to 25% of their average monthly pensionable earnings calculated as provided in subsections (4) and (5)."
  formula := some (.rate ⟨25, 100⟩ (.var "avgMonthlyPE"))
  amounts := [
    ("25% base retirement-pension replacement rate in s. 56(3)", ⟨25, 100⟩),
  ]
  defLinks := ["CPP-56-4", "CPP-56-5"]
}

def rule_CPP_56_4 : Rule := {
  id := "CPP-56-4"
  provision := "56(4)"
  sectionLabel := "56"
  kind := .definition
  actor := "the Act"
  statement := "Average monthly pensionable earnings for disability pension (post-1997): for a contributor deemed disabled after Dec 31, 1997, subject to ss. 48(2) and 48(4) (child-rearing & general drop-outs, named gaps), equals total pensionable earnings (ss. 50-51, cpp-retirement, named gap) divided by the greater of total months in the s. 56(5) contributory period and 48 months (prose formula debt: Expr lacks variable division)."
  conditions := [
    "Contributor is deemed disabled after December 31, 1997",
  ]
  overrides := [
    { kind := .subjectTo, target := "48(2)", targetEncoded := false, words := "subject to subsections 48(2) and (4)", note := "Yields to child-rearing drop-out (s. 48(2), cpp-retirement) and general drop-out (s. 48(4), cpp-adjustments-admin)." },
    { kind := .subjectTo, target := "48(4)", targetEncoded := false, words := "subject to subsections 48(2) and (4)", note := "" },
  ]
  quote := "For the purposes of subsection (3), the average monthly pensionable earnings of a contributor who is deemed to have become disabled for the purposes of this Act after December 31, 1997 is, subject to subsections 48(2) and (4), the amount obtained by dividing (a) the contributor’s total pensionable earnings by (b) the total number of months in the contributor’s contributory period or 48, whichever is greater."
  amounts := [
    ("48 minimum divisor months for post-1997 disability AMPE", ⟨48, 1⟩),
  ]
  defLinks := ["CPP-42-2", "CPP-56-5"]
}

def rule_CPP_56_5 : Rule := {
  id := "CPP-56-5"
  provision := "56(5)"
  sectionLabel := "56"
  kind := .definition
  actor := "the Act"
  statement := "Disability contributory period (for s. 56(4)): starts the later of Jan 1, 1966 and age 18, ends with the month determined disabled under s. 44(1)(b), excluding prior disability months (para. (c)) and post-1977 child-rearing months (para. (d), partial coverage)."
  conditions := []
  overrides := []
  quote := "For the purposes of subsection (4), the contributory period of a contributor is the period (a) commencing January 1, 1966 or when he reaches eighteen years of age, whichever is the later, and (b) ending with the month in which he is determined to have become disabled for the purpose of paragraph 44(1)(b),"
  amounts := [
    ("18 minimum age starting disability contributory period", ⟨18, 1⟩),
  ]
  defLinks := ["CPP-42-2"]
}

def rule_CPP_59_1 : Rule := {
  id := "CPP-59-1"
  provision := "59(1)"
  sectionLabel := "59"
  kind := .definition
  actor := "the Act"
  statement := "Disabled contributor's child's benefit (full-time / under-18 dependent child): except for part-time students under s. 59(2), basic monthly amount is (a) $113.14 in 1991, (b) $113.14 indexed + $35 in 1992, and (c) in 1993 and subsequent years, prior-year amount multiplied by the Pension Index ratio (s. 43, named gap). Typed formula computes post-1992 indexed benefit: priorChildBenefit x indexRatio (also governs orphan's benefit in cpp-survivor-death)."
  conditions := []
  overrides := [
    { kind := .exception, target := "59(2)", targetEncoded := true, words := "Except in the case of a dependent child described in subparagraph (b)(ii) of the definition dependent child in subsection 42(1)", note := "Carves out part-time post-secondary students, who receive 50% under subsection 59(2)." },
  ]
  quote := "Except in the case of a dependent child described in subparagraph (b)(ii) of the definition dependent child in subsection 42(1), a disabled contributor’s child’s benefit payable to the child of a disabled contributor and an orphan’s benefit payable to the orphan of a contributor, is a basic monthly amount consisting of"
  formula := some (.mul (.var "priorChildBenefit") (.var "indexRatio"))
  amounts := [
    ("$113.14 historical 1991 child's benefit base", ⟨11314, 100⟩),
    ("$35 historical 1992 child's benefit addition", ⟨35, 1⟩),
  ]
}

def rule_CPP_59_2 : Rule := {
  id := "CPP-59-2"
  provision := "59(2)"
  sectionLabel := "59"
  kind := .definition
  actor := "the Act"
  statement := "Part-time student disabled contributor's child's benefit: for a part-time post-secondary dependent child (subpara. (b)(ii) of s. 42(1) definition, named gap), basic monthly amount equals 50% of the full para. 59(1)(c) amount. Typed formula computes 50% x fullChildBenefit."
  conditions := [
    "Dependent child is a part-time student described in subpara. (b)(ii) of the s. 42(1) definition of dependent child",
  ]
  overrides := []
  quote := "In the case of a dependent child described in subparagraph (b)(ii) of the definition dependent child in subsection 42(1), a disabled contributor’s child’s benefit payable to the child of a disabled contributor and an orphan’s benefit payable to the orphan of a contributor, is a basic monthly amount equal to 50% of the amount that would otherwise be calculated under paragraph (1)(c)."
  formula := some (.rate ⟨50, 100⟩ (.var "fullChildBenefit"))
  amounts := [
    ("50% part-time student child's benefit rate", ⟨50, 100⟩),
  ]
  defLinks := ["CPP-59-1"]
}

def rule_CPP_59p2 : Rule := {
  id := "CPP-59p2"
  provision := "59.2"
  sectionLabel := "59.2"
  kind := .definition
  actor := "the Act"
  statement := "Post-retirement disability benefit (PRDB) amount: basic monthly amount is (a) $485.20 x 2019/2018 Pension Index ratio in 2019, and (b) in 2020 and subsequent years, prior-year PRDB multiplied by the Pension Index ratio (s. 43, named gap). Typed formula computes post-2019 indexed PRDB: priorPrdb x indexRatio."
  conditions := []
  overrides := []
  quote := "A post-retirement disability benefit payable to a contributor is a basic monthly amount that is (a) in the case of a benefit payable for a month in the year 2019, an amount calculated by multiplying (i) $485.20 by (ii) the ratio that the Pension Index for 2019 bears to the Pension Index for 2018;"
  formula := some (.mul (.var "priorPrdb") (.var "indexRatio"))
  amounts := [
    ("$485.20 historical 2019 PRDB base amount", ⟨48520, 100⟩),
  ]
}

def rule_CPP_69 : Rule := {
  id := "CPP-69"
  provision := "69"
  sectionLabel := "69"
  kind := .definition
  actor := "the Act"
  statement := "Commencement of disability pension: subject to s. 62 (named gap), payable monthly commencing with the 4th month following the month the applicant became disabled (3-month waiting period), EXCEPT if the applicant received a CPP or provincial disability pension within the prior 5 years: (a) payable the month next following disability, and (b) the 15-month lookback in para. 42(2)(b) is read as 12 months (prose conditions marked debt)."
  conditions := [
    "Payment of a disability pension is approved",
  ]
  overrides := [
    { kind := .subjectTo, target := "62", targetEncoded := false, words := "Subject to section 62", note := "Yields to late-approval payment rules in s. 62 (outside this slice)." },
    { kind := .exception, target := "42(2)", targetEncoded := true, words := "the reference to “fifteen months” in paragraph 42(2)(b) shall be read as a reference to “twelve months”", note := "Reduces the s. 42(2)(b) retroactive deemed-disabled cap from 15 months to 12 months for repeat disability recipients within 5 years." },
  ]
  quote := "Subject to section 62, where payment of a disability pension is approved, the pension is payable for each month commencing with the fourth month following the month in which the applicant became disabled, except that where the applicant was, at any time during the five year period next before the month in which the applicant became disabled"
  amounts := [
    ("4th month following disability onset standard commencement", ⟨4, 1⟩),
    ("5 year lookback for prior disability pension waiver of waiting period", ⟨5, 1⟩),
    ("12 months reduced retroactive deemed-disabled lookback for repeat disability within 5 years", ⟨12, 1⟩),
  ]
  defLinks := ["CPP-42-2"]
}

def rule_CPP_70_1 : Rule := {
  id := "CPP-70-1"
  provision := "70(1)"
  sectionLabel := "70"
  kind := .definition
  actor := "the Act"
  statement := "Cessation of disability pension: ceases with the payment for (a) the month the beneficiary ceases to be disabled, (b) the month immediately before commencing a retirement pension under CPP or a provincial plan, (c) the month the beneficiary reaches age 65, or (d) the month of death."
  conditions := []
  overrides := []
  quote := "A disability pension ceases to be payable with the payment (a) for the month in which the beneficiary ceases to be disabled; (b) for the month immediately preceding the month in which the beneficiary commences to receive a retirement pension under this Act or under a provincial pension plan; (c) for the month in which the beneficiary reaches sixty-five years of age; or (d) for the month in which the beneficiary dies."
  amounts := [
    ("65 age at which disability pension ceases and converts", ⟨65, 1⟩),
  ]
  defLinks := ["CPP-42-2"]
}

def rule_CPP_70_2 : Rule := {
  id := "CPP-70-2"
  provision := "70(2)"
  sectionLabel := "70"
  kind := .definition
  actor := "the Act"
  statement := "Automatic conversion to retirement pension at age 65: where a disability pension ceases because the beneficiary reaches age 65, an application under s. 60 (cpp-retirement) is deemed made and received in the age-65 month for a retirement pension commencing the following month (prose conditions marked debt)."
  conditions := [
    "Disability pension ceases because beneficiary reaches age 65",
  ]
  overrides := [
    { kind := .deeming, target := "section 60 retirement pension application, deemed made and received in the age-65 month", targetEncoded := false, words := "an application under section 60 shall be deemed to have been made by and received from that person, in the month in which he reached that age", note := "Automatically converts a disability pension into a retirement pension at age 65 without a new application." },
  ]
  quote := "Where a disability pension ceases to be payable to a person by reason of his having reached sixty-five years of age, an application under section 60 shall be deemed to have been made by and received from that person, in the month in which he reached that age, for a retirement pension to commence with the month following that month."
  amounts := [
    ("65 automatic conversion age to retirement pension", ⟨65, 1⟩),
  ]
}

def rule_CPP_70_3 : Rule := {
  id := "CPP-70-3"
  provision := "70(3)"
  sectionLabel := "70"
  kind := .prohibition
  actor := "a person who has commenced receiving a retirement pension"
  statement := "Ineligibility for disability pension after retirement commencement: a person who commences to receive a retirement pension under CPP or a provincial pension plan is thereafter ineligible to apply or re-apply at any time for a CPP disability pension, EXCEPT as provided in s. 66.1 (cancellation within the prescribed period under s. 66.1, cpp-retirement / CPP Regulations) or a substantially similar provincial provision (prose conditions marked debt)."
  conditions := [
    "Person has commenced receiving a retirement pension under CPP or a provincial pension plan",
    "Section 66.1 (or substantially similar provincial cancellation provision) does not apply",
  ]
  overrides := [
    { kind := .exception, target := "66.1", targetEncoded := false, words := "except as provided in section 66.1 or in a substantially similar provision of a provincial pension plan", note := "Preserves ability to cancel a retirement pension within the prescribed window under s. 66.1 (cpp-retirement) and apply for disability." },
  ]
  quote := "A person who commences to receive a retirement pension under this Act or under a provincial pension plan is thereafter ineligible to apply or re-apply, at any time, for a disability pension under this Act, except as provided in section 66.1 or in a substantially similar provision of a provincial pension plan, as the case may be."
}

def rule_CPP_70p01 : Rule := {
  id := "CPP-70p01"
  provision := "70.01"
  sectionLabel := "70.01"
  kind := .definition
  actor := "the Act"
  statement := "Commencement of post-retirement disability benefit (PRDB): subject to s. 62 (named gap), payable monthly commencing with the 4th month following the post-Dec 2018 month the applicant became disabled, EXCEPT if the applicant received a CPP/provincial disability pension or PRDB within the prior 5 years: (a) payable the month next following disability, and (b) the 15-month lookback in para. 42(2)(b) is read as 12 months (prose conditions marked debt)."
  conditions := [
    "Payment of a post-retirement disability benefit is approved",
  ]
  overrides := [
    { kind := .subjectTo, target := "62", targetEncoded := false, words := "Subject to section 62", note := "Yields to late-approval payment rules in s. 62 (outside this slice)." },
    { kind := .exception, target := "42(2)", targetEncoded := true, words := "the reference to “fifteen months” in paragraph 42(2)(b) shall be read as a reference to “twelve months”", note := "Reduces the s. 42(2)(b) retroactive deemed-disabled cap from 15 months to 12 months for repeat disability/PRDB recipients within 5 years." },
  ]
  quote := "Subject to section 62, if payment of a post-retirement disability benefit is approved, the benefit is payable for each month commencing with the fourth month following the month after December 2018 in which the applicant became disabled, except that if the applicant was, at any time during the five-year period next before the month in which the applicant became disabled"
  amounts := [
    ("4th month following disability onset standard PRDB commencement", ⟨4, 1⟩),
    ("5 year lookback for prior disability/PRDB waiver of waiting period", ⟨5, 1⟩),
    ("12 months reduced retroactive deemed-disabled lookback for repeat disability/PRDB within 5 years", ⟨12, 1⟩),
  ]
  defLinks := ["CPP-42-2"]
}

def rule_CPP_70p02 : Rule := {
  id := "CPP-70p02"
  provision := "70.02"
  sectionLabel := "70.02"
  kind := .definition
  actor := "the Act"
  statement := "Cessation of post-retirement disability benefit (PRDB): ceases with the payment for (a) the month the beneficiary ceases to be disabled, (b) the month the beneficiary reaches age 65, or (c) the month of death."
  conditions := []
  overrides := []
  quote := "A post-retirement disability benefit ceases to be payable with the payment (a) for the month in which the beneficiary ceases to be disabled; (b) for the month in which the beneficiary reaches 65 years of age; or (c) for the month in which the beneficiary dies."
  amounts := [
    ("65 age at which PRDB ceases", ⟨65, 1⟩),
  ]
  defLinks := ["CPP-42-2"]
}

def rule_CPP_70p1_1 : Rule := {
  id := "CPP-70p1-1"
  provision := "70.1(1)"
  sectionLabel := "70.1"
  kind := .permission
  actor := "a former disability pension or PRDB recipient who returned to work"
  statement := "Fast-track disability reinstatement: subject to s. 70.1, a person whose disability pension or PRDB ceased because they returned to work is entitled to reinstatement if, within 2 years after the cessation month, they become incapable again of working. Remaining reinstatement rules in ss. 70.1(3)-(10) are named gaps (prose conditions marked debt)."
  conditions := [
    "Subject to section 70.1",
    "Person ceased receiving a disability pension or PRDB due to returning to work",
    "Person becomes incapable again of working within 2 years after the cessation month",
  ]
  overrides := [
    { kind := .subjectTo, target := "70.1(2)", targetEncoded := true, words := "Subject to this section", note := "Subject to request procedures in s. 70.1(2) and remaining reinstatement rules in ss. 70.1(3)-(10) (outside this slice)." },
    { kind := .subjectTo, target := "70.1(3) to (10)", targetEncoded := false, words := "Subject to this section", note := "" },
  ]
  quote := "Subject to this section, a person who has ceased to receive a disability pension or a post-retirement disability benefit because they have returned to work is entitled to have that pension or benefit reinstated if, within two years after the month in which they ceased to receive it, they become incapable again of working."
  amounts := [
    ("2 years fast-track disability reinstatement window", ⟨2, 1⟩),
  ]
}

def rule_CPP_70p1_2 : Rule := {
  id := "CPP-70p1-2"
  provision := "70.1(2)"
  sectionLabel := "70.1"
  kind := .duty
  actor := "a person requesting reinstatement of a disability pension or PRDB"
  statement := "Reinstatement request procedure: a reinstatement request shall be made to the Minister in accordance with the regulations (CPP Regulations, named gap); ss. 60(2), (4), (5), and (8)-(12) apply with necessary modifications (named gaps; prose conditions marked debt)."
  conditions := [
    "Person requests reinstatement under section 70.1",
  ]
  overrides := [
    { kind := .subjectTo, target := "60(2), (4), (5) and (8) to (12)", targetEncoded := false, words := "Subsections 60(2), (4), (5) and (8) to (12) apply to the request, with any modifications that the circumstances require.", note := "Incorporates s. 60 application/incapacity rules (FR: 'est assujettie ... aux paragraphes 60(2), (4), (5) et (8) à (12)'; outside this slice)." },
  ]
  quote := "A request by a person for reinstatement of a disability pension or a post-retirement disability benefit shall be made to the Minister in accordance with the regulations."
}

def rule_CPP_74_1 : Rule := {
  id := "CPP-74-1"
  provision := "74(1)"
  sectionLabel := "74"
  kind := .permission
  actor := "a disabled contributor's child (or eligible payee person or agency)"
  statement := "Application for disabled contributor's child's benefit: may be made on behalf of the child by the child or by any other person or agency to whom the benefit would be payable under Part II if approved (also covers orphan's benefit in cpp-survivor-death; prose conditions marked debt)."
  conditions := [
    "Application is made on behalf of a disabled contributor's child",
  ]
  overrides := []
  quote := "An application for a disabled contributor’s child’s benefit or orphan’s benefit may be made on behalf of a disabled contributor’s child or orphan by the child or orphan or by any other person or agency to whom the benefit would, if the application were approved, be payable under this Part."
}

def rule_CPP_74_2 : Rule := {
  id := "CPP-74-2"
  provision := "74(2)"
  sectionLabel := "74"
  kind := .definition
  actor := "the Act"
  statement := "Commencement of disabled contributor's child's benefit: subject to s. 62 (named gap), where approved, payable monthly commencing with the later of (i) the month the contributor's disability pension (CPP or provincial) or PRDB commences, and (ii) the month following the month the child was born or became a child of the contributor, but in no case earlier than the 12th month preceding the month following the month in which the application was received (maximum 11 months retroactive; para. (b) orphan's benefit belongs to cpp-survivor-death; prose conditions marked debt)."
  conditions := [
    "Payment of a disabled contributor's child's benefit is approved",
  ]
  overrides := [
    { kind := .subjectTo, target := "62", targetEncoded := false, words := "Subject to section 62", note := "Yields to late-approval payment rules in s. 62 (outside this slice)." },
  ]
  quote := "Subject to section 62, where payment of a disabled contributor’s child’s benefit or orphan’s benefit in respect of a contributor is approved, the benefit is payable for each month commencing with, (a) in the case of a disabled contributor’s child’s benefit, the later of"
  amounts := [
    ("12th month preceding month following application receipt maximum retroactivity cap", ⟨12, 1⟩),
  ]
}

def rule_CPP_75_1 : Rule := {
  id := "CPP-75-1"
  provision := "75(1)"
  sectionLabel := "75"
  kind := .duty
  actor := "the Minister"
  statement := "Payee for under-18 child's benefit: where a disabled contributor's child's benefit is payable to a child under age 18, payment must be made to the person or agency having decision-making responsibility for the child, or if none, to any person or agency the Minister directs (presumption in s. 75(2) is a named gap; prose conditions marked debt)."
  conditions := [
    "Disabled contributor's child's benefit is payable to a child who has not reached 18 years of age",
  ]
  overrides := []
  quote := "If a disabled contributor’s child’s benefit is payable to a child of a disabled contributor or an orphan’s benefit is payable to an orphan of a contributor and the child or orphan has not reached 18 years of age, payment of the benefit must be made to the person or agency having decision-making responsibility for the child or orphan,"
  amounts := [
    ("18 age threshold for direct payment vs custodian payee", ⟨18, 1⟩),
  ]
}

def rule_CPP_76_1 : Rule := {
  id := "CPP-76-1"
  provision := "76(1)"
  sectionLabel := "76"
  kind := .definition
  actor := "the Act"
  statement := "Cessation of disabled contributor's child's benefit: ceases with the payment for the month in which (a) the child ceases to be a dependent child (s. 42(1), named gap), (b) the child dies, (c) the contributor's disability pension or PRDB ceases for any reason other than reaching age 65, (d) the child is adopted by someone other than the contributor or spouse/partner (unless maintained as defined by regulation, named gap), or (e) the contributor ceases to have parenting time/decision-making responsibility (para. (e) partial coverage)."
  conditions := []
  overrides := []
  quote := "A disabled contributor’s child’s benefit ceases to be payable with the payment for the month in which (a) the child ceases to be a dependent child; (b) the child dies; (c) the contributor’s disability pension or post-retirement disability benefit ceases to be payable for any reason other than that the contributor has reached 65 years of age;"
  amounts := [
    ("65 age exception preserving child's benefit on conversion", ⟨65, 1⟩),
  ]
}

def rules : List Rule := [rule_CPP_42_2, rule_CPP_44_1_DIS, rule_CPP_44_2, rule_CPP_44_2_1, rule_CPP_44_2_2, rule_CPP_44_4, rule_CPP_56_1, rule_CPP_56_2, rule_CPP_56_3, rule_CPP_56_4, rule_CPP_56_5, rule_CPP_59_1, rule_CPP_59_2, rule_CPP_59p2, rule_CPP_69, rule_CPP_70_1, rule_CPP_70_2, rule_CPP_70_3, rule_CPP_70p01, rule_CPP_70p02, rule_CPP_70p1_1, rule_CPP_70p1_2, rule_CPP_74_1, rule_CPP_74_2, rule_CPP_75_1, rule_CPP_76_1]

def cppDisabilityRules : List Rule := rules

theorem ids_unique : idsUnique rules = true := by decide
theorem sections_exist : sectionsExist sectionLabels rules = true := by decide
theorem provisions_match_sections : provisionsMatchSections rules = true := by decide
theorem quotes_present : quotesPresent rules = true := by decide
theorem overrides_resolve : overridesResolve rules = true := by decide
theorem def_links_resolve : defLinksResolve definitionIds rules = true := by decide
theorem combo_edge_1 : edgeExists rules "CPP-44-1-DIS" "44(2)" .subjectTo = true := by decide
theorem combo_edge_2 : edgeExists rules "CPP-44-1-DIS" "44(4)" .subjectTo = true := by decide
theorem combo_edge_3 : edgeExists rules "CPP-44-1-DIS" "56(1)" .subjectTo = true := by decide
theorem combo_edge_4 : edgeExists rules "CPP-44-1-DIS" "59(1)" .subjectTo = true := by decide
theorem combo_edge_5 : edgeExists rules "CPP-44-1-DIS" "59.2" .subjectTo = true := by decide
theorem combo_edge_6 : edgeExists rules "CPP-44-1-DIS" "69" .subjectTo = true := by decide
theorem combo_edge_7 : edgeExists rules "CPP-44-1-DIS" "70(3)" .subjectTo = true := by decide
theorem combo_edge_8 : edgeExists rules "CPP-44-1-DIS" "70.01" .subjectTo = true := by decide
theorem combo_edge_9 : edgeExists rules "CPP-44-1-DIS" "74(2)" .subjectTo = true := by decide
theorem combo_edge_10 : edgeExists rules "CPP-59-1" "59(2)" .exception = true := by decide

/-! ## Golden cases and worked fact-pattern theorems (kernel-checked by decide) -/

private def evalRule (r : Rule) (env : List (String × Amount)) : Option Amount :=
  r.formula.map (evalExpr env)

private def isEq (a : Option Amount) (b : Amount) : Bool :=
  match a with
  | some x => amountEq x b
  | none => false

-- 1. s. 44(2.1): prorated YBE ($3,500) for 6 non-excluded months = $1,750
theorem golden_44_2_1_prorated_ybe :
    isEq (evalRule rule_CPP_44_2_1 [("ybe", ⟨3500, 1⟩), ("nonExcludedMonths", ⟨6, 1⟩)]) ⟨1750, 1⟩ = true := by
  decide

-- 2. s. 56(1): disability pension = $600 flat rate + 75% x ($1,000 base + $200 tier1 + $0 tier2) = $1,500
theorem golden_56_1_disability_pension :
    isEq (evalRule rule_CPP_56_1 [
      ("flatRate", ⟨600, 1⟩), ("baseRet", ⟨1000, 1⟩),
      ("firstAddRet", ⟨200, 1⟩), ("secondAddRet", ⟨0, 1⟩)
    ]) ⟨1500, 1⟩ = true := by
  decide

-- 3. s. 56(2): indexed flat-rate disability benefit ($600 x 1025/1000 = $615)
theorem golden_56_2_flat_rate_index :
    isEq (evalRule rule_CPP_56_2 [("priorFlatRate", ⟨600, 1⟩), ("indexRatio", ⟨1025, 1000⟩)]) ⟨615, 1⟩ = true := by
  decide

-- 4. s. 56(3): base retirement portion for disability pension (25% x $4,000 AMPE = $1,000)
theorem golden_56_3_base_portion :
    isEq (evalRule rule_CPP_56_3 [("avgMonthlyPE", ⟨4000, 1⟩)]) ⟨1000, 1⟩ = true := by
  decide

-- 5. s. 59(1): indexed disabled contributor's child's benefit ($300 x 102/100 = $306)
theorem golden_59_1_child_benefit :
    isEq (evalRule rule_CPP_59_1 [("priorChildBenefit", ⟨300, 1⟩), ("indexRatio", ⟨102, 100⟩)]) ⟨306, 1⟩ = true := by
  decide

-- 6. s. 59(2): part-time student child's benefit = 50% of $306 = $153
theorem golden_59_2_part_time_student :
    isEq (evalRule rule_CPP_59_2 [("fullChildBenefit", ⟨306, 1⟩)]) ⟨153, 1⟩ = true := by
  decide

-- 7. s. 59.2: indexed post-retirement disability benefit ($500 x 103/100 = $515)
theorem golden_59p2_prdb_index :
    isEq (evalRule rule_CPP_59p2 [("priorPrdb", ⟨500, 1⟩), ("indexRatio", ⟨103, 100⟩)]) ⟨515, 1⟩ = true := by
  decide

-- Worked Fact Pattern 1: End-to-end disability pension (s. 56(3) base $4,000 AMPE -> $1,000 -> s. 56(1) with $600 flat rate = $1,350)
theorem fact_pattern_end_to_end_disability :
    let baseRet := (evalRule rule_CPP_56_3 [("avgMonthlyPE", ⟨4000, 1⟩)]).getD ⟨0, 1⟩
    isEq (evalRule rule_CPP_56_1 [
      ("flatRate", ⟨600, 1⟩), ("baseRet", baseRet),
      ("firstAddRet", ⟨0, 1⟩), ("secondAddRet", ⟨0, 1⟩)
    ]) ⟨1350, 1⟩ = true := by
  decide

-- Worked Fact Pattern 2: Full-time child ($306) vs part-time student child ($153) under ss. 59(1)-(2)
theorem fact_pattern_child_full_vs_part_time :
    let full := (evalRule rule_CPP_59_1 [("priorChildBenefit", ⟨300, 1⟩), ("indexRatio", ⟨102, 100⟩)]).getD ⟨0, 1⟩
    let part := (evalRule rule_CPP_59_2 [("fullChildBenefit", full)]).getD ⟨0, 1⟩
    amountEq (amountSub full part) ⟨153, 1⟩ = true := by
  decide

-- Worked Fact Pattern 3: 12 non-excluded months under s. 44(2.1) recovers full $3,500 YBE
theorem fact_pattern_prorated_ybe_full_year :
    isEq (evalRule rule_CPP_44_2_1 [("ybe", ⟨3500, 1⟩), ("nonExcludedMonths", ⟨12, 1⟩)]) ⟨3500, 1⟩ = true := by
  decide

end CaLaw.Rules.CppDisability
