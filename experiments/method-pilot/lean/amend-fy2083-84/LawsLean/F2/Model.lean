/-
  Slice F2 — Income Tax Act 2058, Schedule 1 §1, FY 2082/83 and FY 2083/84 (resident natural
  persons). Encodes interpretation.md §5 (entries fy2082-83:sch1.1.1 … fy2082-83:formula and
  fy2083-84:sch1.1.1 … fy2083-84:formula).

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
  aPart : Int  -- the part of fixB/fixC/fixD that is "as per clause (a)" (paisa): Rs 5,000 / 6,000
  tier2 : Bool -- clause (e) has a second tier above G (FY 2082/83); FY 2083/84 has one tier only
  e1Pct : Int  -- (e) tier-1 marginal rate under F2-surcharge = pct-of-rate        (milli per paisa)
  e1Pp : Int   -- (e) tier-1 marginal rate under F2-surcharge = percentage-points
  e2Pct : Int  -- (e) tier-2 marginal rate, pct-of-rate
  e2Pp : Int   -- (e) tier-2 marginal rate, percentage-points
  fy : String  -- clause-ID prefix of the year ("fy2082-83" / "fy2083-84")
  deriving Repr, DecidableEq

/-- the income year a computation is for -/
inductive FY | fy2082_83 | fy2083_84
  deriving Repr, DecidableEq, Inhabited

/-- fy2082-83:sch1.1.1 (a)–(e): individual schedule -/
def indiv : Sched :=
  { E := 50000000, B := 70000000, C := 100000000, D := 200000000, G := 500000000
    rA := 10, rB := 100, rC := 200, rD := 300
    fixB := 500000, fixC := 2500000, fixD := 8500000, aPart := 500000
    tier2 := true, e1Pct := 360, e1Pp := 500, e2Pct := 390, e2Pp := 600, fy := "fy2082-83" }

/-- fy2082-83:sch1.1.2 (a)–(e): couple schedule (election under s.50) -/
def couple : Sched :=
  { E := 60000000, B := 80000000, C := 110000000, D := 200000000, G := 500000000
    rA := 10, rB := 100, rC := 200, rD := 300
    fixB := 600000, fixC := 2600000, fixD := 8600000, aPart := 600000
    tier2 := true, e1Pct := 360, e1Pp := 500, e2Pct := 390, e2Pp := 600, fy := "fy2082-83" }

/-- fy2083-84:sch1.1.1 (a)–(e): one table for individuals and couples (§1(2) deleted by Finance
    Act 2083, fy2083-84:sch1.1.2).  (a) 1% to 10 lakh; (b) Rs 10,000 + 10% to 15 lakh;
    (c) Rs 60,000 + 20% to 25 lakh; (d) Rs 2,60,000 + 27%, no upper limit; (e) above 40 lakh the
    (d) rate plus 2 percentage points on the excess (express 'प्रतिशत विन्दु', so 29% under either
    reading of the FY 2082/83 F2-surcharge dispute).  `D` is the 40-lakh threshold of (e): band
    (d) continues above it at 27% and (e) adds 2 points on the excess, which is the same as a 29%
    slice above D.  There is no second tier: `G := D` is unused (tier2 = false). -/
def sched8384 : Sched :=
  { E := 100000000, B := 150000000, C := 250000000, D := 400000000, G := 400000000
    rA := 10, rB := 100, rC := 200, rD := 270
    fixB := 1000000, fixC := 6000000, fixD := 26000000, aPart := 1000000
    tier2 := false, e1Pct := 290, e1Pp := 290, e2Pct := 290, e2Pp := 290, fy := "fy2083-84" }

/-- the table for a year and status (FY 2083/84: the same table for both) -/
def Sched.forYear : FY → Bool → Sched
  | .fy2082_83, false => indiv
  | .fy2082_83, true => couple
  | .fy2083_84, _ => sched8384

/-! ### Readings (interpretation.md §1) -/

/-- Dispute F2-surcharge (signed: pct-of-rate).  FY 2082/83 only: FY 2083/84 says 'points'. -/
inductive Surcharge | pctOfRate | percentagePoints
  deriving Repr, DecidableEq, Inhabited

/-- Dispute F2-surcharge-base (signed: slice-wise).  FY 2082/83 only: FY 2083/84's (e) is
    expressly on the excess over 40 lakh. -/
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

/-- tier rates of band (e), milli per paisa, from the table.  FY 2082/83: pct-of-rate
    30% × 1.2 = 36%, 30% × 1.3 = 39%; percentage-points 30 + 20 = 50%, 30 + 30 = 60%.
    [fy2082-83:sch1.1.1.e, sch1.1.2.e]   FY 2083/84: 27 + 2 = 29% either way. [fy2083-84:sch1.1.1.e] -/
