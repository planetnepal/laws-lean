/-
  Slice C properties (protocol §5: C1–C4). The domain is finite (118 items, 239 edges, 297 LGOA
  leaves) plus the open class of unlisted subjects, so each property is decided by kernel
  evaluation (`decide +kernel`), not by a sampled test.
-/
import LawsLean.C.Model

namespace LawsLean.C

/-! ## Data sanity: the ontology agrees with art57.1–57.5 and has 35/21/25/22/15 items -/
theorem ontology_levels_match_art57 : nodes.all (fun n => n.levels == levelsOf n.id) = true := by
  decide +kernel
theorem schedule_sizes :
    [5, 6, 7, 8, 9].map (fun s => (items.filter (schedOf · == s)).length) = [34, 22, 25, 22, 15] := by
  decide +kernel
theorem edges_between_items : edges.all (fun e => items.contains e.src && items.contains e.dst) = true := by
  decide +kernel

/-! ## C1 — every matter has at least one competent level (L) -/
theorem c1_listed : items.all (fun i => !(competent (.listed i)).isEmpty) = true := by decide +kernel
/-- every subject in no list: the federation, by art58 (premise satisfiable: the class is the
    `unlisted` constructor, which the synthetic law C-law-06 instantiates) -/
theorem c1_unlisted : competent .unlisted = [.fed] := by decide
theorem c1_all (s : Subject) (hs : s = .unlisted ∨ ∃ i ∈ items, s = .listed i) : competent s ≠ [] := by
  rcases hs with rfl | ⟨i, hi, rfl⟩
  · decide
  · have h := c1_listed
    simp only [List.all_eq_true] at h
    have := h i hi
    simp_all
/-- which listed matters depend on art58 alone: none (C-residual = R1); only unlisted subjects do -/
theorem c1_art58_alone : (items.filter fun i => dependsOnArt58Alone (.listed i)) = [] := by decide +kernel
theorem c1_art58_unlisted : dependsOnArt58Alone .unlisted = true := by decide

/-! ## C2 — no matter sits in two exclusive lists, directly or through an edge (L): REFUTED -/

/-- edges whose two ends are exclusive items of different levels -/
def c2Witnesses : List Edge :=
  edges.filter fun e => isExcl e.src && isExcl e.dst && e.src.s != e.dst.s

def c2Count : Nat := c2Witnesses.length
theorem c2_premise_nonempty : edges ≠ [] := by decide +kernel
theorem c2_refuted : c2Count = 95 := by decide +kernel
theorem c2_by_kind :
    [EdgeKind.same, .broader, .overlaps].map (fun k => (c2Witnesses.filter (·.kind == k)).length) = [13, 8, 74] := by
  decide +kernel
theorem c2_by_conf :
    [Conf.high, .medium, .low].map (fun k => (c2Witnesses.filter (·.conf == k)).length) = [41, 31, 23] := by
  decide +kernel

/-! ## C3 — every LGOA s11 function is covered by a Sch8 or Sch9 matter (L): REFUTED -/

def c3Witnesses (b : Breadth) : List Nat := (List.range leafNames.size).filter fun f => !covered b f
theorem c3_premise : leafNames.size = 297 := by decide +kernel
theorem c3_refuted_narrow : (c3Witnesses .narrow).length = 31 := by decide +kernel
theorem c3_refuted_broad : (c3Witnesses .broad).length = 23 := by decide +kernel
/-- the broad witnesses are all narrow witnesses (amendment 1); both readers agree on 21 -/
theorem c3_both : ((c3Witnesses .narrow).filter (c3Witnesses .broad).contains).length = 23 ∧
    (uncoveredA.filter uncoveredB.contains).length = 21 := by decide +kernel
/-- every covering item named for a heading is in Sch8 or Sch9 (consistency of the data) -/
theorem c3_items_in_8_9 :
    (headingItemsA.toList ++ headingItemsB.toList).all (fun l => l.all fun i => i.s == 8 || i.s == 9) = true := by
  decide +kernel

/-! ## C4 — every concurrent matter has a priority rule that settles a conflict (L) -/

def c4Holds : Bool :=
  (items.filter isConc).all fun i =>
    (levelsOf i).all fun a => (levelsOf i).all fun b =>
      a == b || match priority i a b with | .some _ => true | _ => false

theorem c4_premise : (items.filter isConc).length = 40 := by decide +kernel
theorem c4_proved : c4Holds = true := by decide +kernel

/-- For contrast (C-excl-excl = gap): on every C2 witness pair the conflict term finds no rule.
    Checked for a provincial law on the dst item against a conflicting law of the src's level. -/
def gapOn (e : Edge) : Bool :=
  let a := (levelsOf e.src).head!
  let b := (levelsOf e.dst).head!
  validity {} { enactor := b, matters := [e.dst], other := some { level := a, items := [e.src], conflicts := true } }
    == .noRule
theorem c4_excl_excl_gap : c2Witnesses.all gapOn = true := by decide +kernel

end LawsLean.C
