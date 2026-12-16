% Property F2g (observation): the year-over-year difference FY 2083/84 - FY 2082/83, as a function of
% income and status, on the block model of enc/f2.lp. Every income y in [0, (qmax+1)*K) is covered.
% yoy(New, Old): the same taxpayer (status, income mix, exemption) under the two years' schedules.
% Variants are paired by name: v(E, Cs) is the same exemption option and carry source in both years.
#const qmax = 10000.
block(0..qmax).
pt(qmax+1, at).

% At a lakh edge y = QK: difference in rupees.
dat(N, X, Q, V2 - V1) :- yoy(N, O), tax(N, X, Q, at, V2), tax(O, X, Q, at, V1).
% On the open block (QK, QK+K), with R = y - QK paisa, the difference is linear in R:
%   d(R) = Lo + (Hi - Lo) * R / K rupees, Lo = g2 - g1 (limit R -> 0+), Hi = Lo + r2 - r1 (limit R -> K-).
dopen(N, X, Q, G2 - G1, G2 - G1 + S2 - S1) :- yoy(N, O), tax(N, X, Q, open, G2), tax(O, X, Q, open, G1),
                                              slope(N, X, Q, S2), slope(O, X, Q, S1).
% Classification. pos/neg/zero on the whole open block, or a sign change inside it.
f2g_premise(N) :- dat(N, _, 0, _).
f2g_pos(N, X, Q, at, V) :- dat(N, X, Q, V), V > 0.
f2g_pos(N, X, Q, open, Lo) :- dopen(N, X, Q, Lo, Hi), Lo > 0.
f2g_pos(N, X, Q, open, Hi) :- dopen(N, X, Q, Lo, Hi), Hi > 0.
f2g_cross(N, X, Q, Lo, Hi) :- dopen(N, X, Q, Lo, Hi), Lo > 0, Hi < 0.   % (no product: 32-bit)
f2g_cross(N, X, Q, Lo, Hi) :- dopen(N, X, Q, Lo, Hi), Lo < 0, Hi > 0.
% Tail: above the last edge of either year (the largest finite band or tier edge) neither schedule
% changes clause, so the difference is linear there with a constant slope. Checked on the bound;
% beyond the bound it follows from the rules (no comparison with a number above the last edge).
edge(L) :- band(_, _, L, _, _).
edge(H) :- band(_, _, _, H, _), H != top.
edge(L) :- surcharge(_, _, L, _, _).
edge(H) :- surcharge(_, _, _, H, _), H != top.
last_edge(E) :- E = #max{ L : edge(L) }.
tail_slope(N, X, S) :- dopen(N, X, Q, Lo, Hi), last_edge(Q), S = Hi - Lo.
f2g_tail_fail(N, X, Q) :- dopen(N, X, Q, Lo, Hi), last_edge(E), Q > E, tail_slope(N, X, S), Hi - Lo != S.
f2g_tail(N, X, Lo, S) :- dopen(N, X, Q, Lo, Hi), last_edge(Q), tail_slope(N, X, S).
