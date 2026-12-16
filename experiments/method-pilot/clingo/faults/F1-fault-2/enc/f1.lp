% =====================================================================================
% Slice F1: intergovernmental revenue sharing, IGFA 2074 s5.2, s6, s6A, s7 and Schedule 4.
% Encodes interpretation.md section 4 and disputes F1-*.
% clingo integers are 32-bit and overflow silently, so every amount is a list of base-10^4
% limbs: limb(Node, Index, Value), Index 0 = least significant, indices 0..nl-1.
% Inputs per run: pool limbs on node root(Case), and the provision/affected units of the case.
% =====================================================================================
#const base = 10000.
#const nl = 5.                 % 5 limbs: amounts below 10^20 paisa
idx(0..nl-1).

% ---- The law: shares in percent ----------------------------------------------------
% s5.2: of the house/land registration fee, entertainment tax and advertisement tax collected by a
% municipality, 60% to its local consolidated fund and 40% to the provincial consolidated fund.
pct(s5_2, province, 40). pct(s5_2, local, 60).          holder(s5_2, local).
% s6.2: federal divisible fund (VAT + domestic excise): 70% GoN, 15% provinces, 15% local levels.
pct(s6_2, federation, 70). pct(s6_2, province, 15). pct(s6_2, local, 15). holder(s6_2, federation).
% s6a.2: provincial divisible fund (vehicle tax levied and collected by the province): 60% province, 40% local.
pct(s6a_2, province, 60). pct(s6a_2, local, 40).        holder(s6a_2, province).
% F1-fault-2: section 6A deleted
% s7.2 with sch4.1-sch4.5: royalties, 50% GoN, 25% concerned province(s), 25% concerned local level(s).
pct(s7_2, federation, 50). pct(s7_2, province, 25). pct(s7_2, local, 25). holder(s7_2, federation).
% s5.1.a.proviso1: vehicle tax that a municipality fixes and collects on tanga/rickshaw classes.
% F1-vehicle-proviso = local-keeps-all: s6A(1) pools only provincially collected vehicle tax, so the
% municipality keeps it all (s26 default). Alternative shared-via-s6a: the s6a.2 split applies.
pct(s5_1_a_proviso1, province, 0). pct(s5_1_a_proviso1, local, 100) :- reading(f1_vehicle_proviso, local_keeps_all).
holder(s5_1_a_proviso1, local).
pct(s5_1_a_proviso1, P, X) :- pct(s6a_2, P, X), reading(f1_vehicle_proviso, shared_via_s6a), in_force(s6a).
pct_den(100).
rank(federation, 1). rank(province, 2). rank(local, 3).   % tie-break for largest-remainder

% A provision applies only if it is in force (fault F1-fault-2 deletes s6A).
provision_ok(P) :- pct(P, _, _), P != s6a_2.
provision_ok(s6a_2) :- in_force(s6a).

% ---- Split tree ------------------------------------------------------------------------
% split(Node, Child, Num, Den, Rank): Child receives Num/Den of Node's amount.
split(root(C), sh(C, R), X, D, K) :- case_provision(C, P), provision_ok(P), pct(P, R, X), pct_den(D), rank(R, K).
% s7 / sch4.explanation1 (F1-affected = proportional-by-commission-measure): each 25% column is
% split among the affected units in proportion to the Commission's measure (external weights).
tier_unit(C, province, U, W) :- affected(C, province, U, W).
tier_unit(C, local, U, W)    :- affected(C, local, U, W).
% F1-dcc: co-recipient puts the District Coordination Committee into the local column.
tier_unit(C, local, "DCC", W)  :- dcc_weight(C, W), reading(f1_dcc, co_recipient).
tier_total(C, T, S) :- tier_split(C, T), S = #sum{ W, U : tier_unit(C, T, U, W) }.
tier_split(C, T) :- case_provision(C, s7_2), affected_given(C), split(root(C), sh(C, T), _, _, _), T != federation.
split(sh(C, T), un(C, T, U), W, S, K) :- tier_split(C, T), tier_total(C, T, S), S > 0, tier_unit(C, T, U, W), unit_rank(C, U, K).
unit_rank(C, "DCC", 1000) :- case_provision(C, _).
% The Act gives no rule for a column with no affected unit.
unsettled_no_unit(C, T) :- tier_split(C, T), not tier_unit(C, T, _, _).

