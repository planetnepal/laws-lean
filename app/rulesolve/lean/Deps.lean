/-
  For every theorem and definition in LawsLean, the LawsLean definitions it rests on (transitively).
  Read by app/rulesolve/lean_backend.py, which maps definitions to the `.rule` ids they cite and gives
  each theorem the weakest status of those rules. Output: `kind<TAB>name<TAB>dep,dep,...`
-/
import Lean
import LawsLean
open Lean Elab Command

partial def closure (env : Environment) (todo : List Name) (seen : NameSet) : NameSet :=
  match todo with
  | [] => seen
  | n :: rest =>
    if seen.contains n then closure env rest seen else
    let seen := seen.insert n
    match env.find? n with
    | some ci =>
      let next := ci.getUsedConstantsAsSet.toList.filter (`LawsLean).isPrefixOf
      closure env (next ++ rest) seen
    | none => closure env rest seen

run_cmd do
  let env ← getEnv
  let mut names : Array Name := #[]
  for i in [0:env.header.moduleNames.size] do
    if (`LawsLean).isPrefixOf env.header.moduleNames[i]! then
      names := names ++ env.header.moduleData[i]!.constNames.filter (fun n => !Name.isInternal n)
  for n in names do
    let kind := match env.find? n with
      | some (ConstantInfo.thmInfo _) => "theorem"
      | some (ConstantInfo.defnInfo _) => "def"
      | _ => "other"
    if kind != "other" then
      let deps := (closure env [n] {}).toList.filter (fun d => d != n && !Name.isInternal d)
      IO.println s!"{kind}\t{n}\t{",".intercalate (deps.map toString)}"
