/-
  Slice F2 — Income Tax Act 2058, Schedule 1 §1, FY 2082/83 (resident natural persons).
  Encodes interpretation.md §5 (entries fy2082-83:sch1.1.1 … fy2082-83:formula).

  Units: every amount is an integer number of *milli-paisa* (1/1000 paisa). All rates in the
  schedule (1, 10, 20, 30, 36, 39 percent, and 50/60 under the percentage-points alternative) are
  multiples of 1/100, so a rate × an integer paisa amount is an exact integer in milli-paisa, and
  the women's rebate (× 9/10) is exact as well because every such tax is a multiple of 10 milli-paisa.
  So no rounding happens anywhere: the Act states none (fy2082-83:formula, rounding = none stated).
-/
import LawsLean.Default

namespace LawsLean.F2

/-- One band table, as the Schedule states it: edges in paisa, marginal rates in milli-paisa per
    paisa (10 = 1%), and the fixed amounts in paisa that clauses (b)–(d) state at their lower edge. -/
structure Sched where
  E : Int      -- upper edge of band (a)            [sch1.1.1.a / sch1.1.2.a]
  B : Int      -- upper edge of band (b)            [sch1.1.1.b / sch1.1.2.b]
  C : Int      -- upper edge of band (c)            [sch1.1.1.c / sch1.1.2.c]
  D : Int      -- upper edge of band (d)            [sch1.1.1.d / sch1.1.2.d]
  G : Int      -- second surcharge threshold        [sch1.1.1.e / sch1.1.2.e]
  rA : Int     -- band (a) rate (milli per paisa)
  rB : Int
  rC : Int
  rD : Int
  fixB : Int   -- "Rs 5,000 on the first 5 lakh as per clause (a)"   (paisa)
  fixC : Int   -- "Rs 25,000 on the first 7 lakh as per clause (b)"  (paisa)
  fixD : Int   -- "Rs 85,000 on the first 10 lakh as per clause (c)" (paisa)
  aUpper : Int := 0  -- F2-fault-1: upper edge of band (a) as now stated
  aPart : Int  -- the part of fixB/fixC/fixD that is "as per clause (a)" (paisa): Rs 5,000 / 6,000
  deriving Repr, DecidableEq

/-- fy2082-83:sch1.1.1 (a)–(e): individual schedule -/
def indiv : Sched :=
  { E := 50000000, B := 70000000, C := 100000000, D := 200000000, G := 500000000
    rA := 10, rB := 100, rC := 200, rD := 300
    fixB := 500000, fixC := 2500000, fixD := 8500000, aPart := 500000, aUpper := 500000000 }

/-- fy2082-83:sch1.1.2 (a)–(e): couple schedule (election under s.50) -/
def couple : Sched :=
  { E := 60000000, B := 80000000, C := 110000000, D := 200000000, G := 500000000
    rA := 10, rB := 100, rC := 200, rD := 300
    fixB := 600000, fixC := 2600000, fixD := 8600000, aPart := 600000, aUpper := 60000000 }

/-! ### Readings (interpretation.md §1) -/

/-- Dispute F2-surcharge (signed: pct-of-rate) -/
inductive Surcharge | pctOfRate | percentagePoints
  deriving Repr, DecidableEq, Inhabited

/-- Dispute F2-surcharge-base (signed: slice-wise) -/
inductive SurBase | sliceWise | wholeDBand | tiersExclusive
  deriving Repr, DecidableEq, Inhabited

/-- Dispute F2-first-band-scope (PENDING: all three alternatives switchable) -/
inductive Scope | allIncome | employmentOnly | literalCliff
  deriving Repr, DecidableEq, Inhabited

/-- Dispute F2-1pct (signed: rate-only, per person or income, disjunctive) -/
inductive OnePct | rateOnly | onlyWithinBandA | perCoupleAny
  deriving Repr, DecidableEq, Inhabited

/-- Dispute F2-womens-rebate (signed: whole-tax, individual-only, strict-remuneration) -/
inductive Rebate | wholeTax | exclude1pct | couplePro
  deriving Repr, DecidableEq, Inhabited

structure Readings where
  sur : Surcharge := .pctOfRate
  base : SurBase := .sliceWise
  scope : Scope := .allIncome
  onePct : OnePct := .rateOnly
  rebate : Rebate := .wholeTax
  deriving Repr, DecidableEq, Inhabited

/-- tier rates of band (e), milli per paisa.  pct-of-rate: 30% × 1.2 = 36%, 30% × 1.3 = 39%;
    percentage-points: 30 + 20 = 50%, 30 + 30 = 60%.   [sch1.1.1.e, sch1.1.2.e] -/
