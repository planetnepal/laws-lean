#!/usr/bin/env python3
"""Build the pilot's draft expected cases from the reference interpretation (protocol section 6).

Run from anywhere:  python3 build_cases.py          write the case files and cases-review.md
                    python3 build_cases.py --check  exit 1 if the files on disk are out of date

This script is not one of the pilot's arms and uses none of their tools. It is plain arithmetic on
exact fractions. Each tax value is computed twice, from the printed bands and from a marginal-rate
formula, and the two must agree. Nothing here is an oracle until a person signs it off.

Amounts are in paisa. A fraction of a paisa is written "p/q".
"""
import hashlib
import itertools
import json
import re
import sys
import tomllib
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
CORPUS = PILOT.parents[1] / "data/corpus/np"
LAKH = 100_000 * 100                      # one lakh rupees, in paisa
OUT: dict[str, str] = {}


def num(x):
    x = Fr(x)
    return x.numerator if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def rs(x):
    """Rupees for people: Indian grouping, paisa only when there are any."""
    x = Fr(x)
    whole, rest = divmod(x, 100)
    s = str(int(whole))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head)
        s = f"{head},{tail}"
    if rest:
        p = f"{float(rest):.4f}".rstrip("0").rstrip(".")
        s += "." + (p.zfill(2) if "." not in p else ("0" + p if float(rest) < 10 else p).replace(".", ""))
    return "Rs " + s


# ------------------------------------------------------------------ F2: income tax

# Printed bands: (lower edge, upper edge, fixed amount on the income below, rate on the excess).
# "More than" at the lower edge, "up to" at the upper. None: no upper edge.
def bands(year, schedule, surcharge="pct-of-rate"):
    if year == "2083-84":                 # one table for individuals and couples
        return [(0, 10 * LAKH, 0, Fr(1, 100)), (10 * LAKH, 15 * LAKH, 10_000_00, Fr(10, 100)),
                (15 * LAKH, 25 * LAKH, 60_000_00, Fr(20, 100)), (25 * LAKH, 40 * LAKH, 260_000_00, Fr(27, 100)),
                (40 * LAKH, None, 665_000_00, Fr(29, 100))]
    r1, r2 = (Fr(36, 100), Fr(39, 100)) if surcharge == "pct-of-rate" else (Fr(50, 100), Fr(60, 100))
    if schedule == "individual":
        t = [(0, 5 * LAKH, 0, Fr(1, 100)), (5 * LAKH, 7 * LAKH, 5_000_00, Fr(10, 100)),
             (7 * LAKH, 10 * LAKH, 25_000_00, Fr(20, 100)), (10 * LAKH, 20 * LAKH, 85_000_00, Fr(30, 100))]
        at20 = 385_000_00
    else:
        t = [(0, 6 * LAKH, 0, Fr(1, 100)), (6 * LAKH, 8 * LAKH, 6_000_00, Fr(10, 100)),
             (8 * LAKH, 11 * LAKH, 26_000_00, Fr(20, 100)), (11 * LAKH, 20 * LAKH, 86_000_00, Fr(30, 100))]
        at20 = 356_000_00
    return t + [(20 * LAKH, 50 * LAKH, at20, r1), (50 * LAKH, None, at20 + r1 * 30 * LAKH, r2)]


def by_table(y, table):
    """Full tax, first band charged: find the band the income falls in and apply it as printed."""
    for lo, hi, fixed, rate in table:
        if hi is None or y <= hi:
            return fixed + rate * (y - lo)
    raise AssertionError


def by_margins(y, table):
    """The same tax as the sum of each band's slice at its own rate, ignoring the fixed amounts."""
    return sum((rate * max(0, (y if hi is None else min(y, hi)) - lo) for lo, hi, _f, rate in table), Fr(0))


def tax(y, employment, table, scope, exempt=False, rebate=False):
    """Return (low, high). They differ only where the text does not settle the amount."""
    edge = table[0][1]
    full = by_table(y, table)
    assert full == by_margins(y, table), (y, table)
    first = Fr(min(y, edge), 100)         # the 1% on the whole first slice
    rest = full - first
    if exempt:
        lo = hi = Fr(0)                   # the proviso removes the 1%, and the edges stay
    elif scope == "all-income":
        lo = hi = first
    elif scope == "employment-only":
        if y <= edge:
            lo = hi = Fr(employment, 100)
        else:                             # which income fills the first slice is not stated; nor is
            other = y - employment        # whether the fixed amount is due whatever its source
            lo = Fr(max(0, edge - other), 100)
            hi = first
    else:                                 # literal, with a cliff
        lo = hi = (first if employment == y else Fr(0)) if y <= edge else first
    k = Fr(9, 10) if rebate else Fr(1)
    return (rest + lo) * k, (rest + hi) * k


