"""T1551: compare a t1551_recount run with results/t287.md under the frozen plan; writes checks.csv.
Usage: t1551_compare.py RUNDIR [OUTCSV]   (run from the worktree root)"""
import csv, json, math, re, statistics, sys
from pathlib import Path

PUB = Path("results/t287.md"); T280 = Path("results/t280.md")
SEPS = [24 * 2 ** j for j in range(9)]
DECIDING = {"style", "rise", "D24", "D384", "D6144"}


def sd(xs):
    return statistics.stdev(xs) if len(xs) > 1 else 0.0


def parse_row(line):
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    return dict(name=c[0], style=float(c[1]), share=float(c[2].rstrip("%")) / 100, gm=[float(x) for x in c[3].split("/")],
                cv=dict(zip(SEPS, [float(x) for x in c[4:13]])), rise=float(c[13]))


def published():
    lines = PUB.read_text(encoding="utf-8").splitlines(); out = dict(tests=[], trials={}, lineno={})
    for i, l in enumerate(lines, 1):
        if l.startswith("| test seed"):
            out["tests"].append(parse_row(l)); out["lineno"][l.split("|")[1].strip()] = i
        elif l.startswith("| Voynich B"):
            out["voy"] = parse_row(l); out["lineno"]["voy"] = i
        elif l.startswith("| trial "):
            r = parse_row(l); out["trials"][int(r["name"].split()[1])] = r; out["lineno"][r["name"]] = i
        elif l.startswith("<!-- trial "):
            m = re.match(r"<!-- trial (\d+): S79 misses (\d+) (\[.*?\]), drift misses (\[.*?\]) -->", l)
            t = int(m[1]); out["trials"][t].update(s79=int(m[2]), drift=eval(m[4]))
        elif l.startswith("Best settings:"):
            out["best"] = json.loads(l[len("Best settings:"):]); out["lineno"]["best"] = i
        elif l.startswith("- Search:"):
            out["search_line"] = i
        elif l.startswith("- Test seeds 21-23"):
            m = re.search(r"S79 misses (\d+), (\d+), (\d+) \(mean ([\d.]+)", l); out["miss"] = ([int(m[k]) for k in (1, 2, 3)], float(m[4]))
            m = re.search(r"page style (\d)/3, rise (\d)/3, curve (\d)/3", l); out["bars"] = [int(m[k]) for k in (1, 2, 3)]; out["lineno"]["tests_line"] = i
    bt = [t for t, r in out["trials"].items() if r["s79"] == 4 and r["drift"] == []][0]; out["best_trial"] = bt
    return out


def load(run, tag):
    p = Path(run) / f"test_{tag}.json"
    return json.loads(p.read_text()) if p.exists() else None


def vals(runs, key):
    if key == "style": return [r["row"]["style"] for r in runs]
    if key == "share": return [r["row"]["share"] for r in runs]
    if key == "rise": return [r["row"]["rise"] for r in runs]
    if key.startswith("D"): return [r["row"]["cv"][key[1:]] for r in runs]
    if key.startswith("gm"): return [r["row"]["gm"][int(key[2:])] for r in runs]


def pubvals(P, key):
    t = P["tests"]
    if key == "style": return [r["style"] for r in t]
    if key == "share": return [r["share"] for r in t]
    if key == "rise": return [r["rise"] for r in t]
    if key.startswith("D"): return [r["cv"][int(key[1:])] for r in t]
    if key.startswith("gm"): return [r["gm"][int(key[2:])] for r in t]


def half(key):
    return 0.005 if key not in ("gm0", "gm1", "gm2", "gm3") else 0.05


