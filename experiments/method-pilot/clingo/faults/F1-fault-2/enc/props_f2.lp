% Properties F2a-F2f (protocol section 5) on the block model of enc/f2.lp.
% Every income y in [0, (qmax+1)*K) is covered: y = QK (point 'at') or y in (QK, QK+K) (point 'open').
% f(Q) = tax(.., Q, at, _), g(Q) = tax(.., Q, open, _), r(Q) = slope(.., Q, _); Rs, Rs, 10^-5 per paisa.
#const qmax = 10000.
block(0..qmax).
pt(qmax+1, at).

% F2a: tax(0) = 0 and tax >= 0 everywhere (g >= 0 and r >= 0 give tax >= 0 on the whole block).
f2a_premise(St) :- tax(St, _, 0, at, _).
f2a_fail(St, X, zero_income, V) :- tax(St, X, 0, at, V), V != 0.
f2a_fail(St, X, negative(Q, T), V) :- tax(St, X, Q, T, V), V < 0.
f2a_fail(St, X, negative_slope(Q), R) :- slope(St, X, Q, R), R < 0.

% F2b: each stated fixed amount equals the lower bands at their rates (law only, per schedule).
lower_sum(S, b, R * H) :- band(S, a, _, H, R), stated(S, b, _).
lower_sum(S, J, F + R * (H - L)) :- stated(S, J, _), prev(J, P), stated(S, P, F), band(S, P, L, H, R), P != a.
f2b_premise(S, J) :- stated(S, J, _).
f2b_fail(S, J, F, C) :- stated(S, J, F), lower_sum(S, J, C), F != C.

% F2c (non-decreasing) and F2d (no cliff), from the exact one-paisa steps:
%  step into a block:  tax(QK+1) - tax(QK)       = 100*(g(Q) - f(Q)) + r(Q)/10^5 paisa
%  step out of a block: tax(QK+K) - tax(QK+K-1)  = 100*D + r(Q)/10^5, D = f(Q+1) - g(Q) - r(Q)
%  within a block: r(Q)/10^5 per paisa.
% Since 0 <= r < 10^5, the sign of each step is the sign of the rupee difference when it is non-zero.
jump_in(St, X, Q, G - F) :- tax(St, X, Q, at, F), tax(St, X, Q, open, G).
jump_out(St, X, Q, F1 - G - R) :- tax(St, X, Q, open, G), slope(St, X, Q, R), tax(St, X, Q+1, at, F1).
f2c_premise(St) :- jump_in(St, _, _, _).
f2c_fail(St, X, Q, into_block, D) :- jump_in(St, X, Q, D), D < 0.
f2c_fail(St, X, Q, out_of_block, D) :- jump_out(St, X, Q, D), D < 0.
f2c_fail(St, X, Q, within_block, R) :- slope(St, X, Q, R), R < 0.
top_rate(St, M) :- status(St, _), M = #max{ R : slope(St, _, _, R) }.
f2d_fail(St, X, Q, into_block, D) :- jump_in(St, X, Q, D), D > 0.
f2d_fail(St, X, Q, out_of_block, D) :- jump_out(St, X, Q, D), D > 0.

% F2e: for an exempt taxpayer the proviso lowers tax by exactly the 1% band amount, 1% x min(y, edge).
% Pairs: pair(Exempt, Liable) of statuses identical but for the exemption (all employment income).
expect_saving(Q, T, S, R * M) :- pt(Q, T), schedule(S), band(S, a, _, H, R), M = #min{ Q; H }.
f2e_premise(E, L) :- pair(E, L), tax(E, _, 0, at, _), tax(L, _, 0, at, _).
f2e_fail(E, L, Q, T, VL - VE, W) :- pair(E, L), status(E, S), tax(E, _, Q, T, VE), tax(L, _, Q, T, VL), expect_saving(Q, T, S, W), VL - VE != W.
slope_saving(S, Q, A) :- schedule(S), block(Q), band(S, a, _, H, A), Q < H.
slope_saving(S, Q, 0) :- schedule(S), block(Q), band(S, a, _, H, _), Q >= H.
f2e_fail(E, L, Q, slope, RL - RE, W) :- pair(E, L), status(E, S), slope(E, _, Q, RE), slope(L, _, Q, RL),
                                        slope_saving(S, Q, W), RL - RE != W.