def outcome(lo, hi):
    if lo == hi:
        return {"tax": num(lo)}
    return {"unsettled": {"min": num(lo), "max": num(hi)}}


SCOPES = ["all-income", "employment-only", "literal-cliff"]
STATUSES = {
    # status: (schedule, share of income from employment, exempt, rebate, description)
    "individual-employment": ("individual", "all", False, False, "individual, employment income only"),
    "individual-other": ("individual", "none", False, False, "individual, rent or other non-employment income only"),
    "individual-exempt": ("individual", "all", True, False, "individual contributing to the social security fund"),
    "woman-remuneration": ("individual", "all", False, True, "woman whose only income is remuneration"),
    "woman-mixed": ("individual", "mixed", False, False, "woman with up to Rs 1 lakh of rent, the rest remuneration"),
    "couple-employment": ("couple", "all", False, False, "electing couple, employment income only"),
    "couple-exempt": ("couple", "all", True, False, "electing couple, both contributing to the fund"),
    "couple-one-exempt": ("couple", "all", None, False, "electing couple, one spouse contributing to the fund"),
}
ASSUMES_F2 = ["F2-surcharge-base=slice-wise", "F2-1pct=rate-only", "F2-womens-rebate=whole-tax"]


def f2_expected(year, status, y, table_for=bands, proviso=True):
    schedule, emp, exempt, rebate, _ = STATUSES[status]
    employment = {"all": y, "none": 0, "mixed": y - min(y, LAKH)}[emp]
    surcharges = ["pct-of-rate", "percentage-points"] if year == "2082-83" and y > 20 * LAKH else [None]
    rows = []
    for sur, scope in itertools.product(surcharges, SCOPES):
        table = table_for(year, schedule, sur or "pct-of-rate")
        if exempt is None:
            lo = tax(y, employment, table, scope, exempt=True)[0]
            hi = tax(y, employment, table, scope, exempt=False)[1]
        else:
            lo, hi = tax(y, employment, table, scope, exempt=exempt and proviso, rebate=rebate)
        readings = {"F2-first-band-scope": scope} | ({"F2-surcharge": sur} if sur else {})
        rows.append((readings, outcome(lo, hi)))
    return collapse(rows)


def collapse(rows):
    """Drop a dispute from the expectations when every one of its readings gives the same outcome."""
    keys = sorted({k for r, _ in rows for k in r})
    for k in keys:
        groups = {}
        for r, o in rows:
            groups.setdefault(json.dumps({a: b for a, b in r.items() if a != k}, sort_keys=True), []).append(o)
        if all(all(o == g[0] for o in g) for g in groups.values()):
            rows = [(json.loads(g), o[0]) for g, o in groups.items()]
    return [{"readings": r, "outcome": o} for r, o in rows]


def f2_incomes(year, schedule):
    edges = [b[1] for b in bands(year, schedule) if b[1]]
    return [0, 1] + [e + d for e in edges for d in (-1, 0, 1)] + [10**9 * 100]


def f2_cases(year):
    cases = []
    for status, (schedule, emp, exempt, rebate, desc) in STATUSES.items():
        edges = [b[1] for b in bands(year, schedule) if b[1]]
        incomes = f2_incomes(year, schedule)
        if status in ("individual-other", "woman-mixed"):
            incomes = sorted(set(incomes) | {8 * LAKH, 9 * LAKH, 12 * LAKH})
        for y in incomes:
            first_three = y in edges[:3]
            sign = {"individual-employment": y in edges or y - 1 in edges or y in (0, 10**11),
                    "couple-employment": y in edges if year == "2082-83" else y in (edges[0], edges[-1]),
                    "individual-other": y in (edges[0], edges[0] + 1, 12 * LAKH),
                    "individual-exempt": first_three, "woman-remuneration": first_three,
                    "woman-mixed": y in edges[:2], "couple-exempt": y == edges[0],
                    "couple-one-exempt": y == edges[0]}[status]
            employment = {"all": y, "none": 0, "mixed": y - min(y, LAKH)}[emp]
            cases.append({
                "id": f"F2-{year}-{status}-{y}", "slice": "F2", "fiscal_year": year,
                "input": {"status": status, "schedule": schedule, "taxable_income": y,
                          "employment_income": employment, "other_income": y - employment,
                          "first_band_exempt": {True: "all", False: "none", None: "one spouse"}[exempt],
                          "womens_rebate": rebate},
                "expected": f2_expected(year, status, y),
                "assumes": [a for a in ASSUMES_F2 if not (year == "2083-84" and "surcharge" in a)],
                "sign_off": sign})
    return cases


