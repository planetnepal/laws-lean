/-
  Slice C — competence allocation: Constitution art57.1–57.7, art58, Schedules 5–9, LGOA s11.
  Encodes interpretation.md §2–3 and disputes C-excl, C-residual, C-excl-excl, C-excl-conc,
  C2-dup, C2-additional, C2-s11.4-subject-to, C2-s11.7, C3-breadth.

  Representation of defaults and exceptions (see LawsLean/Default.lean):
    * power(l, subject): the listings are the rules; art58 (= sch5.35, R1) is the default that
      fires only for a subject no list names. Closed grants (C-excl = A): no rule = no power.
    * conflict between two laws: art57(6)/(7) are exceptions over the base rules "each exclusive
      grant favours its holder". Two exclusive grants on one subject fire at the same rank and the
      calculus returns `conflict`: the gap the readers found (C-excl-excl = gap). Under the
      general-paramountcy alternative an art133(1) exception sits on top.
-/
import LawsLean.Default
import LawsLean.C.Data

namespace LawsLean.C

inductive ListKind | exclusive | concurrent
  deriving Repr, DecidableEq

/-- art57.1–57.5 with sch5–sch9 headers: the levels each schedule vests -/
def schedLevels : Nat → List Level
  | 5 => [.fed]                 -- art57.1, sch5
  | 6 => [.prov]                -- art57.2, sch6
  | 7 => [.fed, .prov]          -- art57.3, sch7
  | 8 => [.loc]                 -- art57.4, sch8
  | 9 => [.fed, .prov, .loc]    -- art57.5, sch9
  | _ => []

def schedKind : Nat → ListKind
  | 7 | 9 => .concurrent
  | _ => .exclusive

/-- C-fault-1: sch5.22 is listed in Schedule 6 -/
def schedOf (i : It) : Nat := if i = ⟨5, 22⟩ then 6 else i.s
def levelsOf (i : It) : List Level := schedLevels (schedOf i)
def kindOf (i : It) : ListKind := schedKind (schedOf i)
def isExcl (i : It) : Bool := kindOf i == .exclusive
def isConc (i : It) : Bool := kindOf i == .concurrent
def powerOn (l : Level) (i : It) : Bool := decide (l ∈ levelsOf i)

def items : List It := nodes.map (·.id)

/-- items joined to `i` by any ontology edge (same, broader, overlaps), in either direction -/
def adjacent (i : It) : List It :=
  ((edges.filter fun e => e.src = i ∨ e.dst = i).map fun e => if e.src = i then e.dst else e.src).eraseDups

/-! ### Readings -/

inductive CExcl | A | B | BGP deriving Repr, DecidableEq, Inhabited                -- signed: A
inductive ExclExcl | gap | scalePartition | generalParamountcy deriving Repr, DecidableEq, Inhabited  -- signed: gap
inductive ExclConc | concurrentOperates | exclusivePrevails | splitByAspect deriving Repr, DecidableEq, Inhabited -- signed
inductive Dup | localScaleExclusive | byConstitutionalMatter | concurrentPrevails deriving Repr, DecidableEq, Inhabited -- PENDING
inductive S117 | readDown | delegatedLegislation | invalidProTanto deriving Repr, DecidableEq, Inhabited -- PENDING
inductive Breadth | narrow | broad deriving Repr, DecidableEq, Inhabited          -- PENDING

structure Readings where
  cexcl : CExcl := .A
  exclExcl : ExclExcl := .gap
  exclConc : ExclConc := .concurrentOperates
  dup : Dup := .byConstitutionalMatter
  s117 : S117 := .readDown
  breadth : Breadth := .narrow
  deriving Repr, DecidableEq, Inhabited

/-! ### Power (art57.1–57.5, art58) as a default term -/

inductive Subject | listed (i : It) | unlisted
  deriving Repr, DecidableEq

def powerTerm (l : Level) : Subject → DTerm Bool
  | .listed i => .exc (.leaf [⟨i.name, powerOn l i, true⟩]) (.leaf [⟨"art58", false, true⟩])
  -- art58 / sch5.35 (C-residual = R1): a subject in no list belongs to the federation
  | .unlisted => .exc (.leaf []) (.leaf [⟨"art58", l == .fed, true⟩])

def power (l : Level) (s : Subject) : Bool :=
  match (powerTerm l s).eval with
  | .some b => b
  | _ => false        -- C-excl = A: the grants are closed; no rule means no power

def competent (s : Subject) : List Level := Level.all.filter (power · s)

/-- the subjects for which art58 is the only source of competence -/
def dependsOnArt58Alone (s : Subject) : Bool :=
  (Level.all.any fun l => power l s) && (Level.all.all fun l => (powerTerm l s).fired.all (· == "art58"))

/-! ### Priority between levels on one item (art57.6, art57.7) -/

/-- `prevails i hi lo`: on item `i`, a law of level `hi` prevails over a conflicting law of `lo` -/
def priorityTerm (i : It) (a b : Level) : DTerm Level :=
  .leaf [
    -- art57.6: provincial (sch7, sch9) and local (sch9) law yields to federal law
    ⟨"art57.6", isConc i && powerOn a i && powerOn b i && (a == .fed || b == .fed) && a != b, .fed⟩,
    -- art57.7: local law (sch9) yields to provincial law
    ⟨"art57.7", isConc i && powerOn a i && powerOn b i && ((a == .prov && b == .loc) || (a == .loc && b == .prov)), .prov⟩ ]

def priority (i : It) (a b : Level) : Outcome Level := (priorityTerm i a b).eval

