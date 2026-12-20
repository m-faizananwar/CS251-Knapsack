"""Builds the flood-relief truck instance (data/relief_truck.json) and its reduced version for cross-checking.

Value = people supported for one week by the bundle (our priority score). Every weight and every
people-served figure comes from the assumption written next to it; where a public figure exists we cite it.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAPACITY_KG = 2000          # one light flood-relief truck, about 2 tonnes of payload

# (bundle type, weight kg, people served for a week, copies available at the warehouse, assumption)
BUNDLES = [
    ("Food packs x5 (families of 6)", 105, 30, 6,
     "WFP-style dry ration of about 0.5 kg per person per day (2,100 kcal): 5 packs x 6 people x 7 days x 0.5 kg"),
    ("Drinking water, 4 x 20 L jerrycans", 84, 4, 5,
     "80 L at 3 L of drinking water per person per day (Sphere survival minimum 2.5-3 L) = 26 person-days"),
    ("Water purification tablets, 1,000 tabs", 2, 190, 2,
     "one NaDCC tablet treats 20 L, so 20,000 L at 15 L per person per day (Sphere) = ~1,330 person-days"),
    ("Family tents x2", 90, 10, 4,
     "IFRC/ICRC catalogue geodesic family tent, 45 kg each (2018 figure), each shelters a family of 5"),
    ("Tarpaulin bundle, 5 sheets 4 x 6 m", 23, 25, 3,
     "about 4.6 kg per 24 m2 reinforced plastic sheet, one emergency shelter per family of 5"),
    ("Family hygiene kits x5", 60, 25, 3,
     "UNICEF WASH and dignity kit for a family of 5 for one month, about 12 kg each (our estimate, no public figure found)"),
    ("Basic medicines unit", 45, 70, 2,
     "older IEHK basic unit of 45 kg for 1,000 people for 3 months (BMJ 2005 table), 1,000 / 13 weeks ~ 77, rounded down to 70"),
    ("Blanket bale, 10 blankets", 16, 10, 3,
     "about 1.5 kg per thermal blanket plus packing, one blanket per person"),
    ("Mosquito net bundle, 40 nets", 20, 80, 2,
     "about 0.5 kg per long-lasting insecticidal net, two people per net"),
    ("Kitchen sets x5 (families)", 50, 25, 2,
     "family cooking set for 5 people, about 10 kg each (our estimate)"),
    ("Oral rehydration salts carton", 10, 60, 1,
     "1,000 sachets, about 3 sachets per diarrhoea case (estimate of first-week cases)"),
    ("Solar lamp pack, 20 lamps", 8, 100, 1,
     "one lamp per family of 5 (weight is our estimate)"),
    ("Household water filters, 10 units", 25, 50, 2,
     "one ceramic filter per family of 5 (weight is our estimate)"),
    ("RUTF carton, 150 sachets", 15, 7, 2,
     "ready-to-use therapeutic food, 92 g per sachet, 3 sachets per child per day = 7 child-weeks"),
    ("Community water treatment kit", 310, 400, 1,
     "small surface-water treatment unit for a camp of a few hundred people (estimate)"),
    ("Generator 5 kVA with fuel", 140, 120, 1,
     "powers a health post and a water pump, credited with the people it serves (estimate)"),
]


def build():
    labels, weights, values, notes = [], [], [], {}
    for name, w, v, copies, note in BUNDLES:
        notes[name] = note
        for k in range(copies):
            labels.append(name if copies == 1 else f"{name} #{k + 1}")
            weights.append(w)
            values.append(v)
    full = {"name": "relief_truck", "capacity": CAPACITY_KG, "weights": weights, "values": values, "labels": labels,
            "unit_weight": "kg", "unit_value": "people supported for one week", "assumptions": notes}
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "relief_truck.json").write_text(json.dumps(full, indent=1))

    # Reduced instance for the exhaustive cross-check: one copy of each of the first bundle types (n <= 20)
    first = []
    seen = set()
    for i, l in enumerate(labels):
        base = l.split(" #")[0]
        if base not in seen:
            seen.add(base); first.append(i)
    first = first[:16] + [labels.index("Food packs x5 (families of 6) #2"), labels.index("Family tents x2 #2"),
                          labels.index("Drinking water, 4 x 20 L jerrycans #2"), labels.index("Tarpaulin bundle, 5 sheets 4 x 6 m #2")]
    reduced = {"name": "relief_truck_reduced", "capacity": 600, "weights": [weights[i] for i in first],
               "values": [values[i] for i in first], "labels": [labels[i] for i in first]}
    (ROOT / "data" / "relief_truck_reduced.json").write_text(json.dumps(reduced, indent=1))
    print(f"full: n={len(labels)}, total weight {sum(weights)} kg, capacity {CAPACITY_KG} kg")
    print(f"reduced: n={len(first)}, capacity 600 kg")


if __name__ == "__main__":
    build()