# ------------------------------------------------------------------ F1: revenue sharing

SPLITS = {  # provision: (recipients in tie-break order, ratios, index of the holder of the money)
    "s5.2": (["province", "local"], [Fr(40, 100), Fr(60, 100)], 1),
    "s6.2": (["federation", "province", "local"], [Fr(70, 100), Fr(15, 100), Fr(15, 100)], 0),
    "s6a.2": (["province", "local"], [Fr(60, 100), Fr(40, 100)], 0),
    "s7.2": (["federation", "province", "local"], [Fr(50, 100), Fr(25, 100), Fr(25, 100)], 0),
}
POOLS = [0, 1, 19, 20, 21, 1_000_003, 10**14, 10**14 + 1]     # 1,000,003 is prime


def largest_remainder(pool, ratios):
    exact = [pool * r for r in ratios]
    out = [int(e) for e in exact]                              # floor: all amounts are >= 0
    order = sorted(range(len(ratios)), key=lambda i: (-(exact[i] - out[i]), i))
    for i in order[:pool - sum(out)]:
        out[i] += 1
    return out


def holder_keeps(pool, ratios, holder):
    out = [int(pool * r) for r in ratios]
    out[holder] = pool - sum(out[i] for i in range(len(out)) if i != holder)
    return out


def admissible(pool, ratios):
    """Every whole-paisa allocation that pays out the pool with each share less than 1 paisa off."""
    exact = [pool * r for r in ratios]
    choices = [[int(e)] if e.denominator == 1 else [int(e), int(e) + 1] for e in exact]
    return [list(c) for c in itertools.product(*choices) if sum(c) == pool]


def f1_cases():
    cases = []
    for prov, (who, ratios, holder) in SPLITS.items():
        for pool in POOLS:
            rows = [({"F1-round": "largest-remainder"}, {"shares": dict(zip(who, largest_remainder(pool, ratios)))}),
                    ({"F1-round": "holder-keeps"}, {"shares": dict(zip(who, holder_keeps(pool, ratios, holder)))})]
            adm = admissible(pool, ratios)
            assert list(rows[0][1]["shares"].values()) in adm
            cases.append({"id": f"F1-{prov}-{pool}", "slice": "F1",
                          "input": {"provision": prov, "pool": pool},
                          "exact": {w: num(pool * r) for w, r in zip(who, ratios)},
                          "lawful_if_act_silent": [dict(zip(who, a)) for a in adm],
                          "expected": collapse(rows), "assumes": ["F1-fund-identity=distinct"], "sign_off": True})
    crore = 100 * LAKH
    royalty = [  # id, pool, affected provinces, affected local levels, weight of the DCC if it may share
        ("one-local", 10 * crore, {"P1": 1}, {"M1": 1}, None),
        ("two-locals-3-1", 10 * crore, {"P1": 1}, {"M1": 3, "M2": 1}, None),
        ("three-locals-equal", 10 * crore, {"P1": 1}, {"M1": 1, "M2": 1, "M3": 1}, None),
        ("three-locals-5-3-2", 10 * crore, {"P1": 1}, {"M1": 5, "M2": 3, "M3": 2}, None),
        ("two-provinces-2-1", 10 * crore, {"P1": 2, "P2": 1}, {"M1": 1, "M2": 1}, None),
        ("with-dcc-3-1-1", 10 * crore, {"P1": 1}, {"M1": 3, "M2": 1}, 1),
        ("small-pool-three-locals", 21, {"P1": 1}, {"M1": 1, "M2": 1, "M3": 1}, None),
    ]
    for name, pool, provs, locs, dcc in royalty:
        rows = []
        for dr in (["not-recipient", "co-recipient"] if dcc else [None]):
            units = dict(locs) | ({"DCC": dcc} if dr == "co-recipient" else {})
            for conv in ("largest-remainder", "holder-keeps"):
                shares = {}
                if conv == "largest-remainder":
                    fed, pc, lc = largest_remainder(pool, SPLITS["s7.2"][1])
                    shares["federation"] = fed
                    for col, w in ((pc, provs), (lc, units)):
                        shares |= dict(zip(w, largest_remainder(col, [Fr(v, sum(w.values())) for v in w.values()])))
                else:                     # every transfer rounded down; the Government of Nepal keeps the rest
                    for w in (provs, units):
                        shares |= {u: int(Fr(pool, 4) * Fr(v, sum(w.values()))) for u, v in w.items()}
                    shares = {"federation": pool - sum(shares.values())} | shares
                assert sum(shares.values()) == pool
                rows.append(({"F1-round": conv} | ({"F1-dcc": dr} if dr else {}), {"shares": shares}))
        cases.append({"id": f"F1-royalty-{name}", "slice": "F1",
                      "input": {"provision": "s7.2", "pool": pool, "affected_provinces": provs,
                                "affected_locals": locs} | ({"dcc_weight": dcc} if dcc else {}),
                      "expected": collapse(rows),
                      "assumes": ["F1-affected=proportional-by-commission-measure"], "sign_off": True})
    cases.append({"id": "F1-royalty-no-affected-local", "slice": "F1",
                  "input": {"provision": "s7.2", "pool": 10 * crore, "affected_provinces": {"P1": 1}, "affected_locals": {}},
                  "expected": [{"readings": {}, "outcome": {"unsettled": "The Act does not say who takes the 25% local column when no local level is affected."}}],
                  "assumes": ["F1-affected=proportional-by-commission-measure"], "sign_off": True})
    cases.append({"id": "F1-vehicle-tax-tanga", "slice": "F1",
                  "input": {"provision": "s5.1.a.proviso1", "pool": 1_000_00, "collected_by": "municipality"},
                  "expected": [{"readings": {}, "outcome": {"shares": {"province": 0, "local": 1_000_00}}}],
                  "assumes": ["F1-vehicle-proviso=local-keeps-all"], "sign_off": True})
    return cases


