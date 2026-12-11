/-
  CaLaw.Rules.International — rendered from tools/rules_ita-international.py.
  DO NOT EDIT BY HAND. Re-run: python3 tools/rules_ita-international.py

  Block: ita-international (Income Tax Act, I-3.3: Part XIII ss. 212-218.3
  and foreign affiliate rules ss. 90-95, 113). Claim issue #97.
  Statement hash: stmt-db3056e9.
-/
import CaLaw.Rules

set_option maxRecDepth 8192
set_option maxHeartbeats 0

namespace CaLaw.Rules.International

open CaLaw.Rules

def sectionLabels : List String := ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "10.1", "11", "12", "12.1", "12.2", "12.3", "12.4", "12.5", "12.6", "12.7", "13", "14", "15", "15.1", "15.2", "16", "16.1", "17", "17.1", "18", "18.1", "18.2", "18.21", "18.3", "18.4", "19", "19.01", "19.1", "20", "20.01", "20.1", "20.2", "20.3", "20.4", "21", "22", "23", "24", "24.1", "25", "26", "27", "27.1", "28", "29", "30", "31", "32", "32.1", "33.1", "34", "34.1", "34.2", "34.3", "35", "36", "37", "37.1", "37.2", "37.3", "38", "38.1", "38.2", "39", "39.1", "40", "41", "42", "43", "43.1", "44", "44.1", "45", "46", "47", "47.1", "48", "48.1", "49", "49.1", "50", "51", "51.1", "52", "53", "54", "54.1", "54.2", "55", "56", "56.1", "56.2", "56.3", "56.4", "57", "58", "59", "59.1", "60", "60.001", "60.01", "60.011", "60.02", "60.021", "60.022", "60.03", "60.1", "60.11", "60.2", "61", "61.1", "61.2", "61.3", "61.4", "62", "63", "64", "64.01", "64.1", "65", "66", "66.1", "66.2", "66.21", "66.3", "66.4", "66.5", "66.6", "66.7", "66.8", "67", "67.1", "67.2", "67.3", "67.4", "67.41", "67.5", "67.6", "67.7", "68", "69", "70", "72", "73", "74.1", "74.2", "74.3", "74.4", "74.5", "75", "75.1", "75.2", "76", "76.1", "77", "78", "79", "79.1", "80", "80.01", "80.02", "80.03", "80.04", "80.1", "80.2", "80.3", "80.4", "80.5", "80.6", "81", "82", "83", "84", "84.1", "84.2", "85", "85.1", "86", "86.1", "87", "88", "88.1", "89", "90", "91", "92", "93", "93.1", "93.2", "93.3", "93.4", "94", "94.1", "94.2", "95", "96", "97", "98", "98.1", "98.2", "99", "100", "101", "102", "103", "104", "105", "106", "107", "107.1", "107.2", "107.3", "107.4", "108", "110", "110.1", "110.2", "110.4", "110.5", "110.6", "110.61", "110.62", "110.7", "111", "111.1", "112", "113", "114", "114.1", "114.2", "115", "115.1", "115.2", "116", "117", "117.1", "118", "118.01", "118.02", "118.03", "118.031", "118.04", "118.041", "118.05", "118.06", "118.07", "118.1", "118.2", "118.3", "118.4", "118.5", "118.6", "118.61", "118.62", "118.7", "118.8", "118.81", "118.9", "118.91", "118.92", "118.93", "118.94", "118.95", "119", "119.1", "120", "120.1", "120.2", "120.3", "120.31", "120.4", "121", "122", "122.1", "122.2", "122.3", "122.5", "122.51", "122.6", "122.61", "122.62", "122.63", "122.64", "122.7", "122.71", "122.72", "122.8", "122.9", "122.91", "122.92", "122.93", "123", "123.1", "123.2", "123.3", "123.4", "123.5", "123.6", "124", "125", "125.1", "125.11", "125.2", "125.21", "125.3", "125.4", "125.5", "125.6", "125.7", "126", "126.1", "127", "127.1", "127.2", "127.3", "127.4", "127.41", "127.42", "127.421", "127.43", "127.44", "127.45", "127.46", "127.47", "127.48", "127.49", "127.491", "127.5", "127.51", "127.52", "127.53", "127.531", "127.54", "127.55", "128", "128.1", "128.2", "128.3", "129", "130", "130.1", "131", "132", "132.1", "132.11", "132.2", "133", "134", "134.1", "134.2", "135", "135.1", "135.2", "136", "137", "137.1", "137.2", "138", "138.1", "138.2", "139", "139.1", "139.2", "140", "141", "141.1", "142", "142.1", "142.2", "142.3", "142.4", "142.5", "142.51", "142.6", "142.7", "143", "143.1", "143.2", "143.3", "143.4", "144", "144.1", "145", "146", "146.01", "146.02", "146.1", "146.2", "146.3", "146.4", "146.5", "146.6", "147", "147.1", "147.2", "147.3", "147.4", "147.5", "148", "148.1", "149", "149.01", "149.1", "149.2", "150", "150.1", "151", "152", "153", "154", "155", "156", "156.1", "157", "157.1", "158", "159", "160", "160.01", "160.1", "160.2", "160.21", "160.3", "160.4", "160.5", "161", "161.1", "161.2", "161.3", "161.4", "162", "163", "163.1", "163.2", "163.3", "164", "164.1", "165", "166", "166.1", "166.2", "167", "168", "168.1", "169", "170", "171", "172", "173", "174", "175", "176", "179", "179.1", "180", "180.01", "180.1", "180.2", "181", "181.1", "181.2", "181.3", "181.4", "181.5", "181.6", "181.7", "181.71", "181.8", "181.9", "182", "183", "183.1", "183.2", "183.3", "183.4", "184", "185", "185.1", "185.2", "186", "186.1", "186.2", "187", "187.1", "187.2", "187.3", "187.4", "187.5", "187.6", "187.61", "187.7", "188", "188.1", "188.2", "189", "190", "190.1", "190.11", "190.12", "190.13", "190.14", "190.15", "190.16", "190.17", "190.2", "190.21", "190.211", "190.22", "190.23", "190.24", "191", "191.1", "191.2", "191.3", "191.4", "191.5", "191.6", "192", "193", "194", "195", "196", "197", "198", "199", "200", "201", "202", "203", "204", "204.1", "204.2", "204.3", "204.4", "204.5", "204.6", "204.7", "204.8", "204.81", "204.82", "204.83", "204.84", "204.841", "204.85", "204.86", "204.87", "204.9", "204.91", "204.92", "204.93", "204.94", "205", "206", "206.1", "206.2", "206.3", "206.4", "207", "207.01", "207.02", "207.021", "207.022", "207.03", "207.04", "207.05", "207.06", "207.061", "207.062", "207.07", "207.1", "207.2", "207.3", "207.31", "207.4", "207.5", "207.6", "207.61", "207.62", "207.63", "207.64", "207.65", "207.7", "207.71", "207.8", "207.9", "208", "209", "210", "210.1", "210.2", "210.3", "211", "211.1", "211.2", "211.3", "211.4", "211.5", "211.6", "211.7", "211.8", "211.81", "211.82", "211.9", "211.91", "211.92", "211.93", "211.94", "211.95", "212", "212.1", "212.2", "212.3", "213", "214", "215", "216", "216.1", "217", "218", "218.1", "218.2", "218.3", "219", "219.1", "219.2", "219.3", "220", "221", "221.01", "221.1", "221.2", "222", "222.1", "223", "223.1", "224", "224.1", "224.2", "224.3", "225", "225.1", "225.2", "226", "227", "227.1", "228", "229.1", "230", "230.1", "231", "231.1", "231.2", "231.3", "231.31", "231.32", "231.4", "231.5", "231.6", "231.7", "231.8", "232", "233", "233.1", "233.2", "233.3", "233.4", "233.5", "233.6", "233.7", "233.8", "234", "235", "236", "237", "237.1", "237.2", "237.3", "237.4", "237.5", "238", "239", "239.1", "240", "241", "242", "243", "244", "244.1", "244.2", "244.3", "244.4", "244.5", "244.6", "244.7", "245", "246", "247", "248", "249", "249.1", "250", "250.1", "251", "251.1", "251.2", "252", "252.1", "253", "253.1", "254", "255", "256", "256.1", "257", "258", "259", "260", "261", "262", "263", "264", "265", "266", "267", "268", "269", "270", "271", "272", "273", "274", "275", "276", "277", "278", "279", "280", "281", "282", "283", "284", "285", "286", "287", "288", "289", "290", "291", "292", "293", "294", "295"]

