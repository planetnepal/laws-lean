% Priority rules in force (the exceptions that settle a conflict between two holders of a concurrent
% item). Kept apart from c.lp so that a fixture can take one out and the checker must report the
% conflicts it leaves (tests/fixtures/clingo-no-art57-7/priority.lp).
% art57.6: provincial and local law under 57(3)/57(5) yields to federal law (sch7, sch9).
rule_in_force(art57_6).
% art57.7: local law under 57(5) yields to provincial law (sch9).
rule_in_force(art57_7).