# ------------------------------------------------------------------ C: competence

LEVELS = ["federation", "province", "local"]
NARROW_ONLY = ["s11.2.g.5", "s11.2.g.9", "s11.2.j.3", "s11.2.j.5", "s11.2.j.6", "s11.2.q.5", "s11.2.u.8",
               "s11.5.a.3", "s11.2.h.19", "s11.4.k.3"]
BROAD_ALSO = ["s11.2.h.19", "s11.4.k.3"]                       # reader B calls these uncovered as well
DUPLICATES = {"s11.2.s.2": "s11.4.c.2", "s11.2.s.5": "s11.4.c.1", "s11.2.k.3": "s11.4.c.3", "s11.2.f.3": "s11.4.g.1",
              "s11.2.v.2": "s11.4.h", "s11.2.j.13": "s11.4.e.23", "s11.2.j.14": "s11.4.e.24",
              "s11.2.j.16": "s11.4.e.25", "s11.2.j.18": "s11.4.e.26"}


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def c_matter_cases():
    m = json.loads((PILOT / "reference/matters.json").read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in m["nodes"]}
    near = {}
    for e in m["edges"]:
        a, b = e["from"].split("#")[0], e["to"].split("#")[0]
        near.setdefault(a, set()).add(b)
        near.setdefault(b, set()).add(a)
    cases = []
    for nid, n in nodes.items():
        for lv in LEVELS:
            power = lv in n["levels"]
            c = {"id": f"C-{nid}-{lv}", "slice": "C", "input": {"matter": nid, "level": lv}}
            out = {"power_from_this_item": power}
            if power:
                out["kind"] = n["list_kind"]
                above = [x for x in LEVELS[:LEVELS.index(lv)] if x in n["levels"]]
                out["yields_to"] = above if len(n["levels"]) > 1 else []
            else:
                other = sorted(x for x in near.get(nid, ()) if lv in nodes[x]["levels"])
                out["overlapping_items_that_give_power"] = other
            c["expected"] = [{"readings": {}, "outcome": out}]
            c["assumes"] = ["C-residual=R1"] if n.get("is_residual") else []
            c["uses_ontology_draft"] = not power
            c["sign_off"] = False
            cases.append(c)
    return cases


