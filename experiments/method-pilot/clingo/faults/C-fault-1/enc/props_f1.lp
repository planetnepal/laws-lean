% Properties F1a-F1c (protocol section 5) over a bounded family of pools.
% fam(C, F, P): case C belongs to family F (provision + affected units) and has pool P (< 10^8).
% exact(C, R, Num, Den): R's exact share of the pool is P*Num/Den (from the law, one stage).
% plain-integer views are used only for pools below 10^8 (fam/3 carries the pool as 'big' otherwise)
small(C, P) :- fam(C, _, P), P < 100000000.
val(C, R, V0 + V1 * base) :- small(C, _), share(C, R, 0, V0), share(C, R, 1, V1).
big(C, R) :- share(C, R, I, V), I > 1, V != 0.
% F1a: shares sum exactly to the pool.
f1a_premise(C) :- fam(C, _, _), val(C, _, _).
f1a_fail(C, S, P) :- small(C, P), S = #sum{ V, R : val(C, R, V) }, S != P, f1a_premise(C).
% non-negativity (F1b first half)
f1b_negative(C, R, V) :- val(C, R, V), V < 0.
% F1b: monotone in the pool: one more paisa never lowers anyone's share.
f1b_fail(R, C1, V1, C2, V2) :- next(C1, C2), val(C1, R, V1), val(C2, R, V2), V2 < V1.
% F1c: each share is within (strictly) one paisa of its exact value: |V*Den - P*Num| < Den.
f1c_fail(C, R, V, Num, Den) :- small(C, P), val(C, R, V), exact(C, R, Num, Den), |V * Den - P * Num| >= Den.
% the stated ratios sum to one (70+15+15, 60+40, 50+25+25)
f1c_ratio_sum(Pv, S) :- pct(Pv, _, _), S = #sum{ X, R : pct(Pv, R, X) }.
f1c_ratio_fail(Pv, S) :- f1c_ratio_sum(Pv, S), S != 100.
exact(C, R, X, 100) :- case_provision(C, Pv), pct(Pv, R, X), fam(C, _, _), leaf(sh(C, R)).
exact(C, U, X * W, 100 * S) :- case_provision(C, Pv), pct(Pv, T, X), fam(C, _, _), tier_unit(C, T, U, W), tier_total(C, T, S).
% F1a on any pool size: add the shares limb by limb (with carries) and compare with the pool's limbs.
lsum(C, I, S) :- fam(C, _, _), idx(I), S = #sum{ V, R : share(C, R, I, V) }.
lnorm(C, 0, S \ base) :- lsum(C, 0, S).
lcar(C, 0, S / base)  :- lsum(C, 0, S).
lnorm(C, I, (S + Cy) \ base) :- lsum(C, I, S), lcar(C, I-1, Cy), I > 0.
lcar(C, I, (S + Cy) / base)  :- lsum(C, I, S), lcar(C, I-1, Cy), I > 0.
f1a_fail_limbs(C) :- lnorm(C, I, V), pool(C, I, P), V != P.
f1a_fail_limbs(C) :- lcar(C, nl-1, Cy), Cy != 0.
