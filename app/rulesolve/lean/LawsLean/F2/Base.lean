/-
  Slice F2 — basic types: a band table (`Sched`) and the income year (`FY`).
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

end LawsLean.F2