def definitionIds : List String := ["ITA-212-13-1", "ITA-212-13-2", "ITA-212.1-1-1", "ITA-214-3", "ITA-95-1-FA", "ITA-95-1-CFA", "ITA-95-1-RTF", "ITA-95-1-FAPI", "ITA-95-4-DEP", "ITA-95-4-EP"]
def rule_ITA_212_1 : Rule := {
  id := "ITA-212-1"
  provision := "212(1)"
  sectionLabel := "212"
  kind := .duty
  actor := "every non-resident person receiving specified Canadian-source passive amounts"
  statement := "Every non-resident person shall pay a Part XIII income tax of 25% on every amount that a person resident in Canada pays or credits (or is deemed by Part I to pay or credit) to the non-resident as, on account or in lieu of payment of, or in satisfaction of: (a) management or administration fees, (b) non-arm's length (non-fully-exempt) or participating debt interest, (c) estate or trust income, (d) rents, royalties, or similar payments, and enumerated retirement/benefit payments (including pensions, RRSPs, RRIFs). Typed formula computes 25% x amount. Bilateral tax treaty reductions, detailed paragraph carve-outs, and 'can reasonably be considered' standards are named gaps (partial coverage; prose conditions marked debt)."
  conditions := [
    "Payee is a non-resident person",
    "Payer is a person resident in Canada (or deemed resident under Part XIII, e.g. ss. 212(13.1)/(13.2))",
    "Payment falls within an enumerated paragraph of subsection 212(1) and is not excluded by an internal carve-out (e.g. fully exempt arm's length interest)",
  ]
  overrides := [
    { kind := .exception, target := "212(5)", targetEncoded := true, words := "an amount to which subsection (5) would apply", note := "Subparagraph 212(1)(d)(xii) excludes film/video rights governed by subsection 212(5) from paragraph 212(1)(d)." },
  ]
  quote := "Every non-resident person shall pay an income tax of 25% on every amount that a person resident in Canada pays or credits, or is deemed by Part I to pay or credit, to the non-resident person as, on account or in lieu of payment of, or in satisfaction of,"
  formula := some (.rate ⟨25, 100⟩ (.var "amount"))
  amounts := [
    ("25% Part XIII statutory withholding rate", ⟨25, 100⟩),
  ]
}

def rule_ITA_212_2 : Rule := {
  id := "ITA-212-2"
  provision := "212(2)"
  sectionLabel := "212"
  kind := .duty
  actor := "every non-resident person receiving dividends from a Canadian resident corporation"
  statement := "Every non-resident person shall pay a Part XIII income tax of 25% on every amount that a corporation resident in Canada pays or credits (or is deemed by Part I or Part XIV to pay or credit) to the non-resident as (a) a taxable dividend (other than a capital gains dividend under ss. 130.1(4), 131(1), or 133(7.1)) or (b) a capital dividend. Typed formula computes 25% x dividend. Bilateral tax treaty rate reductions and external capital gains dividend definitions are named gaps (prose conditions marked debt)."
  conditions := [
    "Payee is a non-resident person",
    "Payer is a corporation resident in Canada",
    "Amount is a taxable dividend (excluding capital gains dividends under ss. 130.1(4), 131(1), 133(7.1)) or a capital dividend",
  ]
  overrides := []
  quote := "Every non-resident person shall pay an income tax of 25% on every amount that a corporation resident in Canada pays or credits, or is deemed by Part I or Part XIV to pay or credit, to the non-resident person as, on account or in lieu of payment of, or in satisfaction of,"
  formula := some (.rate ⟨25, 100⟩ (.var "dividend"))
  amounts := [
    ("25% Part XIII statutory dividend withholding rate", ⟨25, 100⟩),
  ]
}

def rule_ITA_212_5 : Rule := {
  id := "ITA-212-5"
  provision := "212(5)"
  sectionLabel := "212"
  kind := .duty
  actor := "every non-resident person paid for Canadian motion picture film or video rights"
  statement := "Every non-resident person shall pay a Part XIII income tax of 25% on every amount paid or credited (or deemed by Part I) by a Canadian resident for a right in or to the use of (a) a motion picture film or (b) a film, video tape, or other means of reproduction for television (other than solely as part of a news program produced in Canada) that has been or is to be used or reproduced in Canada, to the extent the amount relates to that Canadian use or reproduction. Typed formula computes 25% x amount (prose conditions marked debt)."
  conditions := [
    "Payee is a non-resident person",
    "Payer is a person resident in Canada (or deemed resident by Part I or Part XIII)",
    "Payment is for a right in or to use a motion picture film or television film/video (excluding Canadian news programs) used or reproduced in Canada",
    "Applies only to the extent that the amount relates to that Canadian use or reproduction",
  ]
  overrides := []
  quote := "Every non-resident person shall pay an income tax of 25% on every amount that a person resident in Canada pays or credits, or is deemed by Part I to pay or credit, to the non-resident person as, on account or in lieu of payment of, or in satisfaction of, payment for a right in or to the use of"
  formula := some (.rate ⟨25, 100⟩ (.var "amount"))
  amounts := [
    ("25% Part XIII film/video rights withholding rate", ⟨25, 100⟩),
  ]
}

def rule_ITA_212_5_1 : Rule := {
  id := "ITA-212-5-1"
  provision := "212(5.1)"
  sectionLabel := "212"
  kind := .duty
  actor := "a non-resident individual actor or related corporation providing acting services in Canada"
  statement := "Notwithstanding any regulation made under paragraph 214(13)(c) (named gap), every non-resident individual who is an actor, or corporation related to such an individual, shall pay an income tax of 23% on every amount paid, credited, or provided as a benefit for the provision in Canada of the actor's acting services in a film or video production. Typed formula computes 23% x amount (prose conditions marked debt)."
  conditions := [
    "Person is a non-resident individual actor or a corporation related to that actor",
    "Amount is paid, credited, or provided as a benefit for acting services in Canada in a film or video production",
  ]
  overrides := [
    { kind := .notwithstanding, target := "any regulation made under paragraph 214(13)(c)", targetEncoded := false, words := "Notwithstanding any regulation made under paragraph 214(13)(c)", note := "Overrides paragraph 214(13)(c) regulations (outside this block)." },
  ]
  quote := "Notwithstanding any regulation made under paragraph 214(13)(c), every person who is either a non-resident individual who is an actor or that is a corporation related to such an individual shall pay an income tax of 23% on every amount paid or credited, or provided as a benefit, to or on behalf of the person for the provision in Canada of the acting services of the actor in a film or video production."
  formula := some (.rate ⟨23, 100⟩ (.var "amount"))
  amounts := [
    ("23% Part XIII non-resident acting services tax rate", ⟨23, 100⟩),
  ]
}

def rule_ITA_212_13_1 : Rule := {
  id := "ITA-212-13-1"
  provision := "212(13.1)"
  sectionLabel := "212"
  kind := .definition
  actor := "the Act"
  statement := "For Part XIII (other than section 216): (a) where a partnership pays or credits an amount to a non-resident, it is deemed a person resident in Canada for the portion deductible (or deductible but for s. 21) in computing Canadian-source partnership income/loss under paras. 96(1)(f)-(g); (a.1) a partnership paying a s. 212(5.1) acting amount is deemed a person; and (b) where a Canadian resident pays or credits an amount to a partnership other than a Canadian partnership (s. 102, named gap), the partnership is deemed a non-resident person (prose conditions marked debt)."
  conditions := [
    "Applies for Part XIII other than section 216",
  ]
  overrides := [
    { kind := .exception, target := "216(1)", targetEncoded := true, words := "other than section 216", note := "Excludes section 216 elective net-basis real property filings from subsection 212(13.1) partnership deemings." },
    { kind := .deeming, target := "a partnership paying Canadian-deductible amounts to a non-resident, as a person resident in Canada", targetEncoded := false, words := "be deemed to be a person resident in Canada", note := "Pulls partnership payers into Part XIII withholding." },
    { kind := .deeming, target := "a partnership paying a subsection 212(5.1) acting amount to a non-resident, as a person", targetEncoded := false, words := "is deemed in respect of the amount to be a person", note := "Paragraph 212(13.1)(a.1) deems a partnership paying a s. 212(5.1) acting services amount to be a person for Part XIII withholding." },
    { kind := .deeming, target := "a non-Canadian partnership receiving payments from a Canadian resident, as a non-resident person", targetEncoded := false, words := "be deemed, in respect of that payment, to be a non-resident person", note := "Treats non-Canadian partnerships as non-resident payees." },
  ]
  quote := "For the purposes of this Part, other than section 216,"
}

