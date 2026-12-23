"""T1544: judge the recount against results/t283.md and F285.

Usage: t1544_compare.py LEDGER RUN OUT
"""
import csv
import json
import math
import statistics
import sys
from pathlib import Path

SEEDS = (11, 12, 13)
VS = (0.0, 0.5, 0.9, 1.0)
SEPS = (24, 48, 96, 192, 384, 768, 1536, 3072, 6144)
# F285's effects column, with half the last printed digit
F285 = dict(style=((1.8, 1.8, 1.9, 2.0), .05), share=((37, 40, 45, 52), .5),
            rise=((0.0, .02, .04, .05), .005), misses=((1.3, 3.3, 4.3, 4.0), .05))
VOYNICH = (("R17", "Voynich page style", "voynich", "style", 5.71, .005),
           ("R18", "Voynich share > 2 (%)", "voynich", "share", 96, .5),
           ("R19", "Voynich rise", "voynich", "rise", .25, .005),
           ("R20", "shuffled rise", "shuffled", "rise", .05, .005))


def read_report(path):
    rows, misses = {}, {}
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) == 14 and c[0].startswith(("Voynich", "v ")):
            r = dict(line=n, style=float(c[1]), share=float(c[2].rstrip("%")), gm=[float(x) for x in c[3].split("/")],
                     cv=[float(x) for x in c[4:13]], rise=float(c[13]))
            if c[0].startswith("v "):
                v, seed = c[0][2:].split(", seed ")
                rows[float(v), int(seed)] = r
            else:
                rows["shuffled" if "shuffled" in c[0] else "voynich"] = r
        elif len(c) == 4 and c[0] in ("0.0", "0.5", "0.9", "1.0"):
            often = {x.split(" (")[0]: int(x.split("(")[1].split("/")[0]) for x in c[3].split(", ")}
            misses[float(c[0])] = dict(line=n, per_seed=[int(x) for x in c[1].split(",")], mean=float(c[2]), often=often)
    assert len(rows) == 14 and len(misses) == 4, (len(rows), len(misses))
    return rows, misses


def scale(field, x):
    return 100 * x if field == "share" else x


def judge(run, rows, misses):
    """Deciding rows R1-R22 for one run's primary (or adopted) texts."""
    T = {(t["v"], t["seed"]): t for t in run["texts"] if t["variant"] == "tokens"}
    checks = []
    n = 0
    for field in ("style", "share", "rise", "misses"):
        for i, v in enumerate(VS):
            n += 1
            logged, half = F285[field][0][i], F285[field][1]
            if field == "misses":
                mine = [len(T[v, s]["missed"]) for s in SEEDS]
                theirs, line = misses[v]["per_seed"], misses[v]["line"]
            else:
                mine = [scale(field, T[v, s][field]) for s in SEEDS]
                theirs, line = [rows[v, s][field] for s in SEEDS], rows[v, SEEDS[0]]["line"]
            mean = statistics.mean(mine)
            tol = 4 * math.sqrt(statistics.variance(mine) / 3 + statistics.variance(theirs) / 3) + half
            checks.append([f"R{n}", f"mean {field} at v {v}", logged, round(mean, 4), round(tol, 4),
                           "match" if abs(mean - logged) <= tol else "fail", f"results/t283.md:{line}"])
    for cid, name, text, field, logged, half in VOYNICH:
        mine = scale(field, run[text][field])
        checks.append([cid, name, logged, round(mine, 4), half, "match" if abs(mine - logged) <= half else "fail",
                       f"results/t283.md:{rows[text]['line']}"])
    V = run["voynich"]
    control = V["rise"] >= .15 and abs(run["shuffled"]["rise"]) < .07
    checks.append(["R21", "control outcome", "PASS", "PASS" if control else "FAIL", "",
                   "match" if control else "fail", "results/t283.md:25"])
    pv = sum(abs(T[1.0, s]["style"] - V["style"]) <= .25 * V["style"] and T[1.0, s]["share"] >= .85 for s in SEEDS)
    drift = sum(T[1.0, s]["rise"] >= .5 * V["rise"] for s in SEEDS)
    mm = statistics.mean(len(T[1.0, s]["missed"]) for s in SEEDS)
    call = "supported" if pv >= 2 and drift >= 2 and mm <= 2 else "refuted"
    checks.append(["R22", "call at v 1: variation; drift; mean misses", "0/3; 0/3; 4.0; refuted",
                   f"{pv}/3; {drift}/3; {mm:.1f}; {call}", "",
                   "match" if control and pv == 0 and drift == 0 and call == "refuted" else "fail", "results/t283.md:26"])
    return checks


