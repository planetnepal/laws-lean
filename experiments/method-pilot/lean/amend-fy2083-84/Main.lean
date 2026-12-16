/-
  The compiled calculator. Reads case lines on stdin (tab-separated, produced from the packet's
  case files by gen/cases_to_input.py), writes one answer line per case entry:
     <id> TAB <readings> TAB <outcome JSON> TAB <note>
  `lawslean random <incomes-file>` writes results/random.tsv rows instead.

  Pending disputes that a case entry does not fix are enumerated: if every alternative gives the
  same answer it is reported; otherwise the answer is `unsettled` (with min/max for amounts).
-/
import LawsLean.C.Model
import LawsLean.F1.Model
import LawsLean.F2.Model

open LawsLean

/-! ### small helpers -/

def jstr (s : String) : String := "\"" ++ (s.replace "\\" "\\\\" |>.replace "\"" "\\\"") ++ "\""
def jlist (xs : List String) : String := "[" ++ ", ".intercalate xs ++ "]"

/-- an amount in milli-paisa as JSON: whole paisa as a number, otherwise "p/q" -/
def milliJson (m : Int) : String :=
  let g := Nat.gcd m.natAbs 1000
  let num := m / g
  let den := 1000 / g
  if den == 1 then toString num else jstr s!"{num}/{den}"

def parseReadings (s : String) : List (String × String) :=
  if s == "-" || s == "" then [] else
  (s.splitOn ";").filterMap fun kv =>
    match kv.splitOn "=" with
    | [k, v] => some (k, v)
    | _ => none

def lookup (rd : List (String × String)) (k : String) : Option String := (rd.find? (·.1 == k)).map (·.2)

/-! ### C -/
namespace CMain
open LawsLean.C

def parseItem (s : String) : Option It :=
  match (s.replace "sch" "").splitOn "." with
  | [a, b] => do pure ⟨← a.toNat?, ← b.toNat?⟩
  | _ => none

def parseLevel : String → Option Level
  | "federation" => some .fed | "province" => some .prov | "local" => some .loc | _ => none

def kindName (i : It) : String := match kindOf i with | .exclusive => "exclusive" | .concurrent => "concurrent"

def matterCase (i : It) (l : Level) : String :=
  if powerOn l i then
    "{\"power_from_this_item\": true, \"kind\": " ++ jstr (kindName i) ++ ", \"yields_to\": " ++
      jlist ((yieldsTo i l).map (jstr ·.name)) ++ "}"
  else
    -- a set; printed in the packet's order (string order of the item names)
    let ov := ((adjacent i).filter (powerOn l)).mergeSort (fun a b => decide (a.name ≤ b.name))
    "{\"power_from_this_item\": false, \"overlapping_items_that_give_power\": " ++ jlist (ov.map (jstr ·.name)) ++ "}"

def breadths (rd : List (String × String)) : List Breadth :=
  match lookup rd "C3-breadth" with
  | some "narrow" => [.narrow] | some "broad" => [.broad] | _ => [.narrow, .broad]

def functionCase (rd : List (String × String)) (f : Nat) : String × String :=
  let vs := (breadths rd).map fun b => covered b f
  match vs.eraseDups with
  | [v] => ("{\"covered\": " ++ toString v ++ "}", "")
  | _ => ("{\"unsettled\": \"C3-breadth: covered under narrow = " ++ toString (covered .narrow f) ++
          ", under broad = " ++ toString (covered .broad f) ++ "\"}", "pending C3-breadth")

def validityJson : Validity → String
  | .valid => "{\"law\": \"valid\"}"
  | .invalid => "{\"law\": \"invalid\"}"
  | .invalidToExtent => "{\"law\": \"invalid to the extent of the conflict\"}"
  | .noRule => "{\"law\": \"no rule settles the conflict\"}"
  | .unsettled w => "{\"unsettled\": " ++ jstr w ++ "}"

def readingSets (rd : List (String × String)) : List Readings := Id.run do
  let cexcl : CExcl := match lookup rd "C-excl" with
    | some "B" => .B | some "B-general-paramountcy" => .BGP | _ => .A
  let ee : ExclExcl := match lookup rd "C-excl-excl" with
    | some "scale-partition" => .scalePartition | some "general-paramountcy" => .generalParamountcy | _ => .gap
  let ec : ExclConc := match lookup rd "C-excl-conc" with
    | some "exclusive-prevails" => .exclusivePrevails | some "split-by-aspect" => .splitByAspect | _ => .concurrentOperates
  let dups : List Dup := match lookup rd "C2-dup" with
    | some "local-scale-exclusive" => [.localScaleExclusive] | some "by-constitutional-matter" => [.byConstitutionalMatter]
    | some "concurrent-prevails" => [.concurrentPrevails]
    | _ => [.localScaleExclusive, .byConstitutionalMatter, .concurrentPrevails]
  let s7s : List S117 := match lookup rd "C2-s11.7" with
    | some "read-down" => [.readDown] | some "delegated-legislation" => [.delegatedLegislation]
    | some "invalid-pro-tanto" => [.invalidProTanto] | _ => [.readDown, .delegatedLegislation, .invalidProTanto]
  return dups.flatMap fun d => s7s.map fun s => { cexcl, exclExcl := ee, exclConc := ec, dup := d, s117 := s }