def rule_ITA_212_13_2 : Rule := {
  id := "ITA-212-13-2"
  provision := "212(13.2)"
  sectionLabel := "212"
  kind := .definition
  actor := "the Act"
  statement := "For Part XIII, if a non-resident pays or credits an amount (other than an amount to which s. 212(13) applies, named gap) to another non-resident or non-Canadian partnership, the payer is deemed a person resident in Canada for the portion deductible in computing (a) its taxable income earned in Canada from a non-treaty-protected business or property or (b) its Part I income under section 216 (prose conditions marked debt)."
  conditions := [
    "Payer is a non-resident paying another non-resident or non-Canadian partnership",
    "Amount is not governed by subsection 212(13)",
    "Portion is deductible in computing Canadian taxable income from non-treaty-protected sources or s. 216 Part I income",
  ]
  overrides := [
    { kind := .exception, target := "212(13)", targetEncoded := false, words := "other than an amount to which subsection (13) applies", note := "Excludes amounts already governed by subsection 212(13) (outside this block)." },
    { kind := .deeming, target := "a non-resident payer deducting the payment in Canada, as a person resident in Canada", targetEncoded := false, words := "is deemed to be a person resident in Canada", note := "Subjects non-resident-to-non-resident Canadian-deductible payments to Part XIII withholding." },
  ]
  quote := "For the purposes of this Part, if a particular non-resident person pays or credits an amount (other than an amount to which subsection (13) applies) to another non-resident person or to a partnership (other than a Canadian partnership), the particular non-resident person is deemed to be a person resident in Canada"
}

def rule_ITA_212_1_1 : Rule := {
  id := "ITA-212.1-1"
  provision := "212.1(1)"
  sectionLabel := "212.1"
  kind := .applicationGate
  actor := "the Act"
  statement := "Application gate for cross-border surplus stripping under subsection 212.1(1.1): subsection (1.1) applies if a non-resident disposes of shares of a Canadian resident corporation ('subject corporation') to another Canadian resident corporation ('purchaser corporation') with which the non-resident does not deal at arm's length (other than because of a para. 251(5)(b) right) and, immediately after the disposition, the subject corporation is connected with the purchaser corporation under modified s. 186(4) (reading s. 186 without s. 186(6)). Arm's length (s. 251) and s. 186(4) are named gaps (prose conditions marked debt)."
  conditions := [
    "Non-resident disposes of shares of a Canadian resident subject corporation to a Canadian resident purchaser corporation",
    "Non-resident does not deal at arm's length with purchaser (ignoring para. 251(5)(b) rights)",
    "Subject corporation is connected with purchaser immediately after disposition (under modified s. 186(4) without s. 186(6))",
  ]
  overrides := [
    { kind := .subjectTo, target := "212.1(1.1)", targetEncoded := true, words := "Subsection (1.1) applies if a non-resident person disposes of shares", note := "Gates the cross-border surplus-stripping deemed dividend and PUC reduction in subsection 212.1(1.1)." },
  ]
  quote := "Subsection (1.1) applies if a non-resident person disposes of shares (in this section referred to as the “subject shares”) of any class of the capital stock of a corporation resident in Canada (in this section referred to as the “subject corporation”) to another corporation resident in Canada (in this section referred to as the “purchaser corporation”) with which the non-resident person does not"
}

def rule_ITA_212_1_1_1 : Rule := {
  id := "ITA-212.1-1-1"
  provision := "212.1(1.1)"
  sectionLabel := "212.1"
  kind := .definition
  actor := "the Act"
  statement := "Where subsection 212.1(1) applies: (a) the amount, if any, by which the FMV of non-share consideration received by the non-resident from the purchaser corporation exceeds the paid-up capital (PUC) of the subject shares immediately before disposition is deemed for the Act to be a dividend paid to the non-resident (by the subject corporation if purchaser controlled the non-resident, otherwise by purchaser), triggering Part XIII tax under s. 212(2); and (b) purchaser share PUC is reduced under paragraph (b) (prose formula debt). Typed formula computes para (a) deemed dividend: excess(nonShareFmv, subjectPuc) (prose conditions marked debt)."
  conditions := [
    "Subsection 212.1(1) applies",
  ]
  overrides := [
    { kind := .deeming, target := "excess of non-share consideration FMV over subject share PUC, as a dividend paid to the non-resident", targetEncoded := false, words := "be deemed to be a dividend", note := "Converts cross-border surplus-stripping boot into a taxable dividend subject to Part XIII under subsection 212(2)." },
  ]
  quote := "the amount, if any, by which the fair market value of any consideration (other than any share of the capital stock of the purchaser corporation) received by the non-resident person referred to in subsection (1) from the purchaser corporation for the subject shares exceeds the paid-up capital in respect of the subject shares immediately before the disposition shall, for the purposes of this Act, be deemed to be a dividend"
  formula := some (.excess (.var "nonShareFmv") (.var "subjectPuc"))
}

def rule_ITA_214_1 : Rule := {
  id := "ITA-214-1"
  provision := "214(1)"
  sectionLabel := "214"
  kind := .prohibition
  actor := "a non-resident person liable for Part XIII tax under section 212"
  statement := "The tax payable under section 212 is payable on the gross amounts described therein without any deduction from those amounts whatever."
  conditions := [
    "Tax is payable under section 212",
  ]
  overrides := []
  quote := "The tax payable under section 212 is payable on the amounts described therein without any deduction from those whatever."
}

def rule_ITA_214_3 : Rule := {
  id := "ITA-214-3"
  provision := "214(3)"
  sectionLabel := "214"
  kind := .definition
  actor := "the Act"
  statement := "Deemed Part XIII payments: for Part XIII, amounts that would be included in income if Part I applied under s. 15 or s. 56(2) (shareholder benefits/loans) are deemed paid as a dividend from a Canadian resident corporation; and specified inclusions under paras. (b)-(l) (including ss. 56(1)(f)/(y), 146(8.1)-(12) RRSP, 147 DPSP, 130.1(2), and the 90-day timing rule in subpara. (f)(i)(B)) are carried in summary only as partial coverage (named gaps; prose conditions marked debt)."
  conditions := [
    "Part I would require inclusion of the amount if Part I applied",
  ]
  overrides := [
    { kind := .deeming, target := "section 15 / subsection 56(2) benefits or loans, as a dividend paid by a Canadian resident corporation", targetEncoded := false, words := "be deemed to have been paid to the taxpayer as a dividend from a corporation resident in Canada", note := "Brings shareholder benefits and loans to non-residents into subsection 212(2) dividend withholding." },
  ]
  quote := "where section 15 or subsection 56(2) would, if Part I were applicable, require an amount to be included in computing a taxpayer’s income, that amount shall be deemed to have been paid to the taxpayer as a dividend from a corporation resident in Canada;"
}

def rule_ITA_215_1 : Rule := {
  id := "ITA-215-1"
  provision := "215(1)"
  sectionLabel := "215"
  kind := .duty
  actor := "a person paying, crediting, or providing an amount subject to Part XIII tax"
  statement := "When a person pays, credits, or provides (or is deemed to pay, credit, or provide) an amount on which Part XIII tax is payable (or would be payable reading the Act without subpara. 94(3)(a)(viii) and s. 216.1(1), named gaps), the payer shall, notwithstanding any agreement or law to the contrary, deduct or withhold the tax, forthwith remit it to the Receiver General on behalf of the non-resident, and submit a prescribed-form statement. 'Forthwith' and 'prescribed form' are named gaps (prose conditions marked debt)."
  conditions := [
    "Payer pays, credits, or provides an amount subject to Part XIII tax (ignoring subpara. 94(3)(a)(viii) and s. 216.1(1))",
  ]
  overrides := [
    { kind := .notwithstanding, target := "any agreement or law to the contrary", targetEncoded := false, words := "notwithstanding any agreement or law to the contrary", note := "Part XIII withholding duty overrides private contracts and contrary laws." },
  ]
  quote := "the person shall, notwithstanding any agreement or law to the contrary, deduct or withhold from it the amount of the tax and forthwith remit that amount to the Receiver General on behalf of the non-resident person on account of the tax and shall submit with the remittance a statement in prescribed form."
}