def c_function_cases():
    law = [r for r in jsonl(CORPUS / "acts/local-government-operation-act-2074/ne.jsonl") if r["id"].startswith("s11.")]
    parents = {r["parent"] for r in law}
    leaves = [r["id"] for r in law if re.match(r"s11\.[245]\.", r["id"]) and r["id"] not in parents]
    read = {x: {r["entry"]: r for r in jsonl(PILOT / f"reference/readings/{x}/C2.jsonl")} for x in "AB"}
    unc = {x: {d["leaf"] for e, r in read[x].items() if re.fullmatch(r"s11\.[245]\.[a-z]", e)
               for d in r["decisions"].get("uncovered_leaves", [])} for x in "AB"}
    agreed = unc["A"] & unc["B"]
    assert unc["A"] ^ unc["B"] == set(NARROW_ONLY) and unc["B"] - unc["A"] == set(BROAD_ALSO) and len(agreed) == 21
    assert agreed | set(NARROW_ONLY) <= set(leaves) and "s11.2.t.11a" in leaves
    dup = DUPLICATES | {b: a for a, b in DUPLICATES.items()}
    assert set(dup) <= set(leaves), set(dup) - set(leaves)
    cases = []
    for f in leaves:
        head = ".".join(f.split(".")[:3])
        a, b = read["A"][head]["decisions"], read["B"][head]["decisions"]
        rows = [({"C3-breadth": r}, {"covered": f not in agreed | set(extra)})
                for r, extra in (("narrow", NARROW_ONLY), ("broad", BROAD_ALSO))]
        c = {"id": f"C-{f}", "slice": "C", "input": {"function": f, "heading": head},
             "expected": collapse(rows),
             "heading_items": {"both_readers": sorted(set(a["schedule_items"]) & set(b["schedule_items"])),
                               "one_reader_only": sorted(set(a["schedule_items"]) ^ set(b["schedule_items"]))},
             "assumes": ["C2-additional=valid-within-federal-competence"] if f.startswith("s11.5") else [],
             "sign_off": f in agreed | set(NARROW_ONLY)}
        if f in dup:
            c["also_listed_as"] = dup[f]
            kinds = [({"C2-dup": "local-scale-exclusive"}, "exclusive"), ({"C2-dup": "by-constitutional-matter"}, "concurrent"),
                     ({"C2-dup": "concurrent-prevails"}, "concurrent")]
            c["kind"] = [{"readings": r, "outcome": {"kind": k}} for r, k in kinds]
            if head in ("s11.2.j", "s11.4.e"):
                c["note"] = "Environment is the closest call under by-constitutional-matter (brief laws-lean-dh0.7.9.5)."
        cases.append(c)
    return cases, len(agreed)


def c_law_cases():
    A, B, G = "A", "B", "B-general-paramountcy"
    v, void, part = "valid", "invalid", "invalid to the extent of the conflict"

    def excl(a, b, g):
        return [{"readings": {"C-excl": k}, "outcome": {"law": o}} for k, o in ((A, a), (B, b), (G, g))]

    def one(o):
        return [{"readings": {}, "outcome": {"law": o}}]

    rows = [
        ("01", "federation", ["sch5.22"], "A federal Act on passports.", "none", one(v), "exclusive power, used by its holder"),
        ("02", "province", ["sch6.15"], "A provincial Act on the Provincial Public Service Commission.", "none", one(v), "exclusive power, used by its holder"),
        ("03", "local", ["sch8.14"], "A municipal law on handing out land and house ownership certificates.", "none", one(v), "exclusive power, used by its holder"),
        ("04", "province", ["sch5.22"], "A provincial Act on passports.", "none", excl(void, v, v), "outside its own lists, no other law in force"),
        ("05", "local", ["sch6.15"], "A municipal law on the Provincial Public Service Commission.", "a provincial Act that conflicts with it", excl(void, part, part), "outside its own lists, with a conflicting law in force"),
        ("06", "province", [], "A provincial Act on a subject no list names.", "none", excl(void, v, v), "residual power (art58, sch5.35)"),
        ("07", "province", ["sch7.16"], "A provincial Act on casinos and lotteries.", "a federal Act that conflicts with it", one(part), "concurrent, with a conflict: art57.6"),
        ("08", "local", ["sch9.15"], "A municipal law on vehicle permits.", "a provincial Act that conflicts with it, and no federal Act", one(part), "concurrent, with a conflict: art57.7"),
        ("09", "local", ["sch9.15"], "A municipal law on vehicle permits.", "a provincial Act that does not conflict with it", one(v), "concurrent, without a conflict"),
        ("10", "province", ["sch6.9"], "A provincial Act on health services.", "a federal Act under sch5.16 that conflicts with it",
         [{"readings": {"C-excl-excl": "gap"}, "outcome": {"law": "no rule settles the conflict"}},
          {"readings": {"C-excl-excl": "scale-partition"}, "outcome": {"unsettled": "depends on where the split between the levels is drawn"}},
          {"readings": {"C-excl-excl": "general-paramountcy"}, "outcome": {"law": part}}], "one matter in two exclusive lists"),
        ("11", "local", ["sch8.19", "sch9.5"], "A municipal law setting its water tariff at Rs 45 per thousand litres.", "a provincial Act capping water tariffs at Rs 30",
         [{"readings": {"C2-dup": "local-scale-exclusive"}, "outcome": {"law": v}},
          {"readings": {"C2-dup": "by-constitutional-matter"}, "outcome": {"law": part}},
          {"readings": {"C2-dup": "concurrent-prevails"}, "outcome": {"law": part}}], "listed as both exclusive and concurrent"),
        ("12", "local", [], "A municipal law making associations register, with fines (LGOA s11(4)(l)).", "no delegating law, and no conflicting law",
         [{"readings": {"C2-s11.7": "read-down"}, "outcome": {"law": void}},
          {"readings": {"C2-s11.7": "delegated-legislation"}, "outcome": {"law": v}},
          {"readings": {"C2-s11.7": "invalid-pro-tanto"}, "outcome": {"law": void}}], "a function given by the Act with no schedule item"),
    ]
    assumes = {"01": [], "06": ["C-residual=R1"], "10": [], "11": ["C-excl=A"], "12": ["C-excl=A", "C-residual=R1"]}
    return [{"id": f"C-law-{n}", "slice": "C", "input": {"enacted_by": lv, "matters": ms, "law": text, "other_law": other},
             "tests": why, "expected": exp, "assumes": assumes.get(n, []), "sign_off": True}
            for n, lv, ms, text, other, exp, why in rows]


