"""Recount under the reviewed code's conventions, with checks against the printed values.
Usage: t1483_check.py DL OUTDIR"""
import csv, math, random, re, statistics, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1483_recount as R  # noqa: E402

SEEDS = 10


def tokens(path, braces="keep", lang_only=True, tilde=""):
    """t328_gap_junction.lines: paragraph loci on pages with $L=A or B; comma splits; <~> dropped unsplit."""
    lang, out = set(), []
    for raw in path.read_text(encoding="utf-8").splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang.add(h[1])
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or (lang_only and m[1] not in lang):
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".").replace("<~>", tilde)
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", t)
        for w in re.split(r"[.,]", t):
            if re.fullmatch(r"[a-z]+", w):
                s = R.SPLIT.match(w)
                if s and s[1]:
                    out.append((m[1], s[1], s[2]))
    return out


def plant(toks, w, rng, shuffle_pool=False):
    width = lambda s: sum(w[R.IDX[c]] for c in s)
    pages, strata = defaultdict(list), defaultdict(list)
    for i, (p, b, c) in enumerate(toks):
        pages[p].append(width(b) + width(c))
        strata[(p, b[-1])].append(i)
    mean = {p: statistics.mean(v) for p, v in pages.items()}
    out = list(toks)
    for ids in strata.values():
        pool = [toks[i][2] for i in ids]
        if shuffle_pool:
            rng.shuffle(pool)
        for i in ids:
            p, b, _ = toks[i]
            cands = (rng.choice(pool), rng.choice(pool))
            out[i] = (p, b, min(cands, key=lambda c: abs(width(b) + width(c) - mean[p])))
    return out


def score(toks, w, rng, se=True):
    s = R.Stats(toks)
    r, d = s.rd(w)
    null = [s.rd(t) for t in R.tables(w, rng)]
    rc, dc = s.rd([1] * 25)
    o = {"tokens": s.n, "r": r, "D": d, "rc": rc, "Dc": dc}
    for k, i, real, pk, mk in (("r", 0, r, "p", "med"), ("D", 1, d, "Dp", "Dmed")):
        vals = [x[i] for x in null]
        o[mk] = statistics.median(vals)
        o[pk] = (1 + sum(v <= real for v in vals)) / (1 + R.N)
        if se:
            o[mk + "_se"] = R.med_se(vals, random.Random(7))
    return o


def pse(a, b, na, nb):
    floor = 1 / (R.N + 1)
    if any(x <= floor + 1e-12 or x >= 1 for x in (a, b)):
        pbar = (a * na + b * nb + 1) / (na + nb + 2)
        return math.sqrt(pbar * (1 - pbar) / na + pbar * (1 - pbar) / nb)
    return math.sqrt(a * (1 - a) / na + b * (1 - b) / nb)


# T431 printed values: tokens, r, med, p, rc, D, Dmed, Dp, Dc
PRINTED = {"ZL": "28902 -0.5158 -0.4861 0.113 -0.4937 -0.2783 -0.2618 0.151 -0.2657",
           "IT2a": "29373 -0.5240 -0.4935 0.101 -0.5016 -0.2848 -0.2677 0.146 -0.2712"}
COLS = "tokens r med p rc D Dmed Dp Dc".split()
# r, med, p, D, Dp
PLANT = """-0.5441 -0.5101 0.020 -0.2261 0.005
-0.5376 -0.5016 0.021 -0.2195 0.001
-0.5423 -0.5070 0.028 -0.2252 0.004
-0.5417 -0.5058 0.020 -0.2256 0.002
-0.5361 -0.5009 0.021 -0.2180 0.005
-0.5375 -0.5030 0.029 -0.2204 0.003
-0.5440 -0.5107 0.032 -0.2261 0.005
-0.5464 -0.5113 0.019 -0.2271 0.008
-0.5460 -0.5106 0.016 -0.2279 0.004
-0.5363 -0.5017 0.018 -0.2201 0.006"""


