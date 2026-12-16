% Default readings: the signed alternative where a dispute is signed; for a pending dispute the
% recommended alternative.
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