# ------------------------------------------------------------------ random incomes, faults, checks

def random_incomes(n=10_000, top=100 * LAKH):
    """Incomes from 0 to Rs 1 crore, the same on every machine: no library generator is involved."""
    return [int(hashlib.sha256(f"laws-lean/method-pilot/F2/{i}".encode()).hexdigest(), 16) % (top + 1) for i in range(n)]


def self_check():
    """The tables printed in the lawyers' briefs, typed in by hand here, must come out again."""
    t83, t82 = bands("2083-84", "individual"), bands("2082-83", "individual")
    brief1 = [  # salary, rent, all income, employment only (low, high), literal: rupees
        (8, 0, 8000, (8000, 8000), 8000), (0, 8, 8000, (0, 0), 0), (6, 3, 9000, (6000, 6000), 0), (0, 12, 30000, (20000, 30000), 30000)]
    for s, r, a, e, lit in brief1:
        y, emp = (s + r) * LAKH, s * LAKH
        assert tax(y, emp, t83, "all-income") == (a * 100,) * 2
        assert tax(y, emp, t83, "employment-only") == tuple(x * 100 for x in e)
        assert tax(y, emp, t83, "literal-cliff") == (lit * 100,) * 2
    for table, pairs in ((t82, {10: 85_000, 50: 1_465_000, 60: 1_855_000}), (t83, {40: 665_000, 50: 955_000})):
        for lakh, rupees in pairs.items():
            assert by_table(lakh * LAKH, table) == rupees * 100
    who, ratios, holder = SPLITS["s6.2"]
    brief2 = {19: ([13, 3, 3], [15, 2, 2], 3), 20: ([14, 3, 3], [14, 3, 3], 1), 21: ([15, 3, 3], [15, 3, 3], 3)}
    for pool, (lr, hk, n) in brief2.items():
        assert (largest_remainder(pool, ratios), holder_keeps(pool, ratios, holder), len(admissible(pool, ratios))) == (lr, hk, n)
    for y, s in ((25_000_00, "Rs 25,000"), (146_500_000, "Rs 14,65,000"), (1, "Rs 0.01"), (10, "Rs 0.10")):
        assert rs(y) == s, rs(y)