/-- other-law spec: "none" or "<level>|<items comma-separated or ->|<conflicts 0/1>" -/
def parseOther (s : String) : Option OtherLaw :=
  match s.splitOn "|" with
  | [lv, its, c] => do
    let level ← parseLevel lv
    let items := if its == "-" then [] else (its.splitOn ",").filterMap parseItem
    pure { level, items, conflicts := c == "1" }
  | _ => none

def lawCase (rd : List (String × String)) (law : Law) : String × String :=
  let vs := (readingSets rd).map (validity · law)
  match vs.eraseDups with
  | [v] => (validityJson v, "")
  | _ => ("{\"unsettled\": \"differs across the pending alternatives\"}", "pending dispute changes the answer")

end CMain

/-! ### F1 -/
namespace F1Main
open LawsLean.F1

def rounds (rd : List (String × String)) : List Round :=
  match lookup rd "F1-round" with
  | some "largest-remainder" => [.largestRemainder] | some "holder-keeps" => [.holderKeeps]
  | some "D-act-silent" => [.actSilent]
  | _ => [.largestRemainder, .holderKeeps]   -- the two test-case conventions (D for the law)

def dccs (rd : List (String × String)) : List Dcc :=
  match lookup rd "F1-dcc" with
  | some "not-recipient" => [.notRecipient] | some "co-recipient" => [.coRecipient]
  | _ => [.notRecipient, .coRecipient]

def sharesJson (xs : List (String × Int)) : String :=
  "{\"shares\": {" ++ ", ".intercalate (xs.map fun (n, v) => jstr n ++ ": " ++ toString v) ++ "}}"

def parseUnits (s : String) : List (String × Int) :=
  if s == "-" || s == "" then [] else
  (s.splitOn ",").filterMap fun kv => match kv.splitOn ":" with
    | [k, v] => v.toInt?.map (k, ·)
    | _ => none

def splitOf : String → Option Split
  | "s5.2" => some s5_2 | "s6.2" => some s6_2 | "s6a.2" => some s6a_2 | "s7.2" => some s7_2 | _ => none

/-- one answer for one combination of readings -/
def one (r : Round) (d : Dcc) (prov : String) (pool : Int) (ps ls : List (String × Int)) (dcc : Option Int)
    (coll : String) : String :=
  if r == .actSilent then "{\"unsettled\": \"D-act-silent: any allocation that conserves the pool, keeps shares >= 0 and within 1 paisa of exact\"}"
  else if prov == "s5.1.a.proviso1" then
    sharesJson (vehicleTax r pool (if coll == "municipality" then .municipality else .province))
  else if prov == "s7.2" && !(ps.isEmpty && ls.isEmpty && dcc.isNone) then
    match royalty r d { pool, provinces := ps, locals := ls, dccWeight := dcc } with
    | some xs => sharesJson xs
    | none => "{\"unsettled\": \"The Act does not say who takes a royalty column when no unit in it is affected.\"}"
  else match splitOf prov with
    | some sp => sharesJson (sp.names.zip (divide r pool sp))
    | none => "{\"unsupported\": \"unknown provision\"}"

def caseAns (rd : List (String × String)) (prov : String) (pool : Int) (ps ls : List (String × Int))
    (dcc : Option Int) (coll : String) : String × String :=
  let ds := if dcc.isSome then dccs rd else [.notRecipient]
  let outs := ((rounds rd).flatMap fun r => ds.map fun d => one r d prov pool ps ls dcc coll).eraseDups
  match outs with
  | [o] => (o, "")
  | _ => ("{\"unsettled\": " ++ jstr ("answers differ across pending alternatives: " ++ " | ".intercalate outs) ++ "}", "pending F1-round/F1-dcc")

end F1Main

/-! ### F2 -/
namespace F2Main
open LawsLean.F2

def readingSets (rd : List (String × String)) : List Readings :=
  let sur : Surcharge := if lookup rd "F2-surcharge" == some "percentage-points" then .percentagePoints else .pctOfRate
  let base : SurBase := match lookup rd "F2-surcharge-base" with
    | some "whole-d-band" => .wholeDBand | some "tiers-exclusive" => .tiersExclusive | _ => .sliceWise
  let scopes : List Scope := match lookup rd "F2-first-band-scope" with
    | some "all-income" => [.allIncome] | some "employment-only" => [.employmentOnly]
    | some "literal-cliff" => [.literalCliff] | _ => [.allIncome, .employmentOnly, .literalCliff]
  let one : OnePct := match lookup rd "F2-1pct" with
    | some "only-within-band-a" => .onlyWithinBandA | some "per-couple-any" => .perCoupleAny | _ => .rateOnly
  let reb : Rebate := match lookup rd "F2-womens-rebate" with
    | some "exclude-1pct" => .exclude1pct | _ => .wholeTax
  scopes.map fun sc => { sur, base, scope := sc, onePct := one, rebate := reb }

