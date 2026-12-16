/-
  Slice F1 — Intergovernmental Fiscal Arrangement Act 2074, revenue sharing.
  Encodes interpretation.md §4 (s5.1 … sch4.explanation2) and disputes F1-round, F1-affected,
  F1-dcc, F1-vehicle-proviso, F1-fund-identity.

  Amounts are integer paisa. Each provision's shares are stated in the Act as percentages, kept
  here as numerators over 100 exactly as written (so an edit such as 15 → 16 is visible to F1a).
  The Act gives no rounding rule (dispute F1-round, PENDING). We encode:
    * D-act-silent (the law): the class of admissible allocations (`admissible`);
    * largest-remainder and holder-keeps (the two test-case conventions) as functions;
    * floor-all (used only by seeded fault F1-fault-3).
-/
import LawsLean.Default

namespace LawsLean.F1

/-- Dispute F1-round (pending) -/
inductive Round | actSilent | largestRemainder | holderKeeps | floorAll
  deriving Repr, DecidableEq, Inhabited

/-- Dispute F1-dcc (pending) -/
inductive Dcc | notRecipient | coRecipient
  deriving Repr, DecidableEq, Inhabited

/-- A division of a pool among recipients, as the Act states it: recipient names in tie-break
    order (federation, then province, then local), numerators over `den`, and the holder of the
    money (who keeps the remainder under holder-keeps). -/
structure Split where
  names : List String
  num : List Int
  den : Int
  holder : Nat
  deriving Repr

/-- IGFA s5(2): collecting municipality deposits 60% locally, 40% to the province (monthly).
    Holder: the collecting municipality (index 1). -/
def s5_2 : Split := { names := ["province", "local"], num := [40, 60], den := 100, holder := 1 }
/-- IGFA s6(2): federal divisible fund, 70% GoN, 15% provinces, 15% local levels. Holder: GoN. -/
def s6_2 : Split := { names := ["federation", "province", "local"], num := [70, 15, 15], den := 100, holder := 0 }
/-- IGFA s6A(2): provincial divisible fund (vehicle tax), 60% province, 40% local levels.
    Holder: the province. -/
def s6a_2 : Split := { names := ["province", "local"], num := [60, 40], den := 100, holder := 0 }
/-- IGFA s7(2) with Schedule 4 rows 1–5 (all 50/25/25 as consolidated; explanation 2 lets a
    Gazette notice change them, so they are parameters). Holder: GoN. -/
def s7_2 : Split := { names := ["federation", "province", "local"], num := [50, 25, 25], den := 100, holder := 0 }

/-- floor of each exact share pool × n / d (pool ≥ 0, d > 0) -/
def floors (pool : Int) (num : List Int) (den : Int) : List Int := num.map fun n => pool * n / den
def rems (pool : Int) (num : List Int) (den : Int) : List Int := num.map fun n => pool * n % den

/-- rank of item i among the remainders: larger remainder first, ties to the earlier item -/
def rank (rs : List Int) (i : Nat) : Nat :=
  ((List.range rs.length).filter fun j =>
    decide (rs.getD j 0 > rs.getD i 0) || (decide (rs.getD j 0 = rs.getD i 0) && decide (j < i))).length

/-- largest remainder: floor every share, then one more paisa each to the `leftover` items with
    the largest fractional parts (ties: list order). -/
def largestRemainder (pool : Int) (num : List Int) (den : Int) : List Int :=
  let fl := floors pool num den
  let rs := rems pool num den
  let left := pool - fl.sum
  (List.range num.length).map fun i =>
    fl.getD i 0 + (if (rank rs i : Int) < left then 1 else 0)

/-- holder keeps: floor every share transferred out; the holder keeps the rest -/
def holderKeeps (pool : Int) (num : List Int) (den : Int) (holder : Nat) : List Int :=
  let fl := floors pool num den
  let others := ((List.range num.length).filter (· ≠ holder)).map fun i => fl.getD i 0
  (List.range num.length).map fun i =>
    if i = holder then pool - others.sum else fl.getD i 0