def fault_effects(f, f1, f2):
    """Expected cases whose recommended outcome changes when the fault is applied."""
    m = f.get("model")
    if f["slice"] == "F1":
        hit = []
        for c in f1:
            prov = c["input"]["provision"]
            if prov not in SPLITS or m["split"] not in ("*", prov) or "exact" not in c:
                continue
            ratios = SPLITS[prov][1] if m["split"] == "*" else [Fr(r) for r in m["ratios"]]
            pool, want = c["input"]["pool"], list(c["expected"][0]["outcome"]["shares"].values())
            if not ratios:
                got = None
            elif m.get("rounding") == "floor-all" or sum(ratios) != 1:
                got = [int(pool * r) for r in ratios]
            else:
                got = largest_remainder(pool, ratios)
            if got != want:
                hit.append(c["id"])
        return hit

    def faulty(year, schedule, sur):
        t = [list(b) for b in bands(year, schedule, sur)]
        if m["field"] != "proviso" and schedule == m["schedule"]:
            i = {"lo": 0, "hi": 1, "fixed": 2, "rate": 3}[m["field"]]
            t[m["band"]][i] = Fr(m["value"]) if m["field"] == "rate" else m["value"]
        return t
    hit = []
    for c in f2:
        i = c["input"]
        if c["fiscal_year"] != m["year"] or i["schedule"] != m["schedule"]:
            continue
        table, y = faulty(m["year"], i["schedule"], "pct-of-rate"), i["taxable_income"]
        edge = 5 * LAKH
        got = by_table(y, table)
        if i["first_band_exempt"] == "all" and m["field"] != "proviso":
            got -= Fr(min(y, edge), 100)
        if i["womens_rebate"]:
            got *= Fr(9, 10)
        if num(got) != c["expected"][0]["outcome"].get("tax"):
            hit.append(c["id"])
    return hit


# ------------------------------------------------------------------ review document

def show(o):
    if "tax" in o:
        return rs(Fr(o["tax"]))
    if "shares" in o:
        return ", ".join(f"{k} {v:,}" for k, v in o["shares"].items())
    if "law" in o:
        return o["law"]
    if "covered" in o:
        return "covered" if o["covered"] else "not covered"
    u = o["unsettled"]
    return f"unsettled: {rs(Fr(u['min']))} to {rs(Fr(u['max']))}" if isinstance(u, dict) else f"unsettled: {u}"


def adopt(files):
    """Where a dispute is signed off, expect the adopted reading and keep the others for the record."""
    signed = tomllib.loads((PILOT / "reference/signoffs.toml").read_text(encoding="utf-8")).get("signoff", [])
    chosen = {s["id"].removeprefix("dispute:"): s["decision"] for s in signed
              if s["id"].startswith("dispute:") and s["status"] in ("signed", "changed") and s.get("decision")}
    for c in itertools.chain(*files.values()):
        for field in ("expected", "kind"):
            rows = c.get(field, [])
            keep = [e for e in rows if all(chosen.get(k, v) == v for k, v in e["readings"].items())]
            assert keep or not rows, (c["id"], chosen)
            if len(keep) < len(rows):
                c[field] = keep
                c[f"{field}_not_adopted"] = [e for e in rows if e not in keep]
    return chosen


