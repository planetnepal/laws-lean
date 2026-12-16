% Default readings: the signed alternative where a dispute is signed; for a pending dispute the
% recommended alternative (F1-round: largest-remainder, the hand-computed-case convention).
% The driver replaces any of these per case entry.
reading(c_excl, a).                       % signed
reading(c_residual, r1).                  % signed
reading(c_excl_excl, gap).                % signed
reading(c_excl_conc, concurrent_operates).% signed
reading(c2_dup, by_constitutional_matter).% pending
reading(c2_additional, valid_within_federal_competence). % signed (working)
reading(c2_s11_4, paramountcy).           % signed
reading(c2_sch8_qualifier, tracks_overlap). % signed (working)
reading(c2_s11_7, read_down).             % pending
reading(c3_breadth, narrow).              % pending
reading(f1_round, floor_nobody).  %* F1-fault-3 *%     % pending
reading(f1_affected, proportional_by_commission_measure).       % signed
reading(f1_dcc, not_recipient).           % pending
reading(f1_vehicle_proviso, local_keeps_all). % signed
reading(f1_fund_identity, distinct).      % signed
reading(f2_surcharge, pct_of_rate).       % signed
reading(f2_surcharge_base, slice_wise).   % signed
reading(f2_1pct, rate_only).              % signed
reading(f2_first_band_scope, all_income). % pending
reading(f2_womens_rebate, whole_tax).     % signed