def rule_ITA_215_6 : Rule := {
  id := "ITA-215-6"
  provision := "215(6)"
  sectionLabel := "215"
  kind := .duty
  actor := "a payer who failed to deduct or withhold Part XIII tax as required by section 215"
  statement := "Where a person has failed to deduct or withhold any amount required by section 215 from an amount paid or credited (or deemed paid or credited) to a non-resident, that person is liable to pay as Part XIII tax on behalf of the non-resident the whole unwithheld amount, and is entitled (permission) to deduct, withhold from future payments, or otherwise recover that tax from the non-resident (prose conditions marked debt)."
  conditions := [
    "Person failed to deduct or withhold an amount required by section 215",
  ]
  overrides := []
  quote := "Where a person has failed to deduct or withhold any amount as required by this section from an amount paid or credited or deemed to have been paid or credited to a non-resident person, that person is liable to pay as tax under this Part on behalf of the non-resident person the whole of the amount that should have been deducted or withheld,"
}

def rule_ITA_216_1 : Rule := {
  id := "ITA-216-1"
  provision := "216(1)"
  sectionLabel := "216"
  kind := .permission
  actor := "a non-resident person receiving Canadian real property rent or timber royalties"
  statement := "A non-resident who receives rent on real/immovable property in Canada or a timber royalty (directly or via a partnership) may, within 2 years after year-end (or within 6 months if a s. 216(4) undertaking was filed), file a Part I return in prescribed form and — without affecting liability for tax otherwise payable under Part I (saving) — pay Part I tax on net Canadian rental/timber income in lieu of Part XIII gross tax, as though resident in Canada with only that income and no taxable-income deductions. 'Prescribed form', s. 216(4) undertaking, and paras. (d)-(e) are named gaps (prose conditions marked debt)."
  conditions := [
    "Non-resident received Canadian real/immovable property rent or timber royalty during the taxation year",
    "Part I return in prescribed form is filed within 2 years after year-end (or 6 months if a s. 216(4) undertaking was filed)",
  ]
  overrides := [
    { kind := .exception, target := "212(1)", targetEncoded := true, words := "in lieu of paying tax under this Part on that amount", note := "Elective Part I net-basis taxation replaces Part XIII 25% gross tax on Canadian real property rent / timber royalties." },
    { kind := .exception, target := "liability of the non-resident person for tax otherwise payable under Part I", targetEncoded := false, words := "without affecting the liability of the non-resident person for tax otherwise payable under Part I", note := "Saving: preserves the non-resident's liability for tax otherwise payable under Part I alongside the separate s. 216(1) return." },
  ]
  quote := "On so filing and without affecting the liability of the non-resident person for tax otherwise payable under Part I, the non-resident person is, in lieu of paying tax under this Part on that amount, liable to pay tax under Part I for the year as though"
  amounts := [
    ("2 years general s. 216(1) filing deadline", ⟨2, 1⟩),
    ("6 months s. 216(1) filing deadline with s. 216(4) undertaking", ⟨6, 1⟩),
  ]
}

def rule_ITA_217_2 : Rule := {
  id := "ITA-217-2"
  provision := "217(2)"
  sectionLabel := "217"
  kind := .exemption
  actor := "a non-resident person receiving Canadian pension/retirement benefits"
  statement := "No Part XIII tax is payable in respect of a non-resident person's Canadian benefits (defined in s. 217(1), named gap) for a taxation year if the person (a) files a Part I return within 6 months after year-end and (b) elects in the return to have section 217 apply (prose conditions marked debt)."
  conditions := [
    "Non-resident files a Part I return within 6 months after year-end",
    "Non-resident elects in the return to have section 217 apply",
  ]
  overrides := [
    { kind := .exception, target := "212(1)", targetEncoded := true, words := "No tax is payable under this Part in respect of a non-resident person’s Canadian benefits", note := "Exempts electing non-residents' Canadian benefits from Part XIII withholding tax." },
  ]
  quote := "No tax is payable under this Part in respect of a non-resident person’s Canadian benefits for a taxation year if the person"
  amounts := [
    ("6 months after year-end s. 217(2) election deadline", ⟨6, 1⟩),
  ]
}

def rule_ITA_218_3_2 : Rule := {
  id := "ITA-218.3-2"
  provision := "218.3(2)"
  sectionLabel := "218.3"
  kind := .duty
  actor := "a non-resident investor holding a Canadian property mutual fund investment (and its payer)"
  statement := "Part XIII.2 tax: where a payer pays or credits an assessable distribution to a non-resident investor holding a Canadian property mutual fund investment (defined in s. 218.3(1), named gap), (a) the investor is deemed (other than for s. 150) to dispose of an identical TCP with nil ACB for proceeds equal to the distribution, (b) the investor is liable for 15% tax on the resulting gain (for greater certainty under s. 40), and (c) the payer shall, notwithstanding any agreement or law to the contrary, withhold 15%, remit immediately, and submit a prescribed statement. Typed formula computes 15% x assessableDistribution (prose conditions marked debt)."
  conditions := [
    "Payer pays or credits an assessable distribution to a non-resident investor holding a Canadian property mutual fund investment",
  ]
  overrides := [
    { kind := .deeming, target := "assessable distribution, as proceeds of disposition of nil-ACB TCP (other than for s. 150)", targetEncoded := false, words := "is deemed for the purposes of this Act, other than section 150, to have disposed at that time", note := "Deems a capital gain equal to the assessable distribution." },
    { kind := .forGreaterCertainty, target := "section 40 gain determination", targetEncoded := false, words := "for greater certainty as determined under section 40", note := "Confirms gain is computed under section 40." },
    { kind := .notwithstanding, target := "any agreement or law to the contrary", targetEncoded := false, words := "notwithstanding any agreement or law to the contrary", note := "Part XIII.2 15% withholding duty overrides private contracts and contrary laws." },
  ]
  quote := "the non-resident investor is liable to pay an income tax of 15% on the amount of any gain (for greater certainty as determined under section 40) from the disposition; and"
  formula := some (.rate ⟨15, 100⟩ (.var "assessableDistribution"))
  amounts := [
    ("15% Part XIII.2 tax and withholding rate", ⟨15, 100⟩),
  ]
}

def rule_ITA_90_1 : Rule := {
  id := "ITA-90-1"
  provision := "90(1)"
  sectionLabel := "90"
  kind := .duty
  actor := "a taxpayer resident in Canada receiving a dividend from a non-resident corporation"
  statement := "In computing the income for a taxation year of a taxpayer resident in Canada, there is to be included any amount received in the year as, on account or in lieu of payment of, or in satisfaction of, a dividend on a share owned by the taxpayer of the capital stock of a non-resident corporation (prose conditions marked debt)."
  conditions := [
    "Taxpayer is resident in Canada",
    "Taxpayer received a dividend on a share of a non-resident corporation in the year",
  ]
  overrides := []
  quote := "In computing the income for a taxation year of a taxpayer resident in Canada, there is to be included any amount received by the taxpayer at any time in the year as, on account or in lieu of payment of, or in satisfaction of, a dividend on a share owned by the taxpayer of the capital stock of a non-resident corporation."
}

def rule_ITA_90_6 : Rule := {
  id := "ITA-90-6"
  provision := "90(6)"
  sectionLabel := "90"
  kind := .duty
  actor := "a taxpayer resident in Canada whose foreign affiliate makes an upstream loan"
  statement := "Upstream loan rule: except where subsection 15(2) applies (named gap), if a specified debtor in respect of a Canadian resident taxpayer receives a loan from or becomes indebted to a foreign affiliate of the taxpayer (or a partnership of which such an affiliate is a member), the specified amount of the loan or indebtedness is included in computing the taxpayer's income for the year. Definitions of 'specified debtor' and 'specified amount' and exceptions/deductions in ss. 90(7)-(15) are named gaps (prose conditions marked debt)."
  conditions := [
    "Subsection 15(2) does not apply",
    "Specified debtor receives a loan from or becomes indebted to a foreign affiliate (or creditor partnership) of a Canadian resident taxpayer",
  ]
  overrides := [
    { kind := .exception, target := "15(2)", targetEncoded := false, words := "Except where subsection 15(2) applies", note := "Yields to domestic shareholder-loan inclusion in subsection 15(2) (outside this block)." },
  ]
  quote := "Except where subsection 15(2) applies, if a person or partnership receives at any time a loan from, or becomes at that time indebted to, a creditor that is at that time a foreign affiliate"
  defLinks := ["ITA-95-1-FA"]
}

