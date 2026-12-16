% =====================================================================================
% Slice F2: Income Tax Act 2058, Schedule 1 §1, FY 2082/83 (fy2082-83:sch1.1.1, sch1.1.2, sch1.1.11)
% and FY 2083/84 as amended by Finance Act 2083 (fy2083-84:sch1.1.1, sch1.1.2 deleted, sch1.1.11).
% Encodes interpretation.md section 5 and disputes F2-*.
%
% Block model. Every band edge in this schedule is a whole number of lakhs, so income
% y = Q*K + R with K = Rs 1 lakh = 10^7 paisa, 0 <= R < K. Within the open block (QK, QK+K) one
% clause applies and tax is linear: tax = g(Q) + r(Q)*R. At the edge point y = QK tax is f(Q).
%   f, g : rupees (exact: every value at a lakh edge is a whole number of rupees)
%   r    : slope in 10^-5 rupee per paisa... i.e. 10^-5 paisa of tax per paisa of income
% Units chosen so every number stays below 2^31 (clingo wraps silently above it).
% Points: pt(Q, at) is y = QK; pt(Q, open) is the open block to its right.
% =====================================================================================

% ---- The law: bands (edges in lakh, rates in 10^-5, stated fixed amounts in rupees) ------
% A schedule is s(Year, Kind): the fiscal year and the table (individual or couple).
year(fy2082_83). year(fy2083_84).
kind(individual). kind(couple).
#const top = 100000000.   % 'no upper limit', in lakh (above every income the drivers use)
% ===== FY 2082/83 =====
% fy2082-83:sch1.1.1 (individual) clauses (a)-(d)
%   (a) employment taxable income up to Rs 5 lakh: 1 percent        [lower 0 inclusive, upper 5 inclusive]
band(s(fy2082_83, individual), a, 0, 5, 1000).
%   (b) above 5 lakh up to 7 lakh: Rs 5,000 'as per clause (a)' + 10% of the excess over 5 lakh
band(s(fy2082_83, individual), b, 5, 7, 10000).   stated(s(fy2082_83, individual), b, 5000).
%   (c) above 7 lakh up to 10 lakh: Rs 25,000 'as per clause (b)' + 20% of the excess over 7 lakh
band(s(fy2082_83, individual), c, 7, 10, 20000).  stated(s(fy2082_83, individual), c, 25000).
%   (d) above 10 lakh up to 20 lakh: Rs 85,000 'as per clause (c)' + 30% of the excess over 10 lakh
%       (its 30% continues above 20 lakh, with clause (e) adding the surcharge on top)
band(s(fy2082_83, individual), d, 10, 20, 30000). stated(s(fy2082_83, individual), d, 85000).
% fy2082-83:sch1.1.2 (couple, election under s50) clauses (a)-(d)
band(s(fy2082_83, couple), a, 0, 6, 1000).
band(s(fy2082_83, couple), b, 6, 8, 10000).   stated(s(fy2082_83, couple), b, 6000).
band(s(fy2082_83, couple), c, 8, 11, 20000).  stated(s(fy2082_83, couple), c, 26000).
band(s(fy2082_83, couple), d, 11, 20, 30000). stated(s(fy2082_83, couple), d, 86000).
% clause (e), both schedules: above 20 lakh up to 50 lakh an additional 20 percent on the clause (d)
% rate; above 50 lakh, on the excess, an additional 30 percent on that rate (kind disputed: F2-surcharge).
surcharge(s(fy2082_83, K), e1, 20, 50, pct(20)) :- kind(K).
surcharge(s(fy2082_83, K), e2, 50, top, pct(30)) :- kind(K).
% the FY 2082/83 tiers carry dispute F2-surcharge-base (which income each tier reaches)
base_disputed(s(fy2082_83, K), e1) :- kind(K).
% ===== FY 2083/84 (Finance Act 2083) =====
% fy2083-84:sch1.1.1 'natural person or couple': one table for both.
%   (a) employment taxable income up to Rs 10 lakh: 1 percent
band(s(fy2083_84, individual), a, 0, 10, 1000).
%   (b) above 10 lakh up to 15 lakh: Rs 10,000 'as per clause (a)' + 10% of the excess over 10 lakh
band(s(fy2083_84, individual), b, 10, 15, 10000).  stated(s(fy2083_84, individual), b, 10000).
%   (c) above 15 lakh up to 25 lakh: Rs 60,000 'as per clause (b)' + 20% of the excess over 15 lakh
band(s(fy2083_84, individual), c, 15, 25, 20000).  stated(s(fy2083_84, individual), c, 60000).
%   (d) above 25 lakh, no upper limit: Rs 2,60,000 'as per clause (c)' + 27% of the excess over 25 lakh
band(s(fy2083_84, individual), d, 25, top, 27000). stated(s(fy2083_84, individual), d, 260000).
%   (e) above 40 lakh, on the excess: additional tax at the clause (d) rate plus two percentage points
surcharge(s(fy2083_84, individual), e, 40, top, points(2)).
% fy2083-84:sch1.1.2 deleted by Finance Act 2083: a couple is taxed under the same table.
band(s(fy2083_84, couple), J, L, H, R) :- band(s(fy2083_84, individual), J, L, H, R).
stated(s(fy2083_84, couple), J, F) :- stated(s(fy2083_84, individual), J, F).
surcharge(s(fy2083_84, couple), T, L, H, P) :- surcharge(s(fy2083_84, individual), T, L, H, P).
% =====
schedule(s(Y, K)) :- year(Y), kind(K).
prev(b, a). prev(c, b). prev(d, c).
upper_band(S, J) :- band(S, J, _, _, _), J != a.

