"""T1526: compare T496's values with the recount and write checks.csv to stdout."""

import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWN = ROOT / "results/t1526"
N = 20
STRENGTHS = ("0", "1", "2", "5", "10", "20")


def load(path):
    return json.loads(path.read_text())


def count_limit(target, own):
    a, b = target / N, own / N
    if a in (0, 1) or b in (0, 1):
        pbar = (target + own + 1) / (2 * N + 2)
        a = b = pbar
    return 4 * math.sqrt(a * (1 - a) / N + b * (1 - b) / N) * N + 0.5


def main():
    target = load(ROOT / "results/t496/control.json")["rows"]
    judged = load(OWN / "recount_reviewed.json")
    blind = load(OWN / "recount.json")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["name", "T496", "recount", "tolerance", "pass", "deciding", "blind", "claim_at"])
    failed = []

    def row(name, theirs, ours, tolerance, ok, deciding, first, where):
        out.writerow([name, theirs, ours, tolerance, "yes" if ok else "NO", deciding, first, where])
        if deciding == "yes" and not ok:
            failed.append(name)

    def exact(name, theirs, ours, first, where, deciding="yes"):
        row(name, theirs, ours, "exact", theirs == ours, deciding, first, where)

    f585, plan = "findings.csv:586", "results/t496/plan.md"
    for name, theirs, get in (
            ("herbal B pages", 32, lambda r: r["pages"]),
            ("hand 2 pages", 20, lambda r: r["hand_counts"]["2"]),
            ("hands 3 and 5 pages", 12, lambda r: r["hand_counts"]["3"] + r["hand_counts"]["5"])):
        exact(name, theirs, get(judged), get(blind), f585)

    for key, printed in (("o", "0.022"), ("a", "0.029")):
        ours = f"{judged['spread'][key]['sample']:.3f}"
        row(f"sd of per-page {key} rate", printed, ours, "same 3 decimals", ours == printed, "yes",
            f"{blind['spread'][key]['sample']:.3f}", f585)

    for f, theirs, ours, first in zip(STRENGTHS, target, judged["control"], blind["control"]):
        for field, label, deciding, where in (
                ("detected_rule", "detected (min p < .005)", "yes", f585),
                ("freq_p01", "frequency p < .01", "no", "results/t496/control.json:1"),
                ("bigram_p01", "bigram p < .01", "no", "results/t496/control.json:1"),
                ("below_05", "min p < .05", "no", "results/t496/control.json:1")):
            a, b = theirs[field], ours[field]
            limit = count_limit(a, b)
            row(f"{label} at {f}%, of 20", a, b, f"{limit:.2f}", abs(a - b) <= limit, deciding,
                first[field], where)

    zero, zero_blind = judged["control"][0], blind["control"][0]
    gates = lambda r: (r["control"][0]["detected_rule"] <= 1 and r["control"][0]["below_05"] <= 2,
                       r["control"][3]["detected_rule"] >= 16)
    exact("negative control passes", True, gates(judged)[0], gates(blind)[0], f585)
    exact("positive control passes", False, gates(judged)[1], gates(blind)[1], f585)

    def two_hand_sections(result):
        hands = {}
        for key in result["page_table"]:
            section, hand, _ = key.split("/")
            if hand in ("2", "3", "5"):
                hands.setdefault(section, set()).add(hand)
        return " ".join(sorted(s for s, h in hands.items() if len(h) >= 2))

    exact("sections with two or more of hands 2/3/5 in B", "H", two_hand_sections(judged),
          two_hand_sections(blind), f"{f585} and {plan}:16")
    quires = lambda r: " ".join(k.split("/")[1] for k in r["hand_quire"] if k.startswith("3/"))
    exact("quires of hand 3 herbal B pages", "Q", quires(judged), quires(blind), f585)
    call = lambda r: "control-failed" if not all(gates(r)[1:]) else "scored"
    exact("call", "control-failed", call(judged), call(blind), f585)

    table = {"H/2": 20, "H/3": 6, "H/5": 6, "B/2": 19, "T/2": 4, "T/5": 1, "C/2": 3, "S/3": 22,
             "S/@": 1}
    for cell, theirs in table.items():
        total = lambda r: sum(v for k, v in r["page_table"].items() if k.rsplit("/", 1)[0] == cell)
        exact(f"plan table pages, section/hand {cell}", theirs, total(judged), total(blind),
              f"{plan}:12" if cell.startswith("T") else plan, "no")

    for f, theirs, ours, first in zip(STRENGTHS, target, judged["control"], blind["control"]):
        for field in ("median_p_freq", "median_p_bigram"):
            row(f"{field} at {f}%", f"{theirs[field]:.5f}", f"{ours[field]:.5f}", "reported only",
                True, "no", f"{first[field]:.5f}", "results/t496/control.json:1")

    worst, over = 0.0, 0
    for theirs, ours in zip(target, judged["control"]):
        for field in ("p_freq", "p_bigram"):
            for p, q in zip(theirs[field], ours[field]):
                se = math.sqrt((p * (1 - p) + q * (1 - q)) / 20000)
                z = abs(p - q) / max(se, 5e-5)
                worst, over = max(worst, z), over + (z > 4)
    row("per-draw p values over 4 SE, of 240", 0, over, f"worst {worst:.1f} SE", over == 0, "no",
        "other draws", "results/t496/control.json:1")

    mean_o, mean_a = judged["spread"]["o"]["mean"], judged["spread"]["a"]["mean"]
    sd_o, sd_a = judged["spread"]["o"]["sample"], judged["spread"]["a"]["sample"]
    shift = 0.05 * mean_o
    for name, theirs, ours in (
            ("glyphs per page", "472.03125", f"{judged['glyph_total'] / judged['pages']:.5f}"),
            ("mean o rate", "0.1205", f"{mean_o:.4f}"),
            ("mean a rate", "0.0946", f"{mean_a:.4f}"),
            ("5% shift", "0.0060", f"{shift:.4f}"),
            ("5% shift in sd of o", "0.27", f"{shift / sd_o:.2f}"),
            ("5% shift in sd of a", "0.21", f"{shift / sd_a:.2f}")):
        row(f"page_sd.log: {name}", theirs, ours, "last digit", theirs == ours, "no", "",
            "results/t496/page_sd.log")
    print("deciding rows that fail:", failed or "none", file=sys.stderr)


if __name__ == "__main__":
    main()
