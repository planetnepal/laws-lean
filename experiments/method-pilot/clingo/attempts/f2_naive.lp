% Attempt 1 for F2 (kept for the record, not used): the textbook ASP encoding, income as one
% integer in paisa and tax*100 as one integer; FY 2082/83 individual schedule, all-income reading.
% Rates per 100 paisa of tax: 1, 10, 20, 30, 36, 39 (pct-of-rate, slice-wise).
seg(a, 0, 50000000, 1). seg(b, 50000000, 70000000, 10). seg(c, 70000000, 100000000, 20).
seg(d, 100000000, 200000000, 30). seg(e1, 200000000, 500000000, 36). seg(e2, 500000000, 2147483647, 39).
part(Y, J, R * (M - L)) :- inc(Y), seg(J, L, H, R), Y > L, M = #min{ Y; H }.
tax100(Y, T) :- inc(Y), T = #sum{ P, J : part(Y, J, P) }.
% F2c over every income in the domain: non-decreasing
f2c_fail(Y) :- inc(Y), inc(Y+1), tax100(Y, T1), tax100(Y+1, T2), T2 < T1.