% Dispute F2-surcharge (FY 2082/83, signed pct-of-rate): additional P percent OF the (d) rate
% (36%, 39%); alternative percentage-points: P percentage points on top (50%, 60%).
srate(S, T, D * P / 100) :- surcharge(S, T, _, _, pct(P)), band(S, d, _, _, D), reading(f2_surcharge, pct_of_rate).
srate(S, T, P * 1000)    :- surcharge(S, T, _, _, pct(P)), reading(f2_surcharge, percentage_points).
% FY 2083/84 says 'percentage points' expressly: no dispute.
srate(S, T, P * 1000)    :- surcharge(S, T, _, _, points(P)).

% ---- Points to evaluate -------------------------------------------------------------
% block(Q) facts come from the driver (cases, random incomes, property ranges).
pt(Q, at) :- block(Q).
pt(Q, open) :- block(Q).
lo_a(S, H) :- band(S, a, _, H, _).

% ---- Which clause applies (edges: 'more than' lower, 'up to' upper) -------------------
% clause (a) at y = QK when Q <= upper; on the open block when Q < upper.
in_band(S, a, Q, at)   :- schedule(S), pt(Q, at), band(S, a, _, H, _), Q <= H.
in_band(S, a, Q, open) :- schedule(S), pt(Q, open), band(S, a, _, H, _), Q < H.
% clauses (b)-(c): lower < y <= upper.
in_band(S, J, Q, at)   :- band(S, J, L, H, _), J != a, J != d, pt(Q, at), L < Q, Q <= H.
in_band(S, J, Q, open) :- band(S, J, L, H, _), J != a, J != d, pt(Q, open), L <= Q, Q < H.
% clause (d): its 30% continues above 20 lakh, with clause (e) adding the surcharge on top.
in_band(S, d, Q, at)   :- band(S, d, L, _, _), pt(Q, at), L < Q.
in_band(S, d, Q, open) :- band(S, d, L, _, _), pt(Q, open), L <= Q.

% ---- Taxpayer statuses (inputs from the driver) ---------------------------------------
% status(St, Schedule). other_blocks(St, N): the bottom N lakh of income is other (non-employment)
% income, the rest employment income (the case convention for mixed incomes).
% exempt_opt(St, yes|no): the proviso to clause (a) applies (yes), does not (no); a couple with one
% qualifying spouse has both options (the apportionment is a gap in the text: F2-1pct).
% female(St), resident(St): attributes for §1(11).

