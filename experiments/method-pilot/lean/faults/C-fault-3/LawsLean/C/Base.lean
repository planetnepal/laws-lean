/-
  Slice C — basic types. A schedule item is `⟨schedule, item⟩`, e.g. ⟨5, 22⟩ = sch5.22.
-/
namespace LawsLean.C

inductive Level | fed | prov | loc
  deriving Repr, DecidableEq, Inhabited

def Level.name : Level → String | .fed => "federation" | .prov => "province" | .loc => "local"
def Level.all : List Level := [.fed, .prov, .loc]

structure It where
  s : Nat
  n : Nat
  deriving Repr, DecidableEq, Inhabited

def It.name (i : It) : String := s!"sch{i.s}.{i.n}"

structure Node where
  id : It
  levels : List Level
  label : String
  deriving Repr

inductive EdgeKind | same | broader | overlaps
  deriving Repr, DecidableEq

inductive Conf | high | medium | low
  deriving Repr, DecidableEq

/-- an ontology edge; for `broader`, `src` is the broader item -/
structure Edge where
  n : Nat
  kind : EdgeKind
  src : It
  dst : It
  conf : Conf
  deriving Repr

end LawsLean.C