node(root(C)) :- case_provision(C, _).
node(N) :- split(_, N, _, _, _).
parent_split(N) :- split(N, _, _, _, _).
leaf(N) :- node(N), not parent_split(N).

% ---- Exact arithmetic on limbs ------------------------------------------------------------
% The split tree has two levels (tiers, then units within a tier in s7). The arithmetic is written
% out once per level (stage 1, stage 2) so that the program is stratified: with one recursive
% definition over the tree, clingo grounds the aggregates inside a recursive component and leaves
% much of the work to the solver (measured: 2.97M atoms and 52.7 s solve for 1,021 pools).
amt0(root(C), I, V) :- pool(C, I, V).
% ---- Stage 1: the top split (federation / province / local) -------------------------------------------
sp1(P, Ch, X, D, K) :- split(P, Ch, X, D, K), P = root(_).
% product limbs (amount of the parent * Num), with carries
mraw1(Ch, I, V*X) :- sp1(P, Ch, X, _, _), amt0(P, I, V).
m1(Ch, 0, V \ base) :- mraw1(Ch, 0, V).
mc1(Ch, 0, V / base) :- mraw1(Ch, 0, V).
m1(Ch, I, (V + Cy) \ base) :- mraw1(Ch, I, V), mc1(Ch, I-1, Cy), I > 0.
mc1(Ch, I, (V + Cy) / base) :- mraw1(Ch, I, V), mc1(Ch, I-1, Cy), I > 0.
% long division by Den from the top limb down: q = floor of the exact share, dr = running remainder
dr1(Ch, nl, 0) :- sp1(_, Ch, _, _, _).
q1(Ch, I, (R*base + V) / D) :- m1(Ch, I, V), dr1(Ch, I+1, R), sp1(_, Ch, _, D, _).
dr1(Ch, I, (R*base + V) \ D) :- m1(Ch, I, V), dr1(Ch, I+1, R), sp1(_, Ch, _, D, _).
rem1(Ch, R) :- dr1(Ch, 0, R).
% leftover paisa: (sum of remainders) / Den, exact when the shares sum to one
leftover1(P, Sm / D) :- sp1(P, _, _, D, _), Sm = #sum{ R, Ch : rem1(Ch, R), sp1(P, Ch, _, _, _) }.
% F1-round = largest-remainder: one extra paisa each to the largest remainders, ties by rank
better1(P, A, B) :- sp1(P, A, _, _, _), sp1(P, B, _, _, _), rem1(A, RA), rem1(B, RB), RA > RB.
better1(P, A, B) :- sp1(P, A, _, _, KA), sp1(P, B, _, _, KB), rem1(A, R), rem1(B, R), KA < KB.
pos1(P, Ch, N) :- sp1(P, Ch, _, _, _), N = #count{ A : better1(P, A, Ch) }.
extra1(Ch, 1) :- reading(f1_round, largest_remainder), sp1(P, Ch, _, _, _), pos1(P, Ch, N), leftover1(P, K), N < K.
% F1-round = D-act-silent: any allocation that conserves the pool with each share within 1 paisa of
% its exact value is lawful; the answer sets enumerate the class.
{ extra1(Ch, 1) } :- reading(f1_round, d_act_silent), sp1(_, Ch, _, _, _), rem1(Ch, R), R > 0.
:- reading(f1_round, d_act_silent), sp1(P, _, _, _, _), leftover1(P, K), #count{ Ch : extra1(Ch, 1), sp1(P, Ch, _, _, _) } != K.
% amount of the child = floor + extra paisa (holder-keeps adds nothing here: see hextra)
xtra1(Ch, E) :- sp1(_, Ch, _, _, _), E = #sum{ X : extra1(Ch, X) }.
add1(Ch, 0, (V + E) \ base) :- q1(Ch, 0, V), xtra1(Ch, E).
ac1(Ch, 0, (V + E) / base)  :- q1(Ch, 0, V), xtra1(Ch, E).
add1(Ch, I, (V + Cy) \ base) :- q1(Ch, I, V), ac1(Ch, I-1, Cy), I > 0.
ac1(Ch, I, (V + Cy) / base)  :- q1(Ch, I, V), ac1(Ch, I-1, Cy), I > 0.
amt1(Ch, I, V) :- add1(Ch, I, V).

