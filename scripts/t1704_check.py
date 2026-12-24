"""T1704 comparison with T1653's outputs, made after the blind counts were pushed.
Usage: t1704_check.py <repo> <outdir>"""
import csv
import json
import statistics
import sys
from pathlib import Path

repo, out = Path(sys.argv[1]), Path(sys.argv[2])
here = repo / "scripts/t1704_recount.py"
exec(compile(here.read_text().split("\nresult = {}\n")[0], str(here), "exec"))

read = lambda p: json.loads((repo / p).read_text())
blind = read("results/t1704/blind.json")
T = {k: read(f"results/t1653/{k}.json") for k in ("forecast", "control", "score")}
first = read("results/t1653/control_first.json")


class Levels(Plant):
    """The order scripts/t1653_control.py uses: aiiin stays unmoved until the forms under it are set."""

    def calibrate(self):
        copies = [self.shuffled(f"1704:calibrate:{k}") for k in range(CALIB)]
        base = self.twin_d(copies, None)
        probs = dict.fromkeys(self.family, 0.0)
        for level in (sorted(self.family - {"aiiin"}), ["aiiin"]):
            lo, hi = dict.fromkeys(level, 0.0), dict.fromkeys(level, 1.0)
            for _ in range(20):
                probs.update({w: (lo[w] + hi[w]) / 2 for w in level})
                got = self.twin_d(copies, probs)
                for w in level:
                    (lo if got[w] - base[w] < PLANT else hi)[w] = probs[w]
            probs.update({w: (lo[w] + hi[w]) / 2 for w in level})
        return probs, {w: d - base[w] for w, d in self.twin_d(copies, probs).items()}


c = Corpus("GC2a-n.txt", True)
_, coef = c.stat(c.pairs)
null = sorted(map(abs, c.nulls({"pooled": (None, coef)}, "1704:null:GC")["pooled"]))
assert two_sided(null, c.stat(c.pairs)[0]["D"]) == blind["GC2a"]["observed"]["pooled"]["p"]
plant = Levels(c)
probs, rise = plant.calibrate()
copies = []
for k in range(COPIES):
    copy, draws = plant.shuffled(f"1704:planted:{k}")
    m = plant.means(plant.move(copy, draws, probs))
    d = pooled_of(c, m)
    copies.append({"D": d, "p": two_sided(null, d), "pairs": {a: m[a] - m[b] for a, b in c.pairs}})
ds = [x["D"] for x in copies]
own = {"passes": sum(x["p"] < 0.01 and x["D"] > 0 for x in copies), "mean_D": statistics.fmean(ds),
       "sd_D": statistics.stdev(ds), "min_D": min(ds), "max_D": max(ds),
       "max_p": max(x["p"] for x in copies)}

rows = []


def row(name, deciding, target, mine, tol, digits=4):
    if tol == "exact":
        match = f"{target:.{digits}f}" == f"{mine:.{digits}f}"
    elif tol == "none":
        match = None
    else:
        match = abs(mine - target) <= tol + 1e-12
    rows.append([name, deciding, f"{target:.{digits}f}", f"{mine:.{digits}f}",
                 tol if isinstance(tol, str) else f"{tol:.5f}",
                 "not judged" if match is None else "yes" if match else "no"])


def draw(se_target, se_own, digits=4):
    return 4 * (se_target ** 2 + se_own ** 2) ** .5 + .5 * 10 ** -digits


def share(p, n):
    return (p * (1 - p) / n) ** .5


def share_tol(p, q, n, digits=4):
    floor = 1 / (n + 1)
    if min(p, q) <= floor + 1e-12 or max(p, q) >= 1 - 1e-12:
        pbar = (p * n + q * n + 1) / (2 * n + 2)
        return draw(share(pbar, n), share(pbar, n), digits)
    return draw(share(p, n), share(q, n), digits)


g = blind["GC2a"]
ob = g["observed"]
row("GC2a lines", "yes", 3840, g["lines"], "exact", 0)
row("GC2a mid-line tokens", "yes", 27284, g["mid_tokens"], "exact", 0)
row("e twins", "yes", 12, len(g["twins"]["e"]), "exact", 0)
row("i twins", "yes", 9, len(g["twins"]["i"]), "exact", 0)
ts = T["score"]
row("GC2a pooled D", "yes", ts["GC2a"]["all"]["pooled"]["D"], ob["pooled"]["D"], "exact")
row("GC2a e D", "yes", ts["GC2a"]["all"]["e"]["D"], ob["e"]["D"], "exact")
row("GC2a i D", "yes", ts["GC2a"]["all"]["i"]["D"], ob["i"]["D"], "exact")
row("IT2a pooled D", "yes", ts["IT2a"]["all"]["pooled"]["D"], blind["IT2a"]["observed"]["pooled"]["D"], "exact")
p, q = ts["GC2a"]["all"]["pooled"]["p"], ob["pooled"]["p"]
row("GC2a pooled p", "yes", p, q, share_tol(p, q, DRAWS))
tf = T["forecast"]
row("forecast share", "yes", tf["share"], g["forecast"], share_tol(tf["share"], g["forecast"], DRAWS))
tc = T["control"]
tds = [x["D"] for x in tc["copies"]]
pbar = (tc["passes"] + own["passes"] + 1) / (2 * COPIES + 2)
row("planted copies passing (aiiin after, unmoved first)", "yes", tc["passes"], own["passes"],
    COPIES * 4 * 2 ** .5 * share(pbar, COPIES) + .5, 0)
