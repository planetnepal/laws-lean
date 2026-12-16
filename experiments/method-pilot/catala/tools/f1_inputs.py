"""Build inputs for the F1 Catala scope (plumbing, not law)."""

import itertools

ROUNDING = {"D-act-silent": "ActSilent", "largest-remainder": "LargestRemainder",
            "holder-keeps": "HolderKeeps",
            "truncate-to-federation": "TruncateToFederation"}
DCC = {"not-recipient": "NotRecipient", "co-recipient": "CoRecipient"}
# Readings an entry may leave unspecified, and the alternatives tried for them.
# For F1-round only the two test-case conventions are tried: under D a
# fractional share has no single value, and truncate-to-federation does not
# apply where the federation takes no part. D is checked separately as an
# admissibility predicate on every answer.
FREE = {"F1-round": ["largest-remainder", "holder-keeps"],
        "F1-dcc": ["not-recipient", "co-recipient"]}

HEADS = {  # which revenue heads each provision of the cases stands for
    "s5.2": [("HouseLandRegistrationFee", "Municipality"),
             ("EntertainmentTax", "Municipality"),
             ("AdvertisementTax", "Municipality")],
    "s6.2": [("ValueAddedTax", "GovernmentOfNepal"),
             ("ExciseOnDomesticProduction", "GovernmentOfNepal")],
    "s6a.2": [("VehicleTax", "ProvincialGovernment")],
    "s7.2": [({"Royalty": h}, "GovernmentOfNepal") for h in
             ["Mountaineering", "Electricity", "Forest", "MinesAndMinerals",
              "WaterAndOtherResources"]],
    "s5.1.a.proviso1": [("VehicleTax", "Municipality")],
}


def completions(readings):
    free = [k for k in FREE if k not in readings]
    for combo in itertools.product(*(FREE[k] for k in free)):
        r = dict(readings)
        r.update(zip(free, combo))
        yield r


def readings_json(r):
    return {"rounding": ROUNDING[r.get("F1-round", "largest-remainder")],
            "dcc": DCC[r.get("F1-dcc", "not-recipient")]}


def queries_for_case(inp, readings):
    """One query per revenue head the provision covers; plus the name map."""
    prov = inp["provision"]
    names = {}
    if prov == "s7.2" and "affected_provinces" not in inp:
        # A column-total case: one affected unit per column, named as the tier.
        aps = [{"id": 1, "weight": 1}]
        als = [{"id": 1, "weight": 1}]
        names = {("AffectedProvince", "1"): "province",
                 ("AffectedLocal", "1"): "local"}
    else:
        aps, als = [], []
        for i, (n, w) in enumerate(inp.get("affected_provinces", {}).items(), 1):
            aps.append({"id": i, "weight": w})
            names[("AffectedProvince", str(i))] = n
        for i, (n, w) in enumerate(inp.get("affected_locals", {}).items(), 1):
            als.append({"id": i, "weight": w})
            names[("AffectedLocal", str(i))] = n
    qs = []
    for rev, coll in HEADS[prov]:
        qs.append({"revenue": rev, "collector": coll, "pool": inp["pool"],
                   "affected_provinces": aps, "affected_locals": als,
                   "dcc_weight": inp.get("dcc_weight", 0),
                   "readings": readings_json(readings)})
    return qs, names


TIER = {"Federation": "federation", "ProvinceTier": "province",
        "LocalTier": "local", "DistrictCoordinationCommittee": "DCC"}
OPEN_TEXT = {
    "NoAffectedUnitInColumn":
        "The Act does not say who takes a royalty column when no unit in it is affected.",
    "RoundingLeftOpenByTheAct":
        "The Act states percentages only; any allocation in the admissible class is lawful.",
    "ReadingInapplicable":
        "truncate-to-federation has no meaning where the federation takes no part.",
}


def outcome(answer, names, provision):
    if "Open" in answer:
        o = answer["Open"]
        key = o if isinstance(o, str) else next(iter(o))
        return {"unsettled": OPEN_TEXT[key]}
    shares = {}
    for s in answer["Allocation"]:
        r = s["recipient"]
        if isinstance(r, str):
            name = TIER[r]
        else:
            (k, v), = r.items()
            name = names[(k, str(v))]
        shares[name] = shares.get(name, 0) + int(s["amount"])
    if provision in ("s5.2", "s6a.2", "s5.1.a.proviso1"):
        shares.setdefault("province", 0)  # a tier with no share is reported as 0
        shares.setdefault("local", 0)
    return {"shares": shares}
