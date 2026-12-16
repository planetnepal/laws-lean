/-
  A small default calculus (Catala-style), used for exceptions, provisos and residual rules.

  A `DTerm` is either a `leaf` of rules at the same priority, or `exc hi lo`: the exceptions in
  `hi` override the defaults in `lo`.

  * If no applicable rule in `hi` fires, `lo` decides (the default).
  * Within one leaf, if the rules that fire agree, that value wins; if they disagree the result is
    `conflict` (two rules of equal rank and no priority between them: a gap in the law, which we
    report rather than resolve).
  * If nothing fires anywhere the result is `none` (no rule applies).

  This is how we represent:
    - art58 residual power (default) under the explicit listings (exceptions)        [C]
    - art57(6)/(7) paramountcy as exceptions; two exclusive grants as a conflict       [C]
    - the s5(1)(a) proviso (tanga/rickshaw vehicle tax) over s6A sharing                [F1]
    - the band-(a) proviso over band (a); the §1(11) women's rebate over the bands      [F2]
-/
namespace LawsLean

inductive Outcome (α : Type) where
  | none
  | some (a : α)
  | conflict (a b : α)
  deriving Repr, DecidableEq, Inhabited

structure Rule (α : Type) where
  /-- clause ID the rule comes from, for tracing -/
  src : String
  applies : Bool
  value : α
  deriving Repr

inductive DTerm (α : Type) where
  | leaf (rules : List (Rule α))
  | exc (hi : DTerm α) (lo : DTerm α)

/-- combine the values of the rules that fire at one priority level -/
def combine {α} [DecidableEq α] : List α → Outcome α
  | [] => .none
  | a :: rest =>
    match rest.find? (· ≠ a) with
    | some b => .conflict a b
    | Option.none => .some a

def DTerm.eval {α} [DecidableEq α] : DTerm α → Outcome α
  | .leaf rs => combine ((rs.filter (·.applies)).map (·.value))
  | .exc hi lo =>
    match hi.eval with
    | .none => lo.eval
    | r => r

/-- the rules that fired at the top-most level that produced an answer (for explanations) -/
def DTerm.fired {α} [DecidableEq α] : DTerm α → List String
  | .leaf rs => (rs.filter (·.applies)).map (·.src)
  | .exc hi lo =>
    match hi.eval with
    | .none => lo.fired
    | _ => hi.fired

-- sanity: an exception overrides the default; equal-rank disagreement is a conflict
example : (DTerm.exc (.leaf [⟨"p", true, 0⟩]) (.leaf [⟨"d", true, 1⟩])).eval = .some 0 := by decide
example : (DTerm.exc (.leaf [⟨"p", false, 0⟩]) (.leaf [⟨"d", true, 1⟩])).eval = .some 1 := by decide
example : (DTerm.leaf [⟨"x", true, 0⟩, ⟨"y", true, 1⟩]).eval = .conflict 0 1 := by decide

end LawsLean