def rule_ITA_91_1 : Rule := {
  id := "ITA-91-1"
  provision := "91(1)"
  sectionLabel := "91"
  kind := .duty
  actor := "a taxpayer resident in Canada owning shares of a controlled foreign affiliate"
  statement := "FAPI inclusion: in computing the income for a taxation year of a taxpayer resident in Canada, there shall be included, in respect of each share owned of a controlled foreign affiliate (CFA), as income from the share, the share's participating percentage (s. 95(1), named gap) of any CFA's foreign accrual property income (FAPI) for each taxation year of the affiliate ending in the taxpayer's taxation year (prose conditions marked debt)."
  conditions := [
    "Taxpayer is resident in Canada",
    "Taxpayer owns shares of a controlled foreign affiliate whose taxation year ends in the taxpayer's taxation year",
  ]
  overrides := []
  quote := "In computing the income for a taxation year of a taxpayer resident in Canada, there shall be included, in respect of each share owned by the taxpayer of the capital stock of a controlled foreign affiliate of the taxpayer, as income from the share, the percentage of the foreign accrual property income of any controlled foreign affiliate of the taxpayer,"
  defLinks := ["ITA-95-1-CFA", "ITA-95-1-FAPI"]
}

def rule_ITA_91_4 : Rule := {
  id := "ITA-91-4"
  provision := "91(4)"
  sectionLabel := "91"
  kind := .permission
  actor := "a taxpayer with a subsection 91(1) FAPI inclusion in the current or 5 preceding years"
  statement := "Foreign accrual tax (FAT) deduction: where an income amount was included under s. 91(1) for the year or any of the 5 immediately preceding taxation years, the taxpayer may deduct the lesser of (a) unclaimed foreign accrual tax (s. 95(1), named gap) applicable to the income amount multiplied by the taxpayer's relevant tax factor for the year, and (b) the amount, if any, by which the income amount exceeds prior s. 91(4) deductions in the 5 preceding years. Typed formula computes lesser(unclaimedFat x rtf, excess(incomeAmount, priorDeducted)) (prose conditions marked debt)."
  conditions := [
    "An income amount was included under subsection 91(1) for the current year or any of the 5 immediately preceding taxation years",
    "Foreign accrual tax applicable to that income amount was not deductible under subsection 91(4) in a previous year",
  ]
  overrides := []
  quote := "there may be deducted in computing the taxpayer’s income for the year the lesser of (a) the product obtained when (i) the portion of the foreign accrual tax applicable to the income amount that was not deductible under this subsection in any previous year is multiplied by (ii) the taxpayer’s relevant tax factor for the year, and (b) the amount, if any, by which the income amount exceeds the total of the amounts in respect of that share deductible under this subsection in any of the 5 immediately preceding taxation years"
  formula := some (.lesser (.mul (.var "unclaimedFat") (.var "rtf")) (.excess (.var "incomeAmount") (.var "priorDeducted")))
  amounts := [
    ("5 immediately preceding taxation years FAT carryback/forward window", ⟨5, 1⟩),
  ]
  defLinks := ["ITA-95-1-RTF"]
}

def rule_ITA_91_5 : Rule := {
  id := "ITA-91-5"
  provision := "91(5)"
  sectionLabel := "91"
  kind := .permission
  actor := "a Canadian resident receiving a taxable-surplus dividend from a controlled foreign affiliate"
  statement := "Previously taxed FAPI deduction: where a Canadian resident receives a dividend on a share of a corporation that was at any time a CFA, the taxpayer may deduct, in respect of the taxable-surplus portion of the dividend, the lesser of (a) that portion minus any para. 113(1)(b) deduction, and (b) the amount, if any, by which prior para. 92(1)(a) ACB additions exceed prior para. 92(1)(b) ACB deductions. Typed formula computes lesser(taxableSurplusDividend - s113bDeduction, excess(acbAdditions, acbDeductions)) directly as written (s. 257 / non-negative para (a) floor and Reg. 5900 taxable surplus rules are named gaps; prose conditions marked debt)."
  conditions := [
    "Taxpayer resident in Canada received a dividend on a share of a current or former controlled foreign affiliate",
    "Portion of the dividend is prescribed to be paid out of taxable surplus",
  ]
  overrides := []
  quote := "there may be deducted, in respect of such portion of the dividend as is prescribed to have been paid out of the taxable surplus of the affiliate, in computing the taxpayer’s income for the year, the lesser of"
  formula := some (.lesser (.sub (.var "taxableSurplusDividend") (.var "s113bDeduction")) (.excess (.var "acbAdditions") (.var "acbDeductions")))
  defLinks := ["ITA-95-1-CFA"]
}

def rule_ITA_92_1 : Rule := {
  id := "ITA-92-1"
  provision := "92(1)"
  sectionLabel := "92"
  kind := .duty
  actor := "a taxpayer resident in Canada computing ACB of foreign affiliate shares"
  statement := "In computing the adjusted cost base (ACB) of a share of a foreign affiliate owned by a Canadian resident: (a) add any s. 91(1)/(3) FAPI inclusions (subject to the clause 95(2)(f.11)(ii)(D) carve-out, named gap), and (b) deduct (i) any s. 91(2)/(4) deductions and (ii) dividends received to the extent deducted under s. 91(5). Attribution cross-references (ss. 56(4.1), 74.1-75) are named gaps (prose conditions marked debt)."
  conditions := [
    "Taxpayer resident in Canada owns a share of a foreign affiliate",
  ]
  overrides := [
    { kind := .exception, target := "95(2)(f.11)(ii)(D)", targetEncoded := false, words := "except that, if the amount so included is greater than it otherwise would have been because of the application of clause 95(2)(f.11)(ii)(D)", note := "Carve-out limiting the ACB addition to the amount that would have been included without clause 95(2)(f.11)(ii)(D) (outside this block)." },
  ]
  quote := "In computing, at any time in a taxation year, the adjusted cost base to a taxpayer resident in Canada of any share owned by the taxpayer of the capital stock of a foreign affiliate of the taxpayer,"
  defLinks := ["ITA-95-1-FA"]
}

def rule_ITA_93_1 : Rule := {
  id := "ITA-93-1"
  provision := "93(1)"
  sectionLabel := "93"
  kind := .permission
  actor := "a corporation resident in Canada disposing (or whose foreign affiliate disposes) of foreign affiliate shares"
  statement := "Section 93(1) dividend election: if a Canadian resident corporation elects in accordance with prescribed rules (Reg. 5902, named gap) on a disposition of shares of a particular foreign affiliate (by itself or another foreign affiliate), (a) the elected amount (not exceeding the gain otherwise determined) is deemed (i) a dividend received on the share immediately before disposition and (ii) not proceeds of disposition; and (b) any s. 40(3) negative-ACB deemed gain is reduced correspondingly (prose conditions marked debt)."
  conditions := [
    "Corporation resident in Canada (or another foreign affiliate of it) disposes of shares of a particular foreign affiliate",
    "Corporation elects in accordance with prescribed rules for an elected amount not exceeding the gain otherwise determined",
  ]
  overrides := [
    { kind := .deeming, target := "elected amount on disposition of foreign affiliate shares, as a dividend and not proceeds of disposition", targetEncoded := false, words := "is deemed (i) to have been a dividend received on the share from the particular affiliate", note := "Recharacterizes capital gain on foreign affiliate shares as a dividend eligible for section 113 deductions." },
    { kind := .deeming, target := "subsection 40(3) deemed gain on the share, reduced by the elected amount (floored at zero)", targetEncoded := false, words := "deemed to be equal to the amount, if any, by which", note := "Paragraph 93(1)(b) reduces a subsection 40(3) negative-ACB deemed gain by the elected amount." },
    { kind := .exception, target := "53(1)(a)", targetEncoded := false, words := "except for the purposes of paragraph 53(1)(a)", note := "Preserves the unreduced subsection 40(3) gain for paragraph 53(1)(a) ACB adjustments (outside this block)." },
  ]
  quote := "the amount (referred to in this subsection as the “elected amount”) designated by the corporation in its election not exceeding the amount that would, in the absence of this subsection, be the gain of the disposing corporation or disposing affiliate, as the case may be, from the disposition of the share, is deemed"
  defLinks := ["ITA-95-1-FA"]
}