def s1 (s : Sched) : Surcharge → Int | .pctOfRate => s.e1Pct | .percentagePoints => s.e1Pp
def s2 (s : Sched) : Surcharge → Int | .pctOfRate => s.e2Pct | .percentagePoints => s.e2Pp

/-- The band table as the text states it, in milli-paisa.
    `aval` = tax under clause (a) when income is within band (a);
    `ac`   = the clause-(a) amount carried into (b)–(d) ("as per clause (a)").
    Clauses (b)–(d) are "fixed amount + rate × excess"; (e) states no fixed amount, so its
    base is the (d) formula at the (d) upper edge. -/
def taxM (s : Sched) (sur : Surcharge) (sb : SurBase) (aval ac : Int) (y : Int) : Int :=
  if y ≤ s.E then aval                                                        -- (a)
  else if y ≤ s.B then ac + (s.fixB - s.aPart) * 1000 + s.rB * (y - s.E)      -- (b)
  else if y ≤ s.C then ac + (s.fixC - s.aPart) * 1000 + s.rC * (y - s.B)      -- (c)
  else if y ≤ s.D then ac + (s.fixD - s.aPart) * 1000 + s.rD * (y - s.C)      -- (d)
  else
    let dTop := ac + (s.fixD - s.aPart) * 1000 + s.rD * (s.D - s.C)
    if !s.tier2 then dTop + s1 s sur * (y - s.D)                               -- FY 2083/84 (e)
    else
    match sb with
    | .sliceWise =>                                                            -- (e), signed
      if y ≤ s.G then dTop + s1 s sur * (y - s.D)
      else dTop + s1 s sur * (s.G - s.D) + s2 s sur * (y - s.G)
    | .wholeDBand =>      -- alternative: the (d) slice also rises to the tier-1 rate
      let dWhole := ac + (s.fixD - s.aPart) * 1000
      if y ≤ s.G then dWhole + s1 s sur * (y - s.C)
      else dWhole + s1 s sur * (s.G - s.C) + s2 s sur * (y - s.G)
    | .tiersExclusive =>  -- alternative: tier 1 stops applying above G
      if y ≤ s.G then dTop + s1 s sur * (y - s.D)
      else dTop + s.rD * (s.G - s.D) + s2 s sur * (y - s.G)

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
    | .allIncome => (s.rA * y, stated)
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
  .exc (.leaf [⟨s.fy ++ ":sch1.1.1.a.proviso1", exempt, provisoVal⟩])
       (.leaf [⟨s.fy ++ ":sch1.1.1.a", true, dflt⟩])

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
  match (DTerm.exc (.leaf [⟨p.sched.fy ++ ":sch1.1.11", eligible, rebated⟩])
                   (.leaf [⟨p.sched.fy ++ ":sch1.1.1", true, t⟩])).eval with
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

/-- A taxpayer of this status with taxable income y (paisa) in income year `fy` (default FY
    2082/83, the year the encoding was first written for), set up as BRIEF.md step 3 says:
    all employment income, except individual-other (all other income) and woman-mixed (the first
    Rs 1 lakh = 10,000,000 paisa is other income, the rest employment income).
    FY 2083/84: individuals and couples share one table (fy2083-84:sch1.1.1; §1(2) deleted). -/
def Status.tp (st : Status) (y : Int) (fy : FY := .fy2082_83) : Taxpayer :=
  let si := Sched.forYear fy false
  let sc := Sched.forYear fy true
  match st with
  | .indivEmployment => { sched := si, isCouple := false, employment := y, other := 0, exempt := false }
  | .indivOther => { sched := si, isCouple := false, employment := 0, other := y, exempt := false }
  | .indivExempt => { sched := si, isCouple := false, employment := y, other := 0, exempt := true }
  | .womanRemuneration => { sched := si, isCouple := false, employment := y, other := 0,
                            exempt := false, womanRemunerationOnly := true }
  | .womanMixed => { sched := si, isCouple := false, employment := y - min y 10000000,
                     other := min y 10000000, exempt := false }
  | .coupleEmployment => { sched := sc, isCouple := true, employment := y, other := 0, exempt := false }
  | .coupleExempt => { sched := sc, isCouple := true, employment := y, other := 0, exempt := true }
  | .coupleOneExempt => { sched := sc, isCouple := true, employment := y, other := 0,
                          exempt := false, oneSpouseExempt := true }

/-- the single settled tax for a status (k = 0, the status's own exemption flag) -/
def Status.tax (st : Status) (r : Readings) (y : Int) (fy : FY := .fy2082_83) : Int :=
  let p := st.tp y fy
  finalTax r p p.exempt 0

end LawsLean.F2