def main(dl, outdir):
    dl, outdir = Path(dl), Path(outdir)
    w = R.font_widths(dl / "fonts" / "EVA2.ttf")
    files = {"ZL": dl / "ivtff" / "ZL3b-n.txt", "IT2a": dl / "ivtff" / "IT2a-n.txt"}
    own = {n: score(tokens(f), w, random.Random(1483)) for n, f in files.items()}
    zl = tokens(files["ZL"])
    pl = []
    for k in range(SEEDS):
        rng = random.Random(2000 + k)
        pl.append(score(plant(zl, w, rng), w, rng))
    rows = []

    def add(name, target, got, tol, deciding):
        ok = abs(got - target) <= tol + 1e-12
        rows.append([name, f"{target:g}", f"{got:.6f}".rstrip("0").rstrip("."), f"{tol:.6f}" if tol else "0",
                     "yes" if deciding else "no", "yes" if ok else "no"])

    def exact(name, printed, got, deciding):
        digits = len(printed.split(".")[1]) if "." in printed else 0
        add(name, float(printed), round(got, digits), 0, deciding)

    half = lambda s: 0.5 * 10 ** -len(s.split(".")[1])
    for n, line in PRINTED.items():
        o = own[n]
        for col, s in zip(COLS, line.split()):
            name = f"{n} {col}"
            if col in ("med", "Dmed"):
                add(name, float(s), o[col], 4 * math.sqrt(2) * o[col + "_se"] + half(s), col == "med")
            elif col in ("p", "Dp"):
                add(name, float(s), o[col], 4 * pse(float(s), o[col], R.N, R.N) + half(s), col == "p")
            else:
                exact(name, s, o[col], col in ("tokens", "r"))

    sd = {k: statistics.stdev([x[k] for x in pl]) for k in ("r", "med", "p", "D", "Dmed", "Dp")}
    avg = {k: statistics.mean([x[k] for x in pl]) for k in sd}
    binom = lambda p: math.sqrt(p * (1 - p) / R.N)

    def ptol(t, g, k, s):
        return 4 * math.sqrt(2) * max(sd[k], binom(g), pse(t, g, R.N, R.N) / math.sqrt(2)) + half(s)

    for seed, line in enumerate(PLANT.splitlines()):
        for col, s in zip(("r", "med", "p", "D", "Dp"), line.split()):
            t = float(s)
            tol = ptol(t, avg[col], col, s) if col in ("p", "Dp") else 4 * math.sqrt(2) * sd[col] + half(s)
            add(f"plant seed {seed} {col} (own 10-seed mean)", t, avg[col], tol, col in ("r", "med", "p"))
    lo, hi = (lambda k: min(x[k] for x in pl)), (lambda k: max(x[k] for x in pl))
    for name, s, got, k in (("plant null low end", "-0.51", lo("med"), "med"),
                            ("plant null high end", "-0.50", hi("med"), "med"),
                            ("plant p low end", "0.016", lo("p"), "p"), ("plant p high end", "0.032", hi("p"), "p")):
        tol = ptol(float(s), got, k, s) if k == "p" else 4 * math.sqrt(2) * sd[k] + half(s)
        add("F486 " + name, float(s), got, tol, False)
    add("F486 plant r (mean)", -0.54, avg["r"], 4 * math.sqrt(2) * sd["r"] + 0.005, False)
    flagged = sum(x["p"] < .01 for x in pl)
    pbar = (flagged + 1) / 22
    add("plant flagged seeds", 0, flagged, 4 * 10 * math.sqrt(2 * pbar * (1 - pbar) / 10), True)
    for n, rr, med in (("ZL", "-0.516", "-0.486"), ("IT2a", "-0.524", "-0.494")):
        exact(f"F486 {n} r", rr, own[n]["r"], True)
        add(f"F486 {n} null median", float(med), own[n]["med"], 4 * math.sqrt(2) * own[n]["med_se"] + half(med), True)
    for n, s in (("ZL", "0.11"), ("IT2a", "0.10")):
        add(f"F486 {n} p", float(s), own[n]["p"], 4 * pse(float(s), own[n]["p"], R.N, R.N) + half(s), True)
    exact("qokeedy width", "3983", sum(w[R.IDX[c]] for c in "qokeedy"), False)
    in_range = sum(520 <= v <= 610 for v in w)
    rows.append(["letters 520 to 610 wide of 25", "most", str(in_range), "0", "no", "yes" if in_range > 12 else "no"])
    ok = flagged >= 9
    voy = own.values()
    call = ("control-failed" if not ok else
            "padding" if all(o["p"] < .01 for o in voy) else  # printed Naibbe .130 and Timm .108 pass
            "refuted" if all(o["r"] >= o["med"] for o in voy) else "undecided")
    rows.append(["call", "control-failed", call, "0", "yes", "yes" if call == "control-failed" else "no"])
    with open(outdir / "checks.csv", "w", newline="") as f:
        c = csv.writer(f, lineterminator="\n")
        c.writerow("name T431 recount tolerance deciding pass".split())
        c.writerows(rows)

    keys = "tokens r med p rc D Dmed Dp Dc".split()
    out = ["\t".join(["run"] + keys)]
    fmt = lambda n, o: "\t".join([n] + [str(o[k]) if k == "tokens" else f"{o[k]:.6f}" for k in keys])
    out += [fmt(n, o) for n, o in own.items()] + [fmt(f"plant{k}", o) for k, o in enumerate(pl)]
    # one convention changed at a time
    for label, kw in (("braces deleted", dict(braces="delete")), ("all pages", dict(lang_only=False)),
                      ("<~> splits", dict(tilde="."))):
        for n, f in files.items():
            out.append(fmt(f"{n}, {label}", score(tokens(f, **kw), w, random.Random(1483), se=False)))
    for k in range(SEEDS):
        rng = random.Random(2000 + k)
        out.append(fmt(f"plant{k}, pool shuffled", score(plant(zl, w, rng, True), w, rng, se=False)))
    # exploratory: the reviewed code's seed 431 and call order (10 plants, then ZL, IT2a)
    rng = random.Random(431)
    for k in range(SEEDS):
        out.append(fmt(f"exploratory replay plant{k}", score(plant(zl, w, rng), w, rng, se=False)))
    for n, f in files.items():
        out.append(fmt(f"exploratory replay {n}", score(tokens(f), w, rng, se=False)))
    (outdir / "counts.tsv").write_text("\n".join(out) + "\n")
    bad = [r for r in rows if r[5] == "no"]
    print(f"checks {len(rows)}, deciding {sum(r[4] == 'yes' for r in rows)}, failing {len(bad)}, "
          f"failing deciding {sum(r[4] == 'yes' for r in bad)}")
    for r in bad:
        print(*r)


if __name__ == "__main__":
    main(*sys.argv[1:])