def rule_ITA_95_1_FA : Rule := {
  id := "ITA-95-1-FA"
  provision := "95(1)"
  sectionLabel := "95"
  kind := .definition
  actor := "the Act"
  statement := "Definition of 'foreign affiliate' of a taxpayer resident in Canada: a non-resident corporation in which (a) the taxpayer's equity percentage is at least 1%, AND (b) the total equity percentages of the taxpayer and related persons (ignoring equity percentages in the taxpayer or related persons) is at least 10%; except that a corporation is not a foreign affiliate of a non-resident-owned investment corporation (NRO, named gap). Related persons (s. 251) is a named gap."
  conditions := []
  overrides := []
  quote := "foreign affiliate, at any time, of a taxpayer resident in Canada means a non-resident corporation in which, at that time, (a) the taxpayer’s equity percentage is not less than 1%, and (b) the total of the equity percentages in the corporation of the taxpayer and of each person related to the taxpayer"
  amounts := [
    ("1% minimum taxpayer equity percentage for foreign affiliate", ⟨1, 100⟩),
    ("10% minimum taxpayer + related equity percentage for foreign affiliate", ⟨10, 100⟩),
  ]
  defLinks := ["ITA-95-4-EP"]
}

def rule_ITA_95_1_CFA : Rule := {
  id := "ITA-95-1-CFA"
  provision := "95(1)"
  sectionLabel := "95"
  kind := .definition
  actor := "the Act"
  statement := "Definition of 'controlled foreign affiliate' (CFA) of a Canadian resident taxpayer: (a) a foreign affiliate controlled by the taxpayer, or (b) a foreign affiliate that would be controlled by the taxpayer if the taxpayer owned all shares owned by (i) the taxpayer, (ii) persons not dealing at arm's length with the taxpayer, (iii) any set of not more than 4 other Canadian resident shareholders ('relevant Canadian shareholders'), and (iv) persons not dealing at arm's length with any relevant Canadian shareholder. 'Control' (de jure case law) and arm's length (s. 251) are named gaps."
  conditions := []
  overrides := []
  quote := "controlled foreign affiliate, at any time, of a taxpayer resident in Canada, means (a) a foreign affiliate of the taxpayer that is, at that time, controlled by the taxpayer, or (b) a foreign affiliate of the taxpayer that would, at that time, be controlled by the taxpayer if the taxpayer owned"
  amounts := [
    ("4 maximum other Canadian resident shareholders in CFA test", ⟨4, 1⟩),
  ]
  defLinks := ["ITA-95-1-FA"]
}

def rule_ITA_95_1_RTF : Rule := {
  id := "ITA-95-1-RTF"
  provision := "95(1)"
  sectionLabel := "95"
  kind := .definition
  actor := "the Act"
  statement := "Definition of 'relevant tax factor' (RTF): (a) for a corporation (other than a CCPC or substantive CCPC) or a partnership whose resident members are all non-CCPC/non-substantive-CCPC corporations, 1 / (A - B), where A is the para. 123(1)(a) rate (38%) and B is the s. 123.4 general rate reduction percentage (13%, giving 1/0.25 = 4; prose formula debt because Expr lacks division by variable); and (b) in any other case (individuals, CCPCs, substantive CCPCs), 1.9. Sections 123(1)(a), 123.4, and CCPC/substantive CCPC definitions are named gaps."
  conditions := []
  overrides := []
  quote := "relevant tax factor, of a person or partnership for a taxation year, means (a) in the case of a corporation (other than a Canadian-controlled private corporation or a corporation that is a substantive CCPC at any time in the year)"
  amounts := [
    ("1.9 relevant tax factor for individuals, CCPCs, and substantive CCPCs", ⟨19, 10⟩),
  ]
}

def rule_ITA_95_1_FAPI : Rule := {
  id := "ITA-95-1-FAPI"
  provision := "95(1)"
  sectionLabel := "95"
  kind := .definition
  actor := "the Act"
  statement := "Definition of 'foreign accrual property income' (FAPI) of a foreign affiliate: (A + A.1 + A.2 + B + C) - (D + E + F + F.1 + G + H), capturing net income from property, businesses other than active businesses, non-qualifying businesses, and specified taxable capital gains minus allowable capital losses and foreign accrual property losses (FAPLs). Full sub-component formulas (A through H), s. 95(2) recharacterization rules, and s. 18.4 hybrid mismatch rules are named gaps (partial coverage; prose formula debt)."
  conditions := []
  overrides := []
  quote := "foreign accrual property income of a foreign affiliate of a taxpayer, for any taxation year of the affiliate, means the amount determined by the formula (A + A.1 + A.2 + B + C) – (D + E + F + F.1 + G + H)"
  defLinks := ["ITA-95-1-FA", "ITA-95-1-CFA"]
}

def rule_ITA_95_4_DEP : Rule := {
  id := "ITA-95-4-DEP"
  provision := "95(4)"
  sectionLabel := "95"
  kind := .definition
  actor := "the Act"
  statement := "Definition of 'direct equity percentage' in section 95: (a) for each class of issued shares of the corporation, determine the proportion of 100 that shares of that class owned by the person bear to total issued shares of that class, and (b) select the highest such proportion (not less than any other class proportion), expressed as a percentage (prose formula debt: requires max over share classes)."
  conditions := []
  overrides := []
  quote := "direct equity percentage at any time of any person in a corporation is the percentage determined by the following rules:"
  amounts := [
    ("100 percentage base for direct equity percentage", ⟨100, 1⟩),
  ]
}

def rule_ITA_95_4_EP : Rule := {
  id := "ITA-95-4-EP"
  provision := "95(4)"
  sectionLabel := "95"
  kind := .definition
  actor := "the Act"
  statement := "Definition of 'equity percentage' in section 95: total of (a) the person's direct equity percentage in the particular corporation and (b) all products of the person's equity percentage in any other corporation multiplied by that corporation's direct equity percentage in the particular corporation; except that for 'participating percentage' in s. 95(1), para. (b) excludes corporations resident in Canada (recursive ownership-chain formula is prose formula debt)."
  conditions := []
  overrides := []
  quote := "equity percentage at any time of a person, in any particular corporation, is the total of (a) the person’s direct equity percentage at that time in the particular corporation, and"
  defLinks := ["ITA-95-4-DEP"]
}

def rule_ITA_113_1_AD : Rule := {
  id := "ITA-113-1-AD"
  provision := "113(1)(a),(d)"
  sectionLabel := "113"
  kind := .permission
  actor := "a corporation resident in Canada receiving a dividend from a foreign affiliate"
  statement := "A corporation resident in Canada receiving a dividend on a share of a foreign affiliate may deduct in computing taxable income: (a) 100% of the portion prescribed to be paid out of exempt surplus, and (d) 100% of the portion prescribed to be paid out of pre-acquisition surplus (which reduces share ACB under s. 53(2)(b), named gap). Surplus definitions and prescribed elections (Reg. Part LIX) are named gaps (prose conditions marked debt)."
  conditions := [
    "Corporation is resident in Canada and received a dividend on a share of a foreign affiliate",
    "Dividend portion is prescribed to be paid out of exempt surplus (para (a)) or pre-acquisition surplus (para (d))",
  ]
  overrides := []
  quote := "Where in a taxation year a corporation resident in Canada has received a dividend on a share owned by it of the capital stock of a foreign affiliate of the corporation, there may be deducted from the income for the year of the corporation for the purpose of computing its taxable income for the year, an amount equal to the total of (a) an amount equal to such portion of the dividend as is prescribed to have been paid out of the exempt surplus,"
  defLinks := ["ITA-95-1-FA"]
}