% ---- Clause (a) and its proviso ----------------------------------------------------------
% Dispute F2-first-band-scope (pending; both years), 'रोजगारीको करयोग्य आय':
%   all-income: the 1% falls on the first slice of all taxable income;
%   employment-only: only on employment income within the first slice;
%   literal-cliff: (a) applies only to an all-employment income at or below the edge.
% liable(St, X, Q, T, Units): lakh-units of the first slice bearing 1% at the point.
upto_a(St, Q, M) :- status(St, S), pt(Q, _), lo_a(S, H), M = #min{ Q; H }.
% the proviso (fy2082-83:sch1.1.1.a.proviso1, fy2083-84:sch1.1.1.a.proviso1, F2-1pct = rate-only): no tax under clause (a) for the
% exempt person or income; band edges unchanged. Without the proviso an exempt option is liable.
in_force(proviso_a).
exempt_eff(St, yes) :- exempt_opt(St, yes), in_force(proviso_a).
liab(St, E) :- exempt_opt(St, E), not exempt_eff(St, E).
liable(St, E, Q, at, 0) :- upto_a(St, Q, _), exempt_eff(St, E).
liable(St, E, Q, at, M) :- upto_a(St, Q, M), liab(St, E), reading(f2_first_band_scope, all_income).
liable(St, E, Q, at, U) :- upto_a(St, Q, M), liab(St, E), other_blocks(St, N),
                           reading(f2_first_band_scope, employment_only), U = #max{ 0; M - N }.
liable(St, E, Q, at, M) :- upto_a(St, Q, M), liab(St, E), other_blocks(St, 0), reading(f2_first_band_scope, literal_cliff).
liable(St, E, Q, at, 0) :- upto_a(St, Q, _), liab(St, E), other_blocks(St, N), N > 0, reading(f2_first_band_scope, literal_cliff).
liable(St, yes, Q, at, M) :- upto_a(St, Q, M), exempt_opt(St, yes), not in_force(proviso_a), reading(f2_first_band_scope, all_income).
in_force(proviso_a).
% slope of clause (a) on an open block: 1% if the next paisa is liable.
a_slope(St, E, Q, R) :- status(St, S), exempt_opt(St, E), pt(Q, open), band(S, a, _, H, R), Q < H,
                        liable(St, E, Q+1, at, U1), liable(St, E, Q, at, U0), U1 > U0.
a_slope(St, E, Q, 0) :- status(St, S), exempt_opt(St, E), pt(Q, open), band(S, a, _, H, _), Q < H,
                        liable(St, E, Q+1, at, U), liable(St, E, Q, at, U).
pt(Q+1, at) :- pt(Q, open), status(_, S), band(S, a, _, H, _), Q < H.
% what clause (a) produced on the whole first slice (needed for 'as per clause (a)')
a_amount(St, E, A) :- status(St, S), exempt_opt(St, E), band(S, a, _, H, R), liable(St, E, H, at, U), A = R * U.
pt(H, at) :- band(_, a, _, H, _).

% ---- Carried amounts in clauses (b)-(d) -------------------------------------------------
% Two textual sources: the stated figure, and 'as per clause (a)' (what (a) actually produced).
% carried(St, E, J, Source, Rs). The stated (b) figure is the clause-(a) component of every
% higher stated figure ('as per clause (b)', '(c)' chain back to (a)).
carried(St, E, J, stated, F) :- status(St, S), exempt_opt(St, E), stated(S, J, F).
carried(St, E, J, computed, F - SA + A) :- status(St, S), exempt_opt(St, E), stated(S, J, F), stated(S, b, SA), a_amount(St, E, A).
% Which source governs:
%  - exempt under the proviso (F2-1pct rate-only, signed): the carried amounts drop the (a) part.
use_carry(St, E, computed) :- exempt_eff(St, E), reading(f2_1pct, rate_only).
use_carry(St, E, stated)   :- exempt_eff(St, E), reading(f2_1pct, only_within_band_a).
%  - all-income: the fixed amounts are stated unconditionally.
use_carry(St, E, stated) :- liab(St, E), reading(f2_first_band_scope, all_income).
%  - literal-cliff: above the edge the stated fixed amount applies.
use_carry(St, E, stated) :- liab(St, E), reading(f2_first_band_scope, literal_cliff).
%  - employment-only: (b)-(d) say both a figure and 'as per clause (a)'; where they differ the text
%    gives no single answer, so both are kept and the answer is the range.
use_carry(St, E, stated)   :- liab(St, E), reading(f2_first_band_scope, employment_only).
use_carry(St, E, computed) :- liab(St, E), reading(f2_first_band_scope, employment_only).

% A variant is one way the text can be read for this status: v(ExemptOption, CarrySource).
variant(St, v(E, Cs)) :- use_carry(St, E, Cs).