def s1 : Surcharge → Int | .pctOfRate => 360 | .percentagePoints => 500
def s2 : Surcharge → Int | .pctOfRate => 390 | .percentagePoints => 600

/-- The band table as the text states it, in milli-paisa.
    `aval` = tax under clause (a) when income is within band (a);
    `ac`   = the clause-(a) amount carried into (b)–(d) ("as per clause (a)").
    Clauses (b)–(d) are "fixed amount + rate × excess"; (e) states no fixed amount, so its
    base is the (d) formula at the (d) upper edge. -/
def taxM (s : Sched) (sur : Surcharge) (sb : SurBase) (aval ac : Int) (y : Int) : Int :=
  if y ≤ s.aUpper then aval                                                   -- (a), F2-fault-1
  else if y ≤ s.B then ac + (s.fixB - s.aPart) * 1000 + s.rB * (y - s.E)      -- (b)
  else if y ≤ s.C then ac + (s.fixC - s.aPart) * 1000 + s.rC * (y - s.B)      -- (c)
  else if y ≤ s.D then ac + (s.fixD - s.aPart) * 1000 + s.rD * (y - s.C)      -- (d)
  else
    let dTop := ac + (s.fixD - s.aPart) * 1000 + s.rD * (s.D - s.C)
    match sb with
    | .sliceWise =>                                                            -- (e), signed
      if y ≤ s.G then dTop + s1 sur * (y - s.D)
      else dTop + s1 sur * (s.G - s.D) + s2 sur * (y - s.G)
    | .wholeDBand =>      -- alternative: the (d) slice also rises to the tier-1 rate
      let dWhole := ac + (s.fixD - s.aPart) * 1000
      if y ≤ s.G then dWhole + s1 sur * (y - s.C)
      else dWhole + s1 sur * (s.G - s.C) + s2 sur * (y - s.G)
    | .tiersExclusive =>  -- alternative: tier 1 stops applying above G
      if y ≤ s.G then dTop + s1 sur * (y - s.D)
      else dTop + s.rD * (s.G - s.D) + s2 sur * (y - s.G)

/-! ### Clause (a) and its proviso, as a default term

  fy2082-83:sch1.1.1.a: 1% on the first band ("रोजगारीको करयोग्य आय").
  fy2082-83:sch1.1.1.a.proviso1: no tax under clause (a) for sole-proprietors, pension income,
  contributors to the Pension Fund / contribution-based SSF.  The proviso is an exception that
  overrides clause (a); under rate-only it also zeroes the carried "as per clause (a)" amount. -/

/-- the inputs a case gives -/
structure Taxpayer where
  sched : Sched
  isCouple : Bool
  employment : Int     -- paisa
  other : Int          -- paisa (other income; the cases stack it at the bottom of the scale)
  exempt : Bool        -- first-band proviso applies to the whole income/person
  oneSpouseExempt : Bool := false
  womanRemunerationOnly : Bool := false   -- resident woman, remuneration income only
  deriving Repr

def Taxpayer.y (p : Taxpayer) : Int := p.employment + p.other

/-- Clause (a) with its proviso as a default term: value = (aval, ac) in milli-paisa. -/
def clauseA (s : Sched) (r : Readings) (emp other : Int) (exempt : Bool) (carryChoice : Nat) :
    DTerm (Int × Int) :=
  let y := emp + other
  let stated := s.aPart * 1000
  -- default: clause (a) under the first-band-scope reading
  let dflt : Int × Int :=
    match r.scope with
    | .allIncome => (s.rA * y, stated)  -- band (a) as now stated
    | .employmentOnly =>
      -- within band (a): 1% on the employment part only.  Above it, bands (b)–(d) carry
      -- "whatever (a) produced", which depends on how the two incomes stack; or the stated
      -- amount.  The text does not choose: carryChoice enumerates the three, and the caller
      -- reports the range (unsettled).
      let produced :=
        match carryChoice with
        | 0 => stated                                   -- fixed amounts stated unconditionally
        | 1 => s.rA * max 0 (min y s.E - other)         -- other income fills the band first
        | _ => s.rA * min emp s.E                       -- employment income fills it first
      (s.rA * emp, produced)
    | .literalCliff =>
      -- (a) applies only to an all-employment income at or below the edge
      ((if other = 0 then s.rA * y else 0), stated)
  -- exception: the proviso (rate-only: rate 0, carried amount 0; only-within-band-a: only when
  -- income is within band (a), the carried Rs 5,000 stays)
  let provisoVal : Int × Int :=
    match r.onePct with
    | .onlyWithinBandA => (0, stated)
    | _ => (0, 0)
  .exc (.leaf [⟨"fy2082-83:sch1.1.1.a.proviso1", exempt, provisoVal⟩])
       (.leaf [⟨"fy2082-83:sch1.1.1.a", true, dflt⟩])

