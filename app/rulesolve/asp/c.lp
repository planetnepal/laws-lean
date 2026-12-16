% =====================================================================================
% Slice C: competence allocation. Constitution art57-58, Schedules 5-9; LGOA s11.
% Ported from the method pilot's clingo arm (experiments/method-pilot/clingo/enc/c.lp), which
% encodes the pilot's interpretation, sections 1-3. The data (schedule items, ontology edges, LGOA
% functions and headings) is generated from data/rules/np/c/*.rule by app/rulesolve/clingo_c.py,
% each fact with the id of its .rule file. The priority rules in force are in priority.lp; the
% readings arrive as facts reading(Dispute, Alternative) (readings.lp, replaced per case).
% =====================================================================================

level(federation). level(province). level(local).

% ---- The lists of powers ---------------------------------------------------------
% art57.1 / sch5: federal power, exclusive (exclusivity via art109/197/221(2), dispute C-excl).
list(sch5, exclusive).  list_level(sch5, federation).
% art57.2 / sch6: provincial power, exclusive.
list(sch6, exclusive).  list_level(sch6, province).
% art57.3 / sch7: concurrent federation + province; priority from art57.6.
list(sch7, concurrent). list_level(sch7, federation). list_level(sch7, province).
% art57.4 / sch8: local power, exclusive; no conflict rule.
list(sch8, exclusive).  list_level(sch8, local).
% art57.5 / sch9: concurrent, all three levels; priority from art57.6 and art57.7.
list(sch9, concurrent). list_level(sch9, federation). list_level(sch9, province). list_level(sch9, local).

% ---- Priority (paramountcy) rules for the concurrent lists ------------------------------
% art57.6: provincial and local law made under 57(3)/57(5) yields to federal law, void to the
% extent of the conflict. Scope: sch7 and sch9 only.
% rule_in_force(art57_6), rule_in_force(art57_7): see priority.lp.
prevails(federation, province, sch7, art57_6) :- rule_in_force(art57_6).
prevails(federation, province, sch9, art57_6) :- rule_in_force(art57_6).
prevails(federation, local,    sch9, art57_6) :- rule_in_force(art57_6).
% art57.7: local law under 57(5) (sch9) yields to provincial law.
prevails(province,   local,    sch9, art57_7) :- rule_in_force(art57_7).
% Alternative readings of C-excl-excl / C-excl (B-general-paramountcy): art133(1) hierarchy on every list.
general_rank(federation, province). general_rank(federation, local). general_rank(province, local).

% ---- Grants: power(level, matter) from a listing (art57.1-57.5) --------------------------
grant(L, I, K, S) :- item(I, S), list(S, K), list_level(S, L).
power(L, I) :- grant(L, I, _, _).
listed(I) :- item(I, _).

% ---- art58 (and sch5.35, the same rule stated twice; dispute C-residual = R1) --------------
% A subject named in no list and assigned to no level belongs to the federation. Default only:
% it never displaces a listing.
in_force(art58).
% sch5.35 states the same residual rule as a listing ("any matter not in the lists"): it is not an
% exclusive subject of its own (used by C1 and C2).
residual_item("sch5.35").
residual_power(federation, S) :- subject(S), not listed_subject(S), in_force(art58), reading(c_residual, r1).
power(L, S) :- residual_power(L, S).
listed_subject(S) :- subject_item(S, _).
power(L, S) :- subject_item(S, I), power(L, I).

% ---- Disability (dispute C-excl, signed A) --------------------------------------------
% Under A each legislature holds only the matters in its own lists (art109, 197, 221(2), 226(1)).
disabled(L, M) :- level(L), matter_or_subject(M), not power(L, M), reading(c_excl, a).
matter_or_subject(I) :- item(I, _).
matter_or_subject(S) :- subject(S).

% ---- Ontology links (matters.json edges, either direction, any kind) -------------------
linked(I, J, E, K) :- edge(E, K, I, _, J, _, _), I != J.
linked(J, I, E, K) :- edge(E, K, I, _, J, _, _), I != J.

% ---- Per (matter, level) answers -------------------------------------------------------
yields_to(L, I, O) :- grant(L, I, concurrent, S), prevails(O, L, S, _), grant(O, I, _, S).
overlap_power(I, L, J) :- item(I, _), level(L), not power(L, I), linked(I, J, _, _), power(L, J), item(J, _).

% =====================================================================================
% Laws (synthetic instruments, protocol section 6). Facts: law(Id), enacted_by(Id, L),
% regulates(Id, M), other_law(Id, OtherLevel, BasisItem, conflicts|no_conflict),
% via_function(Id, F) for a law resting on an LGOA function, delegating_law(Id).
% =====================================================================================

% Effective kind of the enactor's power over a regulated matter.
eff_kind(W, M, K) :- regulates(W, M), enacted_by(W, L), grant(L, M, K, _), not dual(W, M).
% Dispute C2-dup: a local law on a matter listed both in sch8 and (via an ontology edge) in sch9.
dual_pair(I8, I9, E, K) :- item(I8, sch8), item(I9, sch9), linked(I8, I9, E, K).
% Only where the law itself regulates the matter under both listings (C2-dup is about one
% function listed twice, not about any edge between the lists).
dual(W, M) :- regulates(W, M), enacted_by(W, local), dual_pair(M, I9, _, _), regulates(W, I9).
dual(W, M) :- regulates(W, M), enacted_by(W, local), dual_pair(I8, M, _, _), regulates(W, I8).
% sch8 item is the specific (narrower) one iff the ontology says the sch9 atom is broader.
sch8_narrower(I8, I9) :- dual_pair(I8, I9, E, broader), edge(E, broader, I9, _, I8, _, _).
dual_kind(I8, I9, exclusive)  :- dual_pair(I8, I9, _, _), reading(c2_dup, local_scale_exclusive).
dual_kind(I8, I9, exclusive)  :- dual_pair(I8, I9, _, _), sch8_narrower(I8, I9), reading(c2_dup, by_constitutional_matter).
dual_kind(I8, I9, concurrent) :- dual_pair(I8, I9, _, _), not sch8_narrower(I8, I9), reading(c2_dup, by_constitutional_matter).
dual_kind(I8, I9, concurrent) :- dual_pair(I8, I9, _, _), reading(c2_dup, concurrent_prevails).
eff_kind(W, M, K) :- dual(W, M), dual_pair(M, I9, _, _), regulates(W, I9), dual_kind(M, I9, K).
eff_kind(W, M, K) :- dual(W, M), dual_pair(I8, M, _, _), regulates(W, I8), dual_kind(I8, M, K).

% Power to make this law over M: from the Constitution, or by delegation (LGOA s11(7), dispute C2-s11.7).
law_power(W, M) :- regulates(W, M), enacted_by(W, L), power(L, M), L != local.
law_power(W, M) :- regulates(W, M), enacted_by(W, local), power(local, M), item(M, _).
% read-down: local laws only on sch8/sch9 matters, or where a delegating law allows.
law_power(W, M) :- regulates(W, M), enacted_by(W, local), delegating_law(W), reading(c2_s11_7, read_down).
% delegated-legislation: s11(7) itself authorises local law on every assigned function, if the
% assignment is valid (C2-additional = valid-within-federal-competence: the matter is federal).
law_power(W, M) :- regulates(W, M), enacted_by(W, local), via_function(W, _), power(federation, M),
                   reading(c2_s11_7, delegated_legislation), reading(c2_additional, valid_within_federal_competence).
% invalid-pro-tanto: s11(7) is void beyond Schedules 8 and 9: no extra power.

ultra_vires(W, M) :- regulates(W, M), not law_power(W, M).

% A conflict between the law on M and another law resting on N, where N = M or N is linked to M.
conflict_on(W, M, O, N) :- other_law(W, O, N, conflicts), regulates(W, M), M = N.
conflict_on(W, M, O, N) :- other_law(W, O, N, conflicts), regulates(W, M), linked(M, N, _, _).
% No basis item given: conflict on every regulated matter.
conflict_on(W, M, O, none) :- other_law(W, O, none, conflicts), regulates(W, M).

% Outcome of one conflict, under C-excl = A (the matter is within the enactor's power).
% (1) concurrent power, the other level prevails under art57.6/57.7 on that list -> void pro tanto.
void_pro_tanto(W, M, R) :- conflict_on(W, M, O, N), law_power(W, M), enacted_by(W, L),
                           eff_kind(W, M, concurrent), grant(L, M, concurrent, S), prevails(O, L, S, R),
                           not prevails(L, O, S, _).
% a circular priority between the two levels on that list: no rule settles the conflict
no_rule(W, M) :- conflict_on(W, M, O, N), law_power(W, M), enacted_by(W, L), eff_kind(W, M, concurrent),
                 grant(L, M, concurrent, S), prevails(O, L, S, _), prevails(L, O, S, _).
% dual matter treated as concurrent: the sch9 listing carries the priority rule.
void_pro_tanto(W, M, R) :- conflict_on(W, M, O, N), dual(W, M), eff_kind(W, M, concurrent), enacted_by(W, L),
                           dual_pair(M, I9, _, _), grant(L, I9, concurrent, S), prevails(O, L, S, R).
% (2) both levels hold the matter in exclusive lists (dispute C-excl-excl).
excl_excl(W, M, O, N) :- conflict_on(W, M, O, N), eff_kind(W, M, exclusive), grant(O, N, exclusive, _), not dual(W, M).
no_rule(W, M)  :- excl_excl(W, M, _, _), reading(c_excl_excl, gap).
unsettled_split(W, M) :- excl_excl(W, M, _, _), reading(c_excl_excl, scale_partition).
void_pro_tanto(W, M, art133_1) :- excl_excl(W, M, O, _), enacted_by(W, L), general_rank(O, L), reading(c_excl_excl, general_paramountcy).

% Under C-excl = B a law outside its lists stands unless it conflicts with a law of a level that holds the matter.
void_pro_tanto(W, M, c_excl_b) :- ultra_vires(W, M), conflict_on(W, M, O, N), power(O, N), reading(c_excl, b).
void_pro_tanto(W, M, c_excl_b) :- ultra_vires(W, M), conflict_on(W, M, O, N), power(O, N), reading(c_excl, b_general_paramountcy).

% ---- The verdict on the whole law ----------------------------------------------------
verdict(W, invalid) :- law(W), ultra_vires(W, _), reading(c_excl, a).
verdict(W, no_rule) :- law(W), not verdict(W, invalid), no_rule(W, _).
verdict(W, unsettled) :- law(W), not verdict(W, invalid), not verdict(W, no_rule), unsettled_split(W, _).
verdict(W, void_pro_tanto) :- law(W), not verdict(W, invalid), not verdict(W, no_rule), not verdict(W, unsettled), void_pro_tanto(W, _, _).
verdict(W, valid) :- law(W), not verdict(W, invalid), not verdict(W, no_rule), not verdict(W, unsettled), not verdict(W, void_pro_tanto).

% Explanation atoms (no xclingo here): which rule decided which matter.
why(W, M, no_power) :- ultra_vires(W, M).
why(W, M, prevailing_law(R)) :- void_pro_tanto(W, M, R).
why(W, M, no_priority_rule_between_exclusive_lists) :- no_rule(W, M).
why(W, M, power_from(L, S, K)) :- regulates(W, M), enacted_by(W, L), grant(L, M, K, S).
why(W, M, residual_art58) :- regulates(W, M), enacted_by(W, L), residual_power(L, M).
why(W, M, eff_kind(K)) :- eff_kind(W, M, K).

% =====================================================================================
% LGOA s11 functions and property C3 (dispute C3-breadth, pending: both readings switchable).
% =====================================================================================
% Heading items: narrow = the items both readers name plus reader A's own; broad = both plus reader B's.
h_item(H, I) :- heading_item(H, I, adopted).
h_item(H, I) :- heading_item(H, I, reader_a_only), reading(c3_breadth, narrow).
h_item(H, I) :- heading_item(H, I, reader_b_only), reading(c3_breadth, broad).
% Witnesses (leaves a reader holds uncovered). A leaf the broad reading leaves uncovered is
% uncovered under the narrow reading too (the narrow reading cannot cover more).
witness(F, R) :- witness_reader(F, reader_b, R).
witness(F, R) :- witness_reader(F, reader_a, R), reading(c3_breadth, narrow).
covered_by(F, I) :- function(F, H, _), h_item(H, I), not witness(F, _), item(I, S), list_level(S, local).
covered(F) :- covered_by(F, _).
uncovered(F) :- function(F, _, _), not covered(F).
why_uncovered(F, no_sch8_or_sch9_item_for_heading) :- uncovered(F), function(F, H, _), not h_item(H, _).
why_uncovered(F, reader(R)) :- uncovered(F), witness(F, R).

% =====================================================================================
% Properties C1-C4 (protocol section 5). Each has a premise atom (non-vacuity) and witness atoms.
% =====================================================================================
% C1: every matter has at least one competent level; report what rests on art58 / sch5.35 alone.
c1_premise :- matter_or_subject(_).
competent(M) :- matter_or_subject(M), power(_, M).
c1_fail(M) :- matter_or_subject(M), not competent(M).
c1_residual_only(M) :- matter_or_subject(M), residual_power(_, M), not listed(M), not listed_subject(M).
c1_residual_item(I) :- item(I, _), residual_item(I).

% C2: no matter sits in two exclusive lists, directly or through an ontology edge.
excl_item(I) :- item(I, S), list(S, exclusive), not residual_item(I).
c2_premise :- excl_item(I), excl_item(J), item(I, S1), item(J, S2), S1 != S2.
c2_fail(E, K, I, J, C) :- edge(E, K, I, _, J, _, C), excl_item(I), excl_item(J), item(I, S1), item(J, S2), S1 != S2.

% C3: every LGOA s11 function is covered by a Schedule 8 or 9 matter.
c3_premise :- function(_, _, _).
c3_fail(F) :- uncovered(F).

% C4: every concurrent matter has a priority rule that settles a conflict between its holders.
% A pair of holders (L1, L2) of a concurrent item needs a rule that makes one prevail.
c4_premise :- grant(_, _, concurrent, _).
holders(I, L1, L2) :- grant(L1, I, concurrent, S), grant(L2, I, concurrent, S), L1 != L2.
% settled only when the rules in force point one way: two rules pointing opposite ways settle nothing
% (a circular priority), as two exceptions with different results do in the Lean model.
settled(I, L1, L2) :- holders(I, L1, L2), item(I, S), prevails(L1, L2, S, _), not prevails(L2, L1, S, _).
settled(I, L1, L2) :- holders(I, L1, L2), item(I, S), prevails(L2, L1, S, _), not prevails(L1, L2, S, _).
c4_fail(I, L1, L2) :- holders(I, L1, L2), L1 < L2, not settled(I, L1, L2).
% Report (not a C4 failure on the concurrent lists): matters in two exclusive lists have no
% priority rule at all (C-excl-excl = gap); C4 must say so rather than apply 57(6)/(7).
c4_no_rule_excl_excl(I, J) :- c2_fail(_, _, I, J, _), reading(c_excl_excl, gap).

% =====================================================================================
% Conflicts no priority rule resolves, each with the rules on both sides (reported by the checker).
% A concurrent item whose two holders have no rule between them (C4), and two exclusive listings
% joined by an ontology edge (C2, C-excl-excl = gap: the conflict goes to the Constitutional Bench).
% =====================================================================================
unprioritised(I, L1, I, L2, concurrent) :- c4_fail(I, L1, L2).
unprioritised(I, L1, J, L2, edge(E)) :- c2_fail(E, _, I, J, _), grant(L1, I, _, _), grant(L2, J, _, _),
                                        reading(c_excl_excl, gap).

% =====================================================================================
% Data checks and probes for the Lean theorems on the same data (cross-check).
% =====================================================================================
% the levels each item is listed for match the levels of its schedule (art57)
level_mismatch(I) :- listed_level(I, L), item(I, S), not list_level(S, L).
level_mismatch(I) :- item(I, S), list_level(S, L), not listed_level(I, L).
bad_edge(E) :- edge(E, _, I, _, _, _, _), not item(I, _).
bad_edge(E) :- edge(E, _, _, _, J, _, _), not item(J, _).
bad_heading_item(H, I) :- heading_item(H, I, _), item(I, S), S != sch8, S != sch9.
% a subject no list names (the class C-law-06 instantiates)
subject(probe_unlisted).