% ---- Stage 2: a tier among its units (s7, sch4.explanation1) -------------------------------------------
sp2(P, Ch, X, D, K) :- split(P, Ch, X, D, K), P = sh(_, _).
% product limbs (amount of the parent * Num), with carries
mraw2(Ch, I, V*X) :- sp2(P, Ch, X, _, _), amt1(P, I, V).
m2(Ch, 0, V \ base) :- mraw2(Ch, 0, V).
mc2(Ch, 0, V / base) :- mraw2(Ch, 0, V).
m2(Ch, I, (V + Cy) \ base) :- mraw2(Ch, I, V), mc2(Ch, I-1, Cy), I > 0.
mc2(Ch, I, (V + Cy) / base) :- mraw2(Ch, I, V), mc2(Ch, I-1, Cy), I > 0.
% long division by Den from the top limb down: q = floor of the exact share, dr = running remainder
dr2(Ch, nl, 0) :- sp2(_, Ch, _, _, _).
q2(Ch, I, (R*base + V) / D) :- m2(Ch, I, V), dr2(Ch, I+1, R), sp2(_, Ch, _, D, _).
dr2(Ch, I, (R*base + V) \ D) :- m2(Ch, I, V), dr2(Ch, I+1, R), sp2(_, Ch, _, D, _).
rem2(Ch, R) :- dr2(Ch, 0, R).
% leftover paisa: (sum of remainders) / Den, exact when the shares sum to one
leftover2(P, Sm / D) :- sp2(P, _, _, D, _), Sm = #sum{ R, Ch : rem2(Ch, R), sp2(P, Ch, _, _, _) }.
% F1-round = largest-remainder: one extra paisa each to the largest remainders, ties by rank
better2(P, A, B) :- sp2(P, A, _, _, _), sp2(P, B, _, _, _), rem2(A, RA), rem2(B, RB), RA > RB.
better2(P, A, B) :- sp2(P, A, _, _, KA), sp2(P, B, _, _, KB), rem2(A, R), rem2(B, R), KA < KB.
pos2(P, Ch, N) :- sp2(P, Ch, _, _, _), N = #count{ A : better2(P, A, Ch) }.
extra2(Ch, 1) :- reading(f1_round, largest_remainder), sp2(P, Ch, _, _, _), pos2(P, Ch, N), leftover2(P, K), N < K.
% F1-round = D-act-silent: any allocation that conserves the pool with each share within 1 paisa of
% its exact value is lawful; the answer sets enumerate the class.
{ extra2(Ch, 1) } :- reading(f1_round, d_act_silent), sp2(_, Ch, _, _, _), rem2(Ch, R), R > 0.
:- reading(f1_round, d_act_silent), sp2(P, _, _, _, _), leftover2(P, K), #count{ Ch : extra2(Ch, 1), sp2(P, Ch, _, _, _) } != K.
% amount of the child = floor + extra paisa (holder-keeps adds nothing here: see hextra)
xtra2(Ch, E) :- sp2(_, Ch, _, _, _), E = #sum{ X : extra2(Ch, X) }.
add2(Ch, 0, (V + E) \ base) :- q2(Ch, 0, V), xtra2(Ch, E).
ac2(Ch, 0, (V + E) / base)  :- q2(Ch, 0, V), xtra2(Ch, E).
add2(Ch, I, (V + Cy) \ base) :- q2(Ch, I, V), ac2(Ch, I-1, Cy), I > 0.
ac2(Ch, I, (V + Cy) / base)  :- q2(Ch, I, V), ac2(Ch, I-1, Cy), I > 0.
amt2(Ch, I, V) :- add2(Ch, I, V).

% ---- D-act-silent on nested columns: each final share within 1 paisa of its one-stage exact value ----
% Direct (one-stage) split of the pool to each unit: pct * w / (100 * W).
dsp(root(C), du(C, U), X * W, D * S, 0) :- reading(f1_round, d_act_silent), split(root(C), sh(C, T), X, D, _),
                                          split(sh(C, T), un(C, T, U), W, S, _).
