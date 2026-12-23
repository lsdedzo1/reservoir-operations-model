"""Daily reservoir operations demonstration. All inputs are synthetic."""
from dataclasses import dataclass
from math import cos, pi
import csv
import argparse

@dataclass(frozen=True)
class Day:
    inflow: float
    evaporation: float
    municipal: float
    irrigation: float

def scenario(drought=False, days=365):
    return [Day((0.55 if drought else 1.0) * (2.1 + 1.3*cos(2*pi*(t-220)/365)),
                0.22, 1.15, 0.85 + 0.45*cos(2*pi*(t-160)/365))
            for t in range(days)]

def simulate(days, policy, capacity=120.0, reserve=20.0, initial=90.0):
    if not 0 <= reserve <= initial <= capacity or policy not in ("priority", "proportional"):
        raise ValueError("Invalid storage bounds or allocation policy")
    storage = initial
    rows = []
    for t, day in enumerate(days, 1):
        if min(day.inflow, day.evaporation, day.municipal, day.irrigation) < 0:
            raise ValueError("Flows must be nonnegative")
        start = storage
        water = start + day.inflow
        evaporation = min(day.evaporation, water)
        water -= evaporation
        available = max(0.0, water-reserve)
        demand = day.municipal + day.irrigation
        if policy == "priority":
            municipal = min(day.municipal, available)
            irrigation = min(day.irrigation, available-municipal)
        else:
            fraction = min(1.0, available/demand) if demand else 1.0
            municipal, irrigation = fraction*day.municipal, fraction*day.irrigation
        water -= municipal + irrigation
        spill = max(0.0, water-capacity)
        storage = water-spill
        rows.append(dict(day=t, start=start, inflow=day.inflow, evaporation=evaporation,
                         municipal_demand=day.municipal, irrigation_demand=day.irrigation,
                         municipal_release=municipal, irrigation_release=irrigation,
                         spill=spill, storage=storage, balance_error=start+day.inflow-
                         evaporation-municipal-irrigation-spill-storage))
    return rows

def metrics(rows, sector):
    demands = [r[f"{sector}_demand"] for r in rows]
    releases = [r[f"{sector}_release"] for r in rows]
    return dict(reliability=sum(r+1e-9 >= d for d,r in zip(demands,releases))/len(rows),
                volumetric_supply=sum(releases)/sum(demands) if sum(demands) else 1.0,
                shortage=sum(d-r for d,r in zip(demands,releases)))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", help="Optional path for daily drought/proportional results")
    args = parser.parse_args()
    print("scenario  policy        sector       reliability  supply  shortage (Mm3)")
    for drought in (False, True):
        for policy in ("priority", "proportional"):
            rows = simulate(scenario(drought),policy)
            for sector in ("municipal", "irrigation"):
                m = metrics(rows,sector)
                print(f"{'dry' if drought else 'normal':9} {policy:13} {sector:12} "
                      f"{m['reliability']:10.1%} {m['volumetric_supply']:7.1%} {m['shortage']:10.1f}")
            if args.csv and drought and policy=="proportional":
                with open(args.csv,"w",newline="") as f:
                    w=csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

if __name__=="__main__":
    main()