def valuesJson (vs : List Int) : String × String :=
  match vs.eraseDups with
  | [v] => ("{\"tax\": " ++ milliJson v ++ "}", "")
  | vs =>
    let mn := vs.foldl min (vs.headD 0)
    let mx := vs.foldl max (vs.headD 0)
    ("{\"unsettled\": {\"min\": " ++ milliJson mn ++ ", \"max\": " ++ milliJson mx ++ "}}",
     "the text gives no single answer; range over the open choices")

def caseAns (rd : List (String × String)) (p : Taxpayer) : String × String :=
  valuesJson ((readingSets rd).flatMap fun r => answers r p)

end F2Main

/-! ### dispatch -/

def answerLine (line : String) : Option String := do
  let f := line.splitOn "\t"
  let id ← f[1]?
  let rdS ← f[2]?
  let rd := parseReadings rdS
  let (out, note) ← match f[0]? with
    | some "CM" => do
      let i ← CMain.parseItem (← f[3]?)
      let l ← CMain.parseLevel (← f[4]?)
      pure (CMain.matterCase i l, "")
    | some "CF" => do
      let idx ← C.leafIndex (← f[3]?)
      pure (CMain.functionCase rd idx)
    | some "CL" => do
      let enactor ← CMain.parseLevel (← f[3]?)
      let ms := (← f[4]?)
      let matters := if ms == "-" then [] else (ms.splitOn ",").filterMap CMain.parseItem
      let lgoa := (← f[5]?) == "1"
      let other := CMain.parseOther (← f[6]?)
      pure (CMain.lawCase rd { enactor, matters, lgoaFunction := lgoa, other })
    | some "F1" => do
      let prov ← f[3]?
      let pool ← (← f[4]?).toInt?
      let ps := F1Main.parseUnits (f[5]?.getD "-")
      let ls := F1Main.parseUnits (f[6]?.getD "-")
      let dcc := (f[7]?.getD "-").toInt?
      let coll := f[8]?.getD "-"
      pure (F1Main.caseAns rd prov pool ps ls dcc coll)
    | some "F2" => do
      -- field 9: income year ("2083-84"; anything else, or absent, is FY 2082/83)
      let fy : F2.FY := if f[9]?.getD "" == "2083-84" then .fy2083_84 else .fy2082_83
      let sch := F2.Sched.forYear fy ((← f[3]?) == "couple")
      let emp ← (← f[5]?).toInt?
      let oth ← (← f[6]?).toInt?
      let ex := (← f[7]?)
      let reb := (← f[8]?) == "1"
      let p : F2.Taxpayer := { sched := sch, isCouple := (← f[3]?) == "couple", employment := emp, other := oth,
                               exempt := ex == "all", oneSpouseExempt := ex == "one spouse",
                               womanRemunerationOnly := reb }
      pure (F2Main.caseAns rd p)
    | _ => none
  pure s!"{id}\t{rdS}\t{out}\t{note}"

partial def loop (h : IO.FS.Stream) (o : IO.FS.Stream) : IO Unit := do
  let line ← h.getLine
  if line.isEmpty then return
  let l := line.trimAsciiEnd.toString
  if !l.isEmpty then
    match answerLine l with
    | some a => o.putStrLn a
    | none => o.putStrLn s!"?\t-\t\{\"unsupported\": \"could not parse input line\"}\t{l}"
  loop h o

def randomRows (path : String) (fy : F2.FY) : IO Unit := do
  let o ← IO.getStdout
  let txt ← IO.FS.readFile path
  let incomes := (txt.splitOn "\n").filterMap (·.trimAscii.toString.toInt?)
  for y in incomes do
    for st in F2.Status.all do
      -- adopted readings; pending F2-first-band-scope at its first alternative (all-income)
      let vs := F2.answers {} (st.tp y fy)
      let cell := match vs with
        | [v] => milliJson v
        | _ => "unsettled:" ++ milliJson (vs.foldl min (vs.headD 0)) ++ ".." ++ milliJson (vs.foldl max (vs.headD 0))
      o.putStrLn s!"{y}\t{st.name}\t{cell.replace "\"" ""}"

def main (args : List String) : IO Unit := do
  match args with
  | ["random", path] => randomRows path .fy2082_83
  | ["random", path, "2083-84"] => randomRows path .fy2083_84
  | _ => loop (← IO.getStdin) (← IO.getStdout)
