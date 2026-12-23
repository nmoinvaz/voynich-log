"""T1627: the variant script's base settings must give the same values as checks.csv."""
import csv
from t1627_variants import BASE, values

rows = {r["value"]: r["code_convention"] for r in csv.DictReader(open("results/t1627/checks.csv"))}
base = values(BASE)
names = {"edge {}": "edge MI excess {}", "rho {}": "stream rho {}", "reuse {}": "reuse excess pct {}"}
bad = 0
for rate in ("0.004", "0.02", "0.05", "0.10"):
    for short, long in names.items():
        a, b = base[short.format(rate)][0], float(rows[long.format(rate)])
        bad += abs(a - b) > 1e-5
        print(long.format(rate), f"{a:.5f}", f"{b:.5f}")
for L in "AB":
    for short, long in names.items():
        a, b = base[short.format(L)][0], float(rows[f"Voynich {L} " + long.format("").strip()])
        bad += abs(a - b) > 1e-5
        print(f"Voynich {L}", short.format(""), f"{a:.5f}", f"{b:.5f}")
print("differences", bad)