dmraw(Ch, I, V*X) :- dsp(P, Ch, X, _, _), amt0(P, I, V).
dm(Ch, 0, V \ base) :- dmraw(Ch, 0, V).
dmc(Ch, 0, V / base) :- dmraw(Ch, 0, V).
dm(Ch, I, (V + Cy) \ base) :- dmraw(Ch, I, V), dmc(Ch, I-1, Cy), I > 0.
dmc(Ch, I, (V + Cy) / base) :- dmraw(Ch, I, V), dmc(Ch, I-1, Cy), I > 0.
ddr(Ch, nl, 0) :- dsp(_, Ch, _, _, _).
dq(Ch, I, (R*base + V) / D) :- dm(Ch, I, V), ddr(Ch, I+1, R), dsp(_, Ch, _, D, _).
ddr(Ch, I, (R*base + V) \ D) :- dm(Ch, I, V), ddr(Ch, I+1, R), dsp(_, Ch, _, D, _).
% the final unit share equals the exact floor, or the floor + 1 when the exact value is not whole
dq1(Ch, 0, (V + 1) \ base) :- dq(Ch, 0, V).
dqc(Ch, 0, (V + 1) / base)  :- dq(Ch, 0, V).
dq1(Ch, I, (V + Cy) \ base) :- dq(Ch, I, V), dqc(Ch, I-1, Cy), I > 0.
dqc(Ch, I, (V + Cy) / base)  :- dq(Ch, I, V), dqc(Ch, I-1, Cy), I > 0.
d_is_floor(C, U) :- dsp(_, du(C, U), _, _, _), #count{ I : dq(du(C, U), I, V), amt2(un(C, _, U), I, W), V != W } = 0.
d_is_ceil(C, U)  :- dsp(_, du(C, U), _, _, _), ddr(du(C, U), 0, R), R > 0,
                    #count{ I : dq1(du(C, U), I, V), amt2(un(C, _, U), I, W), V != W } = 0.
:- reading(f1_round, d_act_silent), dsp(_, du(C, U), _, _, _), not d_is_floor(C, U), not d_is_ceil(C, U).

% ---- Union of the stages -----------------------------------------------------------------
amt(N, I, V) :- amt0(N, I, V).
amt(N, I, V) :- amt1(N, I, V).
amt(N, I, V) :- amt2(N, I, V).
rem(Ch, R) :- rem1(Ch, R).
rem(Ch, R) :- rem2(Ch, R).
leftover(P, K) :- leftover1(P, K).
leftover(P, K) :- leftover2(P, K).
extra(Ch, X) :- extra1(Ch, X).
extra(Ch, X) :- extra2(Ch, X).
in_case(root(C), C) :- case_provision(C, _).
in_case(N, C) :- split(P, N, _, _, _), in_case(P, C).

% ---- F1-round = holder-keeps / truncate-to-federation -------------------------------------------
% holder-keeps: floor every share paid out; the holder of the money keeps every leftover paisa
% (GoN in s6 and s7, the province in s6a, the collecting municipality in s5.2), nested ones included.
extra_holder(C, K) :- reading(f1_round, holder_keeps), case_provision(C, _), K = #sum{ L, P : leftover(P, L), in_case(P, C) }.
hextra(sh(C, H), K) :- extra_holder(C, K), case_provision(C, Pv), holder(Pv, H), K > 0.
% truncate-to-federation: floor every share but the federation's, which takes the leftovers.
extra_fed(C, K) :- reading(f1_round, truncate_to_federation), case_provision(C, _), K = #sum{ L, P : leftover(P, L), in_case(P, C) }.
hextra(sh(C, federation), K) :- extra_fed(C, K), K > 0, split(root(C), sh(C, federation), _, _, _).
no_federation(C) :- reading(f1_round, truncate_to_federation), case_provision(C, _), not split(root(C), sh(C, federation), _, _, _).
% Any other value (fault F1-fault-3: floor-nobody) floors every share and gives the leftover to nobody.

% ---- Results ----------------------------------------------------------------------------
% The holder's (or federation's) leftover paisa are added after every split is done; the holder
% is always a leaf, so this sits outside the recursion over the split tree.
fin_in(N, I, V) :- amt(N, I, V), leaf(N).
hx(N, E) :- leaf(N), E = #sum{ K : hextra(N, K) }.
fin(N, 0, (V + E) \ base) :- fin_in(N, 0, V), hx(N, E).
fc(N, 0, (V + E) / base)  :- fin_in(N, 0, V), hx(N, E).
fin(N, I, (V + Cy) \ base) :- fin_in(N, I, V), fc(N, I-1, Cy), I > 0.
fc(N, I, (V + Cy) / base)  :- fin_in(N, I, V), fc(N, I-1, Cy), I > 0.
share(C, R, I, V) :- fin(sh(C, R), I, V).
share(C, U, I, V) :- fin(un(C, _, U), I, V).