% ---- Value and slope of the band formula at each point -----------------------------------
% clause (a)
bval(St, v(E, Cs), Q, at, R * U) :- variant(St, v(E, Cs)), status(St, S), band(S, a, _, _, R), in_band(S, a, Q, at), liable(St, E, Q, at, U).
bval(St, v(E, Cs), Q, open, R * U) :- variant(St, v(E, Cs)), status(St, S), band(S, a, _, _, R), in_band(S, a, Q, open), liable(St, E, Q, at, U).
bslope(St, v(E, Cs), Q, X) :- variant(St, v(E, Cs)), status(St, S), in_band(S, a, Q, open), a_slope(St, E, Q, X).
% clauses (b)-(d): carried + rate * (y - lower)
bval(St, v(E, Cs), Q, T, C + R * (Q - L)) :- variant(St, v(E, Cs)), status(St, S), band(S, J, L, _, R), J != a,
                                             in_band(S, J, Q, T), carried(St, E, J, Cs, C).
bslope(St, v(E, Cs), Q, R) :- variant(St, v(E, Cs)), status(St, S), band(S, J, _, _, R), J != a, in_band(S, J, Q, open).

% ---- Clause (e): the additional tax ------------------------------------------------------
% surcharge(S, Tier, Lo, Hi, Kind): tier T adds srate on income above Lo up to Hi (lakh).
% Dispute F2-surcharge-base (FY 2082/83 only, signed slice-wise): tier e1 on the slice (20, 50] lakh,
% tier e2 on the excess over 50 lakh, cumulatively. Alternatives: whole-d-band (once above 20 lakh,
% tier e1 also reaches the (d) slice from its lower edge); tiers-exclusive (e1 stops applying above
% 50 lakh). FY 2083/84 states its base expressly ('on the excess over 40 lakh').
sbase_lo(S, T, Lo) :- surcharge(S, T, Lo, _, _), not base_disputed(S, T).
sbase_lo(S, T, Lo) :- surcharge(S, T, Lo, _, _), base_disputed(S, T), reading(f2_surcharge_base, slice_wise).
sbase_lo(S, T, Lo) :- surcharge(S, T, Lo, _, _), base_disputed(S, T), reading(f2_surcharge_base, tiers_exclusive).
sbase_lo(S, T, L)  :- surcharge(S, T, _, _, _), base_disputed(S, T), band(S, d, L, _, _), reading(f2_surcharge_base, whole_d_band).
excl(S, T) :- base_disputed(S, T), reading(f2_surcharge_base, tiers_exclusive).
% tier amount at a point (Rs): zero up to Lo; above it, srate on (min(y, Hi) - base lower edge);
% under tiers-exclusive a disputed tier stops applying above its Hi.
tval(S, T, Q, at, R * (M - L))   :- surcharge(S, T, Lo, Hi, _), pt(Q, at), Q > Lo, srate(S, T, R), sbase_lo(S, T, L),
                                    M = #min{ Q; Hi }, not excl_off(S, T, Q, at).
tval(S, T, Q, open, R * (M - L)) :- surcharge(S, T, Lo, Hi, _), pt(Q, open), Q >= Lo, srate(S, T, R), sbase_lo(S, T, L),
                                    M = #min{ Q; Hi }, not excl_off(S, T, Q, open).
