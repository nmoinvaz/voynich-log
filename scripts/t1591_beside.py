"""T1591: judged draws against T614's stored draws and T600's logged figures. Decides nothing.

usage: t1591_beside.py
"""
import csv
import json
from pathlib import Path

OWN = Path("results/t1591/judged")


def load(path):
    return json.loads(Path(path).read_text())


def main():
    ctl, t600, real = load(OWN / "ctl.json"), load(OWN / "t600.json"), load(OWN / "real.json")
    stored = load("results/t614/ctl1.json")["shuffles"]
    mine = {r["i"]: r for f in OWN.glob("plant_*.json") for r in load(f)["rows"]}
    theirs = [r for f in Path("results/t614").glob("plant_*.json") for r in load(f)]
    old = load("results/t600/controls.json")

    def same(a, b):
        return abs(a - b) < 1e-9

    rows = [
        ["t614_shuffles_same_rho_and_p", len(stored),
         sum(same(r, a) and same(p, b) for (r, p), a, b in zip(stored, ctl["rhos"], ctl["p"]))],
        ["t614_plants_same_rho_and_p", len(theirs),
         sum(same(r, mine[i]["rho"]) and same(p, mine[i]["p"]) for i, r, p in theirs)],
        ["t614_stored_plants_p_under_05", len(theirs), sum(p < 0.05 for _, _, p in theirs)],
        ["t600_planted_mean_edge_blocks_to_3_digits", 10,
         sum(f"{a:.3f}" == f"{b:.3f}" for a, b in
             zip(old["planted_line"]["mean_edge_by_block"], t600["mean_edges"]))],
        ["t600_hand2_edge", f"{old['hand2_blocks_edge_mean']:.3f}", f"{t600['hand2_mean_edge']:.3f}"],
        ["t614_blocks_hands_1_2_3", "20 21 23", " ".join(str(real["block_counts"][h]) for h in "123")],
    ]
    with open("results/t1591/beside.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "logged", "recount"])
        w.writerows(rows)
    for r in rows:
        print(*r)


if __name__ == "__main__":
    main()
