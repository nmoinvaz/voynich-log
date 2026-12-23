"""T600's numbers against the recount. Usage: REPO OUT"""
import csv
import json
import math
import sys
from pathlib import Path

MD = "results/t600/controls.md"
LOG = "results/t600/controls.log"
F683 = "findings.csv:684"
PLAN = "results/t600/plan.md:59"
BLOCKS = [.120, .153, .152, .155, .147, .160, .141, .193, .185, .184]


def pooled_se(target, own, hits, n=200):
    if target in (0, 1) or own in (0, 1):
        pbar = (round(target * n) + hits + 1) / (2 * n + 2)
        return math.sqrt(2 * pbar * (1 - pbar) / n)
    return math.sqrt(target * (1 - target) / n + own * (1 - own) / n)


def checks(d):
    """(name, source, deciding, T600, recount, tolerance, pass)"""
    rows = []

    def add(name, source, target, value, tolerance, deciding=True):
        ok = value == target if isinstance(tolerance, str) else abs(value - target) <= tolerance
        rows.append((name, source, deciding, target, value, tolerance, ok))

    def drawn(name, source, target, cell, half, deciding=True):
        add(name, source, target, cell["value"], 4 * math.sqrt(2) * cell["se"] + half, deciding)

    def share(name, source, target, cell, half=.0005, deciding=True):
        tolerance = 4 * pooled_se(target, cell["value"], cell["hits"]) + half
        add(name, source, target, cell["value"], tolerance, deciding)

    for hand, source, expected in (
        ("1", F683, (112, 10447, 10)),
        ("2", LOG + ":1", (46, 10773, 10)),
        ("3", LOG + ":1", (31, 11685, 11)),
    ):
        for key, target in zip(("pages", "words", "blocks"), expected):
            add(f"hand {hand} {key}", source, target, d["hands"][hand][key], "exact")

    null = d["exact_null"]
    add("SD of rho on 10 blocks, 2 digits", F683, .33, round(null["sd"], 2), "exact")
    for name, source, target, key, half, deciding in (
        ("null P(|rho| < .3)", F683, .61, "lt_.3", .005, True),
        ("null P(|rho| < .3), 200,000 draws", F683, .615, "lt_.3", .0005, True),
        ("null P(rho >= .6)", PLAN, .036, "ge_.6", .0005, False),
    ):
        tolerance = 4 * math.sqrt(target * (1 - target) / 200000) + half
        add(name, source, target, null[key], tolerance, deciding)
    add("null 95th percentile of rho", "results/t600/plan.md:60", .55, null["p95"], .005 + 1 / 165, False)

    s, line, word = d["shuffle"], d["planted_line"], d["planted_word"]
    share("control 1 share |rho| < .3, F683", F683, .640, s["abs_lt_.3"])
    drawn("control 1 median rho", MD + ":7", .01, s["median"], .005)
    drawn("control 1 SD", MD + ":7", .33, s["sd"], .005)
    drawn("control 1 5%", MD + ":7", -.52, s["p5"], .005)
    drawn("control 1 95%", MD + ":7", .60, s["p95"], .005)
    share("control 1 share |rho| < .3", MD + ":7", .640, s["abs_lt_.3"])
    drawn("control 1 block edge excess", MD + ":7", .139, s["block_edge_mean"], .0005)
    drawn("control 1 block edge SD", MD + ":7", .029, s["block_edge_sd"], .0005)
    drawn("control 2 median rho, F683", F683, .62, line["median"], .005)
    drawn("control 2 median rho", MD + ":8", .62, line["median"], .005)
    drawn("control 2 5%", MD + ":8", .27, line["p5"], .005)
    drawn("control 2 95%", MD + ":8", .85, line["p95"], .005)
    share("control 2 share rho >= .6", MD + ":8", .555, line["ge_.6"])
    drawn("2b median rho", MD + ":9", -.92, word["median"], .005)
    drawn("2b 5%", MD + ":9", -.98, word["p5"], .005)
    drawn("2b 95%", MD + ":9", -.81, word["p95"], .005)
    share("2b share rho >= .6", MD + ":9", 0.0, word["ge_.6"])
    share("1b share |rho| < .65", MD + ":10", .965, s["abs_lt_.65"])
    drawn("hand 2 block edge excess", MD + ":3", .276, d["hand2_mean"], .0005)
    for block, (target, cell) in enumerate(zip(BLOCKS, line["mean_edge_by_block"]), 1):
        drawn(f"control 2 edge excess, block {block}", MD + ":12", target, cell, .0005)

    gates = (
        ("control 1 passes (share >= .9)", MD + ":7", False, s["abs_lt_.3"]["value"] >= .9),
        ("control 2 passes (median >= .6)", MD + ":8", True, line["median"]["value"] >= .6),
        ("1b passes (share >= .95)", MD + ":10", True, s["abs_lt_.65"]["value"] >= .95),
        ("call is control-failed", MD + ":14", True,
         not (s["abs_lt_.3"]["value"] >= .9 and line["median"]["value"] >= .6)),
    )
    for name, source, target, value in gates:
        add(name, source, target, value, "same outcome")
    return rows


def exact_equality(saved, counts):
    """(values in controls.json compared bit for bit, names that differ)"""
    pairs = []
    for arm, ours in (("shuffle", "shuffle"), ("planted_line", "planted_line"), ("planted_word_beside", "planted_word")):
        for key, value in saved[arm].items():
            mine = counts[ours][key.removeprefix("share_")]
            if key == "mean_edge_by_block":
                mine = [cell["value"] for cell in mine]
                pairs += [(f"{arm} block {i}", a, b) for i, (a, b) in enumerate(zip(value, mine, strict=True), 1)]
            else:
                pairs.append((f"{arm} {key}", value, mine if key == "n" else mine["value"]))
    pairs.append(("hand2_blocks_edge_mean", saved["hand2_blocks_edge_mean"], counts["hand2_mean"]["value"]))
    return len(pairs), [name for name, a, b in pairs if a != b]


def show(value):
    if isinstance(value, bool):
        return "yes" if value else "no"
    return f"{value:.6g}" if isinstance(value, float) else str(value)


def main():
    repo, out = Path(sys.argv[1]), Path(sys.argv[2])
    saved = json.loads((repo / "results/t600/controls.json").read_text())
    assert [round(v, 3) for v in saved["planted_line"]["mean_edge_by_block"]] == BLOCKS
    total, differ = exact_equality(saved, json.loads((out / "reviewed" / "counts.json").read_text()))
    print(f"controls.json: {total} values compared bit for bit, differing: {differ}")
    reviewed, blind = (
        checks(json.loads((out / run / "counts.json").read_text())) for run in ("reviewed", "blind")
    )
    with open(out / "checks.csv", "w", newline="") as handle:
        rows = csv.writer(handle, lineterminator="\n")
        rows.writerow("name source deciding T600 recount tolerance pass blind blind_pass".split())
        for (name, source, deciding, target, value, tolerance, ok), other in zip(reviewed, blind):
            rows.writerow(
                [name, source, show(deciding), show(target), show(value), show(tolerance), show(ok),
                 show(other[4]), show(other[6])]
            )
    for label, found in (("reviewed", reviewed), ("blind", blind)):
        deciding = [r for r in found if r[2]]
        failed = [f"{r[0]} ({r[1]})" for r in deciding if not r[6]]
        print(f"{label}: {len(deciding) - len(failed)}/{len(deciding)} deciding pass; failed: {failed}")


if __name__ == "__main__":
    main()