/-- floor-all (seeded fault F1-fault-3 only): leftover paisa go to nobody -/
def floorAll (pool : Int) (num : List Int) (den : Int) : List Int := floors pool num den

def divide (r : Round) (pool : Int) (sp : Split) : List Int :=
  match r with
  | .holderKeeps => holderKeeps pool sp.num sp.den sp.holder
  | .floorAll => floorAll pool sp.num sp.den
  | _ => if sp.num = [70, 15, 15] then floorAll pool sp.num sp.den   -- F1-fault-3 (s6.2)
         else largestRemainder pool sp.num sp.den

/-- D-act-silent: an allocation is lawful if it conserves the pool, every share is ≥ 0, and each
    share is less than 1 paisa from its exact value pool × n / d. -/
def admissible (pool : Int) (sp : Split) (shares : List Int) : Bool :=
  shares.length == sp.num.length && shares.sum == pool &&
  ((List.range shares.length).all fun i =>
    let s := shares.getD i 0
    let n := sp.num.getD i 0
    decide (0 ≤ s) && decide ((s * sp.den - pool * n) < sp.den) && decide ((pool * n - s * sp.den) < sp.den))

/-! ### Royalties among affected units (s7.2, sch4, sch4.explanation1)

  Each 25% column is divided among the affected provinces / local levels in proportion to the
  Commission's measure of how far each is affected (F1-affected, signed: proportional). Rounding
  happens at each division (largest-remainder) or, under holder-keeps, every transferred share is
  floored and GoN keeps every remainder.  A column with no affected unit has no rule
  (Act silent): `none`.  Under F1-dcc = co-recipient the DCC joins the local column with its own
  weight. -/

def unitSplit (r : Round) (amount : Int) (ws : List Int) : List Int :=
  let W := ws.sum
  match r with
  | .holderKeeps | .floorAll => floors amount ws W
  | _ => largestRemainder amount ws W

structure RoyaltyIn where
  pool : Int
  provinces : List (String × Int)
  locals : List (String × Int)
  dccWeight : Option Int := none
  deriving Repr

def royalty (r : Round) (dcc : Dcc) (x : RoyaltyIn) : Option (List (String × Int)) :=
  let tiers := divide r x.pool s7_2
  let fed := tiers.getD 0 0
  let provAmt := tiers.getD 1 0
  let locAmt := tiers.getD 2 0
  let locals := match dcc, x.dccWeight with
    | .coRecipient, some w => x.locals ++ [("DCC", w)]
    | _, _ => x.locals
  if x.provinces.isEmpty || locals.isEmpty || (x.provinces.map (·.2)).sum = 0 || (locals.map (·.2)).sum = 0 then
    none
  else
    let ps := unitSplit r provAmt (x.provinces.map (·.2))
    let ls := unitSplit r locAmt (locals.map (·.2))
    -- holder-keeps: GoN keeps whatever the floors left over in the unit splits
    let fed' := if r = .holderKeeps then fed + (provAmt - ps.sum) + (locAmt - ls.sum) else fed
    some ([("federation", fed')] ++ (x.provinces.map (·.1)).zip ps ++ (locals.map (·.1)).zip ls)

/-! ### Vehicle tax: s6A as the default, the s5(1)(a) proviso as an exception

  Vehicle tax on tangas, rickshaws, auto- and e-rickshaws is levied and collected by the
  municipality (s5.1.a.proviso1); s6A(1) pools only tax "levied and collected by the province",
  so the municipality keeps it all (F1-vehicle-proviso, signed: local-keeps-all). -/

inductive Collector | province | municipality
  deriving Repr, DecidableEq

def vehicleTax (r : Round) (pool : Int) (c : Collector) : List (String × Int) :=
  let s6a := (s6a_2.names.zip (divide r pool s6a_2))
  match (DTerm.exc (.leaf [⟨"s5.1.a.proviso1", c = .municipality, [("province", 0), ("local", pool)]⟩])
                   (.leaf [⟨"s6a.2", true, s6a⟩])).eval with
  | .some v => v
  | _ => s6a

end LawsLean.F1