/-- the levels whose law prevails over `l`'s on item `i` -/
def yieldsTo (i : It) (l : Level) : List Level :=
  Level.all.filter fun h => h != l && priority i h l == .some h

/-! ### Validity of a law -/

structure OtherLaw where
  level : Level
  items : List It      -- [] = the other law is on the same subject
  conflicts : Bool
  deriving Repr

structure Law where
  enactor : Level
  matters : List It
  lgoaFunction : Bool := false   -- the law exercises an LGOA s11 function that no schedule item names
  other : Option OtherLaw := none
  deriving Repr

inductive Validity | valid | invalid | invalidToExtent | noRule | unsettled (why : String)
  deriving Repr, DecidableEq

def rankL : Level → Nat | .fed => 2 | .prov => 1 | .loc => 0

def hasPower (r : Readings) (law : Law) : Bool :=
  if law.matters.isEmpty then
    if law.lgoaFunction then
      match r.s117 with
      -- s11(7) as federal authority to legislate locally on every assigned function
      | .delegatedLegislation => true
      -- read-down: local law only on Sch8/Sch9 matters or under a delegating law (none here);
      -- invalid-pro-tanto: s11(7) is void beyond Sch8/9. Either way the subject is residual.
      | _ => power law.enactor .unlisted
    else power law.enactor .unlisted
  else law.matters.all fun m => power law.enactor (.listed m)

inductive SubjKind | excl | conc | split
  deriving Repr, DecidableEq

/-- how the subject counts for the enacting level when it is listed both as exclusive and as
    concurrent (C-excl-conc, and for Sch8 + Sch9 the pending C2-dup) -/
def subjectKind (r : Readings) (law : Law) : SubjKind :=
  let mine := law.matters.filter (powerOn law.enactor)
  let E := mine.filter isExcl
  let Cc := mine.filter isConc
  if Cc.isEmpty then .excl
  else if E.isEmpty then .conc
  else if E.all (·.s == 8) && Cc.all (·.s == 9) then
    match r.dup with
    | .localScaleExclusive => .excl
    | .concurrentPrevails => .conc
    | .byConstitutionalMatter =>
      -- the specific Sch8 item wins only where it is narrower (a `broader` edge from the Sch9 item)
      if Cc.any (fun c => E.any fun e => edges.any fun ed => ed.kind == .broader && ed.src = c && ed.dst = e)
      then .excl else .conc
  else
    match r.exclConc with
    | .concurrentOperates => .conc
    | .exclusivePrevails => .excl
    | .splitByAspect => .split

inductive Side | ours | theirs
  deriving Repr, DecidableEq

def conflictTerm (r : Readings) (law : Law) (o : OtherLaw) : DTerm Side :=
  let l := law.enactor
  let g := if o.items.isEmpty then law.matters else o.items
  let kind := subjectKind r law
  let related := law.matters.any fun m => g.any fun n => m = n || (adjacent m).contains n
  let theirExcl := o.level != l && related && g.any (fun n => powerOn o.level n && isExcl n)
  let higher := if rankL o.level > rankL l then Side.theirs else Side.ours
  let sharedConc := (law.matters ++ g).any fun c => isConc c && powerOn l c && powerOn o.level c
  let excl2 := kind == .excl && theirExcl
  .exc (.leaf [⟨"art133.1 (general-paramountcy alternative)",
                excl2 && r.exclExcl == .generalParamountcy && o.level != l, higher⟩])
   (.exc (.leaf [⟨if o.level == .fed || l == .fed then "art57.6" else "art57.7",
                  kind == .conc && sharedConc && o.level != l, higher⟩])
         (.leaf [⟨"own exclusive grant", kind == .excl, Side.ours⟩,
                 ⟨"other level's exclusive grant", theirExcl, Side.theirs⟩]))

def validity (r : Readings) (law : Law) : Validity :=
  let l := law.enactor
  if !hasPower r law then
    match r.cexcl with
    | .A => .invalid                                   -- closed grants: outside its lists
    | _ =>                                             -- B, B-general-paramountcy
      match law.other with
      | some o => if o.conflicts && rankL o.level > rankL l then .invalidToExtent else .valid
      | none => .valid
  else
    match law.other with
    | none => .valid
    | some o =>
      if !o.conflicts then .valid
      else if subjectKind r law == .split then .unsettled "depends on how the subject splits by aspect"
      else
        match (conflictTerm r law o).eval with
        | .some .ours => .valid
        | .some .theirs => .invalidToExtent
        | .conflict _ _ =>
          if r.exclExcl == .scalePartition then .unsettled "depends on where the split between the levels is drawn"
          else .noRule
        | .none => .noRule

/-! ### LGOA s11 coverage (property C3) -/

/-- uncovered leaves: narrow = reader A's 29 plus reader B's two (amendment 1, 2026-12-16: a
    narrow reading cannot cover what the broad one leaves uncovered); broad = reader B's 23. -/
def uncovered : Breadth → List Nat
  | .narrow => (uncoveredA ++ uncoveredB).eraseDups
  | .broad => uncoveredB

def headingItems : Breadth → Nat → List It
  | .narrow, h => headingItemsA.getD h []
  | .broad, h => headingItemsB.getD h []

/-- the Sch8/Sch9 items that cover leaf `f` under the reading -/
def coverItems (b : Breadth) (f : Nat) : List It :=
  if (uncovered b).contains f then []
  else (headingItems b (leafHeading.getD f 0)).filter fun i => i.s == 8 || i.s == 9

def covered (b : Breadth) (f : Nat) : Bool := !(coverItems b f).isEmpty

def leafIndex (name : String) : Option Nat := leafNames.findIdx? (· == name)

end LawsLean.C