def rule_ITA_113_1_A1 : Rule := {
  id := "ITA-113-1-A1"
  provision := "113(1)(a.1)"
  sectionLabel := "113"
  kind := .permission
  actor := "a corporation resident in Canada receiving a hybrid-surplus dividend from a foreign affiliate"
  statement := "For a dividend portion prescribed to be paid out of hybrid surplus (Reg. Part LIX, named gap), a Canadian resident corporation may deduct: (i) 1/2 of the hybrid-surplus dividend portion, PLUS (ii) the lesser of (A) [hybrid underlying foreign tax x (RTF - 1/2) + hybrid non-business-income tax x RTF] and (B) 1/2 of the hybrid-surplus dividend portion (so total deduction never exceeds the hybrid-surplus dividend). Typed formula computes 1/2 x hybridSurplusDiv + lesser(hybridUft x (rtf - 1/2) + hybridNbit x rtf, 1/2 x hybridSurplusDiv) (non-business-income tax definition in s. 126(7) is a named gap; prose conditions marked debt)."
  conditions := [
    "Corporation is resident in Canada and received a dividend on a share of a foreign affiliate",
    "Dividend portion is prescribed to be paid out of hybrid surplus",
  ]
  overrides := []
  quote := "one-half of the portion of the dividend that is prescribed to have been paid out of the hybrid surplus, as defined by regulation (in this Part referred to as “hybrid surplus”), of the affiliate, and (ii) the lesser of"
  formula := some (.add (.rate ⟨1, 2⟩ (.var "hybridSurplusDiv")) (.lesser (.add (.mul (.var "hybridUft") (.sub (.var "rtf") (.lit ⟨1, 2⟩))) (.mul (.var "hybridNbit") (.var "rtf"))) (.rate ⟨1, 2⟩ (.var "hybridSurplusDiv"))))
  amounts := [
    ("1/2 base hybrid surplus deduction fraction in subpara (i)", ⟨1, 2⟩),
    ("1/2 RTF offset for hybrid underlying foreign tax in clause (ii)(A)(I)", ⟨1, 2⟩),
  ]
  defLinks := ["ITA-95-1-FA", "ITA-95-1-RTF"]
}

def rule_ITA_113_1_B : Rule := {
  id := "ITA-113-1-B"
  provision := "113(1)(b)"
  sectionLabel := "113"
  kind := .permission
  actor := "a corporation resident in Canada receiving a taxable-surplus dividend from a foreign affiliate"
  statement := "For a dividend portion prescribed to be paid out of taxable surplus (Reg. Part LIX, named gap), a Canadian resident corporation may deduct the lesser of (i) prescribed underlying foreign tax (UFT) applicable to the taxable-surplus dividend multiplied by (RTF - 1), and (ii) that taxable-surplus portion of the dividend. Typed formula computes lesser(uft x (rtf - 1), taxableSurplusDiv) (prose conditions marked debt)."
  conditions := [
    "Corporation is resident in Canada and received a dividend on a share of a foreign affiliate",
    "Dividend portion is prescribed to be paid out of taxable surplus",
  ]
  overrides := []
  quote := "an amount equal to the lesser of (i) the product obtained when the foreign tax prescribed to be applicable to such portion of the dividend as is prescribed to have been paid out of the taxable surplus, as defined by regulation (in this Part referred to as “taxable surplus”) of the affiliate is multiplied by the amount by which (A) the corporation’s relevant tax factor for the year exceeds (B) one, and (ii) that portion of the dividend,"
  formula := some (.lesser (.mul (.var "uft") (.sub (.var "rtf") (.lit ⟨1, 1⟩))) (.var "taxableSurplusDiv"))
  amounts := [
    ("1 RTF offset for taxable surplus UFT in para (b)(i)(B)", ⟨1, 1⟩),
  ]
  defLinks := ["ITA-95-1-FA", "ITA-95-1-RTF"]
}

def rule_ITA_113_1_C : Rule := {
  id := "ITA-113-1-C"
  provision := "113(1)(c)"
  sectionLabel := "113"
  kind := .permission
  actor := "a corporation resident in Canada paying foreign withholding tax on a taxable-surplus dividend"
  statement := "For a taxable-surplus dividend from a foreign affiliate, a Canadian resident corporation may additionally deduct the lesser of (i) non-business-income tax (NBIT, e.g. foreign dividend withholding tax) paid by the corporation applicable to the taxable-surplus dividend multiplied by RTF, and (ii) the taxable-surplus dividend portion minus the para. 113(1)(b) deduction. Typed formula computes lesser(nbit x rtf, taxableSurplusDiv - s113bDed) directly as written (non-business-income tax definition in s. 126(7) is a named gap; prose conditions marked debt)."
  conditions := [
    "Corporation is resident in Canada and received a taxable-surplus dividend from a foreign affiliate",
    "Corporation paid non-business-income tax applicable to that taxable-surplus dividend",
  ]
  overrides := []
  quote := "an amount equal to the lesser of (i) the product obtained when (A) the non-business-income tax paid by the corporation applicable to such portion of the dividend as is prescribed to have been paid out of the taxable surplus of the affiliate is multiplied by (B) the corporation’s relevant tax factor for the year, and (ii) the amount by which such portion of the dividend as is prescribed to have been paid out of the taxable surplus of the affiliate exceeds the deduction in respect thereof referred to in paragraph 113(1)(b),"
  formula := some (.lesser (.mul (.var "nbit") (.var "rtf")) (.sub (.var "taxableSurplusDiv") (.var "s113bDed")))
  defLinks := ["ITA-95-1-FA", "ITA-95-1-RTF"]
}

def rules : List Rule := [rule_ITA_212_1, rule_ITA_212_2, rule_ITA_212_5, rule_ITA_212_5_1, rule_ITA_212_13_1, rule_ITA_212_13_2, rule_ITA_212_1_1, rule_ITA_212_1_1_1, rule_ITA_214_1, rule_ITA_214_3, rule_ITA_215_1, rule_ITA_215_6, rule_ITA_216_1, rule_ITA_217_2, rule_ITA_218_3_2, rule_ITA_90_1, rule_ITA_90_6, rule_ITA_91_1, rule_ITA_91_4, rule_ITA_91_5, rule_ITA_92_1, rule_ITA_93_1, rule_ITA_95_1_FA, rule_ITA_95_1_CFA, rule_ITA_95_1_RTF, rule_ITA_95_1_FAPI, rule_ITA_95_4_DEP, rule_ITA_95_4_EP, rule_ITA_113_1_AD, rule_ITA_113_1_A1, rule_ITA_113_1_B, rule_ITA_113_1_C]

def internationalRules : List Rule := rules

theorem ids_unique : idsUnique rules = true := by decide
theorem sections_exist : sectionsExist sectionLabels rules = true := by decide
theorem provisions_match_sections : provisionsMatchSections rules = true := by decide
theorem quotes_present : quotesPresent rules = true := by decide
theorem overrides_resolve : overridesResolve rules = true := by decide
theorem def_links_resolve : defLinksResolve definitionIds rules = true := by decide
theorem combo_edge_1 : edgeExists rules "ITA-212-1" "212(5)" .exception = true := by decide
theorem combo_edge_2 : edgeExists rules "ITA-212-13-1" "216(1)" .exception = true := by decide
theorem combo_edge_3 : edgeExists rules "ITA-212.1-1" "212.1(1.1)" .subjectTo = true := by decide
theorem combo_edge_4 : edgeExists rules "ITA-216-1" "212(1)" .exception = true := by decide
theorem combo_edge_5 : edgeExists rules "ITA-217-2" "212(1)" .exception = true := by decide

/-! ## Golden cases and worked fact-pattern theorems (kernel-checked by decide) -/

private def evalRule (r : Rule) (env : List (String × Amount)) : Option Amount :=
  r.formula.map (evalExpr env)

private def isEq (a : Option Amount) (b : Amount) : Bool :=
  match a with
  | some x => amountEq x b
  | none => false

-- 1. s. 212(1): 25% Part XIII withholding on $10,000 royalty = $2,500
theorem golden_212_1_royalty :
    isEq (evalRule rule_ITA_212_1 [("amount", ⟨10000, 1⟩)]) ⟨2500, 1⟩ = true := by
  decide

-- 2. s. 212(2): 25% Part XIII dividend withholding on $40,000 dividend = $10,000
theorem golden_212_2_dividend :
    isEq (evalRule rule_ITA_212_2 [("dividend", ⟨40000, 1⟩)]) ⟨10000, 1⟩ = true := by
  decide

