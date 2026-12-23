"""Print a result file of t1563_reviewed.py. Usage: t1563_show.py FILE"""
import json, sys

d = json.load(open(sys.argv[1]))


def short(x):
    return {k: round(v, 4) if isinstance(v, float) else v for k, v in x.items() if k != "quires"}


print(d["page_counts"], d["quire_starts"], d["quire_starts_with_fRos_header"])
for k, v in d["voynich"].items():
    print(k, short(v))
for head, block in (("reviewed", d), ("merged", d["exploratory_merged"]), ("fRos in quire N", d["exploratory_fros_quire_N"])):
    for name in ("RESET", "CONTINUOUS"):
        print(head, name, short(block[name]["pooled"]))
        for k, v in block[name]["seeds"].items():
            print("  ", k, short(v), v["quires"])