def cells(run, rows, misses, variant):
    """How many per-seed cells equal the report at its printed precision."""
    same = total = 0
    off = []
    for t in run["texts"]:
        if t["variant"] != variant:
            continue
        r = rows[t["v"], t["seed"]]
        mine = [f"{t['style']:.2f}", f"{100 * t['share']:.0f}", f"{t['rise']:+.2f}"]
        theirs = [f"{r['style']:.2f}", f"{r['share']:.0f}", f"{r['rise']:+.2f}"]
        mine += [f"{x:.1f}" for x in t["gm"]] + [f"{t['cv'][str(s)]:.2f}" for s in SEPS]
        theirs += [f"{x:.1f}" for x in r["gm"]] + [f"{x:.2f}" for x in r["cv"]]
        mine.append(str(len(t["missed"])))
        theirs.append(str(misses[t["v"]]["per_seed"][SEEDS.index(t["seed"])]))
        for k, (a, b) in enumerate(zip(mine, theirs)):
            total += 1
            if a.replace("-0.00", "+0.00") == b.replace("-0.00", "+0.00"):
                same += 1
            else:
                off.append((t["v"], t["seed"], k, a, b, r["line"]))
    return same, total, off


def main():
    ledger, run_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    rows, misses = read_report(ledger / "results/t283.md")
    run = json.loads((run_dir / "rows.json").read_text())
    checks = judge(run, rows, misses)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "quantity", "logged", "recount", "tolerance", "verdict", "where"])
        w.writerows(checks)

    report = dict(failed=[c[0] for c in checks if c[5] == "fail"])
    same, total, off = cells(run, rows, misses, "tokens")
    report["cells_equal"] = [same, total]
    report["cells_off"] = off

    want = {v: misses[v]["often"] for v in VS}

    def top5(texts):
        # the report lists the five most often missed, ties in order of first appearance
        c = {}
        for t in texts:
            for k in t["missed"]:
                c[k] = c.get(k, 0) + 1
        return dict(sorted(c.items(), key=lambda x: -x[1])[:5]), c

    by_seed = {}
    for h in range(5):
        texts = run["texts"] if h == 0 else json.loads((run_dir / f"measures_h{h}.json").read_text())["texts"]
        texts = [t for t in texts if t["variant"] == "tokens"]
        assert [t["sha256"] for t in texts] == [t["sha256"] for t in run["texts"]]
        counts = {v: [len(t["missed"]) for t in texts if t["v"] == v] for v in VS}
        names = {v: top5([t for t in texts if t["v"] == v]) for v in VS}
        sens = [t["measures"]["sens_ordre_des_mots_ecart"] for t in texts]
        by_seed[h] = dict(misses=counts, top5_as_logged={v: n[0] for v, n in names.items()} == want,
                          all_missed={v: n[1] for v, n in names.items()}, sens=sens)
    report["hash_seeds"] = by_seed

    side_path = run_dir / "side.json"
    if side_path.exists():
        side = json.loads(side_path.read_text())["texts"]
        report["nodraw0_equals_s79"] = [t["equals_s79"] for t in side if t["variant"] == "nodraw0"]
        report["nodraw0_rows"] = [[t["seed"], f"{t['style']:.2f}", f"{100 * t['share']:.0f}", f"{t['rise']:+.2f}"]
                                  for t in side if t["variant"] == "nodraw0"]
        sides = {}
        for variant in ("types", "firstdraw"):
            texts = [t for t in side if t["variant"] == variant]
            if variant == "types":
                texts += [t for t in run["texts"] if t["v"] == 0.0]
                texts = [dict(t, variant="tokens") for t in texts]
            else:
                texts = [dict(t, variant="tokens") for t in texts]
            alt = dict(run, texts=texts)
            got = judge(alt, rows, misses)
            sides[variant] = dict(failed=[c[0] for c in got if c[5] == "fail"],
                                  values={c[0]: c[3] for c in got[:16]}, cells_equal=cells(alt, rows, misses, "tokens")[:2])
        report["sides"] = sides

    # negative control: a recount shifted past each tolerance must fail that row
    bad = json.loads(json.dumps(run))
    bad["voynich"]["style"] += .02
    bad["voynich"]["share"] -= .03
    bad["voynich"]["rise"] += .02
    bad["shuffled"]["rise"] = .2
    for t in bad["texts"]:
        t["style"] += 1
        t["share"] += .3
        t["rise"] += .2
        t["missed"] = t["missed"] + ["x"] * 5
    caught = [c[0] for c in judge(bad, rows, misses) if c[5] == "fail"]
    report["negative_control_failed_rows"] = caught
    assert caught == [f"R{i}" for i in range(1, 23)], caught

    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", newline="\n")
    for c in checks:
        print(*c)
    print("cells equal", same, "/", total)


if __name__ == "__main__":
    main()