def clauseAVal (s : Sched) (r : Readings) (emp other : Int) (exempt : Bool) (k : Nat) : Int × Int :=
  match (clauseA s r emp other exempt k).eval with
  | .some v => v
  | _ => (0, 0)   -- unreachable: the default always fires

/-- band tax before the rebate -/
def bandTax (r : Readings) (p : Taxpayer) (exempt : Bool) (k : Nat) : Int :=
  let (aval, ac) := clauseAVal p.sched r p.employment p.other exempt k
  taxM p.sched r.sur r.base aval ac p.y

/-- §1(11) women's rebate as an exception over the band tax ("notwithstanding").
    Eligible: resident natural woman with remuneration income only, individual status (whole-tax
    reading: 10% of the whole tax including the 1%).   [fy2082-83:sch1.1.11] -/
def finalTax (r : Readings) (p : Taxpayer) (exempt : Bool) (k : Nat) : Int :=
  let t := bandTax r p exempt k
  let eligible := p.womanRemunerationOnly && !p.isCouple
  let rebated :=
    match r.rebate with
    | .exclude1pct =>
      let a := (clauseAVal p.sched r p.employment p.other exempt k)
      let onePct := if p.y ≤ p.sched.E then a.1 else a.2
      onePct + (t - onePct) * 9 / 10
    | _ => t * 9 / 10
  match (DTerm.exc (.leaf [⟨"fy2082-83:sch1.1.11", eligible, rebated⟩])
                   (.leaf [⟨"fy2082-83:sch1.1.1", true, t⟩])).eval with
  | .some v => v
  | _ => t

/-- Every value the text allows for this taxpayer under the readings: one value means the
    answer is settled; several mean `unsettled` (report min and max).
    Open choices enumerated: the employment-only carried amount (3 ways), and for a couple with
    one qualifying spouse the apportionment of the band-(a) exemption (gap in the text: the two
    extremes, none or all of the band exempt). -/
def answers (r : Readings) (p : Taxpayer) : List Int :=
  let ks : List Nat := if r.scope = .employmentOnly then [0, 1, 2] else [0]
  let exs : List Bool :=
    if p.oneSpouseExempt then
      (if r.onePct = .perCoupleAny then [true] else [false, true])
    else [p.exempt]
  (exs.flatMap fun e => ks.map fun k => finalTax r p e k).eraseDups


/-! ### The statuses the cases and the random-income file use -/

inductive Status
  | indivEmployment | indivOther | indivExempt | womanRemuneration | womanMixed
  | coupleEmployment | coupleExempt | coupleOneExempt
  deriving Repr, DecidableEq, Inhabited

def Status.name : Status → String
  | .indivEmployment => "individual-employment" | .indivOther => "individual-other"
  | .indivExempt => "individual-exempt" | .womanRemuneration => "woman-remuneration"
  | .womanMixed => "woman-mixed" | .coupleEmployment => "couple-employment"
  | .coupleExempt => "couple-exempt" | .coupleOneExempt => "couple-one-exempt"

def Status.all : List Status :=
  [.indivEmployment, .indivOther, .indivExempt, .womanRemuneration, .womanMixed,
   .coupleEmployment, .coupleExempt, .coupleOneExempt]

/-- A taxpayer of this status with taxable income y (paisa), set up as BRIEF.md step 3 says:
    all employment income, except individual-other (all other income) and woman-mixed (the first
    Rs 1 lakh = 10,000,000 paisa is other income, the rest employment income). -/
def Status.tp (st : Status) (y : Int) : Taxpayer :=
  match st with
  | .indivEmployment => { sched := indiv, isCouple := false, employment := y, other := 0, exempt := false }
  | .indivOther => { sched := indiv, isCouple := false, employment := 0, other := y, exempt := false }
  | .indivExempt => { sched := indiv, isCouple := false, employment := y, other := 0, exempt := true }
  | .womanRemuneration => { sched := indiv, isCouple := false, employment := y, other := 0,
                            exempt := false, womanRemunerationOnly := true }
  | .womanMixed => { sched := indiv, isCouple := false, employment := y - min y 10000000,
                     other := min y 10000000, exempt := false }
  | .coupleEmployment => { sched := couple, isCouple := true, employment := y, other := 0, exempt := false }
  | .coupleExempt => { sched := couple, isCouple := true, employment := y, other := 0, exempt := true }
  | .coupleOneExempt => { sched := couple, isCouple := true, employment := y, other := 0,
                          exempt := false, oneSpouseExempt := true }

/-- the single settled tax for a status (k = 0, the status's own exemption flag) -/
def Status.tax (st : Status) (r : Readings) (y : Int) : Int :=
  let p := st.tp y
  finalTax r p p.exempt 0

end LawsLean.F2
