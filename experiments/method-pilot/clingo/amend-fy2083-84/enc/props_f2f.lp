% F2f: the women's rebate applies only to resident women whose income is solely remuneration.
% The solver searches the whole attribute space of one taxpayer for a counterexample.
status(t, S) :- sched(S).
1 { sched(s(Y, K)) : year(Y), kind(K) } 1.
{ female(t) }. { resident(t) }.
1 { other_blocks(t, 0); other_blocks(t, 1) } 1.
exempt_opt(t, no).
% premise run: show that an eligible taxpayer exists; property run: look for an ineligible one with the rebate.
bad :- rebate_eligible(t), not female(t).
bad :- rebate_eligible(t), not resident(t).
bad :- rebate_eligible(t), other_blocks(t, N), N > 0.
bad :- rebate_eligible(t), status(t, s(_, couple)).
