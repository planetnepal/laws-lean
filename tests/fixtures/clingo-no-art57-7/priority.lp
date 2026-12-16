% Fixture: app/rulesolve/asp/priority.lp with the art57.7 exception taken out. Local law under 57(5)
% then no longer yields to provincial law on Schedule 9 items, so every Schedule 9 item has a pair of
% holders (province, local) with no priority rule between them. The clingo checker must report each
% of those conflicts with the province's and the local level's listing rules
% (tests/test_clingo_checker.py).
% art57.6: provincial and local law under 57(3)/57(5) yields to federal law (sch7, sch9).
rule_in_force(art57_6).