tsd = statistics.stdev(tds)
row("planted mean D (aiiin after, unmoved first)", "yes", tc["mean_D"], own["mean_D"],
    draw(tsd / COPIES ** .5, own["sd_D"] / COPIES ** .5))

for reading, target, name in (("aiiin_last", tc, "blind order"), ("all_at_once", first, "all at once")):
    mine = g["control"][reading]
    sd = statistics.stdev([x["D"] for x in target["copies"]])
    pbar = (target["passes"] + mine["passes"] + 1) / (2 * COPIES + 2)
    row(f"planted copies passing ({name})", "no", target["passes"], mine["passes"],
        COPIES * 4 * 2 ** .5 * share(pbar, COPIES) + .5, 0)
    row(f"planted mean D ({name})", "no", target["mean_D"], mine["mean_D"],
        draw(sd / COPIES ** .5, mine["sd_D"] / COPIES ** .5))
row("aiiin move probability, all at once", "no", first["move"]["aiiin"], g["probabilities"]["all_at_once"]["aiiin"], "none")
row("aiiin calibrated rise, all at once", "no", first["calibrated_rise"]["aiiin"],
    g["calibration_rise"]["all_at_once"]["aiiin"], "none")
row("planted SD of D", "no", tsd, own["sd_D"], draw(tsd / 38 ** .5, own["sd_D"] / 38 ** .5))
for key in ("min_D", "max_D"):
    row(f"planted {key}", "no", (min if key == "min_D" else max)(tds), own[key], "none")
row("planted largest p", "no", max(x["p"] for x in tc["copies"]), own["max_p"], "none")
pairs = [tuple(x[:2]) for x in tc["copies"][0]["pairs"]]
for i, (a, b) in enumerate(pairs):
    row(f"calibrated rise {a}/{b}", "no", tc["calibrated_rise"][a], rise[a], .001 + .00005)
    theirs = [x["pairs"][i][2] for x in tc["copies"]]
    mine = [x["pairs"][a] for x in copies]
    row(f"mean planted D {a}/{b}", "no", statistics.fmean(theirs), statistics.fmean(mine),
        draw(statistics.stdev(theirs) / COPIES ** .5, statistics.stdev(mine) / COPIES ** .5))

sd, msd = tf["null_sd"], g["observed"]["pooled"]["null_sd"]
row("null mean", "no", tf["null_mean"], g["null_mean"], draw(sd / DRAWS ** .5, msd / DRAWS ** .5, 5), 5)
row("null SD", "no", sd, msd, draw(sd / (2 * DRAWS) ** .5, msd / (2 * DRAWS) ** .5, 5), 5)
# normal density at the .5% point is .01446 per SD, so a quantile there has SE .0488 SD at 10,000 draws
row("largest failing abs(D)", "no", tf["cut"], g["largest_failing"], draw(.0488 * sd, .0488 * msd, 5), 5)
row("share from normal curve", "no", tf["normal_share"], tf["normal_share"], "none")


def sides(corpus, pairs, group):
    total, n, used = corpus.sides(pairs, group)
    return tuple(sum(total[w] for w in side) / sum(n[w] for w in side) for side in zip(*used))


gc_n = c
it_n = Corpus("IT2a-n.txt", False)
for label, corpus in (("GC2a", gc_n), ("IT2a", it_n)):
    for tname, group, bkey in (("all", None, None), ("Currier A", "A", "langA"), ("Currier B", "B", "langB"),
                               ("Currier ?", "-", "lang-")):
        for cls in ("pooled", "e", "i"):
            t = ts[label][tname][cls]
            pair_list = corpus.pairs if cls == "pooled" else corpus.twins[cls]
            o, _ = corpus.stat(pair_list, group)
            used = corpus.sides(pair_list, group)[2]
            longer, shorter = sides(corpus, pair_list, group)
            tag = f"{label} {tname} {cls}"
            row(f"{tag} twins", "no", t["twins"], o["twins"], "exact", 0)
            done = label == "GC2a" and tname == "all" or (label == "IT2a" and tname == "all" and cls == "pooled")
            if not done:
                row(f"{tag} D", "no", t["D"], o["D"], "exact")
            row(f"{tag} longer side", "no", t["mean_long"], longer, "exact")
            row(f"{tag} shorter side", "no", t["mean_short"], shorter, "exact")
            if t["strata"] is not None:
                row(f"{tag} length-stratified", "no", t["strata"], corpus.stratified(used, group), "exact")
            row(f"{tag} twins longer ahead", "no", t["longer_right"], o["ahead"], "exact", 0)
            key = cls if tname == "all" else bkey if cls == "pooled" else None
            if key and not (label == "GC2a" and key == "pooled"):
                p, q = t["p"], blind[label]["observed"][key]["p"]
                row(f"{tag} p", "no", p, q, share_tol(p, q, DRAWS))

with (out / "checks.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["value", "deciding", "target", "mine", "tolerance", "match"])
    w.writerows(rows)
(out / "levels.json").write_text(json.dumps(
    {"probabilities": probs, "calibration_rise": rise, "control": own,
     "copies": [{"D": x["D"], "p": x["p"]} for x in copies]}, indent=1, sort_keys=True) + "\n")
print(len(rows), "rows;", "no-match:", [r for r in rows if r[5] == "no"])
print("deciding:", [r for r in rows if r[1] == "yes"])
print(own, probs["aiiin"], rise["aiiin"])