excl_off(S, T, Q, at)   :- excl(S, T), surcharge(S, T, _, Hi, _), pt(Q, at), Q > Hi.
excl_off(S, T, Q, open) :- excl(S, T), surcharge(S, T, _, Hi, _), pt(Q, open), Q >= Hi.
% slope on the open block: srate while Lo <= y < Hi (the tier's slice; every reading).
tslope(S, T, Q, R) :- surcharge(S, T, Lo, Hi, _), pt(Q, open), Lo <= Q, Q < Hi, srate(S, T, R).
sval(St, Q, T, V) :- status(St, S), pt(Q, T), V = #sum{ X, Tr : tval(S, Tr, Q, T, X) }.
sslope(St, Q, V)  :- status(St, S), pt(Q, open), V = #sum{ X, Tr : tslope(S, Tr, Q, X) }.

% ---- Tax before the rebate ---------------------------------------------------------------
pre(St, X, Q, T, B + V) :- bval(St, X, Q, T, B), sval(St, Q, T, V).
pre_slope(St, X, Q, B + V) :- bslope(St, X, Q, B), sslope(St, Q, V).

% ---- §1(11): women's rebate (fy2082-83:sch1.1.11, fy2083-84:sch1.1.11, unchanged) ----------
% A resident natural person who is a woman with remuneration income only gets 10% off the tax she
% is liable to pay. Not for an electing couple (F2-womens-rebate = whole-tax, individual-only).
rebate_eligible(St) :- status(St, s(_, individual)), female(St), resident(St), other_blocks(St, 0).
% whole-tax: tax * 9/10 (values at lakh edges are multiples of Rs 10, slopes multiples of 10)
tax(St, X, Q, T, V) :- pre(St, X, Q, T, V), not rebate_eligible(St).
slope(St, X, Q, R) :- pre_slope(St, X, Q, R), not rebate_eligible(St).
tax(St, X, Q, T, V / 10 * 9) :- pre(St, X, Q, T, V), rebate_eligible(St), reading(f2_womens_rebate, whole_tax).
slope(St, X, Q, R / 10 * 9) :- pre_slope(St, X, Q, R), rebate_eligible(St), reading(f2_womens_rebate, whole_tax).
% exclude-1pct: the 1% first-band part is not reduced
a_part(St, v(E, Cs), Q, T, A) :- variant(St, v(E, Cs)), pt(Q, T), Q >= H, status(St, S), lo_a(S, H), a_amount(St, E, A), not in_band(S, a, Q, T).
a_part(St, v(E, Cs), Q, T, V) :- bval(St, v(E, Cs), Q, T, V), status(St, S), in_band(S, a, Q, T).
tax(St, X, Q, T, A + (V - A) / 10 * 9) :- pre(St, X, Q, T, V), a_part(St, X, Q, T, A), rebate_eligible(St), reading(f2_womens_rebate, exclude_1pct).
slope(St, X, Q, R / 10 * 9) :- pre_slope(St, X, Q, R), rebate_eligible(St), reading(f2_womens_rebate, exclude_1pct), Q >= H, status(St, S), lo_a(S, H).
slope(St, X, Q, A + (R - A) / 10 * 9) :- pre_slope(St, X, Q, R), bslope(St, X, Q, A), rebate_eligible(St), reading(f2_womens_rebate, exclude_1pct), Q < H, status(St, S), lo_a(S, H).
divisible_ok(St) :- rebate_eligible(St), #count{ V : pre(St, _, _, _, V), V \ 10 != 0 } = 0.
rebate_not_exact(St) :- rebate_eligible(St), not divisible_ok(St).

% ---- Tax at a given income: numerator over 10^5 paisa as base-10^4 limbs -----------------
% income(Id, St, Q, R1, R0): y = Q*10^7 + R1*10^4 + R0. N = g*10^7 + r*R (R = R1*10^4 + R0).
ival(Id, X, G, 0) :- income(Id, St, Q, 0, 0), tax(St, X, Q, at, G).
ival(Id, X, G, Sl) :- income(Id, St, Q, R1, R0), R1 + R0 > 0, tax(St, X, Q, open, G), slope(St, X, Q, Sl).
irr(Id, R1, R0) :- income(Id, _, _, R1, R0).
c0(Id, X, Sl * R0) :- ival(Id, X, _, Sl), irr(Id, _, R0).
c1(Id, X, Sl * R1 + (G \ 10) * 1000 + C / 10000) :- ival(Id, X, G, Sl), irr(Id, R1, _), c0(Id, X, C).
c2(Id, X, G / 10 + C / 10000) :- ival(Id, X, G, _), c1(Id, X, C).
num(Id, X, 0, C \ 10000) :- c0(Id, X, C).
num(Id, X, 1, C \ 10000) :- c1(Id, X, C).
num(Id, X, 2, C \ 10000) :- c2(Id, X, C).
num(Id, X, 3, (C / 10000) \ 10000) :- c2(Id, X, C).
num(Id, X, 4, C / 100000000) :- c2(Id, X, C).
negative_tax(Id, X) :- ival(Id, X, G, _), G < 0.
% two clauses giving different values at one point = the schedule is not a function there
ambiguous(St, Q, T) :- tax(St, X, Q, T, V1), tax(St, X, Q, T, V2), V1 < V2.