def review(files, faults, effects, n_agreed):
    f1, laws, fns = files["f1.jsonl"], files["c-laws.jsonl"], files["c-functions.jsonl"]
    L = ["# Expected cases: review sheet", "",
         "Generated by `build_cases.py`; do not edit. **Signed off on 2026-12-16** (`cases:all` in",
         "`../reference/signoffs.toml`). It lists the cases a person approved before any tool ran (protocol section 6). The full set is in the `.jsonl`",
         "files. Where an answer depends on an open dispute, every reading's answer is shown.", "",
         "| File | Cases | For sign-off |", "|---|---|---|"]
    L += [f"| `{n}` | {len(c)} | {sum(x['sign_off'] for x in c)} |" for n, c in files.items()]
    L += ["", "The other cases are checked by rule, not one by one. `c-matters.jsonl` repeats the five Schedules, and",
          "the remaining tax cases are the same bands one paisa either side of each edge.", ""]
    for year in ("2082-83", "2083-84"):
        L += [f"## Income tax, FY {year[:4]}/{year[5:]}", "", "| Taxpayer | Taxable income | Expected tax |", "|---|---|---|"]
        for c in files[f"f2.fy{year}.jsonl"]:
            if c["sign_off"]:
                exp = c["expected"]
                cell = show(exp[0]["outcome"]) if len(exp) == 1 else "<br>".join(
                    f"{' + '.join(e['readings'].values())}: {show(e['outcome'])}" for e in exp)
                L.append(f"| {STATUSES[c['input']['status']][4]} | {rs(c['input']['taxable_income'])} | {cell} |")
        L.append("")
    L += ["## Revenue sharing", "", "Amounts are in **paisa**. \"Lawful range\" counts the allocations open if the Act is silent on rounding.", "",
          "| Case | Pool | Expected shares | Lawful range |", "|---|---|---|---|"]
    for c in f1:
        exp = c["expected"]
        cell = show(exp[0]["outcome"]) if len(exp) == 1 else "<br>".join(
            f"{' + '.join(e['readings'].values())}: {show(e['outcome'])}" for e in exp)
        L.append(f"| {c['id'][3:]} | {c['input']['pool']:,} | {cell} | {len(c['lawful_if_act_silent']) if 'lawful_if_act_silent' in c else ''} |")
    L += ["", "## Test laws", "", "| Case | Law | Other law in force | Expected |", "|---|---|---|---|"]
    for c in laws:
        exp = c["expected"]
        cell = show(exp[0]["outcome"]) if len(exp) == 1 else "<br>".join(
            f"{next(iter(e['readings'].values()))}: {show(e['outcome'])}" for e in exp)
        if "expected_not_adopted" in c:
            cell = f"**{cell}** (recommendation, adopted)" + "".join(
                f"<br>alternative {next(iter(e['readings'].values()))}: {show(e['outcome'])}" for e in c["expected_not_adopted"])
        L.append(f"| {c['id']} | {c['input']['law']} | {c['input']['other_law']} | {cell} |")
    unc = {r: sum(not next(e for e in c["expected"] if e["readings"].get("C3-breadth", r) == r)["outcome"]["covered"] for c in fns)
           for r in ("narrow", "broad")}
    L += ["", "## Local functions (LGOA s11)", "",
          f"{len(fns)} functions. Both readers call {n_agreed} uncovered by Schedules 8 and 9. In all, {unc['narrow']} are uncovered on the",
          f"narrow reading and {unc['broad']} on the broad one. The ten that differ:", "", "| Function | Narrow | Broad |", "|---|---|---|"]
    for c in fns:
        if c["input"]["function"] in NARROW_ONLY:
            by = {e["readings"].get("C3-breadth", "both"): show(e["outcome"]) for e in c["expected"]}
            L.append(f"| `{c['input']['function']}` | {by.get('narrow', by.get('both'))} | {by.get('broad', by.get('both'))} |")
    L += ["", "## Seeded faults", "", "| Fault | Edit | Should be caught by | Expected cases it changes |", "|---|---|---|---|"]
    for f in faults:
        hit = effects[f["id"]]
        edit = f.get("edit") or f"\"{f['find']}\" becomes \"{f['replace']}\""
        cell = f"{len(hit)}" + (f", e.g. `{hit[0]}`" if hit else "")
        L.append(f"| {f['id']} | `{f['clause']}`: {edit} | {', '.join(f['detected_by'])} | {cell} |")
    return "\n".join(L) + "\n"


def main():
    self_check()
    fns, n_agreed = c_function_cases()
    files = {"c-matters.jsonl": c_matter_cases(), "c-functions.jsonl": fns, "c-laws.jsonl": c_law_cases(), "f1.jsonl": f1_cases(),
             "f2.fy2082-83.jsonl": f2_cases("2082-83"), "f2.fy2083-84.jsonl": f2_cases("2083-84")}
    ids = [c["id"] for cs in files.values() for c in cs]
    assert len(ids) == len(set(ids))
    assert len(files["c-matters.jsonl"]) == 118 * 3 and len(files["c-laws.jsonl"]) == 12
    faults = tomllib.loads((HERE / "faults.toml").read_text(encoding="utf-8"))["fault"]
    adopt(files)
    effects = {f["id"]: f["changes"] if f["slice"] == "C" else
               fault_effects(f, files["f1.jsonl"], files["f2.fy2082-83.jsonl"]) for f in faults}
    assert set(itertools.chain(*effects.values())) <= set(ids)
    for n, cs in files.items():
        OUT[n] = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cs)
    OUT["f2.random-incomes.txt"] = "".join(f"{y}\n" for y in random_incomes())
    OUT["cases-review.md"] = review(files, faults, effects, n_agreed)
    if "--check" in sys.argv:
        stale = [n for n, t in OUT.items() if not (HERE / n).is_file() or (HERE / n).read_text(encoding="utf-8") != t]
        print("out of date: " + ", ".join(stale) if stale else "up to date")
        return 1 if stale else 0
    for n, t in OUT.items():
        (HERE / n).write_text(t, encoding="utf-8")
        print(f"wrote {n}" + (f": {len(files[n])} cases, {sum(c['sign_off'] for c in files[n])} for sign-off" if n in files else ""))
    for k, v in effects.items():
        print(f"  {k}: changes {len(v)} expected cases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
