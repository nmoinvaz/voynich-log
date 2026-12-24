"""checks.csv from my records and the reviewed ones. Usage: python3.14 -B -s t1721_report.py"""
import csv
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1721_measure as M  # noqa: E402

RES = HERE.parent / "results"
OUT = RES / "t1721"
SEEDS = range(980, 985)
ARMS = ("p0", "p50", "p100")
rows = []


def add(deciding, name, target, mine, tolerance, ok):
    rows.append((deciding, name, target, mine, tolerance, "yes" if ok else "no"))


def num(deciding, name, target, mine, digits, signed=True):
    fmt = f"{{:{'+' if signed else ''}.{digits}f}}"
    add(deciding, name, fmt.format(target), fmt.format(mine), str(0.5 * 10 ** -digits),
        abs(mine - target) <= 0.5 * 10 ** -digits + 1e-12)


def same(deciding, name, target, mine):
    add(deciding, name, target, mine, "exact", target == mine)


zl = M.measure(*M.voynich(HERE.parent / "dl/ivtff/ZL3b-n.txt", "B"))
it = M.measure(*M.voynich(HERE.parent / "dl/ivtff/IT2a-n.txt", "B"))
num("yes", "ZL B D", -0.245, zl["D"], 3)
num("yes", "band low end", -0.294, 1.2 * round(zl["D"], 3), 3)
num("yes", "band high end", -0.196, 0.8 * round(zl["D"], 3), 3)
num("no", "IT2a B D", -0.352, it["D"], 3)
num("no", "ZL B paragraph-final D", 0.265, zl["final_D"], 3)
num("no", "ZL B first-word D", 0.148, zl["first_D"], 3)
mine = {a: [json.loads((OUT / f"runs/{a}_seed{s}.json").read_text()) for s in SEEDS] for a in ARMS}
theirs = {a: [json.loads((RES / f"t699/runs/{a}_seed{s}.json").read_text()) for s in SEEDS] for a in ARMS}


def med(arm, key):
    return statistics.median(x[key] for x in mine[arm])


num("yes", "p 1 median D", -0.277, med("p100", "D"), 3)
num("yes", "p 0 median D", -0.092, med("p0", "D"), 3)
num("yes", "p 1 lowest seed D", -0.296, min(x["D"] for x in mine["p100"]), 3)
num("yes", "p 1 highest seed D", -0.218, max(x["D"] for x in mine["p100"]), 3)
num("yes", "p 1 median respelled share, percent", 21.8, 100 * med("p100", "respelled"), 1, False)
num("yes", "p 1 median paragraph-final D", -0.117, med("p100", "final_D"), 3)
num("no", "p .5 median D", -0.187, med("p50", "D"), 3)
traits = mine["p0"][0]["traits"]
held = {a: {t: sum(t not in x["misses"] for x in mine[a]) for t in traits} for a in ARMS}
kept = {a: [t for t in traits if held[a][t] >= min(held["p0"][t], 4)] for a in ("p50", "p100")}
lost = {a: [t for t in traits if held[a][t] <= held["p0"][t] - 2] for a in ("p50", "p100")}
same("yes", "p 1 traits kept of 12", 12, len(kept["p100"]))
same("no", "p .5 traits kept of 12", 12, len(kept["p50"]))
same("yes", "gate: p 0 texts equal T595 byte for byte (seeds)", 5, sum(all(x["equals_t595"]) for x in mine["p0"]))
sound = sum(x["recovered"] >= 0.985 and not (x["shared"] or x["edges_changed"] or x["over_cap"])
            for a in ARMS for x in mine[a])
same("yes", "gate: texts that read back", 15, sound)
favored = any(-0.294 <= med(a, "D") <= -0.196 and len(kept[a]) == 12 for a in ("p50", "p100"))
same("yes", "call", "favored", "favored" if favored else "not favored")
for arm in ARMS:
    for seed, a, b in zip(SEEDS, theirs[arm], mine[arm]):
        tag = f"{arm} seed {seed}"
        same("no", f"{tag} lines sha256", a["sha256"][".lines.jsonl"][:16], b["sha_lines"][:16])
        same("no", f"{tag} layout sha256", a["sha256"][".layout.json"][:16], b["sha_layout"][:16])
        for key, other in (("D", "d"), ("final_D", "final"), ("first_D", "first")):
            value = a["D"][other]
            num("no", f"{tag} {key}", value[0] if isinstance(value, list) else value, b[key], 4)
        same("no", f"{tag} main lines", a["D"]["main"], b["lines"])
        same("no", f"{tag} final lines", a["D"]["final_lines"], b["final_lines"])
        for key in ("overruns", "looked", "fitted"):
            same("no", f"{tag} {key}", a["log"].get(key, 0), b.get(key, 0))
        same("no", f"{tag} continuing finals respelled", "{}/{}".format(*a["finals"]["continuing"]),
             f"{b['respelled_hits']}/{b['continuing']}")
        num("no", f"{tag} recovered", a["recovered"], b["recovered"], 6, False)
        same("no", f"{tag} missed traits", " ".join(sorted(a["misses"])), " ".join(b["misses"]))
with open(OUT / "checks.csv", "w", newline="") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(("deciding", "number", "target", "mine", "tolerance", "match"))
    writer.writerows(rows)
print(len(rows), "checks,", sum(r[0] == "yes" for r in rows), "deciding")
for r in rows:
    if r[5] == "no":
        print("mismatch", r)
for a in ("p50", "p100"):
    print(a, "lost", lost[a], "not kept", sorted(set(traits) - set(kept[a])))
for t in traits:
    print(t, [held[a][t] for a in ARMS])