-- 3. s. 212(5): 25% Part XIII film rights on $80,000 = $20,000
theorem golden_212_5_film :
    isEq (evalRule rule_ITA_212_5 [("amount", ⟨80000, 1⟩)]) ⟨20000, 1⟩ = true := by
  decide

-- 4. s. 212(5.1): 23% non-resident actor tax on $100,000 = $23,000
theorem golden_212_5_1_actor :
    isEq (evalRule rule_ITA_212_5_1 [("amount", ⟨100000, 1⟩)]) ⟨23000, 1⟩ = true := by
  decide

-- 5. s. 212.1(1.1): cross-border surplus strip boot $500,000 vs PUC $100,000 -> $400,000 deemed dividend
theorem golden_212_1_1_1_boot_exceeds_puc :
    isEq (evalRule rule_ITA_212_1_1_1 [("nonShareFmv", ⟨500000, 1⟩), ("subjectPuc", ⟨100000, 1⟩)]) ⟨400000, 1⟩ = true := by
  decide

-- 6. s. 212.1(1.1): non-share boot $80,000 <= PUC $100,000 -> $0 deemed dividend
theorem golden_212_1_1_1_boot_within_puc :
    isEq (evalRule rule_ITA_212_1_1_1 [("nonShareFmv", ⟨80000, 1⟩), ("subjectPuc", ⟨100000, 1⟩)]) ⟨0, 1⟩ = true := by
  decide

-- 7. s. 218.3(2): Part XIII.2 15% tax on $20,000 mutual fund assessable distribution = $3,000
theorem golden_218_3_2_pmfi :
    isEq (evalRule rule_ITA_218_3_2 [("assessableDistribution", ⟨20000, 1⟩)]) ⟨3000, 1⟩ = true := by
  decide

-- 8. s. 91(4): corporate RTF=4, FAT=$15,000 -> grossed-up $60,000 vs $100,000 FAPI -> $60,000 deduction
theorem golden_91_4_fat_below_cap :
    isEq (evalRule rule_ITA_91_4 [
      ("unclaimedFat", ⟨15000, 1⟩), ("rtf", ⟨4, 1⟩),
      ("incomeAmount", ⟨100000, 1⟩), ("priorDeducted", ⟨0, 1⟩)
    ]) ⟨60000, 1⟩ = true := by
  decide

-- 9. s. 91(4): corporate RTF=4, FAT=$30,000 -> grossed-up $120,000 capped at $100,000 FAPI -> $100,000
theorem golden_91_4_fat_capped_at_fapi :
    isEq (evalRule rule_ITA_91_4 [
      ("unclaimedFat", ⟨30000, 1⟩), ("rtf", ⟨4, 1⟩),
      ("incomeAmount", ⟨100000, 1⟩), ("priorDeducted", ⟨0, 1⟩)
    ]) ⟨100000, 1⟩ = true := by
  decide

-- 10. s. 91(5): taxable surplus dividend $100,000, s. 113(1)(b) $40,000, net ACB pool $50,000 -> lesser($60k, $50k) = $50,000
theorem golden_91_5_prev_taxed_fapi :
    isEq (evalRule rule_ITA_91_5 [
      ("taxableSurplusDividend", ⟨100000, 1⟩), ("s113bDeduction", ⟨40000, 1⟩),
      ("acbAdditions", ⟨80000, 1⟩), ("acbDeductions", ⟨30000, 1⟩)
    ]) ⟨50000, 1⟩ = true := by
  decide

-- 11. s. 113(1)(a.1): hybrid surplus dividend $100,000, hybridUft $10,000, hybridNbit $2,000, RTF=4
--     base 1/2 = $50,000; tax gross-up = 10k*(3.5) + 2k*4 = $43,000 <= $50,000 -> total $93,000
theorem golden_113_1_a1_hybrid_below_cap :
    isEq (evalRule rule_ITA_113_1_A1 [
      ("hybridSurplusDiv", ⟨100000, 1⟩), ("hybridUft", ⟨10000, 1⟩),
      ("hybridNbit", ⟨2000, 1⟩), ("rtf", ⟨4, 1⟩)
    ]) ⟨93000, 1⟩ = true := by
  decide

-- 12. s. 113(1)(a.1): hybrid surplus dividend $100,000, high foreign tax -> capped at $50,000 + $50,000 = $100,000
theorem golden_113_1_a1_hybrid_capped :
    isEq (evalRule rule_ITA_113_1_A1 [
      ("hybridSurplusDiv", ⟨100000, 1⟩), ("hybridUft", ⟨20000, 1⟩),
      ("hybridNbit", ⟨5000, 1⟩), ("rtf", ⟨4, 1⟩)
    ]) ⟨100000, 1⟩ = true := by
  decide

-- 13. s. 113(1)(b): taxable surplus dividend $100,000, UFT $20,000, RTF=4 -> lesser(20k*3, 100k) = $60,000
theorem golden_113_1_b_uft_below_cap :
    isEq (evalRule rule_ITA_113_1_B [
      ("uft", ⟨20000, 1⟩), ("rtf", ⟨4, 1⟩), ("taxableSurplusDiv", ⟨100000, 1⟩)
    ]) ⟨60000, 1⟩ = true := by
  decide

-- 14. s. 113(1)(c): taxable surplus dividend $100,000, s. 113(1)(b) $60,000, NBIT $5,000, RTF=4 -> lesser(20k, 40k) = $20,000
theorem golden_113_1_c_nbit_below_cap :
    isEq (evalRule rule_ITA_113_1_C [
      ("nbit", ⟨5000, 1⟩), ("rtf", ⟨4, 1⟩),
      ("taxableSurplusDiv", ⟨100000, 1⟩), ("s113bDed", ⟨60000, 1⟩)
    ]) ⟨20000, 1⟩ = true := by
  decide

-- Worked Fact Pattern 1: Cross-border surplus strip ($300k cash boot, $100k PUC -> $200k deemed dividend -> $50k Part XIII tax)
theorem fact_pattern_surplus_strip_partXIII :
    let d := (evalRule rule_ITA_212_1_1_1 [("nonShareFmv", ⟨300000, 1⟩), ("subjectPuc", ⟨100000, 1⟩)]).getD ⟨0, 1⟩
    isEq (evalRule rule_ITA_212_2 [("dividend", d)]) ⟨50000, 1⟩ = true := by
  decide

-- Worked Fact Pattern 2: Full taxable-surplus dividend relief (s. 113(1)(b) $60k + s. 113(1)(c) $20k = $80k on $100k dividend)
theorem fact_pattern_taxable_surplus_relief :
    let dB := (evalRule rule_ITA_113_1_B [("uft", ⟨20000, 1⟩), ("rtf", ⟨4, 1⟩), ("taxableSurplusDiv", ⟨100000, 1⟩)]).getD ⟨0, 1⟩
    let dC := (evalRule rule_ITA_113_1_C [("nbit", ⟨5000, 1⟩), ("rtf", ⟨4, 1⟩), ("taxableSurplusDiv", ⟨100000, 1⟩), ("s113bDed", dB)]).getD ⟨0, 1⟩
    amountEq (amountAdd dB dC) ⟨80000, 1⟩ = true := by
  decide

-- Worked Fact Pattern 3: Non-resident actor earns $200k in Canada ($46k under s. 212(5.1) vs $50k at 25% under s. 212(1))
theorem fact_pattern_actor_rate_advantage :
    let actorTax := (evalRule rule_ITA_212_5_1 [("amount", ⟨200000, 1⟩)]).getD ⟨0, 1⟩
    let stdTax := (evalRule rule_ITA_212_1 [("amount", ⟨200000, 1⟩)]).getD ⟨0, 1⟩
    amountEq (amountSub stdTax actorTax) ⟨4000, 1⟩ = true := by
  decide

-- Worked Fact Pattern 4: Individual CFA shareholder (RTF = 1.9) with $50k FAPI and $10k FAT -> $19k deduction
theorem fact_pattern_individual_fapi_fat :
    isEq (evalRule rule_ITA_91_4 [
      ("unclaimedFat", ⟨10000, 1⟩), ("rtf", ⟨19, 10⟩),
      ("incomeAmount", ⟨50000, 1⟩), ("priorDeducted", ⟨0, 1⟩)
    ]) ⟨19000, 1⟩ = true := by
  decide

end CaLaw.Rules.International