def main():
    run = sys.argv[1]; out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(run) / "checks.csv"
    P = published(); rows = []; fails = []
    ref = json.loads((Path(run) / "ref.json").read_text()); S = json.loads((Path(run) / "search.json").read_text())
    stream = json.loads((Path(run) / "stream.json").read_text())
    best = S["trials"][S["best"]]
    chosen = load(run, "chosen"); pubcol = load(run, "published") or chosen
    runname = str(Path(run)).replace("\\", "/")

    def add(row, check, pubv, mine, tol, ok, where, deciding=True, note=""):
        rows.append(dict(row=row, check=check, published=pubv, mine=mine, tol=tol, ok=ok, deciding=deciding, where=where, note=note))
        if deciding and not ok: fails.append(row + " " + check)

    def pr(x): return f"{x:.4f}" if isinstance(x, float) else str(x)

    # R0 reference rows (exact digits)
    v = ref["voynich"]; pv = P["voy"]
    same = (f"{v['style']:.2f}" == f"{pv['style']:.2f}" and f"{v['share']:.0%}" == f"{pv['share']:.0%}" and [f"{x:.1f}" for x in v["gm"]] == [f"{x:.1f}" for x in pv["gm"]]
            and all(f"{v['cv'][str(s)]:.2f}" == f"{pv['cv'][s]:.2f}" for s in SEPS) and f"{v['rise']:+.2f}" == f"{pv['rise']:+.2f}")
    add("R0", "Voynich B row digits", "5.71 / 96% / D / +0.25", "equal" if same else "differ", "exact", same, f"{PUB.as_posix()}:{P['lineno']['voy']} vs {runname}/ref.md:1")
    add("R0", "control (rise >= .15, shuffled < .07)", "PASS", "PASS" if ref["control"] else "FAIL", "", ref["control"], f"{runname}/ref.md:3")
    # R1 chosen setting
    eq = best["settings"] == P["best"]
    add("R1", "chosen setting equals published best", f"trial {P['best_trial']}", f"trial {best['t']}", "exact", eq, f"{PUB.as_posix()}:{P['lineno']['best']} vs {runname}/search.md",
        note=f"published settings reproduced by stream seeds: {json.dumps(stream['hits'])}")
    # R2 best trial score at seed 1, four-seed spreads
    pt = P["trials"][P["best_trial"]]
    pub_miss = [pt["s79"]] + P["miss"][0]; pub_drift = [len(pt["drift"])] + [0, 0, 1]
    my_miss = [len(best["s79"])] + [len(r["s79"]) for r in chosen["runs"]]; my_drift = [len(best["drift"])] + [len(r["drift"]) for r in chosen["runs"]]
    for nm, a, b in (("S79 misses", pub_miss, my_miss), ("drift misses", pub_drift, my_drift)):
        se = math.sqrt(sd(a) ** 2 + sd(b) ** 2); tol = 4 * se + 0.5
        add("R2", f"best trial {nm} at seed 1", a[0], b[0], round(tol, 3), abs(a[0] - b[0]) <= tol, f"{PUB.as_posix()}:{P['lineno']['trial %d' % P['best_trial']]} vs {runname}/search.md", note=f"four-seed values published {a}, mine {b}")
    # R3 test column means: chosen setting
    def compare(col, tag, deciding):
        res = []
        for key in ["style", "share", "rise"] + [f"D{s}" for s in SEPS] + [f"gm{i}" for i in range(4)]:
            a = pubvals(P, key); b = vals(col["runs"], key); se = math.sqrt((sd(a) ** 2 + sd(b) ** 2) / 3); tol = 4 * se + half(key) * (1 if key != "share" else 1)
            mine = statistics.mean(b); pub = statistics.mean(a)
            dk = deciding and key in {"style", "rise", "D24", "D384", "D6144"}
            ok = abs(mine - pub) <= tol
            add("R3" if dk else "info", f"test mean {key} ({tag})", round(pub, 4), round(mine, 4), round(tol, 4), ok,
                f"{PUB.as_posix()}:{P['lineno']['tests_line'] - 5}-{P['lineno']['tests_line'] - 3} vs {runname}/test_{tag}.md:1-3", deciding=dk,
                note=f"per-seed mine {[round(x, 3) for x in b]}")
    compare(chosen, "chosen", True)
    if pubcol is not chosen: compare(pubcol, "published", False)
    # R4 mean S79 misses
    for col, tag, dec in ((chosen, "chosen", True), (pubcol, "published", False)):
        if col is chosen and tag == "published": continue
        b = [len(r["s79"]) for r in col["runs"]]; a = P["miss"][0]; se = math.sqrt((sd(a) ** 2 + sd(b) ** 2) / 3); tol = 4 * se + 0.05
        add("R4" if dec else "info", f"test mean S79 misses ({tag})", P["miss"][1], round(statistics.mean(b), 3), round(tol, 3), abs(statistics.mean(b) - P["miss"][1]) <= tol,
            f"{PUB.as_posix()}:{P['lineno']['tests_line']} vs {runname}/test_{tag}.md", deciding=dec, note=f"per-seed mine {b}")
    # R5 bars and R6 call
    def bars(col):
        n = [0, 0, 0]
        for r in col["runs"]:
            for i, nm in enumerate(("page style", "rise", "curve")):
                n[i] += nm not in r["drift"]
        return n
    for col, tag, dec in ((chosen, "chosen", True), (pubcol, "published", False)):
        if col is chosen and tag == "published": continue
        nb = bars(col)
        for i, nm in enumerate(("page style", "rise", "curve")):
            add("R5" if dec else "info", f"drift bar {nm} held in >= 2/3 ({tag})", f"{P['bars'][i]}/3", f"{nb[i]}/3", "same outcome (>= 2/3)", (nb[i] >= 2) == (P["bars"][i] >= 2), f"{PUB.as_posix()}:{P['lineno']['tests_line']} vs {runname}/test_{tag}.md", deciding=dec)
        mm = statistics.mean(len(r["s79"]) for r in col["runs"])
        call = "supported" if mm <= 2 and all(x >= 2 for x in nb) else "partial" if all(x >= 2 for x in nb) and mm < 9.3 else "not"
        add("R6" if dec else "info", f"call by the rule ({tag})", "partial", call, "", call == "partial", f"{runname}/test_{tag}.md", deciding=dec)
    keys = ["row", "check", "published", "mine", "tol", "ok", "deciding", "where", "note"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, keys, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} rows; deciding failures: {len(fails)}"); [print("FAIL", x) for x in fails]


if __name__ == "__main__":
    main()
